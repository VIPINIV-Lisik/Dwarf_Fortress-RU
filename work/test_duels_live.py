"""Verify the Russian account of an encounter in each biography and at its site."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_relations_live import form, pieces, source_date

BEFORE={3:'tryWorldBook43',6:'tryWorldBook44',8:'tryWorldBook45',9:'tryBook50'}
EXPECTED={3:(2146,1970,157,4),6:(2556,2440,171,0),8:(521,507,59,0),9:(456,454,26,0)}
SOURCE={
    0:'{0} fought with {0} While defeated, the latter escaped unscathed.',
    1:'{0} attacked {0}',2:'{0} surprised {0}',3:'{0} ambushed {0}',
    4:'{0} happened upon {0}',5:'{0} cornered {0}',6:'{0} confronted {0}',
    7:"{0} managed to escape from {0} 's onslaught.",
    8:"{0} was forced to retreat from {0} despite the latter's wounds.",
    10:'{0} fought with and subdued {0}',
}
VERBS={
    0:('сразился с','сразилась с'),1:('напал на','напала на'),
    2:('застал','застала'),3:('из засады напал на','из засады напала на'),
    4:('случайно встретил','случайно встретила'),5:('загнал','загнала'),
    6:('вступил в стычку с','вступила в стычку с'),
    7:('сумел спастись от натиска','сумела спастись от натиска'),
    8:('был вынужден отступить, хотя','была вынуждена отступить, хотя'),
    10:('вступил в схватку с','вступила в схватку с'),
}


def species(s,base,kind):
    if kind==8:
        return s+' '+base
    oblique={
        'забытый зверь':('забытого зверя','забытым зверем'),
        'бронзовый колосс':('бронзового колосса','бронзовым колоссом'),
        'человек-слизень':('человека-слизня','человеком-слизнем'),
        'титан тундры':('титана тундры','титаном тундры'),
        'титан холмов':('титана холмов','титаном холмов'),
        'титан зарослей':('титана зарослей','титаном зарослей'),
        'лесной титан':('лесного титана','лесным титаном'),
        'горный титан':('горного титана','горным титаном'),
        'болотный титан':('болотного титана','болотным титаном'),
    }
    return oblique[s][kind in (0,6,10)]+' по имени '+base


def name_case(name,female,kind):
    if kind==8:
        return name
    if kind in (0,6,7,10):
        return form(name,female,kind!=7)
    def acc(w):
        if w.endswith('а') and w[-2:-1] in 'бвгджзклмнпрстфхцчшщ':
            return w[:-1]+'у'
        if w.endswith('я'):
            return w[:-1]+'ю'
        if not female:
            if w[-1] in 'бвгджзклмнпрстфхцчшщ':
                return w+'а'
            if w[-1] in 'ьй':
                return w[:-1]+'я'
        return w
    return ' '.join(acc(w) for w in name.split())


def account(date,kind,first,female,last,other):
    verb=VERBS[kind][female]
    if verb.endswith(' с') and re.match('[сзшж][бвгджзйклмнпрстфхцчшщ]',last,re.I):
        verb+='о'
    story=f'{date} {first} {verb} {last}'
    if kind==0:
        story+='. '+('Её' if female else 'Его')
        story+=(' противница потерпела поражение, но ушла невредимой' if other else
                ' противник потерпел поражение, но ушёл невредимым')
    if kind==2:
        story+=' врасплох'
    if kind==5:
        story+=' в угол'
    if kind==8:
        story+=(' была ранена' if other else ' был ранен')
    if kind==10:
        story+=(' и одержала верх' if female else ' и одержал верх')
    return story+'.'


def check(n,trial):
    _,people,events,get=load(n)
    folder=W/'screens'/trial
    older=W/'screens'/BEFORE[n]
    ref=W/'screens'/next(f for k,w,f in TRIALS if k==n)
    assert read(folder/'status.txt').strip().endswith('test finished')
    pos={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','site')}
    headers={s.split('\t')[0]:s.split('\t')[-1] for s in read(ref/'pages.txt').split('\n') if s}
    names={who:headers['lex1p'+idx].partition(',')[0] for who,idx in pos['hf'].items()}
    wanted=collections.defaultdict(list)
    ids=collections.defaultdict(list)
    counts=collections.Counter()
    seen=collections.defaultdict(set)
    errors=[]
    for e in events:
        if e['kind']!='HIST_FIGURE_SIMPLE_BATTLE_EVENT':
            continue
        kind=int(e['subtype'])
        first,last=e['group1'],e['group2']
        if kind in (7,8):
            first,last=last,first
        raw=source_date(e)+' '+SOURCE[kind]
        k=(raw,first,last)
        ids[k].append(e['id'])
        for who in (first,last):
            wanted['lex1p'+pos['hf'][who]].append((k,e))
        if e['site'] in pos['site']:
            wanted['lex2p'+pos['site'][e['site']]].append((k,e))
    for tag,expect in wanted.items():
        f=tag+'.txt'
        src,before,out=Page(ref/f),Page(older/f),Page(folder/f)
        assert len(src.paras)==len(before.paras)==len(out.paras)
        mapping=collections.defaultdict(list)
        for i,p in enumerate(src.paras):
            if len(p.links)!=2 or '{0}' not in p.raw:
                continue
            members=[r[1] for r in pieces(p) if r[0]=='0']
            if len(members) == 2:
                mapping[p.raw, members[0], members[1]].append(i)
        for k,e in expect:
            raw,u,v=k
            possible=mapping[k]
            if len(possible)!=len(ids[k]):
                errors.append(('placement',tag,e['id'],k,possible))
                continue
            kind=int(e['subtype'])
            date=dates(e['y'],e['s'])[1]
            gender=[people['hf'][who][0] for who in (u,v)]
            if len(possible)!=1:
                counts['ambiguous']+=1
                for i in possible:
                    if out.paras[i].text.startswith(date+' '):
                        errors.append(('unsafe',tag,i,e['id']))
                continue
            i=possible[0]
            prev,now=pieces(before.paras[i]),pieces(out.paras[i])
            # English puts "'s onslaught" in a separate unlinked slot,
            # Russian needs it before the second link. Check both orders
            # of linked IDs and the translated slot boundaries.
            def linked(p):
                return [r[:2] for r in p if r[0]!='-1']
            assert linked(pieces(src.paras[i]))==linked(now) and [r[:2] for r in prev]==[r[:2] for r in now],(tag,i)
            female,other=(g=='0' for g in gender)
            def actor(base,shown,case=1):
                role=re.match('^([а-яё -]+) [А-ЯЁ]',shown)
                if not role:
                    return base
                counts['roles']+=1
                value=role[1].replace('спутницой ','спутницей ')
                if case==2:
                    value={'бормочущой женщина':'бормочущей женщины',
                           'вывернутой женщина':'вывернутой женщины'}.get(value,value)
                return value+' '+base
            first=actor(names[u],prev[1][2])
            last=actor(name_case(names[v],other,kind),prev[3][2],2 if kind==7 else 1)
            if gender[0]=='-1':
                first=species(people['race'][people['hf'][u][1]][1],names[u],8)
                counts['explicit species as subject']+=1
            if gender[1]=='-1':
                last=species(people['race'][people['hf'][v][1]][1],names[v],kind)
                counts['explicit species as target']+=1
            phrase=account(date,kind,first,female,last,other)
            if out.paras[i].text!=phrase:
                errors.append(('text',tag,i,e['id'],kind,phrase,out.paras[i].text))
            if tag.startswith('lex2'):
                counts['sites']+=1
            else:
                counts['bios']+=1
                seen[e['id']].add(tag)
            counts['type '+str(kind)]+=1
            if kind in (7,8):
                counts['reversed']+=1
    counts['both bios']=sum(len(s)==2 for s in seen.values())
    counts['unique']=len(seen)
    counts['ambiguous events']=sum(len(k) for k in ids.values() if len(k)>1)
    counts['events without sex']=sum(1 for raw,u,v in ids if '-1' in (people['hf'][u][0],people['hf'][v][0]))
    want=tuple(counts[x] for x in ('unique','sites','events without sex','ambiguous events'))
    assert want==EXPECTED[n] and counts['both bios']*2==counts['bios']==2*counts['unique'],(want,counts)
    print(trial,dict(counts),'failures',len(errors))
    write(REP/f'duels-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'duels-{trial}.json',counts)
    for problem in errors[:2]:
        print(problem)
    return not errors


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(int(n),trial) for n,trial in (s.split(':') for s in sys.argv[1:])])
