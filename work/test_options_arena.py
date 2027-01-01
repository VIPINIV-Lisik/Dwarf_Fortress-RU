"""Arena environment and tree selector in the two supported QA window sizes."""

import re
import sys

from common import BUILD, dec
from evidence import Evidence
from screens import verify_overlay

SKY=(
    ('Без кучевых облаков','Редкие кучевые','Много кучевых, дождь','Кучево-дождевые',
     'Перистые облака','Без слоистых облаков','Высокослоистые','Слоистые с дождём',
     'Слоисто-дождевые','Без тумана','Лёгкая дымка','Туман','Густой туман'),
    ('Драконье пламя','Магма','Огонь','Палящая жара','Жарко','Тепло','Прохладно',
     'Холодно','Как под землёй','Лёгкий мороз','Сильный мороз','Смертельный холод','Абсолютный ноль'),
    ('Рассвет','Утро','Позднее утро','Полдень','После полудня','Ближе к вечеру',
     'Ранний вечер','Вечер','Сумерки','Ночь','Полночь','Глубокая ночь','Раннее утро'),
)
TEMPERATURES=(50000,12000,11000,10080,10070,10050,10035,10020,10015,9999,9968,9850,9508)
TIMES=(550,800,1050,1300,1400,1550,1700,1850,2050,2200,0,200,400)
AGES=(1,2,4,5,10,11,12,14,20,21,22,25,100,101,111,112,114,121,222,500)


def years(n):
    suffix='лет'
    if (n//10)%10!=1:
        suffix={1:'год',2:'года',3:'года',4:'года'}.get(n%10,'лет')
    return f'{n} {suffix}'


def age_forms():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    handlers=lua.execute((BUILD/'df-ru/adaptation/arena_options.lua').read_bytes())(lua.table())
    for i in range(10001):
        assert dec(handlers[b'arena_years'](i))==years(i),i
    print('age forms',10001)


def check_sky(t):
    for tag in ('sky','evening'):
        _,_,lines=t.snap(tag)
        t.expect(lines[9][5:65].strip()=='Погода, температура и время суток','caption',tag)
        for column,(a,b) in enumerate(((5,26),(26,46),(46,65))):
            for i,label in enumerate(SKY[column]):
                actual=lines[i+11][a:b]
                t.expect(actual==label.ljust(b-a) and actual.endswith(' '),tag,i,column,label,actual)
                t.stats['labels']+=1
    # DF keeps cirrus as an independent flag. The other five selectors
    # are mutually exclusive inside their own group.
    data=t.table('weather')
    t.expect(len(data)==40,'click count',len(data))
    for i,(tag,temp,tm,*colors) in enumerate(data[1:]):
        ok=tag=='cell'+str(i) and len(colors)==39
        t.expect(ok,tag,'position',i,len(colors))
        selected={j for j,c in enumerate(colors) if c=='2,0,1'}
        expected={min(i,3),max(5,min(i,8)),max(9,min(i,12)),18 if i<13 else min(i,25),29 if i<26 else i}
        if i>=4:
            expected.add(4)
        t.expect(expected==selected,tag,'selection',selected,expected)
        t.expect(int(temp)==(10050 if i<13 else TEMPERATURES[min(i-13,12)]),tag,'temperature',temp)
        t.expect(int(tm)==(1300 if i<26 else TIMES[i-26]),tag,'time',tm)
        t.stats['weather_clicks']+=1


def check_trees(t):
    data=t.table('wood')
    state={}
    rows={}
    for tag,kind,*row in data:
        if kind=='P':
            state[tag]=row
            rows[tag]=[]
        else:
            assert kind=='R' and int(row[0])==len(rows[tag])
            rows[tag].append(row[1:])
    width,height,lines=t.snap('firstTree')
    full=rows['firstTree']
    t.expect(len(full)==len({r[1] for r in full})==72,'tree IDs')
    last=72-len(range(12,height-6,3))
    seen=set()
    for tag in ('firstTree','wood15','wood30','wood45','wood'+str(last)):
        start,age,sel,count,query=state[tag]
        t.expect(rows[tag]==full and not query and int(count)==len(full),tag,'data')
        grid=t.snap(tag)[2]
        for j,y in enumerate(range(12,height-6,3)):
            i=int(start)+j
            label=grid[y][8:width-33].strip()
            t.expect(label==full[i][2].capitalize() and not re.search('[a-zA-Z]',label),tag,i,label,full[i])
            seen.add(i)
    t.expect(len(seen)==72,'tree coverage',len(seen))
    t.stats['trees']+=len(seen)
    for n in AGES:
        row=t.snap('age'+str(n))[2][6]
        t.expect(row[width-57:width-42].strip()==years(n),'age',n,row[width-57:width-42])
        t.expect(row[width-38:].strip()=='Создать' and row[8:46]==lines[6][8:46],'button',n)
        t.stats['tree_ages']+=1
    t.expect(state['selectTree'][2]==full[last][1],'native tree selection',state['selectTree'][2],full[last])
    t.expect(rows['after']==[r for r in full if r[1]=='BIRCH'] and state['after'][4]=='БЕРЕ','search')
    t.expect(t.snap('treeResults')[2][12][8:].strip()=='Берёза' and state['birch'][2]=='BIRCH','birch id')
    t.expect(t.snap('birch')[2][6][8:46].strip()=='Берёза','selection caption')
    t.stats['selections']+=2


def check(trial):
    t=Evidence(trial)
    verify_overlay(t.path)
    t.expect(not re.search(r'no display match|STOPPED',t.raw('status')),'synchronization')
    for i,expected in enumerate(["Добавить воду","Добавить магму","Добавить грязь","Добавить снег","Убрать жидкости и брызги"]):
        row=t.snap('liquid'+str(i))[2][9].strip()
        mode=('WATER','MAGMA','MUD','SNOW','REMOVE')[i]
        t.expect(f'liquid{i} dwarfmode/DWARF_ARENA/Paint/ARENA_{mode}_PAINT' in t.raw('status'),'paint mode',i)
        t.expect(row==expected,'fluids',i,row,expected)
        t.stats['fluids']+=1
    t.expect(not t.snap('afterLiquid')[2][9].strip(),'exit fluid mode')
    check_sky(t)
    check_trees(t)
    return t.result('arena-settings')


if __name__=='__main__':
    age_forms()
    results=[check(trial) for trial in sys.argv[1:]]
    assert results and all(results)
