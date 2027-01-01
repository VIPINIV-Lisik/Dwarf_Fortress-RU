"""Check names, confiscations and spoils against the actual item and historical event."""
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
from test_custody_live import BUILDINGS, structure_ids
from test_written_custody_live import WORLDS, TYPES, DATE

TOTALS={'3':(4,6),'6':(15,16),'8':(9,13),'9':(4,4),'small':(6,8),
        'classic':(171,235),'legacy':(92,289),'gold':(279,555),'big':(146,277)}
ENTRY=re.compile(rb'\{[23]\} (?:was (looted|confiscated|recovered from)|received its (name)) ')
METHOD={'name':'name','confiscated':'1','looted':'2','recovered from':'3'}
VERBS={'seize':'конфисковал','restore':'вернул','spoil':'захватил',
       'prize':'забрал','name':'назвал','memory':'дал','tribute':'почтил'}
EPISODES={'1':'разрушении','47':'разгроме','48':'завоевании','50':'завоевании'}
ORDINAL={'1':'','2':'втором ','3':'третьем ','4':'четвёртом '}


def controls(key):
    wanted=defaultdict(dict)
    with open_rows(REP/WORLDS[key][0], binary=True) as source:
        for line in source:
            raw=line.rsplit(b'\t',1)[-1]
            m=ENTRY.search(raw)
            if not m:
                continue
            action=next(s.decode('ascii') for s in m.groups() if s)
            pg,pos=line.split(b'\t',2)[:2]
            wanted[pg.decode('ascii')][int(pos)]=(METHOD[action],raw.decode('utf8').rstrip('\r\n'))
    counts=len(wanted),sum(map(len,wanted.values()))
    assert counts==TOTALS[key],(key,counts)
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
    for line in read(folder/'trophies.txt').split('\n'):
        fields=line.split('\t')
        if fields[0] in ('actor','art','site','conquest'):
            records[fields[0]][fields[1]]=fields
        elif fields[0]=='building':
            _,site,building,kind=fields
            records['building'][site,building]=kind
        elif fields[0]=='event':
            _,eid,year,seconds,method,item,actor,other,site,building,why,reason,campaign=fields
            stamp,date=dates(year,seconds)
            for prefix in {stamp,date}:
                event=method,prefix,item,actor,other,site,building,why
                events[event].append((eid,date,year,seconds,reason,campaign))
    return records,events


def evidence(method,pattern,pg,para,structures):
    refs=links(para)
    def single(kinds):
        ids=[idx for _,k,idx in refs if k in kinds]
        assert len(ids)<=1,(pg,para.text,kinds)
        return ids[0] if ids else '-1'
    site=single('1')
    obj=single('23')
    b='-1'
    for slot,k,idx in refs:
        if k=='7':
            assert site==idx and b=='-1'
            b=structures[pg,slot,site]
    why='-1'
    for token,value in (('after defeating','229'),('favorite possession','230'),
                        ('preserving a part','231'),('after murdering','232'),(' during ','233')):
        if token in pattern:
            why=value
    people=[i for _,k,i in refs if k=='0']
    if method=='2' and why=='229' and site=='-1':
        people.reverse()
    assert len(people)==(1 if why in ('233','-1') else 2),(pg,pattern,people)
    actor,other=(people+['-1'])[:2]
    return method,DATE.match(para.text)[0],obj,actor,other,site,b,why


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
            for slot,k,s in refs:
                if k=='7' and prior:
                    assert structures[pg,slot,s]==prior[pg,slot,s],(pg,i,'building')
            if i not in selected[pg]:
                continue
            method,pattern=selected[pg][i]
            assert pattern==src.raw,(pg,i,src.raw)
            event=evidence(method,pattern,pg,old,structures)
            _,stamp,item,actor,other,site,b,why=event
            options=events[event]
            assert len(options)==1,(pg,i,event,old.text,options[:2])
            eid,date,year,seconds,reason,campaign=options[0]
            used.add(eid)
            text=now.text
            def want(ok,label):
                if not ok:
                    problems.append((pg,i,eid,label,old.text,text))
            want(text.startswith((date+' ',date+', ')) and text.endswith('.'),'date')
            want(re.findall(r'\d+',text)==re.findall(r'\d+',src.text),'numbers')
            want(not re.search(r'[a-zA-Z]|\s{2}|\.\.|Грабитель —|Жертва —|Событие носит|Конфискацию проводит',text),'prose')
            want(not OBLIQUE.search(text),'caption')
            who=records['actor'][actor]
            role={'0':'а','1':'','-1':'о'}[who[2]]
            if who[2]=='-1' and (who[9].endswith(' громила') or who[9].startswith('дьявол ')):
                role=''
            if method=='name':
                if why=='229':
                    form='name'
                    want('артефакт получил имя «' in text and 'Так его назвал' in text,'victory name')
                else:
                    form='memory'
                    assert reason=='69' and why in ('230','231')
                    pronoun='её' if records['actor'][other][2]=='0' else 'его'
                    if refs[1][1]=='1':
                        want(('дав имя '+pronoun+' любимой вещи.' if why=='230' else
                              'сохранив частицу '+pronoun+' останков как реликвию.') in text,'reason')
                        want('почтил'+role+' память ' in text,'memory')
                        form='tribute'
                    else:
                        want(('любимой вещи ' if why=='230' else 'частицей останков ') in text,'reason')
                        want('почтив '+pronoun+' память ' in text,'memory')
                    stats['favorite' if why=='230' else 'remains']+=1
            elif method=='1':
                form='seize'
            elif method=='3':
                form='restore'
            else:
                form='spoil' if why=='233' else 'prize'
            want(' '+VERBS[form]+role+' ' in text,'verb')
            if why=='229':
                want('победив ' in text or ' победил'+role+' ' in text,'defeated')
                if method=='2':
                    want('как трофей' in text,'prize')
                stats['victories']+=1
            elif why=='232':
                want(', убив ' in text,'murder')
                stats['killings']+=1
            elif why=='233':
                group=records['conquest'][eid]
                assert group[2:6]==[campaign,site,year,seconds],(pg,i,group)
                want('при '+ORDINAL[group[8]]+EPISODES[group[6]]+' ' in text,'episode')
                stats['campaigns']+=1
            if b!='-1':
                building=records['building'][site,b]
                want(' '+BUILDINGS[building][1]+' «' in text,'building')
                stats['buildings']+=1
            for slot,k,idx in refs:
                if k not in ('2','3'):
                    continue
                # A duel can have adjacent links. The original slot, not
                # the index of a word run, identifies the item's title.
                label=' '.join(r[8] for r in now.bag if r[5]==slot).removesuffix('.')
                art=records['art'][idx]
                want(idx==item and not art[5],'object')
                if k=='3':
                    noun=TYPES[art[2]][1]
                    want(noun+' ' in text,'physical item')
                    stats[noun]+=1
                want(label.startswith('«') and label.endswith('»') or label=='без названия','title')
                names[idx].add(label)
            stats[form]+=1
            rows.append((pg,i,eid,*event,text))
    verify(trial,plain,visit)
    assert seen==set(selected) and len(rows)==TOTALS[key][1],(key,len(rows))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    stats['pages']=len(seen)
    stats['appearances']=len(rows)
    stats['events']=len(used)
    stats['items']=len(names)
    write(REP/f'trophies-{trial}.tsv',to_tsv(rows))
    write(REP/f'trophies-{trial}-issues.tsv',to_tsv(problems))
    savejson(REP/f'trophies-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,dict(stats),'failures',len(problems),flush=True)
    assert not problems,problems[:2]
    assert not {k for k,v in names.items() if len(v)>1},'inconsistent artifact titles'


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(*arg.split(':'))
