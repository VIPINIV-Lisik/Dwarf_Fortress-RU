-- Presentation strings in the adventurer's log. Only the cached display fields are used.
return function(G)
local months={}
local f=assert(io.open('df-ru/dates.txt','rb'))
for l in f:lines() do
    local en,ru=l:match('^M\t([^\t]+)\t([^\r\n]+)')
    if en then months[en]=ru end
end
f:close()
local function date(d,m,y)
    return d..' '..(months[m] or m)..' '..y..'-го года'
end
local known={
    ['This is common knowledge where you are from.']='В родных краях об этом знают все.',
    ['Это общее знание, откуда вы.']='В родных краях об этом знают все.',
    ['Вы знакомы с his рождения.']='Вы знаете его с рождения.',
    ['Вы знакомы с her рождения.']='Вы знаете её с рождения.',
    ['Вы знакомы с its рождения.']='Вы знакомы с самого рождения.',
    ['You have known this person your entire life.']='Вы знакомы всю жизнь.',
    ['You have known each other your entire lives.']='Вы знакомы с детства.',
    ['You worship this figure.']='Вы почитаете это божество.',
    ['You have recently encountered one of these creatures.']='Недавно вам встречалось такое существо.',
    ['You have encountered these creatures in the past but not recently.']='Когда-то вы встречали таких существ.',
    ['You have not encountered one of these creatures.']='Вам ещё не встречались такие существа.',
    ['Reputation:']='Репутация',['Mountain']='Горы',['Mountains']='Горы',
    ['Glacier']='Ледник',['Tundra']='Тундра',['Taiga']='Тайга',
    ['Badlands']='Бесплодные земли',['Rocky Wasteland']='Каменистая пустошь',
    ['Tropical Ocean']='Тропический океан',['Temperate Ocean']='Умеренный океан',
    ['Arctic Ocean']='Полярный океан',
    ['Dark Ямы']='Тёмные ямы',['Dark ямы']='Тёмные ямы',['Dark Pits']='Тёмные ямы',
    ['Dark Крепость']='Тёмная крепость',['Dark Fortress']='Тёмная крепость',
    ['Mysterious Логово']='Таинственное логово',['Таинственное Логово']='Таинственное логово',
    ['Возможный товарищ']='Возможный соратник',['Site Government']='Власти поселения',['Site government']='Власти поселения',
    ['Civilization']='Цивилизация',['Local Government']='Местная власть',
    ['Secret society']='Тайное общество',['Military order']='Военный орден',
    ['Monastic order']='Монашеский орден',['Religious order']='Религиозный орден',
    ['Religion']='Религия',['Guild']='Гильдия',['Temple']='Храм',['Bandit group']='Шайка разбойников',
    ['Temperate Grassland']='Луга умеренного пояса',['Temperate Savanna']='Саванна умеренного пояса',
    ['Temperate Shrubland']='Кустарники умеренного пояса',['Tropical Grassland']='Тропические луга',
    ['Tropical Savanna']='Тропическая саванна',['Tropical Shrubland']='Тропические кустарники',
}
local function rank(role,group)
    if role=='один из' or role=='one of' then
        group=group:gsub(' вместе с вами$',''):gsub(' with you$','')
        return 'Вы оба состоите в группе «'..group..'».'
    end
    local boss=group:match(' и ваш командир$') or group:match(' and your commander$')
    if boss then
        group=group:sub(1,-#boss-1)
        return 'Ваш командир. '..G.cap(role)..' («'..group..'»).'
    end
    return G.cap(role)..' («'..group..'»).'
end
local nations={
    ['Дварфийский']='Дварфы',['Гоблинский']='Гоблины',['Эльфийский']='Эльфы',
    ['Человеческий']='Люди',['Кобольдский']='Кобольды',
}
local function deity(race)
    local species=G.lower(race)
    -- Only a known noun phrase in normal sentence case is a species.
    -- Keep proper names, including custom multi-word titles, verbatim.
    local label=race==G.cap(species) and G.cases[species] and G.inflect(species,2)
    if label and label~=species then
        return 'Божество в облике '..label..'.'
    end
    return 'Божество в облике «'..race..'».'
end
local function habitat(s)
    local places=s:gsub(', and ',' и '):gsub(' and ',' и ')
    local caption=places~=s and 'Места обитания — ' or 'Место обитания — '
    return caption..places..'.'
end
local offices={['барон']=true,['баронесса']=true,['граф']=true,['графиня']=true,
    ['герцог']=true,['герцогиня']=true,['король']=true,['королева']=true}
local function event(t)
    local s=G.clean(t)
    if known[s] then return known[s] end
    s=s:gsub('This event occurred on the ','Это случилось '):gsub('Дата события — ','Это случилось ')
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+) в (%d+)',date)
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+) in (%d+)',date)
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+) of (%d+)',date)
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+)',function(d,m) return d..' '..(months[m] or m) end)
    s=s:gsub('This is common knowledge where you are from%.','В родных краях об этом знают все.')
    s=s:gsub('Вы знакомы с his рождения%.','Вы знаете его с рождения.')
    s=s:gsub('Вы знакомы с her рождения%.','Вы знаете её с рождения.')
    s=s:gsub('^Это (.-) of (.-)%.$',rank)
    s=s:gsub('^This is the (.-) of (.-)%.$',rank)
    s=s:gsub('^This creature can be found in (.-)%.$',habitat)
    s=s:gsub('^This creature lives in (.-)%.$',habitat)
    s=s:gsub('^This site is the capital of (.-)%.$','Столица цивилизации «%1».')
    s=s:gsub('^This site is controlled by (.-)%.$','Под властью сообщества «%1».')
    s=s:gsub('^This site is a fortress of (.-)%.$','Крепость сообщества «%1».')
    s=s:gsub('^(.+) божество$',deity)
    s=s:gsub('^This is a (.-)%.$','Это %1.')
    s=s:gsub('^This is (.-)%.$','Это %1.')
    local role,site=s:match('^Это ([^,]+), (.+)%.$')
    if role and offices[role] then return G.cap(role)..' ('..site..').' end
    s=s:gsub("^(.+)'s присутствие in (.+)$",'%1 замечен в %2')
    s=s:gsub("^(.+)'s presence in (.+)$",'%1 замечен в %2')
    s=s:gsub('^(.+) замечен в (.+)$','%1. Место встречи — %2')
    s=s:gsub('^Located in ','Место — '):gsub('^Formerly ','В прошлом — ')
    s=s:gsub('^Member of ','Участие в группе — '):gsub('^Ruler of ','Во главе государства — ')
    s=s:gsub('^Reputation:','Репутация'):gsub('^Possible comrade','Возможный соратник')
    return s
end
local collections={
    {'adventure_log_event','scroll_position_events'},
    {'histfig_entry','scroll_position_people'},
    {'entity_entry','scroll_position_entities'},
    {'site_entry','scroll_position_sites'},
    {'subregion_entry','scroll_position_subregions'},
    {'bestiary_entry','scroll_position_bestiary'},
    {'artifact_entry','scroll_position_artifacts'},
    {'agreement_entry','scroll_position_agreements'},
}
local catalogue={}
for _,v in pairs(G.d.species_intro or {}) do catalogue[v]=true end
local function box(item,cap,setbox,kind)
    local b=item.main_text_box
    local data=b.text
    if not data or #data==0 then return end
    local source,items,changed={}, {}, false
    for _,v in ipairs(data) do
        if not v then return end
        source[#source+1]=v.value
    end
    local rawbox=table.concat(source,'\n')
    -- A save can retain an earlier description even after the RAW text
    -- changes. Only replace a complete, recognised first paragraph.
    if kind=='bestiary_entry' and G.d.species_intro then
        local first=rawbox:match('^(.-)\n\n') or rawbox
        local original=G.clean(first)
        local full=G.bestiary_wapiti(item,original) or G.d.species_intro[original] or original
        -- The index draws just three description rows. Keep the unabridged
        -- paragraph in the RAW and the unit's own description.
        local intro=(G.d.species_brief and G.d.species_brief[full]) or full
        -- Some original Russian cards contain an isolated two-word line
        -- even when the complete text fits on two rows. Rewrap only a
        -- recognized introduction, leaving custom entries intact.
        local middle=first:match('[^\n]\n([^\n]+)\n[^\n]')
        local uneven=middle and #middle<16 and catalogue[original]
            and table.concat(G.wrap(intro,cap),'\n')~=first
        if original~=intro or uneven then
            rawbox=intro..rawbox:sub(#first+1)
            changed=true
        end
    end
    -- Only civilisation entries have a stand-alone race adjective in the
    -- second field. Avoid changing the same words in names or prose.
    if kind=='entity_entry' then
        local first,race=rawbox:match('^([^\n]+)\n\n([^\n]+)')
        if nations[race] then
            local label=first=='Власть поселения' and 'Власти поселения' or first
            rawbox=label..'\n\n'..nations[race]..rawbox:sub(#first+#race+3)
            changed=true
        end
    end
    -- In the bestiary the original wrapping can leave a one-word line
    -- between the first and last lines of a short description.
    local reflow=kind=='bestiary_entry' and rawbox:match('[^\n]\n[^ \n]+\n[^\n]')
    if not changed and not reflow and not rawbox:find('[A-Za-z]')
        and not rawbox:find('Таинственное Логово',1,true) and not rawbox:find('Это [^,\n]+, ') and not rawbox:find(' божество',1,true) and not rawbox:find('Это общее знание',1,true) then return end
    for part in (rawbox..'\n\n'):gmatch('(.-)\n\n') do
        local raw=G.clean(part)
        local text=event(raw)
        if reflow and part:find('\n',1,true) and not raw:find('[A-Za-z]') then
            if table.concat(G.wrap(text,cap),'\n')~=part then changed=true end
        elseif text==raw and part:find('\n',1,true) then
            text=part:gsub('[^\n]+',event)
            raw=part
        end
        if text~=raw then changed=true end
        items[#items+1]=text
    end
    if changed then setbox(b,table.concat(items,'\n\n'),cap) end
end
local function handle(scr,setbox)
    for _,pair in ipairs(collections) do
        local entries=scr[pair[1]]
        local start=math.max(0,scr[pair[2]]-1)
        for i=start,math.min(#entries-1,start+23) do
            local item=entries[i]
            if item then
                if pair[1]=='adventure_log_event' then
                    local name=item.p_list_name
                    local title=item.p_list_box.text
                    if #title>0 then
                        local t={}
                        for _,w in ipairs(title) do t[#t+1]=w.value end
                        local full=G.clean(table.concat(t,' '))
                        if #full>0 then name=full end
                    end
                    if name:find('[A-Za-z]') then
                        local v=event(name)
                        if v~=name then
                            item.p_list_name=v
                            if #title>0 or #v>49 then setbox(item.p_list_box,v,49) end
                        end
                    end
                end
                box(item,51,setbox,pair[1])
            end
        end
    end
end
return {log=handle,log_event=event}
end

