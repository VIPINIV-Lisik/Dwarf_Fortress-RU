"""Verify saving and reloading the isolated QA fortress in DF 53.18."""
import argparse
import re
import time
import zipfile

import screens as sc
from common import W, digest, read, write
from hd_capture import instructions
from world_check import LAB, fixture


SOURCE = W / 'QAone/DF-RU-53.18/Game/save/region1'
TICK = re.compile(r'^forttick (region1|DFRU123|autosave [123]) (\d+) (\d+)$', re.M)


def hashes(root):
    return {p.relative_to(root): digest(p) for p in root.rglob('*') if p.is_file()}


def plans(manual, blocks):
    _, commands = instructions('Fort', True)
    waits = {'wait 22': 'wait 62', 'wait 28': 'wait 70',
             'until dwarfmode/Default': 'until dwarfmode/Default 1200'}
    menu = commands[commands.index('snap main'):commands.index('snap rFort')+1]
    start = ['wait 95'] + [waits.get(step, step) for step in menu]
    play = ['savecheck region1 50'] + ['forttick go 160'] * blocks + ['forttick pause 15', 'snap played']
    if manual:
        save = ['key OPTIONS', 'wait 24', 'snap pausemenu', 'click 91 29', 'wait 35', 'snap savemenu',
                'typebytes ' + ' '.join(map(str, b'DFRU123')), 'wait 12', 'snap named', 'key SELECT',
                'wait 510', 'snap menu2', 'savecheck DFRU123', 'forttick read']
    else:
        save = ['forttick quick 510', 'forttick read', 'snap saved', 'forttick go 160',
                'forttick quick 510', 'forttick read', 'snap saved2']
    return start + play + save, start + ['forttick read', 'forttick go 160', 'forttick pause', 'snap resumed']


def ticks(folder):
    sc.verify_finished(folder)
    sc.verify_overlay(folder)
    status = (folder / 'status.txt').read_text('utf8')
    return [(slot, int(year)*403200 + int(tick)) for slot, year, tick in TICK.findall(status)]


def verify(label, manual=False, english=False):
    before, after = (W / 'screens' / (part + label) for part in ('save', 'reload'))
    first, second = ticks(before), ticks(after)
    expected = ['DFRU123'] if manual else ['autosave 1', 'autosave 2']
    slots = list(dict.fromkeys(slot for slot, _ in first))
    assert slots == ['region1', *expected], slots
    assert first[-1][1] > first[0][1] and first[-1] == second[0], (first[-1], second[0])
    assert all(slot == expected[-1] for slot, _ in second) and second[-1][1] > second[0][1]
    root = LAB / ('save' + label)
    original = digest(SOURCE / 'world.sav')
    assert digest(root / 'save/region1/world.sav') == original
    saved = {digest(root / 'save' / slot / 'world.sav') for slot in expected}
    assert len(saved) == len(expected) and original not in saved
    if not manual:
        menu = read(after / 'forts.txt')
        for n in (1, 2):
            assert (f'autosave {n}' if english else f'автосохранение {n}') in menu
    print(label, slots, 'elapsed', first[-1][1]-first[0][1], 'resumed', second[-1][1]-second[0][1])


def seasonal_plans():
    first, _ = plans(False, 1)
    menu = first[:first.index('savecheck region1 50')]
    year = menu + ['savecheck region1 50', 'forttick read']
    for season in range(4):
        year += [f'crossseason {season}', 'forttick pause 60', f'snap season{season}']
        if season == 2:
            # The caravan announcement interrupts autumn on this specific map.
            year += ['click 90 39', 'wait 30', 'forttick go 700', 'forttick pause 60', 'snap winter']
    resume = menu + ['forttick read', 'forttick go 160', 'forttick pause 28', 'snap resumed']
    return year, resume, resume


def verify_seasons(label):
    root = LAB / ('save' + label)
    directories = [W / 'screens' / (tag + label) for tag in ('save', 'reload', 'again')]
    first, *resumed = [ticks(path) for path in directories]
    transitions = [step for i, step in enumerate(first) if not i or first[i-1][0] != step[0]]
    expected = ['region1', 'autosave 1', 'autosave 2', 'autosave 3', 'autosave 1']
    assert [slot for slot, _ in transitions] == expected, transitions
    next_year = 51*403200
    for i, (_, instant) in enumerate(transitions[1:], 1):
        assert 0 <= instant - (50*403200 + i*100800) < 1200, transitions
    for sample in resumed:
        assert sample[0] == ('autosave 1', next_year), sample
        assert all(slot == 'autosave 1' for slot, _ in sample)
        assert sample[-1][1] >= next_year + 160, sample
    # DFHack appends to this log on the loaded copy. The source fixture
    # itself is compared in full after each run, including that log.
    source, copy = hashes(SOURCE), hashes(root/'save/region1')
    assert source.keys() == copy.keys()
    assert all(value == copy[path] for path, value in source.items() if path.as_posix() != 'events-dfhack.log')
    assert len({digest(root/'save'/slot/'world.sav') for slot in expected}) == 4
    print(label, 'four seasons, slots 1/2/3/1, two restarts in year 51')


def record(label, manual, english, blocks, seasonal=False):
    # fixture() refuses an existing directory. Never run in an installed game.
    before = hashes(SOURCE)
    tags = ('save', 'reload', 'again') if seasonal else ('save', 'reload')
    assert before and not any((W / 'screens' / (tag + label)).exists() for tag in tags)
    qa = sc.QA = fixture('save' + label, 'dfhack' if english else 'full', 'Q')
    sc.prep('vanilla', 91, False, True)
    assert hashes(qa / 'save/region1') == before
    (qa / 'save/current').mkdir(exist_ok=True)
    if not english:
        write(qa / 'dfhack-config/init/dfhack.init', 'ru-local\nru-screen-test\n')
    if seasonal:
        data = (qa/'data/init/d_init_default.txt').read_bytes()
        assert data.count(b'[AUTOSAVE:SEMIANNUAL]') == 1
        (qa/'prefs/d_init.txt').write_bytes(data.replace(b'[AUTOSAVE:SEMIANNUAL]', b'[AUTOSAVE:SEASONAL]'))
        (qa/'qa/seasonal-test').write_bytes(b'region1 50')
    elif not manual:
        with zipfile.ZipFile(W / 'dfhack-test.zip') as archive:
            path = 'hack/scripts/quicksave.lua'
            (qa / path).write_bytes(archive.read(path))
    commands = seasonal_plans() if seasonal else plans(manual, blocks)
    for tag, plan in zip(tags, commands, strict=True):
        trial = tag + label
        sc.start_wall = time.time() - .1
        write(qa / 'qa/plan.txt', '\n'.join(plan + ['quit']) + '\n')
        sc.run(trial, 480 if seasonal else 240 + 6*blocks, english_control=english)
        assert hashes(SOURCE) == before
        seen = ticks(W / 'screens' / trial)
        if tag == 'save' and not seasonal:
            assert seen[-1][1] - seen[0][1] >= 160*blocks


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('--record', action='store_true', help='Run new tests in an empty staging directory')
    parser.add_argument('--blocks', type=int, default=4, help='Number of 160-tick intervals before saving')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--manual', action='store_true', help='Save via the menu instead of DFHack')
    mode.add_argument('--english', action='store_true', help='English game with DFHack only')
    mode.add_argument('--seasonal', action='store_true', help='Accelerate to four season boundaries in the QA copy')
    args = parser.parse_args()
    if not args.label.isalnum() or not 1 <= args.blocks <= 300 or not __debug__:
        parser.error('Use an alphanumeric label, 1..300 blocks, and Python without -O')
    if args.record:
        record(args.label, args.manual, args.english, args.blocks, args.seasonal)
    if args.seasonal:
        verify_seasons(args.label)
    else:
        verify(args.label, args.manual, args.english)
