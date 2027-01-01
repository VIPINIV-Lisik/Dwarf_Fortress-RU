import collections
import re
import sys

from collect_pack import lines
from common import REP, W, to_tsv, write
from test_grammar import lua_init


def check(trial):
    q=W/'screens'/trial if trial!='active' else W/'leanqa20701/qa'
    stats=collections.Counter()
    errors=[]
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def snap(k):
        a=lines(q,k)
        w,h=map(int,a[0].split()[:3:2])
        return w,h,[r.ljust(w) for r in a[1:]]
    L,M,G,tr=lua_init()
    for m in ['Wait','Rest']:
        for i in range(1,25):
            k=f'hours{m}{i}'
            w,h,a=snap(k)
            val=a[h-13][w//2-44:w//2+39].strip()
            count=f'{i} '+('час' if i in (1,21) else 'часа' if i in (2,3,4,22,23,24) else 'часов')
            exp=('Вы проведёте '+count+' без сна.' if m=='Wait' else 'Вы отдохнёте '+count+' и поспите, если понадобится.')
            expect(val==exp,'sleep/wait',k,exp,val)
            expect('s ' in a[h-30] and 'w ' in a[h-30] and 'Enter' in a[h-10],'controls',k)
            stats['durations']+=1
    for k,j in [('beforeCraft',5),('carve',8)]:
        w,h,a=snap(k)
        x=w//2-48
        names=[]
        for i in range(j):
            y=h-8-3*(j-1-i)
            expect(a[y][x:x+2]==chr(97+i)+' ','craft key',k,y,a[y][x:x+5])
            title=a[y][x+2:x+86].strip()
            desc=a[y+1][x+3:x+88].strip()
            names.append(title)
            expect(title and desc and not re.search(r'[a-zA-Z]|\.\.\.|Мясник|\[(сохранится|расходуется)\]',title+desc),'craft',k,y,title,desc)
            stats['crafts']+=1
        expect(len(set(names))==j,'missing recipes',names)
        if j==5:
            expect(names[0]=='Разделать тушу' and names[1]=='Заострить камень','verb',names)
    w,h,a=snap('petAnimal')
    prompt=a[h-9][w//2-44:w//2+33].strip()
    keys=a[h-8][w//2-44:w//2+33].strip()
    expect(prompt=='Выберите существо (1 из 1, только на соседней клетке).','target',prompt)
    expect('нажмите Enter' in keys and not re.search('[a-zA-Z]',keys.replace('Enter','')),'key',keys)
    for k in ('moveCrawl','actMOVEMENT'):
        w,h,a=snap(k)
        expect('Как вы будете двигаться?' in a[h-48],'gait',a[h-48].strip())
        expect('Ясная погода' in a[h-19],'sky',a[h-19].strip())
        for i in range(6):
            row=a[h-45+i*3][w//2-43:w//2+42].strip()
            expect(row.startswith(chr(97+i)+' ') and re.search(r'Скорость: \d[\d./]*',row) and not re.search('[a-zA-Z]',row[1:]),'speed',k,i,row)
            stats['gaits']+=1
    for k,n in [('optionsTell',6),('actionTell',4),('actionPreach',4)]:
        w,h,a=snap(k)
        x=w//2-45
        header=next(y for y,r in enumerate(a) if r[x+83:x+89]=='Готово')
        for i in range(n):
            line=a[header+3+3*i][x:x+84].rstrip()
            expect(line.startswith(chr(97+i)+' ') and len(line)>5 and line[2]!=' ' and not re.search('[a-zA-Z]',line[1:]),'shortcut',k,i,line)
            stats['shortcuts']+=1
    for key in ('Recite','Play','Dance','Preach','Tell','Compose'):
        a=lines(q,'state'+key)
        fields=dict(line.split('\t',1) for line in a if '\t' in line)
        expect(fields.get('mode') not in ('0',None),'open',key,fields.get('mode'))
        stats['performance']+=1
    w,h,a=snap('tripStart')
    expect(a[0][0]=='З' and a[0][w-1]=='В','tour',a[0][:5],a[0][-5:])
    w,h,a=snap('tripRest')
    expect('Вы проведёте 8 часов без сна.' in a[h-13],'rest',a[h-13].strip())
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('field-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:11]:
            print(str(err)[:184])
    return not errors
if __name__=='__main__':
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)
