import re
import sys

from evidence import Evidence


def live(trial):
    t=Evidence(trial)
    ok,stats=t.expect,t.stats
    boxes=t.table('popupRows')
    bags=t.table('popupItems')
    keys={'INV_PUTIN':4,'THROW':10,'INV_EATDRINK':5,'INV_DROP':1,'INV_REMOVE':3,'INV_WEAR':2,'INV_LOOK':0}
    expected=[*keys,'SLEEP','MOVEMENT']
    ok([r[0] for r in boxes if r[1]=='P']==expected,'coverage')
    for tag in expected:
        data=[r[1:] for r in boxes if r[0]==tag]
        ctx,n,button,focus={'MOVEMENT':('59',10,30,'MovementOptions'),'SLEEP':('69',5,24,'Sleep')}.get(tag,('58',10,31,'Inventory'))
        ok(data[0]==['P','true',ctx,'20'],'context',tag,data[0])
        meta=[r for r in data if r[0]=='B' and r[3]!='0']
        words=[r for r in data if r[0]=='W' and r[6]]
        ok(len(meta)==1 and meta[0][1:3]==['0','57'],'boxes',tag,meta)
        ok(len(words)==n and len({r[4] for r in words})==n,'paragraphs',tag,len(words))
        w,h,tip=t.snap('tip'+tag)
        _,_,again=t.snap('repeat'+tag)
        _,_,mode=t.snap('mode'+tag)
        _,_,back=t.snap('back'+tag)
        base=w//2-44
        x=w-89
        for state,title in [('tip','Help|dungeonmode/'+focus),('repeat','Help|dungeonmode/'+focus),('mode',focus),('back','Default')]:
            ok(t.raw(state+tag).splitlines()[0].strip().endswith('dungeonmode/'+title),'focus',tag,state)
        for screen in (tip,again):
            for r in words:
                dx,dy,link=map(int,r[3:6])
                phrase=r[6]
                y=11+dy
                ok(dx==0 and link==-1 and 0<=dy<button-11 and len(phrase)<=57,'coordinates',tag,phrase)
                ok(not re.search(r'[a-zA-Z]|\.\.\.',phrase),'language',tag,phrase)
                ok(screen[y][x:x+57].rstrip()==phrase,'help row',tag,y,screen[y][x:x+57].rstrip(),phrase)
                stats['help lines']+=1
            ok(screen[button][x+26:x+32]=='Хорошо','button',tag)
            ok(screen[button-5][x+18:x+32]=='Не показывать ','checkbox',tag,screen[button-5][x+18:x+39])
        for screen in (mode,back):
            ok(all(words[0][6] not in y for y in screen),'popup stuck',tag)
        if tag in keys:
            orig=[r[1:] for r in bags if r[0]=='tip'+tag]
            later=[r[1:] for r in bags if r[0]=='mode'+tag]
            ok(orig==later and int(orig[0][1])==keys[tag],'inventory values',tag)
            pos,total=map(int,orig[0][2:4])
            visible=min((h-32)//3,total)
            first=h-8-3*visible
            ok(total==len(orig)-1 and total>=1,'item count',tag)
            ok(mode[first][base+82:base+88]=='Готово','done button',tag)
            ok(tip[first][base:base+45]==mode[first][base:base+45],'inventory prompt',tag)
            for i,r in enumerate(orig[1+pos:1+pos+visible]):
                y=first+3*(i+1)
                left=base+6+int(r[3])
                right=min(x+25,base+84) if y==31 else base+84
                actual=mode[y][left:right].strip()
                ok(actual.startswith(chr(97+i)+' '),'binding',tag,y,actual)
                ok(actual[2:] and not re.search(r'[a-zA-Z]|\.\.\.',actual[2:]),'item language',tag,y,actual)
                for screen in (tip,again):
                    ok(screen[y][left:right].strip()==actual,'item',tag,y,screen[y][left:right].strip(),actual)
                stats['items']+=1
            stats['inventories']+=1
        elif tag=='SLEEP':
            ok(mode[h-33][base:].startswith('Поспать или подождать?') and 'Вы проведёте 8 часов без сна.' in mode[h-13],'wait')
            ok(all(s[h-33:h-8]==mode[h-33:h-8] for s in (tip,again)),'wait redraw')
        else:
            for s in (tip,again,mode):
                ok(s[h-48][base:].startswith('Как вы будете двигаться?') and 'Ясная погода' in s[h-19],'movement')
                ok(not any('Скоросваше' in a or 'означаетотово' in a for a in s),'overlap')
                for i in range(6):
                    y=h-45+3*i
                    ok(s[y][base:base+27]==mode[y][base:base+27],'gait',y)
            ok(mode[h-48][base+82:base+88]=='Готово','options close')
        stats['popups']+=1
    return t.result('popup')
if __name__=='__main__':
    results=[live(q) for q in sys.argv[1:]]
    if not all(results):
        sys.exit(1)
