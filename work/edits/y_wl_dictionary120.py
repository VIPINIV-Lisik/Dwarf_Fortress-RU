"""Merge only accepted slots, after the general dictionaries and before reports."""
from common import W


def apply(t):
    root = W/'edits'
    proposals = [line.split('\t') for line in
                 (root/'release120.tsv').read_text('utf8').splitlines()[1:]]
    accepted = {k:v for layer, k, v, _ in proposals
                if layer in ('dictionary', 'exe_dict', 'dictionary + exe_dict')}
    records = (root/'release120_dictionary.tsv').read_text('utf8').splitlines()[1:]
    assert len(accepted) == len(records) == 366
    counts = [0,0]
    for line in records:
        _, _, di, ei, key, old, target = line.split('\t')
        assert accepted.pop(key) == target, key
        for i, (name, index) in enumerate((('dictionary',di), ('exe_dict',ei))):
            if not index:
                continue
            row = t.tables[name][int(index)]
            assert row[0] == key and row[1] in (old,target), (name,index,key,old,row)
            t.change(row,1,target,name,key)
            counts[i] += 1
    assert not accepted and counts == [361,359]
    ph = {key:val for layer,key,val,ident in proposals if layer == 'T' and ident.startswith('P06-')}
    assert len(ph) == 3
    for key, target in ph.items():
        row, = t.tkeys[key]
        assert target == t.value(key)
        t.change(row,2,target,'T',key)
    t.meta['dictionary120'] = dict(dictionary=counts[0],exe_dict=counts[1],templates=len(ph))
