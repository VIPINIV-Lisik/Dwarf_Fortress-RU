"""Read the same hillocks in the home list, the biography and four tooltips."""

import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay

PLACES={19:('Миф Катит','Сине-Зелёное Аббатство'),
        22:('Стрелоброшенный','Далёкое Судно'),
        17:('Гранитоскрученный','Крепкий Подвал'),
        15:('Гоноперчатки',None)}

def check(tag):
    root=W/'screens'/tag
    verify_finished(root)
    verify_overlay(root)
    def data(name):return read(root/(name+'.txt'))
    def table(name):return [r.split('\t') for r in data(name).split('\n') if r]
    assert 'verified region20702 year 50 sites 61' in data('status')
    choices=table('places')
    sites={str(i):int(site) for i,k,site,*_ in choices if k=='S'}
    assert set(sites.values())==set(PLACES) and len(choices)==16
    seen=set()
    count=0
    for frame,race,sex,col,sid,job,skill,patron,group,number,text,tip in table('backgrounds'):
        header,*page=data(frame).split('\n')
        w,h=map(int,header.split()[:3:2])
        assert race=='GOBLIN' and 'setupadventure' in header
        title,ruler=PLACES[int(sid)]
        body=' '.join(s[:52].strip() for s in page[16:23] if s[:52].strip())
        assert body==' '.join(text.replace('|',' ').split()),(frame,body,text)
        assert 'дварфийские пригорки '+title in body,(frame,body)
        assert not re.search(r'[a-zA-Z]|\.\.\.|ий пригорки',data(frame).partition('\n')[2]),frame
        if frame.startswith('place'):
            assert int(sid)==sites[frame[5:]]
            for i,k,pid,y,*rest in choices:
                if k!='S':
                    continue
                assert PLACES[int(pid)][0] in page[int(y)][:52]
                assert page[int(y)+1][4:50].strip()=='Дварфийские пригорки'
            size='Несколько десятков жителей' if sid=='15' else 'Около 100 жителей'
            original=' '.join(tip.replace('|',' ').split())
            prefix,sep,government=original.partition('. Власть — ')
            if not sep:
                prefix,sep,government=original.partition(' контролируется ')
            assert sep and prefix.startswith(title+' is a дварфийский пригорки.') and government.endswith('.')
            # The authority of site 15 changes when the world is advanced for the hero.
            if ruler is not None:
                assert government==ruler+'.'
            ruler=government[:-1]
            assert ruler and ruler[0].isupper()
            expected=f'{title} — дварфийские пригорки. {size}. Власть — {ruler}.'
            n=len(tip.split('|'))
            visible=' '.join(s[55:82].strip() for s in page[h-6-n:h-6]).strip()
            assert visible==expected,(frame,visible,expected)
            seen.add(int(sid))
        count+=1
    assert seen==set(PLACES) and count==39,(seen,count)
    print(tag,w,'columns,',count,'biography frames,',len(seen),'sites and tips OK')
    return w

if __name__=='__main__':
    assert {check(t) for t in sys.argv[1:]}=={160,192}
