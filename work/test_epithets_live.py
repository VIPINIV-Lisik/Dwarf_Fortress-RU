"""Check translated epithets and personal names against the world's name records."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages
from leg_corpus import Page
from test_bonds_live import PROBES
from test_generated_entities import action_caption
from test_relations_live import pieces

PRIOR={3:'tryWorldBook41',6:'tryWorldBook42',8:'tryWorldBook40',9:'tryBook49'}
EXPECTED={3:(23,5,10),6:(21,11,9),8:(18,3,13),9:(10,0,4)}


def named(n,old):
    p=W/'screens'/('tryGenAccess'+str(PROBES[n]))
    records=[row.split('\t') for row in read(p/'subjects.txt').split('\n') if row]
    people={row[1]:row for row in records if row[0]=='hf'}
    ids={row[2]:row[1] for row in records if row[0]=='figure'}
    titles={r[0]:r[-1] for r in (v.split('\t') for v in read(old/'pages.txt').split('\n') if v)}
    for key,pos in ids.items():
        t=people[key]
        if t[8] not in ('0','1') or t[6]=='-1' or not t[4] or t[5]:
            continue
        slots=[int(v.split(':')[0]) for v in t[9].split(',')]
        if min(slots[:2])<0:
            continue
        tag='lex1p'+pos
        head=titles[tag]
        alias=head.split('"')[1]
        family,_,title=alias.partition(' — ')
        god='бог' in head.split('", ')[1]
        if not title and not god and len(family.split())==2:
            continue
        name=t[2].title()
        assert name==head.split(',')[0] and family.split()[0]==name.split()[0]
        assert bool(title)==any(v>=0 for v in slots[2:]),(head,t)
        yield key,(tag,name,alias,title,god)


def check(n,trial):
    old=W/'screens'/PRIOR[n]
    current=W/'screens'/trial
    assert read(current/'status.txt').strip().endswith('test finished')
    cast=dict(named(n,old))
    errors=[]
    count=collections.Counter()
    for key,(tag,name,alias,title,god) in cast.items():
        if title:
            count['epithets']+=1
        elif len(alias.split(' '))>=3:
            count['families']+=1
        if god:
            count['deities']+=1
        first=Page(current/(tag+'.txt')).paras[0]
        if title:
            title=action_caption(n,tag,title)
        intro=name+(' по прозвищу «'+title+'»' if title else '')+' — '
        if not first.text.startswith(intro):
            errors.append(('intro',tag,intro,first.text[:150]))
    assert tuple(count[k] for k in ('epithets','families','deities'))==EXPECTED[n],count
    for src in glob_pages(old, 'lex[1256789]p*.txt'):
        # Skip pages that do not mention a candidate even once.
        before=Page(src)
        if not any(key in cast for p in before.paras for kind,key in p.links if kind=='0'):
            continue
        out=Page(current/src.name)
        assert len(before.paras)==len(out.paras)
        for i,(p,q) in enumerate(zip(before.paras,out.paras)):
            if not p.links:
                continue
            # A theft can now end on the linked place itself. The text
            # after that link used to be a separate, unlinked clause.
            u,v=([r for r in pieces(body) if r[0]!='-1'] for body in (p,q))
            assert [r[:2] for r in u]==[r[:2] for r in v],(src.name,i)
            for (_,key,label),(kind,_,changed) in zip(u,v):
                if kind!='0' or key not in cast:
                    continue
                tag,name,alias,title,god=cast[key]
                if alias not in label:
                    continue
                # A cross-reference can include an inflected rank or species.
                lead,_,tail=label.partition(alias)
                if tail.rstrip('.,!?»') or not re.fullmatch('[А-ЯЁа-яё «-]*',lead):
                    continue
                count['self' if src.stem==tag else 'peers']+=1
                if '«' in lead:
                    count['quoted']+=1
                if alias in changed or name.split()[1][:-1] not in changed:
                    errors.append(('link',src.stem,i,key,label,changed))
    print(trial,dict(count),'failures',len(errors))
    write(REP/f'epithets-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'epithets-{trial}.json',count)
    for problem in errors[:3]:
        print(problem)
    return not errors and count['self']>0 and count['peers']>0


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(int(n),trial) for n,trial in (s.split(':') for s in sys.argv[1:])])
