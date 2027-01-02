"""Merge only accepted slots, after the general dictionaries and before reports."""
from common import W, load_terms


def apply(t):
    root = W/'edits'
    proposals = [line.split('\t') for line in
                 (root/'release120.tsv').read_text('utf8').splitlines()[1:]]
    accepted = {k:v for layer, k, v, _ in proposals
                if layer in ('dictionary', 'exe_dict', 'dictionary + exe_dict')}
    records = (root/'release120_dictionary.tsv').read_text('utf8').splitlines()[1:]
    assert len(accepted) == len(records) == 366
    # The twelve comparative captions are now shared with the character
    # sheet. Keep the approved 1.2.0 wording as input for partially translated
    # descriptions. zz_character_ui writes both final dictionary entries.
    shifts = {r[2]:r[3] for r in t.tables['phrases'] if r[:2] == ['D', 'shift']}
    # zz120_people applies the revised predicates later. Russian aliases
    # need the same forms, including the neuter, at their original slots.
    shifts.update({key:ru for layer,key,ru,_ in proposals if layer == 'D/shift' and key in shifts})
    counts = [0,0]
    for line in records:
        _, _, di, ei, key, old, target = line.split('\t')
        assert accepted.pop(key) == target, key
        # The 1.2.0 manifest still identifies this exact dictionary slot.
        # Its current wording follows the matching save and load phases.
        if key == 'Crash while saving activities':
            target = 'Сбой при сохранении ' + load_terms('world-progress.tsv')['activities']
        if key in shifts:
            t.domain('shift', target, shifts[key])
        for i, (name, index) in enumerate((('dictionary',di), ('exe_dict',ei))):
            if not index:
                continue
            # Entries added or removed since 1.2.0 can shift the manifest's
            # offsets. Only a duplicate key still requires its exact slot.
            matches = t.data[name][key]
            row = matches[0] if len(matches) == 1 else t.tables[name][int(index)]
            assert row[0] == key and row[1] in (old,target), (name,index,key,old,row)
            if key not in shifts:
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
