"""Exercise the same linked heading, card and list column as the Legends viewer."""
from common import enc, dec
from test_grammar import lua_init


def check():
    lua,_,g,h=lua_init()
    # Row zero points to artifact 2. A new page has no previous history index.
    run=lua.eval(enc("""function(show,clear,kind,raw,desc,sub,text,link,nickname,rows)
        local function vec(t)
            local a={}
            for i,v in ipairs(t) do a[i-1]=v end
            return setmetatable(a,{__len=function() return #t end})
        end
        local item={getType=function()return 80 end,getSubtype=function()return sub and 5 or -1 end,improvements={}}
        local record={id=2,item=item,name={nickname=nickname}}
        local records=vec({{id=0},{id=1},record})
        local materials,shapes,types={},{},{}
        for i,v in ipairs(rows) do
            types[i]=v[1]
            local m={getToken=function()return v[2] end,toString=function()return v[3] end,
                     material={flags={IS_METAL=v[7]}}}
            if v[4] then m.creature={name=vec({v[4]})} end
            materials[i]=m
            if v[6] then shapes[#shapes+1]={id=v[6]} end
            item.improvements[i]={getType=function()return i end,mat_type=0,mat_index=i,
                                 quality=v[5],shape=v[6] and #shapes-1 or -1,cover_flags={glazed=false}}
        end
        df={global={world={history={events=vec({}),figures=vec({})},artifacts={all=records},
                raws={descriptors={shapes=vec(shapes)}}}},improvement_type=types,
            item_type={[80]=kind}, artifact_record={find=function() return nil end}}
        dfhack={matinfo={decode=function(t,i) return materials[i] end},
                items={getDescription=function(obj)assert(obj==item)return raw end,
                       getSubtypeDef=function(t,id) if t==80 and id==5 then return {name=sub} end end}}
        local function word(s,k,nl)
            return {str=s,link_index=k or -1,flags={NEW_LINE=nl}}
        end
        local box={word={word('Отзвук',0),word('— легендарное изделие: '..desc..'.'),word('',-1,true),
                         word('Это '..desc..'.'..text),word('',-1,true),word('Хроника.'),word('',-1,true)},
                   link=vec({{id=link,type=2}})}
        local page={mode=3,index=0,header='Гомар, "Отзвук", '..desc,text_box=box}
        local scr={active_page_index=0,page=vec({page}),artifacts=vec({2})}
        clear()
        show(scr)
        show(scr)
        assert(box.word[1].str=='Отзвук' and box.word[1].link_index==0 and box.link[0].id==link)
        assert(box.word[6].str=='Хроника.' and #box.word==7)
        return page.header,box.word[2].str,box.word[4].str
    end"""))

    def card(kind,raw,desc=None,sub=None,text='',link=2,nickname='',rows=()):
        records=lua.table_from([[enc(v) if isinstance(v,str) else v for v in row] for row in rows],recursive=True)
        return tuple(map(dec,run(h[b'legends'],h[b'legends_clear'],enc(kind),enc(raw),enc(desc or raw),
                                 enc(sub) if sub else None,enc(text),link,enc(nickname),records)))

    def item(kind,raw,shown,expected,sub=None,short=None):
        actual=card(kind,raw,shown,sub)
        assert actual==('Гомар, «Отзвук», '+expected,'— легендарное изделие: '+expected+'.','Это '+expected+'.'),actual
        definition=lua.table_from({b'name':enc(sub)}) if sub else None
        name=h[b'legend_item_text'](enc(raw),enc(kind),definition)
        short=short or expected
        assert name and dec(name)==short[:1].upper()+short[1:],(raw,name and dec(name))

    item('INSTRUMENT','медь спосп','медь спосп','медный инструмент «спосп»','спосп')
    assert card('INSTRUMENT','медь спосп',sub='спосп',link=0)[2]=='Это медь спосп.'
    assert card('INSTRUMENT','медь спосп',sub='окунг')[2]=='Это медь спосп.'
    assert card('INSTRUMENT','медь спосп',sub='спосп',nickname='Вещь игрока')[2]=='Это медь спосп.'
    assert card('INSTRUMENT','медь спосп','Мой спосп','спосп')[2]=='Это Мой спосп.'
    assert card('WEAPON','медь спосп',sub='спосп')[2]=='Это медь спосп.'
    item('TOTEM','человек череп тотем','череп человека тотем','тотем из человеческого черепа')
    item('TOTEM','дварф череп тотем','череп дварфа тотем','тотем из черепа дварфа')
    item('HELM','дварф костяной шлем','костяной шлем дварфа','шлем из кости дварфа')
    item('HELM','эльф костяной шлем','костяной шлем эльфа','шлем из кости эльфа')
    item('HELM','хлопок шапка','шапка из хлопка','шапка из хлопка')
    item('BOX','лазурит кофр','лазурит кофр','кофр из лазурита')
    item('BOX','лазурит кофр','лазуритовый кофр','кофр из лазурита')
    assert card('BOX','лазурит кофр','малахитовый кофр')[2]=='Это малахитовый кофр.'
    assert card('BOX','лазурит кофр','лазуритовый кофр',nickname='Реликвия')[2]=='Это лазуритовый кофр.'
    assert card('BOX','лазурит кофр','лазуритовый кофр',link=0)[2]=='Это лазуритовый кофр.'
    item('GEM','превосходного качества ил','превосходного качества ил',
         'крупный самоцвет превосходного качества из ила',short='крупный самоцвет из ила')
    item('GEM','превосходного качества чёрный циркон','превосходного качества чёрный циркон',
         'крупный чёрный циркон превосходного качества',short='крупный чёрный циркон')
    assert card('BOX','Мой кофр')[2]=='Это Мой кофр.'
    assert card('TOTEM','ключ череп тотем','Именной тотем')[2]=='Это Именной тотем.'
    for kind,raw,short in [
            ('FIGURINE','коричневый циркон статуэтка of a lystrosaurus','Статуэтка из коричневого циркона'),
            ('FIGURINE','перистый агат статуэтка of a tyrannosaurus','Статуэтка из перистого агата'),
            ('SHIELD','дубовый щит','Дубовый щит')]:
        value=h[b'legend_item_text'](enc(raw),enc(kind))
        assert value and dec(value)==short,(raw,value and dec(value))
    item('SHOES','верёвочный тростник носок','носок верёвочного тростника','носок из верёвочного тростника')

    def detail(text,rows):
        body=card('WEAPON','серебро копьё','серебряное копьё',text=' '+text,rows=rows)[2]
        assert body.startswith('Это серебряное копьё. '),body
        return body.removeprefix('Это серебряное копьё. ')

    # Native phrases may move the last material onto the first decoration.
    # Each improvement retains its own reference to the actual material.
    goat=('COVERED','CREATURE_MAT:MOUNTAIN_GOAT:HORN','горный козёл рог','горный козёл',5,None)
    ox=('BANDS','CREATURE_MAT:MUSK_OX:HOOF','овцебык копыто','овцебык',5,None)
    mixed='Украшение сделано из копыта рога горного козла and обвит полосами овцебык.'
    result=detail(mixed,[goat,ox])
    assert result=='Украшение из рога горного козла. По краю идут полосы из копыта овцебыка.',result
    assert detail(result,[ox,goat])==result
    # Incomplete and unavailable records should preserve the earlier rendering.
    assert detail(mixed,[goat])==detail(mixed,[])
    assert detail('Надпись «Копыто».',[goat])=='Надпись «Копыто».'
    copper=('COVERED','INORGANIC:COPPER','медь',None,5,None,True)
    opal=('BANDS','INORGANIC:OPAL_BANDFIRE','полосатый опал',None,0,'OVAL_CABOCHON')
    stone=('COVERED','INORGANIC:BOXITE','боксит',None,5,'RECTANGULAR_CABOCHON')
    shell=('COVERED','CREATURE_MAT:SNAIL:SHELL','улитка панцирь','улитка',5,None)
    assert detail('Предмет обвит полосками из овальных кабошон из полосатого опала.',[opal])==(
        'По краю — овальные кабошоны из полосатого опала.')
    result=detail('Материал инкрустации — прямоугольные бокситовые кабошоны and украшен панцирь улитки.',[shell,stone])
    assert result=='Инкрустация — прямоугольные бокситовые кабошоны. Украшение из панциря улитки.',result
    silt=('COVERED','INORGANIC:SILT','ил',None,0,None)
    assert detail('Материал инкрустации — ил.',[silt])=='Инкрустация — ил.'
    result=detail('Материал инкрустации — прямоугольные бокситовые кабошоны. Украшение сделано из панциря улитки. '
                  'Предмет обвивают овцебык. Мехи сделаны из кожи кабана.',[shell,ox,stone])
    assert result==('Инкрустация — прямоугольные бокситовые кабошоны. Украшение из панциря улитки. '
                    'По краю идут полосы из копыта овцебыка. Мехи сделаны из кожи кабана.'),result
    result=detail('Заклёпки из медь и украшена улитка панцирь.',[shell,copper])
    assert result=='Заклёпки из меди. Украшение из панциря улитки.',result
    quartz=('RINGS_HANGING','INORGANIC:ROCK CRYSTAL','горный хрусталь',None,5,None)
    blue=('SPIKES','INORGANIC:BLUE GARNET','синий гранат',None,2,None)
    yellow=('SPIKES','INORGANIC:YELLOW SAND','жёлтый песок',None,1,None)
    result=detail('С предмета свисают кольца из горного хрустали. На нём шипы из замечательнога качества синий гранат и хорошега качества жёлтый песок.',
                  [blue,quartz,yellow])
    assert result==('Подвесные кольца из горного хрусталя. Предмет усажен шипами из синего граната замечательного качества '
                    'и жёлтого песка хорошего качества.'),result
    assert detail('Заклёпки из меди.',[copper])=='Заклёпки из меди.'
    assert detail('Предмет обвит полосками из стекла.',[(*opal[:-1],'UNSEEN_CUT')])=='Предмет обвит полосками из стекла.'
    assert detail('Предмет обвит полосками из стекла.',[(*opal[:-2],9,opal[-1])])=='Предмет обвит полосками из стекла.'
    ivory=('ART_IMAGE','CREATURE_MAT:TROLL:IVORY','тролль слоновая кость','тролль',5,None)
    shell_view=('ART_IMAGE',*shell[1:])
    result=detail('На предмете — изображение из тролли слоновая кость. На нём two гоблины. '
                  'На предмете — изображение из панцири улитки. На нём четырёхконечный звезда.',[shell_view,ivory])
    assert result==('На предмете — изображение из бивня тролля. На нём 2 гоблина. '
                    'На предмете — изображение из панциря улитки. На нём четырёхконечная звезда.'),result
    for old,new in [('тонкий кресты','тонкие кресты'),('толстый полумесяцы','толстые полумесяцы'),
                    ('тетраэдрический тетраэдр','тетраэдр')]:
        image='На предмете — изображение из габбра. На нём '
        gabbro=('ART_IMAGE','INORGANIC:GABBRO','габбро',None,5,None)
        assert detail(image+old+'.',[gabbro])==image.replace('габбра','габбро')+new+'.'
    assert detail('Надпись «На нём тонкий кресты».',[ivory])=='Надпись «На нём тонкий кресты».'
    listing=lua.eval(enc("""function(show,clear,old,raw,margin,below,nickname)
        local function vec(row)
            return setmetatable({[0]=row},{__len=function() return 1 end})
        end
        local scr={active_page_index=0,artifacts=vec(0),artifacts_filtered=vec(0),
                   page=vec({index=-1,mode=3,scroll_position_list=0})}
        local item={getType=function()return 4 end}
        local rec={item=item,id=0,name={nickname=nickname}}
        df={global={world={artifacts={all=vec(rec)}}},item_type={[4]='WEAPON'}}
        local rows={[13]=old..string.rep(' ',23-#old)..margin,[14]=below..string.rep(' ',25-#below)}
        local function text(x,y,n)
            return (rows[y] or string.rep(' ',25)):sub(x-134,x+n-135)
        end
        local function draw(p,x,y,s)
            assert((y==13 or y==14) and x>=135 and x+#s<=160)
            local j=x-135
            rows[y]=rows[y]:sub(1,j)..s..rows[y]:sub(j+#s+1)
        end
        dfhack={items={getDescription=function()return raw end},
                screen={readTile=function()return {}end,paintString=draw}}
        clear()
        show(scr,160,66,text,function(x,y,prev,s)
            draw({},x,y,s..string.rep(' ',math.max(0,#prev-#s)))
        end)
        return rows[13],rows[14]
    end"""))
    def row(old='  Бронзовый короткий ме',raw='бронза короткий меч',margin='ч ',below='',nickname=''):
        values=map(enc,(old,raw,margin,below,nickname))
        return tuple(dec(s).rstrip() for s in listing(h[b'legend_list'],h[b'legends_clear'],*values))
    assert row()==('  Бронзовый','  короткий меч'),row()
    assert row(margin='|>')[0].endswith('|>')
    assert row(below='  а')[1]=='  а'
    assert row(nickname='Личное')[0]=='  Бронзовый короткий меч'
    print('Legends artifact labels, protected captions and links OK')


if __name__=='__main__':
    check()
