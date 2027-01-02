"""Verify three archived interface sizes or run the optional UHD audit."""
import argparse
from pathlib import Path
import re

from common import W, enc, read
from screens import read_plan, verify_finished, verify_overlay

GRIDS = {'S': '160 x 60', 'W': '192 x 67', 'Q': '182 x 68'}
AREAS = ('Fortress', 'Shop', 'Story', 'Hero')


def verify_pixels(folder, expected):
    # Auto-scaling can give a larger window fewer columns. Read the actual
    # viewport from the running game as well as checking each text grid.
    fields = dict(line.split('\t', 1) for line in read(folder / 'geometry.txt').splitlines() if '\t' in line)
    pixels = tuple(int(fields['screen_pixel_' + axis]) for axis in 'xy')
    assert pixels == expected, (folder.name, pixels)


def screen(folder, name, grid, focus, *labels):
    header, *lines = read(folder / (name + '.txt')).split('\n')
    assert header.startswith(f'{grid}  {focus}'), (folder.name, name, header)
    for label in labels:
        assert any(label in row for row in lines), (folder.name, name, label)
    return lines


def tab(folder, name, grid, focus):
    lines = screen(folder, name, grid, 'dwarfmode/ViewSheets/BUILDING/Workshop/Carpenters/' + focus,
                   'Плотницкая мастерская', 'Задачи', 'Рабочие', 'Заказы')
    edges = (folder / (name + 'Edge.txt')).read_text('ascii').splitlines()
    paint = (folder / (name + 'Paint.txt')).read_text('ascii').splitlines()
    rows = [y for y, row in enumerate(lines) if 'Рабочие' in row]
    assert len(rows) == 2 and rows[1] == rows[0] + 1, (name, rows)
    # Both halves of every glyph must occupy the flat tile in the middle
    # of the tab. The numeric tile IDs change with the selected tab.
    label = enc('Рабочие')
    for half, y in enumerate(rows):
        x = lines[y].index('Рабочие')
        tiles = edges[y].split('\t')[1:]
        cells = paint[y].split('\t')[1:]
        assert 0 < x < x + len(label) < len(tiles)
        assert len(set(tiles[x:x+len(label)])) == 1, (folder.name, name, 'overlap')
        assert tiles[x-1] != tiles[x] != tiles[x+len(label)]
        for offset, char in enumerate(label):
            code, _, _, top, bottom = map(int, cells[x+offset].split(','))
            assert (code, top, bottom) == (char, 1-half, half), (folder.name, name, offset)
    if focus == 'Workers':
        assert any('Эта мастерская доступна всем.' in row for row in lines)


def measure(status, focus):
    samples = re.findall(r'^frameprobe (\d+) steps (\d+) ms (\d+) draws (\d+) ms [\d,.]+ gfps (.*)$',
                         status, re.M)
    assert len(samples) == 2, samples
    frames = duration = 0
    for steps, elapsed, draws, ms, actual in samples:
        assert actual.startswith(focus) and min(map(int, (steps, elapsed, draws, ms))) > 0, actual
        frames += int(draws)
        duration += int(ms)
    return frames, duration


def verify(root, uhd=False):
    results = {}
    grids = {'U': '174 x 65'} if uhd else GRIDS
    for suffix, grid in grids.items():
        for area in AREAS:
            folder = root / ('audit' + area + suffix)
            verify_finished(folder)
            verify_overlay(folder)
            if suffix == 'Q':
                verify_pixels(folder, (2560, 1440))
            elif suffix == 'U':
                from hd_capture import verify_profile
                verify_pixels(folder, (3840, 2160))
                verify_profile(folder, 'U')
            assert (folder / 'plan.txt').read_text('ascii').strip() == read_plan(folder.name).strip()
            status = read(folder / 'status.txt')
            if area in ('Fortress', 'Shop'):
                assert 'verified region1 year 50 ' in status
                screen(folder, 'fort', grid, 'dwarfmode/Default', 'Аванпост', 'Запасы')
            else:
                assert 'selected local region20701 ' in status
                screen(folder, 'mode', grid, 'choose_game_type', 'Крепость', 'Приключения', 'Легенды')
            if area == 'Fortress':
                screen(folder, 'noble', grid, 'dwarfmode/Info/ADMINISTRATORS/', 'Главный лекарь')
                screen(folder, 'stocks', grid, 'dwarfmode/Stocks', 'Мешки', 'Ящики')
                focus = 'dwarfmode/Default'
            elif area == 'Shop':
                tab(folder, 'workshop', grid, 'Tasks')
                tab(folder, 'workers', grid, 'Workers')
                continue
            elif area == 'Story':
                assert 'verified region20701 year 30 ' in status
                screen(folder, 'homeL', grid, 'legends/Default', 'Исторические личности')
                focus = 'legends/Сленши'
                for page in ('history', 'endPage'):
                    screen(folder, page, grid, focus, 'поселился', 'стал врагом', 'похитил')
            else:
                focus = 'setupadventure'
                screen(folder, 'fate', grid, focus, 'Избранник', 'Герой', 'Странник',
                       'Перейти к созданию персонажа')
                screen(folder, 'race', grid, focus, 'Создайте персонажа', 'Дварф', 'Человек')
            results[area, suffix] = measure(status, focus)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--screens', type=Path, default=W / 'screens')
    parser.add_argument('--uhd', action='store_true', help='Verify the four 3840x2160 captures')
    parser.add_argument('--record-uhd', action='store_true', help='Record four new local UHD trials before verifying')
    args = parser.parse_args()
    if args.record_uhd:
        from hd_capture import execute, plan
        if args.screens.resolve() != W / 'screens':
            parser.error('Recording uses work/screens')
        for area in AREAS:
            trial = 'audit' + area + 'U'
            execute(trial, 91 if area in ('Fortress', 'Shop') else 20701, plan(trial), detail=False, timeout=430)
    uhd = args.uhd or args.record_uhd
    for (area, size), (draws, ms) in verify(args.screens, uhd).items():
        print(f'{area} {size} {draws} draws in {ms} ms, {1000 * draws / ms:.2f} graphics fps')
    print(4 if uhd else 12, 'portable captures verified, including both halves of each workshop tab label.')
