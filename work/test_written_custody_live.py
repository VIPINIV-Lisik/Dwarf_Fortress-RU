"""Verify the physical histories of books, scrolls, slabs and inherited artifacts."""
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
from test_custody_live import BUILDINGS, DESTINATIONS, EVENTS, FORMS, structure_ids

WORLDS={k:v[:2] for k,v in CASES.items()}
WORLDS['9']=('playBook103D9','tryBook5')
TOTALS={'3':(107,243),'6':(147,316),'8':(34,60),'9':(7,12),'small':(101,181),
        'classic':(665,3605),'legacy':(175,7197),'gold':(4324,19849),'big':(1845,7351)}
ACTIONS={**EVENTS,'ARTIFACT_POSSESSED':'acquired'}
VERBS={**FORMS,'acquired':('получила','получил','получило'),
       'inherited':('унаследовала','унаследовал','унаследовало')}
ENTRY=re.compile(rb'\{3\} was (stored|created|lost|found|acquired|recovered) |\{2\} was (acquired) in ')
TYPES={'BOOK':('кодекс','кодекс'),'SLAB':('плита','плиту'),'TOOL':('свиток','свиток')}
DATE=re.compile(r'^.+? \d+(?:-го|-м)? (?:года|году)\b')


def controls(key):
    wanted=defaultdict(dict)
    with open_rows(REP/WORLDS[key][0], binary=True) as source:
        for line in source:
            raw=line.rsplit(b'\t',1)[-1]
            m=ENTRY.search(raw)
            if not m:
                continue
            action=(m[1] or m[2]).decode('ascii')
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


def survey(folder):
    records=defaultdict(dict)
    events=defaultdict(list)
    for line in read(folder/'writings.txt').split('\n'):
        fields=line.split('\t')
        if fields[0] in ('actor','art','site','group'):
            records[fields[0]][fields[1]]=fields
        elif fields[0]=='building':
            _,site,building,kind=fields
            records['building'][site,building]=kind
        elif fields[0]=='event':
            _,what,eid,data=fields
            e=dict(x.split('=',1) for x in data.split(';'))
            if what=='HF_ACT_ON_ARTIFACT':
                continue
            obj=e.get('artifact',e.get('artifact_id','-1'))
            actor=e.get('histfig',e.get('creator_hfid','-1'))
            area=e.get('subregion_id',e.get('region','-1'))
            structure=e.get('building',e.get('structure','-1'))
            previous,office=e.get('previous','-1'),e.get('office','-1')
            if what=='ARTIFACT_POSSESSED':
                expected=('70','4') if previous!='-1' else ('77','-1') if office!='-1' else ('-1','-1')
                assert (e['reason.type'],e['circumstance.type'])==expected
            stamp,date=dates(e['year'],e['seconds'])
            for prefix in {stamp,date}:
                event=(ACTIONS[what],prefix,obj,actor,e['site'],area,structure,previous,office)
                events[event].append((eid,date,e.get('family'),e.get('site_property_id','-1')))
    return records,events


def evidence(action,pg,para,structures):
    refs=links(para)
    def single(kinds):
        values=[idx for _,k,idx in refs if k in kinds]
        assert len(values)<=1,(pg,para.text,kinds)
        return values[0] if values else '-1'
    actor,previous=([idx for _,k,idx in refs if k=='0']+['-1','-1'])[:2]
    site=single({'1'})
    building='-1'
    for slot,k,idx in refs:
        if k=='7':
            assert site==idx and building=='-1'
            building=structures[pg,slot,site]
    stamp=DATE.match(para.text)[0]
    return action,stamp,single({'2','3'}),actor,site,single({'4'}),building,previous,single({'6'})


def check(key,trial):
    reference,plain=WORLDS[key]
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
                continue
            action,pattern=selected[pg][i]
            assert pattern==src.raw,(pg,i,src.raw)
            event=evidence(action,pg,old,structures)
            _,stamp,item,actor,site,region,building,previous,group=event
            options=events[event]
            assert len({(date,fam,home) for _,date,fam,home in options})==1,(pg,i,event,old.text)
            ids=','.join(eid for eid,_,_,_ in options)
            used.update(eid for eid,_,_,_ in options)
            _,date,family,home=options[0]
            text=now.text
            def want(ok,label):
                if not ok:
                    problems.append((pg,i,ids,label,old.text,text))
            want(text.startswith(date+' ') and text.endswith('.'),'date')
            want(re.findall(r'\d+',text)==re.findall(r'\d+',src.text),'numbers')
            want(not re.search(r'[a-zA-Z]|\s{2}|\.\.|Создатель —|Находку делает|передаёт',text),'prose')
            want(not OBLIQUE.search(text),'caption')
            first=refs[0][1] in ('2','3')
            art=records['art'][item]
            kind=next(t for _,t,_ in refs if t in ('2','3'))
            noun,acc=('артефакт','артефакт') if kind=='2' else TYPES[art[2]]
            fem=noun=='плита'
            subject=first and (action in ('lost','stored') or action=='created' and site!='-1')
            if action=='lost':
                want((' была утрачена ' if fem else ' был утрачен ') in text,'lost')
                want(('в доме ' in text)==(home!='-1'),'house')
                if home!='-1':
                    stats['house']+=1
            if action=='stored':
                if first:
                    want((' поступила на хранение ' if fem else ' поступил на хранение ') in text,'storage')
                else:
                    want(' на хранение '+acc+' ' in text,'storage')
            if actor!='-1':
                who=records['actor'][actor]
                form='deposit' if first and action=='stored' else 'inherited' if family else action
                gender={'0':0,'1':1,'-1':2}[who[2]]
                if who[2]=='-1' and (who[9].endswith(' громила') or who[9].startswith('дьявол ')):
                    gender=1
                verb=VERBS[form][gender]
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
                form=records['building'][site,building]
                phrase=DESTINATIONS[form] if first and action=='stored' else BUILDINGS[form][action=='recovered']
                want(' '+phrase+' «' in text,'building case')
                stats['buildings']+=1
            if region!='-1':
                want('в краю «' in text,'region')
            if family:
                assert 'as an heirloom of' in pattern and previous!='-1' and family in records['actor']
                want('реликвию семьи ' in text and 'после смерти ' in text,'family')
                stats['inherited']+=1
            if group!='-1':
                assert 'as a symbol of authority' in pattern and group in records['group']
                want('знак власти ' in text,'authority')
                stats['symbols']+=1
            for j,(_,k,idx) in enumerate(refs):
                label=now.full[2*j+1].rstrip('.,')
                if k in ('2','3'):
                    want(idx==item and now.full[2*j].endswith(noun if subject else acc),'object')
                    if 'Untitled' in src.text and not art[3]:
                        want(label=='без названия','anonymous')
                        stats['untitled']+=1
                    else:
                        want(label.startswith('«') and label.endswith('»') and len(label)>2,'title')
                    names[idx].add(label)
                if k=='7':
                    want(label.startswith('«') and label.endswith('»'),'building name')
            stats[action]+=1
            stats[noun]+=1
            if len(options)>1:
                stats['repeated']+=1
            rows.append((pg,i,ids,*event,text))
    verify(trial,plain,visit)
    assert seen==set(selected) and len(rows)==TOTALS[key][1],(key,len(rows))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    for idx,variants in names.items():
        if len(variants)>1:
            problems.append(('-',0,idx,'title variants',*sorted(variants)))
    stats['pages']=len(seen)
    stats['appearances']=len(rows)
    stats['events']=len(used)
    stats['items']=len(names)
    write(REP/f'written-custody-{trial}.tsv',to_tsv(rows))
    write(REP/f'written-custody-{trial}-issues.tsv',to_tsv(problems))
    savejson(REP/f'written-custody-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,dict(stats),'failures',len(problems),flush=True)
    assert not problems,problems[:2]


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(*arg.split(':'))
