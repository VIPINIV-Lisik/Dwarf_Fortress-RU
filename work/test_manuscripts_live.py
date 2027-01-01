"""Verify the type, title, direction and links of a physical written object."""

import re
import sys
from collections import Counter

from common import REP, W, read, savejson, write
from history_rows import open_rows
from leg_corpus import Page
from staging.generator.survey import load
from test_chronicle_live import dates
from test_incidents_live import PRIOR, links, records

COVERAGE={3:(73,160,44,24,15),6:(90,233,41,30,12),8:(20,30,15,6,9),9:(4,6,6,0,0)}
TAGS={'ARTIFACT_CREATED':'created','ARTIFACT_STORED':'stored','ARTIFACT_POSSESSED':'acquired','ARTIFACT_LOST':'lost'}
NOUNS={'SLAB':('плита','плиту'),'BOOK':('кодекс','кодекс'),'TOOL':('свиток','свиток')}
ACTIONS={'created':('создал','создала'),'acquired':('получил','получила'),
         'stored':('оставил на хранение','оставила на хранение')}


def check(n,tag):
    folder=W/'screens'
    src,dest=folder/PRIOR[n],folder/tag
    assert read(dest/'status.txt').strip().endswith('test finished')
    _,objects,events,get=load(n)
    books={r[3]:'lex4p'+r[2] for r in get('properties') if r[:2]==['ui','books']}
    titles={r[0]:r[-1] for r in records(src,'pages')}
    types={}
    for row in records(dest,'artRows'):
        if row[0]!='4':
            continue
        pos,aid,kind=row[1],row[2],row[4]
        assert books[aid]=='lex4p'+pos
        if kind=='TOOL':
            assert row[8]=='свиток',row
        types[aid]=kind
    db={}
    for e in events:
        if e['kind'] not in TAGS:
            continue
        aid=e.get('artifact_id',e.get('artifact'))
        if aid not in books:
            continue
        stamp,date=dates(e['y'],e['s'])
        key=TAGS[e['kind']],stamp,aid
        assert key not in db,key
        db[key]=e,date
    stats=Counter()
    errors=[]
    found=set()
    page=None
    with open_rows(REP/PRIOR[n]) as f:
        for line in f:
            stem,pos,old,source,mask=line.rstrip('\n').split('\t')
            match=re.search(r'\{3\} was (created|stored|lost|acquired)(?: in| by) ',mask)
            if not match:
                continue
            kind=match[1]
            if stem!=page:
                page=stem
                a,b=Page(src/(stem+'.txt')),Page(dest/(stem+'.txt'))
            prev,now=a.paras[int(pos)],b.paras[int(pos)]
            ids=links(prev)
            assert ids==links(now) and prev.text==old
            aid,=[i for k,i in ids if k=='3']
            e,date=db[kind,prev.full[0],aid]
            found.add(e['id'])
            stats[kind]+=1
            first=ids[0][0]=='3'
            stats['passive' if first else 'active']+=1
            actor=e.get('creator_hfid',e.get('histfig','-1'))
            location=e['site']
            if actor!='-1':
                assert ('0',actor) in ids
            if location!='-1':
                assert ('1',location) in ids
            if e.get('subregion_id','-1')!='-1':
                assert ('4',e['subregion_id']) in ids
            if e.get('building','-1')!='-1':
                assert ('7',location) in ids
            subject=types[aid]
            label=titles[books[aid]]
            nom,acc=NOUNS[subject]
            stats[subject]+=1
            if label.startswith('Без названия,'):
                title='без названия'
                stats['anonymous']+=1
            else:
                title=re.search('«.+»',label)[0]
            text=now.text
            def want(ok,why):
                if not ok:
                    errors.append((stem,pos,e['id'],why,label,text))
            want(text.startswith(date+' ') and text.endswith('.'),'date')
            want((nom if first else acc)+' '+title in text,'item')
            if first:
                ending='а' if subject=='SLAB' else ''
                verb={'created':'появилась' if ending else 'появился','stored':'поступил'+ending+' на хранение',
                      'lost':'был'+ending+' утрачен'+ending}[kind]
                want(now.full[2].startswith(verb+' '),'event')
                if actor!='-1':
                    female=objects['hf'][actor][0]=='0'
                    credit=('Её ' if ending else 'Его ')+('создал' if kind=='created' else 'передал')+('а' if female else '')
                    want(now.full[-2]==credit,'credit')
            else:
                female=objects['hf'][actor][0]=='0'
                want(now.full[2]==ACTIONS[kind][female]+' '+acc,'actor')
            if location!='-1':
                place=objects['site'][location][-2]
                if re.fullmatch('[а-яё -]+',place):
                    want(place.title() in text,'place')
    write(REP/f'manuscripts-{tag}.tsv',''.join('\t'.join(row)+'\n' for row in errors))
    stats['events']=len(found)
    assert tuple(stats[k] for k in ('events','created','stored','lost','acquired'))==COVERAGE[n],stats
    savejson(REP/f'manuscripts-{tag}.json',{'coverage':stats,'failures':len(errors)})
    print(tag,dict(stats),'failures',len(errors))
    for report in errors[:2]:
        print(report)
    return not errors


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(int(n),trial) for n,trial in (s.split(':') for s in sys.argv[1:])])
