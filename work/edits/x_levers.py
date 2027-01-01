"""Material agreement and controls for lever-operated buildings."""
from common import load_terms


def apply(t):
    # The two action buttons are only 12 cells apart. "Pull the lever"
    # is the separate, longer job description supplied by w_jobs.
    for key, label in load_terms('levers.tsv').items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    table = t.tables['agree']
    known = {tuple(row[:2]): row for row in table}
    for parts in (['N', 'рычаг', 'm'], ['N', 'рычаги', 'p'], ['S', 'рычаг', 'рычаги']):
        if tuple(parts[:2]) in known:
            assert known[tuple(parts[:2])] == parts
            continue
        table.append(parts)
        t.changes.append((t.mark, 'agree/'+parts[0], parts[1], '', parts[2]))
