-- Titles of generated works and fragments split by live links.
return function(G)
local function number(n) return G.d.num[n] or n end
local title=G.booktitle
local function describe(s)
    local text=G.prose_review and G.prose_review(s) or s
    text=text:gsub('Текстовая часть состоит из an? (%d+) page безымянный письмоза авторством','Это письмо без названия объёмом в %1 стр. Автор —')
    text=text:gsub('На предмете написано безымянный письмоза авторством','На предмете записано письмо без названия. Автор —')
    text=text:gsub('Произведение связано с нюансы of ([^%.]+)%.','В произведении подробно разбирается тема «%1».')
    text=text:gsub('Это (.-) «(.-)» объёмом в (%d+) стр%. ([^%.]-)за авторством','Это %1 «%2. %4» объёмом в %3 стр. Автор —')
    for _,sep in ipairs({' под названием ',' *, озаглавленный как ',' entitled '}) do
        text=text:gsub('На предмете написано an? (.-)'..sep..'(.-) *за авторством',function(kind,name)
            local bookname=title(G.trim(name)):gsub('«(.-)»','"%1"')
            return 'На предмете записан текст «'..bookname..'». Жанр — '..kind..'. Автор —'
        end)
    end
    text=text:gsub('Произведение связано с the ([^%.]+)$','Тема произведения — %1')
    text=text:gsub('Произведение связано с ([^%.]+)%.',function(what)
        if not what:find('[A-Za-z]') then return 'Тема произведения — '..what..'.' end
    end)
    text=text:gsub('Произведение связано с приемы','В произведении разобраны приёмы')
    text=text:gsub('Произведение связано с теория, что','В произведении рассматривается теория о том, что')
    text=text:gsub('Произведение связано с метод ','В произведении изложен метод ')
    text=text:gsub('Произведение связано с создание ','Тема произведения — создание ')
    text=text:gsub('Произведение связано с (.-) как музыкальный жанр%.','Тема произведения — музыкальный жанр «%1».')
    text=text:gsub('Работа состоит из ([a-z -]+) глав[ыи]?%.',function(n) return 'Число глав — '..number(n)..'.' end)
    text=text:gsub('Глава (%d+)%. ([^ ])',function(i,c) return 'Глава '..i..'. '..G.cap(c) end)
    text=text:gsub('(И [A-Za-z]+ пели: [«"][^«»"]+![»"])',title)
    text=text:gsub('«([^»]-)»',function(n) return '«'..title(n)..'»' end)
    text=text:gsub('«([^»]-)«([^»]-)»»','«%1"%2"»')
    text=text:gsub('«([^«»]+)«([^«»]+)»»','«%1"%2"»')
    text=text:gsub('Текст настолько порочное, насколько возможно%.','Текст проникнут порочностью.')
    text=text:gsub('Текст абсолютно злобное%.','Каждая строка дышит злобой.')
    text=text:gsub('Текст очень сострадательное%.','Текст проникнут состраданием.')
    text=text:gsub('Текст цветасто%.','Стиль цветистый.')
    text=text:gsub('Текст тщательно механизирован','Стиль сухой и выверенный')
    text=text:gsub('Текст (.-) and it ','Повествование %1 и ')
    text=text:gsub(' and it ',' и '):gsub(' yet it ',', но при этом ')
    text=text:gsub(' и абсолютно злобное%.',', а тон крайне злобный.')
    text=text:gsub('немного снисходительное','слегка снисходительный тон')
    text=text:gsub('В целом, проза не так уж плоха, но и не лучше других%.','В целом проза вполне сносная, хотя ничем не выделяется.')
    text=text:gsub('В целом, проза довольно сносная%.','В целом проза вполне сносная.')
    return text
end
-- The native translator can attach the material of a band to an earlier
-- ornament in the same sentence. Only the item's improvements distinguish
-- them reliably. Never rebuild a group if a record or a phrase is missing.
local ornaments={
    COVERED={'Узор выложен из ','Украшение сделано из ','Украшение вырезано из ','Украшение из ',
        'Материал инкрустации — ','Материал украшений — ','Заклёпки из ','Инкрустация — ','Украшения из '},
    BANDS={'Предмет обвит полосками из ','Предмет обвивают ','По краю идут полосы из ',
        'Предмет украшают ','По краю — '},
    RINGS_HANGING={'Подвески выполнены из ','С предмета свисают кольца из ','Подвесные кольца из '},
    SPIKES={'На нём шипы из ','Из предмета грозно торчат шипы из ','Предмет усажен шипами из '},
}
local substances={HORN='рога',HOOF='копыта',BONE='кости',SHELL='панциря',TOOTH='зуба',
    LEATHER='кожи',SILK='шёлка',CHITIN='хитина',IVORY='бивня'}
local grades={[0]='',' хорошего качества',' замечательного качества',' превосходного качества',
    ' исключительного качества',''}
local cabochons={OVAL_CABOCHON='овальные',ROUND_CABOCHON='круглые',
    CUSHION_CABOCHON='подушковидные',RECTANGULAR_CABOCHON='прямоугольные'}
local cuts={POINT_CUT_GEM='огранки «пойнт»',TABLE_CUT_GEM='столовой огранки',
    SINGLE_CUT_GEM='простой огранки',OVAL_CUT_GEM='овальной огранки',
    RADIANT_CUT_GEM='огранки «радиант»',TRILLION_CUT_GEM='огранки «триллион»',
    ROUND_BRILLIANT_CUT_GEM='круглой бриллиантовой огранки',
    TAPERED_BAGUETTE_CUT_GEM='огранки «суженный багет»'}
local glass={GLASS_GREEN='зелёного стекла',GLASS_CLEAR='прозрачного стекла',GLASS_CRYSTAL='хрусталя'}
-- Some translated raws call both ELK and MOOSE «лось». Require the
-- material token and the decoded creature to identify the same species.
local function wapiti(m,token)
    return m.creature.creature_id=='ELK' and G.supply_is_wapiti(token)
end
local function ornament_material(im,kind)
    local grade=grades[im.quality]
    if not grade then return end
    local m=dfhack.matinfo.decode(im.mat_type,im.mat_index)
    if not m then return end
    local token=m:getToken()
    local part=token:match(':([^:]+)$')
    local name=m:toString()
    local genitive
    if substances[part] and m.creature then
        local species=m.creature.name[0]
        if not species or species=='' or species:find('[a-zA-Z]') then return end
        if species=='лось' and wapiti(m,token) then species='вапити' end
        local noun=substances[part]
        if part=='IVORY' and (species=='кабан' or species=='бородавочник') then noun='клыка' end
        genitive=noun..' '..G.item_genitive(species)
    elseif glass[token] then genitive=glass[token]
    elseif name~='' and not name:find('[a-zA-Z]') then
        if token:find('^INORGANIC:') then
            genitive=name=='габбро' and name or G.gen(name)
        elseif part=='WOOD' then
            genitive='древесины '..(name:match('^древесина (.+)$') or G.gen(name))
        end
    end
    if not genitive then return end
    if kind=='COVERED' and im.cover_flags.glazed then return end
    if (kind=='COVERED' or kind=='BANDS') and im.shape>=0 then
        local shapes=df.global.world.raws.descriptors.shapes
        if im.shape>=#shapes or not shapes[im.shape] then return end
        local shape=shapes[im.shape].id
        local word
        if cabochons[shape] then
            local label=G.material_name(name,'кабошоны',4)
            if label:find('[a-zA-Z]') then label='кабошоны из '..genitive end
            word=cabochons[shape]..' '..label
        elseif cuts[shape] then word='самоцветы '..cuts[shape]..' из '..genitive end
        if not word then return end
        return word..grade,'stones'
    end
    if kind=='COVERED' and m.material.flags.IS_METAL then return genitive..grade,'studs' end
    if kind=='COVERED' and token:find('^INORGANIC:') then return name..grade,'stones' end
    return genitive..grade,'plain'
end
local function ornament_kind(text)
    for kind,prefixes in pairs(ornaments) do
        for _,prefix in ipairs(prefixes) do
            if text:sub(1,#prefix)==prefix then return kind end
        end
    end
end
local function ornament_line(kind,group)
    local pieces={}
    local function add(list,lead)
        if #list>0 then pieces[#pieces+1]=lead..G.list(list) end
    end
    if kind=='COVERED' then
        add(group.studs,'Заклёпки из ')
        add(group.stones,'Инкрустация — ')
        add(group.plain,#group.plain>1 and 'Украшения из ' or 'Украшение из ')
    elseif kind=='BANDS' then
        if #group.stones>0 then
            if #group.plain>0 then group.stones[#group.stones+1]='полосы из '..G.list(group.plain) end
            add(group.stones,'По краю — ')
        else add(group.plain,'По краю идут полосы из ') end
    elseif kind=='SPIKES' then add(group.plain,'Предмет усажен шипами из ')
    elseif kind=='RINGS_HANGING' then add(group.plain,'Подвесные кольца из ') end
    return table.concat(pieces,'. ')
end
-- Linked scenes can be described later on the page. Match a visible
-- material by name, never by the position of an image in the vector.
local figures={['кресты']=4,['полумесяцы']=4,['звезда']=2,['звёзды']=4,['крест']=1,
    ['полумесяц']=1,['кабошоны']=4,['ромбы']=4}
local few={['гоблины']='гоблина',['троны']='трона',['рогатые дыни']='рогатые дыни',
    ['яблони']='яблони',['ежевика']='куста ежевики',['спаржа']='побега спаржи'}
local function image_material(im,fixes)
    local m=dfhack.matinfo.decode(im.mat_type,im.mat_index)
    if not m then return end
    local token=m:getToken()
    if not token then return end
    if token=='INORGANIC:GABBRO' then fixes['габбра']='габбро' end
    if m.creature then
        local creature=m.creature.name[0]
        if not creature or creature=='' or creature:find('[a-zA-Z]') then return end
        local owner=G.item_genitive(creature)
        if creature=='лось' then
            local noun=substances[token:match('^CREATURE_MAT:[^:]+:([^:]+)$')]
            if noun then
                -- Two images can have identical legacy captions. When
                -- both species occur, their order cannot identify either.
                local old=noun..' '..owner
                if fixes[old]~=false then
                    fixes[old]=wapiti(m,token) and noun..' вапити'
                end
            end
        end
        if token:find(':SHELL$') then fixes['панцири '..owner]='панциря '..owner end
        if token:find(':IVORY$') then
            local label=(creature=='кабан' or creature=='бородавочник') and 'клыка ' or 'бивня '
            fixes[owner..' слоновая кость']=label..owner
            if creature:find('ь$') then fixes[creature:sub(1,-2)..'и слоновая кость']=label..owner end
        end
    end
end
local function image_details(s,fixes)
    s=s:gsub('( На предмете — [^%.]-изображение из )([^%.]+)%.',function(lead,mat)
        if fixes[mat] then return lead..fixes[mat]..'.' end
    end)
    s=s:gsub(' На нём ([^ %.]+) ([^ %.]+)%.',function(adj,noun)
        if noun=='тетраэдр' and adj=='тетраэдрический' then return ' На нём тетраэдр.' end
        if figures[noun] then return ' На нём '..G.agree(adj,figures[noun])..' '..noun..'.' end
    end)
    return (s:gsub(' Сюжет — ([^%.]+)%. Количество — ([234])%.',function(noun,n)
        if few[noun] then return ' На нём '..n..' '..few[noun]..'.' end
    end))
end
function G.artifact_details(rest,item)
    if rest=='' then return end
    local groups,images={},nil
    for _,im in ipairs(item.improvements) do
        local kind=df.improvement_type[im:getType()]
        if kind=='ART_IMAGE' then
            images=images or {}
            image_material(im,images)
        elseif ornaments[kind] then
            local mat,section=ornament_material(im,kind)
            if not mat then return end
            local group=groups[kind] or {plain={},stones={},studs={}}
            local list=group[section]
            list[#list+1]=mat
            groups[kind]=group
        end
    end
    local valid,extra=true,false
    local result=rest:gsub(' ([^%.]+)%.',function(sentence)
        local kind=ornament_kind(sentence)
        -- An old instrument card can already have a separate sentence
        -- for the second half of a mixed inlay. Both parts are in COVERED.
        local duplicate=extra and kind=='COVERED' and sentence:find('^Украшени')
        extra=false
        if duplicate then return '' end
        if not kind then return end
        local group=groups[kind]
        if not group then valid=false return end
        groups[kind]=nil
        extra=kind=='COVERED' and #group.plain>0 and (#group.stones>0 or #group.studs>0)
            and not sentence:find('украшен',1,true)
        return ' '..ornament_line(kind,group)..'.'
    end)
    if valid and not next(groups) then
        if images and rest:find(' На предмете — ',1,true) then result=image_details(result,images) end
        return result,images
    end
end
local function art(s)
    local text=s
    text=text:gsub('На нём two ромбы','На нём два ромба'):gsub('На нём three ромбы','На нём три ромба')
    text=text:gsub('На нём ([a-z-]+) ([^%.]+)%.',function(n,subj)
        if G.d.num[n] then return 'Сюжет — '..subj..'. Количество — '..number(n)..'.' end
    end)
    text=text:gsub('^and дварфы%.','и другие дварфы.'):gsub('^and гоблины%.','и другие гоблины.'):gsub('^and эльфы%.','и другие эльфы.')
    text=text:gsub('^and ([^%.]+)%.','и %1.')
    text=text:gsub('greenа glass','зелёного стекла'):gsub('clearа glass','прозрачного стекла'):gsub('crystalа glass','хрусталя')
    text=text:gsub(' and обвит полосами ','. Предмет обвивают ')
    text=text:gsub(' and угрожает шипами из ([^%.]-) кость%.',function(creature) return '. На нём шипы из кости '..G.gen(creature)..'.' end)
    text=text:gsub(' and угрожает шипами из (.-)%.',function(m) return '. На нём шипы из '..G.gen(m)..'.' end)
    text=text:gsub(' and инкрустирован ','. Материал инкрустации — ')
    text=text:gsub('It is усеян ([^%.]+)%.',function(mat)
        return 'Заклёпки из '..G.inflect(mat,2)..'.'
    end)
    text=text:gsub('Материал инкрустации — ([^%.]+)%.',function(list)
        return 'Материал инкрустации — '..list:gsub(' and ',' и ')..'.'
    end)
    text=text:gsub('Материал украшений — ([^%.]+)%.',function(list)
        return 'Материал украшений — '..list:gsub(' and ',' и ')..'.'
    end)
    text=text:gsub('Предмет обвивают древесина ([^%.]+) and кость ([^%.]+)%.','По краю идут полосы из древесины %1 и кости %2.')
    text=text:gsub('Предмет обвивают ([^%.]+) and кость ([^%.]+)%.','Предмет украшают %1 и полосы из кости %2.')
    text=text:gsub('Предмет обвивают хитин ([^%.]+)%.','По краю идут полосы из хитина %1.')
    text=text:gsub('шипы из ([^%.]-) and ([^%.]+)%.',function(a,b) return 'шипы из '..a..' и '..G.gen(b)..'.' end)
    text=text:gsub('из ([^%.]-) and ([^%.]+)%.',function(a,b) return 'из '..a..' и '..G.gen(b)..'.' end)
    text=text:gsub('гранитных кабошон ','гранитных кабошонов ')
    text=text:gsub('Из предмета грозно торчат шипы из','Предмет усажен шипами из')
    text=text:gsub('С предмета свисают кольца из','Подвески выполнены из')
    return text
end
local function book(s)
    local v=s
    if v:find('Текст',1,true) or v:find('«',1,true) or v:find('роизведение',1,true) or v:find('авторством',1,true) or v:find('Глава',1,true) or v:find('проза',1,true) then v=describe(v) end
    if v:find(' and ',1,true) or v:find('^and ') or v:find('На нём',1,true) or v:find(' glass',1,true) or v:find('It is усеян ',1,true) then v=art(v) end
    v=v:gsub('Убийств — ([a-zA-Z-]+)',function(n) return 'Убийств — '..number(n) end)
    v=v:gsub('^and угрожал%.','В ход идут угрозы.'):gsub('^and сделал лестные замечания%.','В ход идёт лесть.')
    v=v:gsub('^и угрожал%.','В ход идут угрозы.'):gsub('^и сделал лестные замечания%.','В ход идёт лесть.')
    v=v:gsub('^One ([^%.]+) in$','Место обитания (%1) —')
    v=v:gsub('^the ([^ ]+)$','%1')
    v=v:gsub('^and$','и')
    v=v:gsub('^in (the [a-z]+ [a-z]+) of (%d+)%.',function(m,n) if G.d.whenl[m] then return G.d.whenl[m]..' '..n..' года.' end end)
    v=v:gsub('^in (the [a-z]+) of (%d+)%.',function(m,n) if G.d.whenl[m] then return G.d.whenl[m]..' '..n..' года.' end end)
    return v
end
G.book=book
G.booktitle=title
return {tale=book}
end

