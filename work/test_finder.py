import collections
import re
import sys

from evidence import Evidence

# Position, display name and numerical meaning are checked independently.
# Numeric choices are harvested after real arrow clicks in both windows.
LABELS='Ширина участка|Высота участка|Окрестности|Дух края|Высота|Температура|Осадки|Дренаж|Камень для флюса|Слабый аквифер|Мощный аквифер|Река|Почва (макс.)|Глина|Песок|Железо|Золото|Серебро|Медь|Никель|Цинк|Платина|Олово|Свинец'.split('|')
KEYS=[*range(12),19,20,21,30000,30001,30002,30003,30004,30005,30010,30012,30016]
NAMES={2:'Спокойные Дикие Нетронутые',3:'Добрый Обычный Злой',4:'Низкая Средняя Высокая',
       5:'Низкая Средняя Высокая',6:'Скудные Умеренные Обильные',7:'Слабый Средний Сильный'}
def choices(key):
    if key<=1:
        return {i:str(i) for i in range(1,17)}
    vals=NAMES.get(key,'Нет Да').split()
    if key==19:
        vals=['Нет почвы','Тонкий слой','Средний слой','Глубокий слой']
    return {-1:'Неважно',**dict(enumerate(vals))}

def check(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    raw=t.table('searchData')
    params=collections.defaultdict(list)
    for name,k,pos,id,value,*_ in raw:
        if k=='V':
            params[name].append((int(pos),int(id),int(value)))
    seen=collections.defaultdict(set)
    stable={}
    for name,k,start,n,result,strict,*more in (r for r in raw if r[1]=='P'):
        w,h,a=t.snap(name)
        ok(int(n)==len(KEYS) and [key for pos,key,val in params[name]]==KEYS,'order',name)
        ok(more[-1]=='true','focus',name)
        x=w-42
        for j,(pos,key,num) in enumerate(params[name][int(start):int(start)+11]):
            y=3+3*j
            label=a[y][x:x+18].rstrip()
            option=a[y][x+18:x+32].rstrip()
            ok(label==LABELS[pos] and a[y][x+32:].strip()=='','label',name,pos,label,a[y][x+32:])
            ok(choices(key).get(num)==option,'option',name,label,num,option)
            seen[key].add(num)
            stable[key,num]=(label,option)
            stats['rows']+=1
        status=a[37][x:].strip()
        if name.startswith('scan'):
            ok(re.fullmatch(r'Поиск \d+ из 9\.\.\.\s+Остановить',status),'progress',status)
            stats['counters']+=1
        elif name in ('before2','before3','before4') or (name.startswith('done') and name!='done0'):
            ok(result=='2' and strict=='9999' and re.fullmatch(r'Подходящее место найдено!\s+Искать',status),'found',status)
        else:
            ok(status=='Искать','button',name,status)
    ok(params['finder']==params['reset'],'reset')
    for key in KEYS:
        ok(seen[key]==set(choices(key)),'coverage',key,seen[key],choices(key))
    stats['filters']=len(seen)
    stats['choices']=len(stable)
    # A ceiling on soil thickness must produce a superset at each step.
    areas=collections.defaultdict(dict)
    for row in t.table('ranks'):
        if row[1]=='R':
            name,k,x,y,rank,elev,geo=row
            areas[name][int(x),int(y)]=int(rank)
        else:
            name,k,depth,result,strict,bx,width,height,retries=row
            ok(name=='batch'+str(int(depth)+1) and bx=='-1' and width==height=='33' and int(retries)<200,'scan',row)
    previous=set()
    for i,expected in enumerate([0,90,317,359,405]):
        area=areas['batch'+str(i)]
        ok(len(area)==33*33,'region count',i,len(area))
        matched={xy for xy,v in area.items() if v!=-1}
        ok(len(matched)==expected and previous<=matched,'soil criterion',i,len(matched),expected)
        previous=matched
        stats['regions']+=len(area)
    ok('Сбросить поиск' in t.raw('filtered') and 'Поиск места' in t.raw('cleared'),'clear search')
    for idx,tag in enumerate(['origins','originNext']):
        w,h,a=t.snap(tag)
        x=w-42
        ok(a[3+3*idx][x:].strip()==a[30][x:].strip()!='','chosen origin',idx)
        ok('Население' in a[32] and 'Поселений' in a[33],'civ data',idx)
        ok(('Король','Королева')[idx] in a[35] and a[36][x:].strip(),'ruler',idx)
        stats['origins']+=1
    return t.result('finder'),stable

if __name__=='__main__':
    data=[check(tag) for tag in sys.argv[1:]]
    assert data and all(r[0] for r in data) and all(r[1]==data[0][1] for r in data)
