-- Work-order search is based on a UI-only list of job templates.
-- Leave job_type, item ids, reaction tokens and all queue entries intact.
return function(G)
local orders={}
local by_filter={}
local function fold(s) return (G.lower(s):gsub('ё','е')) end
-- Once a display label is ambiguous, keep it ambiguous even on repetition.
local function remember(index,key,title)
    if index[key]~=nil and index[key]~=title then index[key]=false
    else index[key]=title end
end
local catalog={}
local function key(t)
    return table.concat({t.job_type,t.reaction_name,t.item_type,t.item_subtype,t.mat_type,t.mat_index},'/')
end
local f=assert(io.open('df-ru/adaptation/orders.tsv','rb'))
for l in f:lines() do
    local k,v=l:gsub('\r$',''):match('^([^\t]+)\t([^\t]+)$')
    if k then
        orders[k]=v
        remember(by_filter,fold(k),v)
    end
end
f:close()
-- A report can differ from its menu entry by case or е/ё. Only share a
-- normalised label when all matching catalogue entries have the same title.
local function regular(src)
    return orders[src] or by_filter[fold(src)] or nil
end
local function translated(src,token)
    if token:find('^MAKE_ENT%d+ IN') and G.music_job then return G.music_job(src) end
    return regular(src)
end
-- DF stores a report with e.g. "деревянный бочка", but its graphics
-- hook can agree the adjective before the same report reaches the screen.
-- Match both spellings to the catalogue, never guess from a truncated name.
local agreed
local function display_order(src)
    if not src:find('^[Ии]зготовить: ') or not G.item_name then return end
    if not agreed then
        agreed={}
        for key,value in pairs(orders) do
            local raw=key:match('^Изготовить: (.+)$')
            local item=raw and G.item_name(raw)
            if item and item~=raw then
                remember(agreed,fold('Изготовить: '..item),value)
            end
        end
    end
    return agreed[fold(src)] or nil
end
-- Announcements have no reaction ID. Build a read-only index of the
-- current world's generated recipes, including the two display orders
-- ("make NAME keyboard" and "Изготовить: клавиатура NAME"). Never infer
-- an instrument from an unknown English word or a truncated caption.
local generated,components
local function index_recipes()
    if generated then return true end
    local world=df and df.global and df.global.world
    local raws=world and world.raws
    local list=raws and raws.reactions and raws.reactions.reactions
    if not list or #list==0 then return end
    generated,components={},{}
    local prefixes={make='изготовить: ',assemble='собирать ',forge='ковать '}
    for i=0,#list-1 do
        local r=list[i]
        if r.code:match('^MAKE_ENT%d+ IN') then
            local raw=G.lower(r.name)
            local caption=G.music_job(raw)
            local verb,what=raw:match('^([^ ]+) (.+)$')
            local prefix=prefixes[verb]
            if caption and prefix then
                remember(generated,raw,caption)
                remember(generated,prefix..what,caption)
                local name,token=what:match('^([^ ]+) (.+)$')
                local part=G.music_part(token)
                if part then
                    remember(generated,prefix..token..' '..name,caption)
                    remember(generated,prefix..part.n..' '..name,caption)
                    remember(generated,prefix..name..' '..part.n,caption)
                    components[name]=components[name] or {}
                    components[name][part.base or part]=true
                end
            end
        end
    end
    return true
end
function G.recipe_component(name,part)
    if index_recipes() then
        return components[name]~=nil and components[name][part.base or part]==true
    end
end
G.report_order=function(src)
    local title=regular(src) or display_order(src)
    if title then return title end
    if index_recipes() then return generated[G.lower(src)] or nil end
end
G.shop_order=function(src) return regular(src) or display_order(src) end
local offset=0
local count=0
local function row(t)
    if not t then return end
    local src=t.name
    local dest=translated(src,t.reaction_name)
    if not dest or dest==src then return end
    local k=key(t)
    local record=catalog[k]
    if not record then
        record={sources={},raw=src,dst=dest}
        catalog[k]=record
    end
    record.sources[src]=dest
    t.name=dest
    t.compare_str=G.lower(dest):gsub('ё','е')
end
local function order_text(t,str)
    local code=t and t.reaction_name or ''
    if code:find('^MAKE_ENT%d+ IN') and G.music_job then
        local known=catalog[key(t)]
        if known and str:find('^[^ ]+ ') then
            local label=known.raw:match('^[^ ]+ ([^ ]+)')
            if label and str:find(label,1,true) then return known.dst end
        end
        local pre,part,name=str:match('^(Изготовить:) (.-) ([^ ]+)$')
        if pre then
            local text=G.music_job('make '..name..' '..part)
            if text then return text end
        end
        return G.music_job(str:gsub('Изготовить: ','Make '):gsub('^Ковать ','Forge '))
    end
    local title=regular(str)
    if title then return title end
    if t and str:sub(-3)=='...' then
        local k=key(t)
        local record=catalog[k]
        if record then
            local prefix=str:sub(1,-4)
            local result
            for orig,dest in pairs(record.sources) do
                if orig:sub(1,#prefix)==prefix or dest:sub(1,#prefix)==prefix then
                    if result then return end
                    result=dest
                end
            end
            return result
        end
    end
end
-- The limit and presets come from two separate renderers. Only the editable
-- conditions go through the executable's string table. Keep the saved orders,
-- filters and the count currently being typed untouched.
local function workshop_limit(n)
    if n<=0 then return end
    local suffix=n%10==1 and n%100~=11 and 'мастерской' or 'мастерских'
    return 'До '..n..' '..suffix
end
local function limit_draw(t,w,y,text,paint)
    if w<132 or t.max_workshops<=0 then return end
    local raw=text(54,y,w-86)
    local i,j,num=raw:find('(%d+) shops? макс%.')
    if not i or tonumber(num)~=t.max_workshops then return end
    local val=workshop_limit(t.max_workshops)
    if val and #val<=20 then paint(53+i,y,raw:sub(i,j),val) end
end
-- The three selectors are separate native catalogs. In particular, "Color"
-- is a trait prefix here, not a setting, and "leaf" can be an instrument.
local type_labels={
    ['Предмет']='Любой предмет',['Маленький камень']='Мелкие камни',
    ['Вытяжной столы']='Вытяжные столы',['Головной убор']='Головные уборы и шлемы',
    ['Брюки']='Штаны, юбки и поножи',['Броня']='Одежда и доспехи',['Обувь']='Обувь и носки',
    ['Деталь ловушки']='Детали ловушек',['Дублёная шкура']='Выделанные шкуры',
    ['Дублёные шкуры']='Выделанные шкуры',
    ['Доспешная стойка']='Стойки для доспехов',['Оружейная стойка']='Стойки для оружия',
    ['Жидкий']='Жидкости',['Конечность/тело гипс']='Гипсовые повязки',
    ['Лист бумаги']='Бумага и пергамент',['Ловушка для зверей']='Ловушки для зверей',
    ['Наконечник стрелы баллисты']='Наконечники стрел баллисты',
    ['Небольшое животное']='Мелкие животные',['Небольшое ручное животное']='Ручные мелкие животные',
    ['Ручной жёрнов']='Ручные жернова',['Растение']='Растения',
    ['Рыба']='Разделанная рыба',['Сырой рыба']='Неразделанная рыба',['Сырая рыба']='Неразделанная рыба',
    ['Труба']='Секции труб',['Труп']='Трупы',['Тотем']='Тотемы',['Часть тела']='Части тела',
    ['Щитs/bucklers']='Щиты и баклеры',['Приготовленное блюдо']='Готовые блюда',
    ['Инструмент']='Инструменты',['Музыкальный инструмент']='Музыкальные инструменты',
    ['Нить']='Нити и пряжа',['Слитки']='Слитки и бруски',['Троны']='Стулья и троны',
    ['Цепи']='Цепи и верёвки',['Порошок']='Порошки',['Плиты']='Каменные плиты',
}
local irregular={bodies='body',plectra='plectrum'}
function G.order_part(word)
    -- The regular plural aliases in music_part only add an English 's'.
    -- Reuse the same plural record via the Russian name for irregular forms.
    local base=irregular[word] and G.music_part(irregular[word])
    return G.music_part(base and base.mp or word)
end
local function music_piece(s)
    local inst,word=s:match('^([^ ]+) ([a-z][a-z %-]+)$')
    if not inst then return end
    local part=G.order_part(word)
    if not part then return end
    return (part.base or part).mp..' для '..G.quoted_instrument(G.uncap(inst))
end
local trait_labels={
    ['Ближайшие предметы']='Предметы поблизости',
    ['Дойные предметы']='Животные, которых можно доить',
    ['Убитые предметы']='Останки убитых',
    ['Неценные предметы']='Материалы для обычных работ',
    ['Жирные предметы']='Сырьё для мыла',['Жировые предметы']='Жир',
    ['Сальные предметы']='Топлёный жир',['Молочные предметы']='Молоко',['Мыльные предметы']='Мыло',
    ['Восковые предметы']='Воск',['Жемчужные предметы']='Жемчуг',
    ['Винтовые предметы']='Винты',['Гипсовые предметы']='Сырьё для гипсового порошка',
    ['Масличные предметы']='Сырьё для отжима масла',['Роговые предметы']='Предметы из рога',
    ['Исписанные предметы']='Предметы с текстом',
    ['Непромокаемые предметы']='Предметы, не впитывающие жидкости',
    ['Не впитывающие жидкость предметы']='Предметы, не впитывающие жидкости',
    ['Отмеченные на переплавку предметы']='Предметы, отмеченные для переплавки',
    ['Красильные предметы']='Красители',['Песчаные предметы']='Песок',
    ['Глазурные предметы']='Сырьё для глазури',['Глиняные предметы']='Сырьё для обжига',
    ['Флюсовые предметы']='Флюсы',
    ['Предметы с гипсом']='Ёмкости с гипсовым порошком',['Предметы со щёлоком']='Ёмкости со щёлоком',
    ['Предметы с песком']='Ёмкости с песком',['Предметы с мёдом']='Соты с мёдом',
    -- Tool uses, not the contents of the tools. CONTAIN_WRITING applies
    -- to scrolls and quires, DISPLAY_OBJECT to display cases and pedestals.
    ['Предметы для растирания (ступка)']='Ступки для растирания в порошок',
    ['Предметы для растирания (пестик)']='Пестики для растирания в порошок',
    ['Предметы для работы на высоте']='Стремянки для работы на высоте',
    ['Предметы для записей']='Свитки и тетради для записей',
    -- Older pages still contain the former jobitems suffixes.
    ['Предметы для работы стоя']='Стремянки для работы на высоте',
    ['Предметы для письменных принадлежностей']='Свитки и тетради для записей',
    ['Предметы для показа']='Витрины и постаменты',
    ['Предметы для свитков']='Валики для свитков',
    ['Предметы для кодексов']='Книжные переплёты',
    ['Предметы для книг']='Книжные шкафы',
    ['Предметы для подношений']='Алтари для подношений',
    ['Предметы для гнездовья']='Гнездовые ящики',
    ['Предметы для улья']='Ульи',
    ['Предметы для хранения еды']='Ёмкости для хранения еды',
    ['Предметы для подачи еды']='Посуда для подачи еды',
    ['Предметы для жидкостей']='Сосуды для жидкостей',
    ['Предметы для варки жидкостей']='Котлы для варки жидкостей',
    ['Предметы для черпания жидкостей']='Половники для жидкостей',
    ['Предметы для мелких вещей']='Мешочки для мелких вещей',
    ['Предметы для разделки мяса']='Разделочные ножи',
    ['Предметы для удержания мяса при разделке']='Разделочные вилки',
    ['Предметы для нарезки мяса']='Ножи для нарезки мяса',
    ['Предметы для рубки мяса']='Тесаки для мяса',
    ['Предметы для обвалки мяса']='Обвалочные ножи',
    ['Предметы для путей']='Вагонетки для рельсовых путей',
    ['Предметы для перевозки тяжестей']='Тачки для тяжёлых грузов',
    ['Предметы для варки стекла']='Сырьё для варки стекла',
    ['Предметы для изготовления бумаги']='Сырьё для изготовления бумаги',
    ['Предметы для бумажной массы']='Сырьё для бумажной массы',
    ['Предметы из бумажной массы']='Бумажная масса',
    ['Предметы для пергамента']='Сырьё для пергамента',
    ['Пригодные для брожения предметы']='Сырьё для брожения',
    ['Пригодные для глазури предметы']='Изделия под глазурь',
    ['Пригодные для дубления предметы']='Шкуры для дубления',
    ['Пригодные для разделки предметы']='Останки для разделки',
    ['Пригодные для заточки предметы']='Предметы, которые можно заточить',
    ['Пригодные для украшения предметы']='Предметы, которые можно украсить',
    ['Пригодные для окраски предметы']='Материалы, которые можно окрасить',
    ['Пригодные для тотема предметы']='Материалы для тотемов',
    ['Пригодные для помола предметы']='Сырьё для помола',
    ['Пригодные для погребения предметы']='Останки, которые можно похоронить',
    ['Пригодные для готовки предметы']='Продукты для готовки',
    ['Пригодные для перетопки предметы']='Сырьё для перетопки',
    ['Пригодные для обработки предметы']='Сырьё для переработки',
    ['Пригодные для обработки (в бочку) предметы']='Сырьё для переработки (в бочку)',
    ['Пригодные для обработки (во флакон) предметы']='Сырьё для переработки (во флакон)',
    ['Пригодные для обработки в мешке предметы']='Сырьё для переработки (в мешок)',
}
local function property(old,info)
    local color=old:match('^Color (.+) предметы$')
    if color then
        if color:find('^цвета ') then return 'Предметы '..color end
        if color=='экрю' then return 'Предметы цвета экрю' end
        -- A pearl colour and a pearl material are different item tests.
        if color:find('ые$') or color:find('[кгх]ие$') then
            return 'Предметы '..color:sub(1,-3)..'ого цвета'
        elseif color:find('ие$') then
            return 'Предметы '..color:sub(1,-3)..'его цвета'
        end
        return G.cap(color)..' предметы'
    end
    -- Hardness and the solid state share a Russian label in the base game.
    if old=='Твёрдые предметы' and info and info.display_string==old then
        if info.flgn==1 and info.flg==1048576 then return 'Вещество в твёрдом состоянии' end
        if info.flgn==3 and info.flg==64 then return 'Предметы из твёрдого материала' end
    end
    local ore=old:match('^Предметы с содержанием (.+)$')
    if ore then return 'Руда с содержанием '..ore end
    return trait_labels[old]
end
-- Translate a creature or plant part only while its visible label still
-- matches the native search key. Already inflected names must pass through.
local plant_parts={['семя']=true,['лист']=true,['растение']=true,['плод']=true,['цветок']=true}
local exceptions={['лен']='льна',['человек-еж']='человека-ежа',
    ['капок']='капока',['малый ямс']='малого ямса',['томатильо']='томатильо',['фонио']='фонио',
    ['длань страдания']='длани страдания',['создание сумерек']='создания сумерек'}
local tissues={}
for _,s in ipairs({
    'волос','глазная ткань','гной','желудочная ткань','жижа','жир','зобная ткань',
    'зуб','ихор','кишка','кожа','кость','кровь','лёгочная ткань','мозг','мыло',
    'мышца','нервная ткань','ноготь','панкреатическая ткань','панцирь','пергамент',
    'перо','печёночная ткань','почечная ткань','рог','сало','селезёночная ткань',
    'сердечная ткань','сухожилие','хитин','хрящ','чешуя','шёлк','игла','слоновая кость',
    'экстракт','кипящий экстракт','замёрзший экстракт','яичная скорлупа','яичный белок',
    'яичный желток','замёрзший яичный белок','замёрзший яичный желток',
}) do
    tissues[s]=true
    tissues[fold(s)]=true
end
local function material_label(old,search,kind,forms)
    -- The first work-order option clears the material restriction. It
    -- says nothing about whether the workshop has enough supplies.
    if kind==-1 and search=='no material' and
        (old=='Нет материала' or old=='Нет материалов' or G.lower(old)==search) then
        return 'Любой материал'
    end
    -- In the material list, "ash" (9, -1) is the powder used to make
    -- potash. The tree has a plant material and a separate search entry.
    if kind==9 and search=='ash' and (old=='Ясень' or old=='Ash' or old=='ash') then
        return 'Зола'
    end
    -- MAKE_PLASTER_POWDER consumes a GYPSUM-class stone. Its product
    -- is a bag of INORGANIC:PLASTER, not the mineral INORGANIC:GYPSUM.
    if kind==0 and search=='гипсовая штукатурка' and G.lower(old)==search then
        return 'Гипсовый порошок'
    end
    if kind==19 and search=='губка губка' and G.lower(old)==search then return 'Ткань губки' end
    if old=='Mud' then return 'Грязь' end
    if old=='Salt' then return 'Соль' end
    if not kind or kind<19 or (kind>=219 and kind<419) then return end
    local s=G.lower(old)
    if s:gsub('ё','е')~=search then return end
    local parts=kind>=419 and plant_parts or tissues
    for at in s:gmatch('() ') do
        local mat=s:sub(at+1)
        if parts[mat] then
            local source=s:sub(1,at-1)
            local form=exceptions[source] or forms and forms[source]
            if form then return G.cap(mat)..' '..form end
            local animal=source:match('^(.+)%-оборотень$')
            if animal then form=G.gen(animal)..'-оборотня'
            else form=G.gen(source) end
            if forms then forms[source]=form end
            return G.cap(mat)..' '..form
        end
    end
end
-- Native search keys may still contain an English plural ending, even
-- when the corresponding row already has a fully translated title.
local aliases={
    ['предметы']='любой предмет',['bags']='мешки',['bins']='ящики',['egg']='яйца',
    ['large gems']='крупные самоцветы',['small камень']='мелкие камни',['toys']='игрушки',
    ['вытяжной столes']='вытяжные столы',['музыкальный инструментs']='музыкальный инструмент',
    ['большой зубчатый диски']='большие зубчатые диски',
    ['амулетs']='амулеты',['браслетs']='браслеты',['бочкаs']='бочки',['ведроs']='вёдра',
    ['веткаes']='ветки',['гробs']='гробы',['дверьs']='двери',['жерновs']='жернова',['клеткаs']='клетки',
    ['кроватьs']='кровати',['кубокs']='кубки',['колчанs']='колчаны',['кольцоs']='кольца',
    ['коронаs']='короны',['костыльes']='костыли',['люкs']='люки',['монетаs']='монеты',
    ['наковальняs']='наковальни',['решеткаs']='решётки',['рюкзакs']='рюкзаки',['серьгаs']='серьги',
    ['скипетрs']='скипетры',['статуэткаs']='статуэтки',['статуяs']='статуи',['столs']='столы',
    ['сундукs']='сундуки',['тронs']='троны',['флягаs']='фляги',['цепьs']='цепи',['шинаs']='шины',
    ['шкафs']='шкафы',['шлюзs']='шлюзы',['окноs']='окна',['оружиеs']='оружие',['питьеs']='питьё',
    ['плитаs']='плиты',['amber']='янтарь',
    ['clear glass']='прозрачное стекло',['coal']='уголь',['coral']='коралл',['crystal glass']='хрусталь',
    ['green glass']='зелёное стекло',['lye']='щёлок',['mud']='грязь',['pearlash']='перлаш',
    ['potash']='поташ',['salt']='соль',['vomit']='рвота',['water']='вода',
}
for src,dst in pairs(type_labels) do aliases[fold(src)]=dst end
-- GLOVES includes three kinds of handwear. Only the unrestricted type
-- shares a name with the ordinary glove subtype in the Russian catalog.
local handwear='перчатки, варежки и рукавицы'
local function all_gloves(p,i)
    return p.item_type_master and p.item_subtype_master
        and i<#p.item_type_master and i<#p.item_subtype_master
        and p.item_type_master[i]==df.item_type.GLOVES and p.item_subtype_master[i]==-1
end
local function type_alias(raw,p,i)
    if raw=='перчатки' and all_gloves(p,i) then return handwear end
    local direct=aliases[raw] or aliases[(raw:gsub('e?s$',''))]
    if direct then return type_labels[G.cap(direct)] or direct end
    local part=music_piece(raw)
    if part then return part end
    -- In the game font the letter а occupies byte 0xA0. Match ASCII
    -- spaces explicitly, since Lua on Windows can treat that byte as space.
    local adj,noun=raw:match('^([^ ]+[ыои]й) (.+)$')
    if adj then return G.agree(adj,4)..' '..noun end
end
local selected,query
local material_keys
local function condition_filter(p)
    if not p.open or p.change_type<0 or p.filter=='' then
        selected=nil
        query=nil
        return p.open and p.change_type>=0
    end
    local kind,n=p.change_type,#p.compare_master
    local stamp=kind..'/'..n..'/'..p.filter
    if stamp==query then return true end
    local mask=kind==0 and p.item_type_on or kind==1 and p.item_material_on or p.item_trait_master
    if #mask~=n or kind>2 then return end
    local key=fold(p.filter)
    local ru=key:find('[\128-\255]')~=nil
    -- Material lists contain tens of thousands of entries. Cache text
    -- for a world only. Do not retain native pointers between frames.
    if kind==1 and ru and (not material_keys or material_keys.count~=n) then
        material_keys={count=n}
        local forms={}
        for i=0,n-1 do
            local raw=p.compare_master[i].value
            local alias=aliases[raw] or material_label(raw,raw,p.item_material_master[i],forms)
            if alias then material_keys[i]=fold(alias) end
        end
    end
    -- DF resets the visibility flags on each edit. Add matches for Russian
    -- labels to those native results without changing keys, sorting or IDs.
    local indices={}
    for i=0,n-1 do
        local active
        if kind==2 then active=mask[i].on else active=mask[i] end
        if not active and ru then
            local name
            if kind==0 then name=type_alias(p.compare_master[i].value,p,i)
            elseif kind==1 then name=material_keys[i]
            else name=property(mask[i].display_string,mask[i]) end
            if name and (kind==1 and name or fold(name)):find(key,1,true) then
                if kind==2 then mask[i].on=true else mask[i]=true end
                active=true
            end
        end
        if active then indices[#indices+1]=i end
    end
    selected=indices
    query=stamp
    return true
end
local function option(p,i,old)
    if p.change_type==0 then
        if old=='Перчатки' and all_gloves(p,i) then return G.cap(handwear) end
        local part=music_piece(old)
        if part then return G.cap(part) end
        -- A procedural instrument called "лист" is sometimes interpreted
        -- as a material adjective. Check its actual part before disambiguating.
        if old:find('^Лиственные ') and i<#p.compare_master then
            local raw=p.compare_master[i].value
            if raw:find('^лист ') then
                local actual=music_piece(raw)
                if actual then return G.cap(actual) end
            end
        end
        return type_labels[old]
    elseif p.change_type==1 then
        if i>=#p.compare_master or i>=#p.item_material_master then return end
        return material_label(old,p.compare_master[i].value,p.item_material_master[i])
    elseif p.change_type==2 then
        return property(old,i<#p.item_trait_master and p.item_trait_master[i])
    end
end
local function part_name(s,c)
    if not c or c.item_type~=df.item_type.TOOL or c.item_subtype<0 then return s end
    local tools=df.global.world.raws.itemdefs.tools
    if c.item_subtype>=#tools then return s end
    local item=tools[c.item_subtype]
    if not item.id:find('^ENT%d+ IN') then return s end
    local raw=item.name_plural
    local name=music_piece(raw)
    if not name then return s end
    local inst=raw:match('^([^ ]+) ')
    local original=inst..' '..name:match('^(.-) для ')
    local i,j=s:find(original,1,true)
    if not i then i,j=s:find(raw,1,true) end
    if not i then return s end
    return s:sub(1,i-1)..name..s:sub(j+1)
end
local function description(s,c)
    if c and c.mat_type==9 then
        if s=='ясень' or s=='ash' then return 'зола' end
        s=s:gsub(' %(ясень%)$', ' (зола)'):gsub(' %(ash%)$', ' (зола)')
    elseif c and c.mat_type==0 then
        if s=='гипсовая штукатурка' then return 'гипсовый порошок' end
        s=s:gsub(' %(гипсовая штукатурка%)$', ' (гипсовый порошок)')
    end
    -- «(ступка)» and «(пестик)» are part of the trait itself.
    local exact=trait_labels[G.cap(s)]
    if exact then return G.uncap(exact) end
    -- Other selected conditions can include a material in parentheses.
    -- Keep it when expanding an unrestricted category.
    local base,suffix=s:match('^(.-)( %([^()]+%))$')
    base,suffix=base or s,suffix or ''
    if c and c.item_type and c.item_type>=0 and c.item_subtype==-1 then
        -- «плиты (камень)» already identifies both object and material.
        local title=not (base=='плиты' and suffix~='') and type_labels[G.cap(base)]
        if base=='перчатки' and c.item_type==df.item_type.GLOVES then title=handwear end
        if title then s=G.uncap(title)..suffix end
    end
    -- A selected trait can be the entire condition. Match before removing
    -- "color" so pearl-coloured items stay distinct from pearls.
    local name=G.cap(base)
    local trait=trait_labels[name] or name:find('^Color ') and property(name)
    if trait then s=G.uncap(trait)..suffix end
    s=s:gsub('^неценные твёрдые валуны$', 'обычные твёрдые валуны')
       :gsub('^color ',''):gsub('^щитs/bucklers$', 'щиты и баклеры')
    s=part_name(s,c)
    local prefix,mat,rest=s:match('^(.-)([a-z]+) (.+)$')
    if mat=='mud' or mat=='salt' then
        local material=mat=='mud' and ' из грязи' or ' из соли'
        local b=rest:find(' для «',1,true) or (#rest+1)
        s=prefix..rest:sub(1,b-1)..material..rest:sub(b)
    end
    if s:find('[a-zA-Z]') or c and c.mat_type==9 then
        local label=G.condition_item(s)
        if label then return label end
    end
    return s
end
local comparisons={
    ['at least']='не меньше',['at most']='не больше',['less than']='меньше',
    ['greater than']='больше',['more than']='больше',exactly='ровно',
    ['equal to']='ровно',['not equal to']='не',['not']='не',
}
local function condition_line(old,c)
    local new=old:gsub('^Amount of ','Что считать — '):gsub('^available is ','В наличии ')
    local obj=new:match('^Что считать — (.+)$')
    if obj then new='Что считать — '..description(obj,c) end
    local operator,amount=new:match('^В наличии (.+) (%d+)$')
    if comparisons[operator] then new='В наличии '..comparisons[operator]..' '..amount end
    new=new:gsub('^В наличии не (%d+)$','Количество не равно %1')
    if old~=new then return new end
end

-- Some menus clip the *source* before translating it. In older saves the
-- create-order catalog may not have been shown yet. Use a static prefix only
-- if it identifies a single translation, including across item materials.
local beginnings={}
local function unambiguous(prefix)
    if beginnings[prefix]~=nil then return beginnings[prefix] end
    local found
    for src,dst in pairs(orders) do
        if src:sub(1,#prefix)==prefix or dst:sub(1,#prefix)==prefix then
            if found and found~=dst then found=false break end
            found=dst
        end
    end
    beginnings[prefix]=found or false
    return found
end
local function condition_name(t,old,compact)
    local clipped=#old==24
    local dots=old:sub(-3)=='...'
    if not clipped and not dots then return end
    local label=order_text(t,dots and old or old..'...')
    if not label then label=unambiguous(dots and old:sub(1,-4) or old) end
    if not label and not clipped then return end
    local full=label or old
    if #full>22 then full=full:gsub('^Изготовить ','Сделать ') end
    if not label and full:sub(-3)~='...' then full=full..'...' end
    return compact(full,22)
end
local function conditions_draw(p,w,h,text,paint,compact)
    if w<132 or h<42 or not p.open or not p.wq then return end
    local function title(t,y)
        local mode=text(36,y,16)
        if not (mode:find('^Разовый заказ') or mode:find('^Повторять по')) then return end
        local old=G.trim(text(12,y,24))
        local new=condition_name(t,old,compact)
        if new then paint(12,y,old,new) end
    end
    local function line(y,width,item)
        local raw=text(6,y,width)
        local old=raw:gsub(' +$','')
        local new=condition_line(old,item)
        if new and #new>width then new=new:gsub('^Что считать — ','Учёт — ') end
        if new and #new<=width then paint(6,y,old,new) end
    end
    if p.change_type>=0 then
        line(9,w-46,p.change_wqc)
        line(10,49)
        local i=p.scroll_position_change
        if i<0 then return end
        -- At 67 rows the last complete choice is at y=60. A 66-row
        -- window ends one choice earlier, at y=57.
        for y=15,h-7,3 do
            if i>=#p.compare_master then break end
            local old=G.trim(text(6,y,w-46))
            if old~='' then
                local index=p.filter~='' and selected and selected[i+1] or i
                local new=option(p,index,old)
                if new and #new<=w-46 then paint(6,y,old,new) end
            end
            i=i+1
        end
        return
    end
    title(p.wq,9)
    if p.selecting_order_condition then
        local start=p.scroll_position_condition_wq
        for y=15,h-4,3 do
            if start<0 or start>=#p.condition_wq then break end
            title(p.condition_wq[start],y)
            start=start+1
        end
        return
    end
    local index=p.scroll_position_conditions
    local items=p.wq.item_conditions
    for y=12,h-22,3 do
        local item=index>=0 and index<#items and items[index] or nil
        line(y,49,item)
        if not p.entering_logic_number then line(y+1,49) end
        index=index+1
    end
    if text(6,h-20,15)=='Готовые условия' then
        for y=h-18,h-4,3 do
            line(y,w-62)
            line(y+1,w-62)
        end
    end
end
local function menu(p)
    local n=#p.jminfo_master
    if not p.open or n==0 then offset=0 count=0 return end
    if count~=n then count=n offset=0 end
    local i=p.selected_building_index
    if i>=0 and i<#p.building then
        local jobs=p.building[i].jminfo
        local pos=math.max(p.scroll_position_job-2,0)
        for j=pos,math.min(pos+33,#jobs-1) do row(jobs[j]) end
    end
    if offset==n and p.jminfo_master[0] then
        local first=p.jminfo_master[0]
        local target=translated(first.name,first.reaction_name)
        if target and target~=first.name then offset=0 end
    end
    local stop=math.min(offset+225,n)
    for j=offset,stop-1 do row(p.jminfo_master[j]) end
    offset=stop
end
return {order_show=menu,order_title=translated,order_text=order_text,order_clear=function() offset=0 count=0 end,
    conditions_draw=conditions_draw,limit_draw=limit_draw,workshop_limit=workshop_limit,condition_line=condition_line,
    condition_option=option,condition_filter=condition_filter,
    catalog_clear=function()
        catalog={} material_keys=nil selected=nil query=nil
        generated=nil components=nil
    end}
end

