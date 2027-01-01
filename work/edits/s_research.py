import collections

from common import W, rows
from edits.f_legends import event

IDS=(21141,21142,*range(21149,21453),*range(21512,21551))

def subjects():
    base=rows('exe_dict')
    topics=[r.split('\t') for r in (W/'edits/research.tsv').read_text('utf8').splitlines() if r]
    assert tuple(int(r[0]) for r in topics)==IDS
    for num,key,topic,predicate in topics:
        en,old=base[int(num)]
        assert key==en and topic and predicate,(num,en,key)
        yield int(num),key,old,topic,predicate

def apply(t):
    # The game emits both English keys and Russian labels stored in the save.
    # Older translations used the same label for two kinds of reasoning.
    # Never infer which one was meant from that label alone.
    legacy = {int(n): label for n, label in (line.split('\t') for line in
              (W/'edits/research_legacy.tsv').read_text('utf8').splitlines())}
    assert legacy.keys() <= set(IDS)
    alias=collections.defaultdict(dict)
    for num,key,old,topic,predicate in subjects():
        for label in (key,old,t.value(key),t.value(key,'exe_dict'),topic,legacy.get(num)):
            if label:
                alias[label][num]=predicate
        t.term(key,topic,'existing')
    first=len(t.tprep)
    for label,meanings in sorted(alias.items(),key=lambda i:-len(i[0])):
        if len(meanings)!=1:
            assert set(meanings)=={21183,21187} and label=='дедуктивные суждения'
            continue
        t.domain('discovery',label,next(iter(meanings.values())))
    event(t,'{A} was the very first to discover {X@discovery}.','{A} впервые в истории {X}.')
    event(t,'{A} independently discovered {X@discovery}.','{A} независимо от других {X}.')
    event(t,'{A} independently discovered {X}.','{A} независимо от других совершает открытие. Тема — {X}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]
