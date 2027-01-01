"""Check the squad, monthly schedule, zone assignments and Army help in a fortress.

Use screens.py --game build --local --lean --world 91 with --file fortDuty,
then fortDutyWide --x 1920 --y 1080. Pass both unique trial names here.
"""
import re
import sys
from common import BUILD, W, dec, enc, read, rows
from test_grammar import lua_init


ROUTINES = ('Вне службы', 'Учения по сменам', 'Учения весь год', 'Готовность')


def routine_checks(lua, draw):
    # Emulate both the old English and the previously localized preset names.
    lua.execute(b'dfhack={gui={matchFocusString=function(name,scr) return name==scr end}}')
    ui = lua.eval(b'{help={},squads={open=true},squad_schedule={open=true,editing_routines=true}}')
    settings = ui[b'squad_schedule']
    grid = {
        (12, 21): 'Готово', (12, 24): 'Готово к походу', (12, 27): 'Готово',
        (12, 30): 'Учёба посменно', (12, 33): 'Ready', (12, 36): 'Группа дозора',
        (134, 25): 'Режим — Off duty', (134, 31): 'Режим — Готово!',
    }

    def field(x, y, width):
        return enc(grid.get((x, y), '')[:width].ljust(width))

    def paint(x, y, old, new):
        assert grid[x, y] == dec(old)
        grid[x, y] = dec(new)

    def frame():
        draw(ui, b'dwarfmode/Squads/Schedule', 160, 66, field, paint)

    before = grid.copy()
    settings[b'entering_routine_name'] = True
    frame()
    assert grid == before
    settings[b'entering_routine_name'] = False
    frame()
    frame()
    assert grid == {**before, (12, 27): 'Готовность', (12, 30): 'Учения по сменам',
                    (12, 33): 'Готовность', (134, 25): 'Режим — Вне службы'}


def labels():
    lua, _, _, tr = lua_init()
    routine_checks(lua, tr[b'routine_draw'])
    full=tr[b'full_squad_label']
    base='Забаррикадированные Могущества'
    assert dec(full(enc('Забаррикадированные Мо...'),enc(base)))==base
    assert not full(enc('Чужое имя...'),enc(base))
    assert not full(enc('Один'),enc('Один отряд'))
    assert not full(enc('Пять...'),enc('Пять'+'а'*70))
    assert not full(enc('Стража...'),enc('Стража\nПодмена'))
    long='Забаррикадированные Каменные Заставы'
    assert ' '.join(map(dec,full(enc('Забаррикадированные Ка...'),enc(long))))==long
    for n, form in [(2, 'отряда'), (4, 'отряда'), (5, 'отрядов'), (10, 'отрядов'), (11, 'отрядов'),
                    (12, 'отрядов'), (14, 'отрядов'), (21, 'отряд'), (103, 'отряда')]:
        assert dec(tr[b'squad_assignment'](enc(f'{n} отр.'), n)) == f'{n} {form}'
    assert tr[b'squad_assignment'](enc('2 отр.'), 1) is None
    assert tr[b'squad_assignment'](enc('2 отр.'), 3) is None
    assert tr[b'squad_assignment'](enc('Готово'), 1) is None
    assert dec(tr[b'squad_assignment'](enc('Два щита назначен'), 1)) == 'Отряд «Два щита»'
    for k, v in [('1 назначен', 'Назначено — 1'), ('0 на месте', 'На месте — 0'),
                 ('1 пациент', '1 пациент'), ('2 пациент', '2 пациента'),
                 ('14 пациент', '14 пациентов'), ('21 пациент', '21 пациент')]:
        assert dec(tr[b'zone_occupancy'](enc(k))) == v
    for other in ['Припасы', 'Отряд 2', '1 назначен командиром', 'Каменная стена']:
        assert tr[b'zone_occupancy'](enc(other)) is None
    table = dict(rows('exe_dict', BUILD))
    for key, value in [(' (not following order)', ' (не выполняет приказ)'),
                       (' (no burrow)', ' (нет участка)'), (' present', ' на месте'),
                       (' squads assigned', ' отр.'), (' patient', ' пациент'),
                       (' imprisoned', ' под стражей')]:
        assert table[key] == value, (key, table[key])
    for key, label in table.items():
        if '[C:' in key and any(s in key for s in ('Schedule menu', 'Position[C:', 'Patrol Route', 'Defend Burrow')):
            assert re.findall(r'\[C:[^]]+\]', key) == re.findall(r'\[C:[^]]+\]', label), key
    print('Duty labels, count agreement, names and help markup OK')


def check(trial):
    folder = W/'screens'/trial

    def load(stem):
        return read(folder/(stem+'.txt'))

    status = load('status')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status, trial
    log = (folder/'stderr.log').read_text('utf8', errors='replace')
    assert not re.search(r'stack traceback|ru-view: |ru-local: ', log), trial
    w, _, h = load('schedule').split()[:3]
    w, h = int(w), int(h)
    assert (w, h) in ((160, 66), (192, 67)), (w, h)

    def screen(stem, focus=''):
        lines = load(stem).splitlines()
        assert focus in lines[0] and len(lines) == h+1, (stem, lines[0])
        return [s.ljust(w) for s in lines[1:]]

    def cell(stem, x, y, cols, value):
        actual = screen(stem)[y][x:x+cols].strip()
        assert actual == value, (trial, stem, x, y, actual, value)

    modes = screen('routines', 'Squads/Schedule')
    assert 'Готово' in modes[21]
    for i, label in enumerate(ROUTINES):
        cell('routines', w-148, 24+3*i, 20, label)
        cell('schedule', w-112+20*i, 21, 19, label)
        slot = ['schedule', 'selectShift', 'selectDrill', 'selectReady'][i]
        cell(slot, w-26, 25, 24, 'Режим — '+label)
    cell('trainOrder', w-26, 24, 24, 'Тренироваться')
    for s, label in [('editDrill', ROUTINES[2]), ('editReady', ROUTINES[3])]:
        assert 'Готово' in screen(s, 'Squads/EditingSchedule')[21]
        cell(s, w-46, 24, 44, 'Правка режима — '+label)
    state = dict(r.split('\t', 1) for r in load('editState').splitlines())
    assert state['editing_squad_schedule_routine_index'] == '2'
    assert state['editing_squad_schedule_month'] == '0'
    assert state['editing_squad_schedule_min_follow'] == '10'
    cell('editDrill', w-21, 30, 2, '10')
    for y, line in enumerate(('Минимум бойцов', 'для выполнения', 'нового приказа'), 29):
        cell('editDrill', w-46, y, 19, line)
    cell('editDrill', w-45, 27, 19, 'Всегда в форме')
    previous = trial in ('fortDutyP14', 'fortDutyWideP14', 'fortDutyLongP15', 'fortDutyLongWideP15',
                         'fortDutyRootsP15', 'fortDutyRootsWideP15', 'fortDutyN2', 'fortDutyWideN2')
    cell('switchMode', w-45, 27, 19, 'На время приказа' if previous else 'В форме по приказу')
    for stem, where in [('sleep1', 'В казарме по желанию' if previous else 'Сон в казарме по желанию'),
                        ('sleep2', 'В казарме при усталости'),
                        ('sleep3', 'В комнате по желанию' if previous else 'Сон в комнате по желанию')]:
        cell(stem, w-25, 27, 24, where)

    for stem, qty, vector in [('barracksData', 1, 'squad_room_info'),
                              ('rangeData', 2, 'squad_room_info'), ('assignedAnimals', 2, 'assigned_units')]:
        assert re.search(rf'^{vector}\t.* len={qty}$', load(stem), re.M), stem
    name = screen('rangeOne', 'SquadSelector')[9][54:w-53].strip()
    assert name
    if (W/'screens'/trial/'chosenSquad.txt').is_file():
        sid,alias,shown=load('chosenSquad').rstrip().split('\t')
        assert int(sid)>=0 and name==alias==shown,(trial,name,alias,shown)
    if (W/'screens'/trial/'fixedRoots.txt').is_file():
        sid,alias,gloss=load('fixedRoots').rstrip().split('\t')
        assert int(sid)>=0 and not alias and gloss.startswith('The '),(trial,sid,alias,gloss)
        assert name=='Забаррикадированные Могущества',(trial,name,gloss)
    for stem in ('rangeOne','barracksOne'):
        if len(name)<=30:
            cell(stem, 10, 10, 30, name)
        else:
            body=screen(stem)
            assert ' '.join(body[y][10:40].strip() for y in (10,11))==name,(trial,stem,name)
        assert not screen(stem)[10][10:40].rstrip().endswith('...')
    cell('rangeTwo', 10, 10, 30, '2 отряда')
    zones = screen('allZones', 'BUILDINGS/ZONES')
    assert 'Загон/пастбище' in zones[11] and 'Казарма' in zones[14] and 'Стрельбище' in zones[17]
    cell('allZones', 13, 15, 55, f'Отряд «{name}»')
    cell('allZones', 13, 18, 55, '2 отряда')
    for i, caption in enumerate(('Назначено — 2', 'На месте — 0'), 11):
        assert zones[i][40:76].strip() == caption, zones[i]

    # The panel is 57 cells wide. Check its displayed words, not just
    # dictionary entries, including the punctuation beside colour changes.
    for i, target in enumerate(('командира ополчения', 'состав отряда', '«Подробнее»', '«График по месяцам»'), 1):
        page = screen(f'army{i}', 'dwarfmode/Help')
        panel = ' '.join(s[w-89:w-32].strip() for s in page[11:] if s[w-89:w-32].strip())
        assert target in panel and not re.search('[a-zA-Z]', panel), (i, panel)
        block = load(f'armyWords{i}').split('box\t')[i].splitlines()
        assert block[0] == f'{i-1}\t57'
        for line in block[1:]:
            _, x, y, word = line.split('\t', 3)
            if not word:
                continue
            x, y = int(x), int(y)
            assert 0 <= x < x+len(word) <= 57 and 0 <= y < h-11, line
            assert page[y+11][w-89+x:w-89+x+len(word)] == word, (i, line)
    assert 'dwarfmode/Help' not in load('afterArmy').splitlines()[0]
    print(f'{trial}: {w}x{h}, four routines, monthly orders, three sleep modes, zones, four Army pages OK')
    return w


if __name__ == '__main__':
    labels()
    widths = {check(trial) for trial in sys.argv[1:]}
    if len(sys.argv) > 2:
        assert widths == {160, 192}
