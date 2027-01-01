"""Check the real site cards and replay the same Lua pass on known fragments."""

import collections
import re
import sys

from common import BUILD, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init

TYPES={
    'Дварфийский пригорки':'Дварфийские пригорки',
    'Эльфийский лесное убежище':'Эльфийское лесное убежище',
    'Человеческий селение':'Человеческое селение',
    'Тёмный гоблинский ямы':'Тёмные гоблинские ямы',
    'Тёмный гоблинский крепость':'Тёмная гоблинская крепость',
}
PLACES={'Mountain':'Гора','Brook':'Ручей','Stream':'Поток','Minor River':'Малая река',
        'River':'Река','Major River':'Крупная река','Volcano':'Вулкан'}
SOIL={'Глина близко':'Глина у поверхности','Песок близко':'Песок у поверхности',
      'Глина близко  Песок близко':'Глина и песок у поверхности'}
ARROWS=('С','В','Ю','З','СВ','ЮВ','ЮЗ','СЗ')
STABLE=('region_cent_x','region_cent_y','zoomed_in','zoom_cent_x','zoom_cent_y',
        'choosing_embark','doing_site_finder','selected_civ')

def replay(tr,source,w,h):
    # The report includes one margin column on each side.
    left=w-39
    grid={i:s.ljust(39) for i,s in source.items()}
    def text(x,y,n):
        assert left<=x<=x+n<=w and 0<=y<h,(x,y,n)
        return enc(grid.get(y,' '*39)[x-left:x+n-left])
    def paint(x,y,old,new,*_):
        assert old==text(x,y,len(old))
        assert x>=w-38 and x+max(len(old),len(new))<=w-1
        line=grid[y]
        start=x-left
        value=dec(new).ljust(len(old))
        grid[y]=line[:start]+value+line[start+len(value):]
    tr[b'landscape'](w,h,text,paint,tr[b'site'])
    return {i:s.rstrip() for i,s in grid.items() if s.strip()}

def check_logic(tr):
    exe=rows('exe_dict',BUILD)
    for i in [*range(408,456),13316,13317,13318]:
        value=exe[i][1]
        assert len(value)<=37 and not re.search(r'[a-zA-Z]|\.\.\.',value),value
    for i in (19470,19471):
        assert len(exe[i][1])<=13
    assert exe[13379][1]!=exe[13380][1]
    assert exe[23191][1]=='До поселения: '
    for w,h in ((160,66),(192,67)):
        fixed={1:' Гора: личное имя',5:' Температура: Жарко',8:' Окрестности: Жуткое',
               11:'  "Имя поселения"',25:' Соседи:'}
        for n in (1,2,4,5,11,12,14,20,21,22,101,114):
            expected='дней' if n%100 in (11,12,13,14) else {1:'день',2:'дня',3:'дня',4:'дня'}.get(n%10,'дней')
            for d in ARROWS:
                src={**fixed,28:f'  До поселения: {n} дней пути на {d}'}
                val=replay(tr,src,w,h)
                assert val[28]==f'  До поселения: {n} {expected} пути на {d}',val
                assert val==replay(tr,val,w,h),val
        for a,b in PLACES.items():
            case={**fixed,10:' '+a+': Старое имя'}
            out=replay(tr,case,w,h)
            assert out[10]==' '+b+': Старое имя' and out[1]==fixed[1]
        for a,b in TYPES.items():
            assert replay(tr,{**fixed,12:'  '+a},w,h)[12]=='  '+b
        for a,b in SOIL.items():
            assert replay(tr,{**fixed,17:' '+a},w,h)[17]==' '+b
        # A partial card, arbitrary supplied name and unrelated text must stay intact.
        src={10:' Mountain: имя игрока',12:'  Дварфийский пригорки',17:' Глина близко'}
        assert replay(tr,src,w,h)==src
        src={**fixed,10:' Unknown: имя',11:'  "Дварфийский пригорки"',12:'  Свой тип',
             17:' Глина',28:'  До поселения: Другое'}
        out=replay(tr,src,w,h)
        assert all(out[i]==src[i] for i in (1,10,11,12,17,28))
    print('Landscape display: 192 day and direction pairs, 7 features, 5 settlements, 3 deposit labels')

def atlas(t,key):
    size,*cells=t.table(key)
    assert size[0]=='SIZE'
    w,h,n,m=map(int,size[1:])
    grid=collections.defaultdict(dict)
    for x,y,line,val in cells:
        pos=int(x),int(y)
        i=int(line)
        assert 0<=pos[0]<n and 0<=pos[1]<m and 1<=i<=h-9 and i not in grid[pos]
        grid[pos][i]=val
    assert len(grid)==n*m,(key,len(grid),n,m)
    return (w,h,n,m),dict(grid)

def check_screen(tr,tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    status=t.raw('status')
    ok('STOPPED' not in status and 'no display match' not in status,'navigation')
    for s in ('QA site labels disable','site atlas complete native','QA site labels enable','site atlas complete atlas'):
        ok(status.count(s)==1,'pass',s)
    before,after=(dict(t.table(k)) for k in ('mapState','mapAfter'))
    for field in STABLE:
        ok(before[field]==after[field],'changed camera or settings',field)
    if (t.path/'initialSites.txt').exists():
        sites={k:dict((row[0],row[1:]) for row in t.table(k)) for k in ('chosenSites','initialSites','finalSites')}
        ok(sites['initialSites']==sites['finalSites'],'site records changed')
        ok(all(sites['initialSites'].get(i)==rec for i,rec in sites['chosenSites'].items()),'saved site changed')
        stats['sites']=len(sites['initialSites'])
        stats['added-on-entry']=len(sites['initialSites'])-len(sites['chosenSites'])
    size,native=atlas(t,'native')
    check,shown=atlas(t,'atlas')
    w,h,n,m=size
    ok(check==size and native.keys()==shown.keys(),'coordinates')
    ok(t.snap('backOnMap')[:2]==(w,h),'resolution')
    for pos,src in native.items():
        out=shown[pos]
        ok(out==replay(tr,src,w,h),'screen differs from Lua pass',pos)
        ok(out==replay(tr,out,w,h),'unstable',pos)
        stats['cells']+=1
        for i in (1,4,5,6,7,8,17,18):
            ok(i in out,'missing label',pos,i)
        for i,a in src.items():
            b=out.get(i,'')
            old,new=a.strip(),b.strip()
            ok(len(b)<=38,'overflow',pos,i,b)
            ok(not re.search('[a-zA-Z]',new),'English',pos,i,new)
            if i in (1,2,4):
                ok(a==b,'name or biome changed',pos,i,a,b)
            if 10<=i<=16:
                head,sep,tail=old.partition(': ')
                if head in PLACES and sep:
                    ok(new==PLACES[head]+sep+tail,'feature',pos,old,new)
                    stats['features']+=1
                elif i==12 and old in TYPES:
                    ok(new==TYPES[old],'agreement',pos,new)
                    stats['settlements']+=1
                else:
                    ok(a==b,'name changed',pos,i,a,b)
            if i==17 and old in SOIL:
                ok(new==SOIL[old],'shallow deposits',pos,old,new)
                stats['shallow']+=1
                if '  ' in old:
                    stats['combined']+=1
            if 'До поселения: ' in old:
                stats['trips']+=1
                if old=='До поселения: Здесь':
                    ok(new=='Поселение здесь','local',pos,new)
                    continue
                direction=old.split()[-1]
                ok(direction in ARROWS and new.endswith(' на '+direction),'direction',pos,old,new)
                if old.startswith('До поселения: 2 дней'):
                    ok(new=='До поселения: 2 дня пути на '+direction,'days',pos,new)
                    stats['two-days']+=1
    stats['width']=w
    return t.result('landscape'),(n,m),(native,shown)

def compare(left,right):
    a,b=left
    c,d=right
    assert a.keys()==c.keys()
    counts=collections.Counter()
    # A site can be created as the player opens the map. Its name and
    # directions may vary between loads, even at the same resolution.
    # In each case require the value actually shown without the overlay.
    for pos in a:
        assert a[pos].keys()==c[pos].keys(),pos
        for i,v in a[pos].items():
            other=c[pos][i]
            if v==other:
                assert b[pos][i]==d[pos][i],(pos,i,v,b[pos][i],d[pos][i])
                counts['identical']+=1
            elif i in (10,11) and 12 in a[pos]:
                assert v==b[pos][i] and other==d[pos][i],(pos,i)
                counts['native site names']+=1
            else:
                assert i>=28 and i%2==0 and v.startswith('  До поселения: '),(pos,i,v,other)
                assert v.rpartition(' ')[0]==other.rpartition(' ')[0],(pos,i,v,other)
                assert v.split()[-1]==b[pos][i].split()[-1] and other.split()[-1]==d[pos][i].split()[-1]
                counts['native directions']+=1
    print('Map comparison',dict(counts))

if __name__=='__main__':
    tr=lua_init()[3]
    check_logic(tr)
    checked={}
    for tag in sys.argv[1:]:
        good,shape,data=check_screen(tr,tag)
        assert good,tag
        if shape in checked:
            compare(checked[shape],data)
        checked[shape]=data
