"""Reconcile parallel variants after z_integrity disambiguates the year keys."""
from common import W


def apply(t):
    edits={}
    for line in (W/'edits/release120_history.tsv').read_text('utf8').splitlines():
        ident,source,prior,value=line.split('\t')
        assert source not in edits and prior != value, ident
        edits[source]=(prior,value,ident)
    assert len(edits)==55
    for row in t.tables['phrases']+t.tprep:
        if row[0]=='T' and row[1] in edits:
            prior,value,ident=edits.pop(row[1])
            assert row[2]==prior,(ident,row)
            t.change(row,2,value,'T',row[1])
    assert not edits,list(edits)
