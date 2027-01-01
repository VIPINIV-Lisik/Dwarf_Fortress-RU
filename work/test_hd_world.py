"""Verify the world setup menu in both layouts, including every parameter."""
import json
import os
import re
import sys

from common import W, BUILD, digest, enc, read, rows
from hd_capture import PROFILES, caption, verify_profile
from test_grammar import lua_init
from test_hd_labels import grid, check_row
from test_worldgen import check as parameter_check

HABITATS = (
    'В этом мире они тоже вымерли.',
    'Они водятся только на диких островах и в очень маленьких диких биомах.',
    'Они встречаются только в нетронутой глуши.',
    'Их можно встретить в любой глуши.',
    'Многие народы держат их как питомцев или используют в хозяйстве.',
)
YOUNG = 'В таком молодом мире часть возможностей игры будет недоступна.'


def replay_buttons():
    """Repaint real first-launch captions without touching the welcome box."""
    lua, _, grammar, _ = lua_init()
    if os.environ.get('DF_RU_TEST_BUILT_LUA') == '1':
        source = read(BUILD/'hack/scripts/ru-view.lua')
    else:
        source = (W/'adaptation/ru-view.lua').read_text('utf8')
    fragment = source[source.index('local welcome\n'):source.index('-- The native construction UI')]
    factory = lua.execute(enc(
        'return function(G,screen,text,paint)\n' +
        fragment.replace("'df-ru/", "'work/build/df-ru/") +
        'return creation_menu end'))
    for profile, (_, _, w, h, _, _) in PROFILES.items():
        base = W/'screens'/('liveWorld3'+profile)
        original = [enc(row.ljust(w)) for row in read(base/'welcome.txt').splitlines()[1:]]
        expected = [enc(row.ljust(w)) for row in read(base/'basic.txt').splitlines()[1:]]
        for modal in (False, True):
            current = original.copy()
            if not modal:
                # The modal hides the fourth and fifth columns through y=25.
                for y in range(4, 26):
                    current[y] = expected[y]
            def text(x, y, n):
                return current[y][x:x+n]
            def paint(x, y, old, val, sx=None, sy=None):
                if old == val:
                    return
                assert text(x,y,len(old)) == old, (x, y, old)
                style = text(x if sx is None else sx, y if sy is None else sy, 1)
                assert style.strip(), (profile, x, y, 'colour sampled from empty cell')
                new = val.ljust(len(old))
                if modal and y <= 25:
                    assert x+len(new) <= w//2-31, (profile, x, y, 'modal overwritten')
                current[y] = current[y][:x] + new + current[y][x+len(new):]
            def body(pen, x, y, value, flag):
                assert modal and 11 <= y <= 18 and x == w//2-29
                assert text(x, y, 57) == value
            screen = lua.table()
            screen[b'readTile'] = lambda *args: lua.table()
            screen[b'paintString'] = body
            paint_menu = factory(grammar, screen, text, paint)
            paint_menu(w, h)
            after = current.copy()
            paint_menu(w, h)
            assert current == after
            for y in (14, 19, 24, 29, 39):
                end = w//2-31 if modal and y <= 25 else w
                assert current[y][:end] == expected[y][:end], (profile, y, current[y])
                if end < w:
                    assert current[y][end:] == original[y][end:]
            assert text(w-45, h-4, 17) == enc(' Подробный режим ')
    print('First launch, normal setup, colour source and second paint checked in both layouts')


def check_buttons(folder, w, h):
    baseline = read(folder/'basic.txt').splitlines()[1:]
    for name in ('welcome', 'basic', 'postClick', 'basicAgain'):
        lines = [row.ljust(w) for row in read(folder/f'{name}.txt').splitlines()[1:]]
        frame = lines, grid(folder/f'{name}Edge.txt', w,h), grid(folder/f'{name}Paint.txt', w,h)
        for y in range(4, 40, 5):
            end = w//2-31 if name == 'welcome' and y <= 25 else w
            assert lines[y][:end] == baseline[y].ljust(w)[:end], (name, y, lines[y])
            for match in re.finditer(r'\S(?:\S| (?=\S))*', lines[y][:end]):
                check_row(frame, y, match.start(), match.group(), None, 7)
        check_row(frame, h-4, w-44, 'Подробный режим', None, 7)
        edge = frame[1][h-4][w-45:w-28]
        assert edge[0] != edge[-1] and len(set(edge[1:-1])) == 1


def meanings():
    for file in ('dictionary', 'exe_dict'):
        values = dict(rows(file, BUILD))
        for i, en in enumerate((
                'They are extinct in this world as well.',
                'They live only on savage islands and very small savage biomes.',
                'They are only found in the untamed wilds.',
                'They can be found in any wilderness.',
                'Many civilizations keep them as pets and work animals.')):
            assert values[en] == HABITATS[i], (file, en, values[en])
        assert values['In such a young world certain game elements will not be available.'] == YOUNG


def plan(case, profile):
    assert case == 'world'
    _, _, w, h, _, _ = PROFILES[profile]
    middle = w//2
    cmds = [
        'wait 42', 'snap title', f'click {middle-2} {h-31}', 'until new_region/Basic',
        caption(22, 'Хорошо', 200), 'wait 125', 'snap welcome',
        'dismisswelcome ' + ' '.join(map(str, enc('Хорошо'))), 'wait 40', 'hover 9 4',
        f'untiltile {middle-3} 22 clear 22', caption(14, 'Умеренно'), 'wait 32',
        'snap basic', 'click 9 9', 'wait 32', 'snap young',
    ]
    for i in range(len(HABITATS)):
        cmds += [f'click {9+22*i} 34', 'wait 36', f'snap habitat{i}']
    cmds += [
        'click 98 9', 'wait 32', 'snap postClick', f'click {w-40} {h-4}',
        'until new_region/Advanced 120', caption(10, 'Задать свой код мира'),
        'wait 32', 'snap advanced',
    ]
    for pos in [*range(0, 175, 14), 175]:
        cmds += [f'scrollgen {pos}', 'wait 20', f'snap p{pos}', f'geninfo paramList p{pos}']
    cmds += ['scrollgen 0', 'wait 22', 'snap back', f'click {w-40} {h-4}',
             'until new_region/Basic 180', caption(14, 'Умеренно'), 'wait 32',
             'snap basicAgain', 'quit']
    return 0, cmds, None


def heading_check(folder, profile):
    _, _, w, h, _, _ = PROFILES[profile]
    grid = {}
    for name in ('basic', 'postClick', 'advanced', 'p0', 'back', 'basicAgain'):
        lines = read(folder / (name+'.txt')).splitlines()
        simple = name in ('basic', 'postClick', 'basicAgain')
        focus = 'new_region/Basic' if simple else 'new_region/Advanced'
        assert lines[0].startswith(f'{w} x {h}  {focus}'), (folder, name, lines[0])
        a = grid[name] = lines[1:]
        expected = ['Создать мир', 'Подробный режим' if simple else 'Простой режим', 'В главное меню']
        assert re.split('  +', a[h-4].strip()) == expected, (folder, name, a[h-4])
        if simple:
            for i, label in enumerate(('Размер карты мира', 'Длительность истории', 'Число цивилизаций',
                                       'Наибольшее число поселений', 'Число чудовищ', 'Дикость природы',
                                       'Вымершие существа реального мира', 'Запасы минералов')):
                assert a[2+5*i].strip().startswith(label), (folder, name, i, a[2+5*i])
        else:
            assert a[2].strip() == 'Выберите готовый набор параметров мира или создайте свой.'
            assert re.split('  +', a[3].strip()) == ['Новый набор', 'Записать', 'Открыть']
            assert a[6].strip().endswith('Удалить') and 'Копия' in a[6]
    for i in range(8):
        y = 4+5*i
        assert grid['basic'][y] == grid['postClick'][y] == grid['basicAgain'][y], (folder, y)
    for y in range(10, 59, 3):
        assert grid['p0'][y] == grid['back'][y], (folder, y)
    assert YOUNG in read(folder/'young.txt') and YOUNG not in read(folder/'postClick.txt')
    for i, expected in enumerate(HABITATS):
        area = read(folder/f'habitat{i}.txt').splitlines()[33]
        assert area.strip() == 'Вымершие существа реального мира   ' + expected, (i,area)


def check(case, profile, tag):
    assert case == 'world' and tag.endswith(profile)
    folder = W/'screens'/tag
    verify_profile(folder, profile)
    meta = json.loads((folder/'profile.json').read_text('utf8'))
    assert meta['world'] == 0 and meta['trial'] == tag and meta['verified_files'] == 0
    assert meta['plan_sha256'] == digest(folder/'plan.txt')
    heading_check(folder, profile)
    check_buttons(folder, *PROFILES[profile][2:4])
    ok, labels, values = parameter_check(tag)
    assert ok
    return labels, values, meta['build_sha256'], meta['test_sha256']


if __name__ == '__main__':
    meanings()
    replay_buttons()
    for profile, (_, _, w, h, _, _) in PROFILES.items():
        _, commands, _ = plan('world', profile)
        assert all(c.isascii() for c in commands) and commands[-1] == 'quit'
        assert sum(c.startswith('geninfo ') for c in commands) == 14
        for cmd in commands:
            if cmd.startswith(('click ', 'hover ')):
                x, y = map(int, cmd.split()[1:])
                assert 0 <= x < w and 0 <= y < h
    if sys.argv[1:]:
        full, quad = sys.argv[1:]
        assert check('world', 'F', full) == check('world', 'Q', quad)
        print('All labels, settings, and values agree between both profiles.')
