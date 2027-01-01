"""Adventure companions. Check individual choices, selected pets and the remaining budget."""

import collections
import hashlib
import re
import sys

from common import to_tsv
from evidence import Evidence


def catalog(test):
    """Compare native offers, prices and sex glyphs with the pre-edit run."""
    # Reference from advUICompanionsOld. Keep this check reproducible without
    # shipping the original 149 screen dumps. Include repeated castes and costs.
    reference='1fbf9ff7495eef7b8197911a5c3a73780a297ef52cf08a28b3c586f1ff0095ac'
    test.expect(len(test.table('companions'))==2558,'captured rows')
    offers={}
    ids=set()
    selected={}
    for row in test.table('companions'):
        tag,side=row[:2]
        if side=='P':
            who,points,count,size,offset,first=map(int,row[2:])
            w,h,r=test.snap(tag)
            test.expect(size==(90,2020)[who],tag,'offers',size)
            test.expect(r[h-3].rstrip().endswith(f'Очки на снаряжение и животных: {points}'),tag,'balance')
            test.expect('Завершить подготовку' in r[h-3] and 'Добавить героя' in r[h-3],tag,'buttons')
            selected[tag]=(who,count,points)
            continue
        _,_,index,creature,sex,kind,x,y,mark=row
        index,x,y,sex=map(int,(index,x,y,sex))
        end=w-18 if side=='R' else w//2-11
        raw=r[y][x:end].rstrip()
        if sex in (0,1):
            expected=f'{x+len(raw)+1}:{12-sex}:7:0'
            test.expect(raw.endswith(',') and mark==expected and x+len(raw)+1<end,
                        tag,side,index,'sex symbol',raw,mark)
        else:
            test.expect(sex==-1 and not mark and not raw.endswith(',') and raw[:1].isupper(),
                        tag,index,'sexless',raw,mark)
        label=raw.removesuffix(',')
        test.expect(label and not re.search(r'[a-zA-Z]|\.\.\.| ребёнок$|^(охота|война) |^Щенок ',label),
                    tag,side,index,'label',label)
        if side=='L':
            test.expect(index==max(offset,0)+(y-18)//3 and index<count,tag,'selected',index)
            continue
        price=r[y][end:].strip()
        test.expect(index==first+(y-17)//3
                    and re.fullmatch(r'\d+ очк\.',price),tag,'price',index,price)
        entry=(creature,sex,kind,label,price)
        test.expect(offers.setdefault((who,index),entry)==entry,tag,index,'inconsistent')
        ids.add(creature)
    for tag,count,points in [('dwarf0',0,190),('goose',1,184),('gosling',2,178),('three',3,77),
                             ('hunter',4,46),('war',5,15),('removed',4,21),('poor',4,21)]:
        test.expect(selected.get(tag)==(0,count,points),tag,'selection',selected.get(tag))
    test.expect(selected['adopted'][1]==1 and selected['human0'][2]-selected['adopted'][2]==26,'purchase')
    test.expect(len(selected)==149 and len(offers)==2110 and len(ids)==517,'coverage',len(offers),len(ids))
    data=sorted((owner,animal,sex,kind,cost) for (owner,_),(animal,sex,kind,_,cost) in offers.items())
    test.expect(hashlib.sha256(to_tsv(data).encode('utf-8')).hexdigest()==reference,'offers and prices')
    types=collections.Counter(o[2] for o in offers.values())
    test.expect(types=={'STANDARD':1062,'CHILD':792,'TRAINED_HUNTER':104,'TRAINED_WAR':152},'types',types)
    names={(id,sex,kind):label for id,sex,kind,label,_ in offers.values()}
    for creature,sex,kind,name in [
        ('ELK',0,'STANDARD','Вапити'),('MOOSE',0,'STANDARD','Лосиха'),
        ('GIANT_ELK',1,'STANDARD','Гигантский вапити'),('MOOSE, GIANT',1,'STANDARD','Гигантский лось'),
        ('GIANT_SWAN',0,'CHILD','Птенец гигантского лебедя'),
        ('CENOZOIC_MEGALODON',1,'CHILD','Детёныш мегалодона'),
        ('BIRD_ALBATROSS',1,'CHILD','Птенец альбатроса'),('GOAT',0,'CHILD','Козлёнок'),
        ('LYNX',1,'TRAINED_WAR','Боевая рысь'),('LYNX',0,'TRAINED_HUNTER','Охотничья рысь'),
        ('ELEPHANT',0,'TRAINED_WAR','Боевая слониха'),('ELEPHANT',1,'TRAINED_WAR','Боевой слон')]:
        actual=names.get((creature,sex,kind))
        test.expect(actual==name,creature,sex,kind,actual,name)
    test.stats.update(offers=len(offers),species=len(ids),young=types['CHILD'],
                      trained=types['TRAINED_HUNTER']+types['TRAINED_WAR'])


def selections(trial):
    test=Evidence(trial)
    w,h,rows=test.snap('war')
    mid=w//2
    for i,expected in enumerate(['Гусыня','Гусёнок','Альпака','Охотничья собака','Боевая собака']):
        test.expect(rows[18+3*i][10:mid-11].rstrip()==expected+',','on team',i,rows[18+3*i])
    for y,expected in [(17,'Охотничья собака'),(20,'Боевая собака'),(23,'Собака'),
                       (26,'Щенок'),(29,'Охотничья собака'),(32,'Боевая собака')]:
        test.expect(rows[y][mid+8:w-18].rstrip()==expected+',','dog',y,rows[y])
    _,_,r=test.snap('removed')
    test.expect(r[18][10:mid-11].rstrip()=='Гусёнок,','removed',r[18])
    test.expect(rows[19][9:mid-11].rstrip()==r[16][9:mid-11].rstrip(),'unchanged nickname')
    test.expect('Очки на снаряжение и животных' in r[h-3],'points',r[h-3])
    _,_,adopted=test.snap('adopted')
    test.expect(adopted[18][10:mid-11].rstrip()=='Детёныш айе-айе,','young companion',adopted[18])
    test.expect(adopted[20][mid+8:w-18].rstrip()=='Детёныш айе-айе,','young in list',adopted[20])
    test.expect(adopted[50][mid+8:w-18].rstrip()=='Охотничий аллозавр,','hunting',adopted[50])
    test.expect(adopted[53][mid+8:w-18].rstrip()=='Боевой аллозавр,','trained',adopted[53])
    test.expect('Состав отряда' in test.raw('party') and 'В путь!' in test.raw('party'),'party')
    catalog(test)
    return test.result('adv-pets')


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([selections(trial) for trial in sys.argv[1:]])
