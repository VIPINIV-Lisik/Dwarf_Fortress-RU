"""Exercise the embark screens and tutorials in a disposable copy."""
import argparse
import json
import re

from common import W, dec, digest, enc, read
from hd_capture import PROFILES, caption, instructions, verify_profile


def plan(case, profile):
    """Return input for hd_capture.execute. None of these scenarios saves a game."""
    px, py, w, h, tw, th = PROFILES[profile]
    cx = w // 2
    if case == 'expedition':
        world, cmds, _ = plan('embark', profile)
        assert cmds.pop() == 'quit'
        cmds += [
            caption(6, 'Принять'), 'sitepoint 6 6', 'wait 12', 'sitepoint 6 6 click',
            'until setupdwarfgame/Default 800', 'wait 84', caption(27, 'Подготовить экспедицию'),
            'snap ready', 'click 13 27', 'wait 54', caption(5, 'Доступные навыки'),
            'snap dwarves', 'expmeta team dwarves',
        ]
        # Spend only the first resident's ten skill picks. No confirmation
        # of departure, profile saving or direct changes to the game state.
        for i in range(1, 11):
            cmds += [f'click {w-15} {9 if i <= 5 else 12}', 'wait 30',
                     f'snap picked{i}', f'expmeta team picked{i}']
        cmds += [
            'click 44 2', 'wait 48', caption(5, 'Доступные животные'),
            'snap petsFirst', 'petsmeta livestock petsFirst',
            f'click {w-15} 9', 'wait 32', 'snap bought', 'petsmeta livestock bought',
            f'click {w-12} 9', 'wait 32', 'snap returned', 'petsmeta livestock returned', 'quit',
        ]
        return world, cmds, None
    if case == 'intro':
        world, cmds = instructions('Hero', profile == 'Q')
        assert cmds[-2:] == ['snap pets1', 'quit']
        cmds.pop()
        cmds.insert(cmds.index('snap fate') + 1, 'fields baseDestiny')
        cmds += [
            f'click {cx-5} {h-3}', 'wait 26', 'snap ready',
            f'click {cx-9} {h-3}', 'until dungeonmode/Help 1000', 'wait 160',
            caption(20, 'Хорошо'), 'snap opening', 'tutwords openingWords',
            f'click {w-62} 20', 'wait 48', caption(14, 'Сдвиньте камеру'),
            'snap camera', 'tutwords cameraWords', 'quit',
        ]
        return world, cmds, None
    cmds = ['wait 48', 'snap main', f'click {cx-5} {h-31}', 'wait 32', 'snap worlds']
    if case in ('embark', 'edge', 'saline'):
        # The two original edge runs targeted the cell under the grid
        # centre. Its pixel is slightly above and left of centre on QHD.
        edge = case == 'edge'
        if edge:
            centre = east = f'{cx} 34'
        else:
            # Region cells start at the physical window centre and cover
            # 16 pixels. sitepoint adds 4px inside each text cell. Target
            # the same two known regions (8,9) and (10,9) at both widths.
            def at(dx):
                x = (px//2 + dx*16 + tw-5)//tw
                y = (py//2 + 16 + th-5)//th
                return f'{x} {y}'
            centre, east = at(0), at(2)
        point = f'sitepoint {centre}'
        def card(name, position):
            cmd = f'sitecard {name}' if edge else f'sitecard {name} {position}'
            if case == 'embark' and name == 'allowed':
                # The camera points at (168,152). Inspect the first column
                # and the second row, once DF has cleared the button hover.
                cmd += ' 168 153'
            return cmd
        cmds += [
            'picklocal region20701', 'until choose_game_type 800', 'wait 160',
            caption(23, 'Крепость'), 'snap mode',
            f'sitepoint {cx-2} 23', 'wait 12', f'sitepoint {cx-2} 23 click',
            # The focus can switch several seconds before the map renders.
            'until choose_start_site 800', 'wait 120',
            'untilcaption 22 320 ' + ' '.join(map(str, enc('Хорошо'))), 'wait 32',
            'savecheck region20701 30', 'snap landing', 'fields seat',
            f'sitepoint {cx-1} 22', 'wait 12', f'sitepoint {cx-1} 22 click',
            'wait 64' if edge else 'wait 160', 'snap manualMap',
        ]
        if case == 'embark':
            # Inspect the intended region on the first zoom. The edge
            # scenario already checks both rejected terrain and map bounds.
            cmds += [
                f'sitepoint {east}', 'wait 48', card('easternLand', east), 'fields east',
                f'sitepoint {east} click', 'wait 76', 'snap eastZoom', 'fields zoom',
                f'sitepoint {w-47} {h-3}', 'wait 12', f'sitepoint {w-47} {h-3} click',
                'wait 52', point, 'wait 32', card('allowed', centre), 'fields area',
                point+' click', 'wait 68', 'snap warning', 'fields chosenSpot', 'quit',
            ]
            return 20701, cmds, None
        cmds += [
            point, 'wait 48', card('terrain', centre), 'fields centre',
            point+' click', 'wait 76', 'snap zoomed', 'fields zoom',
            f'sitepoint {w-47} {h-3}', 'wait 12', f'sitepoint {w-47} {h-3} click',
            'wait 52', point, 'wait 32', 'snap sizes' if edge else card('sizes', centre), 'fields area',
            point+' click', 'wait 68', 'snap blocked', 'fields blockedSpot',
            # Cancel the rejected site and zoom back out.
            point+' back', 'wait 36', point+' back', 'wait 40', 'snap mapAgain',
        ]
        if edge:
            # Keyboard panning reaches the ocean at the edge of this world.
            cmds += ['key CURSOR_RIGHT', 'wait 16', 'key CURSOR_RIGHT', 'wait 32']
        else:
            cmds += [f'sitepoint {east}', 'wait 32']
        cmds += [
            card('easternLand', east), 'fields east', f'sitepoint {east} click', 'wait 64', 'snap eastZoom',
            f'sitepoint {w-47} {h-3}', 'wait 12', f'sitepoint {w-47} {h-3} click',
            'wait 52', point, 'wait 36', 'snap allowed' if edge else card('allowed', centre),
            point+' click', 'wait 68',
            'snap warning', 'fields chosenSpot', 'quit',
        ]
        return 20701, cmds, None
    if case != 'tutorial':
        raise ValueError(case)
    # The lesson is the top layer. Record the two named tabs unobscured
    # before opening it, then repeat the same menu action within the lesson.
    cmds += [
        f'click {cx-6} {h-31}', 'wait 32', 'snap forts', f'click {cx-6} {h-31}',
        'until dwarfmode/Default', 'wait 200', 'closehelp', 'wait 24',
        'savecheck region1 50', 'snap rFort', 'key D_UNITLIST', 'wait 24', 'closehelp',
        'wait 24', caption(7, 'Жители'), 'snap residents', 'key LEAVESCREEN',
        'wait 32', 'snap beforeTutorial', f'click {w-26} 1', 'wait 40',
        caption(28, 'Карточки'), 'snap menu', 'click 39 28', 'wait 45',
        caption(7, 'Карточки'), 'snap lesson5p0', 'game initial help context_flag START_TUTORIAL_SHEETS',
        'key D_UNITLIST', 'wait 36', 'snap chooseResident', 'click 46 13', 'wait 48',
        'snap unitOpen', 'game opened help context_flag START_TUTORIAL_SHEETS',
        # The help column shrinks from 57 to 32 cells while the unit is
        # visible. Right-click the sheet, clear of the help at the far right.
        f'right {w-70} 20', 'wait 48', 'snap unitClosed',
        'game closed help context_flag START_TUTORIAL_SHEETS',
        f'click {w-62} 27', 'wait 36', 'snap acknowledged',
        'ifkey dwarfmode/Info/CREATURES LEAVESCREEN', 'wait 32', 'snap completed', 'quit',
    ]
    return 91, cmds, None


def check_sheet_lesson(pages, width):
    """Reassemble both guide widths separately from the sheet underneath."""
    first = (
        'Нажмите на существо, предмет или постройку, чтобы узнать подробности. '
        'В карточке жителя видны его потребности, вещи, мысли, связи и многое другое. '
        'Карточку жителя также можно открыть в меню «Существа» > «Жители». '
        'Нажмите на жителя или существо'
    )
    second = first + (
        ' Приостановите игру и спокойно изучите карточку. '
        'Чтобы закрыть карточку, нажмите правую кнопку мыши. Закройте карточку'
    )
    for grid, offset, columns, end, button, text in (
            (pages[0], 89, 57, 21, 'Далее', first),
            (pages[1], 35, 32, 33, 'Далее', second),
            (pages[2], 89, 57, 27, 'Хорошо', second)):
        left = width - offset
        right = left + columns
        assert 'Карточки' in grid[7][left:right]
        assert button in grid[end][left:right], grid[end]
        body = ' '.join(' '.join(line[left:right] for line in grid[11:end]).split())
        assert body == text, body
    assert 'в меню «Существа» > «Жители».' in pages[0][14]
    assert 'Нажмите на жителя или существо' in pages[0][16]


def check_expedition(folder, rows, width):
    """Match the visible roster and prices to DF's live party and animal records."""
    from test_animals import money
    from test_expedition import points
    from test_grammar import lua_init
    _, _, _, tr = lua_init()
    midpoint = width // 2
    ready = rows('ready', 'setupdwarfgame/Default')
    assert 'Начать сразу' in ready[17] and 'Подготовить экспедицию' in ready[27]
    assert 'Самостоятельно выбрать навыки, снаряжение и животных.' in ready[30]

    def records(filename):
        data = [s.split('\t') for s in read(folder / (filename+'.txt')).splitlines()]
        return lambda key, kind: [line[2:] for line in data if line[:2] == [key, kind]]

    team = records('team')
    names = {}
    for spent in range(11):
        key = f'picked{spent}' if spent else 'dwarves'
        screen = rows(key, 'setupdwarfgame/Dwarves')
        (state,) = team(key, 'P')
        start, size, tab, resident, left, budget, total = map(int, state[:7])
        assert (start, tab, resident, left, total) == (0, 0, 0, 10-spent, 70-spent), (key, state)
        assert state[7:] == ['false', '0']
        if not spent:
            initial = budget
        assert budget == initial > 0
        title = 'Доступно '+points(left)+' навыков' if left else 'Все очки распределены'
        assert ' '.join(screen[5].split()) == 'Ваши жители Доступные навыки '+title, screen[5]
        for i in range(7):
            person = screen[9+i*3][14:midpoint]
            name, marker, tail = person.partition(', ')
            assert name and marker and names.setdefault(i, name) == name, (key, person)
            remaining = left if i == 0 else 10
            suffix = 'Навыки'+(f' ({remaining})' if remaining else '')+' Смотреть'
            assert ' '.join(tail.split()).endswith(suffix), (key, person)
        skills = team(key, 'S')
        assert len(skills) == size and [entry[2] for entry in skills[:2]] == ['MINING', 'WOODCUTTING']
        assert [int(r[3]) for r in skills] == [min(5, spent), max(0, spent-5)] + [0]*(size-2)
        for i, (index, _, code, rank) in enumerate(skills[:16]):
            assert int(index) == i
            skill = dec(tr[b'skill_names'][enc(code)])
            level = 'нет опыта' if rank == '0' else 'ур. '+rank
            assert screen[9+i*3][midpoint+8:width-17].strip() == skill+' — '+level, (key, code, rank)

    livestock = records('livestock')
    prices = {}
    labels = {}
    for key, quantity in [('petsFirst', 0), ('bought', 1), ('returned', 0)]:
        screen = rows(key, 'setupdwarfgame/Animals')
        (state,) = livestock(key, 'P')
        start, size, budget, _, _, chosen = map(int, state)
        available = livestock(key, 'A')
        assert (start, size, chosen) == (0, len(available), quantity) and size > 0
        assert [int(r[4]) for r in available] == [quantity]+[0]*(size-1)
        assert livestock(key, 'C') == ([['0', '0', '1']] if quantity else [])
        assert ' '.join(screen[5].split()) == f'Ваши животные Осталось очков: {budget} Доступные животные'
        for i, record in enumerate(available[:16]):
            index, _, _, _, count, species, _, kind, name, _, _, _, sex = record
            label = dec(tr[b'animal_name'](enc(species), int(sex), enc(kind), 0, enc(name)))
            assert int(index) == i and labels.setdefault(i, label) == label and not re.search('[a-zA-Z]', label)
            expected = label+(f' [{count}]' if count != '0' else '')
            line = screen[9+i*3]
            assert line[midpoint+13:width-25].strip() == expected, (key, line, expected)
            price = money(line[width-25:])
            assert prices.setdefault(i, price) == price > 0
            if quantity and not i:
                assert line[14:midpoint-18].strip() == expected and money(line[midpoint-18:midpoint]) == price
            else:
                assert not line[14:midpoint].strip(), (key, line)
        assert budget == initial - quantity*prices[0]
    assert rows('returned', 'setupdwarfgame/Animals') == rows('petsFirst', 'setupdwarfgame/Animals')
    print(folder.name, '7 residents, 10 skill picks,', len(labels), 'prices, selected and returned',
          labels[0], prices[0], 'points')


def check(case, profile, tag):
    assert tag.isalnum() and tag.endswith(profile)
    folder = W / 'screens' / tag
    world, commands, _ = plan(case, profile)
    x, y, w, h, tw, th = PROFILES[profile]
    verify_profile(folder, profile)
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['trial'] == tag and meta['pixels'] == [x, y] and meta['grid'] == [w, h]
    assert meta['cell'] == [tw, th] and meta['world'] == world and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    recorded = read(folder / 'plan.txt').splitlines()
    assert recorded in (commands, ['tilecapture on'] + commands), tag
    status = read(folder / 'status.txt')
    assert 'no display match' not in status and 'STOPPED' not in status

    def rows(name, focus):
        header, *lines = read(folder / (name + '.txt')).splitlines()
        assert header.startswith(f'{w} x {h}  ') and focus in header.split('  ', 1)[1].split('|'), (name, header)
        assert len(lines) == h and all(len(line) <= w for line in lines), name
        return lines

    def fields(name):
        return dict(line.split('\t', 1) for line in read(folder / (name + '.txt')).splitlines())

    if case == 'intro':
        assert 'selected local region20701 ' in status and 'verified region20701 year 30 ' in status
        assert fields('baseDestiny')['want_tutorial'] == 'true'
        names = [rows(name, 'setupadventure')[10:12]
                 for name in ('hero', 'step1', 'sampleApp', 'sampleChar', 'pets1')]
        assert all(pair == names[0] for pair in names) and names[0][0][10:53].strip()
        if (folder / 'pets1Paint.txt').exists():
            from test_hd_creation import check as creator
            creator(tag)
        else:
            from test_adv_ui_fate import check as fate
            assert fate(tag)
        opening = rows('opening', 'dungeonmode/Help')
        camera = rows('camera', 'dungeonmode/Help')
        assert 'Режим приключений' in opening[7] and 'Хорошо' in opening[20]
        assert 'Перед дорогой освоим основы управления.' in ' '.join(opening[11:20])
        assert 'Управление камерой (1 из 3)' in camera[7] and 'Сдвиньте камеру' in camera[14]
        assert 'Далее' in camera[20]
        for name, grid in [('opening', opening), ('camera', camera)]:
            data = read(folder / (name + 'Words.txt')).splitlines()
            assert data[0] in grid[7] and data[1] == 'box\t0\t57', data[:2]
            for entry in data[2:]:
                if entry.startswith('box\t'):
                    break
                _, col, row, word = entry.split('\t', 3)
                if not word:
                    continue
                left, top = int(col), int(row)
                assert 0 <= left < left + len(word) <= 57 and top >= 0, entry
                assert grid[11+top].startswith(word, w-89+left), (name, entry)
        print(tag, 'Режим приключений → Хорошо → Управление камерой → Сдвиньте камеру')
    elif case in ('embark', 'edge', 'saline', 'expedition'):
        assert 'selected local region20701 ' in status and 'verified region20701 year 30 ' in status
        assert 'Крепость' in rows('mode', 'choose_game_type')[23]
        focus = 'choose_start_site'
        prompt = ' '.join(' '.join(rows('landing', focus)).split())
        assert 'Выбор места вручную' in prompt and 'водоносных слоях, солёной воде' in prompt
        # The old QHD edge run still showed the dialog on manualMap. Its
        # next native render (terrain) shows the unobscured region itself.
        if case != 'edge':
            assert 'Хорошо' not in rows('manualMap', focus)[22]
        direct = case in ('embark', 'expedition')
        zoomed = rows('eastZoom' if direct else 'zoomed', focus)
        assert '«В путь»' in zoomed[h-8] and 'В путь' in zoomed[h-3]
        def verify_point(hover, zoom, rx, ry):
            assert (int(hover['neighbor_hover_ax']), int(hover['neighbor_hover_ay'])) == (rx, ry)
            assert zoom['zoomed_in'] == 'true'
            assert (int(zoom['zoom_cent_x']), int(zoom['zoom_cent_y'])) == (16*rx+8, 16*ry+8)

        edge_offset = int(profile == 'Q')
        if not direct:
            assert 'Хорошо' not in rows('terrain', focus)[22]
            centre = fields('centre')
            assert (centre['region_cent_x'], centre['region_cent_y']) == ('8', '8')
            card = ' '.join(line[w-39:].strip() for line in rows('terrain', focus))
            for label in ('Горы', 'Температура:', 'Деревьев нет', 'Окрестности:', 'водоносный слой'):
                assert label in card, (tag, label, card)
            first = (8-edge_offset, 8-edge_offset) if case == 'edge' else (8, 9)
            verify_point(centre, fields('zoom'), *first)
        sizes = rows('allowed' if direct else 'sizes', focus)
        assert '4 x 4' in sizes[4]
        area = fields('area')
        assert area['choosing_embark'] == 'true'
        def rectangle(state, prefix):
            keys = ('sx', 'sy', 'ex', 'ey') if prefix == 'neighbor_hover_mm_' else (
                'startx', 'starty', 'endx', 'endy')
            return tuple(int(state[prefix+k]) for k in keys)

        def warning_at(name, state, expected, salt=False):
            assert state['choosing_embark'] == 'true'
            assert rectangle(state, 'warn_mm_') == expected
            warning = ' '.join(' '.join(rows(name, focus)).split())
            if salt:
                assert 'Выбран участок с солёной водой.' in warning, warning
                assert 'Выжить здесь может быть очень трудно.' in warning, warning
            assert 'Здесь залегает слабый водоносный слой.' in warning, warning
            assert 'Возможно, воду придётся откачивать или вычерпывать.' in warning, warning
            assert 'Принять' in warning and 'Отмена' in warning, warning
            return warning

        forbidden = 'Участок не может целиком состоять из воды или гор.'
        east = fields('east')
        eastern = ' '.join(line[w-39:].strip() for line in rows('easternLand', focus))
        chosen = fields('chosenSpot')
        assert chosen['choosing_embark'] == 'true'
        if direct:
            box = (168, 153, 171, 156)
            assert (east['region_cent_x'], east['region_cent_y']) == ('8', '8')
            assert east['zoomed_in'] == 'false'
            verify_point(east, fields('zoom'), 10, 9)
            verify_point(east, chosen, 10, 9)
            assert rectangle(area, 'neighbor_hover_mm_') == box
            assert 'Каменистая пустошь' in eastern and 'Слабый водоносный слой' in eastern, eastern
            assert 'Рекомендуемый размер' in sizes[9]
            print(tag, warning_at('warning', chosen, box))
            if case == 'expedition':
                check_expedition(folder, rows, w)
            return
        blocked = fields('blockedSpot')
        if case == 'saline':
            # The first FHD trial kept the button hover. Check the actual
            # alternative site and both warnings independently. This is
            # not evidence of an embark on the intended eastern terrain.
            box = (166, 182, 169, 185)
            assert rectangle(area, 'neighbor_hover_mm_') == box
            assert 'Рекомендуемый размер' in sizes[9]
            assert east['zoomed_in'] == 'true' and east['choosing_embark'] == 'false'
            first = warning_at('blocked', blocked, box, True)
            assert warning_at('warning', chosen, box, True) == first
            print(tag, 'alternative site only', box, first)
            return
        assert forbidden in rows('blocked', focus)[9]
        assert blocked['choosing_embark'] == 'true' and blocked['warn_mm_startx'] == '-1'
        if case == 'edge':
            assert (east['region_cent_x'], east['region_cent_y']) == ('16', '8')
            verify_point(east, chosen, 16-edge_offset, 8-edge_offset)
            assert 'Океан умеренного пояса' in eastern
            boundary = 'Выберите участок в пределах карты.'
            assert boundary in rows('allowed', focus)[9]
            assert chosen['warn_mm_startx'] == '-1'
            last = rows('warning', focus)[9].strip()
            assert last == (boundary if profile == 'F' else forbidden), last
            print(tag, 'edge only, before click:', boundary, 'after click:', last)
            return
    else:
        assert 'verified region1 year 50 ' in status
        people = rows('residents', 'dwarfmode/Info/CREATURES')
        assert people[5][7:15] == 'Существа' and people[7][7:13] == 'Жители'
        assert 'Карточки' in rows('menu', 'dwarfmode/Options')[28]
        rows('chooseResident', 'dwarfmode/Info/CREATURES')
        rows('unitOpen', 'dwarfmode/ViewSheets/UNIT/Overview')
        for name, opened, closed in [('initial', 'false', 'false'), ('opened', 'true', 'false'),
                                     ('closed', 'true', 'true')]:
            flags = fields(name)
            assert (flags['OPEN_UNIT_SHEET'], flags['CLOSE_UNIT_SHEET']) == (opened, closed), (name, flags)
        pages = [rows(name, 'dwarfmode/Help') for name in ('lesson5p0', 'unitOpen', 'unitClosed')]
        check_sheet_lesson(pages, w)
        assert 'dwarfmode/Help' not in read(folder / 'acknowledged.txt').splitlines()[0]
        assert 'Карточки' not in rows('completed', 'dwarfmode/Default')[7]
        print(tag, 'Существа → Жители → карточка → правая кнопка → Хорошо')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('embark', 'edge', 'saline', 'expedition', 'tutorial', 'intro'))
    parser.add_argument('profile', choices=PROFILES)
    parser.add_argument('tag')
    args = parser.parse_args()
    check(args.case, args.profile, args.tag)
