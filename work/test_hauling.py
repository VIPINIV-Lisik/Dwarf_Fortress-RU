from test_venues import fixture
from test_grammar import *
def day(n):
    k=0 if n%10==1 and n%100!=11 else 1 if n%10 in (2,3,4) and n%100 not in (12,13,14) else 2
    return str(n)+' '+('день','дня','дней')[k]
def expected(m,d,t,p,desired,most):
    mode=('Толкнуть','Ехать','Вести')[m]
    direction=('на север','на юг','на восток','на запад')[d]
    time='через '+day(t//1200) if t else 'без задержки'
    a=' '.join((mode,direction,time))
    checks={(0,0):'При любой загрузке (от 0%)',(100,1):'При любой загрузке (до 100%)',
            (100,0):'Вагонетка заполнена нужным грузом' if desired else 'Вагонетка полна',
            (0,1):'В вагонетке нет нужного груза' if desired else 'Вагонетка пуста'}
    item='Нужный' if desired else 'Весь'
    cap='более' if most else 'менее'
    b=checks.get((p,most),f'{item} груз занимает не {cap} {p}% объёма')
    return a,b,day(t//1200)
def run(folder,matrix=True):
    txt,view=fixture(folder)
    captures=collections.defaultdict(list)
    for row in txt('observations').splitlines():
        tag,*props=row.split('\t')
        captures[tag].append([int(k) for k in props])
    allkeys=set()
    stops=set()
    days=set()
    ids=set()
    modes=set()
    count=0
    faults=[]
    extra=[]
    for tag,group in captures.items():
        a=view(tag,'HaulingStopConditions')
        sign=group[0][1]
        if a[6][62:114].strip()!=f'Остановка {sign}. Условия отправления':
            extra.append((tag,'header',a[6][62:114].strip()))
        for route,stop,pos,i,m,d,t,p,want,most in group:
            y=14+7*(i-max(pos,0))
            if y<14 or y>28:continue
            allkeys.add((m,d,p,want,most))
            stops.add(stop)
            days.add(t//1200)
            ids.add((route,stop,i))
            modes.add((m,d))
            count+=1
            row=(a[y][62:134].strip(),a[y+1][62:134].strip(),a[y+3][63:76].strip())
            value=expected(m,d,t,p,want,most)
            if value!=row or a[y+3][100:106].strip()!=str(p)+'%':faults.append((tag,i,row,value))
        for y in range(5,34):
            if re.search('[a-zA-Z]',a[y][62:129]):extra.append((tag,y,a[y][62:129].strip()))
    print(folder,'views',len(captures),'visible',count,'combinations',len(allkeys),'days',len(days),'rules',len(ids),'different',len(faults),'other',len(extra))
    if faults:print(faults[:2])
    if extra:print(extra[:3])
    if matrix:
        assert len(allkeys)==240 and len(modes)==12 and len(stops)==2 and len(ids)==9
        assert {0,1,2,3,4,5,11,14,28,31,42,99,101,102,105}<=days
    assert not faults and not extra
    assert count>20
    assert 'Выберите вагонетку' in view('rsCartChoice')[6]
def offline():
    L,M,G,tr=lua_init()
    v=M('hauling')(G)
    num=0
    for m,d,days,p,wanted,most in itertools.product(range(3),range(4),[0,1,2,3,4,5,10,11,12,13,14,20,21,22,25,31,32,34,41,98,99,100,101,102,103,104,105,110,111,113,114,121,124,199,200,201,999],range(0,101,25),[False,True],[False,True]):
        args=(m,d,days*1200,p,wanted,most)
        actual=tuple(map(dec,v[b'haul_rule'](*args)))
        assert actual==expected(*args),(args,actual)
        assert len(actual[0])<=59 and len(actual[1])<=59 and len(actual[2])<=8
        num+=1
    print('rules outside game',num)
if __name__=='__main__':
    offline()
    for s in sys.argv[1:]:run(s.lstrip('-'),not s.startswith('-'))

