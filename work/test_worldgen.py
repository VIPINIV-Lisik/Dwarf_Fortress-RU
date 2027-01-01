import collections
import re
import sys
import textwrap

from common import BUILD, read, rows
from evidence import Evidence


def check(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    w,h,a=t.snap('welcome')
    start=w//2-29
    lines=textwrap.wrap(read(BUILD/'df-ru/adaptation/welcome.txt').strip(),57)
    for i,expected in enumerate(lines):
        ok(a[i+11][start:start+57].rstrip()==expected,'welcome',i,a[i+11][start:start+57],expected)
    ok('Хорошо' in a[14+len(lines)],'confirm')
    _,_,a=t.snap('basic')
    fields=['Карманный|Очень маленький|Маленький|Средний|Большой','5 лет|50 лет|100 лет|250 лет|500 лет']
    fields+=['Очень мало|Мало|Умеренно|Много|Очень много']*3
    fields+=['Очень низкая|Низкая|Средняя|Высокая|Очень высокая',
             'Вымершие|Изолированные|Нетронутая глушь|Любая глушь|Одомашненные',
             'Очень скудные|Скудные|Умеренные|Богатые|Очень богатые']
    for i,row in enumerate(fields):
        for j,word in enumerate(row.split('|')):
            start=4+j*22
            actual=a[4+i*5][start-2:start+20].strip()
            ok(actual==word,'basic option',i,j,actual,word)
            stats['basic']+=1
    lookup=dict(rows('dictionary',BUILD))
    raw=t.table('paramList')
    table=collections.defaultdict(list)
    base=[]
    for r in raw:
        if r[1]=='M':
            table[r[0]].append(r[2:])
            if r[0]=='p0':
                base.append(r[2:])
    ok(len(base)==192,'size',len(base))
    ids={}
    values={}
    for page,_,first,n,selected in (r for r in raw if r[1]=='P'):
        ok(n=='192' and selected=='0' and table[page]==base,'reordered',page)
        w,h,a=t.snap(page)
        for pos,row in enumerate(base[int(first):int(first)+17]):
            i,src,default,options=row
            idx=int(i)
            y=10+3*pos
            actual=a[y][4:66].strip()
            ex=lookup.get(src,src).strip()
            ok(ex==actual,page,i,src,ex,actual)
            ok(not re.search('[a-zA-WZ]|[.]{3}|начальное |конечное |соб[.]',actual),page,i,'label',actual)
            ok(not re.search('[a-zA-WZ][a-zA-Z]',a[y+1]),page,i,'range',a[y+1])
            val=a[y][67:].strip()
            ok(val and not re.search('[a-zA-Z]{2}',val),page,i,'value',val)
            if idx in ids:
                ok((actual,val)==(ids[idx],values[idx]),page,'inconsistent',i)
            ids[idx]=actual
            values[idx]=val
            stats['advanced-rows']+=1
    ok(len(ids)==192,'coverage',set(range(192))-ids.keys())
    stats['advanced']=len(ids)
    for j,adj in enumerate('болотистых пустынных лесных горных океанских ледниковых тундровых луговых холмистых'.split()):
        for k,last in enumerate(('клеток в начале','областей в начале','областей в конце')):
            idx=119+j*3+k
            ok(ids[idx]==f'Минимум {adj} {last}','biome',idx,ids[idx])
            stats['biome']+=1
    for i in range(41,77,6):
        for j in range(5):
            ok(ids[i+1+j].startswith('Вес ') and ids[i+1+j].endswith(f'({20*j}-{20*(j+1)})'),'weight',i,j,ids[i+j+1])
            stats['weights']+=1
    return t.result('worldgen'),ids,values

if __name__=='__main__':
    result=[check(k) for k in sys.argv[1:]]
    assert result and all(x[0] for x in result)
    assert all(x[1:]==result[0][1:] for x in result)
