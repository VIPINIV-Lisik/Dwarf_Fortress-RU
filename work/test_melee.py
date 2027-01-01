"""Adventure combat menus on the previous release and live test grids."""

import re
import sys

from common import dec, enc
from evidence import Evidence
from test_adventure_text import initial


def labels(f):
    options=[
        ('Борьба Королева-консорт Тикут Ликотэстил','Борьба с супругой короля (Тикут Ликотэстил)'),
        ('Хватать with правое плечо','Захват правым плечом'),
        ('Хватать with левое предплечье','Захват левым предплечьем'),
        ('Хватать with железное копьё','Захват железным копьём'),
        ('Хватать with медный баклер','Захват медным баклером'),
        ('Grab with железо боевой топор','Захват железным боевым топором'),
        ('Хватать шея with правое предплечье','Схватить за шею (правым предплечьем)'),
        ('Хватать верх тела with левое плечо','Схватить за верхнюю часть тела (левым плечом)'),
        ('Хватать большой палец, правая кисть with левое плечо','Схватить за большой палец правой кисти (левым плечом)'),
        ('Хватать четвёртый палец ноги, левая ступня with медный щит','Схватить за четвёртый палец левой ступни (медным щитом)'),
        ('Хватать «-туника из шерсти альпаки-» with правое плечо','Схватить за «-тунику из шерсти альпаки-» (правым плечом)'),
        ('Бороться с помощью левое предплечье','Приёмы левым предплечьем'),
        ('Запереть правое запястье with правое предплечье','Заломить правое запястье (правым предплечьем)'),
        ('Подсечка верх тела with левое предплечье','Повалить, удерживая за верхнюю часть тела (левым предплечьем)'),
        ('Бросить с помощью верх тела with левое предплечье','Бросить, удерживая за верхнюю часть тела (левым предплечьем)'),
        ('Освободить захват левое предплечье on верх тела','Отпустить верхнюю часть тела (захват левым предплечьем)'),
    ]
    for src,want in options:
        got=f('wrestle_label',src)
        assert got==want,(src,got,want)
        assert f('wrestle_label',got) in (None,got),got
    for src in ('Хватать','Борьба','«Хватать with левое плечо»','Произведение «Борьба»','The Last Battle'):
        assert f('wrestle_label',src) is None,src
    return len(options)


def defense(f):
    examples=[
        ('Уклонение (Сносный)','Уклонение — ур. 2'),
        ('Парировать (Сносный)','Парирование — ур. 2'),
        ('Блок (Сносный)','Блок — ур. 2'),
        ('Блок пинаете with медный баклер (Сносный)','Блокировать пинок медным баклером — ур. 2'),
        ('Парирование колете with железо копьё (Сносный)','Парировать укол железным копьём — ур. 2'),
        ('Уклонение NE','Уклониться на северо-восток'),
        ('Уклонение Восток','Уклониться на восток'),
        ('Двигаясь северо-востока','Движется на северо-восток'),
        ('Двигаясь север','Движется на север'),
        ('Атака you','Атакует вас'),
    ]
    for src,want in examples:
        got=f('defense_label',src)
        assert got==want,(src,got,want)
        assert not f('defense_label',got),got
    for s in ('Атака', 'Двигаясь с места','Двигаясь по дороге','Блок (Книга)','Парировать Гостя'):
        assert not f('defense_label',s),s
    return len(examples)


def reports(f):
    who='королева-консорт Тикут Ликотэстил'
    other='генерал Зулбан Кибурмим'
    assert f('announcement','The '+who+' attacks you but You jump away!',False)==\
        'Супруга короля (Тикут Ликотэстил) атакует вас, но вы отпрыгиваете!'
    assert f('announcement','You хватаете the '+who+' by the верх тела сзади with your левое предплечье!',False)==\
        'Вы сзади хватаете супругу короля (Тикут Ликотэстил) левым предплечьем за верхнюю часть тела!'
    release="You release the grip of Your левое предплечье on the "+who+"'s верх тела."
    assert f('announcement',release,False)=='Вы снимаете захват левым предплечьем с верхней части тела супруги короля (Тикут Ликотэстил).'
    moves=[
        ('The '+other+' наносит удар по you , но выстрел отражён!',
         'Генерал (Зулбан Кибурмим) атакует вас, но вы блокируете удар!'),
        ('The '+who+' наносит удар по you , но выстрел отражён with the медь щит!',
         'Супруга короля (Тикут Ликотэстил) атакует вас, но вы блокируете удар медным щитом!'),
        ('You хватаете the '+other+' by the правая кисть with your правое предплечье!',
         'Вы хватаете генерала (Зулбан Кибурмим) правым предплечьем за правую кисть!'),
        ("You меняете the grip of Your правое предплечье on the "+other+"'s правая кисть.",
         'Вы меняете захват правой кисти генерала (Зулбан Кибурмим) правым предплечьем.'),
        ("The "+other+" разрывает the grip of Your правое предплечье on The "+other+"'s правая кисть.",
         'Генерал (Зулбан Кибурмим) высвобождает правую кисть из вашего захвата (правое предплечье).'),
        ("The "+who+" разрывает the grip of Your правое плечо from The "+who+"'s верх тела!",
         'Супруга короля (Тикут Ликотэстил) высвобождает верхнюю часть тела из вашего захвата (правое плечо)!'),
        ('The '+other+' attacks you but You dodge!',
         'Генерал (Зулбан Кибурмим) атакует вас, но вы уклоняетесь!'),
    ]
    for src,want in moves:
        got=f('announcement',src,False)
        assert got==want,(src,got,want)
        assert f('announcement',got,False)==got,got


def replay(lua,h,f,tag):
    """Re-run the overlay over captures from before the change, including overflow."""
    t=Evidence(tag)
    lua.execute(b"""
        dfhack={gui={matchFocusString=function(a,b) return a==b end},screen={
            readTile=function() return {bg=3} end, getKeyDisplay=function(i) return string.char(96+i) end}}
        df={interface_key={}}
        for i=1,26 do df.interface_key['OPTION'..i]=i end
    """)
    def obj(**kw):
        return lua.table_from({k.encode('ascii'):v for k,v in kw.items()})

    def frame(key,mode,holds=0,count=0,offset=0):
        w,ht,rows=t.snap(key)
        grid=[bytearray(enc(s)) for s in rows]
        def put(x,y,new):
            assert 0<=x<=w-len(new) and 0<=y<ht,(key,x,y,new)
            grid[y][x:x+len(new)]=new
        def text(x,y,n):
            return bytes(grid[y][x:x+n])
        def paint(x,y,old,new,*_):
            assert text(x,y,len(old))==old,(key,x,y,old)
            put(x,y,new.ljust(len(old)))
        def binding(ink,x,y,chars,_):
            assert ink[b'fg']==2 and ink[b'bg']==3 and ink[b'bold']
            put(x,y,chars)
        lua.globals()[b'dfhack'][b'screen'][b'paintString']=binding
        a=obj(open=True,mode=mode,unit_choice=lua.table_from([1,2]),wrestle=lua.table_from([1]*holds),
              cl_type=lua.table_from([1]*count),scroll_position_cl=offset)
        mi=obj(adventure=obj(attack=a),view_sheets=obj(open=False),help=obj(open=True))
        def draw(focus=b'dungeonmode/Attack'):
            h[b'aim_draw'](mi,focus,w,ht,text,paint)
            return [dec(bytes(line)) for line in grid]
        assert draw()==rows,key
        mi[b'help'][b'open']=False
        assert draw(b'dungeonmode/Default')==rows,key
        mi[b'view_sheets'][b'open']=True
        assert draw()==rows,key
        mi[b'view_sheets'][b'open']=False
        out=draw()
        x=w//2-49
        for src,dst in zip(rows,out):
            assert src[:x-1]==dst[:x-1] and src[x+97:]==dst[x+97:],(key,src,dst)
            if 'Готово' in src:
                assert src.index('Готово')==dst.index('Готово'),key
        return out

    for key,mode,holds,n,patterns in [
        ('pickX',0,0,0,('a Генерал (Зулбан Кибурмим)','b Без пощады: Супруга короля','Движется на северо-восток')),
        ('yield',1,0,0,('Супруга короля (Тикут Ликотэстил) сдаётся. Всё равно атаковать?','Alt+y','ESC')),
        ('pickUp',2,0,0,('Смертельно: Генерал (Зулбан Кибурмим)','Атакует вас','b Блок — ур. 2')),
        ('stepBlock',6,0,0,('a Блокировать пинок медным баклером — ур. 2',)),
        ('stepR',7,0,0,('a Уклониться на северо-восток','b Уклониться на восток')),
        ('stepB',8,0,6,('a Захват правым плечом','e Захват железным боевым топором','f Захват медным баклером')),
        ('stepO',9,1,3,('верхняя часть тела — Тикут Ликотэстил','c Отпустить верхнюю часть тела')),
        ('pickDuo',8,2,6,('b Приёмы правым предплечьем','правая кисть — Зулбан Кибурмим')),
        ('stepJoint',9,2,4,('a Заломить правое запястье','b Повалить, удерживая за правую кисть',
                             'c Бросить, удерживая за правую кисть','d Отпустить правую кисть')),
    ]:
        screen='\n'.join(frame(key,mode,holds,n))
        for text in patterns:
            assert text in screen,(key,text)
    for group in 'CE':
        seen=set()
        for suffix in ['']+list('123456'):
            code=group+suffix
            data=dict(t.table('status'+code))
            offset=int(data['scroll_position_cl'])
            name='step'+code
            _,_,rows=t.snap(name)
            after=frame(name,9,0,58,offset)
            weapon=None
            for i,y in enumerate(range(28,59,3)):
                src=rows[y][rows[y].index('Хватать'):].strip()
                expected=f('wrestle_label',src)
                assert expected and not re.search('[a-zA-Z]',expected),src
                label,tool=expected.rsplit(' (',1)
                assert weapon in (None,tool)
                weapon=tool
                assert after[y].strip()==chr(i+97)+' '+label,(name,src,after[y])
                seen.add(offset+i)
            assert ' · Захват '+weapon[:-1] in after[25],(name,after[25])
        assert seen==set(range(58)),group
        t.stats['choices']+=len(seen)
    assert t.result('combat-replay')


def live(tag):
    t=Evidence(tag)
    pages={}
    keys=[row[-1] for row in t.table('keyCodes')]
    w,h,rows=t.snap('stepB')
    x=w//2-49
    title=next(y for y,row in enumerate(rows) if 'Борьба с ' in row)
    assert rows[title][x+92:].strip()=='Готово',(tag,rows[title])
    assert 'супругой короля' in rows[title],rows[title]
    pens=t.raw('cellsB')
    for i in range(6):
        y=title+(i+1)*3
        assert rows[y][x+11:].startswith(keys[i]+' Захват '),rows[y]
        assert '{%d:2/0/true}%s'%(x+11,keys[i]) in pens
    tools=[row[x+13:].strip().removeprefix('Захват ') for row in rows if 'Захват ' in row]
    t.stats['instruments']=len(tools)
    for name,tool in [('C',tools[2]),('E',tools[4])]:
        targets={}
        for suffix in ['']+list('1234567'):
            code=name+suffix
            data=dict(t.table('status'+code))
            count=int(data['cl_type'].rsplit('=',1)[1])
            assert data['mode']=='9'
            offset=int(data['scroll_position_cl'])
            _,_,rows=t.snap('step'+code)
            head=next(s for s in rows if 'Борьба с ' in s)
            assert ' · Захват '+tool in head,(tag,code,head)
            choices=[s for s in rows if 'хватить за ' in s or 'with ' in s]
            assert choices,(tag,code)
            for i,s in enumerate(choices):
                assert s[x+11:].startswith(keys[i]+' Схватить за '),(tag,code,s)
                phrase=s[x+13:].strip()
                assert tool not in phrase,(tag,code,tool,phrase)
                assert not re.search('[a-zA-Z]',phrase) and len(phrase)<=78,(tag,code,phrase)
                target=phrase
                assert targets.setdefault(offset+i,target)==target,(code,i,target)
            t.stats['rows']+=len(choices)
        assert set(targets)==set(range(count)) and count>=48,(tag,name,count,len(targets))
        assert targets[0]=='Схватить за верхнюю часть тела',targets[0]
        assert targets[8]=='Схватить за правую кисть',targets[8]
        assert 'Схватить за четвёртый палец левой ступни' in targets.values()
        pages[name]=targets
        t.stats['choices']+=len(targets)
    assert pages['C']==pages['E'],tag
    assert t.result('combat-ui')


if __name__=='__main__':
    lua,gen,commands,f=initial()
    count=labels(f)+defense(f)
    reports(f)
    print('Adventure combat labels:',count)
    for tag in sys.argv[1:]:
        if tag.startswith('before='):
            replay(lua,commands,f,tag.split('=',1)[1])
        else:
            live(tag)
