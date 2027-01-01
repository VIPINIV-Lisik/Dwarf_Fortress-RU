-- The stockpile picker owns temporary copies of its display and search labels.
-- Never change its pointer to a flag, its option order or any stockpile setting.
return function(G)
local sublabels={
    ['Dyed']='Окрашенные',['Неокрашено']='Неокрашенные',
    ['Промышленный']='Ценные породы',['Встав.']='Пасты и пульпа',
    ['Слитки: метал']='Металлические слитки',['Граненное стекло']='Гранёное стекло',
    ['Ограненный камень']='Огранённые камни',['Компоненты ловушки']='Детали ловушек',
    ['Сыр (животный)']='Сыр из молока',['Сырая рыба']='Неразделанная рыба',['Рыба']='Разделанная рыба',
    ['Сырой рыба']='Неразделанная рыба',['Drink (animal)']='Прочие напитки',
    ['Базовое качество']='Качество основы',['Общее качество']='Общее качество',
    ['Прессованные материалы']='Прессованные продукты',['Мясо']='Мясо и субпродукты',
    ['Типы предметов']='Виды предметов',['Семена']='Семена',
    ['Тело']='Одежда и броня для тела',['Голова']='Головные уборы и шлемы',
    ['Ступни']='Обувь и носки',['Руки']='Перчатки, варежки и рукавицы',
    ['Ноги']='Штаны, юбки и поножи',['Щит']='Щиты и баклеры',
}
-- A stop's cargo picker leaves 21 cells for the main category.
local mainlabels={
    ['Компоненты оружия/лов...']='Оружие, части ловушек',
    ['Мебель/осадные боепри...']='Мебель, осад. снаряды',
    ['Лист бумаги']='Бумага и пергамент',['Броня']='Одежда, броня и щиты',
    ['Ткань']='Нити, пряжа и ткани',['Слитки/блоки']='Слитки, бруски, блоки',
}
local stocknames={
    ROCK='Камешки',PANTS='Штаны, юбки и поножи',ARMOR='Одежда и доспехи',HELM='Головные уборы и шлемы',
    GLOVES='Перчатки и рукавицы',SHOES='Обувь и носки',BAR='Слитки и бруски',
    TRAPCOMP='Детали ловушек',SKIN_TANNED='Выделанные шкуры',ARMORSTAND='Доспешные стойки',
    GLOB='Жиры и пасты',TOOL='Инструменты',BOOK='Книги',ORTHOPEDIC_CAST='Гипсовые повязки',
    SHEET='Бумага и пергамент',ANIMALTRAP='Ловушки для зверей',INSTRUMENT='Музыкальные инструменты',
    BALLISTAARROWHEAD='Наконечники для баллисты',VERMIN='Мелкие животные',PET='Ручные зверьки',
    ROUGH='Самоцветы без огранки',THREAD='Нити и пряжа',PLANT='Растения',QUERN='Ручные жернова',
    FISH='Разделанная рыба',FISH_RAW='Неразделанная рыба',TRACTION_BENCH='Вытяжные столы',PIPE_SECTION='Секции труб',
    CORPSE='Трупы',CHAIR='Кресла и троны',TOTEM='Тотемы',CORPSEPIECE='Части тел',
    SHIELD='Щиты и баклеры',WEAPONRACK='Оружейные стойки',SLAB='Каменные плиты',
    FOOD='Готовые блюда',POWDER_MISC='Порошки',CHAIN='Цепи и верёвки',DRINK='Напитки',LIQUID_MISC='Жидкости',
}
local choices={
    ['Bags']='Мешки',['Bins']='Ящики',['Egg']='Яйца',['Large gems']='Крупные самоцветы',['Toys']='Игрушки',
    ['Амулетs']='Амулеты',['Бочкаs']='Бочки',['Браслетs']='Браслеты',['Ведроs']='Вёдра',
    ['Гробs']='Гробы',['Дверьs']='Двери',['Деталь ловушкиs']='Детали ловушек',
    ['Доспешная стойкаs']='Стойки для доспехов',['Дублёная шкураs']='Выделанные шкуры',
    ['Жерновs']='Жернова',['Инструментs']='Инструменты',['Клеткаs']='Клетки',
    ['Колчанs']='Колчаны',['Кольцоs']='Кольца',['Коронаs']='Короны',['Костыльes']='Костыли',
    ['Кроватьs']='Кровати',['Кубокs']='Кубки',['Ловушка для зверейs']='Ловушки для зверей',
    ['Люкs']='Люки',['Монетаs']='Монеты',['Музыкальный инструментs']='Музыкальные инструменты',
    ['Наковальняs']='Наковальни',['Наконечник стрелы баллистыs']='Наконечники для баллисты',
    ['Небольшое животноеs']='Мелкие животные',['Небольшое ручное животноеs']='Ручные зверьки',
    ['Окноs']='Окна',['Оружейная стойкаs']='Оружейные стойки',['Оружиеs']='Оружие',
    ['Питьёs']='Напитки',['Плитаs']='Каменные плиты',['Приготовленное блюдоs']='Готовые блюда',
    ['Растениеs']='Растения',['Решёткаs']='Решётки',['Ручной жёрновs']='Ручные жернова',
    ['Рюкзакs']='Рюкзаки',['Серьгаs']='Серьги',['Скипетрs']='Скипетры',
    ['Статуэткаs']='Статуэтки',['Статуяs']='Статуи',['Столs']='Столы',
    ['Сундукs']='Сундуки',['Тотемs']='Тотемы',['Тракционный столes']='Вытяжные столы',
    ['Вытяжной столes']='Вытяжные столы',['Вытяжной столы']='Вытяжные столы',
    ['Тронs']='Стулья и троны',['Флягаs']='Фляги',['Цепьs']='Цепи и верёвки',['Шинаs']='Шины',
    ['Шкафs']='Шкафы',['Шлюзs']='Шлюзы',['Щитs/bucklers']='Щиты и баклеры',
    ['Жидкий']='Жидкости',['Гнилая сырая шкура']='Гнилые шкуры',['Свежая сырая шкура']='Свежие шкуры',
    ['Рыба']=stocknames.FISH,['Сырой рыба']=stocknames.FISH_RAW,['Мешки песка']='Мешки с песком',
    ['Брюки']=stocknames.PANTS,['Броня']=stocknames.ARMOR,['Головной убор']=stocknames.HELM,
    ['Перчатки']=sublabels['Руки'],['Обувь']=stocknames.SHOES,['Слитки']=stocknames.BAR,
    ['Лист бумаги']='Бумага и пергамент',['Кодексы']='Книги',['Порошок']='Порошки',
    ['Большие горшки/склад еды']='Большие горшки и ёмкости для еды',['Жир']='Жиры и пасты',
    ['Труба']='Секции труб',['Нить']='Нити и пряжа',
}
local gemstones={
    ['Белые халцедоны']='Белый халцедон',['Дымчатые кварцы']='Дымчатый кварц',
    ['Звёздчатые рубины']='Звёздчатый рубин',['Молочные кварцы']='Молочный кварц',
    ['Рубины']='Рубин',['Розовые кварцы']='Розовый кварц',['Сардониксы']='Сардоникс',
    ['Серые халцедоны']='Серый халцедон',['Топазы']='Топаз',['Ониксы']='Оникс',
    ['Clear glass']='Прозрачное стекло',['Crystal glass']='Хрусталь',['Green glass']='Зелёное стекло',
}
local plant={['верёвочный тростник']='верёвочного тростника',['джут']='джута',['кенаф']='кенафа',
    ['конопля']='конопли',['лён']='льна',['рами']='рами',['свинохвост']='свинохвоста',
    ['хлопок']='хлопка',['папирус']='папируса'}
local genitives={['длань страдания']='длани страдания',['создание сумерек']='создания сумерек',
    ['забытый зверь']='забытого зверя',['оборотень']='оборотня',
    ['страж ночи']='стража ночи',['луговая собачка']='луговой собачки'}
local function gen(raw)
    local word=G.uncap(raw)
    local current=genitives[word]
    if current then return current end
    local form=word:match('^(.-)%-оборотень$')
    if form then current=gen(form)..'-оборотня'
    elseif G.cases[word] then current=G.cases[word][2]
    else current=G.gen(word) end
    genitives[word]=current
    return current
end
local offal={
    ['печень']='печень',['глаз']='глаз',['желудок']='желудок',['кишки']='кишки',
    ['лёгкое']='лёгкое',['мозг']='мозг',['селезёнка']='селезёнка',['сердце']='сердце',
    ['почка']='почка',['мясо']='мясо',['рубец']='рубец',['жир']='жир',['сало']='сало',
    ['жирок']='жир',['экстракт']='экстракт',
}
local prepared={
    ['печень']='обработанная печень',['глаз']='обработанный глаз',['желудок']='очищенный желудок',
    ['кишки']='очищенные кишки',['лёгкое']='обработанное лёгкое',['мозг']='обработанный мозг',
    ['селезёнка']='обработанная селезёнка',['сердце']='обработанное сердце',['почка']='обработанная почка',
}
local standalone={['Рубленый печень']='Рубленая печень',['Рубленая печень']='Рубленая печень'}
for part,form in pairs(prepared) do
    local word=G.cap(form)
    standalone['Приготовленный '..part]=word
    standalone[word]=word
end
local function food(kind,s)
    if kind=='FoodEgg' then
        local animal=s:match('^(.+) egg$') or s:match('^(.+) яйцо$')
        if animal then return 'Яйца '..gen(animal) end
    elseif kind=='FoodUnpreparedFish' then
        -- Preserve the native male/female glyph. The category gives the status.
        return G.cap((s:gsub('^Сырой сырой ',''):gsub('^Сырой ','')))
    elseif kind=='FoodMeat' or kind=='FoodFat' or kind=='FoodExtractAnimal' then
        -- Some entries carry only a preparation and body part. Do not
        -- interpret the adjective as the name of the source animal.
        if standalone[s] then return standalone[s] end
        local source=s:match('^(.-) сладкое мясо$') or s:match('^(.-) поджелудочная железа$')
        if source then return 'Поджелудочная железа '..gen(source) end
        local prep,name,part=s:match('^(Приготовленный) (.+) ([^ ]+)$')
        if not name then prep,name,part=s:match('^(Рубленый) (.+) ([^ ]+)$') end
        if not name then name,part=s:match('^(.+) ([^ ]+)$') end
        if name and offal[part] then
            local base=offal[part]
            if prep=='Рубленый' and part=='печень' then base='рубленая печень'
            elseif prep and prepared[part] then base=prepared[part] end
            return G.cap(base)..' '..gen(name)
        end
    elseif kind=='FoodMiscLiquid' and s=='Lye' then return 'Щёлок' end
end
-- A stolen provision can also appear by itself on a Legends page.
function G.stock_meat(s)
    local name=food('FoodMeat',G.cap(s))
    if name then return G.uncap(name) end
end
local qualities={
    ['Простой']='Обычное',['Хорошего качества']='Хорошее',['Замечательного качества']='Отличное',
    ['Превосходного качества']='Превосходное',['Необыкновенный']='Исключительное',
}
local wear={AmmoType=true,ArmorBody=true,ArmorHead=true,ArmorFeet=true,ArmorHands=true,ArmorLegs=true,
    ArmorShield=true,WeaponsType=true,WeaponsTrapcomp=true}
local function plural(s)
    local first,rest=s:match('^([^ ]+) (.+)$')
    if first and (first:find('ый$') or first:find('ий$') or first:find('ой$')) then
        return G.cap(G.agree(G.uncap(first),4))..' '..G.uncap(plural(rest))
    end
    return s
end
local function textile(kind,s)
    if kind=='ThreadSilk' or kind=='ClothSilk' then
        local thread=kind=='ThreadSilk'
        local source=s:match('^(.-) шёлковый [^ ]+$')
        if source then return (thread and 'Шёлк ' or 'Ткань из шёлка ')..gen(source) end
        local material=s:match('^(.-) [^ ]+$')
        if material then
            if material:find(' ткань$') then
                return thread and material:gsub(' ткань$',' нить') or material
            end
            if material=='Звучные нити' then return thread and material or 'Ткань из звучных нитей' end
            if material=='Сверкающие искры' then return thread and material or 'Ткань из сверкающих искр' end
        end
    elseif kind=='ThreadPlant' or kind=='ClothPlant' then
        local p=s:match('^(.-) нить$') or s:match('^(.-) ткань$')
        if p then return (kind=='ThreadPlant' and 'Нить из ' or 'Ткань из ')..(plant[G.uncap(p)] or gen(p)) end
    elseif kind=='ThreadYarn' or kind=='ClothYarn' then
        local p=s:match('^(.-) шерстяной [^ ]+$') or s:match('^(.-) мех [^ ]+$')
        if p then return (kind=='ThreadYarn' and 'Пряжа из шерсти ' or 'Ткань из шерсти ')..gen(p) end
    elseif kind=='ThreadMetal' then return (s:gsub('Адамантин нити','Адамантиновые нити'))
    elseif kind=='ClothMetal' then return (s:gsub('Адамантин ткань','Адамантиновая ткань')) end
end
local function label(kind,s)
    if kind=='GoodsType' or kind=='RefuseItems' or kind=='FurnitureType' then return choices[s]
    elseif kind=='RoughGem' or kind=='CutGem' or kind=='RoughGlass' or kind=='CutGlass' then
        return gemstones[s] or (s:gsub('s$',''))
    elseif kind=='SheetPaper' or kind=='SheetParchment' then
        if s=='Пергамент лист бумаги' then return 'Пергамент' end
        local animal=s:match('^(.-) пергаментный лист бумаги$')
        if animal then return 'Пергамент из кожи '..gen(animal) end
        local p=s:match('^(.-) лист бумаги$')
        if p then return 'Бумага из '..(plant[G.uncap(p)] or gen(p)) end
    elseif kind=='LeatherType' then
        local p=s:match('^(.-) кожаный$')
        if p then return 'Кожа '..gen(p) end
    elseif kind=='BarsOther' and s=='Ясень' then return 'Зола'
    elseif kind:find('^Food') then return food(kind,s)
    elseif kind:find('Quality$') then return qualities[s]
    elseif kind:find('^Cloth') or kind:find('^Thread') then return textile(kind,s)
    elseif wear[kind] then return plural(s)
    elseif s=='Зеленое стекло' then return 'Зелёное стекло' end
end
local shorten={
    {'Обработанн[аыо][яйе] ','Обраб. '},{'Очищенны[йе] ','Очищ. '},
    {'Поджелудочная железа ','Поджелудочная '},{'Рубленая ','Рубл. '},
    {'Пергамент из кожи ','Пергамент из '},{'гигантского ','гиг. '},{'гигантской ','гиг. '},
    {'человека%-','чел.-'},{'коричневого ','коричн. '},{'Ткань из шёлка ','Шёлк. ткань '},
    {'пещерного ','пещ. '},{'пещерной ','пещ. '},{'селезёнка ','селез. '},
}
local function short(s)
    if #s<=44 then return s end
    for _,pair in ipairs(shorten) do
        s=s:gsub(pair[1],pair[2])
        if #s<=44 then break end
    end
    return s
end
local cached
local function stockpile(ui)
    if not ui.open then cached=nil return end
    local items=ui.spec_item
    local n=ui.cur_spec_item_sz
    if n<1 or n>#items then cached=nil return end
    local kind=df.stockpile_list[ui.cur_sub_mode]
    if not kind or not items[0] then cached=nil return end
    if cached and cached.n==n and cached.kind==kind and cached.first==items[0].name and cached.last==items[n-1].name
        and cached.sample==items[cached.idx].name then return end
    local changed
    for i=0,n-1 do
        local it=items[i]
        if it then
            local raw=it.name
            local ru=label(kind,raw)
            if ru and ru~=raw and ru~='' and not ru:find('[a-zA-Z]') then
                it.name=short(ru)
                it.simple_name=G.lower(ru):gsub('ё','е')
                changed=changed or i
            end
        end
    end
    local idx=changed or 0
    cached={n=n,kind=kind,first=items[0].name,last=items[n-1].name,idx=idx,sample=items[idx].name}
end

-- Single-category stockpile names are assembled as "Stone Stockpile #1".
-- Get the category from the selected building, not from its translated prefix.
local pile_cases={
    animals='животных',food='еды',furniture='мебели',corpses='трупов',
    refuse='мусора',stone='камня',ammo='боеприпасов',coins='монет',
    bars_blocks='слитков и блоков',gems='самоцветов',finished_goods='готовых товаров',
    leather='кожи',cloth='нитей и тканей',wood='древесины',weapons='оружия',
    armor='одежды и доспехов',sheet='бумаги и пергамента',
}
local compact_cases={armor='одежды и брони',sheet='листов'}
local function pile_name(b,old,width)
    if not b or b.name~='' then return end
    local suffix='Склад #'..b.stockpile_number
    if old:sub(-#suffix)~=suffix then suffix='Stockpile #'..b.stockpile_number end
    if old:sub(-#suffix)~=suffix then return end
    local what,brief
    for k,v in pairs(pile_cases) do
        if b.settings.flags[k] then
            if what then what=nil break end
            what,brief=v,compact_cases[k]
        end
    end
    if not what and old~=suffix then return end
    local number=' № '..b.stockpile_number
    if not what then return 'Склад'..number end
    if brief and #('Склад '..what..number)>(width or 30) then what=brief end
    return 'Склад '..what..number
end

-- Workshop links point in opposite directions. A destination gets the
-- products, a source supplies the materials. Use the actual linked stockpiles
-- so a nickname such as "Камень Склад #1" is left alone.
local function workshop_links(ui,w,h,text,paint)
    if not ui.open or w<110 or h<32 then return end
    -- In the stockpile panel the same "give to"/"take from" fragments
    -- can also refer to a workshop. Leave a two-way exchange unchanged.
    if ui.adding_new_link then
        local title='Выберите склад или'
        local start=text(0,5,w):find(title,1,true)
        if start then
            local left=start-1
            local full=title..' мастерскую,'
            if left+#full>w or G.trim(text(left,5,#full))~=title then return end
            local old=G.trim(text(left,6,26))
            local line
            if ui.adding_new_link_type==0 and old=='мастерскую для загрузки.' then
                line='откуда брать предметы.'
            elseif ui.adding_new_link_type==1 and old=='мастерскую для выгрузки.' then
                line='куда нести предметы.'
            end
            if line then
                paint(left,5,title,full)
                paint(left,6,old,line)
            end
            return
        end
    end
    if ui.context~=1 then return end
    local b=df.building.find(ui.bld_id)
    if not b then return end
    if ui.adding_new_link then
        local title=text(0,5,w):find('Выберите склад для',1,true)
        if not title or title+26>w then return end
        local left=title-1
        local old=G.trim(text(left,6,26))
        if ui.adding_new_link_type==0 and old=='загрузки.' then
            paint(left,5,'Выберите склад для','Выберите склад, откуда')
            paint(left,6,old,'брать материалы.')
        elseif ui.adding_new_link_type==1 and old=='выгрузки.' then
            paint(left,6,old,'готовых изделий.')
        end
        return
    end
    if not df.building_workshopst:is_instance(b) then return end
    local done=text(0,6,w):find('Готово',1,true)
    if not done or done<32 then return end
    local left=done-32
    local links=b.profile.links
    local labels={}
    for _,list in ipairs({links.take_from_pile,links.give_to_pile}) do
        for _,p in ipairs(list) do
            local raw=dfhack.buildings.getName(p)
            if raw and raw~='' then
                local label=pile_name(p,raw,27)
                if labels[raw]~=nil and labels[raw]~=label then labels[raw]=false
                else labels[raw]=label or false end
            end
        end
    end
    for j=12,h-4,3 do
        local raw=G.trim(text(left+7,j,27))
        local label=labels[raw]
        if label and #label<=27 then paint(left+7,j,raw,label) end
    end
end

local function pile_list(info,w,h,text,paint)
    if w<132 or h<32 or info.mode~=2 then return end
    local list=info.list[info.mode]
    local first=info.scrolling_position[info.mode]
    local width=math.floor((w-37)/3)-14
    if first<0 or width<12 then return end
    for y=11,h-4,3 do
        local i=first+(y-11)//3
        if i>=#list then break end
        local b=list[i]
        if b and df.building_stockpilest:is_instance(b) then
            local old=G.trim(text(13,y,width))
            local label=pile_name(b,old,width)
            if label and #label<=width then paint(13,y,old,label) end
        end
    end
end

local function pile_panel(s,w,h,text,paint)
    if w<86 or h<42 or not s.cur_bld then return end
    local label='Выберите тип склада.'
    local x=text(0,39,w):find(label,1,true)
    if not x then return end
    x=x-1
    if x+30>w or text(x+4,20,8)~='Слитки и' then return end
    local old=G.trim(text(x,6,30))
    local val=pile_name(s.cur_bld,old)
    if val and #val<=30 then paint(x,6,old,val) end
    -- The category buttons have two rows, as for finished goods below.
    -- Only fill a blank upper row and keep the original button colour.
    local function split(dx,y,old,first,last)
        local col=x+dx
        if G.trim(text(col,y,10))~=old or G.trim(text(col,y-1,10))~='' then return end
        paint(col,y-1,'',first,col,y)
        paint(col,y,old,last)
    end
    split(4,18,'Броня','Одежда и','доспехи')
    split(4,24,'Ткань','Нити и','ткани')
    split(18,21,'Листы','Бумага и','пергамент')
    if G.trim(text(x+4,12,10))=='Снаряды' then paint(x+4,12,'Снаряды','Боеприпасы') end
    if text(x+4,21,5)=='Блоки' then paint(x+4,21,'Блоки','блоки') end
    if text(x+4,32,7)=='Готовые' and text(x+4,33,6)=='Товары' then
        paint(x+4,33,'Товары','товары')
    end
end

return {stockpile=stockpile,stock_label=label,stock_short=short,stock_names=stocknames,
    stock_sub=sublabels,stock_main=mainlabels,pile_name=pile_name,pile_panel=pile_panel,pile_list=pile_list,
    workshop_links=workshop_links}
end
