"""Scenario 09. Plan and verify a barrel job cancelled for lack of logs."""
import argparse
import json

from common import W, digest, enc, read
from hd_capture import PROFILES, instructions, plan as read_plan
from screens import verify_finished
from test_fort_production import check_trial, fields
from test_hd_labels import read_frame


JOB = 'Изготовить деревянную бочку'
REASON = 'На связанном складе нужны брёвна.'
NOTICE = f'Мастер по дереву Ниш Асдугузол отменяет задание «{JOB}». {REASON}'
SOURCE = ('Ниш Асдугузол, Мастер По Дереву cancels Изготовить: деревянный бочка: '
          'Потребности брёвна in linked stockpile.')


def plan(case, profile):
    """Commands for hd_capture.execute on a disposable copy of region1."""
    assert case == 'cancel'
    _, _, width, _, _, _ = PROFILES[profile]
    world, start = instructions('Fort', profile == 'Q')
    assert world == 91
    cmds = ['wait 36'] + start[start.index('snap main'):start.index('snap rFort') + 1]
    cmds.append('savecheck region1 50')
    source = read_plan('fortProductionWide')
    # The workshop panels follow the right edge. Map points are pixels in
    # the same initial viewport, independent of the text grid and font.
    right = {'click 95 14', 'click 110 8', 'click 97 12', 'click 137 6',
             'click 56 6', 'click 82 6', 'click 132 12', 'click 102 30'}
    assert right.issubset(source)
    for step in source[source.index('snap rFort') + 1:]:
        if step in right:
            _, col, row = step.split()
            step = f'click {int(col) + width - 192} {row}'
        cmds.append(step)
        if step == 'checkshops buildings assigned':
            cmds.append('collectreports beforeCancel')
        elif step == 'collectreports reportsLog':
            cmds.extend(['wait 24', 'snap newsAgain'])
    return world, cmds, None


def reports(folder, stem):
    return [line.split('\t', 5) for line in read(folder / f'{stem}.txt').splitlines()]


def evidence(tag, width):
    """Verify the actual selected job, worker, link direction and cancellation."""
    folder = W / 'screens' / tag
    verify_finished(folder)
    assert check_trial(tag) == (0, width)
    assert fields(folder, 'action')['adding_new_link_type'] == '0'
    buttons = [row.split('\t') for row in read(folder / 'options.txt').splitlines()]
    button, = [b for b in buttons if b[1:3] == ['filtered_button', '5']]
    assert button[4:6] == [JOB.lower(), '125'], button
    stages = read(folder / 'buildings.txt').split('assigned time ')[1]
    assigned, after = stages.split('step time ')
    assert '1 1 Carpenters 96 119 180 3/3 1' in assigned
    assert '1 1 Carpenters 96 119 180 3/3 0' in after
    assert int(assigned.splitlines()[0]) < int(after.splitlines()[0])
    log = reports(folder, 'reportsLog')
    event, = [r for r in log if r[3] == 'CANCEL_JOB']
    assert event[2:] == ['104', 'CANCEL_JOB', '0', SOURCE], event
    return log


def check(case, profile, tag):
    """Verify two actual announcement frames and the source event behind them."""
    assert tag.isalnum() and tag.endswith(profile)
    world, commands, _ = plan(case, profile)
    folder = W / 'screens' / tag
    x, y, width, height, tw, th = PROFILES[profile]
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['pixels'] == [x, y] and meta['grid'] == [width, height] and meta['cell'] == [tw, th]
    assert meta['trial'] == tag and meta['world'] == world and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    assert read(folder / 'plan.txt').splitlines() == ['tilecapture on'] + commands
    assert 'verified region1 year 50 ' in read(folder / 'status.txt')
    log = evidence(tag, width)
    before = reports(folder, 'beforeCancel')
    assert before and not any(r[3] == 'CANCEL_JOB' for r in before)
    assert log[:-1] == before and log[-1][3] == 'CANCEL_JOB'
    position = None
    for stem in ('news', 'newsAgain'):
        lines, tiles, paint = read_frame(folder, stem, f'{x}×{y}', 'dwarfmode/Announcements')
        row, = [i for i, line in enumerate(lines) if line.strip() == NOTICE]
        assert lines[row + 1].strip().startswith('Дата: ')
        col = lines[row].index(NOTICE)
        end = col + len(NOTICE)
        assert 0 < col < end < width and lines[row][col-1] == lines[row][end] == ' '
        for offset, ch in enumerate(enc(NOTICE)):
            char, fg, bg, *_ = map(int, paint[row][col + offset].split(','))
            assert char == ch or (ch == 32 and char == 0), (stem, offset, ch, char)
            assert ch == 32 or fg != bg, (stem, offset, fg, bg)
        frame = row, col, tiles[row][col-1:end+1]
        assert position is None or frame == position, (tag, 'notice changed on redraw')
        position = frame
    print(tag, f'{x}x{y}', 'barrel job removed, linked stockpile requires logs, two visible notices')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true', help='check the old source capture and both plans only')
    parser.add_argument('captures', nargs='*', metavar='cancel:F:tag')
    args = parser.parse_args()
    if not args.archive and not args.captures:
        parser.error('specify --archive or completed captures such as cancel:F:tag and cancel:Q:tag')
    if args.archive:
        evidence('fortProd112W', 192)
        for key in PROFILES:
            world, cmds, generated = plan('cancel', key)
            assert world == 91 and generated is None and cmds[-1] == 'quit'
            assert cmds.index('collectreports beforeCancel') < cmds.index('collectreports reportsLog')
            print(key, len(cmds), 'commands, plan only')
    for capture in args.captures:
        check(*capture.split(':'))
