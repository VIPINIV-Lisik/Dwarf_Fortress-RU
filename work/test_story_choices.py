"""Short Adventure event captions must distinguish the stories they select."""

import re
import sys

from common import W, dec, enc, read
from evidence import Evidence
from test_grammar import lua_init
from test_theatre import corpus


def reference(tr):
    fixtures=('theatre1','theatreBig1','theatreBig2')
    raw={x for name in fixtures for x in corpus(name)}
    short_names={}
    titles={}
    dated=0
    for s in sorted(raw):
        data=enc(s)
        full=tr[b'event_title'](data,False)
        if isinstance(full,tuple):
            full=full[0]
        short=tr[b'event_short'](data,78,full)
        if isinstance(short,tuple):
            short=short[0]
        full,short=dec(full),dec(short)
        assert 0<len(short)<=78 and '...' not in short,(s,short)
        for label in (full,short):
            assert not re.search('[a-zA-Z]',label),(s,label)
            assert label.count('«')==label.count('»') and label.count('(')==label.count(')'),(s,label)
        date=re.search(r' in (?:the [a-z]+ ?[a-z]* of )?(\d+)$',s)
        if date:
            for label in full,short:
                assert re.search(r'(?<!\d)'+date[1]+r'(?!\d)',label),(s,label)
            dated+=1
        assert short not in short_names,(short,s,short_names.get(short))
        short_names[short]=s
        titles[s]=(full,short)
    assert len(titles)==9834
    examples=[
        ('The wandering of the горлак Слет Клеймомерцева throughout the wilds in 12','по диким землям'),
        ('The wandering of the горлак Слет Клеймомерцева in the wilds in 12','в диких землях'),
        ('The trading of железо from Направленный Лес to Сырокрас by the человек Вику Кочегародолинов in the early spring of 52','Весна 52 г.'),
        ('The trading of железо from Направленный Лес to Сырокрас by the человек Вику Кочегародолинов in the early autumn of 52','Осень 52 г.'),
    ]
    for src,expected in examples:
        assert expected in titles[src][1],(expected,titles[src])
    for src,(full,brief) in titles.items():
        if 'the bodies of the ' in src and src.startswith(('The horrible mutilation','The hanging from')):
            names=src.split('the bodies of the ',1)[1].split(' by ',1)[0]
            count=len(re.split(r', (?:and )?the | and the ',names))
            assert f' {count} тел' in brief,(src,count,brief)
    print(len(titles),'distinct source and short captions,',dated,'years preserved')
    return titles


def live(pair,titles):
    trial,original=pair.split(':')
    t=Evidence(trial)
    pre=Evidence(original)
    ok,stats=t.expect,t.stats
    ok(not pre.errors and t.raw('plan')==pre.raw('plan'),'different journeys')
    raw=[s.split('\t') for s in read(W/'screens/theatreBig2/performList.txt').split('\n')
         if s.startswith('sites3\t') and s.count('\t')==6]
    for view in (pre,t):
        log=view.raw('status')
        # Settlements can be created or abandoned when this save is loaded.
        ok(re.search(r'^verified region20833 year 80 sites [1-9]\d*$',log,re.M),'world')
        ok('selected performance topic 8/119' in log,'site')
        state=dict(view.table('afterChoice'))
        ok(state['open']=='false' and state['relevant_id']=='119' and state['relevant_choice']=='8','selection')
        ok('a Продолжить' in view.raw('tellStart') and 'b Остановить' in view.raw('tellStart'),'start')
    def rows(view):
        return [r for r in view.table('list') if r[0]=='attacks' and len(r)==7]
    before,entries=rows(pre),rows(t)
    ok(len(raw)==len(before)==len(entries)==37,'event count')
    ok(len({r[5] for r in before})==32,'old captions')
    ok(len({r[5] for r in entries})==37,'indistinguishable captions')
    ok(entries[8][3]=='14579','chosen story',entries[8][:4])
    # Two archived frames ended at the word Жертва. Check both versions exactly,
    # including the names now visible in the narrow menu. Keep the saved grid,
    # action IDs, unabridged title and search key under their original checks.
    victims={
        '14577': ('67 г. Вукар Шестернетиров разбивает второй палец ноги, левая ступня. Жертва',
                  '67 г. Вукар Шестернетиров разбивает второй палец левой ноги. Жертва — Ател'),
        '15334': ('Осень 69 г. Дотан Скакунолодыжкова отрывает нижний передний зуб. Жертва',
                  'Осень 69 г. Дотан Скакунолодыжкова отрывает нижний передний зуб. Жертва — Этур'),
    }
    recorded=trial in ('playRaids107A','playRaidsWide107A')
    if recorded:
        ok(set(victims)<={row[3] for row in entries},'recorded victims')
    for a,b,c in zip(raw,before,entries,strict=True):
        ok(a[1:4]==b[1:4]==c[1:4] and c[2]=='12','event identity',a[:4],b[:4],c[:4])
        if recorded and c[3] in victims:
            old,updated=victims[c[3]]
            ok(c[5]==old,'archived caption',c[3],c[5])
            ok((c[4],updated)==titles[a[4]],'victim name',c[3],titles[a[4]])
        else:
            ok((c[4],c[5])==titles[a[4]],'title from event',c[3],c[5])
        ok(b[4]==c[4] and b[6]==c[6]==c[4].lower().replace('ё','е'),'filter text',c[3])
        if ' and pillaging of ' in a[4]:
            who=a[4].split(' by ')[-1].split(' in the ')[0]
            ok('«'+who+'»' in c[5] and '«Ненависть Надежды»' in c[5] and '«Блестящая Ограда»' in c[5],c[5])
            stats['raids']+=1
        stats['identities']+=1
    seen=set()
    for tag,offset in [('eventPage0',0),('eventPage7',7),('eventHover',7),('eventPage17',17),('eventPage25',25),('eventBack',7)]:
        w,h,screen=t.snap(tag)
        x=w//2-45
        cap={66:12,67:13}[h]
        first=min(offset,len(entries)-cap)
        ok(screen[16][x+1:x+41].rstrip()=='Выберите событие для рассказа.',tag,'heading')
        for i,r in enumerate(entries[first:first+cap]):
            label=chr(97+i)+' '+r[5]
            actual=screen[19+3*i][x-9:x+83].rstrip()
            ok(actual==' '*9+label,tag,i,'visible',actual,label)
            seen.add(r[3])
            stats['visible']+=1
    ok(len(seen)==37 and stats['raids']==8,'visible ids',len(seen))
    return t.result('adventure-stories')


if __name__=='__main__':
    tr=lua_init()[3]
    titles=reference(tr)
    assert all([live(q,titles) for q in sys.argv[1:]])
