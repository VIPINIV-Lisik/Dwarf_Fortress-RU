"""Visible Legends category labels, dates, counters and links at two widths."""

import re
import sys

from common import dec
from evidence import Evidence
from leg_corpus import Page
from test_book import COUNTS, navigation
from test_grammar import lua_init


def run(tag,width):
    t=Evidence(tag)
    titles=navigation(t)
    ok=t.expect
    categories=['Исторические личности','Места','Артефакты','Кодексы, свитки и прочее',
                'Края','Подземные края','Цивилизации и другие сообщества','Постройки','Летописи по эпохам']
    w,h,home=t.snap('homeL')
    ok(w==width,'resolution',w)
    for i,category in enumerate(categories,1):
        words=home[15+3*i].strip().rsplit(None,1)
        ok(words==[category,str(COUNTS[i])],'category',i,words)
        _,_,menu=t.snap('listL'+str(i))
        ok(menu[7].strip()==category,'title',category,menu[7])
        t.stats['categories']+=1
    _,_,eras=t.snap('listL9')
    ok(eras[13][w-23:].strip()=='712 событий' and eras[16][w-23:].strip()=='1313 событий','era totals')
    _,_,works=t.snap('listL4')
    ok(works[16][w-23:].strip()=='Плита из' and works[17][w-23:].strip()=='стерлингового серебра',
       'material',works[16].strip(),works[17].strip())
    _,_,buildings=t.snap('listL8')
    for j in (0,1):
        ok(buildings[13+3*j][w-23:].strip()=='Шпиль преисподней','spire',j)
    seen=set()
    pages={}
    for path in t.path.glob('L*at*i*.txt'):
        cat,off,last=map(int,re.fullmatch(r'L(\d+)at(\d+)i(\d+)',path.stem).groups())
        _,_,lines=t.snap(path.stem)
        for j in range(17):
            i=j+off
            if i>=COUNTS[cat]:
                break
            key=f'lex{cat}p{i}'
            row=lines[13+3*j]
            ok(row.strip() and not re.search('[a-zA-Z]',row),'list item',key,row.strip())
            if key in pages:
                ok(row==pages[key],'differs on scroll',key,row,pages[key])
            pages[key]=row
            if cat==1:
                title=row[3:w-24].strip()
                ok(title==titles[key],'name',key,title,titles[key])
                ok(not re.search('ский богиня|рысь богиня|муравей-рабочий божество|дварф слуга',title),'form',key,title)
                if i not in seen:
                    seen.add(i)
                    years=row[w-23:].strip()
                    if years:
                        ok(re.fullmatch(r'(?:род\. \d+)?(?: ?ум\. \d+)?',years),'years',key,years)
                        t.stats['dated rows']+=1
                        if 'род.' in years:
                            year=re.search(r'род\. (\d+)',years)[1]
                            header=Page(t.path/(key+'.txt')).paras[0].text
                            ok('Год рождения — '+year+'.' in header,'birth date differs',key,header,years)
                            t.stats['years of birth']+=1
            if cat==2:
                typename=row[w-25:].strip()
                expected={7:'Тёмная крепость',8:'Тёмная крепость',11:'Тёмные ямы',
                          **{j:'Тёмные ямы' for j in range(13,18)}}.get(i)
                if expected:
                    ok(typename==expected,'type',key,typename,expected)
                ok(titles[key].endswith(', '+typename.lower()),'heading',key,titles[key],typename)
                desc=Page(t.path/(key+'.txt')).paras[0].text
                ok(desc.endswith(' — '+typename.lower()+'.'),'description',key,desc,typename)
    t.stats['index items']=len(pages)
    t.stats['biographies']=len(seen)
    ok(set(pages)==set(titles) and len(seen)==346,'index coverage')
    ok(t.stats['years of birth']==147,'birth coverage',t.stats['years of birth'])
    return t.result('legend_index')

def counts():
    _,_,_,tr=lua_init()
    for i in [*range(0,222),999,1000,1231,15432,20013,1000000]:
        expect='событий'
        if i%100 not in [11,12,13,14]:
            if i%10==1:
                expect='событие'
            if i%10 in (2,3,4):
                expect='события'
        result=dec(tr[b'legend_number'](str(i).encode('ascii')))
        assert result==f'{i} '+expect,(i,result)
    print('Event totals checked',228)
if __name__=='__main__':
    counts()
    assert len(sys.argv)==3
    assert all([run(sys.argv[1],160),run(sys.argv[2],192)])
