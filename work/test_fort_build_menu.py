"""fortBuildMenu, fortControls and optionally the same menu run before the edit."""
import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_fort_controls import check_keys
from test_fort_production import fields, screen

PAGES = ('root', 'furn', 'ports', 'chains', 'military', 'machine', 'snares',
         'construct', 'workshops', 'clothing', 'farms', 'furnaces')
SELECTIONS = {
    'Cage': ('CAGE', 28, -1), 'Trap': ('TRAP_CAGE', 23, 2), 'Chain': ('CHAIN', 27, -1),
    'Stone': ('TRAP_STONE', 23, 3), 'Spikes': ('TRAP_SPIKE', 31, -1),
    'Bars': ('BARS_VERTICAL', 38, -1), 'Track': ('CONSTRUCTION_TRACK', 34, 21),
    'Catcher': ('KENNEL', 13, 18), 'Loom': ('WORKSHOP_LOOM', 13, 16),
    'Mill': ('WORKSHOP_MILLSTONE', 13, 22),
}
PREFIX = 'HOTKEY_BUILDING_'


def choices(p, localized=True):
    verify_finished(p)
    verify_overlay(p)
    width = int(read(p/'main.txt').split()[0])
    layout, captions = {}, {}
    for stem in PAGES:
        rows = screen(p, stem)
        assert read(p/(stem+'.txt')).splitlines()[0].endswith('dwarfmode/Building')
        expected = {}
        next_left = None
        for record in read(p/('grid'+stem+'.txt')).splitlines():
            kind, *data = record.split('\t')
            if kind == 'page':
                page, category, hidden, columns, height, size, offset, top, total = map(int, data)
                assert offset == 0 and hidden in (0, 1)
                # The root menu becomes a narrow strip in three submenus
                # at 1280x800. It is still expanded at 1920x1080.
                if page == 0:
                    left = width//2-total//2+1
                else:
                    assert next_left is not None, (stem, 'missing root page', page)
                    left = next_left
                next_left = left + (11 if hidden else columns * size + 1)
                layout[stem, page] = (category, hidden, columns, height, offset, top)
                continue
            assert kind == 'button' and int(data[0]) == page
            j = int(data[1])
            action = tuple(data[2:-1])  # category, type, subtype, custom ID, key ID and action name
            layout[stem, page, j] = action
            if hidden:
                continue
            col, row = divmod(j, height)
            assert col < columns
            x, y = left+col*size, top+4+row*3
            label = re.split('  +', rows[y][x:])[0]
            assert label and re.fullmatch('[А-Яа-яЁё /-]+', label), (stem, x, y, label)
            assert label == captions.setdefault(action, label), (stem, action, label)
            expected.setdefault(y, []).append((x, label))
        # Verify the full rendered rows, including left and right neighbours.
        for y, items in expected.items():
            output = ''
            for x, label in sorted(items):
                assert x >= len(output)+2 and x+len(label) <= width, (stem, y, label)
                output = output.ljust(x)+label
            assert rows[y].rstrip() == output, (stem, y, rows[y], output)
    assert len(captions) == 104
    if localized:
        assert len(set(captions.values())) == 104 and all('/' not in v for v in captions.values())
    return width, layout, captions


def selections(p, actions):
    result = {}
    for stem, (key, kind, subtype) in SELECTIONS.items():
        native = actions[PREFIX+key]
        assert tuple(map(int, native[1:3])) == (kind, subtype)
        gestures = [stem, stem+'Key'] if stem in ('Catcher', 'Loom', 'Mill') else [stem]
        for tag in gestures:
            view = fields(p, 'selected'+tag)
            assert read(p/('select'+tag+'.txt')).splitlines()[0].endswith('Building/Placement')
            assert read(p/('after'+tag+'.txt')).splitlines()[0].endswith('dwarfmode/Default')
            assert (int(view['bb_placement_type']), int(view['bb_placement_subtype'])) == (kind, subtype)
            place = fields(p, 'place'+tag)
            assert (place['stage'], int(place['building_type']), int(place['building_subtype'])) == ('1', kind, subtype)
            assert place == result.setdefault(stem, place)
    return result


def check_trial(arg):
    names = arg.split(':')
    assert len(names) in (2, 3) and all(t.isalnum() for t in names)
    p, settings, *previous = [W/'screens'/t for t in names]
    width, layout, captions = choices(p)
    verify_finished(settings)
    verify_overlay(settings)
    assert int(read(settings/'main.txt').split()[0]) == width
    keys = check_keys(settings, None)
    actions = {a[-1]: a for a in captions if a[-1].startswith(PREFIX)}
    assert len(actions) == 100
    assert {k for k in keys if k.startswith(PREFIX)} == actions.keys()
    for key, action in actions.items():
        label = captions[action]
        assert keys[key][0] == 'Строительство — '+label.lower(), (key, label, keys[key])
    assert captions[actions[PREFIX+'CAGE']] == 'Клетка'
    assert captions[actions[PREFIX+'TRAP_CAGE']] == 'Ловушка с клеткой'
    assert captions[actions[PREFIX+'KENNEL']] == 'Мастерская крысолова'
    assert captions[actions[PREFIX+'WORKSHOP_LOOM']] == 'Ткацкий станок'
    chosen = selections(p, actions)
    if previous:
        before, = previous
        old_width, old_layout, old_captions = choices(before, False)
        assert old_width == width and old_layout == layout
        assert read(p/'plan.txt') == read(before/'plan.txt')
        assert selections(before, actions) == chosen
        print(p.name, sum(label != old_captions[a] for a, label in captions.items()), 'changed titles')
    print(p.name, width, 'columns, 12 pages, 104 distinct commands, 100 matching key labels and 13 selections OK')


if __name__ == '__main__':
    assert len(sys.argv) > 1, 'Expected fortBuildMenu:fortControls[:baseline] for each resolution'
    for argument in sys.argv[1:]:
        check_trial(argument)
