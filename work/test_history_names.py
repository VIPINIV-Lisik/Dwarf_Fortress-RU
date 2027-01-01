"""Verify names and destinations by object id, independent of Lua name inflection."""

import collections
import itertools
import re
import sys

from common import REP, W, read, to_tsv, write
from history_rows import glob_pages
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_site_forms import places

OLDER=['tryWorldBook22','tryWorldBook26','tryWorldBook24','tryBook33']
NOMINATIVE=re.compile(r'родители — |ещё детьми становятся друзьями|влюбляются друг в друга| расстаются\.')
TRAVEL=re.compile(r' (поселяется|покупает дом|наследует дом|возвращается|переезжает|бежит|совершает путешествие) в [^,]+[.]$')
JOB=re.compile(r' (?:получает титул «[^»]+»|получает должность «[^»]+»|оставляет должность «[^»]+»|меняет занятие «[^»]+» на «[^»]+») в [^,]+[.]$')


def links(p):
    for (slot,kind,key),group in itertools.groupby(p.bag,lambda v:v[5:8]):
        if slot!='-1':
            yield (slot,kind,key),' '.join(w[-1] for w in group).rstrip('.,!')


def check(n,old,trial):
    props,objects,events,get=load(n)
    idx={kind:{row[3]:row[2] for row in get('properties') if row[:2]==['ui',kind]} for kind in ('site','hf')}
    first=W/'screens'/old
    other=W/'screens'/trial
    assert read(other/'status.txt').strip().endswith('test finished')
    headers={r[0]:r[-1] for r in (s.split('\t') for s in read(first/'pages.txt').split('\n') if s)}
    labels=places(old,idx['site'])
    actors={}
    for key,pos in idx['hf'].items():
        name=objects['hf'][key][-2].title()
        head=headers['lex1p'+pos]
        m=re.match('^([^,]+), "([^"]+)", ',head)
        if not m or m[1]!=name or m[1]==m[2] or m[1].split()[0]!=m[2].split()[0]:
            continue
        if not re.fullmatch('[А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+',name):
            continue
        if not re.fullmatch('[А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+[оеё]ва?',m[2]):
            continue
        actors[key]=(name,m[2])
    stats=collections.Counter()
    errors=[]
    for src in glob_pages(first, 'lex[127]p*.txt'):
        dst=other/src.name
        a,b=Page(src),Page(dst)
        assert len(a.paras)==len(b.paras)
        for i,(before,after) in enumerate(zip(a.paras,b.paras)):
            kind=NOMINATIVE.search(before.text)
            move=TRAVEL.search(before.text)
            job=JOB.search(before.text)
            if not (kind or move or job):
                continue
            u,v=list(links(before)),list(links(after))
            assert [r[0] for r in u]==[r[0] for r in v],(trial,src.name,i)
            if kind:
                for ((slot,t,key),shown),(_,result) in zip(u,v):
                    if t!='0' or key not in actors:
                        continue
                    name,alias=actors[key]
                    if shown not in (name,alias):
                        continue
                    if result!=name:
                        errors.append(('peer',src.stem,i,key,name,result,shown))
                    stats['family and friends']+=1
                    if name!=shown:
                        stats['new references']+=1
            if len(u)!=2 or u[0][0][1]!='0' or u[1][0][1]!='1' or not (move or job):
                continue
            key=u[1][0][2]
            if key not in labels:
                continue
            name=objects['site'][key][-2].title()
            if not re.fullmatch('[А-ЯЁа-яё -]+',name) or not headers['lex2p'+idx['site'][key]].startswith(name+','):
                continue
            if not re.fullmatch('[А-ЯЁ][А-ЯЁа-яё -]+',u[1][1]):
                continue
            where=labels[key][0 if move and move[1] in ('возвращается','переезжает','бежит','совершает путешествие') else 1]
            required=where+' '+name+'.'
            if not after.text.endswith(required) or v[1][1]!=name:
                errors.append(('place',src.stem,i,key,required,after.text,before.text))
            stats['job locations' if job else 'travel locations']+=1
    print(trial,dict(stats),'failures',len(errors))
    write(REP/f'names-{trial}.tsv',to_tsv(errors))
    for err in errors[:2]:
        print(err)
    assert not errors and stats['new references']>0 and stats['job locations']>0


if __name__=='__main__':
    assert 1<len(sys.argv)<=5
    for (n,_,_),old,trial in zip(TRIALS,OLDER,sys.argv[1:]):
        check(n,old,trial)
