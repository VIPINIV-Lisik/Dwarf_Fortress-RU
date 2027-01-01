-- The job chooser has its own search strings, independent of the order manager.
-- Limit writes to these strings. Keep the pointers to all native options and
-- the order, materials, recipes, objections and contents of each job untouched.
return function(G)
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local categories={
    ['make instrument piece']='Детали музыкальных инструментов',
    ['make instrument']='Музыкальные инструменты',
    ['rock']='Камень',['green glass']='Зелёное стекло',['clear glass']='Прозрачное стекло',
    ['crystal glass']='Хрусталь',['кость']='Кость',['броня']='Доспехи',
    ['шелк']='Шёлк',['ткань']='Растительная ткань',['пряжа']='Ткань из пряжи',
    ['осадное оборудование']='Осадные орудия',['компоненты ловушки']='Детали ловушек',
    ['гравировать на мемориальной плите']='Высечь надпись на плите',
    ['черная бронза']='Чёрная бронза',
}
local recipes={
    PROCESS_PLANT_TO_BAG='Обработать растение и собрать продукт в мешок',
    MAKE_SHEET_FROM_PLANT='Изготовить лист бумаги из растения',
    MAKE_SLURRY_FROM_PLANT='Приготовить бумажную массу из растения',
    PRESS_PLANT_PAPER='Спрессовать лист бумаги из бумажной массы',
    MAKE_PEARLASH='Получить перлаш из поташа',
}
local needs={
    ['восковой glob предмет']='Нужен комок воска',
    ['бревна']='Нужны брёвна',['окно']='Нужно окно',
    ['металлические металлические слитки']='Нужны металлические слитки',
    ['свежая костяная часть тела']='Нужна свежая кость',
    ['выделанная шкура']='Нужна выделанная шкура',
    ['свежий жировой пригодный для перетопки glob предмет']='Нужен свежий кусок жира для перетопки',
    ['свежая пригодная для дубления часть тела']='Нужна свежая шкура для дубления',
    ['молочный of lime-containing предмет']='Нужна ёмкость с известковым молоком',
    ['свежее растение для изготовления бумаги']='Нужно свежее растение для бумаги',
    ['свежее пригодное для обработки в мешке растение']='Нужно свежее растение для переработки (в мешок)',
    ['переплет']='Нужен переплёт',['лист']='Нужен лист',['валики для свитка']='Нужны валики для свитка',
}
local function objection(str)
    local what=str:match('^%[Требуется (.+)%]$')
    if not what then
        -- A complete reason may have come through either native dictionary.
        -- Leave unrelated bracketed labels alone.
        local label=str:match('^%[(.+)%]$')
        local raw=label and label:match('^[Rr]equires (.+)$')
        if raw then
            if raw=='ore, fuel' then raw='ore and fuel' end
            label='Needs '..raw
        end
        local reason=label and G.report_reason(label,true)
        if reason then return '['..G.cap(reason)..']' end
        return
    end
    local val=needs[fold(what)]
    if not val then
        local who,part=what:match('^([^ ]+) (.+)$')
        local item=G.music_part(part)
        if item then
            local pron=({'Нужен','Нужна','Нужно','Нужны'})[item.g]
            val=pron..' '..item.n..' для «'..G.lower(who)..'»'
        else
            local reason=G.report_reason('Needs '..G.uncap(what))
            if reason then val=G.cap(reason) end
        end
    end
    if val then return '['..val..']' end
end
local known,marks,cache={},{},{}
local function caption(src,token)
    local kind=src:match('^(.+) %(подменю%)$')
    if kind then return (categories[kind] or G.cap(kind))..' (подменю)' end
    if token and token:match('^MAKE_ENT%d+ IN') then return G.music_job(src) end
    if recipes[token] then return recipes[token] end
    return G.shop_order(src)
end
local function reset()
    if cache.n then cache={} end
end
local function clear()
    known,marks={},{}
    reset()
end
local function open(p)
    local a=p.press_button
    local n=#a
    if n==0 then reset() return end
    local first,last=a[0].filter_str,a[n-1].filter_str
    if cache.n==n and first==cache.first and last==cache.last and cache.stable<10 then
        cache.stable=cache.stable+1
        return
    end
    for _,b in ipairs(a) do
        local src=b.filter_str
        if src~='' then
            local token=''
            if df.interface_button_building_new_jobst:is_instance(b) then token=b.mstring end
            local name=caption(src,token)
            if name and name~='' then
                local k=fold(name)
                known[k]=name
                if k~=src then b.filter_str=k end
                if token:match('^MAKE_ENT%d+ IN') then marks[token]=name end
            end
        end
    end
    cache={n=n,first=a[0].filter_str,last=a[n-1].filter_str,stable=0}
end
local function action(s,token)
    if s=='' then return end
    if s=='Рыба' then return 'Рыбачить' end
    if s=='Переработать растение в мешок' then return recipes.PROCESS_PLANT_TO_BAG end
    if s=='Изготовить лист из растения' then return recipes.MAKE_SHEET_FROM_PLANT end
    if token and (marks[token] or recipes[token]) then return marks[token] or recipes[token] end
    if s:match('^Assemble ') or s:match('^Forge ') then
        local full=G.shop_order(s)
        if full then return full end
        return G.music_job(s)
    end
    if s:find('^Изготовить: ') then
        local full=G.shop_order(s)
        if full then return full end
        local v,n=s:match('^Изготовить: (.-) ([^ ]+)$')
        if v and G.music_part(v) then return G.music_job('make '..n..' '..v) end
        if s:match('^Изготовить: [^ ]+$') and token and token:find('^MAKE_ENT%d+ IN') then
            return G.music_job('make '..s:sub(#'Изготовить: '+1))
        end
    end
    if s:find('[a-zA-Z]') then return G.report_job(s) end
end
local function pick(b)
    local src=b.filter_str
    return known[src]
end
-- DF shortens the jobs list before translating it. Several dozen recipes
-- start with the same "Изготовить: деревянн...", so never expand by prefix
-- alone. Check the actual job associated with this row before looking it up.
local function list_job(old,job)
    if job and old:sub(-3)=='...' then
        local full=dfhack.job.getName(job)
        local head=old:sub(1,-4)
        if full and #head>0 and full:sub(1,#head)==head then
            local label=action(full,job.reaction_name)
            if label then return label end
            if not full:find('[a-zA-Z]') then return full end
        end
    end
    return action(old)
end
local function extra(s)
    local count=s:match('^%+ (%d+) tasks?$')
    if not count then return end
    local n=tonumber(count)
    local tail='заданий'
    if n%100<11 or n%100>14 then
        if n%10==1 then tail='задание'
        elseif n%10>=2 and n%10<=4 then tail='задания' end
    end
    return 'Ещё '..count..' '..tail
end
-- DF shortens some original job labels before translation. Rebuild them
-- from the exact selected button and use a shorter translation where needed.
local function compact(s)
    if #s<=54 then return s end
    return (s:gsub('^Выковать наконечник стрелы для баллисты','Наконечник для баллисты')
        :gsub('^Собрать стрелу для баллисты','Собрать стрелу баллисты')
        :gsub('^Изготовить ','Сделать ')
        :gsub('гигантское лезвие топора','лезвие секиры')
        :gsub('большой зубчатый диск','зубчатый диск')
        :gsub('готовые изделия','изделия')
        :gsub('стойку для доспехов','стойку доспехов')
        :gsub('ловушку для животных','звероловку')
        :gsub('пару латных рукавиц','латные рукавицы'))
end
return {shop_menu=open,shop_reset=reset,shop_clear=clear,shop_title=caption,shop_current=action,
        shop_button=pick,shop_extra=extra,shop_need=objection,shop_short=compact,shop_list_job=list_job}
end

