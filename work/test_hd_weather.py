"""Use the native arena controls, then read the terrain under the mouse."""
import json
import sys

from common import W, read
from hd_capture import PROFILES, plan as read_plan, verify_profile
from test_hd_combat import plan as combat_plan
from test_options_arena import check as verify_settings, age_forms


def plan(case, profile):
    assert case == 'weather'
    px, py, _, h, _, _ = PROFILES[profile]
    _, intro, _ = combat_plan('arena', profile)
    steps = intro[:intro.index('until dwarfmode/DWARF_ARENA 6000')+1]
    original = read_plan('optionsWeatherWide')
    last = 72-len(range(12,h-6,3))
    for step in original[original.index('wait 28'):]:
        if step in ('opttree page 55', 'snap wood55', 'opttree wood wood55'):
            step = step.replace('55', str(last))
        steps.append(step)
        if step in ('snap liquid0', 'snap liquid1'):
            kind = 'water' if step.endswith('0') else 'magma'
            x = px//2 + (-130 if kind == 'water' else 130)
            point = f'mappoint points {x} {py//2}'
            steps += [point, 'wait 8', f'arenaobs terrain {kind}Before',
                      point+' place', 'wait 8', f'arenaobs terrain {kind}Added',
                      'snap '+kind, 'key ARENA_FLUIDS_REMOVE', 'wait 14', point+' place',
                      'wait 10', f'arenaobs terrain {kind}After', 'snap '+kind+'Cleared']
    return 0, steps, None


def verify_terrain(folder):
    rows = [r.split('\t') for r in read(folder/'terrain.txt').splitlines()]
    clicks = read(folder/'points.txt').splitlines()
    assert len(rows) == len(clicks) == 6
    places = set()
    for start, kind in ((0,'water'), (3,'magma')):
        before, added, cleared = rows[start:start+3]
        assert [r[0] for r in (before,added,cleared)] == [kind+s for s in ('Before','Added','After')]
        assert before[1:4] == added[1:4] == cleared[1:4], (kind, rows)
        pos = tuple(before[1:4])
        assert pos not in places
        places.add(pos)
        for line in clicks[start:start+3]:
            assert ' pos '+' '.join(pos)+' before 0 after 0' in line, (kind, line)
        assert before[5:7] == cleared[5:7] == ['0','dry'], (kind,before,cleared)
        assert 1 <= int(added[5]) <= 7 and added[6] == kind, (kind,added)
        assert added[-1] == 'ARENA_'+kind.upper()+'_PAINT' and cleared[-1] == 'ARENA_REMOVE_PAINT'
        print(folder.name, kind, pos, 'depth', before[5], added[5], cleared[5])


def check(case, profile, tag):
    assert case == 'weather' and tag.endswith(profile)
    folder = W/'screens'/tag
    verify_profile(folder, profile)
    meta = json.loads((folder/'profile.json').read_text('utf8'))
    assert meta['world'] == 0 and meta['verified_files'] == 0
    assert verify_settings(tag)
    verify_terrain(folder)
    return meta['build_sha256'], meta['test_sha256']


if __name__ == '__main__':
    age_forms()
    for p in PROFILES:
        _, cmds, _ = plan('weather',p)
        assert len([c for c in cmds if c.startswith('optenvwait ')]) == 39
        assert all(c.isascii() for c in cmds) and cmds[-1] == 'quit'
        assert sum(c.startswith('arenaobs ') for c in cmds) == 6
    assert "elseif op=='arenaobs' then" in (W/'screen_test.lua').read_text('utf8')
    if sys.argv[1:]:
        full, quad = sys.argv[1:]
        assert check('weather', 'F', full) == check('weather', 'Q', quad)
