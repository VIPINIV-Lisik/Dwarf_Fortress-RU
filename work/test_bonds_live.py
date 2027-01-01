"""Verify relationship blocks against both biographies and their underlying links."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_relations_live import pieces

PROBES={3:62,6:61,8:63,9:64}
BEFORE={3:'tryWorldBook37',6:'tryWorldBook38',8:'tryWorldBook39',9:'tryBook47'}
ENDINGS={
    'childhood_friend':('became childhood friends.','подружились ещё в детстве.'),
    'lover':('became lovers.','влюбились друг в друга.'),
    'former_lover':('broke up.','расстались.'),
    'war_buddy':('cemented a bond of friendship amidst the horror of combat.','скрепили дружбу в пылу сражения.'),
    'athlete_buddy':('become friends over a shared love of athletics.','подружились благодаря общей любви к спорту.'),
    'business_rival':('developed a business rivalry.','стали соперниками в делах.'),
}
EXPECTED={3:2588,6:3675,8:531,9:159}


def records(n):
    real=W/'screens'/('tryGenAccess'+str(PROBES[n]))
    assert read(real/'status.txt').strip().endswith('test finished')
    size={}
    ids=set()
    for v in read(real/'relations.txt').split('\n'):
        if not v:
            continue
        row=v.split('\t')
        if row[0]=='block':
            _,key,_,used,capacity=row
            assert 0<=int(used)<=int(capacity)
            size[key]=int(used)
        elif row[0]=='bond':
            _,key,pos,eid,_,kind,u,v,y=row
            assert eid not in ids and int(pos)<size[key]
            ids.add(eid)
            if kind in ENDINGS or kind=='jealous_obsession':
                yield eid,kind,u,v,y
    assert len(ids)==sum(size.values())


def inspect(n,trial):
    base=next(q for k,world,q in TRIALS if k==n)
    _,objects,_,get=load(n)
    figures={r[3]:r[2] for r in get('properties') if r[:2]==['ui','hf']}
    ref=W/'screens'/base
    current=W/'screens'/trial
    assert read(current/'status.txt').strip().endswith('test finished')
    pages={s.split('\t')[0]:s.split('\t')[-1] for s in read(ref/'pages.txt').split('\n') if s}
    source_ids=collections.defaultdict(list)
    for eid,kind,u,v,y in records(n):
        if u not in figures or v not in figures:
            continue
        key=(kind,u,v,y)
        source_ids[key].append(eid)
    assert all(len(value)==1 for value in source_ids.values())
    counts=collections.Counter()
    seen=collections.defaultdict(set)
    cases=collections.defaultdict(list)
    errors=[]
    for key,ids in source_ids.items():
        kind,u,v,y=key
        for viewer in (u,v):
            cases[viewer].append((key,ids[0]))
    def linked_name(hf,shown,accusative=False):
        name=pages['lex1p'+figures[hf]].partition(',')[0]
        if accusative:
            def acc(s):
                if s.endswith('а') and s[-2] in 'бвгджзклмнпрстфхцчшщ':
                    return s[:-1]+'у'
                if s.endswith('я'):
                    return s[:-1]+'ю'
                if objects['hf'][hf][0]=='1':
                    if s[-1] in 'бвгджзклмнпрстфхцчшщ':
                        return s+'а'
                    if s[-1] in 'ьй':
                        return s[:-1]+'я'
                return s
            name=' '.join(acc(w) for w in name.split())
        descriptor=re.match('^([а-яё -]+) [А-ЯЁ]',shown)
        return (descriptor[1]+' ' if descriptor else '')+name
    for viewer,checks in cases.items():
        f='lex1p'+figures[viewer]+'.txt'
        src=Page(ref/f)
        out=Page(current/f)
        prior=Page(W/'screens'/BEFORE[n]/f)
        assert len(src.paras)==len(out.paras)==len(prior.paras)
        mapping=collections.defaultdict(list)
        for i,p in enumerate(src.paras):
            if len(p.links)!=2 or not p.raw.startswith('In '):
                continue
            u=pieces(p)
            if len(u) in (4,5):
                mapping[p.raw,u[1][:2],u[3][:2]].append(i)
        for (kind,u,v,y),eid in checks:
            mutual=kind in ENDINGS
            suffix='and {0} '+ENDINGS[kind][0] if mutual else 'became infatuated with {0}'
            key=('In '+y+', {0} '+suffix,('0',u),('0',v))
            matches=mapping.get(key,[])
            if len(matches)!=1:
                errors.append(('placement',f,eid,key,matches))
                continue
            i=matches[0]
            before,after=pieces(src.paras[i]),pieces(out.paras[i])
            assert [r[:2] for r in before]==[r[:2] for r in after],(f,i,before,after)
            previous=pieces(prior.paras[i])
            first=linked_name(u,previous[1][2])
            second=linked_name(v,previous[3][2],not mutual)
            if mutual:
                phrase=first+' и '+second+' '+ENDINGS[kind][1]
            else:
                verb='влюбилась' if objects['hf'][u][0]=='0' else 'влюбился'
                prep='во' if re.match('[вф][бвгджзйклмнпрстфхцчшщ]',second,re.I) else 'в'
                phrase=f'{first} {verb} {prep} {second}.'
            text=f'В {y}-м году '+phrase
            got=out.paras[i].text
            if got!=text:
                errors.append(('text',f,i,eid,kind,text,got))
            if got!=prior.paras[i].text:
                counts['updated']+=1
            if viewer!=u:
                counts['second figure']+=1
            counts[kind]+=1
            seen[eid].add(viewer)
    counts['both pages']=sum(len(s)==2 for s in seen.values())
    counts['unique']=len(source_ids)
    print(trial,dict(counts),'failures',len(errors))
    write(REP/f'bonds-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'bonds-{trial}.json',counts)
    for row in errors[:3]:
        print(row)
    return not errors and counts['both pages']==counts['unique']==EXPECTED[n]


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([inspect(int(i),t) for i,t in (s.split(':') for s in sys.argv[1:])])
