from common import INPUTS, to_tsv


def apply(t):
    # The adjective and noun wordlists are generated offline from Russian
    # vocabulary in this project. They add no runtime dependency on Python.
    def table(name):
        return [r.split('\t') for r in (INPUTS/('case-'+name+'.tsv')).read_text('utf8').splitlines() if r]
    added={r[1]:r[1:] for r in table('forms')}
    modifiers={r[1]:r for r in table('adjectives')}
    for name,(i,cases) in t.name_forms.items():
        modifiers[name]=['mfnp'[i],*cases]
    assert all(len(r)==6 for r in added.values())
    assert all(len(r)==7 and r[0] in ('m','f','n','p') for r in modifiers.values())
    # Repair homographs in the case table of the native name generator.
    # Preserve the game indices, keys and separate table of known creature names.
    for r in t.tables['phrases']:
        if r[0]=='C' and r[1].endswith(' коренные зубы'):
            a,b,_,_=r[1].split()
            for i,adj in enumerate(['ие','их','им','ие','ими','их']):
                v=a[:-2]+adj+' '+b[:-2]+'ы'+adj[1:]+' '+added['коренные зубы'][i]
                t.change(r,i+1,v,'C',r[1])
        if r[:2]==['W','n'] and r[2] in added:
            for i,v in enumerate(added[r[2]],3):
                t.change(r,i,v,'W',r[2])
    for r in t.tables['words']:
        for i in [0,2]:
            if r[i] in ('сострадания','святая святых','веселья'):
                t.change(r,i+1,added[r[i]][1],'words',r[i])
    # Six so-called adjective paradigms in the old dictionary were made
    # from nouns ending in -терий. Keep the actual animal genitive.
    for r in t.tables['agree']:
        if r[0]=='A' and r[2].endswith(('динотерий','мегатерий','парацератерий')):
            noun=r[2]
            s=noun.replace('человек-','человека-')[:-1]+'я'
            for i in range(2,6):
                t.change(r,i,s,'agree/A',r[1])
    t.extra['df-ru/adaptation/nouns.tsv']=to_tsv(added.values())
    t.extra['df-ru/adaptation/modifiers.tsv']=to_tsv(modifiers.values())
    t.meta['noun_cases']=len(added)
    t.meta['modifier_cases']=len(modifiers)

