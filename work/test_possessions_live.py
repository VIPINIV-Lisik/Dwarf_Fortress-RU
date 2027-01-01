"""Check offers, claims, heirlooms and symbols of office against each saved world."""
from history_rows import open_rows
import collections
import json
import re
import sys
from common import W, REP, read, savejson, to_tsv, write
from leg_corpus import Page, verify
from screens import verify_finished, verify_overlay
from test_chronicle_live import dates
from test_disguises_live import links, OBLIQUE

# Localized and English controls, world-specific page and appearance counts.
# Classic separates biographies and the remaining sections of the same world.
CASES={
    '3':('playBook103D3','tryWorldBook3',5,8),
    '6':('playBook103D6','tryWorldBook4',38,68),
    '8':('playBook103D8','tryWorldBook1',9,18),
    'classic':('classicPeople4','classicPeople1',794,1337),
    'legacy':('classicTown5','classicTown1',101,1186),
    'gold':('menuGold4','menuGold1',603,1495),
    'big':('menuBig5','menuBig2',905,3250),
    'small':('menuSmall6','menuSmall1',23,36),
}
ENTRY=re.compile(rb' was (?:claimed by|offered to|made a family heirloom by|made a symbol of)')
OFFICES={
    'master':'главы','chieftain':'вожака','boss':'главаря','count':'графа','граф':'графа',
    'baron':'барона','барон':'барона','monarch':'монарха','монарх':'монарха','queen':'королевы',
    'королева':'королевы','принцесса':'принцессы','староста':'старосты','друид':'друида',
    'druid':'друида','lord':'лорда','лорд':'лорда','law-giver':'законодателя','законодатель':'законодателя',
    'head advisor':'старшего советника','warlord':'военачальника','general':'генерала',
    'royal keeper of the seal':'королевского хранителя печати','high chancellor':'верховного канцлера',
    'chancellor':'канцлера','absolute healing':'«абсолютное исцеление»',
    'most sacred safety':'«святейшая безопасность»','самый возвышенный clout':'«возвышеннейшая затрещина»',
    'самый возвышенный saturninity':'«возвышеннейшая угрюмость»',
}


def controls(key):
    reference,_,pages,count=CASES[key]
    wanted=collections.defaultdict(dict)
    with open_rows(REP/reference, binary=True) as source:
        for line in source:
            pattern=line.rsplit(b'\t',1)[-1]
            if not ENTRY.search(pattern):
                continue
            page,i,_,_,raw=line.decode('utf8').rstrip('\r\n').split('\t',4)
            wanted[page][int(i)]=raw
    assert len(wanted)==pages and sum(map(len,wanted.values()))==count,key
    return wanted


def focus_pages(key):
    result=collections.defaultdict(set)
    for name in controls(key):
        section,i=map(int,name[3:].split('p'))
        result[section].add(i)
    return dict(result)


def survey(folder):
    records=collections.defaultdict(dict)
    events=collections.defaultdict(list)
    for line in read(folder/'ownership.txt').split('\n'):
        fields=line.split('\t')
        kind=fields[0]
        if kind in ('actor','art','group'):
            records[kind][fields[1]]=fields
        elif kind in ('assignment','office'):
            group,idx=fields[1:3]
            assert (group,idx) not in records[kind]
            records[kind][group,idx]=fields[-1]
        elif kind=='event':
            _,what,eid,data=fields
            e=dict(x.split('=',1) for x in data.split(';'))
            if what=='ARTIFACT_GIVEN':
                assert e['spec_flag.inherited']=='false' and e['giver_entity']=='-1'
                action='offer'
                u,v,h=e['giver_hf'],e['receiver_hf'],e['receiver_entity']
            else:
                assert what=='ARTIFACT_CLAIM_FORMED'
                action={'0':'symbol','1':'family','2':'claim'}[e['claim_type']]
                if action=='claim' and e['circumstance.type']=='251':
                    action='afar'
                u,v,h=e['histfig'],'-1',e['entity']
            assert e['reason.type']=='-1' and (action=='afar' or e['circumstance.type']=='-1')
            stamp,date=dates(e['year'],e['seconds'])
            events[action,stamp,e['artifact'],u,v,h].append((eid,date,e.get('position_profile')))
    return records,events


def evidence(pattern,para):
    ids=links(para)
    (item,)=tuple(value for _,kind,value in ids if kind in ('2','3'))
    persons=[value for _,kind,value in ids if kind=='0']
    group=next((value for _,kind,value in ids if kind=='6'),'-1')
    if 'was offered' in pattern:
        action='offer'
        # Receiving person before giver in the original passive layout.
        if ids[0][1] in ('2','3'):
            persons.reverse()
    elif 'was claimed' in pattern:
        action='afar' if 'from afar' in pattern else 'claim'
    elif 'symbol' in pattern:
        action='symbol'
    else:
        action='family'
    first,second=(persons+['-1','-1'])[:2]
    stamp=re.match(r'^.+? \d+ (?:года|году)\b',para.text)[0]
    return action,stamp,item,first,second,group


def check(key,trial):
    reference,plain,_,expected=CASES[key]
    folder=W/'screens'/trial
    verify_finished(folder)
    verify_overlay(folder)
    selected=controls(key)
    records,events=survey(folder)
    stats=collections.Counter()
    seen=set()
    used=set()
    book_names=collections.defaultdict(set)
    problems=[]
    rows=[]
    def visit(pg,new,english):
        seen.add(pg)
        before=Page(W/'screens'/reference/(pg+'.txt'))
        assert english and len(english.paras)==len(before.paras)==len(new.paras),pg
        assert before.slots==new.slots,pg
        for i,(old,now,src) in enumerate(zip(before.paras,new.paras,english.paras)):
            refs=links(now)
            assert refs==links(old) and now.links==src.links,(pg,i,'links')
            if i not in selected[pg]:
                continue
            pattern=selected[pg][i]
            assert pattern==src.raw,(pg,i,src.raw)
            event=evidence(pattern,old)
            action,stamp,item,giver,recipient,group=event
            options=events[event]
            # One offer may repeat within the same period. Every visible
            # detail must agree. Keep the IDs of all matching records.
            assert len(options)==1 or (action=='offer' and len({d for _,d,_ in options})==1),(pg,i,event)
            ids=','.join(eid for eid,_,_ in options)
            used.update(eid for eid,_,_ in options)
            _,date,assignment=options[0]
            text=now.text
            def expect(condition,label):
                if not condition:
                    problems.append((pg,i,ids,label,old.text,text))
            expect(text.startswith(date+' ') and text.endswith('.'),'date')
            expect(re.findall(r'\d+',text)==re.findall(r'\d+',src.text),'numbers')
            expect(not re.search(r'[a-zA-Z]|\s{2}|\.\.|Даритель|Получатель|присваивает|заявляет|преподносит',text),'prose')
            expect(('издалека ' in text)==(action=='afar'),'distance')
            expect(('семейной реликвией' in text)==(action=='family'),'family')
            expect(('в дар ' in text)==(action=='offer'),'offer')
            expect(('заявил' in text)==(action in ('claim','afar')),'claim')
            expect(not OBLIQUE.search(text),'caption')
            if action=='symbol':
                title=records['office'][group,records['assignment'][group,assignment]]
                expect(OFFICES[title] in text and 'знаком ' in text,'office')
                # A territory shares the last unlinked phrase with its office.
                # A linked organisation at the end has its own verified type.
                if place:=re.search(r'» в (.+)\.$',old.full[-1]):
                    expect(' в '+place[1]+'.' in text,'territory')
            if giver!='-1':
                actor=records['actor'][giver]
                verb={'offer':'предложил','family':'объявил','claim':'заявил','afar':'заявил'}[action]
                gender={'0':'а','1':'','-1':'о'}[actor[2]]
                expect(' '+verb+gender+' ' in text,'gender')
                if not re.search('[a-zA-Z]',actor[5]):
                    expected_name=' '.join(s[:1].upper()+s[1:] for s in actor[5].split())
                    expect(bool(expected_name) and expected_name in text,'person')
            else:
                expect('представители ' in text or 'стал' in text,'community')
            for nlink,(_,kind,idx) in enumerate(refs):
                label=now.full[2*nlink+1].removesuffix('.')
                if kind in ('2','3'):
                    item_type=records['art'][idx][2]
                    possible={'BOOK':('кодекс',),'SLAB':('плита','плиту'),'TOOL':('свиток',)}
                    nouns=('артефакт',) if kind=='2' else possible[item_type]
                    expect(now.full[2*nlink].endswith(nouns),'object type')
                    if not records['art'][idx][3] and 'Untitled' in src.text:
                        expect(label=='без названия','untitled')
                    else:
                        expect(label.startswith('«') and label.endswith('»'),'quotation')
                    book_names[idx].add(label)
                if kind=='6':
                    expect('«' in label and label.endswith('»'),'group')
                if kind=='0':
                    person=records['actor'][idx]
                    caption=re.search(r'\(([^()]+)\)',label)
                    if person[8].startswith('DEMON_') and caption and not re.search('[a-zA-Z]',person[9]):
                        expect(caption[1]==person[9],'species')
            stats[action]+=1
            if len(options)>1:
                stats['repeated offers']+=1
            if recipient!='-1' and group!='-1':
                stats['person and group']+=1
            rows.append((pg,i,ids,*event,text))
    verify(trial,plain,visit)
    assert seen==set(selected) and len(rows)==expected,(key,len(rows))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    assert not {k for k,v in book_names.items() if len(v)>1},'inconsistent artifact titles'
    stats['pages']=len(seen)
    stats['appearances']=len(rows)
    stats['events']=len(used)
    stats['items']=len(book_names)
    write(REP/f'possessions-{trial}.tsv',to_tsv(rows))
    write(REP/f'possessions-{trial}-issues.tsv',to_tsv(problems))
    savejson(REP/f'possessions-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,dict(stats),'failures',len(problems),flush=True)
    assert not problems,problems[:2]


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(*arg.split(':'))
