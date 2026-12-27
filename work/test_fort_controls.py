"""Verify the fortress shortcut list, designations and map points in world 91.

Pass current trial names; a name followed by :baseline also checks the game's
pre-translation action IDs, assigned keys or designation state for that route.
"""
import re
import sys
from common import W, read
from screens import verify_overlay


def lines(folder, stem):
    return read(folder/(stem+'.txt')).split('\n')


def fields(folder, stem):
    return dict(row.split('\t', 1) for row in lines(folder, stem) if row)


def check_keys(folder, before):
    seen = {}
    for category, expected in [('fort', 103), ('build', 100)]:
        keys = [row.split('\t') for row in lines(folder, category+'Keys') if row]
        assert len(keys) == expected
        if before:
            assert lines(folder, category+'Keys') == lines(before, category+'Keys')
        labels = {}
        for page in folder.glob(category+'[0-9]*.txt'):
            start = int(fields(folder, 'st'+page.stem)['keybinding_scroll_position_key'])
            screen = lines(folder, page.stem)
            assert screen[0].endswith('title/Settings')
            previous = lines(before, page.stem) if before else None
            for y in range(7, int(screen[0].split()[2])-5, 3):
                i = start+(y-7)//3
                if i >= len(keys):
                    break
                row = screen[y+1]
                label = row[27:81].strip()
                assert label and re.search('[а-яёА-ЯЁ]', label) and not re.search('[a-zA-Z]|\\.\\.\\.', label), (i, label)
                assert label == labels.setdefault(i, label), (page, i, label)
                # The key, repeat mode and add-binding controls start to the right.
                if previous:
                    assert row[81:] == previous[y+1][81:], (page, i)
        assert len(set(labels.values())) == len(labels) == expected, (category, len(labels))
        for i, (_, _, action, _, binding) in enumerate(keys):
            seen[action] = labels[i], binding
    assert len(seen) == 203
    for i in range(16):
        slot = seen['D_HOTKEY'+str(i+1)]
        assert slot == ('Карта — быстрый переход '+str(i+1), ('Shift+' if i >= 8 else '')+'F'+str(i%8+1))
    for action, label in [
        ('WORKSHOP_LAVAMILL', 'магмовая кузница'), ('WORKSHOP_METALSMITH', 'кузница'),
        ('MACHINE_AXLE_HORIZONTAL', 'горизонтальный вал'), ('MACHINE_ROLLERS', 'роликовые конвейеры'),
        ('CONSTRUCTION_FORTIFICATION', 'бойница'), ('CONSTRUCTION_TRACK_STOP', 'путевой упор'),
        ('FURNACE_SMELTER', 'плавильня'), ('FURNACE_SMELTER_LAVA', 'магмовая плавильня'),
        ('FURNACE_GLASS', 'стеклоплавильня'), ('FURNACE_GLASS_LAVA', 'магмовая стеклоплавильня'),
        ('FURNACE_KILN', 'печь для обжига'), ('FURNACE_KILN_LAVA', 'магмовая печь для обжига'),
    ]:
        assert seen['HOTKEY_BUILDING_'+action][0] == 'Строительство — '+label, action
    assert seen['DESIGNATE_MINE_MODE_AUTO'][0] == 'Разметка — добывать руду и самоцветы по всей жиле'
    assert seen['DESIGNATE_PRIORITY_UP'][0] == 'Разметка — увеличить номер приоритета'
    assert seen['DESIGNATE_PRIORITY_DOWN'][0] == 'Разметка — уменьшить номер приоритета'
    return seen


def check_designations(folder, before):
    entries = [line.split()[0] for line in lines(folder, 'status') if 'dwarfmode/Designate/' in line]
    assert len(entries) == 66
    labels = {}
    for tag in entries:
        view = lines(folder, tag)
        label = view[10].strip()
        assert label and len(label) <= 52 and not re.search('[A-Za-z]|\\.\\.\\.', label), (tag, label)
        labels[tag] = label
        if before:
            assert view[0] == lines(before, tag)[0]
            assert lines(folder, 'a'+tag) == lines(before, 'a'+tag), tag
    assert len(set(labels.values())) == 48
    for tag, text in [('dig1', 'Выкопать лестницу'), ('dig14', 'Утвердить план раскопок'),
                      ('dig15', 'Перенести работы в план раскопок'), ('dig19', 'План — выкопать лестницу'),
                      ('dig23', 'План — добывать руду и самоцветы по всей жиле'),
                      ('chop2', 'Утвердить план вырубки'), ('gather2', 'Утвердить план сбора растений'),
                      ('smooth2', 'План — высечь рельсы в полу'), ('smooth11', 'Прорезать бойницы в стенах'),
                      ('items0', 'Снять запрет с предметов и построек'),
                      ('items5', 'Отменить отправку на свалку'), ('traffic0', 'Предпочитать этот путь'),
                      ('traffic3', 'Избегать этого участка'), ('erase', 'Отменить разметку работ')]:
        assert labels[tag] == text, (tag, labels[tag])
    for i in range(4):
        assert fields(folder, 'adig'+str(i+6))['mine_mode'] == str(i)
    for i, value in [(11, '4000'), (12, '5000'), (13, '4000')]:
        assert fields(folder, 'adig'+str(i))['priority'] == value
    assert lines(folder, 'bookmarks')[15].strip() == 'Высота 52, координаты 90, 124'
    assert lines(folder, 'bookmarks')[16].strip() == 'Клавиша — F1'
    return labels


def check_furnaces(folder, before):
    result = {}
    for tag, item, subtype in [('forge', 13, 5), ('hotforge', 13, 6), ('namedForge', 13, 6),
                               ('wood', 5, 0), ('smelter', 5, 1), ('glass', 5, 2), ('kiln', 5, 3),
                               ('smelterlava', 5, 4), ('glasslava', 5, 5), ('kilnlava', 5, 6)]:
        assert lines(folder, tag)[0].endswith('dwarfmode/Building/Placement'), tag
        values = fields(folder, 'meta'+tag)
        key = (int(values['bb_placement_type']), int(values['bb_placement_subtype']))
        assert key == (item, subtype), (tag, key)
        if before:
            assert fields(before, 'meta'+tag) == values
        result[tag] = key
    assert result['hotforge'] == result['namedForge']
    return result


def check_map(folder, before):
    result = {}
    for start in [0, 7, 9]:
        screen = lines(folder, 'book'+str(start))
        assert screen[0].endswith('dwarfmode/Hotkey')
        for row in range(7):
            slot = start+row
            key = ('Shift+' if slot >= 8 else '')+'F'+str(slot%8+1)
            text = screen[16+row*6].strip()
            assert text == 'Клавиша — '+key, (slot, text)
            assert result.setdefault(slot, text) == text
    assert len(result) == 16
    assert fields(folder, 'slotSecond')['cmd'] == '-1'
    first = fields(folder, 'slotFirst')
    named = fields(folder, 'slotNamed')
    assert fields(folder, 'editing')['entering_name'] == 'true'
    # DF retains the type of the last prompt. The selected slot controls
    # whether the confirmation is still active.
    pending = fields(folder, 'clearOpen')
    assert pending['confirming_deletion'] == 'true' and pending['confirming_slot'] == '1'
    assert fields(folder, 'afterKeep')['confirming_slot'] == '-1'
    # The second point is the centre of the current viewport. Its coordinates
    # vary by resolution. DF displays one-based map positions.
    mapped = fields(folder, 'slotMapped')
    x, y = (89, 123) if lines(folder, 'main')[0].startswith('160 ') else (96, 126)
    assert mapped == {**first, 'name': '', 'x': str(x), 'y': str(y)}
    assert named == {**mapped, 'name': 'Hotkey: F9'}
    assert named == fields(folder, 'slotKept') == fields(folder, 'slotFinal')
    for stem in ('mapped', 'edit', 'typed', 'named', 'clear', 'kept', 'repointed'):
        screen = lines(folder, stem)
        assert screen[21].strip() == f'Высота 52, координаты {x+1}, {y+1}', stem
        assert screen[22].strip() == 'Клавиша — F2', stem
        if stem in ('named', 'kept', 'repointed'):
            assert screen[19].strip() == 'Hotkey: F9', stem
    if before:
        for stem in ('slotFirst', 'slotSecond', 'slotNamed', 'slotKept', 'slotFinal'):
            assert fields(folder, stem) == fields(before, stem)
    return result


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    before = W/'screens'/old if old else None
    for root in [folder, before] if before else [folder]:
        verify_overlay(root)
        status = read(root/'status.txt')
        assert status.rstrip().endswith('test finished') and 'ERROR' not in status, root
    if before:
        assert lines(folder, 'plan') == lines(before, 'plan')
    width = int(lines(folder, 'main')[0].split()[0])
    for key, check in [('fortKeys', check_keys), ('dig', check_designations),
                       ('hotforge', check_furnaces), ('slotSecond', check_map)]:
        if (folder/(key+'.txt')).is_file():
            result = check(folder, before)
            print(f'{name}: {check.__name__}, {width} columns, {len(result)} entries OK')
            return key, width, result
    raise AssertionError('Unknown test plan '+name)


if __name__ == '__main__':
    by_route = {}
    for trial in sys.argv[1:]:
        route, columns, data = check_trial(trial)
        by_route.setdefault(route, {})[columns] = data
    for versions in by_route.values():
        if len(versions) > 1:
            assert set(versions) == {160, 192} and versions[160] == versions[192]
