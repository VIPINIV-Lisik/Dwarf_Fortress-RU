"""Verify casualty reports against history IDs and the original UI's link order.

English UI verbs identify the event independently of the Russian predicate.
The preserved older capture supplies only the original role, animal case
and weapon inscription. Names, places and dates come from separate records.
"""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_duels_live import name_case, species
from test_places_live import captions
from test_relations_live import pieces, source_date
from test_site_forms import FORMS, title

BEFORE={3:'tryWorldBook64',6:'tryWorldBook65',8:'tryWorldBook66',9:'tryBook63'}
PROBE={3:73,6:74,8:72,9:71}
EXPECTED={3:(849,425,3726),6:(1398,387,5335),8:(341,264,1830),9:(146,45,609)}
CAUSE={
    'was struck down by':7,'struck down':7,'died of old age.':0,
    'was shot and killed by':3,'shot and killed':3,'was murdered by':20,'murdered':20,
    'was buried alive by':33,'buried':33,'was drowned by':34,'drowned':34,
    'was fed to beasts by':36,'fed':36,'was hacked to pieces in':37,
    'leapt from a great height in':52,'was executed in':54,'devoured':-1,
}
PASSIVE={7:('погиб при нападении','погибла при нападении','погибло при нападении'),
         20:('погиб от руки','погибла от руки','погибло от руки'),
         3:('погиб от выстрела','погибла от выстрела','погибло от выстрела')}
ACTIVE={7:('сразил','сразила','сразило'),20:('убил','убила','убило'),3:('застрелил','застрелила','застрелило'),
        -1:('пожрал','пожрала','пожрало'),33:('похоронил','похоронила','похоронило'),
        34:('утопил','утопила','утопило'),36:('отдал','отдала','отдало')}
SINGLE={0:('умер от старости.','умерла от старости.'),
        37:('погиб под рубящими ударами','погибла под рубящими ударами'),
        52:('бросился с большой высоты','бросилась с большой высоты'),
        54:('был казнён','была казнена')}


def identify(p):
    if not p.raw.startswith('In ') or ' {0} ' not in p.raw:
        return
    t=pieces(p)
    if len(t)<3 or t[0][0]!='-1' or t[1][0]!='0' or t[2][0]!='-1':
        return
    u,verb=t[1][1],t[2][2]
    v=t[3][1] if len(t)>=4 and t[3][0] in ('0','6') else '-1'
    kind=CAUSE.get(verb)
    animal=''
    if m:=re.fullmatch(r'was struck down by an? (.+) in',verb):
        kind,animal=7,m[1]
    if m:=re.fullmatch(r'devoured an? (.+) of',verb):
        kind,animal=-1,m[1]
    if kind is None:
        return
    if kind not in SINGLE and kind!=-1 and not verb.startswith('was '):
        u,v=v,u
    where=next(((a,b) for a,b,word in t if a in ('1','4')),('0','-1'))
    return (kind,t[0][2],u,v,where,animal)


def event_key(e,animals):
    animal=''
    if e['kind']=='HIST_FIGURE_DIED':
        region=e['subregion']
        u,v=e['victim_hf'],e['slayer_hf']
        kind=int(e['death_cause'])
        if kind==7 and v=='-1':
            animal=animals[e['slayer_race'],e['slayer_caste']]
    elif e['kind']=='CREATURE_DEVOURED':
        kind,region=-1,e['region']
        u,v=e['eater'],e['victim']
        if v=='-1':
            v=e['entity']
            animal=animals[e['race'],e['caste']]
    else:
        return
    where=('1',e['site']) if e['site']!='-1' else ('4',region) if region!='-1' else ('0','-1')
    return (kind,source_date(e),u,v,where,animal)


def check(n,trial):
    props,objs,events,get=load(n)
    home=W/'screens'
    src=home/next(f for k,w,f in TRIALS if k==n)
    prior,dest,probe=home/BEFORE[n],home/trial,home/f'tryGenAccess{PROBE[n]}'
    assert read(dest/'status.txt').strip().endswith('test finished')
    headers=captions(prior)
    idx={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','site','entity')}
    names={u:headers['lex1p'+pos].partition(',')[0] for u,pos in idx['hf'].items()}
    entity={u:headers['lex7p'+pos].split('"')[1] for u,pos in idx['entity'].items() if '"' in headers['lex7p'+pos]}
    regions={v[2]:headers['lex5p'+v[1]].split('"')[1] for line in read(probe/'subjects.txt').split('\n')
             if line.startswith('map\t') for v in [line.split('\t')]}
    animals={(r[1],r[2]):r[3] for line in read(probe/'population.txt').split('\n') if line.startswith('caste\t')
             for r in [line.split('\t')]}
    sites={u:FORMS[title(prior/f'lex2p{pos}.txt')][1]+' '+headers['lex2p'+pos].partition(',')[0]
           for u,pos in idx['site'].items()}
    by_key=collections.defaultdict(list)
    counts=collections.Counter()
    for e in events:
        k=event_key(e,animals)
        if k:
            by_key[k].append(e)
            counts[e['kind']]+=1
    errors=[]
    hits=collections.defaultdict(list)
    def person(u,shown,case=1):
        sex,race=objs['hf'][u][:2]
        name=names[u]
        if sex=='-1':
            label=objs['race'][race][1]
            if label in ('сиреневое исчадие','дьявол цвета морской волны'):
                form=label if case==1 else ('сиреневого исчадия' if case==2 else label) if label.startswith('сиреневое') else 'дьявола цвета морской волны'
                return form+' по имени '+name,2 if label.startswith('сиреневое') else 0
            return species(label,name,{1:8,2:7,4:1}[case]),0
        assert sex in ('0','1')
        role=re.match('^([а-яё -]+) [А-ЯЁ]',shown)
        prefix=(role[1].replace('спутницой ','спутницей ')+' ') if role else ''
        if case==2 and prefix=='вывернутой женщина ':
            prefix='вывернутой женщины '
        return prefix+name_case(name,sex=='0',{1:8,2:7,4:1}[case]),int(sex=='0')
    for f in glob_pages(src, 'lex[12579]p*.txt'):
        if f.stem not in headers:
            continue
        targets=[(i,k) for i,p in enumerate(Page(f).paras) if (k:=identify(p))]
        if not targets:
            continue
        before=Page(prior/f.name)
        after=Page(dest/f.name)
        assert len(after.paras)==len(before.paras)
        for i,k in targets:
            cause,stamp,u,v,where,animal=k
            assert k in by_key,(f.stem,i,k)
            e=by_key[k][0]
            prev,now=pieces(before.paras[i]),pieces(after.paras[i])
            assert [r[:2] for r in prev]==[r[:2] for r in now],(f.stem,i,'order')
            hits[k].append((f.stem,i))
            passive=cause!=-1 and prev[1][1]==u
            first,last=(u,v) if passive or cause==-1 else (v,u)
            assert prev[1][1]==first,(f.stem,i,prev,k)
            if last!='-1':
                assert prev[3][1]==last
            actor,gender=person(first,prev[1][2])
            rows=[dates(e['y'],e['s'])[1],actor]
            if cause in SINGLE:
                rows.append(SINGLE[cause][gender])
            else:
                rows.append((PASSIVE if passive else ACTIVE)[cause][gender])
                if animal:
                    if cause==-1:
                        assert objs['civ'][v][0]=='1'
                        food=re.fullmatch('пожирает (.+) из',prev[2][2])
                        rows.extend((food[1],'из сообщества','«'+entity[v]+'»'))
                    else:
                        rows.append(re.fullmatch('гибнет от руки (.+) в',prev[2][2])[1])
                    counts['unnamed']+=1
                else:
                    rows.append(person(last,prev[3][2],2 if passive else 4)[0])
                if cause==33:
                    rows.append('заживо')
                if cause==36:
                    rows.append('на растерзание зверям')
            if where[0]=='1':
                rows.append(sites[where[1]]+'.')
            elif where[0]=='4':
                rows.append('в краю «'+regions[where[1]]+'».')
            if len(prev)==8:
                assert prev[7][0]=='2' and prev[6][2]=='Орудие убийства —'
                rows.extend((prev[6][2],prev[7][2]))
                counts['weapon']+=1
            needed=' '.join(rows)
            if after.paras[i].text!=needed:
                errors.append((f.stem,i,e['id'],cause,needed,after.paras[i].text))
            counts['views']+=1
            counts['female' if gender==1 else 'neuter' if gender==2 else 'male']+=1
    for k,events in by_key.items():
        kind,stamp,u,v,where,animal=k
        n_events=len(events)
        assert n_events==1 or (kind==-1 and animal)
        sections='1'
        if v!='-1':
            sections+='7' if kind==-1 and animal else '1'
        if where[0]=='1':
            sections+='2'
        if events[0].get('region',events[0].get('subregion'))!='-1':
            sections+='5'
        required=collections.Counter(sections*n_events)
        found=collections.Counter(t[3] for t,i in hits[k])
        assert found['9']<=1
        found.pop('9',None)
        if required!=found:
            errors.append(('page count',events[0]['id'],kind,sorted(required.elements()),sorted(found.elements())))
        if n_events>1:
            counts['grouped animals']+=n_events
    metrics=(counts['HIST_FIGURE_DIED'],counts['CREATURE_DEVOURED'],counts['views'])
    write(REP/f'deaths-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'deaths-{trial}.json',counts)
    print(trial,dict(counts),'failures',len(errors))
    for problem in errors[:2]:
        print(problem)
    assert metrics==EXPECTED[n] and not errors,(metrics,EXPECTED[n])


if __name__=='__main__':
    assert len(sys.argv)>1
    for value in sys.argv[1:]:
        n,trial=value.split(':')
        check(int(n),trial)
