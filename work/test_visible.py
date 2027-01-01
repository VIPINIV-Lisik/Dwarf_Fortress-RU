"""Screen audit must retain short words, including those split across lines."""

from common import REP, W, dec, enc, read
from scan_visible import audit
from test_grammar import lua_init


def check():
    folder=REP/'visible-fixture'
    folder.mkdir(exist_ok=True)
    sample='80 x 25  example\nОна is a мастер.   Клавиша F1\nПредмет is\n  an артефакт.\nОн the дварф.\nПолностью русский текст\n'
    (folder/'lines.txt').write_bytes(enc(sample))
    audit([folder],'visible-check')
    issues=(REP/'visible-check.tsv').read_text('utf8')
    assert 'Она is a мастер.' in issues and 'Предмет is' in issues and 'an артефакт.' in issues,issues
    assert 'Он the дварф.' in issues and 'Полностью русский текст' not in issues
    phrases=(REP/'visible-check-phrases.tsv').read_text('utf8')
    assert 'Она is a мастер.' in phrases and 'Предмет is an артефакт.' in phrases,phrases
    assert 'Клавиша' not in phrases and 'Он the дварф.' in phrases


def redraw():
    L,_,_,tr=lua_init()
    def replay(trial,view):
        screen=read(W/'screens'/trial/(view+'.txt')).split('\n')
        w,_,h=screen[0].split()[:3]
        w,h=int(w),int(h)
        grid=[enc(row.ljust(w)) for row in screen[1:]]
        src=grid.copy()
        def text(x,y,n):
            assert 0<=x<=x+n<=w and 0<=y<h
            return grid[y][x:x+n]
        def paint(x,y,old,new):
            assert grid[y][x:x+len(old)]==old
            value=new.ljust(len(old))
            assert x+len(value)<=w
            grid[y]=grid[y][:x]+value+grid[y][x+len(value):]
        def draw():
            if view=='listL9':
                scr=L.eval(b'{active_page_index=0,page=setmetatable({[0]={mode=9,index=-1}},{__len=function() return 1 end})}')
                tr[b'legend_list'](scr,w,h,text,paint)
            else:
                tr[b'generation_draw'](w,h,text,paint)
        draw()
        before=grid.copy()
        draw()
        assert grid==before,(trial,'changed again on redraw')
        return [dec(row) for row in grid], [i for i in range(len(grid)) if grid[i]!=src[i]]
    for trial,expected,count in [('enPocket5','Эпоха руха и титана холмов','1683 события'),
                                  ('enShort5','Эпоха мифов','7863 события')]:
        grid,changed=replay(trial,'listL9')
        assert changed==[13] and grid[13].strip().startswith(expected) and grid[13].strip().endswith(count),grid[13]
    grid,changed=replay('gameWorld250A','worldDone')
    assert changed==[18,19],changed
    phrase=' '.join(s.strip() for s in grid[18:20])
    assert phrase=='В середине зимы 249 года человек Монг Питорадостнова создаёт «Молчаливое Королевство: природа или чудо?» в поселении Датоотряды.',phrase
    for trial in ('gameWorld50C','tryAges5','tryAges6'):
        assert not replay(trial,'worldDone')[1]
    print('Redraw: era list, event counts, wrapped chronicle, adjacent rows and buttons OK')


if __name__=='__main__':
    check()
    redraw()
