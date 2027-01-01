def apply(t):
    for r in t.tables['phrases']:
        if r[:2]==['D','mstate'] and r[2].startswith(' is '):
            for p in ('he','she','it'):
                t.domain('mstate',' is '+p+r[2][3:],r[3])
    t.pattern('{P} {A@mact} {W@mwhen}{p} is {p} surprised.', '{P} {A}{W}{удивлён|удивлена|удивлено}.')
    t.terms_tsv('relations.tsv', layer='both')

