"""Visible fortress tutorials. Every live text block and task prompt must fit."""

import collections
import re
import sys

from evidence import Evidence

# A click can reveal several boxes together, or change just a task marker.
# These lists record visible boxes rather than every previously loaded page.
TUTORIALS=[
    ('Управление камерой',('0','01','012','0123','4','4','4')),
    ('Горное дело',('0','01','012','3','3')),
    ('Склады',('0','01','2')),
    ('Рубка леса',('0','1','1')),
    ('Строительство',('0','01','2','3','4','45')),
    ('Карточки',('0','01','01')),
    ('Оповещения',('0','0')),
    ('Подготовка к прибытию каравана',('0',)),
]
TASKS={
    '0p0':['Сдвиньте камеру'],
    '0p1':['Поднимите камеру','Опустите камеру'],
    '0p4':['Приблизить','Отдалить'],
    '1p0':['Откройте раскопки'],
    '1p1':['Начало лестницы','Конец лестницы'],
    '1p2':['Возобновить','Завершите раскопки'],
    '1p3':['Выкопано клеток (0 из 20)'],
    '2p0':['Откройте меню складов'],
    '2p1':['Создайте общий склад'],
    '3p0':['Выберите рубку леса','Отметьте дерево'],
    '3p1':['Срубите дерево','Уберите брёвна на склад'],
    '4p0':['Откройте меню строительства'],
    '4p2':['Постройте мастерскую','Нажмите на мастерскую'],
    '4p3':['Добавьте задание','Сделайте кровать'],
    '4p4':['Установите кровать'],
    '5p0':['Нажмите на жителя или существо'],
    '5p1':['Закройте карточку'],
    '6p0':['Уберите красное оповещение'],
}
PHRASES={
    ('0','0'):'нажмите w a s d',
    ('0','1'):'нажмите e и c',
    ('0','3'):'Клавиша F1',
    ('0','4'):'клавишами [ ],',
    ('1','2'):'Нажмите Space',
    ('1','3'):'нужна площадка 3 на 3 клетки.',
    ('2','1'):'Нажмите «Принять» и выберите «Все».',
    ('2','2'):'Подойдёт и клавиша ESC.',
    ('5','0'):'Карточку жителя также можно открыть в меню «Существа» > «Жители».',
    ('6','0'):'На некоторые из них нужно реагировать сразу. У вас уже есть одно оповещение!',
}


def check(spec):
    trial,worker=spec.split(':')
    t=Evidence(trial)
    ok,stats=t.expect,t.stats
    w,h,_=t.snap('rFort')
    people=Evidence(worker)
    a,_,grid=people.snap('residents')
    ok(a==w and not people.errors and 'Существа' in grid[5] and 'Жители' in grid[7],'resident tabs',worker)
    # The stockpile review uses actual map clicks and the All icon.
    ok('tutflags' not in t.raw('plan') and 'stocklesson' not in t.raw('plan'),'synthetic progress')
    ok('savecheck region1 50' in t.raw('plan'),'wrong world')
    ok('dwarfmode/Stockpile/Paint' in t.raw('choose').splitlines()[0],'place stockpile')
    ok('dwarfmode/Stockpile/Some/Default' in t.raw('types').splitlines()[0],'choose type')
    for key in ('OPENED_STOCKPILE_PLACEMENT','PLACED_ALL_STOCKPILE'):
        ok(dict(t.table('stockState')).get(key)=='true','stockpile exercise',key)
    ok(not any(v=='true' for k,v in t.table('emptyPile')),'initial stockpile')
    ok(sum(v=='true' for k,v in t.table('pileType'))==15,'all stockpile categories')
    groups=collections.defaultdict(list)
    for r in t.table('guideRows'):
        groups[r[0]].append(r[1:])
    steps=t.table('guideSteps')
    expected=[(f'lesson{i}p{j}',str(3+i),str(j),heading,'end' if j==len(frames)-1 else 'next')
              for i,(heading,frames) in enumerate(TUTORIALS) for j in range(len(frames))]
    ok([tuple(r[:4]+r[5:]) for r in steps]==expected,'sequence')
    boxes={}
    for i,(heading,frames) in enumerate(TUTORIALS):
        menu=t.snap('menu'+str(i))[2]
        label=heading if i<7 else 'Подготовка к каравану'
        ok(label in menu[13+i*3][:w//2],i,'menu',label)
        ok('dwarfmode/Default' in t.raw('closed'+str(i)).splitlines()[0],i,'close panel')
        stats['tutorials']+=1
    for tag,ctx,j,heading,button,action in steps:
        tutorial=str(int(ctx)-3)
        visible=TUTORIALS[int(tutorial)][1][int(j)]
        a,b,grid=t.snap(tag)
        ok((a,b)==(w,h) and heading in grid[7] and 'dwarfmode/Help' in t.raw(tag).splitlines()[0],tag,'focus')
        ok(('Далее' if action=='next' else 'Хорошо') in grid[int(button)][w-68:w-49],tag,'button')
        ok(groups[tag][0]==['P','true',ctx,'20'],tag,'panel')
        origin=11
        for box in visible:
            key=tutorial,box
            words=[r for r in groups[tag] if r[0]=='W' and r[1]==box]
            ok(any(r[:3]==['B',box,'57'] for r in groups[tag]),tag,box,'unlaid panel')
            lines={}
            for _,_,_,px,py,link,word in words:
                x,y=int(px),int(py)
                ok(link=='-1' and y>=0 and 0<=x<x+len(word)<=57,tag,word,'bounds or link')
                row=lines.setdefault(y,[' ']*57)
                ok(not ''.join(row[x:x+len(word)]).strip(),tag,word,'overlap')
                row[x:x+len(word)]=word
                stats['spans']+=1
            targets={y:''.join(row) for y,row in lines.items()}
            candidates=[start for start in range(origin,int(button)-max(lines))
                        if all(grid[start+y][w-89:w-32]==line for y,line in targets.items())]
            ok(len(candidates)==1,tag,box,'missing or duplicate block',candidates)
            if candidates:
                origin=candidates[0]+max(lines)+1
            text=' '.join(targets[k].strip() for k in sorted(targets))
            ok(not re.search(r' {2,}| [,.!?)»]|\[C:',text),tag,'spacing',text[:165])
            keys=set(re.findall(r'[a-zA-Z]+[0-9]*',text))
            ok(not keys-{'w','a','s','d','c','e','Shift','Ctrl','Space','ESC','F1','x'},tag,'English',keys)
            if key in PHRASES:
                ok(PHRASES[key] in text,tag,box,'phrase',PHRASES[key])
            ok(boxes.setdefault(key,text)==text,tag,key,'changed while advancing')
            stats['blocks']+=1
        for task in TASKS.get(tag[6:],()):
            ok(any(task in line for line in grid[11:int(button)]),tag,'task',task)
            stats['task captions']+=1
        stats['steps']+=1
    ok(len(boxes)==24,'missing boxes',len(boxes))
    stats['distinct blocks']=len(boxes)
    return t.result('fort-first'),w,boxes


if __name__=='__main__':
    assert sys.argv[1:]
    runs=[check(t) for t in sys.argv[1:]]
    assert all(v[0] for v in runs)
    if len(runs)>1:
        assert len({v[1] for v in runs})>1
        assert all(v[2]==runs[0][2] for v in runs[1:])
        print('Same text in all eight tutorials')
