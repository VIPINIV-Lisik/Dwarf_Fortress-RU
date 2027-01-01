"""Exact names from English plant and gemstone raws for task messages."""

import collections
import re

from common import BASE, to_tsv
from edits.y_botany import write_cases


def pairs(raw):
    for token,body in re.findall(r'\[PLANT:([^:\]\r\n]+)\](.*?)(?=\[PLANT:|\Z)',raw,re.S):
        head,*growth=body.split('[GROWTH:')
        tags=dict(re.findall(r'\[(NAME|NAME_PLURAL|ALL_NAMES|SEED):([^\]]+)\]',head))
        if 'ALL_NAMES' in tags:
            yield ('PLANT',token),(tags['ALL_NAMES'],)*2
        else:
            yield ('PLANT',token),(tags['NAME'],tags['NAME_PLURAL'])
        if 'SEED' in tags:
            yield ('SEEDS',token),tuple(tags['SEED'].split(':')[:2])
        for j,g in enumerate(growth):
            yield ('PLANT_GROWTH',token,j),re.search(r'\[GROWTH_NAME:([^:\]]+):([^:\]]+)\]',g).groups()
    for token,body in re.findall(r'\[INORGANIC:([^:\]\r\n]+)\](.*?)(?=\[INORGANIC:|\Z)',raw,re.S):
        match=re.search(r'\[IS_GEM:([^:\]]+):([^:\]]+)',body)
        if match:
            yield ('IS_GEM',token),match.groups()

def gender(one,many):
    # The last changing word is the head in e.g. «семя белого ямса».
    # Three gems use an explicit unit only in the plural.
    if one==many or many.startswith(('образцы ','кристаллы ')):
        noun=one.split()[-1]
        if one=='фасоль адзуки' or one.startswith('грибница '):
            return 'f'
        if one.startswith('пух '):
            return 'm'
    else:
        a,b=one.split(),many.split()
        assert len(a)==len(b),(one,many)
        noun=next(x for x,y in reversed(list(zip(a,b))) if x!=y)
    if noun in ('семя','манго','авокадо','помело','сорго','фонио','таро','рами','киноа'):
        return 'n'
    if noun in ('фасоль','рожь','морковь','кисть','шпинель'):
        return 'f'
    if noun in ('гинкго','сагуаро','томатильо','кешью','личи'):
        return 'm'
    if noun.endswith(('а','я')):
        return 'f'
    if noun.endswith(('е','о')):
        return 'n'
    return 'm'

def unit(kind,label):
    # A plural in English may denote plants, fruit or seeds even when
    # their Russian mass names are identical. Use the actual raw type.
    if kind=='PLANT':
        if label.endswith(' bush'):
            return 'куст'
        if label.endswith(' tree'):
            return 'дерево'
        if label=='cabbage':
            return 'кочан'
        if label=='saguaro':
            return None
        return 'растение'
    if kind=='PLANT_GROWTH':
        if label.endswith('berry'):
            return 'ягода'
        return {'onion':'луковица','grape':'виноградина',
                'almond':'орех','persimmon':'плод'}.get(label)
    if kind=='SEEDS':
        if label in ('peanut','cashew','almond'):
            return 'орех'
        if label=='pea':
            return 'горошина'
        if label=='chickpea':
            return 'горошина нута'
        if label=='string bean':
            return 'фасолина'
        if label=='lentil':
            return 'зерно'
        return 'боб'

def stock_units(items):
    """Distinguish a harvested item from the plant with the same name."""
    shared=collections.Counter(pair[0] for _,pair in items.values())
    result={}
    for ident,((a,b),(one,many)) in items.items():
        kind=ident[0]
        if kind=='IS_GEM':
            continue
        if kind=='PLANT':
            if one!=many and shared[one]==1:
                continue
            u=unit(kind,a)
            if a in ('chestnut','candlenut'):
                u='дерево'
        elif one!=many:
            continue
        elif kind=='SEEDS':
            if a.endswith(' spawn'):
                u='порция'
            elif a==b:
                u='зерно'
            elif a=='string bean':
                u='семя'
            else:
                u=unit(kind,a)
        else:
            u=unit(kind,a)
            if a=='feather tree down':
                u='клочок'
            elif not u:
                u='плод'
        if u:
            key=kind+'/'+many
            assert result.setdefault(key,u)==u,key
    return result

def apply(t):
    # The vegetable is a mass noun in the raws. The plural «луки» is
    # reserved for the weapon and must keep its own genitive in tasks.
    write_cases(t,{'луки':'луки луков лукам луки луками луках'.split()})
    folder='data/vanilla/vanilla_'
    paths=sorted((BASE/(folder+'plants/objects')).glob('*.txt'))
    paths.append(BASE/(folder+'materials/objects/inorganic_stone_gem.txt'))
    items={}
    for path in paths:
        key=path.relative_to(BASE).as_posix()
        en=dict(pairs((t.original/key).read_bytes().decode('cp437')))
        ru=dict(pairs(t.text(key)))
        assert en.keys()==ru.keys() and items.keys().isdisjoint(en),key
        for ident,(one,many) in en.items():
            # Only these two 53.18 lists use STP here. All affected
            # English labels have a regular -s form. Never translate the
            # raw marker itself: it gives no indication of the material.
            if many=='STP':
                assert ident[0] in ('IS_GEM','PLANT_GROWTH') and not one.endswith(('s','x','z','ch','sh','y'))
                many=one+'s'
            items[ident]=((one.lower(),many.lower()),ru[ident])
    assert collections.Counter(k[0] for k in items)=={'PLANT':225,'SEEDS':157,'PLANT_GROWTH':408,'IS_GEM':127}
    # A bare, number-neutral English label uses the singular. A quantity
    # will select the correct Russian form even for "2 mangrove fruit".
    labels={}
    for (a,b),(x,y) in items.values():
        for en,ru in ((a,x),(b,y)) if a!=b else ((a,x),):
            assert not re.search('[a-zA-Z]',ru) and en!='stp'
            assert labels.setdefault(en,ru)==ru,en
    table='df-ru/adaptation/names-en.tsv'
    names=dict(row.split('\t') for row in t.extra[table].splitlines())
    for en,ru in sorted(labels.items()):
        if names.get(en)!=ru:
            t.changes.append((t.mark,'names-en',en,names.get(en,''),ru))
            names[en]=ru
    t.extra[table]=to_tsv(sorted(names.items()))
    t.meta['report_things']=len(names)
    seen=set()
    for one,many in sorted(set(ru for en,ru in items.values())):
        assert {one,many}.isdisjoint(seen),(one,many)
        seen.update((one,many))
        t.domain('natural_'+gender(one,many),one,many)
    t.meta['natural_labels']=len(labels)
    units={}
    for ident,((a,b),(x,y)) in items.items():
        if a==b or (x!=y and ident!=('PLANT','BAMBARA_GROUNDNUT')):
            continue
        name=unit(ident[0],a)
        if name:
            for label in (a,b):
                assert units.setdefault(label,name)==name,label
    for label,name in sorted(units.items()):
        t.domain('natural_unit',label,name)
    for key,name in sorted(stock_units(items).items()):
        t.domain('harvest_unit',key,name)
