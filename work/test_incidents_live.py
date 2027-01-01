"""Check battle rosters, old and new link order and the incident records in each save."""

import itertools
import re
import sys
from collections import Counter, defaultdict

from common import REP, W, dec, read, savejson, write
from history_rows import open_rows, page_file
from leg_corpus import Page
from test_chronicle_live import dates
from test_site_forms import FORMS, ORIGINS, title as site_kind

PRIOR={3:'tryWorldBook74',6:'tryWorldBook75',8:'tryWorldBook76',9:'tryBook68'}
PROBE={3:84,6:85,8:86,9:87}
# All appearances, including both ends of a journey and related buildings.
EXPECTED={3:(924,5,556,78,1527),6:(5211,39,1080,114,1379),
          8:(208,1,260,50,308),9:(169,0,170,18,470)}
HARM={
    'разбивает':('0','разбил','разбила','разбило'),
    'отсекает':('1','отсёк','отсекла','отсекло'),
    'рассекает':('1','рассёк','рассекла','рассекло'),
    'вырезает':('1','вырезал','вырезала','вырезало'),
    'пронзает':('2','пронзил','пронзила','пронзило'),
    'выкалывает':('2','выколол','выколола','выкололо'),
    'срывает':('2','сорвал','сорвала','сорвало'),
    'отрывает':('3','оторвал','оторвала','оторвало'),
    'вырывает':('3','вырвал','вырвала','вырвало'),
    'разрывает':('3','разорвал','разорвала','разорвало'),
}
PLURALS=dict(x.split('|') for x in """аллигаторы|аллигаторов
белые медведи|белых медведей
болтуны|болтунов
гигантские голубые сойки|гигантских голубых соек
гигантские кеа|гигантских кеа
гигантские койоты|гигантских койотов
гигантские крысы|гигантских крыс
гигантские летучие мыши|гигантских летучих мышей
гигантские панголины|гигантских панголинов
гигантские пещерные жабы|гигантских пещерных жаб
гигантские пещерные ласточки|гигантских пещерных ласточек
гигантские протеи|гигантских протеев
гребнистые крокодилы|гребнистых крокодилов
гризли|гризли
двугорбые верблюды|двугорбых верблюдов
карнотавры|карнотавров
леопарды|леопардов
лосептицы|лосептиц
львы|львов
носороги|носорогов
одногорбые верблюды|одногорбых верблюдов
пещерные драконы|пещерных драконов
пещерные крокодилы|пещерных крокодилов
прожорливые пещерные ползуны|прожорливых пещерных ползунов
рутереры|рутереров
рыжие рыси|рыжих рысей
слепые пещерные медведи|слепых пещерных медведей
спинозавры египетские|спинозавров египетских
тигры|тигров
ягуары|ягуаров""".splitlines())


def part_name(name):
    if ', ' in name:
        digit,limb=name.split(', ')
        foot={'левая кисть':'левой руке','правая кисть':'правой руке',
              'левая ступня':'левой ноге','правая ступня':'правой ноге'}
        return digit.removesuffix(' ноги')+' на '+foot[limb]
    if name=='верх тела':
        return 'верхнюю часть тела'
    if name=='низ тела':
        return 'нижнюю часть тела'
    words={'левая':'левую','правая':'правую','верхняя':'верхнюю','нижняя':'нижнюю',
           'губа':'губу','голова':'голову','лапа':'лапу','шея':'шею','щека':'щёку','ступня':'ступню'}
    return ' '.join(words.get(s,s) for s in name.split())


def records(folder,filename):
    return [s.split('\t') for s in read(folder/(filename+'.txt')).split('\n') if '\t' in s]


def links(p):
    return [(kind,id) for (_,kind,id),_ in itertools.groupby(p.bag,lambda w:w[5:8]) if kind!='-1']


RAIDS={'Нападение':'','Буйство':'','Второй':'второго ','Второе':'второго ',
       'Третий':'третьего ','Четвёртый':'четвёртого ','Пятый':'пятого ',
       'Пятое':'пятого ','Шестой':'шестого '}


def location_names(n):
    source={3:'tryWorldBook3',6:'tryWorldBook4',8:'tryWorldBook1',9:'tryBook5'}[n]
    sites={}
    for row in records(W/'screens'/f'tryGenAccess{n}','properties'):
        if row[:2]!=['ui','site']:
            continue
        path=W/'screens'/source/f'lex2p{row[2]}.txt'
        with page_file(path).open('rb') as f:
            name=dec(f.readline()).split(',')[0]
        sites[row[3]]=name,site_kind(path)
    return sites


def check(n,trial,thefts_only=False):
    base=W/'screens'
    prior,probe,dest=base/PRIOR[n],base/f'tryGenAccess{PROBE[n]}',base/trial
    assert read(dest/'status.txt').strip().endswith('test finished')
    survey=records(probe,'campaigns')
    people=records(probe,'population')
    races={r[1]:r[3:5] for r in people if r[0]=='race'}
    gender={r[1]:2 if r[4]=='0' else 3 if r[4]=='-1' and races[r[2]][0]=='сиреневое исчадие'
            else 1 for r in people if r[0]=='person' and r[2] in races}
    battles={r[1]:r for r in survey if r[0]=='battle'}
    body={r[1]:r[3] for r in survey if r[0]=='body'}
    animals={r[1]:races[r[2]][1] for r in survey if r[0]=='pet'}
    owners={r[1]:r[2] for r in survey if r[0]=='owner'}
    index=defaultdict(list)
    events=defaultdict(set)
    for r in survey:
        if r[0]=='fighter':
            _,eid,side,_,hf=r
            if side not in ('attacker_hf','defender_hf'):
                continue
            b=battles[eid]
            loc=('1',b[4]) if b[4]!='-1' else ('4',b[5])
            stamp,date=dates(b[2],b[3])
            index['battle',stamp,hf,loc].append((eid,date,side))
        if r[0]!='incident':
            continue
        _,kind,eid,fields=r
        e=dict(x.split('=',1) for x in fields.split(';'))
        stamp,date=dates(e['year'],e['seconds'])
        if kind=='HIST_FIGURE_WOUNDED':
            k=('wound',stamp,e['wounder'],e['woundee'],body[eid],e['injury_type'])
        elif kind=='HIST_FIGURE_NEW_PET':
            loc=('4',e['region']) if e['region']!='-1' else ('5',e['layer'])
            k=('pet',stamp,owners[eid],loc,animals[eid])
        elif kind=='ITEM_STOLEN' and e['theft_method']=='0':
            k=('theft',stamp,e['histfig'],e['site'],e['stash_site'],e['item'],e['structure']!='-1')
        else:
            continue
        events[k[0]].add(eid)
        index[k].append((eid,date,None))
    stats=Counter()
    observed=defaultdict(set)
    errors=[]
    locations=location_names(n)
    copies=defaultdict(set)
    page=None
    with open_rows(REP/PRIOR[n]) as f:
        for line in f:
            stem,pos,old,source,mask=line.rstrip('\n').split('\t')
            if 'участвует в сражении' in old:
                kind='battle'
            elif 'приручает местных животных' in old:
                kind='pet'
            elif ' похищает ' in old and 'во время события' in old:
                kind='theft'
            elif re.search('was (?:slashed|torn|stabbed|ripped|smashed)(?: out| off)? by ',mask):
                kind='wound'
            else:
                continue
            if thefts_only and kind!='theft':
                continue
            if page!=stem:
                a,b=Page(prior/(stem+'.txt')),Page(dest/(stem+'.txt'))
                page=stem
            prev,now=a.paras[int(pos)],b.paras[int(pos)]
            assert prev.text==old
            after=now.full
            before=prev.full
            stats[kind]+=1
            targets=links(prev)
            assert targets[0][0]=='0' and targets==links(now),(trial,stem,pos,targets,links(now))
            actor=targets[0][1]
            g=gender[actor]
            stamp=before[0]
            key=(kind,stamp,actor)
            if kind=='battle':
                key+=(targets[1],)
            elif kind=='pet':
                animal=re.search(r'tamed the (.+?) of \{',mask)[1]
                key+=(targets[1],animal)
            elif kind=='wound':
                name=re.search(r"(?:'s |s' )(.+?) was (?:slashed|torn|stabbed|ripped|smashed)",source)[1].split("'s ")[-1]
                action=HARM[before[2].split()[0]]
                key+=(targets[1][1],name,action[0])
            else:
                sites=[v for t,v in targets if t=='1']
                art=next((v for t,v in targets if t=='3'),'-1')
                building=any(t=='7' for t,v in targets)
                key+=(sites[0],sites[1] if len(sites)>1 else '-1',art,building)
            matching=index[key]
            assert matching and len({r[1] for r in matching})==1,(n,stem,pos,key,old)
            observed[kind].update(row[0] for row in matching)
            def expect(value,test):
                if not value:
                    errors.append((stem,pos,test,old,now.text))
            expect(after[0]==matching[0][1],'date')
            expect(now.text.endswith('.'),'stop')
            if kind=='battle':
                merc='по найму' in before[2]
                if merc:
                    stats['mercenary']+=1
                title=re.search('«[^»]+»',before[2])[0]
                verb=('', 'сражался','сражалась','сражалось')[g]+' по найму в битве' if merc else (
                    ('','участвовал','участвовала','участвовало')[g]+' в сражении')
                sides={r[2] for r in matching}
                assert len(sides)==1,(n,stem,pos,sides)
                if targets[1][0]=='1':
                    how=', защищая' if 'defender_hf' in sides else ', атакуя'
                else:
                    how=' в краю'
                expect(after[2].startswith(verb+' '+title+how),'participation')
                if len(targets)>2:
                    expect(after[4:]==before[4:],'company')
                    stats['company']+=1
            elif kind=='pet':
                verb=('','приручил','приручила','приручило')[g]
                place=' в краю' if targets[1][0]=='4' else ' в'
                expect(after[2]==verb+' '+PLURALS[animal]+place,'animal')
            elif kind=='wound':
                expect(after[2]==action[g]+' '+part_name(name)+' у','injury')
            else:
                verb=('','похитил','похитила','похитило')[g]
                expect(after[2].startswith(verb+' '),'theft')
                title=re.search('во время события «.+»',old)[0]
                if 'во время события «' in now.text:
                    # Preserve the checks for the archived 1.0.3 runs.
                    title=title.replace('в Нырнувшой Порче»','в Нырнувшей Порче»')
                    expect(title in now.text,'event name')
                    stats['old_titles']+=1
                else:
                    stats['episodes']+=1
                    place,category=locations[sites[0]]
                    ordinal=title.split('«')[1].split()[0]
                    origin=ORIGINS[category].split(' ',1)[1]
                    if ordinal in RAIDS:
                        stats['raids']+=1
                        target=FORMS[category][0].split(' ',1)[1]
                        expect('во время '+RAIDS[ordinal]+'набега на '+target+' '+place in now.text,'raid')
                        expect(' (' in after[1] and after[1].endswith(')'),'attacker species')
                    else:
                        expect('кража в ' in title.lower(),'theft label')
                        expected=(origin if building else FORMS[category][1])+' '+place
                        expect(expected in now.text,'theft site')
                        if ordinal=='Кража':
                            expect('кража в истории' not in now.text,'unmarked theft')
                        else:
                            summary='Это была '+ordinal.lower()+' кража в истории '+origin+'.'
                            expect(summary in now.text,'theft number')
                            if len(sites)>1:
                                pronoun=('','он','она','оно')[g]
                                expect(summary+' Затем '+pronoun+' ' in now.text,'pronoun')
                    for eid,_,_ in matching:
                        copies[eid].add(re.sub(r' \([^()]*\) (?=похитил)',' ',now.text,count=1))
                if len(sites)>1:
                    verb=('','унёс','унесла','унесло')[g]
                    name,category=locations[sites[1]]
                    expect(now.text.endswith(' '+verb+' добычу '+FORMS[category][0]+' '+name+'.'),'destination')
                if building:
                    stats['building']+=1
                    item=3 if art=='-1' else 5
                    expect(after[item].startswith('«') and after[item].endswith('»'),'building')
                if art!='-1':
                    stats['artifact']+=1
                    assert (n,art)==(3,'19')
                    expect('плиту «Погребённая судьба» на рынке «Серебряная Плитка»' in now.text,'slab')
                expect(not re.search('поджелудочную железа|слоновая костян|рог (.+?) серьга|из хрустали',now.text),'item')
    for kind,all_ids in events.items():
        if thefts_only and kind!='theft':
            continue
        assert observed[kind]==all_ids,(kind,all_ids-observed[kind])
        stats[kind+'_events']=len(all_ids)
    count=tuple(stats[k] for k in ('battle','mercenary','wound','pet','theft'))
    expected=EXPECTED[n] if not thefts_only else (0,0,0,0,EXPECTED[n][-1])
    assert count==expected,(n,count,expected)
    if thefts_only or stats['episodes']:
        assert stats['episodes']==stats['theft'] and not stats['old_titles'],stats
        assert stats['raids']=={3:207,6:122,8:62,9:2}[n],stats
        assert set(copies)==events['theft']
        assert all(len(q)==1 for q in copies.values()),[k for k,q in copies.items() if len(q)!=1][:4]
    write(REP/f'incidents-{trial}.tsv',''.join('\t'.join(row)+'\n' for row in errors))
    savejson(REP/f'incidents-{trial}.json',{'coverage':stats,'failures':len(errors)})
    print(trial,dict(stats),'failures',len(errors))
    for report in errors[:2]:
        print(report)
    return not errors


if __name__=='__main__':
    args=sys.argv[1:]
    thefts_only=args[:1]==['--thefts']
    if thefts_only:
        args=args[1:]
    assert args
    assert all([check(int(n),tag,thefts_only) for n,tag in (s.split(':') for s in args)])
