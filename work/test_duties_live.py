"""Verify appointments at a building, journeys, returns and hunts in all their views."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages, page_file
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_places_live import captions
from test_relations_live import pieces, source_date
from test_site_forms import FORMS, title

PRIOR={3:'tryWorldBook67',6:'tryWorldBook68',8:'tryWorldBook69',9:'tryBook65'}
PROBE={3:75,6:76,8:77,9:78}
EXPECTED={3:(70,14,68,6,6,1,24,25,49,51),6:(126,27,57,2,5,0,38,31,69,40),
          8:(7,1,13,0,0,0,14,14,28,7),9:(2,0,2,0,0,0,4,7,11,0)}
LINKS={'0':('start','stop'),'1':('rule','resign'),'3':('reside','leave')}
WORDS={
    'start':('начал работать в','начала работать в'),
    'stop':('перестал работать в','перестала работать в'),
    'rule':('правил из','правила из'),
    'resign':('перестал править из','перестала править из'),
    'reside':('поселился в','поселилась в'),
    'leave':('съехал из','съехала из'),
    'trip':('отправился в край','отправилась в край','отправилось в край'),
    'below':('отправился в глубины мира.','отправилась в глубины мира.','отправилось в глубины мира.'),
    'return':('вернулся','вернулась','вернулось'),
    'hunt':('начал охоту на великих зверей в краю','начала охоту на великих зверей в краю'),
}
BUILDINGS={
    '0':('медовом зале','медового зала'),'1':('крепости','крепости'),'2':('храме','храма'),
    '6':('подземелье','подземелья'),'7':('шпиле преисподней','шпиля преисподней'),
    '8':('таверне','таверны'),'9':('библиотеке','библиотеки'),
    '10':('счётном дворе','счётного двора'),'11':('зале гильдии','зала гильдии'),
}
GROUPS={'0':'цивилизации','1':'сообществу','5':'религиозной общине','7':'общине изгоев',
        '9':'торговой компании','10':'гильдии'}
VERBS={'started working at':'start','stopped working at':'stop','ruled from':'rule',
       'stopped ruling from':'resign','took up residence in':'reside','moved out of':'leave',
       'returned to':'return','made a journey to':'trip','began hunting great beasts in':'hunt'}


def event_key(e,props):
    if e['kind'] in ('ADD_HF_SITE_LINK','REMOVE_HF_SITE_LINK'):
        action=LINKS[e['type']][e['kind'].startswith('REMOVE')]
        return action,source_date(e),e['histfig'],e['site'],e['structure'],e['civ']
    if e['kind']=='HIST_FIGURE_TRAVEL':
        if e['reason.is_return']=='true':
            action,where='return',e['site']
        elif e['layer']!='-1':
            action,where='below',e['layer']
        else:
            action,where='trip',e['region']
        return action,source_date(e),e['group'],where
    if e['kind']=='CHANGE_HF_JOB' and e['region']!='-1' and props['profession'][e['new_job']]=='BEAST_HUNTER':
        return 'hunt',source_date(e),e['hfid'],e['region']


def identify(p,tag,links):
    if ' {0} ' not in p.raw or not p.raw.startswith('In '):
        return
    t=pieces(p)
    if len(t)<4 or t[0][0]!='-1' or t[1][0]!='0' or t[2][0]!='-1':
        return
    action=VERBS.get(t[2][2])
    if not action:
        return
    if action=='trip' and t[3][0]=='5':
        action='below'
    key=action,t[0][2],t[1][1],t[3][1]
    if t[3][0]!='7':
        return key
    slot=next(row[5] for row in p.bag if row[6]=='7')
    site,building=links[tag,slot]
    assert site==t[3][1] and t[-1][:2]==('1',site)
    return (*key,building,t[5][1] if len(t)==8 else '-1')


def check(n,trial):
    props,objs,events,get=load(n)
    home=W/'screens'
    src=home/next(f for k,w,f in TRIALS if k==n)
    prior,dest,probe=home/PRIOR[n],home/trial,home/f'tryGenAccess{PROBE[n]}'
    assert read(dest/'status.txt').strip().endswith('test finished')
    headers=captions(prior,n)
    idx={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','site','entity')}
    names={u:headers['lex1p'+pos].partition(',')[0] for u,pos in idx['hf'].items()}
    entity={u:headers['lex7p'+pos].split('"')[1] for u,pos in idx['entity'].items() if '"' in headers['lex7p'+pos]}
    regions={v[2]:headers['lex5p'+v[1]].split('"')[1] for line in read(probe/'subjects.txt').split('\n')
             if line.startswith('map\t') for v in [line.split('\t')]}
    site={u:(FORMS[title(prior/f'lex2p{pos}.txt')],headers['lex2p'+pos].partition(',')[0]) for u,pos in idx['site'].items()}
    rows=[line.split('\t') for line in read(probe/'structures.txt').split('\n') if line]
    kind={(r[1],r[2]):r[4] for r in rows if r[0]=='structure'}
    page={(r[2],r[3]):'lex8p'+r[1] for r in rows if r[0]=='index'}
    def buildings(folder):
        return {(r[0],r[1]):(r[2],r[3]) for line in read(folder/'structureLinks.txt').split('\n') if line for r in [line.split('\t')]}
    links=buildings(prior)
    assert links==buildings(dest)
    events_by_key=collections.defaultdict(list)
    totals=collections.Counter()
    for e in events:
        k=event_key(e,props)
        if not k:
            continue
        siblings=events_by_key[k]
        if siblings:
            assert k[0]=='return' and int(siblings[-1]['s'])<int(e['s']) and siblings[-1]['id']!=e['id'],k
        siblings.append(e)
        totals[k[0]]+=1
    counts=collections.Counter()
    errors=[]
    hits=collections.defaultdict(list)
    for f in glob_pages(src, 'lex[125678]p*.txt'):
        if f.stem not in headers:
            continue
        data=page_file(f).read_bytes()
        if not any(w in data for w in (b'ruled',b'ruling',b'working',b'residence',b'moved',b'journey',b'returned',b'hunting')):
            continue
        targets=[(i,k) for i,p in enumerate(Page(f).paras) if (k:=identify(p,f.stem,links))]
        if not targets:
            continue
        old,new=Page(prior/f.name),Page(dest/f.name)
        assert len(new.paras)==len(old.paras)
        for i,k in targets:
            action,stamp,u,s,*rest=k
            e=events_by_key[k][hits[k].count(f.stem[3])]
            hits[k].append(f.stem[3])
            prev,now=pieces(old.paras[i]),pieces(new.paras[i])
            assert [q[:2] for q in prev]==[q[:2] for q in now],(f.stem,i,k)
            assert prev[1][:2]==('0',u)
            sex,race=objs['hf'][u][:2]
            gender=int(sex=='0')
            text=[dates(e['y'],e['s'])[1]]
            if sex=='-1':
                label=objs['race'][race][1]
                if label=='сиреневое исчадие':
                    gender=2
                assert label in ('дьявол цвета морской волны','сиреневое исчадие','человек-слизень')
                text.append(label if label=='человек-слизень' else label+' по имени')
            elif role:=re.match('^([а-яё -]+) [А-ЯЁ]',prev[1][2]):
                text.append(role[1].replace('спутницой ','спутницей '))
            text.extend([names[u],WORDS[action][gender]])
            if rest:
                b,holder=rest
                assert prev[3][:2]==('7',s) and prev[5][:2]==('1',s)
                if f.stem[3]=='8':
                    assert f.stem==page[s,b]
                header=headers[page[s,b]]
                building=header.split('"')[1] if '"' in header else header.partition(',')[0]
                text.extend((BUILDINGS[kind[s,b]][action in ('rule','resign','leave')],
                             '«'+building+'»',site[s][0][1],site[s][1]+'.'))
                if holder!='-1':
                    assert prev[7][:2]==('6',holder)
                    text.extend(('Здание принадлежало',GROUPS[objs['civ'][holder][0]],'«'+entity[holder]+'».'))
            elif action=='return':
                text.extend((site[s][0][0],site[s][1]+'.'))
            elif action!='below':
                text.append('«'+regions[s]+'».')
            needed=' '.join(text)
            if new.paras[i].text!=needed:
                errors.append((f.stem,i,e['id'],action,needed,new.paras[i].text))
            counts['views']+=1
            counts[('male','female','neuter')[gender]]+=1
    for k,events in events_by_key.items():
        required={'trip':'15','below':'16','return':'12','hunt':'15','start':'128','stop':'128'}.get(k[0],'1278')
        if sorted(hits[k])!=sorted(required*len(events)):
            errors.append(('page count',[e['id'] for e in events],k,required,hits[k]))
    write(REP/f'duties-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'duties-{trial}.json',{'events':totals,'stats':counts})
    print(trial,dict(totals),dict(counts),'failures',len(errors))
    for problem in errors[:2]:
        print(problem)
    assert tuple(totals[k] for k in WORDS)==EXPECTED[n] and not errors,(totals,EXPECTED[n])


if __name__=='__main__':
    assert len(sys.argv)>1
    for value in sys.argv[1:]:
        n,trial=value.split(':')
        check(int(n),trial)
