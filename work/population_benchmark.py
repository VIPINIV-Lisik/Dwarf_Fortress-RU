"""Compare two active outposts in separate disposable DF 53.18 copies."""
import argparse
import re
import time
import zipfile

import screens as sc
from common import W, read, write
from hd_capture import caption
from test_audit_screens import measure
from world_check import fixture


def commands():
    return [
        'wait 55', 'snap title', 'click 73 36', 'wait 22', 'click 59 36',
        'until choose_game_type', 'wait 220', 'snap mode', 'click 78 23',
        'until choose_start_site 700', 'wait 1720', caption(15, 'Начать обучение', 145),
        'snap site', 'population setup', 'click 78 16', 'until dwarfmode/Default 740',
        'wait 190', 'snap new', 'click 78 41', 'wait 46', 'closehelp', 'wait 40',
        'snap fort', 'population play', 'population start', 'frameprobe 90', 'frameprobe 90',
        'population finish', 'snap town', 'quit',
    ]


def record(name, count):
    assert not (W/'screens'/name).exists()
    qa = sc.QA = fixture(name, 'full', 'Q')
    sc.prep('vanilla', 20702, False, True)
    (qa/'save/current').mkdir(exist_ok=True)
    write(qa/'dfhack-config/init/dfhack.init', 'ru-local\nru-screen-test\n')
    (qa/'prefs/init.txt').write_bytes((W/'leanqa0/prefs/init.txt').read_bytes())
    with zipfile.ZipFile(W/'dfhack-test.zip') as archive:
        path = 'hack/scripts/startdwarf.lua'
        (qa/path).write_bytes(archive.read(path))
    (qa/'qa/population-test').write_bytes(str(count).encode('ascii'))
    write(qa/'qa/plan.txt', '\n'.join(commands())+'\n')
    sc.start_wall = time.time() - .1
    sc.run(name, 420)


def check(name, count):
    folder = W/'screens'/name
    sc.verify_finished(folder)
    sc.verify_overlay(folder)
    assert (folder/'plan.txt').read_text('ascii').splitlines() == commands()
    assert read(folder/'town.txt').startswith('160 x 66  dwarfmode/Default')
    status = (folder/'status.txt').read_text('utf8')
    assert 'no display match' not in status
    events = re.findall(r'^residents (\w+) (\d+) (\d+) (\d+) (\d+)$', status, re.M)
    assert [s[0] for s in events] == ['play', 'start', 'finish'], events
    assert all(int(s[1]) == count and int(s[2]) >= count for s in events), events
    play, start, end = events
    assert int(start[3])-int(play[3]) >= 240
    ticks = int(end[3])-int(start[3])
    elapsed = int(end[4])-int(start[4])
    assert ticks >= 180 and elapsed > 0, events
    draws, duration = measure(status, 'dwarfmode/Default')
    print(f'{name} {count} citizens, {end[2]} active units, {ticks} ticks in {elapsed} ms, '
          f'{ticks*1000/elapsed:.2f} ticks/s, {draws*1000/duration:.2f} graphics fps', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefix')
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    if not args.prefix.isalnum() or not __debug__:
        parser.error('Expected an alphanumeric label and Python without -O')
    for size in (7, 150):
        trial = args.prefix + str(size)
        if args.record:
            record(trial, size)
        check(trial, size)
