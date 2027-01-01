"""Cyrillic text in the native Legends filter, its results and real clicks.
The test writes text to the open field, then uses Backspace to trigger the
game's own search. It does not simulate the OS keyboard layout."""

import re
import sys

from evidence import Evidence
from leg_corpus import Page


def run(tag):
    a=Evidence(tag)
    def grid(name):
        w,h,z=a.snap(name)
        return z[10].strip().rstrip('_'),[(z[i].strip(),z[i+1].strip()) for i in range(13,62,3) if z[i].strip()]
    pages={r[0]:r[1:] for r in a.table('pages')}
    for mode,index,query,part,material in [
        ('4',3,'практика','Менг Заретопориков','из огненного опала'),
        ('3',1,'убие','Устоллуру','из висмутовой бронзы'),
        ('1',0,'гелу','Гелу Нивирнихде Укуе','')]:
        _,full=grid('listL'+mode)
        a.expect(len(full)=={'4':9,'3':2,'1':17}[mode],'list',mode)
        wanted=[full[index]]
        a.expect(part in wanted[0][0] and material==wanted[0][1],'item name',mode,wanted)
        checks=[('upper',query.upper(),wanted),('empty','щщщщщщ',[]),('clear','',full),
                ('match',query,wanted),('applied',query,wanted)]
        if mode=='4':
            checks+=[('yo','мёртвое',[full[4]]),('ye','мертвое',[full[4]])]
            a.expect('Мёртвое Погребение' in full[4][0] and 'Конгломератовая плита' in full[4][0],'stone',full[4])
        for kind,s,expected in checks:
            name=kind+mode
            value,found=grid(name)
            a.expect(value==s and found==expected,'filter',name,s,value,found[:2])
            a.stats['queries']+=1
            if mode!='1' and kind!='applied':
                meta=next(line.split() for line in a.raw('data'+name+'Meta').splitlines() if line.split()[3]==mode)
                order=list(map(int,meta[5:]))
                a.expect(meta[:3]==[mode,'-1','0'] and len(order)==int(meta[4]) and
                         order==[full.index(row) for row in expected],'mapping',name,meta)
                a.stats['orders']+=1
        key='clicked'+mode
        category,num,actual,position,n,title=pages[key]
        a.expect(category==actual==mode and num==position==str(index) and int(n)>0 and
                 part in title and material in title,'click',mode,title,num,position)
        page=Page(a.path/(key+'.txt'))
        a.expect(page.title==title and page.paras and not re.search('[a-zA-Z]',title),'article',key,title)
        a.stats['clicks']+=1
    a.expect(len(pages)==3 and a.stats['orders']==10 and a.stats['queries']==17,'coverage')
    return a.result('legsearch')
if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([run(t) for t in sys.argv[1:]])
