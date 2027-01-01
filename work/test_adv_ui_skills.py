"""Adventure creation. Check what is visible after choosing and editing a build."""

import re
import sys

from evidence import Evidence


def check(trial):
    test=Evidence(trial)
    w,h,rows=test.snap('custom0')
    mid=w//2
    test.expect(rows[17][mid+3:w-18].rstrip()=='Арбалеты — ур. 5','initial crossbow',rows[17])
    test.expect(rows[20][mid+3:w-18].rstrip()=='Булавы — нет опыта','untrained',rows[20])
    test.expect(rows[38][mid+3:w-18].rstrip()=='Дальний бой — ур. 3','ranged skill',rows[38])
    test.expect(rows[17][2:mid-20].rstrip()=='Сила — средняя','strength',rows[17])
    test.expect(rows[20][2:mid-20].rstrip()=='Ловкость — высокая','agility',rows[20])
    test.expect('Очки характеристик' in rows[h-3] and 'Очки навыков' in rows[h-3],'budgets',rows[h-3])
    levels={0:5,7:3,8:3,9:1,17:2,28:1}
    names={}
    attributes={}
    for page,offset in enumerate((0,15,30,45,60,75,90,104)):
        _,_,r=test.snap(f'custom{page}') if page else (w,h,rows)
        for i,y in enumerate(range(17,60,3)):
            number=offset+i
            left=r[y][2:mid-20].rstrip()
            label=r[y][mid+3:w-18].rstrip()
            rank=levels.get(number,0)
            level='ур. '+str(rank) if rank else 'нет опыта'
            name,sep,desc=label.partition(' — ')
            test.expect(sep and desc==level and name[:1].isupper() and
                        not re.search('[a-zA-Z.]',name),'skill',number,label,level)
            test.expect(names.setdefault(number,name)==name,'scroll',number,name)
            test.expect(r[y][w-18:].strip()==f'{5+rank} очк.','price',number,r[y])
            index=i+(4 if page else 0)
            test.expect(attributes.setdefault(index,left)==left,'attribute scroll',index,left)
            test.expect(' — ' in left and not re.search('[a-zA-Z]',left),'attribute',index,left)
    test.expect(len(set(names.values()))==119,'distinct skills',len(set(names.values())))
    test.expect(len(set(attributes.values()))==19,'distinct attributes')
    test.stats.update(skills=len(names),attributes=len(attributes))
    for frame,points,rank,mace in [('startAgain',3,5,0),('cheaper',12,4,0),
                                  ('plusMace',7,4,1),('twoMace',1,4,2)]:
        _,_,r=test.snap(frame)
        test.expect(r[17][mid+3:w-18].rstrip()==f'Арбалеты — ур. {rank}',frame,'crossbow')
        expected=f'ур. {mace}' if mace else 'нет опыта'
        test.expect(r[20][mid+3:w-18].rstrip()=='Булавы — '+expected,frame,'mace')
        test.expect(r[h-3].rstrip().endswith(f'Очки навыков: {points}'),frame,'points',r[h-3])
    test.expect('Подтвердить выбор' in rows[h-3] and 'Архетипы' in rows[h-3],'buttons')
    def summary(tag):
        _,_,r=test.snap(tag)
        test.expect(r[16][w-49:].strip()=='Характеристики и навыки',tag,'heading')
        data=[s[w-49:].rstrip() for s in r[19:h-5] if s[w-49:].strip()]
        for value in data:
            test.expect(' — ' in value and len(value)<=46 and not re.search('[a-zA-Z]',value),
                        tag,'summary',value)
        return data
    crossbow=summary('crossbow')
    test.expect(crossbow==['Ловкость — высокая','Стойкость — выше среднего',
        'Сосредоточенность — выше среднего','Чувство пространства — выше среднего',
        'Координация движений — выше среднего','Арбалеты — ур. 5','Плавание — ур. 1',
        'Наблюдательность — ур. 3','Чтение — ур. 1','Дальний бой — ур. 3','Уклонение — ур. 2'],
        'crossbow summary',crossbow)
    test.expect(summary('modified')==crossbow[:5]+['Булавы — ур. 2','Арбалеты — ур. 4']+crossbow[6:],
                'manual skills in summary')
    for i,(name,count) in enumerate(zip(
        ['Арбалеты','Булавы','Копья','Мечи','Молоты','Топоры','Борьба','Поэзия',
         'Ораторское искусство','Пение','Игра на клавишных','Игра на струнных',
         'Игра на духовых','Игра на ударных','Танец',''],
        [11,16,16,16,16,16,13,9,14,8,10,10,10,12,11,0])):
        page=summary('preset'+str(i))
        test.expect(len(page)==count,i,'lines',len(page))
        if name:
            test.expect(any(s.startswith(name+' — ур. ') for s in page),i,'specialty',name)
        test.stats['presets']+=1
    test.expect(summary('extremes')==['Сила — превосходная','Ловкость — очень низкая','Арбалеты — ур. 10'],
                'extreme values')
    test.expect(summary('outOfOrder')==[s+' — ур. 1' for s in (
        'Булавы','Копья','Скрытность','Чтение следов','Дисциплина','Лазание','Верховая езда')],
        'manual order')
    for frame,strip,expected,points in [
        ('plain',17,'Сила — средняя',35),
        ('stronger0',17,'Сила — выше среднего',30),('slower0',20,'Ловкость — ниже среднего',31),
        ('stronger1',17,'Сила — высокая',21),('slower1',20,'Ловкость — низкая',22),
        ('stronger2',17,'Сила — превосходная',2),('slower2',20,'Ловкость — очень низкая',3),
    ]:
        _,_,r=test.snap(frame)
        test.expect(r[strip][2:mid-20].rstrip()==expected,frame,expected,r[strip])
        test.expect(r[h-3].lstrip().startswith(f'Очки характеристик: {points} '),frame,'points',r[h-3])
    for i,points in enumerate((90,84,77,69,60,50,39,27,14,0),1):
        _,_,r=test.snap(f'level{i}')
        test.expect(r[17][mid+3:w-18].rstrip()==f'Арбалеты — ур. {i}',i,r[17])
        test.expect(r[17][w-18:].strip()==f'{5+i} очк.',i,'price')
        test.expect(r[h-3].rstrip().endswith(f'Очки навыков: {points}'),i,r[h-3])
    ink=test.raw('priceCols')
    for x,style,value in [(2,'7/0/false','Сила — средняя'),(mid-20,'3/0/true','5 очк.'),
                          (mid+3,'7/0/true','Арбалеты — ур. 5'),(w-18,'3/0/true','10 очк.'),
                          (2,'2/0/true','Ловкость — высокая'),(mid+3,'7/0/false','Булавы — нет опыта')]:
        test.expect('{%d:%s}%s'%(x,style,value) in ink,'text colour',x,value)
    test.expect('Принять внешность' in test.raw('appearance'),'continue to appearance')
    return test.result('adv-skills')


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(trial) for trial in sys.argv[1:]])
