-- Squad uniform editor: compose the display string from the current native
-- selection. Never write back a translated material, colour or subtype.
return function(G)
local slots={[0]='armor','helms','pants','gloves','shoes','shields','weapons','ammo'}
local plain={[0]={'доспехи',4},{'головной убор',1},{'защита ног',2},{'защита рук',2},
    {'обувь',2},{'щит или баклер',1},{'оружие',3},{'боеприпасы',4}}
local choice={[1]='оружие на выбор бойца',[2]='оружие ближнего боя на выбор',[4]='оружие дальнего боя на выбор'}
local families={Leather='кожа',Metal='металл',Armor='металл',Wood='дерево',PlantFiber='растительное волокно',
                Silk='шёлк',Wool='пряжа',Yarn='пряжа',Bone='кость',Shell='панцирь'}
local gender={['шоссы']=4,['поножи']=4,['трусы']=4,['штаны']=4,['гамаши']=4,['порты']=4,
              ['доспехи']=4,['вуаль']=2,['плеть']=2,['кираса']=2,['цеп']=1,['лук']=1,['щит']=1}
local function agree(s)
    if gender[s] then return gender[s] end
    local h=s:match('([^ ]+)$') or s
    if gender[h] then return gender[h] end
    if h:match('[ая]$') then return 2 end
    if h:match('[оеё]$') then return 3 end
    if h:match('[иы]$') then return 4 end
    return 1
end
local function model(cat,name,plural,ad,flag)
    if not plain[cat] then return end
    if not name or name=='' then
        if cat==6 and flag~=0 then
            return choice[flag] or 'оружие',3
        end
        return table.unpack(plain[cat])
    end
    if cat==3 or cat==4 or cat==7 then name=plural or name end
    local g=agree(name)
    if ad and ad~='' then name=G.agree(ad,g)..' '..name end
    return name,g
end
local function describe(name,g,mat,tint)
    local s=name
    if mat and mat~='' then
        if mat=='растительное волокно' then s=name..' из растительного волокна'
        elseif mat=='пряжа' then s=name..' из пряжи'
        elseif mat=='дерево' or mat=='древесина' then s=G.agree('деревянный',g)..' '..name
        else s=G.material_name(mat,name,g) end
    end
    if tint and tint~='' then
        if tint=='красного дерева' then tint='цвета красного дерева' end
        if tint=='шартрёз' then tint='салатовый' end
        if tint:find('^цвета ') or tint=='экрю' then s=s..' '..tint
        else s=G.agree(tint,g)..' '..s end
    end
    return s
end
local function compact(s,name,g,mat,tint,cap)
    if #s<=cap then return s end
    if mat=='' and tint=='' and (name==choice[2] or name==choice[4]) then
        local short=(name==choice[2] and 'ближний' or 'дальний')..' бой, выбор бойца'
        if #short<=cap then return short end
    end
    s=s:gsub('растительного волокна','раст. волокна'):gsub('головной убор','голов. убор')
    if #s<=cap then return s end
    if mat~='' and s:find(' из ',1,true) then
        local t=describe(name,g,'',tint)..', '..mat
        if #t<#s then s=t end
    end
    if #s<=cap then return s end
    s=s:gsub('пузырчатый металл','пузырчатый мет.'):gsub('прозрачно%-синий металл','прозр.-синий мет.')
        :gsub('стерлинговое серебро','стерл. серебро'):gsub('висмутовая бронза','висм. бронза')
        :gsub('растительное волокно','раст. волокно'):gsub('цвета морской волны','морской волны')
        :gsub('цвета морской зелени','морской зелени'):gsub('цвета слоновой кости','слоновой кости')
    if #s<=cap then return s end
    -- Give priority to the type of the item in very long combinations.
    local alt=name
    if mat~='' then alt=alt..', '..mat end
    if tint~='' then alt=alt..', '..tint end
    if #alt<=cap then return alt end
    local remain=cap-#name
    if remain>7 then
        if mat~='' and tint~='' and remain>=12 then
            local share=math.floor((remain-4)/2)
            local function shorten(v,budget)
                if #v<=budget then return v end
                return v:sub(1,budget-1)..'.'
            end
            return name..', '..shorten(mat,share)..', '..shorten(tint,remain-share-4)
        end
        return alt:sub(1,cap-3)..'...'
    end
    if #s>cap then return s:sub(1,cap-3)..'...' end
    return s
end
local function label(cat,name,plural,ad,flag,mat,tint,cap)
    local body,g=model(cat,name,plural,ad,flag)
    if not body then return end
    local s=describe(body,g,mat,tint)
    if cap then return compact(s,body,g,mat or '',tint or '',cap) end
    return s
end
local function row(p,i,cap)
    local cat=p.cs_cat[i]
    if not slots[cat] or p.cs_it_spec_item_id[i]>=0 then return end
    local raw=df.global.world.raws
    local sub=p.cs_it_subtype[i]
    local def=raw.itemdefs[slots[cat]]
    local name,plural,ad
    if sub>=0 then
        if not def or sub>=#def then return end
        local item=def[sub]
        if not item then return end
        name,plural,ad=item.name,item.name_plural,item.adjective
        if name:find('[a-zA-Z]') then return end
    end
    local mat=''
    local token=p.cs_civ_mat[i]
    local mt,mg=p.cs_spec_mat[i],p.cs_spec_matg[i]
    if mt==0 and mg>=0 then
        if mg>=#raw.inorganics.all then return end
        mat=raw.inorganics.all[mg].material.state_name.Solid
    elseif mt>0 and mg>=0 then
        local info=dfhack.matinfo.decode(mt,mg)
        if not info or not info.material then return end
        mat=info.material.state_name.Solid
        if not mat or mat=='' or mat:find('[a-zA-Z]') then return end
    elseif token>=0 then
        mat=families[df.entity_material_category[token]]
        if not mat then return end
    elseif mt>=0 then return end
    local tint=''
    local k=p.cs_color_pattern_index[i]
    if k>=0 then
        local d=raw.descriptors
        if k>=#d.patterns or #d.patterns[k].colors~=1 then return end
        local col=d.patterns[k].colors[0]
        if col<0 or col>=#d.colors then return end
        tint=d.colors[col].name
    end
    return label(cat,name,plural,ad,p.cs_icp_flag[i],mat,tint,cap)
end
-- Unrestricted entries and specific subtypes can have identical captions.
-- "Перчатки" occurs twice in the same list. The separate entry opening
-- the specific-item picker has a negative type as well as a negative subtype.
local general={
    [0]={'броня','любая одежда или броня для тела'},
    {'головной убор','любой головной убор или шлем'},
    {'брюки','любая одежда или защита для ног'},
    {'перчатки','любые перчатки, варежки или рукавицы'},
    {'обувь','любая обувь или носки'},
    {'щиты и баклеры','любой щит или баклер'},
}
local function equipment_choices(p,w,h,text,paint)
    if p.cs_adding_specific_item or p.cs_setting_material or p.cs_setting_color_pattern then return end
    local x=w-121
    local cat=p.cs_adding_new_entry_category
    if cat<0 then
        local title=G.trim(text(x,21,24))
        local position=title:match('^Должность (%d+)$') or title:match('^Position (%d+)$')
        if position then paint(x,21,title,'Место в отряде № '..position) end
        local off=math.max(p.scroll_position_cs,0)
        for y=24,h-7,3 do
            if off>=#p.cs_assigned_item_number then break end
            if p.cs_assigned_item_number[off]>0 then
                local raw=G.trim(text(x+32,y,28))
                local n=raw:match('^(%d+) назначенные предметы$') or raw:match('^(%d+) assigned items$')
                if n and tonumber(n)==p.cs_assigned_item_number[off] then
                    local form=G.fort_count_form(n)
                    local word=({'предмет','предмета','предметов'})[form]
                    paint(x+32,y,raw,(form==1 and 'Назначен ' or 'Назначено ')..n..' '..word)
                end
            end
            off=off+1
        end
        return
    end
    local off=math.max(0,p.scroll_position_cssub)
    for y=24,h-7,3 do
        if off>=#p.cs_add_list_type or off>=#p.cs_add_list_subtype then break end
        local old=G.trim(text(x,y,66))
        local new
        if p.cs_add_list_type[off]>=0 and p.cs_add_list_subtype[off]<0 then
            local group=general[cat]
            if group and old==group[1] then new=group[2] end
            if cat==6 and off<#p.cs_add_list_flag and p.cs_add_list_flag[off]==1 and
                (old=='на выбор бойца, оружие' or old=='individual choice, weapon') then
                new=choice[1]
            end
        elseif off<#p.cs_add_list_is_foreign and p.cs_add_list_is_foreign[off] then
            -- Foreign refers to the type, not to the item's owner.
            new=old:gsub(' %(чужое%)$',' (иноземный образец)'):gsub(' %(foreign%)$',' (иноземный образец)')
        end
        if new and new~=old and #new<=66 then paint(x,y,old,new) end
        off=off+1
    end
end
-- Old fortresses can retain the original four routine labels. Translate
-- only complete preset labels in their own fields, never the saved names,
-- a partially typed name or the neighbouring "Done" button.
local routines={
    ['Не на службе']='Вне службы',['Off duty']='Вне службы',
    ['Учёба посменно']='Учения по сменам',['Staggered training']='Учения по сменам',
    ['Постоянная учёба']='Учения весь год',['Constant training']='Учения весь год',
    ['Готово']='Готовность',['Ready']='Готовность',
}
-- Keep names and nicknames as entered. Restore only a clipped native
-- forename/surname when its owner really occupies this position.
local function member_label(old,unit)
    local prefix=old:match('^(.+)%.%.%.$')
    if not prefix or not unit or unit.name.nickname~='' or unit.name.type~=0 then return end
    local native=dfhack.translation.translateName(unit.name,false)
    -- The Windows locale may classify high bytes of the DF alphabet
    -- as control characters. Restrict this check to the ASCII controls.
    if native:find('[%z\1-\31\127]') then return end
    local first,last=native:match('^([^ ]+) ([^ ]+)$')
    if not first or #first>14 or #last>14 then return end
    first,last=G.cap(first),G.cap(last)
    local label=first..' '..last
    if #label<=#prefix or label:sub(1,#prefix)~=prefix then return end
    if #label<=14 then return label end
    return first,last
end

local function squad_members(pane,w,h,text,paint)
    local n=pane.viewing_squad_index
    if not n or n<0 or n>=#pane.squad_id or pane.entering_cell_nickname or pane.entering_squad_nickname
        or text(w-18,21,9)~='К отрядам' then return end
    local id=pane.squad_id[n]
    local members
    local x=w-21
    for i=0,9 do
        local y=27+i*3
        if y+1>=h-10 then break end
        local old=text(x,y,14)
        if old:sub(-3)=='...' then
            if not members then
                members={}
                for _,u in ipairs(dfhack.units.getCitizens()) do
                    if u.military.squad_id==id then members[u.military.squad_position]=u end
                end
            end
            local one,two=member_label(old,members[i])
            if one and not two then
                paint(x,y,old,one)
            elseif two and not text(x,y+1,14):find('[^ ]') then
                paint(x,y,old,one)
                paint(x,y+1,'',two,x,y)
            end
        end
    end
end
local function equipment(p,scr,w,h,text,paint)
    if not p or not p.open then return end
    if p.customizing_equipment and dfhack.gui.matchFocusString('dwarfmode/Squads/Equipment/Customizing/Default',scr) then
        equipment_choices(p,w,h,text,paint)
    elseif p.setting_supplies and dfhack.gui.matchFocusString('dwarfmode/Squads/Equipment/Default',scr) then
        -- These buttons select a loadout, not a shortage in the fortress.
        for y=24,h-7,3 do
            if text(w-63,y,7)=='Нет еды' then paint(w-63,y,'Нет еды','Без еды') end
            if text(w-39,y,8)=='Нет воды' then paint(w-39,y,'Нет воды','Без воды') end
        end
    elseif p.setting_ammo and p.setting_ammo_new_type and dfhack.gui.matchFocusString('dwarfmode/Squads/Equipment/Default',scr) then
        for y=24,h-7,3 do
            local old=G.trim(text(w-125,y,56))
            local name=old:match('^(.+) %(чужое%)$') or old:match('^(.+) %(foreign%)$')
            if name and #name<=36 then paint(w-125,y,old,name..' (иноземный образец)') end
        end
    end
end
local function routine_draw(mi,scr,w,h,text,paint)
    if w<128 or h<44 or mi.help.open then return end
    equipment(mi.squad_equipment,scr,w,h,text,paint)
    if w<150 then return end
    if mi.squads.open and dfhack.gui.matchFocusString('dwarfmode/CustomSymbol',scr) then return end
    if mi.squads.open and dfhack.gui.matchFocusString('dwarfmode/Squads/Default',scr) then
        squad_members(mi.squads,w,h,text,paint)
    end
    local schedule=mi.squad_schedule
    if schedule.entering_routine_name then return end
    local function field(x,y,limit,prefix)
        local old=text(x,y,limit):gsub(' +$','')
        prefix=prefix or ''
        if old:sub(1,#prefix)~=prefix then return end
        local label=routines[old:sub(#prefix+1)]
        if label and #prefix+#label<=limit then paint(x,y,old,prefix..label) end
    end
    if dfhack.gui.matchFocusString('dwarfmode/Squads/EditingSchedule',scr) then
        field(w-46,24,44,'Правка режима — ')
        return
    end
    if mi.squads.open then
        for y=25,h-5,6 do field(w-26,y,24,'Режим — ') end
    end
    if not schedule.open or not dfhack.gui.matchFocusString('dwarfmode/Squads/Schedule',scr) then return end
    if schedule.editing_routines then
        for y=24,h-5,3 do field(w-148,y,20) end
    else
        for x=w-112,w-52,20 do field(x,21,19) end
    end
end
return {squad_member_label=member_label,uniform_label=label,uniform_row=row,routine_draw=routine_draw}
end

