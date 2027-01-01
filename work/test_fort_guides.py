"""Replay all fortress reference pages, checking controls, links and native word positions."""

import collections
import re
import sys

from evidence import Evidence

# Display order, DF help context, page count and the title shared by all pages.
TOPICS = [
    (30,4,'Выживание'), (31,4,'Посадка'), (32,3,'Другие источники пищи'),
    (33,1,'Ящики, мешки и бочки'), (44,1,'Отходы и мусор'), (34,1,'Торговля'),
    (35,1,'Кабинеты и управление'), (46,1,'Счастье и стресс'), (45,1,'Копать глубже'),
    (36,1,'Руда и плавка'), (37,1,'Ловушки и рычаги'), (38,1,'Колодцы'),
    (39,1,'Слабые водоносные слои'), (40,1,'Одежда'), (41,6,'Места встреч и заведения'),
    (42,4,'Армия'), (43,1,'Пандусы и каналы'), (47,1,'Цели'),
    (13,1,'Участки'), (14,1,'Маршруты вагонеток'), (18,1,'Правосудие'),
    (17,1,'Знать и управленцы'), (19,1,'Отряды'), (15,1,'Запасы'),
    (16,1,'Бригады'), (21,1,'Рабочие заказы'), (20,1,'Мир'), (12,1,'Зоны'),
]
SAMPLES = {
    'lesson0p2':'шахтёр, лесоруб и рыбак.',
    'lesson2p2':'выберите «Мастерские» > «Земледелие» > «Бойня».',
    'lesson5p0':'Купец согласится, если сделка ему выгодна и он сможет увезти все товары.',
    'lesson9p0':'Для первой плавки обычно берут древесный уголь из углевыжигательной печи.',
    'lesson14p3':'После лечения некоторым пациентам нужны костыли.',
    'lesson21p0':'например управляющему и счетоводу.',
}


def menus(rendered,w,build,duty):
    # Compare quotation marks in the help text with the text on actual
    # screens, where menu captions can differ from raw DF dictionary keys.
    choices={
        'workshops':('Мастерские','Земледелие','Печи','Механическая мастерская'),
        'farms':('Винокурня','Грядка','Рыбная мастерская','Бойня'),
        'furnaces':('Плавильня','Углевыжигательная печь'),
        'machine':('Машины и жидкости','Рычаг'),
        'allZones':('Зоны',),
        'barracksMade':('Кабинет','Свалка','Рыбалка','Загон/пастбище','Темница'),
        'trainOrder':('Тренироваться','Форма','График'),
        'schedule':('Настроить режимы','График по месяцам'),
        'monthly':('Изм.','Копия'),
    }
    builder,troops=Evidence(build),Evidence(duty)
    quoted=set(re.findall(r'«([^»]+)»',' '.join(rendered.values())))
    tested=set()
    for tag,labels in choices.items():
        src=builder if tag in ('workshops','farms','furnaces','machine') else troops
        width,_,grid=src.snap(tag)
        assert width==w and not src.errors,(src.trial,src.errors)
        captions={v.strip() for line in grid for v in re.split('  +',line.strip())}
        for label in labels:
            assert label in quoted and label in captions,(tag,label,src.trial)
            tested.add(label)
    paths=re.findall(r'«[^»]+»(?: > «[^»]+»)+',' '.join(rendered.values()))
    assert len(paths)==9,paths
    for path in paths:
        terms=re.findall(r'«([^»]+)»',path)
        assert all(t in tested or t=='Строительство' for t in terms),path
    print(w,len(paths),'menu paths,',len(tested),'captions checked against',build,duty)


def check(spec):
    trial,*references=spec.split(':')
    t=Evidence(trial)
    ok,stats=t.expect,t.stats
    w,h,_=t.snap('rFort')
    ok('savecheck region1 50' in t.raw('plan'),'world')
    first=t.snap('topics0')[2]
    second=t.snap('topics12')[2]
    ok('Справка и руководства' in first[10],'list heading')
    steps=t.table('guideSteps')
    panels=collections.defaultdict(list)
    for r in t.table('guideRows'):
        panels[r[0]].append(r[1:])
    expected=[]
    rendered={}
    for i,(ctx,count,title) in enumerate(TOPICS):
        for page in range(count):
            expected.append([f'lesson{i}p{page}',str(ctx),str(page),title,'end' if page+1==count else 'next'])
        ok(any(title in row[w//2:] for row in (first if i<16 else second)[12:]),'index',title)
        stats['topics']+=1
    ok([s[:4]+s[5:] for s in steps]==expected,'page order or skipped page')
    ok(set(s[0] for s in steps)==set(panels),'wrong set of panels')
    for tag,ctx,page,title,row,action in steps:
        a,b,grid=t.snap(tag)
        ok((a,b)==(w,h) and 'dwarfmode/Help' in t.raw(tag).splitlines()[0],tag,'focus')
        ok(title in grid[7],tag,'missing heading',title)
        button='Далее' if action=='next' else 'Хорошо'
        ok(button in grid[int(row)][w-68:w-49],tag,'missing button',button)
        stats['buttons']+=1
        data=panels[tag]
        ok(data[0]==['P','true',ctx,'20'],tag,'closed or different panel')
        boxes=[r for r in data if r[0]=='B' and int(r[3])>0]
        ok([int(r[1]) for r in boxes]==list(range(TOPICS[int(tag[6:].split('p')[0])][1])),tag,'page count')
        ok(boxes[int(page)][2]=='57',tag,'width')
        lines={}
        for r in data:
            if r[0]!='W' or r[1]!=page:
                continue
            _,_,idx,px,py,link,word=r
            x,y=int(px),int(py)+11
            ok(link=='-1' and 11<=y<int(row) and 0<=x<x+len(word)<=57,tag,idx,'bounds or link',r)
            line=lines.setdefault(y,[' ']*57)
            ok(not ''.join(line[x:x+len(word)]).strip(),tag,idx,'overlap',word)
            line[x:x+len(word)]=word
            stats['spans']+=1
        ok(lines and min(lines)==11,tag,'missing text')
        body=[]
        for y in range(11,max(lines)+1):
            target=''.join(lines.get(y,' '*57))
            actual=grid[y][w-89:w-32]
            ok(actual==target,tag,y,'render',actual,target)
            if actual.strip():
                body.append(actual.rstrip())
                ok(not re.search(r'[a-zA-Z]| {2,}| [,.!?)»]|\[C:',actual.rstrip()),tag,y,'spacing or language',actual)
                stats['lines']+=1
        rendered[tag]=' '.join(body)
        if tag in SAMPLES:
            ok(SAMPLES[tag] in rendered[tag],tag,'phrase',SAMPLES[tag])
        stats['pages']+=1
    ok(stats['spans']>=1050 and stats['lines']>=440,'unexpected text loss')
    ok('dwarfmode/Default' in t.raw('allDone').splitlines()[0],'return to game')
    passed=t.result('fort-guides')
    if passed and references:
        menus(rendered,w,*references)
    return passed,w,rendered


if __name__=='__main__':
    runs=[check(t) for t in (sys.argv[1:] or ['fortManual107D','fortManualWide107D'])]
    assert all(v[0] for v in runs)
    if len(runs)>1:
        assert len({v[1] for v in runs})>1
        assert all(v[2]==runs[0][2] for v in runs[1:])
        print('Same text on all 44 pages across window sizes')
