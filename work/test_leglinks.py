"""Follow the fifteen links in a five-chapter chronicle by clicking its text."""

import re
import sys

from evidence import Evidence
from leg_corpus import Page

SOURCES={
    (0,217):'Страл Рамкалори', (6,109):'Любопытная Злоба', (0,310):'Тур Краснохватова',
    (1,84):'Упыреугрозы', (6,213):'Меньший Ужас', (0,175):'Сареве Равноспелова',
    (7,90):'Закуска Устрашения', (1,90):'Соблазновеса', (6,221):'Вор Звучания',
    (0,1450):'Стозу Порчеворонов',
}

def run(trial):
    t=Evidence(trial)
    followed=set()
    for j,row in enumerate(t.table('followed'),1):
        number,kind,ident,x,y=map(int,row[:5])
        word=row[5]
        key=kind,ident
        t.expect(number==j and key in SOURCES,'link index',j,row)
        src=Page(t.path/f'source{j}.txt')
        dst=Page(t.path/f'target{j}.txt')
        t.expect(src.title=='«Подвели ли нас люди?», кодекс в переплёте из гарниерита','title',src.title)
        para=src.paras[2]
        t.expect(re.findall(r'Глава (\d+)\.',para.text)==list('12345'),'chapters',j)
        t.expect(all(x in para.text for x in ('Ранней весной 3 года','В 29 году','Поздней зимой 29 года','В 49 году','В 61 году')),'dates',j)
        w,h,before=t.snap('before'+str(j))
        hits=[r for r in para.bag if int(r[5])==j and int(r[0])+3==x and int(r[1])+9==y and r[8]==word]
        t.expect(len(hits)==1 and tuple(map(int,hits[0][6:8]))==key and before[y][x-1:x-1+len(word)]==word,'position',j,x,y,word)
        w,h,after=t.snap('after'+str(j))
        t.expect(SOURCES[key] in dst.title and dst.title==after[7].strip() and dst.n>0,'wrong destination',j,dst.title,after[7])
        t.stats['clicks']+=1
        followed.add(key)
    t.expect(t.stats['clicks']==15 and followed==set(SOURCES),'coverage')
    t.stats['destinations']=len(followed)
    return t.result('leglinks')
if __name__=='__main__':
    assert len(sys.argv)>1 and all([run(t) for t in sys.argv[1:]])
