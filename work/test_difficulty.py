import re
import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init


def offline():
    _,_,_,tr=lua_init()
    for lo,hi in [(-10,99),(0,100000000),(-500,-14),(1,300)]:
        src=f'Допустимо от {lo} to {hi}'
        assert dec(tr[b'embark_range'](enc(src)))==f'Можно задать от {lo} до {hi}'
    for src in ('от 1 to 5','Допустимо от 0 до 5','Допустимо от 1 to 4 сезона'):
        assert tr[b'embark_range'](enc(src)) is None

def check(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    for key in ('ready','settingsBack'):
        w,h,a=t.snap(key)
        ok('Начать сразу' in a[17] and 'Подготовить экспедицию' in a[27],'options',key)
        ok('Выкл. Обычно   Сложно' in a[17] and 'Обычно   Сложно' in a[21],'difficulty',key)
        ok('Свои настройки' in a[25] and 'Тяжко' not in ''.join(a),'settings',key)
    pages={}
    data={}
    for name,k,index,*fields in t.table('filters'):
        if k=='P':
            w,h,a=t.snap(name)
            ok(fields==['118'] and 'Готово' in a[6] and 'Свои настройки' in a[6],'page',name)
            pages[name]=(int(index),a)
            continue
        first,a=pages[name]
        j=int(index)
        y=10+(j-first)*3
        label,lo,hi,val,numeric=fields
        shown=a[y][7:70].rstrip()
        n=a[y][70:].strip()
        help=a[y+1].strip()
        ok(label==shown and len(label)<=60 and label and not re.search('[a-zA-Z]',shown+help+n),'title',j,label,shown)
        if numeric=='true':
            # DF ships the first four death aversion penalties as 0.
            # The input editor offers 1..1000. Keep both facts intact.
            exceptional=52<=j<=55 and (lo,hi,val)==('1','1000','0')
            ok(n==val and (exceptional or int(lo)<=int(n)<=int(hi)),'number',j,n,val)
            if exceptional:
                stats['zero defaults']+=1
            ok(help==f'Можно задать от {lo} до {hi}','range',j,help)
        else:
            ok(j in (0,1,2,3,40,41,42,43) and n=='Да' and not help,'toggle',j,n)
        if j in data:
            ok(data[j]==(label,n,help),'redisplay',j)
        data[j]=(label,n,help)
        stats['visible']+=1
    ok(set(data)==set(range(118)),'parameters')
    ok(len({r[0] for r in data.values()})==118,'duplicate labels')
    stats['ranges']=sum(bool(r[2]) for r in data.values())
    stats['parameters']=len(data)
    for start,topic in ((4,'Враги и купцы'),(62,'Экономика'),(77,'Землевладельцы')):
        n=10 if start==77 else 5
        for offset in range(3*n):
            label=data[start+offset][0]
            ok(label.startswith(topic+' — порог ') and str(1+offset%n) in label,'trigger',start+offset,label)
            ok(('(моды)' in label)==(n==10 and offset%n>=3),'mod flag',start+offset,label)
    ok(stats['ranges']==110,'count')
    return t.result('difficulty'),data

if __name__=='__main__':
    offline()
    data=[check(tag) for tag in sys.argv[1:]]
    if data:
        assert all(r[0] for r in data)
        assert all(r[1]==data[0][1] for r in data)
