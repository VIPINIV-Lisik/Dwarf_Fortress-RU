"""Performance menus in a real adventure. Check captions against native
choice IDs, compare scrolling to the last row and keep tutorial text intact.
"""

import collections
import re
import sys

from evidence import Evidence

HEAD={
    0:'Что вы хотите сделать?',1:'О ком или о чём рассказать?',
    2:'О каком месте рассказать?',3:'О ком рассказать?',
    4:'Выберите тему рассказа.',5:'О каком крае рассказать?',
    6:'Выберите событие для рассказа.',7:'Какие стихи прочесть?',
    8:'Что сыграть?',10:'Что станцевать?',11:'О чём будет проповедь?',
    12:'Кому посвятить проповедь?',13:'Выберите тему проповеди.',
    14:'Какую ценность поддержать?',15:'Против какой ценности выступить?',
    16:'Выберите стихотворную форму.',
}
FIXED={
    0:['Рассказать историю','Произнести проповедь','Прочесть стихи',
       'Сыграть музыку','Станцевать','Сочинить стихи'],
    1:['О персонаже или существе','О месте','О цивилизации или организации','О крае'],
    11:['О божестве или святыне','Об основах мироздания','В защиту ценности','Против ценности'],
}
MODE={'Top':0,'Story':1,'Speech':11,'Poem':7,'Play':8,'Dance':10,'Write':16}


def initial(name):
    t=Evidence(name)
    t.expect('verified region20701 year 30 sites 39' in t.raw('status'),'wrong world')
    return t


def check_header(t,tag,w,screen,mode):
    x=w//2-45
    s=screen[16]
    t.expect(s[x+1:x+42].rstrip()==HEAD[mode],tag,'heading',s[x+1:x+42])
    t.expect(s[x+83:x+89]=='Готово',tag,'button',s[x+83:x+89])


def popup(name):
    t=initial(name)
    ok,stats=t.expect,t.stats
    boxes=t.table('performanceBoxes')
    ok([r[0] for r in boxes if r[1]=='P']==[*MODE,'Trip','Rest'],'panel coverage')
    for key in [*MODE,'Trip','Rest']:
        context,button,first={'Trip':('68',28,'travelHelp'),'Rest':('69',24,'popupRest')}.get(key,('62',30,'tip'+key))
        rows=[r[1:] for r in boxes if r[0]==key]
        ok(rows[0]==['P','true',context,'20'],key,rows[0])
        words=[r for r in rows if r[0]=='W' and r[-1]]
        ok(len(words)=={'Trip':10,'Rest':5}.get(key,10),key,'words',len(words))
        w,h,a=t.snap(first)
        _,_,b=t.snap('again'+key)
        left=w-89
        x=w//2-45
        for screen in a,b:
            for word in words:
                dx,dy,link=map(int,word[3:6])
                text=word[6]
                old=screen[11+dy][left+dx:left+dx+len(text)]
                ok(dx>=0 and dx+len(text)<=57 and link==-1 and old==text,key,'help',text,old)
                stats['help lines']+=1
            ok(screen[button][left+26:left+32]=='Хорошо',key,'help button')
            ok(screen[button-5][left+18:left+31]=='Не показывать',key,'checkbox')
        if key in MODE:
            mode=MODE[key]
            pre=dict(t.table('opened'+key))
            post=dict(t.table('closed'+key))
            for field in ('open','mode','choice','scroll_position_choice','entering_filter','filter_str'):
                ok(pre[field]==post[field],key,field)
            ok(pre['open']=='true' and int(pre['mode'])==mode,key,pre['mode'])
            size=int(pre['choice'].split('len=')[-1])
            ok(size==len(FIXED[mode]) if mode in FIXED else 0<size<=8,key,size)
            _,_,panel=t.snap('panel'+key)
            for view in a,b,panel:
                check_header(t,key,w,view,mode)
            for i in range(size):
                y=19+3*i
                s=panel[y][x:x+83].rstrip()
                expected=chr(97+i)+' '
                ok(s.startswith(expected) and s[2:].strip()==s[2:] and not re.search('[a-zA-Z]',s[2:]),key,'key',i,s)
                if mode in FIXED:
                    ok(s[2:]==FIXED[mode][i],key,i,s)
                for view in a,b:
                    actual=view[y][x-9:left].rstrip()
                    ok(actual==' '*9+s,key,'overlap',i,actual,s)
                    stats['visible shortcuts']+=1
            ok(t.raw('back'+key).splitlines()[0].endswith('dungeonmode/Default'),key,'close')
    for name in ('travelHelp','againTrip','travel','localMap','backMap','popupRest','againRest',
                 'rest','resting','waiting','afterRest','backToMap'):
        _,_,a=t.snap(name)
        ok(a[0].startswith('З░') and a[0].endswith('░В'),name,'compass',a[0][:3],a[0][-3:])
        if name in ('popupRest','againRest','rest','resting','waiting'):
            sleep='Вы отдохнёте 8 часов и поспите, если понадобится.'
            wait='Вы проведёте 8 часов без сна.'
            ok((sleep if name=='resting' else wait) in a[h-13] and 'Enter' in a[h-10],name,'duration')
        stats['compass']+=1
    ok(t.raw('endTrip').splitlines()[0].endswith('dungeonmode/Default'),'return from travel')
    return t.result('perform-popup')

def choices(t):
    data={}
    for row in t.table('themeRows'):
        name=row[0]
        if len(row)==4:
            assert name not in data and row[1]=='1'
            data[name]=(int(row[2]),int(row[3]),[])
        else:
            assert len(row)==7 and int(row[1])==len(data[name][2])
            data[name][2].append(row)
    for name,(mode,size,rows) in data.items():
        assert size==len(rows),(name,mode,size,len(rows))
    return data


def pages(pair):
    name,ref=pair.split(':')
    t,prior=initial(name),initial(ref)
    ok,stats=t.expect,t.stats
    ok(not prior.errors,'original',prior.errors)
    menus,baseline=choices(t),choices(prior)
    ok(menus.keys()==baseline.keys(),'different routes')
    w=int(t.raw('Top').split()[0])
    creation=Evidence('playNatureWideQ4' if w==192 else 'playNatureQ4')
    _,_,personality=creation.snap('detail')
    labels=[s[1:29].rstrip() for s in personality[19:52]]
    ok(len(set(labels))==33 and labels[11]=='Искусство' and labels[4]=='Власть','reference')
    found=collections.defaultdict(dict)
    known=set()
    for tag,(mode,n,rows) in menus.items():
        w,h,screen=t.snap(tag)
        ok(t.raw(tag).splitlines()[0].endswith('dungeonmode/Perform'),tag,'panel')
        info=dict(t.table('info'+tag))
        ok(mode==baseline[tag][0] and int(info['mode'])==mode,tag,'mode',mode)
        known.add(mode)
        if not n:
            ok(mode==6 and any(s in screen[18] for s in (
                'Вам об этом почти ничего не известно.', 'Вы не знаете об этом ничего определённого.')),tag,'no events')
            continue
        check_header(t,tag,w,screen,mode)
        first=int(info['scroll_position_choice'])
        capacity={66:12,67:13}[h]
        start=min(first,max(0,n-capacity))
        if first:
            stats['scrolled pages']+=1
        x=w//2-45
        if mode in (0,1,11,13,14,15):
            previous=baseline[tag][2]
            fields=slice(1,4) if mode in (13,14,15) else slice(1,3)
            ok([r[fields] for r in rows]==[r[fields] for r in previous],tag,'choice sequence')
            if mode in (13,14,15):
                ok([r[4:] for r in rows]==[r[4:] for r in previous],tag,'unaltered search names')
        for i,row in enumerate(rows[start:start+capacity]):
            index=int(row[3])
            title=row[5]
            if mode in FIXED:
                title=FIXED[mode][i]
            if mode in (14,15):
                title=labels[index]
                ok(int(row[2])==mode+13,tag,'preach choice',row[:4])
            if mode in (13,14,15):
                ok(found[mode].setdefault(index,title)==title,tag,index,title)
            label=chr(97+i)+' '+title
            actual=screen[19+3*i][x-9:x+83].rstrip()
            ok(actual==' '*9+label and not re.search('[a-zA-Z]',title),tag,i,'caption',actual,label)
            stats['shortcuts']+=1
            if mode==6:
                stats['events']+=1
    ok(known==set(HEAD),'submenu coverage',known)
    ok(set(found[14])==set(range(33)) and found[14]==found[15],'opposing positions')
    ok(len(found[13])==130,'topics',len(found[13]))
    stats['values']=len(found[14])
    stats['topics']=len(found[13])
    return t.result('perform-pages')


if __name__=='__main__':
    assert sys.argv[1:]
    results=[pages(arg) if ':' in arg else popup(arg) for arg in sys.argv[1:]]
    if not all(results):
        sys.exit(1)
