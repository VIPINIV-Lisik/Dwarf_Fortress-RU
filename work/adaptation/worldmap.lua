-- Text specific to the regional map. All names, orders, locations and
-- ownership data stay in their native records. Only the captions change.
return function(G)
local peoples={
    ['Дварфийский']={'дварфы','дварфов'},['Дварфский']={'дварфы','дварфов'},
    ['Человеческий']={'люди','людей'},['Гоблинский']={'гоблины','гоблинов'},
    ['Эльфийский']={'эльфы','эльфов'},['Кобольдский']={'кобольды','кобольдов'},
    ['Кобольдовый']={'кобольды','кобольдов'},
}
local function strip(s)
    return (s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function title(s)
    s=G.english_label(strip(s)):gsub('^дварф некромант ','дварф-некромант '):gsub('^эльф некромант ','эльф-некромант ')
    s=s:gsub('^гоблин некромант ','гоблин-некромант '):gsub('^человек некромант ','человек-некромант ')
    return s
end
local function quotes(s)
    if s:sub(1,1)=='«' then return s end
    return '«'..s:gsub('«(.-)»','"%1"')..'»'
end
local function civ(s)
    local prefix,kind=s:match('^(.-), ([^,]+)$')
    prefix=(prefix or s):gsub('"([^"]+)"','«%1»')
    local race=peoples[G.cap(kind or '')]
    if race then return prefix..' ('..race[1]..')' end
    return (s:gsub('"([^"]+)"','«%1»'))
end
local function site(s)
    local place,adj,kind=s:match('^(.-), ([^ ]+) (.+)$')
    local race=adj and peoples[G.cap(adj)]
    if place and race then return place..' — '..G.uncap(kind)..' '..race[2] end
    return civ(s)
end
local function holder(s)
    local person=s:match('^У кого был — (.+)$') or s:match('^Владелец — (.+)$')
        or s:match('^Последний владелец: (.+)$') or s:match('^Last held by (.+)$')
    if person then return 'У кого был — '..title(person) end
    local loc=s:match('^Последнее место — (.+)$') or s:match('^Последний за (.+)$') or s:match('^Last in (.+)$')
    if loc then return 'Последнее место — '..strip(loc) end
    return s
end
local commands={
    {'Дипломатия at ','Переговоры — '},{'Diplomacy at ','Переговоры — '},{'Raid ','Набег на '},
    {'Совершить набег на ','Набег на '},{'Набег на ','Набег на '},
    {'Требовать дань от ','Потребовать дань — '},{'Требовать дань с ','Потребовать дань — '},
    {'Demand tribute from ','Потребовать дань — '},{'Demand Tribute from ','Потребовать дань — '},
    {'Потребовать дань — ','Потребовать дань — '},{'Запросить работников — ','Запросить работников — '},
    {'Take over ','Взять под контроль '},{'Take Over ','Взять под контроль '},
    {'Захватить власть ','Взять под контроль '},{'Взять под контроль ','Взять под контроль '},
    {'Разграбить ','Разграбить '},{'Разорить ','Разорить '},{'Захватить ','Захватить '},
    {'Исследовать ','Исследовать '},{'Занять ','Занять '},{'Напасть на ','Напасть на '},
}
local function mission(s,book)
    local name=s:match('^Вернуть (.+)$') or s:match('^Recover (.+)$')
    if name then
        if book and book~='' and not book:find('[a-zA-Z]') then return 'Вернуть '..quotes(book) end
        local n=strip(name)
        return 'Вернуть '..(n~=name and n or quotes(n))
    end
    for _,pair in ipairs(commands) do
        if s:sub(1,#pair[1])==pair[1] then return pair[2]..quotes(strip(s:sub(#pair[1]+1))) end
    end
    return s
end
-- A faction name can be a whole phrase. Keep it together and let a
-- generic noun carry the case. Leave an unrecognised clause to event_title.
local function named(s)
    if not s then return end
    s=strip(s)
    if s:find('[a-zA-Z]') or not s:find('^[А-ЯЁ«]') or s:find('[,;]') then return end
    return quotes(s)
end
local function march(s)
    local army=s:match('^[Tt]he army of (.+)$') or s:match('^[Аа]рмия (.+)$')
    if not army then return end
    local force,place=army:match('^(.-) marched on (.+)$')
    if not force then force,place=army:match('^(.-) двинулась на (.+)$') end
    if not force then force,place=army:match('^(.-) марширует по (.+)$') end
    local faction,site_name=named(force),named(place)
    if faction and site_name then return 'Армия '..faction..' двинулась на '..site_name end
end
local function rumor_sentence(v)
    local pre,raw='',v
    local year,x=v:match('^In (%d+), (.+)$')
    if year then pre,raw=year..' год. ',x end
    local army=march(raw)
    if army then return pre..army end
    local victim,where,who=raw:match('^(.-) был украден from (.-) by (.+)$')
    if not who then victim,where,who=raw:match('^(.-) was kidnapped from (.-) by (.+)$') end
    if who then
        return pre..'Похищение в поселении '..quotes(strip(where))..'. Жертва — '..title(victim)..', похититель — '..title(who)
    end
    local result=G.event_title and G.event_title(raw,false)
    if result and result~=raw and not result:find('[a-zA-Z]') then return pre..result end
    return v
end
local function news(s)
    local a={}
    for v,p in (s..'\1'):gmatch('(.-)([%.%!%?\1]+)') do
        if G.trim(v)~='' then a[#a+1]=rumor_sentence(G.trim(v))..p:gsub('\1','') end
    end
    return table.concat(a,' ')
end
local memo={}
local function adapt(where,box,width,translate,lines,setbox)
    local raw=lines(box)
    if not raw or memo[where]==raw then return end
    local source=G.clean(raw)
    if source~='' then
        local dst=translate(source)
        if dst and dst~='' and dst~=source then setbox(box,dst,width) end
    end
    memo[where]=lines(box) or raw
end
local function update(scr,lines,setbox)
    if scr.view_mode==7 or scr.view_mode==3 or scr.view_mode==8 then
        adapt('relic',scr.artifact_description,52,G.relic_description,lines,setbox)
    end
    if scr.view_mode==4 then adapt('rumor',scr.rumor_text,52,news,lines,setbox) end
end
return {world_text=update,world_clear=function() memo={} end,world_civ=civ,world_site=site,
        world_mission=mission,world_holder=holder,world_news=news}
end

