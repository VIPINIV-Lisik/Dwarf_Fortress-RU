"""Verify paired runs of the same scenarios used by the installed translation."""
import json
import sys

from common import W, digest, read
from hd_capture import PROFILES, verify_profile
from hd_scenarios import MODES, parse_tag, scenario

sys.path.insert(0, str(W.parent/'launcher/tests'))
from smoke import WORLDS, gameplay_checks, legends_checks


def plans():
    for profile, (_, _, w, h, _, _) in PROFILES.items():
        for mode in (*MODES, 'species'):
            world, commands = scenario(mode, profile)
            source = WORLDS[world]
            assert (source / ('world.sav' if world == 91 else 'world.dat')).is_file()
            assert commands[-1] == 'quit' and commands.count('quit') == 1
            assert all(cmd.isascii() for cmd in commands)
            for cmd in commands:
                if cmd.startswith('click '):
                    x, y = map(int, cmd.split()[1:])
                    assert 0 <= x < w and 0 <= y < h, (mode, profile, cmd)
    print('Seven installed scenarios and the bestiary in both profiles')


def journal_pages(trial, title='nativeBeasts', source='nativeJournal'):
    """Cross-check actual title rows and visible wrapped lines before any substitution."""
    from test_species_ids import captions
    seen = {}
    for start in range(0, 150, 12):
        state = read(trial/f'{source}{start}.txt')
        data = [s.split('\t') for s in state.split('\n') if s.startswith('bestiary_entry\t')]
        assert len(data) == 150
        visible = list(captions(trial/f'{title}{start}.txt'))
        # DF scrolls the final partial page back up to fill all twelve slots.
        n = min(start, 138)
        assert [idx for idx, _ in visible] == list(range(n+1, n+13)), (trial, start)
        for idx, (name, body) in visible:
            row = data[idx-1]
            assert int(row[1]) == idx-1 and name and body
            lines = row[-1].split('|')[:3]
            assert all(len(line) <= 51 for line in lines)
            assert body == ' '.join(s for s in lines if s).strip(), (trial, idx, name, body)
            assert seen.setdefault(idx, (name, body)) == (name, body)
    assert len(seen) == 150
    return seen


def check(tag):
    mode, profile = parse_tag(tag)
    world, _ = scenario(mode, profile)
    trial = W/'screens'/tag
    verify_profile(trial, profile)
    meta = json.loads((trial/'profile.json').read_text('utf8'))
    x, y, w, h, tw, th = PROFILES[profile]
    assert meta['pixels'] == [x, y] and meta['grid'] == [w, h] and meta['cell'] == [tw, th]
    assert meta['trial'] == tag and meta['world'] == world and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(trial/'plan.txt')
    if mode == 'legends':
        legends_checks(trial)
    elif mode == 'species':
        from test_species import cards
        if (trial/'nativeBeasts0.txt').exists():
            native = journal_pages(trial)
            from test_species_ids import captions
            assert dict(captions(trial/'backToBeasts.txt')) == {n: native[n] for n in range(1, 13)}
            print(tag, len(native), 'native entries before substitutions')
        assert cards(tag) == (w, h)
    else:
        gameplay_checks(mode, trial, w)
        if mode == 'fortress':
            from test_fort_orders import check_search
            assert check_search(tag) == w
    print(tag, f'{x}x{y}', 'OK')
    return meta


def pairs(tags):
    seen = set()
    for first, second in zip(tags[::2], tags[1::2], strict=True):
        mode, profile = parse_tag(first)
        assert profile == 'F' and parse_tag(second) == (mode, 'Q'), (first, second)
        assert mode not in seen, mode
        seen.add(mode)
        a, b = check(first), check(second)
        for field in ('world', 'scripts', 'test_sha256', 'verified_files'):
            assert a[field] == b[field], (mode, field)
        assert a.get('build_sha256') == b.get('build_sha256'), (mode, 'different builds')
        if mode == 'species':
            assert journal_pages(W/'screens'/first) == journal_pages(W/'screens'/second)


if __name__ == '__main__':
    plans()
    pairs(sys.argv[1:])
