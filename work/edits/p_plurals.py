import collections
import re

from common import BASE, W

# These five raw tokens all have a dedicated plural display field. STP
# delegates that field to the game's English pluralizer. Do not touch NP,
# reference ids, flags, numbers or any of the other components.
fields={'BP':2,'INDIVIDUAL_NAME':1,'TISSUE_NAME':1,'GROWTH_NAME':1,'IS_GEM':1}
expected={'BP':811,'INDIVIDUAL_NAME':26,'TISSUE_NAME':4,'GROWTH_NAME':237,'IS_GEM':117}
tags=re.compile(r'\[(BP|INDIVIDUAL_NAME|TISSUE_NAME|GROWTH_NAME|IS_GEM):([^\]\n]+)\]')

def apply(t):
    strings=(W/'edits/plurals.tsv').read_text('utf8').splitlines()
    table=dict(line.split('\t') for line in strings)
    assert len(table)==len(strings)==664
    found=set()
    counts=collections.Counter()
    vegetables=set()
    # MAW substitutes the plural as a raw substring. "рты" is part of
    # "четвёртые", which can break unrelated parts on generated creatures.
    # Give the anatomical plural and its matching gloss a unique spelling.
    gloss='[BODYGLOSS:MAW:рот:пасть:рты:пасти]'
    fixed=gloss.replace(':рты:',':'+table['рот']+':')
    uses=0
    def fix(m):
        tag,values=m.groups()
        parts=values.split(':')
        j=fields[tag]
        if len(parts)<=j or parts[j]!='STP':
            return m[0]
        key=parts[j-1]
        new=table[key]
        assert re.fullmatch(r'[а-яё][а-яё -]*[а-яё]',new)
        parts[j]=new
        counts[tag]+=1
        found.add(key)
        if tag=='GROWTH_NAME':
            vegetables.add(key)
        replacement='['+tag+':'+':'.join(parts)+']'
        t.changes.append((t.mark,'data',path,m[0],replacement))
        return replacement
    for group in ('bodies','plants','materials'):
        for file in sorted((BASE/f'data/vanilla/vanilla_{group}/objects').glob('*.txt')):
            path=file.relative_to(BASE).as_posix()
            raw=t.text(path)
            text=tags.sub(fix,raw)
            if gloss in text:
                uses+=text.count(gloss)
                text=text.replace(gloss,fixed)
                t.changes.append((t.mark,'data',path,gloss,fixed))
            if raw!=text:
                t.extra[path]=text
    assert uses==1
    # English fruit can be a mass noun. In the five records that use
    # identical names, the Russian noun плод needs an explicit plural.
    path='data/vanilla/vanilla_plants/objects/plant_standard.txt'
    text=t.text(path)
    for tree in ('мангра','сагуаро','красного дерева','капока','ивы'):
        old=f'[GROWTH_NAME:плод {tree}:плод {tree}]'
        new=f'[GROWTH_NAME:плод {tree}:плоды {tree}]'
        assert text.count(old)==1,tree
        text=text.replace(old,new)
        t.changes.append((t.mark,'data',path,old,new))
    t.extra[path]=text
    form=table['рот']
    cases=['ротовых отверстий','ротовым отверстиям',form,'ротовыми отверстиями','ротовых отверстиях']
    ph=t.tables['phrases']
    extra=[['C',form,*cases],['W','n',form,form,*cases],['N',form,'p']]
    for r in extra:
        assert not any(line[:2]==r[:2] and (r[0]!='W' or line[2]==form) for line in ph)
        j=next(i for i,row in enumerate(ph) if row[0]==r[0])
        ph.insert(j,r)
        t.changes.append((t.mark,r[0],form,'',' '.join(r[2:])))
    t.domain('bp',form,'рты')
    assert counts==expected and found==set(table),(counts,set(table)-found)
    t.meta['explicit_plurals']=dict(counts)
    # Older, already generated worlds can still feed mixed Russian + "s"
    # words to the preferences panel. Only convert those precise spellings.
    for name in sorted(vegetables):
        t.domain('food',name+'s',table[name])
