"""Regression cases for adjacent actions, wound and spatter labels and coloured thoughts."""

import re
from textwrap import wrap

from common import BUILD, dec, enc, read
from test_grammar import lua_init
from test_sheets import colors

OWNER='Нор Волнистоковов'
BLOOD=OWNER+"'s кровь человека"
HURT=('Его верх тела рассечены. Его верх тела dripping '+BLOOD+'. '
      'Его левое лёгкое изуродовано до неузнаваемости. Его левое лёгкое oozing '+BLOOD+'. '
      'His левые ложные рёбра is mangled beyond recognition. Его левое плечо gushing '+BLOOD+'. '
      'Его правое предплечье gushing '+BLOOD+'.')
LOST='Его правое предплечье gone. Его левое плечо gone.'
MOOD='He feels satisfied upon improving чтение намерений.'
MOOD_RU='Он доволен ростом навыка «Проницательность».'
MOOD_RAW='[C:7:0:1]He feels [C:2:0:1]satisfied [C:7:0:1]upon improving чтение намерений.'


def initial():
    lua,_,g,h=lua_init()
    def f(name,*args):
        method=h[enc(name)]
        assert method is not None,name
        value=method(*(enc(a) if isinstance(a,str) else a for a in args))
        if isinstance(value,tuple):
            value=value[0]
        return dec(value) if value else None
    return lua,g,h,f


def vocabulary(g):
    forms={}
    for path in (BUILD/'data/vanilla/vanilla_bodies/objects').glob('body*.txt'):
        for word,many in re.findall(r'\[BP:[^]:]+:([^]:]+):([^]:]+)\]',read(path)):
            forms[word]=many
    assert len(forms)>=319
    assert g[b'gender'][enc('верх тела')]==1 and g[b'gender'][enc('низ тела')]==1
    for word,many in forms.items():
        for label in (word,many):
            assert g[b'd'][b'bp'][enc(label)],label
            assert g[b'gender'][enc(label)] in (1,2,3,4),label
        assert g[b'gender'][enc(many)]==4,many
        if word!=many:
            assert g[b'gender'][enc(word)]!=4,word
    assert g[b'gender'][enc('левая булава щупальца')]==2
    assert g[b'gender'][enc('второй палец ноги')]==1
    for raw,shown,number in [
        ('левая лапа','левая лапа',2),('правые задние лапы','правые задние лапы',4),
        ('третья левая когтистая лапа','третья левая когтистая лапа',2),
        ('левая третья копыто','левое третье копыто',3),('правая вторая пень','правый второй пень',1),
        ('правая передняя корни','правые передние корни',4),('седьмая ветвь','седьмая ветвь',2)]:
        assert g[b'd'][b'bp'][enc(raw)]==enc(shown),raw
        assert g[b'd'][b'bp'][enc(shown)]==enc(shown),shown
        assert g[b'gender'][enc(shown)]==number,shown
    return len(forms)


def actions(f):
    cases=[
        ('Разговор — Чистильщик рыбы','Поговорить с чистильщиком рыбы'),
        ('Разговор — Фермер','Поговорить с фермером'),
        ('Осмотреть Чистильщик рыбы','Осмотреть чистильщика рыбы'),
        ('Осмотреть Фермер','Осмотреть фермера'),
        ('Get ил (Восток)','Подобрать ил (Восток)'),
        ('Get '+BLOOD+' (Восток)','Подобрать кровь человека ('+OWNER+') (Восток)'),
        ('Атаковать the upturned-нос чистильщик рыбы (Восток)','Атаковать курносого чистильщика рыбы (Восток)'),
        ('Бой the upturned-нос чистильщик рыбы (Восток)','Выбрать приём — курносый чистильщик рыбы (Восток)'),
        ('Атаковать the tangled-зубы фермер (Восток)','Атаковать кривозубого фермера (Восток)'),
        ('Бой the tangled-зубы фермер (Восток)','Выбрать приём — кривозубый фермер (Восток)'),
        ('Attack the upturned-nosed farmer (East)','Атаковать курносого фермера (Восток)'),
        ('Combat the tangled-toothed fish cleaner (West)','Выбрать приём — кривозубый чистильщик рыбы (Запад)'),
        ('Get воду (Юг)','Подобрать воду (Юг)'),
        ('Get a water (N)','Подобрать воду (Север)'),
        ('Осмотреть королева-консорт Тикут Ликотэстил','Осмотреть супругу короля (Тикут Ликотэстил)'),
        ('Разговор — королева-консорт Тикут Ликотэстил','Поговорить с супругой короля (Тикут Ликотэстил)'),
        ('Переход к гладкий микроклиновый пол (Запад)','Перейти к гладкому микроклиновому полу (Запад)'),
        ('Атаковать the королева-консорт Тикут Ликотэстил (Вос...','Атаковать супругу короля (Тикут Ликотэстил) (Восток)'),
    ]
    for src,want in cases:
        got=f('near_action',src,54)
        assert got==want,(src,got,want)
        assert len(enc(got))<=54
        assert f('near_action',got,54) in (None,got),got
    for src in ('Осмотреть себя','Разговор — «the Nose»','Меч Get ил','Get «The Very Last»',
                'Возвести стену','Разговор — Фермерский Союз','Книга «Атаковать the фермер»'):
        assert f('near_action',src,54) in (None,src),src
    return len(cases)


def fluid(f):
    for kind in ('брызги','слой'):
        for source in (BLOOD,OWNER+"'s человек кровь",OWNER+"'s human blood"):
            label=f('spatter_label',kind+' of '+source,38)
            assert label==kind+' крови ('+OWNER+')',(source,label)
        for source in (OWNER+"'s челове...",OWNER+"'s человек ..."):
            label=f('spatter_label',kind+' of '+source,38,OWNER+"'s человек кровь")
            assert label==kind+' крови ('+OWNER+')',(source,label)
            other=f('spatter_label',kind+' of '+source,38,"Другой's человек кровь")
            assert other and 'кров' not in other and 'Другой' not in other and OWNER in other,other
    for source,want in [('слой of water','слой воды'),('брызги of кровь человека','брызги крови человека'),
                        ('слой of mud','слой грязи'),('a spattering of blood','брызги крови')]:
        assert f('spatter_label',source,38)==want,(source,f('spatter_label',source,38))
    assert not f('spatter_label','меч of Ice',38)
    assert not f('spatter_label','«брызги of Water»',38)
    sample="слой of Тикут Чернилекружева's дварф..."
    assert f('spatter_label',sample,38,"Тикут Чернилекружева's дварф слёзы")=='слой слёз (Тикут Чернилекружева)'
    assert f('spatter_label',sample,38,"Тикут Чернилекружева's дварф кровь")=='слой крови (Тикут Чернилекружева)'
    issue='Бехал Джасмук Аде Ритбир'
    for kind,adj in [('золотой','золотые'),('серебро','серебряные'),('медь','медные')]:
        name=issue+' '+kind+' монеты [12]'
        assert f('pack_label',name,None,'COIN')==adj+' монеты ('+issue+') [12]',name
    assert f('pack_label',BLOOD,None,'LIQUID_MISC')=='кровь человека ('+OWNER+')'


def attacks(f):
    examples=[
        ('Нормальный удар, квадрат','Обычная сложность · прямой удар'),
        ('Сложный удар, может только пастись','Сложно попасть · удар вскользь'),
        ('Непростой Медленный, довольно плотный','Непросто попасть · медленно · плотный удар'),
        ('Легкий удар, почти прямой удар','Легко попасть · почти идеальный удар'),
        ('Нормальный удар, не может попасть прямо','Обычная сложность · удар наискось'),
        ('Normal strike, square','Обычная сложность · прямой удар'),
    ]
    for src,want in examples:
        got=f('aim_rating',src)
        assert got==want,(src,got,want)
    for s in ('квадрат','Рыночный квадрат','Пустое место, квадрат','strike','квадрат из колонн'):
        assert f('aim_rating',s) is None,s
    for src,want in [
        ('колотите/железо боевой молот','Удар железным боевым молотом'),
        ('колете/железо копьё','Укол железным копьём'),
        ('колотите/древко/железо копьё','Удар древком железного копья'),
        ('полосуете/железо короткий меч','Режущий удар железным коротким мечом'),
        ('шлёпаете/плоская сторона/железо боевой топор','Удар плашмя железным боевым топором'),
        ('ударяете/навершие/железо кинжал','Удар навершием железного кинжала'),
        ('бьёте/медь щит','Удар медным щитом'),
        ('бьёте/правая кисть','Удар правой рукой'),
        ('пинаете/левая ступня','Пинок левой ногой'),
    ]:
        got=f('aim_weapon',src)
        assert got==want,(src,got,want)
    for src,item,want in [
        ('шлёпаете/плоская сторона/железо коро','железо короткий меч','Удар плашмя железным коротким мечом'),
        ('ударяете/навершие/железо короткий ме','железо короткий меч','Навершием железного короткого меча'),
        ('шлёпаете/плоская сторона/железо боев','железо боевой топор','Удар плашмя железным боевым топором'),
        ('ударяете/навершие/железо боевой топо','железо боевой топор','Навершием железного боевого топора'),
    ]:
        got=f('aim_weapon',src,item,36)
        assert got==want and len(got)<=36,(src,got)
        assert not f('aim_weapon',src,'железо копьё',36)


def messages(f):
    for kind,label,verb,liquid,result in [
        ('SHIELD','медный щит','Съесть',False,'Лизнуть медный щит'),
        ('FLASK','бурдюк из кожи лошади','Съесть',False,'Лизнуть бурдюк из кожи лошади'),
        ('ARMOR','медная кираса','Съесть',False,'Лизнуть медную кирасу'),
        ('MEAT','рубленая печень мула [5]','Съесть',False,'Съесть рубленую печень мула [5]'),
        ('LIQUID_MISC','вода [3]','Выпить',True,'Выпить воду [3]'),
        (None,'слива','Съесть',False,'Съесть сливу')]:
        value=f('inventory_action',verb+' — '+label,label,None,liquid,False,kind)
        assert value==result,(kind,value)
    for verb in ('You lick the ','Вы пробуете на язык ','Вы облизываете '):
        assert f('announcement',verb+'медь щит.',False)=='Вы облизываете медный щит.'
    who='королева-консорт Тикут Ликотэстил'
    dodge='Вы attack the '+who+' but She отпрыгивает!'
    assert f('announcement',dodge,False)=='Вы атакуете супругу короля (Тикут Ликотэстил), но она отпрыгивает!'
    assert f('announcement','You attack the farmer but he dodges!',False)=='Вы атакуете фермера, но он уклоняется!'
    hit=('Вы колете '+who+' в верх тела сзади with your железное копьё, разрывая the мышца and '
         "разрывая the средний отдел позвоночника's нервная ткань through the x«-альпака шерстяной туника-»x!")
    value=f('announcement',hit,False)
    for word in ('железным копьём','верхнюю часть тела','сзади','мышцу','нервную ткань среднего отдела позвоночника',
                 'x«-тунику из шерсти альпаки-»x','Тикут Ликотэстил'):
        assert word in value,(word,value)
    assert not re.search('[a-zA-Z]',value.replace('x','')),value
    assert f('announcement','Вы промахиваетесь по королева-консорту Тикут Ликотэстил!',False)==\
        'Вы промахиваетесь по супруге короля (Тикут Ликотэстил)!'


def run_panel(lua,h,kind,raw,segments,width=53):
    body=''.join(s for s,c in segments)
    ink=b''.join(bytes([c])*len(enc(s)) for s,c in segments)
    start=0
    data=[]
    for line in wrap(body,width=width,break_long_words=False,break_on_hyphens=False):
        pos=body.index(line,start)
        start=pos+len(line)
        data.append((enc(line),ink[pos:start]))
    def panel(lines):
        return lua.table_from([lua.table_from({b'text':s,b'color':c}) for s,c in lines])
    actual=h[b'sheet_process'](enc(kind),enc(raw),panel(data),width)
    assert actual,(kind,body[:116])
    output=[(actual[i][b'text'],actual[i][b'color']) for i in range(1,len(actual)+1)]
    assert len(output)==len(data) and all(len(text)==len(c)<=width for text,c in output)
    assert colors(output)==colors(data),(colors(data),colors(output))
    assert not h[b'sheet_process'](enc(kind),enc(raw),panel(output),width)
    return ' '.join(dec(s) for s,c in output if s),b''.join(c for s,c in output)


def panels(lua,h,f):
    one='Его верх тела рассечены.'
    for src,want in [
        (one,'У него рассечена верхняя часть тела.'),
        ('Её низ тела рассечены.','У неё рассечена нижняя часть тела.'),
        ('Его левое плечо gone.','У него нет левого плеча.'),
        ('Her правая кисть is gone.','У неё нет правой кисти.'),
        ('Her левая лапа is gone.','У неё нет левой лапы.'),
        ('His правая передняя лапа is broken.','Его правая передняя лапа сломана.'),
        ('Her правая задняя копыто is broken.','Её правое заднее копыто сломано.'),
        ('His левая корни are broken.','Его левые корни сломаны.'),
        ('His левые ложные рёбра is mangled beyond recognition.','Его левые ложные рёбра изуродованы до неузнаваемости.'),
        ('Her правые истинные рёбра are broken.','Её правые истинные рёбра сломаны.'),
        ('Её печень сломана.','Её печень повреждена.'),
        ('His левое лёгкое is broken.','Его левое лёгкое повреждено.'),
        ('Его сердце сломано.','Его сердце повреждено.'),
        ('Её правый глаз сломан.','Её правый глаз повреждён.'),
        ('Her лёгкие are broken.','Её лёгкие повреждены.'),
        ('Его верх тела dripping '+BLOOD+'.','С верхней части тела капает кровь человека ('+OWNER+').'),
        ('Его левое лёгкое oozing '+BLOOD+'.','Из левого лёгкого сочится кровь человека ('+OWNER+').'),
        ('Его левое плечо gushing '+BLOOD+'.','Из левого плеча хлещет кровь человека ('+OWNER+').'),
    ]:
        out=f('wound_text',src)
        assert out==want,(src,out,want)
        assert f('wound_text',out)==out
    for src in ('У него нет левой кисти.','«His правая кисть is gone.»','His painting is gone.',
                'Его любимая книга gone.','Нор Волнистоковов','His кровь is gone.'):
        assert f('wound_text',src)==src,src
    segments=[(HURT+' ',6),('Очень длинная борода заплетена в косу. ',71),(LOST+' ',5),('Кожа цвета экрю.',71)]
    for width in (53,63,75):
        text,_=run_panel(lua,h,'unit_health','',segments,width)
        assert not re.search('[a-zA-Z]',text) and text.count(OWNER)==4 and text.lower().count('нет ')==2,text
        assert 'борода заплетена' in text and 'Кожа цвета экрю.' in text
    for person,word in [('He','Он доволен'),('She','Она довольна'),('It','Оно довольно')]:
        text,ink=run_panel(lua,h,'thought',MOOD_RAW.replace('He ',person+' '),[
            (person+' feels ',71),('satisfied',66),(' upon improving чтение намерений.',71)],53)
        assert text==MOOD_RU.replace('Он доволен',word),(text,word)
        assert ink.count(66)>=len(word.split()[1])
    assert f('skill_thought','She felt satisfied upon improving her Judging Intent.')=='Она была довольна ростом навыка «Проницательность».'
    assert f('skill_thought','He feels satisfied upon improving UnknownUserText.') is None


def displays(lua,h):
    """Render the reported rows, including the native hotkeys, edges and clipping."""
    lua.execute(enc("""
    dfhack={gui={matchFocusString=function(expected,actual) return expected==actual end}}
    dfhack.items={getDescription=function(item) return item.label end}
    """))
    def table(**kw):
        return lua.table_from({k.encode():v for k,v in kw.items()})
    for w,height in [(160,66),(192,67)]:
        grid=[bytearray(b' '*w) for _ in range(height)]
        def put(x,y,val):
            grid[y][x:x+len(val)]=val
            assert len(grid[y])==w
        def text(x,y,n):
            return bytes(grid[y][x:x+n])
        def paint(x,y,old,new):
            assert text(x,y,len(old))==old
            put(x,y,new.ljust(len(old)))
        menu=['Разговор — Чистильщик рыбы','Разговор — Фермер','Осмотреть Чистильщик рыбы',
              'Осмотреть Фермер','Get ил (Восток)','Get '+BLOOD+' (Восток)','Развести костёр (Восток)',
              'Атаковать the upturned-нос чистильщик рыбы (Восток)','Бой the upturned-нос чистильщик рыбы (Восток)',
              'Атаковать the tangled-зубы фермер (Восток)','Бой the tangled-зубы фермер (Восток)']
        x=w//2-34
        head=height-8-3*len(menu)
        put(x,head,enc('Что вы хотите сделать?'))
        for i,s in enumerate(menu,1):
            put(x+6,head+3*i,enc(chr(i+96)+' '+s))
            put(x+64,head+3*i,b'|')
        # A nonzero scroll position also exercises the zero-based DF vector.
        options=lua.table_from([table(depth=0) for _ in range(len(menu)+1)])
        a=table(open=True,context=7,option=options,scroll_position=1)
        attack=table(open=True,mode=3)
        mi=table(adventure=table(option_list=a,attack=attack),view_sheets=table(open=False),help=table(open=True))
        before=[bytes(grid_row)for grid_row in grid]
        h[b'inventory_ground'](mi,b'dungeonmode/OptionList',w,height,text,paint)
        assert before==grid
        mi[b'help'][b'open']=False
        h[b'inventory_ground'](mi,b'dungeonmode/OptionList',w,height,text,paint)
        for i,s in enumerate(menu,1):
            line=dec(text(x+8,head+3*i,55)).strip()
            assert not re.search('[a-zA-Z]',line) and line,(line,s)
            assert text(x+6,head+3*i,2)==enc(chr(i+96)+' ') and text(x+64,head+3*i,1)==b'|'
            if i>=8:
                assert ('Атаковать' if i%2==0 else 'Выбрать приём') in line and line.endswith('(Восток)'),line
        grid=[bytearray(b' '*w) for _ in range(height)]
        xx=w//2-49
        for mode,body,want in ((3,'верх тела','верхняя часть тела'),(3,'левая передняя копыто','левое переднее копыто'),
                               (3,'правая когтистая лапа','правая когтистая лапа'),(4,'бьёте/левая кисть','Удар левой рукой')):
            attack[b'mode']=mode
            y=height-8
            put(xx+3,y,enc('a '+body.ljust(37,'·')+'Нормальный удар, квадрат').ljust(90)+b'+')
            h[b'aim_draw'](mi,b'dungeonmode/Attack',w,height,text,paint)
            line=dec(text(xx+3,y,91))
            assert line.startswith('a '+want),line
            assert 'Обычная сложность · прямой удар' in line and line.endswith('+') and 'квадрат' not in line,line
        # A clipped row at a nonzero scroll offset must use its own weapon.
        wrong=table(attack_item=table(label=enc('железо боевой топор')))
        right=table(attack_item=table(label=enc('железо короткий меч')))
        attack[b'custom_combat']=table(aim_mod=lua.table_from([wrong,right,wrong]))
        attack[b'scroll_position_aim_attack']=1
        row='b шлёпаете/плоская сторона/железо коро··Нормальный удар, квадрат'
        put(xx+3,y,enc(row).ljust(90)+b'-')
        h[b'aim_draw'](mi,b'dungeonmode/Attack',w,height,text,paint)
        line=dec(text(xx+3,y,91))
        assert line.startswith('b Удар плашмя железным коротким мечом···') and line.endswith('-'),line


def item_people(lua,h):
    """Keep the original captions, owners, nicknames and fortress links separate."""
    lua.execute(enc("""
    df={profession={[1]='WOODWORKER',[2]='METALCRAFTER'}}
    dfhack.items={getOwner=function(o) return o.owner end,
                  getHolderUnit=function(o) return o.carrier end}
    dfhack.units={getProfessionName=function(p) return p.job end}
    """))
    def table(**kw):
        return lua.table_from({k.encode():v for k,v in kw.items()})
    def person(n=0,job='',custom=''):
        return table(profession=n,job=enc(job),custom_profession=enc(custom))
    for w,height in [(160,66),(192,67)]:
        for owner,carrier,who,other,expect_owner,expect_carrier in [
                ('Ниш Асдугузол, Мастер По...','Вуток Рунгаконул, Чеканщи',
                 person(1),person(2),'Ниш Асдугузол','Несёт Вуток Рунгаконул, чеканщик'),
                ('Эрал Абоддумат, Мечник','Локум Нирмексодел, булаво...',
                 person(),person(),'Эрал Абоддумат, мечник','Несёт Локум Нирмексодел, булавоносец'),
                ('Мой герой, Мечник','Староста, Мой Титул',
                 person(custom='Мечник'),person(custom='Мой Титул'),
                 'Мой герой, Мечник','Несёт Староста, Мой Титул'),
                ('Асоб Амнектоб, Рыбак','Кол Лертетакрул, Земледел',
                 None,None,'Асоб Амнектоб, Рыбак','У кого — Кол Лертетакрул, Земледел')]:
            grid=[bytearray(b' '*w) for _ in range(height)]
            x=w-91
            def put(y,value,offset=0):
                data=enc(value)
                grid[y][x+offset:x+offset+len(data)]=data
            def text(col,y,n):return bytes(grid[y][col:col+n])
            def paint(col,y,old,new):
                assert col==x and y in (6,20) and text(col,y,len(old))==old
                assert len(new)<=40
                grid[y][x:x+max(len(old),len(new))]=new.ljust(len(old))
            put(6,'Владелец: '+owner)
            put(20,'У кого — '+carrier)
            put(20,'Смотреть',41)
            put(23,'Вместилище — рюкзак из кожи гуся')
            h[b'item_people'](table(owner=who,carrier=other),w,height,text,paint)
            assert dec(text(x,6,40)).rstrip()=='Владелец: '+expect_owner,dec(text(x,6,40))
            assert dec(text(x,20,40)).rstrip()==expect_carrier,dec(text(x,20,40))
            assert dec(text(x+41,20,8))=='Смотреть'
            assert dec(text(x,23,40)).rstrip()=='Вместилище — рюкзак из кожи гуся'


def inventory_edges(lua,h):
    """Native material substitution can move only one row left by 1-2 cells."""
    make=lua.execute(enc("""
    local item,box
    df={item={find=function() return item end},item_type={[1]='BACKPACK',[2]='FLASK',[3]='COIN',[4]='LIQUID_MISC'}}
    dfhack.items={getDescription=function(o) return o.label end,
        getContainer=function(o) return box end, getContainedItems=function() return {} end}
    local function obj(s,k)
        return {label=s,getType=function() return k end,getSubtype=function() return -1 end}
    end
    return function(s,kind,parent)
        item=obj(s,kind)
        box=parent and obj(parent,2)
        return {open=true,viewing_itid={[0]=2,1},description_width=0,scroll_position_item_contents=0}
    end
    """))
    count=0
    for w,height in [(160,66),(192,67)]:
        for raw,kind,native,ru,parent in [
            ('вомбат кожаный рюкзак',1,'рюкзак из кожи вомбата','рюкзак из кожи вомбата',None),
            ('скунс кожаный бурдюк',2,'бурдюк из кожи скунса','бурдюк из кожи скунса',None),
            ('Кирарлимул 30 серебро монета',3,'Кирарлимул 30 серебряная монета','серебряная монета (Кирарлимул, 30)',None),
            ('water [3]',4,'вода [3]','вода [3]','скунс кожаный бурдюк'),
        ]:
            for shift in range(3):
                x=w-91
                grid=[bytearray(b' '*w) for _ in range(height)]
                def text(col,y,n):return bytes(grid[y][col:col+n])
                def put(col,y,value):grid[y][col:col+len(value)]=value
                def paint(col,y,old,new,*_):
                    assert y in (5,6,20) and x-2<=col and col+max(len(old),len(new))<=x+63
                    assert text(col,y,len(old))==old
                    put(col,y,new.ljust(len(old)))
                y=6 if parent else 5
                put(x-shift,y,enc(native))
                put(x-3,y,b'!')
                put(x+40,y,b'|')
                if not shift:
                    put(x-1,y,b'#')
                if parent:
                    put(x-shift,20,enc('In бурдюк из кожи скунса'))
                    put(x-3,20,b'!')
                put(x-2,23,b'Incredible')
                sheet=make(enc(raw),kind,enc(parent) if parent else None)
                for _ in range(2):
                    h[b'inventory_sheet'](sheet,w,height,text,paint,None)
                    assert dec(text(x-2,y,42)).rstrip()==('  ' if shift else ' #')+ru,(w,shift,dec(text(x-2,y,42)))
                    assert text(x-3,y,1)==b'!' and text(x+40,y,1)==b'|'
                    if parent:
                        assert dec(text(x-3,20,62)).rstrip()=='!  Вместилище — бурдюк из кожи скунса'
                    assert text(x-2,23,10)==b'Incredible'
                count+=1
    print('Inventory sheet alignment cases',count)


if __name__=='__main__':
    lua,g,h,f=initial()
    parts=vocabulary(g)
    options=actions(f)
    fluid(f)
    attacks(f)
    messages(f)
    panels(lua,h,f)
    displays(lua,h)
    item_people(lua,h)
    inventory_edges(lua,h)
    print('Adventure: %s body pairs, %s option labels, spatter sources, wounds, colours and thoughts OK'%(parts,options))
