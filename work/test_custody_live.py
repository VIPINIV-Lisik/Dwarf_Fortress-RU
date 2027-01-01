"""Trace the movement of named artifacts, including each building's local ID."""
from history_rows import open_rows
from collections import Counter, defaultdict
import json
import re
import sys
from common import W, REP, read, savejson, to_tsv, write
from leg_corpus import Page, verify
from screens import verify_finished, verify_overlay
from test_chronicle_live import dates
from test_disguises_live import links, OBLIQUE
from test_possessions_live import CASES

TOTALS={'3':(6,12),'6':(30,56),'8':(6,8),'small':(20,33),
        'classic':(203,285),'legacy':(173,1026),'gold':(402,1587),'big':(267,2341)}
ENTRY=re.compile(rb'\{2\} was (stored|created|lost|found) in |\{0\} (viewed) \{2\}|\{2\} was (recovered) by \{0\} ')
EVENTS={'ARTIFACT_STORED':'stored','ARTIFACT_CREATED':'created','ARTIFACT_LOST':'lost',
        'ARTIFACT_FOUND':'found','ARTIFACT_RECOVERED':'recovered','HF_ACT_ON_ARTIFACT':'viewed'}
FORMS={'created':('создала','создал','создало'),'stored':('оставила','оставил','оставило'),
       'deposit':('передала','передал','передало'),'found':('нашла','нашёл','нашло'),
       'viewed':('осмотрела','осмотрел','осмотрело'),'recovered':('вернула','вернул','вернуло')}
# The first form locates the object. Recovery uses the second form instead.
BUILDINGS={
    'TEMPLE':('в храме','из храма'),'KEEP':('в крепости','из крепости'),
    'MARKET':('на рынке','с рынка'),'TOMB':('в гробнице','из гробницы'),
    'DARK_TOWER':('в тёмной башне','из тёмной башни'),'INN_TAVERN':('в таверне','из таверны'),
    'MEAD_HALL':('в медовом зале','из медового зала'),'LIBRARY':('в библиотеке','из библиотеки'),
    'TOWER':('в башне','из башни'),'DUNGEON':('в подземелье','из подземелья'),
    'UNDERWORLD_SPIRE':('в шпиле преисподней','из шпиля преисподней'),
    'COUNTING_HOUSE':('в счётном дворе','из счётного двора'),'GUILDHALL':('в зале гильдии','из зала гильдии'),
    'HOSPITAL':('в больнице','из больницы'),
}


DESTINATIONS={
    'TEMPLE':'в храм','KEEP':'в крепость','MARKET':'на рынок','TOMB':'в гробницу',
    'DARK_TOWER':'в тёмную башню','INN_TAVERN':'в таверну','MEAD_HALL':'в медовый зал',
    'LIBRARY':'в библиотеку','TOWER':'в башню','DUNGEON':'в подземелье',
    'UNDERWORLD_SPIRE':'в шпиль преисподней','COUNTING_HOUSE':'в счётный двор',
    'GUILDHALL':'в зал гильдии','HOSPITAL':'в больницу',
}


def controls(key):
    wanted=defaultdict(dict)
    with open_rows(REP/CASES[key][0], binary=True) as source:
        for line in source:
            raw=line.rsplit(b'\t',1)[-1]
            m=ENTRY.search(raw)
            if not m:
                continue
            action=next(s.decode('ascii') for s in m.groups() if s)
            pg,pos=line.split(b'\t',2)[:2]
            wanted[pg.decode('ascii')][int(pos)]=(action,raw.decode('utf8').rstrip('\r\n'))
    assert (len(wanted),sum(map(len,wanted.values())))==TOTALS[key]
    return wanted


def focus_pages(key):
    pages=defaultdict(set)
    for name in controls(key):
        section,i=map(int,name[3:].split('p'))
        pages[section].add(i)
    return dict(pages)


def structure_ids(folder):
    result={}
    p=folder/'structureLinks.txt'
    if p.exists():
        for line in read(p).split('\n'):
            if not line:
                continue
            page,slot,site,building=line.split('\t')
            assert result.setdefault((page,slot,site),building)==building
    return result


def survey(folder):
    records=defaultdict(dict)
    events=defaultdict(list)
    for line in read(folder/'movement.txt').split('\n'):
        fields=line.split('\t')
        if fields[0] in ('actor','art','site'):
            records[fields[0]][fields[1]]=fields
        elif fields[0]=='building':
            _,site,building,kind=fields
            records['building'][site,building]=kind
        elif fields[0]=='event':
            _,what,eid,data=fields
            e=dict(x.split('=',1) for x in data.split(';'))
            if what=='HF_ACT_ON_ARTIFACT' and e['action']!='0':
                continue
            obj=e.get('artifact',e.get('artifact_id','-1'))
            actor=e.get('histfig',e.get('creator_hfid','-1'))
            area=e.get('subregion_id',e.get('region','-1'))
            structure=e.get('building',e.get('structure','-1'))
            stamp,date=dates(e['year'],e['seconds'])
            for prefix in {stamp,date}:
                events[EVENTS[what],prefix,obj,actor,e['site'],area,structure].append((eid,date))
    return records,events


def evidence(action,pg,para,structures):
    refs=links(para)
    def single(kind):
        values=[idx for _,k,idx in refs if k==kind]
        assert len(values)<=1,(pg,para.text,kind)
        return values[0] if values else '-1'
    site=single('1')
    building='-1'
    for slot,k,idx in refs:
        if k=='7':
            assert site==idx and building=='-1'
            building=structures[pg,slot,site]
    stamp=re.match(r'^.+? \d+(?:-го|-м)? (?:года|году)\b',para.text)[0]
    item=single('2') if single('3')=='-1' else single('3')
    return action,stamp,item,single('0'),site,single('4'),building


def check(key,trial):
    reference,plain=CASES[key][:2]
    base=W/'screens'
    folder=base/trial
    verify_finished(folder)
    verify_overlay(folder)
    selected=controls(key)
    structures=structure_ids(folder)
    prior=structure_ids(base/reference)
    records,events=survey(folder)
    stats=Counter()
    seen=set()
    used=set()
    names=defaultdict(set)
    problems=[]
    rows=[]
    def visit(pg,new,english):
        seen.add(pg)
        before=Page(base/reference/(pg+'.txt'))
        assert english and len(english.paras)==len(before.paras)==len(new.paras),pg
        assert before.slots==new.slots,pg
        for i,(old,now,src) in enumerate(zip(before.paras,new.paras,english.paras)):
            refs=links(now)
            assert refs==links(old) and now.links==src.links,(pg,i,'links')
            for slot,k,site in refs:
                if k=='7' and prior:
                    assert structures[pg,slot,site]==prior[pg,slot,site],(pg,i,'building')
            if i not in selected[pg]:
                # A book or scroll without a title can use the same passive
                # layout on site pages. Its link must still refer to the object.
                if 'Untitled' in src.text and (m:=re.search(r'\{3\} was (created|lost|stored) in ',src.raw)):
                    action=m[1]
                    fields=evidence(action,pg,old,structures)
                    assert events[fields],(pg,i,fields)
                    art=records['art'][fields[2]]
                    noun={'BOOK':'кодекс','TOOL':'свиток'}[art[2]]
                    assert not art[3] and not art[5] and noun+' без названия' in now.text,(pg,i,art,now.text)
                    assert now.text.startswith(events[fields][0][1]+' '),(pg,i,now.text)
                    stats['untitled checks']+=1
                continue
            action,pattern=selected[pg][i]
            assert pattern==src.raw,(pg,i,src.raw)
            event=evidence(action,pg,old,structures)
            _,stamp,item,actor,site,region,building=event
            options=events[event]
            # Multiple visits to the same building in one month can be
            # indistinguishable. Keep every matching ID and verify their date.
            assert len({date for _,date in options})==1,(pg,i,event,old.text)
            ids=','.join(eid for eid,_ in options)
            used.update(eid for eid,_ in options)
            date=options[0][1]
            text=now.text
            def want(ok,label):
                if not ok:
                    problems.append((pg,i,ids,label,old.text,text))
            want(text.startswith(date+' ') and text.endswith('.'),'date')
            want(re.findall(r'\d+',text)==re.findall(r'\d+',src.text),'numbers')
            want(not re.search(r'[a-zA-Z]|\s{2}|\.\.|Создатель —|Находку делает|передаёт',text),'prose')
            want(not OBLIQUE.search(text),'caption')
            first=refs[0][1]=='2'
            if action=='lost':
                want(' был утрачен ' in text,'lost')
            if action=='stored':
                if first:
                    want(' поступил на хранение ' in text,'storage')
                else:
                    want(' на хранение артефакт ' in text,'storage')
            if actor!='-1':
                who=records['actor'][actor]
                form='deposit' if first and action=='stored' else action
                verb=FORMS[form][{'0':0,'1':1,'-1':2}[who[2]]]
                want(' '+verb+' ' in text,'verb')
                if not re.search('[a-zA-Z]',who[5]):
                    expected=' '.join(s[:1].upper()+s[1:] for s in who[5].split())
                    want(bool(expected) and expected in text,'person')
            else:
                want(action in ('stored','lost'),'actor')
            if site!='-1':
                place=records['site'][site]
                if not re.search('[a-zA-Z]',place[3]):
                    name=' '.join(s[:1].upper()+s[1:] for s in place[3].split())
                    want(bool(name) and name in text,'settlement')
            if building!='-1':
                kind=records['building'][site,building]
                phrase=DESTINATIONS[kind] if first and action=='stored' else BUILDINGS[kind][action=='recovered']
                want(' '+phrase+' «' in text,'building case')
                stats['buildings']+=1
                if kind=='MARKET':
                    stats['market']+=1
            if region!='-1':
                want('в краю «' in text,'region')
            for j,(_,k,idx) in enumerate(refs):
                label=now.full[2*j+1].removesuffix('.')
                if k=='2':
                    want(idx==item and now.full[2*j].endswith('артефакт'),'object')
                    want(label.startswith('«') and label.endswith('»') and len(label)>2,'title')
                    names[idx].add(label)
                if k=='7':
                    want(label.startswith('«') and label.endswith('»'),'building name')
            stats[action]+=1
            if len(options)>1:
                stats['repeated']+=1
            rows.append((pg,i,ids,*event,text))
    verify(trial,plain,visit)
    assert seen==set(selected) and len(rows)==TOTALS[key][1],(key,len(rows))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    assert not {k for k,v in names.items() if len(v)>1},'inconsistent artifact titles'
    stats['pages']=len(seen)
    stats['appearances']=len(rows)
    stats['events']=len(used)
    stats['items']=len(names)
    write(REP/f'custody-{trial}.tsv',to_tsv(rows))
    write(REP/f'custody-{trial}-issues.tsv',to_tsv(problems))
    savejson(REP/f'custody-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,dict(stats),'failures',len(problems),flush=True)
    assert not problems,problems[:2]


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(*arg.split(':'))
