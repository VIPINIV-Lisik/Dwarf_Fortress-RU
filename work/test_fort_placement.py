"""Placement menus in a private copy of fortress 91.

Use fortPlacement and fortPlacementWide. For an optional comparison, append
:oldTrial to a current trial name. Both runs must use the same test plan.
"""
import sys
from common import W, enc, dec, read
from screens import verify_overlay
from test_grammar import lua_init


def size_matrix(lua, tr, examples):
    # Mirror the zero-based vectors exposed by DFHack, including the numeric
    # entries without a suitable creature. Do not round the upper cut-off up.
    sizes, ids, raws = lua.table(), lua.table(), lua.table()
    vector = lua.eval(b'function(t,n) return setmetatable(t,{__len=function() return n end}) end')
    for i, (rid, size, name) in enumerate(examples):
        sizes[i], ids[i] = size, rid
        if rid >= 0:
            raw = lua.table()
            raw[b'name'] = lua.table_from({0: enc(name)})
            raws[rid] = raw
    n = len(examples)
    req, plate = lua.table(), lua.table()
    req[b'trigger_race_size'] = vector(sizes, n)
    req[b'trigger_race_example'] = vector(ids, n)
    req[b'plate_info'] = plate
    raws = vector(raws, 1 + max(rid for rid, _, _ in examples))

    def pair(i, j):
        plate[b'unit_min'] = examples[i][1]
        plate[b'unit_max'] = examples[j+1][1]-1 if j+1 < n else examples[j][1]
        result = tr[b'plate_range'](req, raws)
        parts = result if isinstance(result, tuple) else (result,)
        assert all(part and len(part) <= 42 and b'...' not in part for part in parts), (i, j, parts)
        return ' '.join(map(dec, parts))

    pairs = 0
    for i in range(n):
        for j in range(i, n):
            value = pair(i, j)
            assert ' to ' not in value and value.startswith('Размер'), value
            if i != j:
                assert ' от ' in value and ' до ' in value, value
                for pos in (i, j):
                    rid, size, _ = examples[pos]
                    if rid < 0:
                        assert f'({size})' in value, (value, pos)
                    else:
                        assert f'({size})' not in value, (value, pos)
            pairs += 1
    return pair, pairs


def check_bounds(lua, tr):
    cases = [(8, 1000, 'гремлин'), (-1, 2000, ''), (4, 3000, 'человек-гренландский тюлень'),
             (5, 4000, 'чёрный медведь'), (2, 5000, 'дракон')]
    get, _ = size_matrix(lua, tr, cases)
    assert get(0, 4) == 'Размер от гремлина до дракона'
    assert get(2, 3) == 'Размер от человека-гренландского тюленя до чёрного медведя'
    assert get(3, 3) == 'Размер как у чёрного медведя'
    assert get(1, 1) == 'Размер — (2000)'
    assert get(1, 4) == 'Размер от (2000) до дракона'


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    verify_overlay(folder)
    status = read(folder/'status.txt')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status, name

    def load(stem):
        return read(folder/(stem+'.txt')).splitlines()

    width = int(load('grid')[0].split()[0])
    assert width in (160, 192)
    x = width - 76

    def screen(stem, focus='Placement'):
        header, *lines = load(stem)
        assert header.endswith('dwarfmode/Building/'+focus), (stem, header)
        return lines

    def state(stem):
        return dict(line.split('\t', 1) for line in load('meta'+stem))

    def panel(stem, y):
        return screen(stem)[y][x:x+46].strip()

    for stem, title in [('bridge', 'Выберите, куда будет подниматься мост.'),
                        ('stop', 'Задайте трение и сторону выгрузки.'),
                        ('axle', 'Длину горизонтального вала можно менять.'),
                        ('wheel', 'Размер водяного колеса — 1х3 или 3х1.'),
                        ('pump', 'Выберите направление потока.'),
                        ('ballista', 'Баллисту нельзя повернуть'),
                        ('catapult', 'Катапульту нельзя повернуть'),
                        ('thrower', 'Стрелок может поворачивать болтомёт.')]:
        assert panel(stem, 6) == title, (stem, panel(stem, 6))
    assert panel('stop', 7) == 'Автовыгрузку можно отключить.'
    assert panel('roller', 7) == 'Выберите направление и скорость.'
    assert panel('wheel', 8) == 'вдоль течения.'
    assert panel('pump', 8) == 'и с клетки прямо под ней.'
    assert panel('thrower', 7) == 'Выберите исходное направление.'
    assert state('outdoor')['error0'] == 'Можно ставить только в помещении'
    assert state('occupied')['error0'] == 'Здесь уже есть постройка'
    for stem, kind in [('bridgeend', 'Мост'), ('wallend', 'Стена')]:
        lines = screen(stem, 'PickMaterials')
        assert lines[7].strip() == 'Материалы для постройки: '+kind+'.'
        assert lines[8].strip() == 'Нужно: 1' and 'Гранит [12]' in lines[14]
        assert state(stem)['stage'] == '2'

    buttons = screen('plate')[6]
    assert buttons[x+1:x+9].strip() == 'Повтор' and buttons[x+12:x+25].strip() == 'Один раз'
    assert state('single')['resets'] == 'false' and state('repeatBtn')['resets'] == 'true'
    for i, word in enumerate(('воду', 'магму', 'вагонетки', 'существ')):
        assert panel('plate', 9+3*i) == 'Не реагирует на '+word
    assert panel('creatures', 21) == 'Не реагирует на жителей'
    assert panel('citizens', 21) == 'Реагирует на жителей'
    assert all(state('magma')[flag] == 'true' for flag in ('water', 'magma', 'units', 'citizens', 'track'))
    assert state('hideCreatures')['units'] == 'false' and not panel('hideCreatures', 24)
    for stem, low, high in [('cart', '1', '2000'), ('less', '1', '1950'), ('more', '50', '1950')]:
        data = state(stem)
        assert (data['track_min'], data['track_max']) == (low, high)
        line = screen(stem)[15]
        assert line[x+14:x+20].strip() == low+'Г'
        assert line[x+24:x+26].strip() == '—'
        assert line[x+30:x+36].strip() == ('любая' if high == '2000' else high+'Г')

    for stem, label in [
        ('creatures', 'Размер от человека-рептилии до дракона'),
        ('bat', 'Размер от человека-летучей мыши до дракона'),
        ('bear', 'Размер как у чёрного медведя'),
        ('seal', 'Размер от человека-гренландского тюленя до чёрного медведя'),
        ('gremlin', 'Размер от гремлина до чёрного медведя'),
        ('select15x13', 'Размер от гремлина до (29000)'),
        ('select15x14', 'Размер от гремлина до осла'),
        ('select185x13', 'Размер от гремлина до (199000)'),
        ('select185x14', 'Размер от гремлина до дракона'),
    ]:
        assert ' '.join(filter(None, (panel(stem, 23), panel(stem, 24)))) == label, stem
    assert (state('seal')['unit_min'], state('seal')['unit_max']) == ('11000', '12999')
    examples = []
    for line in load('plateList'):
        index, rid, size, label = line.split('\t')
        assert int(index) == len(examples) and (int(rid) < 0) == (not label), line
        examples.append((int(rid), int(size), label))
    assert len(examples) == 200
    for start in [*range(0, 181, 15), 185]:
        page = screen('sizes'+str(start))
        for i in range(15):
            _, size, label = examples[start+i]
            assert page[26+i][x:x+42].strip() == (label or f'({size})'), (start, i, label)
    assert load('done')[0].endswith('dwarfmode/Default')
    events = load('buildings')
    assert len(events) == 4 and events[1] == events[3] and ' Wagon ' in events[1]

    if old:
        baseline = W/'screens'/old
        verify_overlay(baseline)
        assert load('plan') == read(baseline/'plan.txt').splitlines()
        assert load('plateList') == read(baseline/'plateList.txt').splitlines()
        assert load('buildings') == read(baseline/'buildings.txt').splitlines()
        files = sorted(folder.glob('meta*.txt'))
        assert len(files) == len(list(baseline.glob('meta*.txt'))) == 34
        unchanged = 0
        for f in files:
            first, second = [dict(line.split('\t', 1) for line in read(path/f.name).splitlines())
                             for path in (baseline, folder)]
            assert first.keys() == second.keys(), f.name
            for key, value in first.items():
                if key == 'error0' and f.stem in ('metaoccupied', 'metaoutdoor'):
                    continue
                assert value == second[key], (f.name, key, value, second[key])
                unchanged += 1
        print(f'{name}: {len(files)} states, {unchanged} unchanged building and trigger fields')
    print(f'{name}: {width} columns, placement, materials, both errors and all {len(examples)} size examples OK')
    return width, examples


if __name__ == '__main__':
    runtime, _, _, handlers = lua_init()
    check_bounds(runtime, handlers)
    seen, lists = set(), []
    for trial in sys.argv[1:]:
        width, sample = check_trial(trial)
        seen.add(width)
        if sample not in lists:
            lists.append(sample)
    if len(sys.argv) > 2:
        assert seen == {160, 192} and len(lists) == 1
    for data in lists:
        _, total = size_matrix(runtime, handlers, data)
        print(f'{total} combinations of lower and upper size examples fit the panel')
