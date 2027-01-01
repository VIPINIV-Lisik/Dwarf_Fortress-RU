"""Verify the three visible stop rules against the game state and the native sprites."""

import sys

from common import W, read
from test_hauling import expected
from test_hd_labels import PROFILES, read_frame

FOCUS = 'dwarfmode/Hauling|dwarfmode/HaulingStopConditions'


def recorded_state(folder):
    observed = {}
    for row in read(folder / 'observations.txt').splitlines():
        name, *data = row.split('\t')
        observed.setdefault(name, []).append(tuple(map(int, data)))
    assert len(observed['stopControlC']) == 3 and observed['stopped'] == observed['stopControlC']
    return observed


def check(size, trial, baseline):
    folder, original = [W / 'screens' / key for key in (trial, baseline)]
    state = recorded_state(folder)
    assert state == recorded_state(original)
    for frame, rows in state.items():
        lines, tiles, paint = read_frame(folder, frame, size, FOCUS)
        native, before, ink = read_frame(original, frame, size, FOCUS)
        assert lines[6][62:114].strip() == f'Остановка {rows[0][1]}. Условия отправления'
        assert lines[7][62:118].strip() == 'Для отправления хватит одного условия.'
        for y in (6, 7):
            assert tiles[y][62:114] == before[y][62:114], (trial, frame, y)
        for _, _, first, index, mode, direction, ticks, pct, wanted, most in rows:
            y = 14 + (index - max(0, first)) * 7
            action, load, days = expected(mode, direction, ticks, pct, wanted, most)
            assert lines[y][62:134].strip() == action, (trial, frame, lines[y])
            assert lines[y+1][62:121].strip() == load, (trial, frame, lines[y+1])
            assert lines[y+3][66:74].strip() == days
            assert lines[y+3][100:106].strip() == f'{pct}%'
            for k in (y, y+1, y+3):
                assert tiles[k][62:134] == before[k][62:134], (trial, frame, k)
            # The translated number may be centred in a different column.
            k = y + 3
            first_digit = next(x for x in range(63, 76) if native[k][x].isdigit())
            colour = ink[k][first_digit].split(',')[1:3]
            for x in range(66, 74):
                if lines[k][x] != ' ':
                    assert paint[k][x].split(',')[1:3] == colour, (trial, frame, x, k)
    print(trial, '3 departure rules on 2 frames, unchanged graphical controls and day colours')


if __name__ == '__main__':
    assert len(sys.argv) == 5, 'FHD trial/baseline and QHD trial/baseline required'
    for profile, live, bare in zip(PROFILES, sys.argv[1::2], sys.argv[2::2]):
        check(profile, live, bare)
