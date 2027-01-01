"""Follow the portrait, owner and carrier by id. Compare child icons with the same game before the edit."""

import collections
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_roster import symbols


def check(tag):
    name,_,previous=tag.partition(':')
    root=W/'screens'/name
    def load(trial):
        verify_finished(trial)
        verify_overlay(trial)
    load(root)
    fort=name.startswith('fort')
    if previous:
        older=W/'screens'/previous
        load(older)
        for f in ('plan','unitNames','itemPeople'):
            assert (root/(f+'.txt')).read_bytes()==(older/(f+'.txt')).read_bytes(),(name,f)
    def data(stem,folder=root):return read(folder/(stem+'.txt'))
    def table(stem):return [r.split('\t') for r in data(stem).split('\n') if r]
    def shot(stem,folder=root):
        header,*rows=data(stem,folder).split('\n')
        w,h=map(int,header.split()[:3:2])
        assert w in (160,192) and len(rows)>=h,(name,stem)
        return w,[s.ljust(w) for s in rows]
    current='region1 year 50 sites 108' if fort else 'region20701 year 30 sites 39'
    assert 'verified '+current in data('status')
    cards={}
    people=collections.defaultdict(set)
    faces=table('unitNames')
    assert len({r[0] for r in faces})==len(faces)
    for frame,uid,active,race,sex,kind,first,nick,raw in faces:
        assert uid==active and race=='DWARF' and not nick and kind=='0'
        w,page=shot(frame)
        x=w-84
        title=page[6][x:x+53].strip()
        assert title.partition(', ')[0].lower()==raw.lower(),(name,frame,title,raw)
        caption=page[8][x:x+50].strip()
        if fort and uid=='834':
            assert title=='Стодир Идтад, лидер экспедиции' and caption=='Лидер экспедиции',(name,frame,title,caption)
            if previous:
                assert shot(frame,older)[1][8][x:x+50].strip()=='Лидер Экспедиции'
        people[uid].add((title,raw,caption))
    assert all(len(v)==1 for v in people.values()),(name,people)
    if name.startswith('playOthers'):
        assert len(faces)==26 and set(people)=={'56'}
        assert people['56']=={('Тикут Ликотэстил, королева-консорт','тикут ликотэстил','Королева-консорт')}
        worn=table('worn')
        assert len(worn)>6 and all(row[0]=='56' for row in worn)
        assert len({r[2] for r in worn})==len(worn)==int(table('visitorGear')[0][-1])
        print(name,w,'columns, NPC,',len(worn),'items, consistent name and title')
        return
    assert len(people)==(7 if fort else 1) and len(faces)==len(people)*8
    for uid,values in people.items():
        title,raw,_=next(iter(values))
        if fort:
            _,text=shot('units0')
            assert title.partition(', ')[0] in ' '.join(text)
        cards[uid]=(title,raw)
    items=table('itemPeople')
    assert len({r[0] for r in items})==len(items)==(84 if fort else 72)
    owners=set()
    ids=collections.Counter()
    for frame,item,owner,oname,oprof,ocustom,holder,hname,hprof,hcustom in items:
        assert all([oprof,hprof]) and not ocustom and not hcustom
        who,native=cards[owner]
        carrier,person=cards[holder]
        assert native==oname and person==hname
        w,page=shot(frame)
        x=w-91
        own=who if len(who)<=30 else who.partition(', ')[0]
        held=carrier if len(carrier)<=34 else carrier.partition(', ')[0]
        assert page[6][x:x+40].strip()=='Владелец: '+own,(name,frame,page[6][x:],own)
        assert page[20][x:x+41].strip()=='Несёт '+held,(name,frame,page[20][x:],held)
        if fort:
            assert page[20][x+41:x+49]=='Смотреть'
        owners.add(owner)
        ids[item]+=1
    assert owners==set(people) and len(ids)==(7 if fort else 6) and set(ids.values())=={12}
    if fort:
        for key,new,old,age in [('dog','Ручная собака без хозяина','Ничья собака (ручная)','4 года,'),
                                ('kid','Ручной козлёнок без хозяина','Ничей Козлёнок Козы (Ручной)','Меньше года')]:
            for i in range(8):
                stem=key+str(i)
                w,rows=shot(stem)
                assert rows[6][w-84:].strip()==new,(name,stem,rows[6])
                assert age in rows[17] and '0 лет,' not in rows[17],(name,stem,rows[17])
                if previous:
                    _,prior=shot(stem,older)
                    assert prior[6][w-84:].strip().lower()==old.lower(),(name,stem,prior[6])
                    assert prior[17][w-75:]==rows[17][w-75:]
            icon=symbols(data(key+'Hex'))[17]
            assert len(icon)==1 and (key!='kid' or icon==[12]),(name,key,icon)
            if previous:
                assert icon==symbols(data(key+'Hex',older))[17]
    print(name,w,'columns,',len(faces),'portrait frames,',len(people),'people,',len(items),'owner/carrier frames,',len(ids),'items OK')

def loan(trial,reference):
    """Check a garment in transit, including the jump to the last carrier."""
    root=W/'screens'/trial
    base=W/'screens'/reference
    for folder in (root,base):
        verify_finished(folder)
        verify_overlay(folder)
        assert 'verified region1 year 50 sites 108' in read(folder/'status.txt')
    def snap(folder,tag):
        header,*page=read(folder/(tag+'.txt')).splitlines()
        w,h=map(int,header.split()[:3:2])
        assert w in (160,192) and h==len(page)
        return w,[r.ljust(w) for r in page]
    def data(folder,tag):
        return [r.split('\t') for r in read(folder/(tag+'.txt')).splitlines()]
    names={}
    for frame,uid,active,race,sex,kind,first,nick,raw in data(base,'unitNames'):
        assert uid==active
        width,page=snap(base,frame)
        key=page[6][width-84:width-31].strip()
        assert key.partition(', ')[0].lower()==raw.lower()
        assert names.setdefault(uid,(raw,key))==(raw,key)
    assert len(names)==7
    expected=['828','830','833','831','832','829','834','828','834']
    rows=data(root,'itemPeople')
    assert len(rows)==len(expected)*12 and len({r[0] for r in rows})==len(rows)
    different=0
    for i,(tag,item,owner,oname,oprof,ocustom,holder,hname,hprof,hcustom) in enumerate(rows):
        assert item=='34' and owner=='828' and holder==expected[i//12] and not ocustom and not hcustom
        assert names[owner][0]==oname and names[holder][0]==hname
        w,page=snap(root,tag)
        x=w-91
        assert w==width
        assert page[6][x:x+40].strip()=='Владелец: '+names[owner][1],(trial,tag,page[6])
        assert page[20][x:x+41].strip()=='Несёт '+names[holder][1],(trial,tag,page[20])
        assert page[20][x+41:x+49]=='Смотреть'
        different+=owner!=holder
    assert different==84
    w,profile=snap(root,'inspect')
    assert profile[6][w-84:w-31].strip()==names[expected[-1]][1]
    assert profile[8][w-84:w-34].strip()=='Лидер экспедиции'
    print(trial,w,'columns,',len(rows),'frames,',different,'with different people, carrier link OK')


if __name__=='__main__':
    assert sys.argv[1:]
    for trial in sys.argv[1:]:
        if trial.startswith('fortLoan'):
            loan(*trial.split(':'))
        else:
            check(trial)
