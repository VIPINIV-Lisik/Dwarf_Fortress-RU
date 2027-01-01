import collections

from common import W, load_terms


def apply(t):
    keys=set(t.data['exe_dict'])|set(t.data['dictionary'])
    stripped=collections.defaultdict(list)
    for k in sorted(keys):
        stripped[k.strip()].append(k)
    def line(key,v):
        if key.strip()!=key:
            assert key in keys,key
            t.term(key,v,'existing')
            return
        if key not in stripped:
            raise ValueError(f'No dictionary variant of {key!r}')
        for txt in stripped[key]:
            s=txt[:len(txt)-len(txt.lstrip(' '))]+v+txt[len(txt.rstrip(' ')):]
            t.term(txt,s,'existing')
    for key, value in load_terms(W/'edits/revised_words.tsv').items():
        line(key, value)
    # Exact English contexts only. Singular genitives like "нет ведра"
    # must not be changed when normalising plural "вёдра".
    for key,value in load_terms('spelling.tsv').items():
        line(key,value)
    # Contiguous native path-finding goals use 'unit' for the individual
    # to be escorted. 'Mill' here refers to movement near a destination.
    block = t.tables['exe_dict'][12273:12498]
    if block[0][0] != 'Lay Egg/Nest Box' or block[-1][0] != 'Ponder Topic':
        raise ValueError('Unexpected movement goal block')
    targets = {row[0] for row in block}
    goals = load_terms('activity-goals.tsv')
    for key, value in goals.items():
        if key not in targets:
            raise ValueError(f'activity-goals.tsv: unknown movement goal {key!r}')
        line(key, value)
    t.meta['goals_reviewed'] = len(goals)
