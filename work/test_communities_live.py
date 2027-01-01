"""Verify the same political relationship from both linked pages in four worlds."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_places_live import captions
from test_relations_live import pieces, source_date

PRIOR={3:'tryWorldBook43',6:'tryWorldBook44',8:'tryWorldBook45',9:'tryBook54'}
EXPECTED={3:(1246,89),6:(1340,97),8:(323,41),9:(233,13)}
LINKS={
    'MEMBER':('became a member of','вступил в','вступила в'),
    'ENEMY':('became an enemy of','стал врагом','стала врагом'),
    'PRISONER':('was imprisoned by','попал в плен к','попала в плен к'),
    'SLAVE':('was enslaved by','попал в рабство к','попала в рабство к'),
}
ACCU={0:'цивилизацию',1:'сообщество',4:'банду',5:'религиозную общину',
      6:'отряд наёмников',7:'общину изгоев',8:'труппу',9:'торговую компанию',10:'гильдию'}
GEN={0:'цивилизации',1:'сообщества',4:'банды',7:'общины изгоев',10:'гильдии'}
DAT={0:'цивилизации',1:'сообществу'}


def check(n,trial):
    props,objects,events,get=load(n)
    home=W/'screens'
    src=home/next(f for k,w,f in TRIALS if k==n)
    prior=home/PRIOR[n]
    dest=home/trial
    assert read(dest/'status.txt').strip().endswith('test finished')
    headers=captions(prior,n)
    idx={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','entity')}
    stats=collections.Counter()
    errors=[]
    views=collections.defaultdict(list)
    checked=collections.defaultdict(set)
    unknown=set()
    for e in events:
        if e['kind']!='ADD_HF_ENTITY_LINK':
            continue
        kind=props['histfig_entity_link_type'][e['link_type']]
        if kind not in LINKS:
            continue
        u,v=e['histfig'],e['civ']
        for tag in ('lex1p'+idx['hf'][u],'lex7p'+idx['entity'][v]):
            views[tag].append((e,kind,u,v))
    for tag,group in views.items():
        path=tag+'.txt'
        original,old,new=Page(src/path),Page(prior/path),Page(dest/path)
        assert len(original.paras)==len(old.paras)==len(new.paras)
        mapping=collections.defaultdict(list)
        for i,p in enumerate(original.paras):
            if len(p.links)!=2 or not p.raw.endswith('{6}'):
                continue
            pp=pieces(p)
            if len(pp)==4 and pp[1][0]=='0' and pp[3][0]=='6':
                mapping[p.raw,pp[1][1],pp[3][1]].append(i)
        for e,kind,u,v in group:
            verb,masc,fem=LINKS[kind]
            k=(source_date(e)+' {0} '+verb+' {6}',u,v)
            assert len(mapping[k])==1,(tag,k,mapping[k])
            i=mapping[k][0]
            before,after=pieces(old.paras[i]),pieces(new.paras[i])
            assert [r[:2] for r in pieces(original.paras[i])]==[r[:2] for r in after],(tag,i)
            actor=objects['hf'][u]
            date=dates(e['y'],e['s'])[1]
            entity=int(objects['civ'][v][0])
            group_name=headers['lex7p'+idx['entity'][v]].split('"')[1]
            who=headers['lex1p'+idx['hf'][u]].partition(',')[0]
            role=re.match('^([а-яё -]+) [А-ЯЁ]',before[1][2])
            if actor[0]=='-1':
                unknown.add(e['id'])
                who=objects['race'][actor[1]][1]+' '+who
            elif role:
                who=role[1]+' '+who
                stats['roles']+=1
            noun=(ACCU if kind=='MEMBER' else GEN if kind=='ENEMY' else DAT)[entity]
            action=fem if actor[0]=='0' else masc
            required=f'{date} {who} {action} {noun} «{group_name}».'
            actual=new.paras[i].text
            if required!=actual:
                errors.append(('text',tag,i,kind,e['id'],required,actual))
            stats[kind]+=1
            checked[e['id']].add(tag)
    stats['both sides']=sum(len(s)==2 for s in checked.values())
    stats['unique']=len(checked)
    stats['unmarked']=len(unknown)
    print(trial,dict(stats),'failures',len(errors))
    write(REP/f'communities-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'communities-{trial}.json',stats)
    for problem in errors[:2]:
        print(problem)
    return not errors and stats['both sides']==stats['unique'] and (len(checked),len(unknown))==EXPECTED[n]


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(int(n),trial) for n,trial in (s.split(':') for s in sys.argv[1:])])
