-- Main menu's testing arena. Work from visible labels and the matching
-- native choices. Never change arena settings, names, items or input fields.
return function(G)
local function years(n)
    local t=n%100
    if t<11 or t>14 then
        local u=t%10
        if u==1 then return n..' год' end
        if u>=2 and u<=4 then return n..' года' end
    end
    return n..' лет'
end

local function tree(a,w,h,text,paint)
    if a.editing_age or w<110 or h<12 then return end
    local x=w-57
    local old=text(x,6,math.min(15,w-x)):gsub(' +$','')
    local n,unit=old:match('^(%d+) ([^ ]+)$')
    if n and tonumber(n)==a.age and (unit=='year' or unit=='years' or unit=='лет' or unit=='год' or unit=='года') then
        local value=years(a.age)
        if #value<=w-x then paint(x,6,old,value) end
    end
end

-- Here "subterranean" identifies a temperature, not a kind of terrain.
local temperatures={
    [11]={'Драконий огонь','Драконье пламя'},
    [19]={'Подземелье','Как под землёй'},
    [20]={'Мороз','Лёгкий мороз'},
    [21]={'Ниже нуля','Сильный мороз'},
}
local function weather(w,h,text,paint)
    if w<66 or h<25 or text(5,9,6)~='Погода' then return end
    for y,pair in pairs(temperatures) do
        if text(26,y,19):gsub(' +$','')==pair[1] then paint(26,y,pair[1],pair[2]) end
    end
end

-- Only the arena chooser is ambiguous. Keep the two native ids and the
-- animal people's separate male and female descriptions.
local changed={ELK='вапити',GIANT_ELK='гигантский вапити',ELK_MAN='человек-вапити'}
local moose={MOOSE=true,['MOOSE, GIANT']=true,['MOOSE MAN']=true}
local function creature(r,c)
    local species=df.global.world.raws.creatures.all
    if r<0 or r>=#species then return end
    local raw=species[r]
    if c<0 or c>=#raw.caste then return end
    local caste=raw.caste[c]
    local id=raw.creature_id
    local name=changed[id]
    if id=='ELK_MAN' and caste.sex==0 then name='женщина-вапити' end
    return caste,name,raw
end
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local last,nlast
-- Keep all unrelated matches the game found. Rebuild only the two temporary
-- lists in the chooser, in native order, preserving each race/caste pair.
local function search(a)
    if not a.open or a.context~=0 or a.filter=='' then last=nil return end
    local races,castes=a.races_filtered,a.castes_filtered
    local q=fold(a.filter)
    if last==q and nlast==#races then return true end
    if #races~=#castes or #a.races_all~=#a.castes_all then return end
    last,nlast=q,#races
    if not q:find('[\128-\255]') then return true end
    local keep={}
    for i,r in ipairs(races) do
        local c=castes[i]
        keep[r]=keep[r] or {}
        keep[r][c]=true
    end
    local rs,cs={},{}
    local all=df.global.world.raws.creatures.all
    for i,r in ipairs(a.races_all) do
        local c=a.castes_all[i]
        local match=keep[r] and keep[r][c]
        if r>=0 and r<#all then
            local id=all[r].creature_id
            if changed[id] or moose[id] then
                local caste,name,raw=creature(r,c)
                if caste then
                    match=fold(name or caste.caste_name[0]):find(q,1,true)
                        or fold(changed[id] or raw.name[0]):find(q,1,true)
                end
            end
        end
        if match then rs[#rs+1]=r cs[#cs+1]=c end
    end
    local same=#rs==#races
    if same then
        for i,r in ipairs(rs) do
            if races[i-1]~=r or castes[i-1]~=cs[i] then same=false break end
        end
    end
    if not same then
        races:resize(#rs)
        castes:resize(#cs)
        for i,r in ipairs(rs) do races[i-1]=r castes[i-1]=cs[i] end
        a.scroll_position_creature=0
        nlast=#rs
    end
    return true
end
local function display(c,name)
    local s=G.cap(name or c.caste_name[0])
    if c.sex==0 or c.sex==1 then s=s..', '..string.char(12-c.sex) end
    return s
end
local function heading(a,w,text,paint)
    local c,name=creature(a.race,a.caste)
    if not c then return end
    local old=text(13,6,32):gsub(' +$','')
    local native=G.cap(c.caste_name[0])
    if native=='' or old:sub(1,math.min(8,#native))~=native:sub(1,8) then return end
    if not name and not old:find('...',1,true) and not a.tame then return end
    local label=display(c,name)
    if a.interaction>=0 and a.interaction<#a.interactions then
        label=label..', '..a.interactions[a.interaction].arena_name
    end
    if a.tame then label=label..' (приручено)' end
    if #label<=w-79 and text(45,6,math.max(0,#label-32)):match('^ *$') then
        paint(13,6,old,label)
    end
end
local function unit(a,w,h,text,paint,handlers)
    if w<112 or h<24 then return end
    heading(a,w,text,paint)
    if a.context~=0 then return end
    local pos=a.scroll_position_creature
    for y=16,h-6,3 do
        if pos<0 or pos>=#a.races_filtered or pos>=#a.castes_filtered then break end
        local c,name=creature(a.races_filtered[pos],a.castes_filtered[pos])
        if c and name then
            local value=display(c,name)
            local native=G.cap(c.caste_name[0])..', '
            local sex=dfhack.screen.readTile(13+#native,y,false)
            if sex and sex.ch==12-c.sex and text(13,y,#native)==native then
                paint(13,y,native..' ',value)
            end
        end
        pos=pos+1
    end
end

return {arena_tree=tree,arena_weather=weather,arena_years=years,
        arena_filter=search,arena_unit=unit}
end
