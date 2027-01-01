import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common import W, read

HERE = Path(__file__).resolve().parent

TRIALS = [
    (3, 20832, 'tryWorldBook3'),
    (6, 20833, 'tryWorldBook4'),
    (8, 20816, 'tryWorldBook1'),
    (9, 20701, 'tryBook5'),
]


def load(n):
    q = W / 'screens' / f'tryGenAccess{n}'

    def raw(k):
        return read(q / (k + '.txt'))

    def get(k):
        return [line.split('\t') for line in raw(k).split('\n') if line]

    props = defaultdict(dict)
    for line in get('properties'):
        if len(line) == 3:
            props[line[0]][line[1]] = line[2]
    obs = defaultdict(dict)
    for line in raw('objects').strip('\n').split('\n'):
        k, i, *parts = line.split('\t')
        obs[k][i] = parts
    ev = []
    for line in raw('events').strip('\n').split('\n'):
        i, t, y, s, r = line.split('\t')
        ev.append(
            dict(id=i, kind=t, y=y, s=s, **dict(x.split('=', 1) for x in r.split(';') if '=' in x))
        )

    assert len(ev) == len(set(e['id'] for e in ev)) == sum(int(c) for _, c in get('types')[1:])
    assert not [line for t in ('properties', 'access') for line in get(t) if line[0] == 'failure']
    assert all(e['kind'] in props['history_event_type'].values() for e in ev)
    return props, obs, ev, get
