"""Merge context-sensitive terms after the phrase generators finish."""
from common import W


def editorial_rows():
    data = (W/'edits/release120.tsv').read_text('utf-8-sig').splitlines()
    for line in data[1:]:
        layer, source, value, ident = line.split('\t')
        yield layer, source, value, ident


def apply(t):
    # Facets, values, recalled events, emotions, skills and coin actions are
    # already handled in their generators. Each derived alias receives the
    # same wording in the source language and in previously translated saves.
    updates = {}
    for layer, source, value, ident in editorial_rows():
        if ident[:3] not in ('P03','P06','P10','P11'):
            continue
        if layer == 'T' and ident.startswith('P10-'):
            assert source in t.tkeys, ident
            t.pattern(source, value)
            continue
        if not layer.startswith('D/') or layer in ('D/coin_action','D/coin_pose'):
            continue
        key = layer[2:], source
        assert key not in updates, (ident,key)
        if ident.startswith('P11-E') or ident == 'P11-P14422-space':
            # The new keys describe changed dictionary labels. Preserve
            # earlier build descriptors for unmodified saves.
            assert key[0] == 'buildru'
            t.domain(*key,value)
        updates[key] = value
    for row in t.tables['phrases'] + t.dprep:
        if row[0] != 'D':
            continue
        key = row[1],row[2]
        if key in updates:
            t.change(row,3,updates.pop(key),'D/'+row[1],row[2])
    assert not updates, list(updates)[:3]
