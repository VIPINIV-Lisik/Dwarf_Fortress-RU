"""Match plots on Legends pages to agreement parties and the original link order."""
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

TOTALS={'classic':(91,715,305),'legacy':(16,305,305),'gold':(62,491,149),'big':(179,2121,648)}
REQUEST='Кражу можно было совершить лично или поручить другому.'


def controls(key):
    wanted=defaultdict(dict)
    with open_rows(REP/CASES[key][0], binary=True) as source:
        for line in source:
            raw=line.rsplit(b'\t',1)[-1]
            if b'plotted to steal {2}' not in raw:
                continue
            pg,pos=line.split(b'\t',2)[:2]
            wanted[pg.decode('ascii')][int(pos)]=raw.decode('utf8').rstrip('\r\n')
    assert (len(wanted),sum(map(len,wanted.values())))==TOTALS[key][:2]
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
    parties=defaultdict(dict)
    for line in read(folder/'schemes.txt').split('\n'):
        fields=line.split('\t')
        if fields[0] in ('actor','art','detail'):
            records[fields[0]][fields[1]]=fields
        elif fields[0]=='party':
            _,agreement,slot,local,count,communities,actor=fields
            assert (count,communities)==('1','0') and slot not in parties[agreement]
            parties[agreement][slot]=actor
        elif fields[0]=='agreement':
            _,eid,agreement,year,ticks=fields
            _,_,y,t,item,actor,source,agent=records['detail'][agreement]
            assert (year,ticks)==(y,t)
            stamp,date=dates(year,ticks)
            party=parties[agreement]
            middle=party[agent] if agent!='-1' else '-1'
            assert len(party)==(3 if agent!='-1' else 2)
            events[stamp,item,party[actor],party[source],middle].append((eid,agreement,date))
    return records,events


def check(key,trial):
    base=W/'screens'
    folder=base/trial
    verify_finished(folder)
    verify_overlay(folder)
    reference,plain=CASES[key][:2]
    selected=controls(key)
    records,events=survey(folder)
    seen=set()
    used=set()
    titles=defaultdict(set)
    stats=Counter()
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
            if i not in selected[pg]:
                continue
            pattern=selected[pg][i]
            assert pattern==src.raw,(pg,i,src.raw)
            request='approached by' in pattern
            via=' via ' in pattern
            assert [r[1] for r in refs]==['0','2','0']+(['0'] if via else [])
            actor,item,source,middle=([r[2] for r in refs]+['-1'])[:4]
            stamp=old.full[0]
            options=events[stamp,item,actor,source,middle]
            assert len({date for _,_,date in options})==1,(pg,i,stamp,refs)
            ids=','.join(eid for eid,_,_ in options)
            used.update(eid for eid,_,_ in options)
            date=options[0][2]
            text=now.text
            def want(ok,label):
                if not ok:
                    problems.append((pg,i,ids,label,old.text,text))
            want(text.startswith(date+' ') and text.endswith('.'),'date')
            want(re.findall(r'\d+',text)==re.findall(r'\d+',src.text),'numbers')
            want(not re.search(r'[a-zA-Z]|\s{2}|\.\.|замышляет|по чужой просьбе|С просьбой совершить',text),'prose')
            want(not OBLIQUE.search(text),'caption')
            want(('по просьбе ' in text)==request and ('под влиянием ' in text)!=request,'influence')
            want((REQUEST in text)==request,'option')
            want(('Посредни' in text)==via,'intermediary')
            figure=records['actor'][actor]
            suffix={'0':'а','1':'','-1':'о'}[figure[2]]
            want(' задумал'+suffix+' похитить артефакт «' in text,'actor')
            want(now.full[3].startswith('«') and now.full[3].endswith('»'),'title')
            titles[item].add(now.full[3])
            if via:
                agent=records['actor'][middle]
                verb={'0':'Посредницей выступила','1':'Посредником выступил','-1':'Посредником выступило'}[agent[2]]
                want(verb+' ' in text,'agent')
                stats['via']+=1
            for j,(_,k,idx) in enumerate(refs):
                label=now.full[2*j+1].removesuffix('.')
                if k!='0':
                    continue
                person=records['actor'][idx]
                if not re.search('[a-zA-Z]',person[5]):
                    raw=' '.join(s[:1].upper()+s[1:] for s in person[5].split())
                    if idx!=source:
                        want(bool(raw) and raw in label,'person')
                    else:
                        # The source is in the genitive. For a generated name
                        # compare the stems of every word with the native form.
                        want(all(len(s)>1 and s[:-1] in label for s in raw.split()),'source')
            if len(options)>1:
                stats['repeated']+=1
            stats['request' if request else 'influence']+=1
            rows.append((pg,i,ids,stamp,item,actor,source,middle,text))
    verify(trial,plain,visit)
    assert seen==set(selected)
    assert (len(seen),len(rows),len(used))==TOTALS[key],(key,len(seen),len(rows),len(used))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    assert not {k for k,v in titles.items() if len(v)>1},'inconsistent artifact titles'
    stats['pages']=len(seen)
    stats['appearances']=len(rows)
    stats['events']=len(used)
    stats['items']=len(titles)
    write(REP/f'theft-plots-{trial}.tsv',to_tsv(rows))
    write(REP/f'theft-plots-{trial}-issues.tsv',to_tsv(problems))
    savejson(REP/f'theft-plots-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,dict(stats),'failures',len(problems),flush=True)
    assert not problems,problems[:2]


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(*arg.split(':'))
