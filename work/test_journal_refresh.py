"""Follow the first frames of item actions and the adventure message history."""

import collections
import re
import sys
from pathlib import Path

from common import W, dec, enc, read
from screens import verify_finished, verify_overlay
from test_adventure_text import initial

MIXED = re.compile(r'\b(?:You|Вы) (?:pick up |drop )|\bwith your\b')
RUSSIAN = re.compile(r'Вы (?:бросаете на землю|подбираете (?:левой|правой) рукой) медный (?:баклер|щит)\.')


def replay():
    lua, grammar, handlers, tr = initial()
    vector = lua.execute(enc("""
return function(...)
    local v={n=select('#',...)}
    for i=1,v.n do
        v[i-1]={parent={text=select(i,...)},str=''}
    end
    return setmetatable(v,{__len=function(t) return t.n end})
end
"""))
    # This capture has three simultaneous parent messages. The game's
    # preview is already Russian while the map still shows mixed text.
    sample = W/'screens/combatUIBoltTravelS3'
    head, *page = read(sample/'advanceShot3.txt').splitlines()
    w, h = map(int, head.split()[:3:2])
    shots = [r.split('\t')[4:] for r in read(sample/'stepShot3.txt').splitlines()]
    assert len(shots)==3 and all(tr('announcement',src)==out for src,out in shots)
    for shift in (0,1):
        screen = [s.ljust(w) for s in page]
        parents = vector(*(enc(src) for src,_ in shots[shift:]+shots[:shift]))
        def text(col,y,n):
            return enc(screen[y][col:col+n])
        def paint(col,y,old,new,sx,sy):
            assert 7<=y<=9 and sy==y and 0<=col<=sx and col+max(len(old),len(new))<=w
            assert text(col,y,len(old))==old
            val=dec(new).ljust(len(old))
            screen[y]=screen[y][:col]+val+screen[y][col+len(val):]
        for _ in range(2):
            grammar[b'inventory_feedback'](parents,None,w,h,text,paint)
            for i,(src,out) in enumerate(shots):
                old=page[7+i].ljust(w)
                start=(w-len(out)-1)//2
                want=old if shift else (old[:w//2-49].ljust(start)+out).ljust(w)
                assert screen[7+i]==want,(i,screen[7+i],want)
                assert parents[i][b'str']==b''
    for trial in ('playBagTraceN3','playBagL1','playBagWideL1'):
        root = W/'screens'/trial
        events = [r.split('\t')[4] for r in read(root/'messages.txt').splitlines() if r]
        assert len(events)==2
        expected = [tr('announcement',raw) for raw in events]
        assert all(RUSSIAN.fullmatch(x) for x in expected)
        head,*rows = read(root/'logEarly.txt').split('\n')
        w,h = map(int,head.split()[:3:2])
        x = w//2-49
        before = [s[x:].strip() for s in rows[h-8:h-6]]
        assert all(MIXED.search(s) for s in before)
        for old,new in zip(before,expected):
            assert tr('inventory_report',old)==new,(old,new)
        def run(lines,raw,upper=None,redraw=True):
            old = [s.ljust(w) for s in lines[:h]]
            after = old.copy()
            def text(x,y,n):
                assert 0<=x<x+n<=w and 0<=y<h
                return enc(after[y][x:x+n])
            def paint(x,y,src,dst,*args):
                assert text(x,y,len(src))==src
                new = dec(dst).ljust(len(src))
                assert x+len(new)<=w
                after[y] = after[y][:x]+new+after[y][x+len(new):]
            journal = vector(*map(enc,raw)) if raw is not None else None
            top = vector(enc(upper)) if upper else vector()
            draw = grammar[b'inventory_feedback']
            draw(top,journal,w,h,text,paint)
            if journal is not None:
                for i,s in enumerate(raw):
                    row=journal[i]
                    assert row[b'parent'][b'text']==enc(s) and row[b'str']==b''
            if upper:
                assert top[0][b'parent'][b'text']==enc(upper)
            if not redraw:
                assert after==old,(trial,raw)
                return
            wanted = old.copy()
            if raw is not None:
                wanted[h-8:h-6] = [(' '*x+s).ljust(w) for s in expected]
            if upper:
                msg = tr('announcement',upper)
                assert RUSSIAN.fullmatch(msg)
                wanted[7] = (old[7][:20].ljust((w-len(msg)-1)//2)+msg).ljust(w)
            assert after==wanted,(trial,[(a,b) for a,b in zip(after,wanted) if a!=b])
            draw(top,journal,w,h,text,paint)
            assert after==wanted
        run(rows,events,events[-1])
        run(rows,None,None,False)
        run(rows,['A different event.','No actions.'],None,False)
        for token in ('Сообщения','Готово'):
            run([s.replace(token,'') for s in rows],events,None,False)
        run([s.replace('баклер','доспех').replace('щит','меч') for s in rows],events,None,False)
        if 'L1' in trial:
            run(read(root/'drop.txt').split('\n')[1:],None,events[0])
    print('Recorded transitions, both hands, journal boundaries and unchanged source messages OK')

def live(trial, trace=False):
    root=trial if isinstance(trial,Path) else W/'screens'/trial
    verify_finished(root)
    verify_overlay(root)
    memory=collections.defaultdict(list)
    for row in read(root/'turns.txt').splitlines():
        key,where,index,event,raw,preview=row.split('\t')
        memory[key].append((where,int(index),event,raw,preview))
    labels=collections.Counter()
    issues=[]
    _,_,_,tr=initial()
    reference={}
    for key,rows in memory.items():
        for where,index,event,raw,preview in rows:
            if re.match('^You (drop|pick up) ',raw):
                reference[event]=raw
    assert len(reference)==2,(trial,reference)
    raw=[s for _,s in sorted(reference.items(),key=lambda i:int(i[0]))]
    expected=[tr('inventory_report',s) for s in raw]
    assert all(RUSSIAN.fullmatch(s) for s in expected),expected
    for phase,count in [('drop',60),('take',90),('journal',160)]:
        for i in range(count):
            key=phase+str(i)
            head,*lines=read(root/(key+'.txt')).split('\n')
            w,h=map(int,head.split()[:3:2])
            assert 'dungeonmode' in head,(trial,key,head)
            labels[phase]+=1
            mixed=[line.strip() for line in lines if MIXED.search(line)]
            if mixed:
                labels['mixed frames']+=1
                labels['mixed '+phase]+=1
                issues.append((key,mixed,memory[key]))
            line=lines[7][w//2-49:w//2+49]
            if any(s in line for s in expected):
                visible=line.strip()
                if visible not in expected or abs(2*line.index(visible)+len(visible)-98)>2:
                    issues.append((key,repr(line),memory[key]))
                labels['top Russian']+=1
                if phase=='drop':
                    labels['top drop']+=1
                elif expected[1] in lines[7]:
                    labels['top pickup']+=1
            if phase!='journal':
                continue
            log_rows=[r for r in memory[key] if r[0]=='2']
            if len(log_rows)==2 and any(r[4]=='' for r in log_rows):
                labels['empty preview']+=1
            x=w//2-49
            shown=lines[h-8:h-6]
            if lines[h-10][x:].startswith('Сообщения'):
                labels['two events visible']+=1
                if [s[x:].strip() for s in shown]==expected:
                    labels['journal Russian']+=1
                elif not mixed:
                    issues.append((key,[s[x:].strip() for s in shown],memory[key]))
    print(root.name,w,expected,dict(labels))
    if trace:
        for key,mixed,rows in issues[:2]:
            print('Observed',key,mixed,rows)
    else:
        assert not issues,(len(issues),issues[:1])
        assert labels['journal Russian']>=100 and labels['journal Russian']==labels['two events visible']
        assert labels['top drop'] and labels['top pickup']
        assert [s[w//2-49:].strip() for s in read(root/'log.txt').split('\n')[1:][h-8:h-6]]==expected
    return w,dict(labels)


if __name__=='__main__':
    args=sys.argv[1:]
    trace='--trace' in args
    if not trace:
        replay()
    runs=[live(t,trace) for t in args if t!='--trace']
    if len(runs)>=2:
        assert {w for w,_ in runs}=={160,192}
