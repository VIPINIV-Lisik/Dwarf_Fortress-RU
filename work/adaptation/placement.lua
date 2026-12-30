-- Fortress construction controls. The range shown by DF can already be
-- truncated before the overlay runs, so read both examples from the selector.
return function(G)
local function example(req,raws,size)
    local sizes,examples=req.trigger_race_size,req.trigger_race_example
    if not sizes or not examples or #sizes==0 or #sizes~=#examples then return end
    local low,high=0,#sizes-1
    while low<=high do
        local mid=math.floor((low+high)/2)
        if sizes[mid]>size then high=mid-1 else low=mid+1 end
    end
    if high<0 then return end
    local id=examples[high]
    local raw=id>=0 and id<#raws and raws[id] or nil
    local word=raw and raw.name[0]
    local number='('..sizes[high]..')'
    if not word or word=='' then return number,number,number end
    return word,G.creature_form(word,2),number
end

local function bounds(req,raws)
    local p=req.plate_info
    local a,lower,an=example(req,raws,p.unit_min)
    local b,upper,bn=example(req,raws,p.unit_max)
    if not a or not b then return end
    if an==bn then
        local label=lower==an and 'Размер — '..an or 'Размер как у '..lower
        if #label<=42 then return label end
        return 'Размер — '..(#a<=33 and a or an)
    end
    local first='Размер от '..lower
    local last='до '..upper
    if #first>42 then first='Размер от '..an end
    if #last>42 then last='до '..bn end
    if #first+#last+1<=42 then return first..' '..last end
    return first,last
end

local function plate(req,raws,w,h,text,paint)
    if w<80 or h<42 then return end
    local flags=req.plate_info.flags
    local x=w-76
    if text(x+4,14,7)=='Вагонет' then
        local label=text(x+4,14,9)
        -- The last two native letters can lie over the next switch.
        paint(x+4,14,label=='Вагонетка' and label or 'Вагонет','Вагон.')
    end
    if flags.track and text(x+4,15,5)=='Масса' and text(x+24,15,2)=='to' then
        -- 0xE2 is the game's weight symbol (capital gamma) in CP437 but
        -- Russian т in CP866. Use the matching Г glyph in these two fields.
        for _,offset in ipairs({14,30}) do
            local old=text(x+offset,15,6)
            local label=old:gsub('(%d)т','%1Г'):gsub('Любой','любая')
            if label~=old then
                local style=old:find('[^ ]')
                paint(x+offset,15,old,label,x+offset+style-1,15)
            end
        end
        paint(x+24,15,'to','—')
    end
    if not flags.units then return end
    local old=text(x,24,42):gsub(' +$','')
    if not old:match('^Допустимо от ') and not old:match('^Range: ') then return end
    local first,last=bounds(req,raws)
    if not first then return end
    if last then
        if text(x,23,42):find('[^ ]') then return end
        paint(x,23,'',first,x,24)
    end
    paint(x,24,old,last or first)
end

local function draw(w,h,text,paint)
    local req=df.global.buildreq
    if req.building_type==df.building_type.Trap and req.building_subtype==df.trap_type.PressurePlate then
        plate(req,df.global.world.raws.creatures.all,w,h,text,paint)
    end
end

-- DF uses the same verbs for constructing a workshop and fitting a door.
-- Read the native job for this row, including after scrolling and sorting.
local fittings={
    Door={heading='Дверь',item='дверь',pending='Дверь будет снята'},
    Hatch={heading='Люк',item='люк',pending='Люк будет снят'},
    Chair={heading='Кресло',item='кресло',pick='кресло или трон',alternate='трон'},
    Bed={heading='Кровать',item='кровать'},
    Table={heading='Стол',item='стол'},
    Box={heading='Сундук',item='сундук',pick='сундук или кофр',alternate='кофр'},
    Cabinet={heading='Шкаф',item='шкаф'},
    Coffin={heading='Гроб',item='гроб',install=true},
    Slab={heading='Плита',item='надгробную плиту',install=true},
    Statue={heading='Статуя',item='статую',install=true},
    TractionBench={heading='Вытяжной стол',item='вытяжной стол'},
    Bookcase={heading='Книжный шкаф',item='книжный шкаф'},
    DisplayFurniture={heading='Витрина',item='витрину',pick='витрину или постамент',alternate='постамент'},
    OfferingPlace={heading='Место подношений',item='алтарь',install=true},
    Weaponrack={heading='Оружейная стойка',item='оружейную стойку'},
    Armorstand={heading='Доспешная стойка',item='доспешную стойку'},
    Cage={heading='Клетка',item='клетку'},
    Chain={heading='Привязь',item='привязь',pick='верёвку или цепь',alternate='цепь',tie=true},
    AnimalTrap={heading='Ловушка для зверей',item='ловушку для зверей',pick='ловушку для зверей'},
    Floodgate={heading='Шлюз',item='шлюз',install=true},
    GrateWall={heading='Решётка в стене',item='решётку',pick='решётку для стены',install=true},
    GrateFloor={heading='Решётка в полу',item='решётку',pick='решётку для пола',install=true},
    NestBox={heading='Гнездовье',item='гнездовой ящик'},
    Hive={heading='Улей',item='улей'},
}
local lever={heading='Рычаг',item='рычаг',pick='механизм для рычага',install=true,signal=true}
local pressure_plate={heading='Нажимная плита',item='нажимную плиту',
                      pick='механизм для нажимной плиты',install=true,signal=true}
local function trap_fitting(kind)
    if kind==df.trap_type.Lever then return lever end
    if kind==df.trap_type.PressurePlate then return pressure_plate end
end
local function fitting(b)
    if b:getType()==df.building_type.Trap then return trap_fitting(b.trap_type) end
    return fittings[df.building_type[b:getType()]]
end
local verbs={['Построить здание']='ConstructBuilding',['Снести здание']='DestroyBuilding'}

local function fitting_name(b,part,job)
    if not part.alternate then return part.item end
    -- A pedestal and a display case have the same generic building name
    -- while under construction. Use the actual chosen or installed item.
    local ref
    if job.job_type==df.job_type.ConstructBuilding and #job.items==1 then
        ref=job.items[0]
    elseif #b.contained_items==1 then
        ref=b.contained_items[0]
    end
    local raw=ref and ref.item and dfhack.items.getDescription(ref.item,0)
    if not raw and b.name=='' then raw=dfhack.buildings.getName(b) end
    if raw then
        local noun=G.lower(raw):match('([^ ]+)$')
        if noun==part.alternate then return noun end
        if part.tie and (noun=='верёвка' or noun=='веревка') then return 'верёвку' end
    end
    return part.item
end

function G.fitting_job(old,job)
    local verb=verbs[old]
    if not verb or not job or job.job_type~=df.job_type[verb] then return end
    local b=dfhack.job.getHolder(job)
    local part=b and fitting(b)
    if not part then return end
    local name=fitting_name(b,part,job)
    if verb=='DestroyBuilding' then return ((part.pending or part.tie) and 'Снять ' or 'Убрать ')..name end
    if part.tie then return 'Закрепить '..name end
    if name=='постамент' and b.name=='' then return 'Поставить постамент','Постамент' end
    return ((part.pending or part.install) and 'Установить ' or 'Поставить ')..name
end

-- The native plural suffix is attached to the last word of the animal
-- trap's name. Match the displayed material and preserve the group count.
local function trap_groups(req,x,h,text,paint)
    if not req.general_choices then return end
    local labels={}
    for _,choice in ipairs(req.choices) do
        local material=choice.compstr:match('^(.-) ловушка для зверейs$')
        if material then
            local one=G.item_name(material..' ловушка для зверей')
            local many=G.item_name(material..' ловушки для зверей')
            if one and many then labels[G.cap(one)]=G.cap(many) end
        end
    end
    for y=14,h-6,3 do
        local old=G.trim(text(x,y,36))
        local count=old:match(' %[%d+%]$') or ''
        local new=labels[old:sub(1,#old-#count)]
        if new and #new+#count<=36 then paint(x,y,old,new..count) end
    end
end

local function pick_fitting(w,h,text,paint)
    local req=df.global.buildreq
    local part=fittings[df.building_type[req.building_type]]
    if req.building_type==df.building_type.Trap then part=trap_fitting(req.building_subtype) end
    if not part or w<100 or h<20 then return end
    local old='Материалы для постройки: '..part.heading..'.'
    -- The chooser opens opposite the pointer on either side of the map.
    for _,x in ipairs({6,w//2-10}) do
        if G.trim(text(x,7,48))==old then
            local label=part.pick or part.item..' для установки'
            paint(x,7,old,'Выберите '..label..'.')
            if part==fittings.AnimalTrap then trap_groups(df.global.buildreq,x+7,h,text,paint) end
            return
        end
    end
end

-- Crop selectors name a species, while stock counters use plural raws.
-- Restrict replacements to the plant names actually present in harvest.
local crops={}
for id,many in pairs(G.d.harvest or {}) do
    if id:match('^PLANT/') then crops[many]=true end
end
for _,kind in ipairs({'natural_m','natural_f','natural_n'}) do
    for one,many in pairs(G.d[kind] or {}) do
        if crops[many] then crops[many]=G.cap(one) end
    end
end
local function farm(b,w,h,text,paint)
    if w<100 or h<42 or text(w-65,39,8)~='Удобрять'
        or text(w-65,40,12)~='каждый сезон' then return end
    local x=w-89
    for y=17,35,3 do
        local old=text(x,y,44):gsub(' +$','')
        local name=crops[old]
        if type(name)=='string' and #name<=44 then paint(x,y,old,name) end
    end
    -- The next checkbox starts after 23 cells. Never parse an incomplete
    -- fraction there: the last digit may already be outside this column.
    local amount=b.current_fertilization..'/'..b.max_fertilization
    local old='Количество: '..amount
    local label='Внесено поташа '..amount
    if #old<=23 and text(x-2,40,#old)==old then
        paint(x-2,40,old,#label<=23 and label or 'Поташ '..amount)
    end
end
-- The upper list includes requested exhibits. The lower list also
-- contains the furniture and follows the actual delivery order.
local function exhibits(b,v,x,h,text,paint)
    if h<46 or text(x+2,33,17)~='Выбрать экспонаты' then return end
    local offset=v.scroll_position_displayed_items
    for y=12,30,3 do
        if offset<0 or offset>=#b.displayed_items then break end
        local item=df.item.find(b.displayed_items[offset])
        local old=text(x+7,y+1,29):gsub(' +$','')
        if old=='Назначений' then paint(x+7,y+1,old,'Ожидает доставки')
        elseif old=='Выставлено на обозрение' then paint(x+7,y+1,old,'Экспонат выставлен') end
        G.statue_row(item,x+7,y,45,text,paint)
        offset=offset+1
    end
    -- This scrollbar counts screen rows, even between two item labels.
    -- The upper scrollbar counts whole exhibits instead.
    offset=math.max(v.scroll_position_item,0)
    for i=offset//3,#b.contained_items-1 do
        local y=43+3*i-offset
        if y>h-5 then break end
        G.statue_row(b.contained_items[i].item,x+6,y,35,text,paint)
    end
end
-- DF inserts the capitalized sheet heading, even in the middle of
-- instructions. Lowercase only the stock name of an unnamed plate.
local function plate_source(x,y,prefix,tail,text,paint)
    local old=prefix..pressure_plate.heading..tail
    if text(x,y,#old+1)==old..' ' then
        paint(x+#prefix,y,pressure_plate.heading,G.lower(pressure_plate.heading))
    end
end
local function access(v,w,h,text,paint)
    if w<100 or h<24 or v.viewing_bldid~=v.active_id then return end
    local b=df.building.find(v.active_id)
    if b and b:getType()==df.building_type.FarmPlot then
        return farm(b,w,h,text,paint)
    end
    local part=b and fitting(b)
    if not part then return end
    local x=w-96
    if v.linking_lever then
        if part.signal and v.linking_lever_bld_id==b.id then
            if part==pressure_plate and b.name=='' then
                plate_source(6,6,'Выберите постройку. Источник сигнала — ','.',text,paint)
                plate_source(12,12,'Место установки — ','',text,paint)
            end
            G.mechanism_row(df.item.find(v.linking_lever_mech_lever_id),12,11,38,text,paint)
            G.mechanism_row(df.item.find(v.linking_lever_mech_target_id),12,14,38,text,paint)
        end
        return
    end
    -- The links tab is permanent for signal sources. Targets acquire
    -- the same tabs when a mechanism is installed in them.
    if h>46 and not v.show_linked_buildings and
            (part.signal or text(x+1,42,19)=='Связанные постройки') then
        local offset=math.max(v.scroll_position_item,0)
        for i=offset//3,#b.contained_items-1 do
            local y=46+3*i-offset
            if y>h-5 then break end
            G.mechanism_row(b.contained_items[i].item,x+6,y,38,text,paint)
        end
    end
    if part==fittings.Statue and h>45 and #b.contained_items==1 then
        G.statue_row(b.contained_items[0].item,x+6,43,48,text,paint)
    elseif part==fittings.DisplayFurniture then
        exhibits(b,v,x,h,text,paint)
    end
    local status=G.trim(text(x,11,38))
    if status=='Назначено к сносу' then
        local job=#b.jobs>0 and b.jobs[0]
        if not job or job.job_type~=df.job_type.DestroyBuilding then return end
        local action=part.tie and 'Нужно снять ' or 'Нужно убрать '
        paint(x,11,status,part.pending or action..fitting_name(b,part,job))
        local state=G.trim(text(x,13,38))
        if state=='Снос неактивен' then paint(x,13,state,'Работа ещё не начата')
        elseif state=='Снос приостановлен.' then paint(x,13,state,'Работа приостановлена') end
        if text(x+2,16,15)=='Прекратить снос' then
            paint(x+2,16,'Прекратить снос',part.pending and 'Отменить снятие' or 'Отменить задачу')
        end
        return
    end
    if part==fittings.AnimalTrap and status=='Желаемая приманка: Ничего' then
        paint(x,11,status,'Приманка не выбрана')
    end
    -- A closed door can still be passable. Only the access flag matters.
    if not part.pending then return end
    local denied=b.door_flags.forbidden
    if denied and status=='Под запретом' then paint(x,11,status,'Проход запрещён')
    elseif not denied and status=='Проходима' then paint(x,11,status,'Проход разрешён') end
end

-- "Cage" is also a standalone building. Only expand the cage trap in the
-- active right-hand submenu. Use its live position, not the bound key.
local function building_menu(m,w,h,text,paint)
    if #m.page==0 then return end
    local p=m.page[#m.page-1]
    if p.page_status~=0 or p.number_of_columns~=1 or p.scroll_position~=0 then return end
    for j,b in ipairs(p.bb_button) do
        if b.type==df.building_type.Trap and b.subtype==df.trap_type.CageTrap
            and b.hotkey==df.interface_key.HOTKEY_BUILDING_TRAP_CAGE then
            local x=w//2-m.total_width//2+1+m.total_width-p.column_width
            local y=p.last_main_sy+4+j*3
            if x>=0 and x+17<=w and y<h and G.trim(text(x,y,17))=='Клетка' then
                paint(x,y,'Клетка','Ловушка с клеткой')
            end
            return
        end
    end
end

-- Ordinary and magma-powered furnaces share three English labels. Look up
-- the action in the current scroll window, independently of its key binding.
local furnaces={
    HOTKEY_BUILDING_FURNACE_SMELTER_LAVA={'плавильня','магмовая плавильня'},
    HOTKEY_BUILDING_FURNACE_GLASS_LAVA={'стеклоплавильня','магмовая стеклоплавильня'},
    HOTKEY_BUILDING_FURNACE_KILN_LAVA={'печь для обжига','магмовая печь для обжига'},
}
local function building_keys(s,w,h,text,paint)
    if s.current_mode~=3 or s.keybinding_selected_category~=2 or w<110 then return end
    local keys=s.keybinding_key[s.keybinding_selected_category]
    local first=s.keybinding_scroll_position_key
    if first<0 then return end
    for y=7,h-6,3 do
        local i=first+(y-7)//3
        if i>=#keys then break end
        local labels=furnaces[df.interface_key[keys[i]]]
        if labels then
            local old=text(27,y,54):gsub(' +$','')
            if old=='Строительство — '..labels[1] then
                paint(27,y,old,'Строительство — '..labels[2])
            end
        end
    end
end

-- Map point names occupy their own row above these generated lines.
-- A name typed by the player may itself start with "Hotkey:".
local function recenter_labels(w,h,text,paint)
    if w<84 then return end
    local x=w-78
    -- At 68 rows the eighth slot has its position at 56 and key at 57.
    -- Leave the native footer alone and keep the user name above each pair.
    for y=14,h-12,6 do
        local row=text(x,y,43):gsub(' +$','')
        local z,loc=row:match('^Recenter to elevation (%-?%d+), (.+)$')
        if z then
            local a,b=loc:match('(%d+), *(%d+)$')
            if a then
                paint(x,y,row,'Высота '..z..', координаты '..a..', '..b)
            else
                paint(x,y,row,'Высота '..z..', '..loc:gsub('^position ','позиция '))
            end
        end
        local old=text(x,y+1,43):gsub(' +$','')
        local key=old:match('^Hotkey: (.+)$')
        if key then paint(x,y+1,old,'Клавиша — '..key) end
    end
end

-- These labels share dictionary keys with other screens. Only repaint a
-- complete match in its native slot, leaving other uses and hotkeys alone.
local function compact_labels(scr,w,h,text,paint)
    if w<128 or h<37 then return end
    local function replace(x,y,old,new)
        if text(x,y,#old)==old then paint(x,y,old,new) end
    end
    local focus=dfhack.gui.matchFocusString
    if focus('title/Default',scr) then
        for y=h-30,h-26 do
            replace(w//2+23,y,'Готово',' ОК')
        end
    elseif focus('dwarfmode/Info/LABOR/WORK_DETAILS/Details',scr) then
        replace(38,11,'Готово',' ОК')
        replace(38,13,'Готово',' ОК')
    elseif focus('dwarfmode/ViewSheets/UNIT',scr) then
        -- Graphic tabs draw the same caption twice, one half per row.
        local function tab(x,y,old,new)
            if text(x,y,#old)~=old then return end
            if text(x,y+1,#old)==old then
                paint(x,y,old,new,nil,nil,'top')
                paint(x,y+1,old,new,nil,nil,'bottom')
            else
                paint(x,y,old,new)
            end
        end
        tab(w-76,15,'Здоровье','Здор.')
        if focus('dwarfmode/ViewSheets/UNIT/Personality',scr) then
            tab(w-61,17,'Потребности','Нужды')
        elseif focus('dwarfmode/ViewSheets/UNIT/Thoughts',scr) then
            tab(w-77,17,'Воспоминания','Память')
        elseif focus('dwarfmode/ViewSheets/UNIT/Labor',scr) then
            tab(w-56,17,'Рабочие животные','Животные')
        end
        -- All unit sheets share this header. The portrait covers its left edge.
        local start=text(w-87,9,14):find('Без задания',1,true)
        if start then
            local x=w-88+start
            local left=math.max(w-84,x+2)
            paint(x,9,'Без задания',string.rep(' ',left-x)..'Нет дел')
        end
    end
end
return {compact_labels=compact_labels,placement_draw=draw,plate_range=bounds,plate_labels=plate,building_keys=building_keys,
    recenter_labels=recenter_labels,pick_fitting=pick_fitting,access_panel=access,building_menu=building_menu}
end
