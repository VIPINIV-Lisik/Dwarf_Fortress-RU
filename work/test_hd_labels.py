"""Verify the text and tile data for the same 30 captions at two HD sizes.

Run from the project root. To check a repeat recording without editing the
reference table, pass one or more oldTrial=newTrial arguments. Each recording
must include snap, Edge and Paint from the same frame. Coordinates are zero-
based. Bounds are inclusive and y may list repeated occurrences in one frame.
"""

import re
import sys

from common import W, dec, enc, read
from screens import verify_finished, verify_overlay

PROFILES = {
    '1920×1080': (192, 67, '10x16'),
    '2560×1440': (182, 68, '14x21'),
}
TABS = {16, 17, 18, 19}
REPAINTED = TABS | {4, 5, 22, 25, 27}
UNIT_PAGES = {
    'personality': 'Personality/Traits',
    'thoughts': 'Thoughts/Recent',
    'unitLabor': 'Labor/WorkDetails',
    'assignedOnly': 'Labor/WorkDetails',
    'unitWorkshop': 'Labor/Workshops',
    'unitLocations': 'Labor/Locations',
    'unitAnimals': 'Labor/WorkAnimals',
    'allWork': 'Labor/WorkAnimals',
}


def table(name):
    lines = (W / 'testplans' / name).read_text('utf8').splitlines()
    return [line.split('\t') for line in lines[1:]]


def check_run(folder, size):
    verify_finished(folder)
    verify_overlay(folder)
    width, height, font = PROFILES[size]
    log = (folder / 'stdout.log').read_text('utf8', errors='replace')
    windows = re.findall(r'New window size: (\d+x\d+)', log)
    fonts = re.findall(r'Resizing font to (\d+x\d+)', log)
    assert windows and windows[-1] == size.replace('×', 'x'), (folder.name, windows)
    assert fonts and fonts[-1] == font, (folder.name, fonts)
    return width, height


def grid(path, width, height):
    rows = []
    for i, line in enumerate(path.read_text('ascii').splitlines()):
        y, *row = line.split('\t')
        assert int(y) == i and len(row) == width, (path, i, y, len(row))
        rows.append(row)
    assert len(rows) == height, (path, len(rows), height)
    return rows


def read_frame(folder, name, size, focus):
    width, height = check_run(folder, size)
    status = (folder / 'status.txt').read_text('utf8').splitlines()
    assert f'{name} {focus}' in status, ('missing capture', name, focus)
    header, *lines = read(folder / f'{name}.txt').splitlines()
    assert header == f'{width} x {height}  {focus}', (folder.name, name, header)
    assert len(lines) == height and all(len(line) <= width for line in lines), (name, len(lines))
    edges = grid(folder / f'{name}Edge.txt', width, height)
    paints = grid(folder / f'{name}Paint.txt', width, height)
    return [line.ljust(width) for line in lines], edges, paints


def check_row(frame, y, x, caption, half, colour):
    lines, edges, paints = frame
    line = lines[y]
    end = x + len(caption)
    assert line[x:end] == caption, (y, x, caption, line.strip())
    assert (not x or line[x - 1] == ' ') and not line[end:end + 1].strip(), (y, line)
    cells = [tuple(map(int, cell.split(','))) for cell in paints[y]]
    visible = dec(bytes(c if 32 <= c < 256 else 32 for c, *_ in cells))
    assert visible == line, (y, visible.strip(), line.strip())
    for i, ch in enumerate(enc(caption), x):
        symbol, fg, bg, top, bottom = cells[i]
        assert ch == symbol or (ch == 32 and symbol == 0), (i, ch, symbol)
        if ch != 32:
            assert (fg, bg) == (colour, 0), ('colour', i, y, fg, bg)
            assert (top, bottom) == (half or (0, 0)), ('letter height', i, y, top, bottom)
        if half:
            assert int(edges[y][i]) > 0, ('missing tab tile', i, y)


def check_background(frame, native, y, left, right, old):
    """Include the original text's tail, which can run past a button."""
    lines, original, _ = native
    start = lines[y].find(old, max(0, left - len(old) + 1), right + len(old))
    assert 0 <= start <= right and start + len(old) > left, ('native caption', old, lines[y].strip())
    first, end = min(left, start), max(right + 1, start + len(old))
    changed = [i for i in range(first, end) if original[y][i] != frame[1][y][i]]
    assert not changed, ('changed graphic tiles', y, changed)


def check_need(frame, native, y, x, caption, colour):
    """The same need can appear at another row or with a different intensity."""
    def need(line):
        return line[:x].rstrip().rsplit('  ', 1)[-1].strip()

    line = frame[0][y]
    name = need(line)
    candidates = [i for i, raw in enumerate(native[0]) if raw[x:].strip().endswith(' нужда')]
    assert name and candidates, ('no need labels', y)
    same = [i for i in candidates if need(native[0][i]) == name]
    assert len(same) <= 1, ('ambiguous need', name)
    if same and native[0][same[0]][x:].strip() == caption:
        other = same[0]
        check_row(native, other, x, caption, None, colour)
        assert frame[1][y][x:] == native[1][other][x:], ('need graphics', y, name)
        return True
    # Compare only the invariant blank margin when the generated heroes
    # differ. Another need with the same intensity would be a false match.
    start = max([len(line.rstrip())] + [len(native[0][i].rstrip()) for i in candidates])
    assert x < start < len(line), ('missing right margin', y)
    assert all(frame[1][y][start:] == native[1][i][start:] for i in candidates), ('need margin', y)
    return False


def occurrences(n, recorded, lines, x, caption, repeated_trial):
    rows = [int(y) for y in recorded.split(',')]
    if n in (3, 30):
        hits = [y for y, line in enumerate(lines) if line.startswith(caption, x)]
        # A newly generated hero can have a different set of needs.
        if n == 30 and repeated_trial:
            assert hits, 'the new character does not display Moderate Need'
            return hits
        assert hits == rows, ('repeated captions', rows, hits)
    return rows


def recordings(n, name, focus):
    yield name, focus
    if n == 22:
        # The same status remains in the header across tab changes.
        for page, suffix in UNIT_PAGES.items():
            yield page, 'dwarfmode/ViewSheets/UNIT/' + suffix
    elif n == 25:
        # A later frame guards against the short fallback reappearing.
        yield 'stopped', focus


def span(row, x):
    """Inclusive limits of the continuous graphic or colour under x."""
    left = right = x
    while left and row[left - 1] == row[x]:
        left -= 1
    while right + 1 < len(row) and row[right + 1] == row[x]:
        right += 1
    return left, right


def bordered(row, left, right, caps=1):
    """DF has a repeated centre tile and one or two distinct tiles per end."""
    tiles = list(map(int, row[left:right + 1]))
    centre = tiles[caps]
    assert centre > caps and tiles == (
        list(range(centre - caps, centre))
        + [centre] * (len(tiles) - 2 * caps)
        + list(range(centre + 1, centre + caps + 1))
    ), ('broken frame', left, right, tiles)


def check_bounds(n, frame, y, x, left, right):
    lines, edges, paints = frame
    if n <= 15:
        # A visible caption may have replaced the centre and right edge of
        # the button. Compare all three rows, including the painted one.
        for at in (y - 1, y, y + 1):
            bordered(edges[at], left, right)
    elif n in TABS:
        for at in (y, y + 1):
            bordered(edges[at], left, right, caps=2)
    elif n in (20, 21):
        # Construction icons and their titles share the same teal strip.
        colours = [cell.partition(',')[2] for cell in paints[y]]
        assert colours[x].startswith('3,0,') and span(colours, x) == (left, right)
    elif n == 22:
        # The portrait is immediately to the left and the action icon to
        # the right. Repainting the status must leave the panel intact.
        for at in (y - 1, y, y + 1):
            assert span(edges[at], x) == (left, right), ('status background', at, span(edges[at], x))
    elif n in (23, 24, 26):
        bordered(edges[y], left, right)
    elif n == 25:
        # Column immediately before the "Done" button. Its top edge is two
        # rows above the help text and gives an independent background sample.
        assert span(edges[y - 2], x) == (left + 1, right)
        assert edges[y][left:right + 1] == edges[y - 2][left:right + 1], 'departure hint background'
        assert 'Готово' in lines[y - 1][right + 1:], 'missing departure button'
    elif n == 27:
        # The cart caption is between the track icon and the weight control.
        # Check its neighbour as well as the caption's own background.
        assert right == span(edges[y + 1], x)[1] and x == left
        assert edges[y][left:right + 1] == edges[y + 1][left:right + 1], 'cart background'
        bordered(edges[y], right + 1, right + 3)
    elif n == 28:
        # The four-tile filter icon is adjacent to the text in the cargo row.
        assert left == x and span(edges[y], x)[1] == right
        assert len(set(edges[y][right + 1:right + 5])) == 4, 'cargo filter icon'
    elif n == 29:
        # The equipment points counter follows the last "Add hero" button.
        icons = [i for i, tile in enumerate(edges[y][:x]) if int(tile) > 255]
        assert icons and left == icons[-1] + 1 and right == len(lines[y]) - 1
    elif n == 30:
        # Need strength occupies the final green text column, without a box.
        colours = [cell.partition(',')[2] for cell in paints[y]]
        first, last = span(colours, x)
        assert first == left == x and colours[x].startswith('2,0,')
        assert right == len(lines[y]) - 1 and not lines[y][last + 1:].strip()
    else:
        raise AssertionError(('geometry not measured', n))


def check(replacements):
    captions = {int(n): (old, new) for n, _, _, old, new in table('labels115.tsv')}
    # Unlike other shared captions, the hint has a shorter native fallback
    # in the current dictionary than in the original five-size comparison.
    captions[25] = ('Достаточно одного.', captions[25][1])
    assert set(captions) == set(range(1, 31))
    expected = {(n, size) for size in PROFILES for n in captions}
    seen, visited, failures = set(), set(), []
    needs = {size: [] for size in PROFILES}
    for num, size, source, focus, row, start, lo, hi, fg, ref in table('positions-hd.tsv'):
        n, x, left, right, colour = map(int, (num, start, lo, hi, fg))
        pair = n, size
        assert pair in expected and pair not in seen, ('unexpected or duplicate', pair)
        seen.add(pair)
        trial, name = source.split('/')
        visited.add(trial)
        folder = W / 'screens' / replacements.get(trial, trial)
        try:
            old, cap = captions[n]
            assert ref != '-' and ref != trial, ('native reference', ref)
            width, height, _ = PROFILES[size]
            assert 0 <= left <= x <= x + len(cap) - 1 <= right < width, (x, cap, left, right)
            for name, view in recordings(n, name, focus):
                frame = read_frame(folder, name, size, view)
                visited.add(ref)
                baseline = W / 'screens' / replacements.get(ref, ref)
                assert baseline != folder, ('same capture used twice', folder)
                native = read_frame(baseline, name, size, view)
                for y in occurrences(n, row, frame[0], x, cap, trial in replacements):
                    assert 0 <= y < height, (y, height)
                    check_row(frame, y, x, cap, (1, 0) if n in TABS else None, colour)
                    if n in TABS:
                        check_row(frame, y + 1, x, cap, (0, 1), colour)
                    check_bounds(n, frame, y, x, left, right)
                    if n == 30:
                        needs[size].append(check_need(frame, native, y, x, cap, colour))
                    else:
                        check_background(frame, native, y, left, right, old if n in REPAINTED else cap)
                        if n in TABS:
                            check_background(frame, native, y + 1, left, right, old)
        except (AssertionError, OSError, IndexError, ValueError, RuntimeError) as err:
            failures.append(f'{num} {size} {folder.name}/{name}: {err}')
    assert replacements.keys() <= visited, ('unknown source', replacements.keys() - visited)
    missing = expected - seen
    if missing:
        failures.append(f'Missing recordings: {sorted(missing)}')
    if failures:
        raise AssertionError('\n'.join(failures))
    print('HD captions: 30/30 at 1920x1080 and 30/30 at 2560x1440. Text, tile bounds and tab halves OK.')
    for size, pairs in needs.items():
        print(size, 'need backgrounds:', sum(pairs), 'matched by name and strength,',
              len(pairs) - sum(pairs), 'fixed margin only (different characters)')


if __name__ == '__main__':
    aliases = {}
    for arg in sys.argv[1:]:
        old, new = arg.split('=')
        assert old.isalnum() and new.isalnum() and old not in aliases, arg
        aliases[old] = new
    check(aliases)
