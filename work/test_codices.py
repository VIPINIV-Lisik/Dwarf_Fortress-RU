"""Verify visible book titles, search indices, clicks and optional full pages."""

import re
import sys

from common import W
from evidence import Evidence
from leg_corpus import Page

CASES={
    160:(42,40,'из гарниерита',{'future':[39],'scroll':[7],'many':[24,40],
        'castle':[6,36],'stone':[0],'yo':[35],'ye':[35],'chosen':[40]}),
    192:(60,42,'из молочного опала',{'future':[39],'scroll':[37],'many':[22],
        'castle':[51],'stone':[10,20],'yo':[22],'ye':[22],'chosen':[42]}),
}


def run(tag,world=None):
    a=Evidence(tag)
    width,height,_=a.snap('list0')
    count,chosen,material,queries=CASES[width]
    queries=dict(queries,none=[],all=list(range(count)))
    def grid(name):
        w,h,z=a.snap(name)
        a.expect((width,height)==(w,h),'dimensions',name)
        result=[]
        for i in range(13,62,3):
            title=z[i][:w-26].strip()
            detail=' '.join(s[w-26:].strip() for s in z[i:i+2]).strip()
            if title:
                result.append((title,detail))
                a.expect(not re.search('[a-zA-Z]|[?][?]|-переплётный кодекс',title),'title',name,i,title)
        return z[10].strip().rstrip('_'),result
    def indices(name):
        meta=next(line.split() for line in a.raw(name+'Meta').splitlines() if line.split()[3]=='4')
        result=list(map(int,meta[5:]))
        a.expect(meta[:3]==['4','-1','0'] and len(result)==int(meta[4]),'filter count',name)
        return result
    books={}
    for path in sorted(a.path.glob('list*.txt')):
        offset=int(path.stem[4:])
        _,items=grid(path.stem)
        a.expect(len(items)==17,'unfiltered page size',offset)
        for i,book in enumerate(items,offset):
            a.expect(books.setdefault(i,book)==book,'scrolled title changed',i,book)
    a.expect(sorted(books)==queries['all'],'book coverage',sorted(books))
    a.stats['books']=len(books)
    if width==192:
        for i,title in [(11,'В погоне за темой "Ямы"'),(27,'Время, отданное теме "Спаривание"'),
                        (40,'В погоне за темой "Спаривание"'),(42,'Эльф: природа или чудо?')]:
            a.expect(books[i][0]==title,'quoted title',i,books[i][0])
    else:
        a.expect(books[40][0]=='Подвели ли нас люди?','question mark',books[40])
    def folded(s):
        return s.casefold().replace('ё','е')
    for name,want in queries.items():
        value,result=grid(name)
        a.expect(indices('see'+name)==want,'indices',name,want)
        a.expect(result==[books[i] for i in want[:17]],'visible matches',name,value,result[:3])
        a.expect(all(folded(value) in folded(s) for s,_ in result),'does not match filter',name,value)
        a.stats['filters']+=1
    a.expect(indices('entered')==[chosen] and grid('chosenEntered')[1]==[books[chosen]],'enter')
    page=Page(a.path/'clicked.txt')
    title=books[chosen][0]
    header=f'«{title}», кодекс в переплёте {material}'
    record,=a.table('pages')
    a.expect(record[:5]==['clicked','4',str(chosen),'4',str(chosen)] and record[-1]==header,'click',record)
    a.expect(page.title==header==a.snap('opened')[2][7].strip() and
             page.paras[0].text.startswith('«'+title+'» — '),'destination',page.title)
    a.stats['clicks']+=1
    if world:
        for i,(name,desc) in books.items():
            path=W/f'screens/{world}/lex4p{i}.txt'
            page=Page(path)
            if desc.startswith('Кодекс в переплёте'):
                if name=='Без названия':
                    heading,opening='Без названия, кодекс в переплёте','Это легендарный кодекс в переплёте'
                else:
                    heading,opening='«'+name+'», кодекс в переплёте','«'+name+'» — '
                a.expect(page.title.startswith(heading) and page.paras[0].text.startswith(opening),
                         'list/page mismatch',i,name,page.title,page.paras[0].text)
                a.stats['codices compared']+=1
        a.expect(a.stats['codices compared']>0,'no matching books')
    return a.result('codices')


if __name__=='__main__':
    assert len(sys.argv)>1 and all([run(*x.split(':')) for x in sys.argv[1:]])
