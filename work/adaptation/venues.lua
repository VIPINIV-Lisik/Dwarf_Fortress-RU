-- The name of a guildhall is assembled in English order by the game. Resolve
-- the profession using the actual list row or the selected site's building.
-- No stored names, occupations or zone properties are changed here.
return function(G)
local fields={
    MINER='шахтёров',WOODWORKER='мастеров по дереву',METALCRAFTER='чеканщиков',
    MASON='каменщиков',METALSMITH='металлургов',STONEWORKER='мастеров по камню',
    FISHERY_WORKER='рыбопромысловиков',FISHERMAN='рыбаков',FARMER='фермеров',
    PLANTER='земледельцев',RANGER='егерей',ANIMAL_CARETAKER='ветеринаров',
    ANIMAL_TRAINER='дрессировщиков',HUNTER='охотников',TRAPPER='ловчих',
    ANIMAL_DISSECTOR='препараторов животных',FURNACE_OPERATOR='плавильщиков',
    WEAPONSMITH='оружейников',ARMORER='бронников',BLACKSMITH='кузнецов',
    JEWELER='ювелиров',GEM_CUTTER='огранщиков',GEM_SETTER='инкрустаторов',
    CRAFTSMAN='ремесленников',WOODCRAFTER='резчиков по дереву',
    STONECRAFTER='камнерезов',LEATHERWORKER='кожевников',BONE_CARVER='косторезов',
    WEAVER='ткачей',CLOTHIER='портных',GLASSMAKER='стеклодувов',POTTER='гончаров',
    GLAZER='глазуровщиков',WAX_WORKER='восколеев',STRAND_EXTRACTOR='добытчиков нитей',
    CARPENTER='плотников',BOWYER='лучных мастеров',FISH_DISSECTOR='препараторов рыбы',
    FISH_CLEANER='чистильщиков рыбы',WOODCUTTER='лесорубов',CHEESE_MAKER='сыроваров',
    MILKER='дояров',COOK='поваров',THRESHER='молотильщиков',MILLER='мельников',
    BUTCHER='мясников',TANNER='дубильщиков',DYER='красильщиков',ENGRAVER='гравёров',
    HERBALIST='травников',BREWER='пивоваров',SOAP_MAKER='мыловаров',
    POTASH_MAKER='варщиков поташа',LYE_MAKER='варщиков щёлока',WOOD_BURNER='углежогов',
    SHEARER='стригалей',SPINNER='прядильщиков',PRESSER='прессовщиков',
    BEEKEEPER='пчеловодов',ENGINEER='инженеров',MECHANIC='механиков',
    SIEGE_ENGINEER='осадных инженеров',SIEGE_OPERATOR='артиллеристов',
    PUMP_OPERATOR='операторов насосов',DOCTOR='врачей',DIAGNOSER='диагностов',
    BONE_SETTER='костоправов',SUTURER='зашивателей ран',SURGEON='хирургов',
}
local short={
    WOODWORKER='мастеров дерева',STONEWORKER='каменотёсов',
    ANIMAL_DISSECTOR='препараторов',FISH_DISSECTOR='потрошителей рыбы',
    PUMP_OPERATOR='машинистов помп',WOODCRAFTER='резчиков дерева',
}
local function guild_label(token,tier,limit)
    local p=fields[token]
    if not p then return end
    local brief=short[token] or p
    local first
    if tier<0 then first='Зал '
    elseif tier==0 then first='Место встреч '
    elseif tier==1 then first='Зал гильдии '
    else first='Большой зал гильдии ' end
    local title=first..p
    if #title<=limit then return title end
    for _,s in ipairs(tier>=2 and {'Большой зал ','Зал '} or {'Зал '}) do
        if #s+#p<=limit then return s..p end
        if #s+#brief<=limit then return s..brief end
    end
    -- The smallest sidebar may have room only for the name of the craft.
    if #brief<=limit and first=='Зал ' then return G.cap(brief) end
end
local function number(n,a,b,c)
    local m=tonumber(n)
    return n..' '..(m%100>=11 and m%100<=14 and c or m%10==1 and a or (m%10>=2 and m%10<=4) and b or c)
end
-- DF appends the same suffix to names and counts. Keep user-supplied names
-- intact and translate only the separate assignment line of the zone.
local function squad_assignment(s,count)
    if count==1 then
        local name=s:match('^(.+) назначен$')
        if name then return 'Отряд «'..name..'»' end
    elseif count>1 then
        local n=s:match('^(%d+) отр%.$')
        if n and tonumber(n)==count then return number(n,'отряд','отряда','отрядов') end
    end
end
-- The sidebar truncates even a single squad at 22 letters plus dots.
-- Restore only a matching prefix from the assigned squad itself. Keep
-- aliases exactly as supplied and leave room for the controls at x=41.
local function full_squad_label(old,name)
    local prefix=old:match('^(.+)%.%.%.$')
    if not prefix or not name or #name<=#prefix or name:sub(1,#prefix)~=prefix
        or name:find('[%z\1-\31\127]') or #name>61 then return end
    if #name<=30 then return name end
    local rows=G.wrap(name,30)
    if #rows==2 and #rows[1]<=30 and #rows[2]<=30 and table.concat(rows,' ')==name then
        return rows[1],rows[2]
    end
end
local function occupancy(s)
    local n=s:match('^(%d+) назначен$')
    if n then return 'Назначено — '..n end
    n=s:match('^(%d+) на месте$')
    if n then return 'На месте — '..n end
    n=s:match('^(%d+) пациент$')
    if n then return number(n,'пациент','пациента','пациентов') end
end
local function people(s)
    if s=='Нет верующие' or s=='Нет верующих' or s=='Нет поклонники' then return 'Нет прихожан' end
    local n=s:match('^(%d+) верую') or s:match('^(%d+) поклонник') or s:match('^(%d+) worshipper')
    if n then return number(n,'прихожанин','прихожанина','прихожан') end
end
local function crew(s)
    local prefix,n=s:match('^(.-, )(%d+) рабоч')
    if not n then prefix,n=s:match('^(.-, )(%d+) работник') end
    if n then
        local count=number(n,'мастер','мастера','мастеров')
        if prefix:find('^Гильдии пока не') then return 'Гильдия пока не создана. В крепости '..count..'.' end
        return prefix..count
    end
    if s:find('^Гильдии пока не.-, мастеров нет') then return 'Гильдия пока не создана. В крепости нет таких мастеров.' end
end
local function sanctuary(s)
    local kind,rest=s:match('^(.+) to (.+)$')
    if not kind then kind,rest=s:match('^(.+) of (.+)$') end
    if kind=='Святыня' or kind=='Храм' or kind=='Храмовый комплекс' then
        return kind..' «'..rest..'»'
    end
end
local existing={
    ['meeting place']='место встреч',['место сбора']='место встреч',
    ['guildhall']='зал гильдии',['гильдия']='зал гильдии',
    ['grand guildhall']='большой зал гильдии',['большая гильдия']='большой зал гильдии',
    ['shrine']='святилище',['святыня']='святилище',
    ['temple']='храм',['temple complex']='храмовый комплекс',
}
local function presence(s)
    local name=G.lower(s):match('^have (.+)$')
    if name then
        name=name:gsub('^a ','')
        return 'Уже есть '..(existing[name] or name)
    end
end
local function for_zone(zone)
    if not zone or zone.location_id<0 or zone.site_id<0 then return end
    local site=df.world_site.find(zone.site_id)
    if not site then return end
    local id=zone.location_id
    if id<#site.buildings then
        local ab=site.buildings[id]
        if ab and ab.id==id then return ab end
    end
    for _,ab in ipairs(site.buildings) do if ab.id==id then return ab end end
end
local function draw(mi,scr,w,h,text,paint)
    if w<132 or h<39 or mi.help.open then return end
    local function focus(s) return dfhack.gui.matchFocusString('dwarfmode/'..s,scr) end
    local function field(x,y,limit,fn)
        local old=G.trim(text(x,y,limit))
        if old=='' then return end
        local val=fn(old)
        if val and #val<=limit then paint(x,y,old,val) end
    end
    local function guild(x,y,ab,limit,temples)
        if not ab then return end
        if df.abstract_building_guildhallst:is_instance(ab) then
            local c=ab.contents
            local val=guild_label(df.profession[c.profession],c.location_tier,limit)
            if val then field(x,y,limit,function() return val end) end
        elseif temples and df.abstract_building_templest:is_instance(ab) then
            field(x,y,limit,sanctuary)
        end
    end
    if mi.info.open and focus('Info/BUILDINGS/ZONES') then
        local a=mi.info.buildings
        local first=a.scrolling_position[0]
        local rows=a.list[0]
        -- This column moves with the width of the panel. Keep its original
        -- left edge or a repaint can leave the end of the old text visible.
        local function counter(y)
            local raw=text(41,y,math.min(80,w-41))
            local start=raw:find('[^ ]')
            if not start then return end
            local old=G.trim(raw)
            local val=occupancy(old)
            if val and #val<=22 then paint(40+start,y,old,val) end
        end
        for j=0,math.min(#rows-first-1,math.floor((h-17)/3)) do
            local z=rows[first+j]
            if z and df.building_civzonest:is_instance(z) then
                local y=11+3*j
                local count=#z.squad_room_info
                if count>0 then
                    field(13,y+1,55,function(s)
                        local label=squad_assignment(s,count)
                        if count==1 and label then
                            -- Unlike the zone sidebar, DF's summary can still show
                            -- the generated name after the squad has been renamed.
                            local id=z.squad_room_info[0].squad_id
                            local unit=id>=0 and df.squad.find(id)
                            if unit and unit.alias and unit.alias~='' and #unit.alias<=47 then
                                return 'Отряд «'..unit.alias..'»'
                            end
                        end
                        return label
                    end)
                else
                    counter(y)
                    counter(y+1)
                end
            end
        end
        return
    end
    if mi.info.open and focus('Info/BUILDINGS/LOCATIONS') then
        local a=mi.info.buildings
        local first=a.scrolling_position[1]
        local rows=a.list[1]
        for j=0,math.min(#rows-first-1,math.floor((h-17)/3)) do
            local z=rows[first+j]
            if z and df.building_civzonest:is_instance(z) then
                guild(13,12+j*3,for_zone(z),55,true)
            end
        end
        return
    end
    local selector=mi.location_selector
    if selector.open and focus('LocationSelector') then
        if selector.choosing_craft_guild or selector.choosing_temple_religious_practice then
            for j=0,9 do field(54,10+3*j,29,presence) end
        end
        if selector.choosing_craft_guild then
            local a=selector.valid_craft_guild_type
            for j=0,9 do
                local index=selector.scroll_position_guild+j
                if index>=#a then break end
                local val=guild_label(df.profession[a[index]],-1,29)
                if val then field(54,9+3*j,29,function() return val end) end
            end
        elseif not selector.choosing_temple_religious_practice then
            local a=selector.valid_ab
            for j=0,5 do
                local index=selector.scroll_position_location+j
                if index>=#a then break end
                guild(54,20+3*j,a[index],29,false)
            end
        end
    end
    if mi.bottom_mode_selected==3 and focus('Zone/Some') then
        local z=mi.civzone.cur_bld
        if z and #z.squad_room_info>1 then
            field(10,10,22,function(s) return squad_assignment(s,#z.squad_room_info) end)
        elseif z and #z.squad_room_info==1 then
            local old=G.trim(text(10,10,30))
            if old:find('%.%.%.$') then
                local id=z.squad_room_info[0].squad_id
                local unit=id>=0 and df.squad.find(id)
                -- The DFHack accessor returns the English gloss for a
                -- generated name. Rebuild only this squad's actual roots.
                local name=unit and (unit.alias~='' and unit.alias or G.generated_name(unit.name,true))
                local a,b=full_squad_label(old,name)
                if a and (not b or G.trim(text(10,11,30))=='') then
                    paint(10,10,old,a)
                    if b then paint(10,11,'',b,10,10) end
                end
            end
        elseif z then guild(10,10,for_zone(z),22,false) end
    end
    local details=mi.location_details
    if not details.open or not focus('LocationDetails') or details.context~=0 then return end
    local ab=details.selected_ab
    if not ab then return end
    if df.abstract_building_guildhallst:is_instance(ab) then
        guild(54,6,ab,59,false)
        field(54,7,60,crew)
    elseif df.abstract_building_templest:is_instance(ab) then
        field(92,14,30,people)
        field(54,7,60,function(s)
            local who=s:match('^Посвящается (.+)$')
            if who then return 'Божество — '..who end
        end)
    elseif df.abstract_building_hospitalst:is_instance(ab) then
        field(49,11,75,function(s)
            local label=G.lower(s):match('^вам нужно назначить (.+)$')
            local title=G.d.office['chief medical dwarf']
            if not label or not title then return end
            for _,variant in ipairs(G.labels('Chief Medical Dwarf',{'главный лекарь',title})) do
                if label:sub(1,#variant)==G.lower(variant) then
                    return 'Для работы лечебницы назначьте '..G.inflect(title,4)..'.'
                end
            end
        end)
    end
end
return {venue_draw=draw,guild_label=guild_label,venue_people=people,venue_crew=crew,sanctuary=sanctuary,
    squad_assignment=squad_assignment,full_squad_label=full_squad_label,zone_occupancy=occupancy}
end
