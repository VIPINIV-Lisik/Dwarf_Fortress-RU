-- The stockpile picker owns temporary copies of its display and search labels.
-- Never change its pointer to a flag, its option order or any stockpile setting.
return function(G)
local sublabels={
    ['Dyed']='Окрашенные',['Неокрашено']='Неокрашенные',
    ['Промышленный']='Ценные породы',['Встав.']='Пасты и пульпа',
    ['Слитки: метал']='Металлические слитки',['Граненное стекло']='Гранёное стекло',
    ['Ограненный камень']='Огранённые камни',['Компоненты ловушки']='Детали ловушек',
    ['Сыр (животный)']='Сыр из молока',['Сырая рыба']='Неразделанная рыба',
    ['Сырой рыба']='Неразделанная рыба',['Drink (animal)']='Прочие напитки',
    ['Базовое качество']='Качество основы',['Общее качество']='Общее качество',
    ['Прессованные материалы']='Прессованные продукты',['Мясо']='Мясо и субпродукты',
    ['Типы предметов']='Виды предметов',['Семена']='Семена',
}
local mainlabels={
    ['Компоненты оружия/лов...']='Оружие, части ловушек',
    ['Мебель/осадные боепри...']='Мебель и осад. снаряды',
    ['Лист бумаги']='Бумага и пергамент',['Броня']='Одежда и доспехи',
}
local stocknames={
    ROCK='Камешки',PANTS='Штаны и юбки',ARMOR='Одежда и доспехи',HELM='Головные уборы',
    TRAPCOMP='Детали ловушек',SKIN_TANNED='Выделанные шкуры',ARMORSTAND='Стойки для доспехов',
    GLOB='Жиры и пасты',TOOL='Инструменты',BOOK='Книги',ORTHOPEDIC_CAST='Гипсовые повязки',
    SHEET='Бумага и пергамент',ANIMALTRAP='Ловушки для зверей',INSTRUMENT='Музыкальные инструменты',
    BALLISTAARROWHEAD='Наконечники для баллисты',VERMIN='Мелкие животные',PET='Ручные зверьки',
    ROUGH='Самоцветы без огранки',THREAD='Нити и пряжа',PLANT='Растения',QUERN='Ручные жернова',
    FISH_RAW='Неразделанная рыба',TRACTION_BENCH='Вытяжные столы',PIPE_SECTION='Секции труб',
    CORPSE='Трупы',CHAIR='Стулья и троны',TOTEM='Тотемы',CORPSEPIECE='Части тел',
    SHIELD='Щиты и баклеры',WEAPONRACK='Оружейные стойки',SLAB='Каменные плиты',
    FOOD='Готовые блюда',POWDER_MISC='Порошки',CHAIN='Цепи и верёвки',DRINK='Напитки',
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
    ['Тронs']='Стулья и троны',['Флягаs']='Фляги',['Цепьs']='Цепи и верёвки',['Шинаs']='Шины',
    ['Шкафs']='Шкафы',['Шлюзs']='Шлюзы',['Щитs/bucklers']='Щиты и баклеры',
    ['Жидкий']='Жидкости',['Гнилая сырая шкура']='Гнилые шкуры',['Свежая сырая шкура']='Свежие шкуры',
    ['Сырой рыба']='Неразделанная рыба',['Мешки песка']='Мешки с песком',
    ['Брюки']='Штаны и юбки',['Броня']='Одежда и доспехи',['Головной убор']='Головные уборы',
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
local function food(kind,s)
    if kind=='FoodEgg' then
        local animal=s:match('^(.+) egg$') or s:match('^(.+) яйцо$')
        if animal then return 'Яйца '..gen(animal) end
    elseif kind=='FoodUnpreparedFish' then
        -- Preserve the native male/female glyph. The category gives the status.
        return G.cap((s:gsub('^Сырой сырой ',''):gsub('^Сырой ','')))
    elseif kind=='FoodMeat' or kind=='FoodFat' or kind=='FoodExtractAnimal' then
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
return {stockpile=stockpile,stock_label=label,stock_short=short,stock_names=stocknames,stock_sub=sublabels,stock_main=mainlabels}
end
