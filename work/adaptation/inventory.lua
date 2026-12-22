-- Only the visible label of an existing inventory option is replaced.
-- Each option retains its native hotkey, target, enabled state and colour.
return function(G)
local function fallback(s)
    return (s:gsub('^the ',''):gsub('^an? ',''):gsub('^water([ \t\r\n])','вода%1'):gsub('^water$','вода'))
end
local function accuse(s)
    local prefix,name,last=s:match('^([%+%*%-=]*)(.-)([%+%*%-=]*)$')
    name=name or s
    local v=G.inflect(name,4)
    if v==name then
        local first,tail=name:match('^(.-)( из .+)$')
        first=first or name
        local changed=G.inflect(first,4)
        if changed~=first then v=changed..(tail or '') end
        local coin,place=name:match('^(.- монета)( .*)$')
        if coin and coin:match('ая монета$') then v=coin:gsub('ая монета$','ую монету')..place end
        v=v:gsub('^шляпа ','шляпу '):gsub('^рукавица ','рукавицу '):gsub('^чашка ','чашку ')
            :gsub('^вода([ %[])','воду%1'):gsub('^вода$','воду')
    end
    return (prefix or '')..v..(last or '')
end
local verbs={['Осмотреть']='Осмотреть',['Выбросить']='Выбросить',['Снять']='Снять',
    ['Надеть']='Надеть',['Съесть']='Съесть',['Выпить']='Выпить',['Метнуть']='Метнуть',
    ['Опустошить']='Опустошить',['Взять']='Взять',['Наполнить']='Наполнить'}
local function action(s,title,container,liquid,packed)
    local v,name=s:match('^(.+) — (.+)$')
    if not name then return end
    if v=='Вместилище' then
        local pos=container or fallback(name)
        return (liquid and 'Перелить в ' or 'Убрать в ')..accuse(pos)
    end
    if v=='Дать имя' then return 'Дать имя предмету' end
    if not verbs[v] then return end
    if v=='Снять' and packed then v='Достать' end
    return v..' '..accuse(title or fallback(name))
end
local function title(s)
    local normal=G.cap(s)..'. Что сделать?'
    if #normal<=79 then return normal end
    return 'Действия — '..s
end
local reports={
    {'You take out ','Вы достаёте '},{'You put on ','Вы надеваете '},
    {'You take off ','Вы снимаете '},{'Вы снимаете ','Вы снимаете '},
    {'Вы надеваете ','Вы надеваете '},{'You wear ','Вы надеваете '},
    {'You drop ','Вы бросаете на землю '},{'You throw ','Вы бросаете '},
    {'You pick up ','Вы подбираете '},{'You eat ','Вы съедаете '},
    {'You drink ','Вы выпиваете '},{'You put ','Вы кладёте '},
}
local attached={['Верх тела']='на туловище',['Низ тела']='на поясе',['Голова']='на голове',
    ['Правая кисть']='на правой руке',['Левая кисть']='на левой руке',
    ['Правая ступня']='на правой ноге',['Левая ступня']='на левой ноге'}
local function settlement(s,short)
    local raw=s:match('^You receive (.+)') or s:match('^Вы receive (.+)') or s:match('^Вы получаете (.+)')
    if not raw then return end
    local goods=raw:match('^(.-)[ \t\r\n]*, чтобы завершить сделку%.$') or raw:match('^(.-) to conclude the transaction%.$')
    if not goods then return end
    local items={}
    for _,v in ipairs(G.words(goods:gsub(', and ',', '):gsub(' and ',', '),', ')) do
        local name=G.trim(v):gsub('^the ',''):gsub('^an? ','')
        local count,piece=name:match('^(%d+) (.+ монет[аы]s?)$')
        local label=G.supply_text(piece or name)
        if not label or label:find('[a-zA-Z]') then return end
        if count then label=label..' ['..count..']' end
        items[#items+1]=accuse(label)
    end
    if #items==0 then return end
    return (short and 'Вы получили ' or 'По сделке вы получили ')..G.list(items)..'.'
end
local function report(s,short)
    local payment=settlement(s,short)
    if payment then return payment end
    if s=='You have nothing left to fire.' or s=='Вы have nothing left to fire.' then return 'Боеприпасы закончились.' end
    local gear,body=s:match('^Вы закрепляете the (.+) to your (.+)%.$')
    if not gear then gear,body=s:match('^You strap the (.+) to your (.+)%.$') end
    if gear and attached[body] then
        local title=G.supply_text(gear) or gear
        if not title:find('[a-zA-Z]') then return 'Вы закрепляете '..accuse(title)..' '..attached[body]..'.' end
    end
    if s:sub(-1)~='.' then return end
    for _,pair in ipairs(reports) do
        if s:find(pair[1],1,true)==1 then
            local raw=s:sub(#pair[1]+1,-2)
            local pickup=pair[1]=='You pick up '
            local body,container=raw:match('^(.-) и кладёте в (.+)$')
            if not body then body,container=raw:match('^(.-) and put it in (.+)$') end
            if not body then body,container=raw:match('^(.-) into (.+)$') end
            local function item(v)
                v=v:gsub('^the ',''):gsub('^an? ',''):gsub('^your ','')
                return accuse(G.supply_text(v) or fallback(v))
            end
            local name=item(body or raw)
            local output=pair[2]..name
            if container then
                local suffix=' в '..item(container)
                if pickup and not short then output=output..' и кладёте' end
                if pickup and short then output='Вы убираете '..name end
                output=output..suffix
            end
            if not output:find('[a-zA-Z]') then return output..'.' end
        end
    end
end
G.inventory_report=report
local directions={['Запад']='З',['Север']='С',['Восток']='В',['Юг']='Ю',W='З',N='С',E='В',S='Ю',
    NW='СЗ',NE='СВ',SW='ЮЗ',SE='ЮВ'}
-- Single-letter directions are also keyboard keys in other contexts.
-- Limit the conversion to the column of bearings beside the map icons.
local function bearings(w,h,text,paint)
    if w<86 or h<32 then return end
    local rows={}
    local count=0
    for y=1,9 do
        local word=text(3,y,4):gsub(' +$','')
        if word:match('^[СЗЮВ][СЗЮВ][СЗЮВ]?$') then count=count+1 end
        if word:match('^[NWES]$') then rows[y]=word end
    end
    if count>0 then
        for y,word in pairs(rows) do paint(3,y,word,directions[word]) end
    end
end
local function ground(mi,scr,w,h,text,paint)
    local a=mi.adventure.option_list
    if not a.open or mi.view_sheets.open or mi.help.open or w<94 or h<35
        or not dfhack.gui.matchFocusString('dungeonmode/OptionList',scr) then return end
    local x=math.floor(w/2)-34
    if a.doing_pickup_amount then
        local y=h-17
        local prompt=text(x,y+1,60):gsub(' +$','')
        if prompt:find('^Pick up how many%?') or prompt:find('^Сколько под') then
            local idx=a.pickup_amount_index
            if idx>=0 and idx<#a.option then
                local opt=a.option[idx]
                if df.adventure_environment_pick_up_ground_itemst:is_instance(opt) and opt.item then
                    local title=G.owned_supply(opt.item,true)
                    if title and #title<=62 then paint(x,y,text(x,y,62):gsub(' +$',''),title) end
                end
            end
            paint(x,y+1,prompt,'Сколько подобрать? (0-'..a.pickup_amount_max..')')
        end
        return
    end
    if a.context~=0 then return end
    local header
    for y=h-11,math.max(1,h-60),-3 do
        if text(x,y,12)=='Что вы хотит' then header=y break end
    end
    if not header then return end
    local idx=a.scroll_position
    for y=header+3,h-8,3 do
        if idx>=#a.option then break end
        local opt=a.option[idx]
        local start=x+8+opt.depth
        local old=text(start,y,54):gsub(' +$','')
        local ru
        if df.adventure_environment_pick_up_ground_itemst:is_instance(opt) and opt.item then
            local name=G.owned_supply(opt.item,true)
            if name then ru='Подобрать '..accuse(name)
            elseif old:find('^Get ') then ru='Подобрать '..accuse(fallback(old:sub(5))) end
        else
            local dir=old:match('^Развести костёр %((.-)%)$')
            if dir and directions[dir] then ru='Развести костёр ('..directions[dir]..')' end
        end
        if ru and #ru<=54 then paint(start,y,old,ru) end
        idx=idx+1
    end
end
local function draw(mi,scr,w,h,text,paint)
    local a=mi.adventure.inventory
    if not a.open or mi.view_sheets.open or w<108 or h<37 then return end
    local bottom,edge=G.popup_limit(w,h,text,'inventory')
    if not bottom and (mi.help.open or not dfhack.gui.matchFocusString('dungeonmode/Inventory',scr)) then return end
    local base=math.floor(w/2)-44
    local x=base+6
    local header
    local list=a.context>=0 and a.context<=5 or a.context==10
    if not list and (bottom or a.context~=9 and a.context~=7) then return end
    for y=h-11,math.max(1,h-60),-3 do
        if text(base+82,y,6)=='Готово' then header=y break end
    end
    if not header then return end
    local raw=text(base,header,81):gsub(' +$','')
    local selected,fluid
    if list then
        if not raw:find('^Ваш инвентарь') and not raw:find('^Что вы хотите ') then return end
    elseif a.context==7 then
        if not a.context_item then return end
        local v=raw:match('^Where do you put (.+)%?$') or raw:match('^Куда положить (.+)%?$')
        selected=G.owned_supply(a.context_item,true) or v and fallback(v)
        if not selected then return end
        fluid=a.context_item:getType()==df.item_type.LIQUID_MISC
        local ru=(fluid and 'Куда перелить ' or 'Куда положить ')..accuse(selected)..'?'
        if #ru<=80 then paint(base,header,raw,ru) end
    else
        local s=raw:match('^Для чего вам (.+)%?$') or raw:match('^Что сделать с предметом (.+)%?$')
        if not s or not a.context_item then return end
        selected=G.owned_supply(a.context_item,true) or fallback(s)
        fluid=a.context_item:getType()==df.item_type.LIQUID_MISC
        local ru=title(selected)
        if #ru<=80 then paint(base,header,raw,ru) end
    end
    local ops=a.option_current
    local idx=a.scroll_position
    for y=header+3,h-8,3 do
        if idx>=#ops then break end
        local opt=ops[idx]
        local offset=opt.depth
        if offset<0 or offset>9 then offset=0 end
        local start=x+offset+2
        local length=base+84-start
        if bottom and y<=bottom then
            -- Above the buttons an item can extend past the left edge
            -- of the panel. Keep the labels of its own buttons out.
            local right=y<=bottom-8 and edge-1 or y==bottom-6 and edge+19 or edge+27
            length=math.max(0,math.min(length,right-start))
        end
        local key=text(start-2,y,2)
        if key:match('^[a-zA-Z] $') then
            local old=text(start,y,length):gsub(' +$','')
            local ru
            if list then
                if opt.item then
                    ru=G.owned_supply(opt.item,true)
                    if ru and old:find('^Полный бурдюк') then ru='полный '..ru end
                    if ru and old:find('^Пустой бурдюк') then ru='пустой '..ru end
                end
                local place=text(x,y+1,36):gsub(' +$','')
                local part=place:match('^Пристёгнут к (.+)$')
                if part and attached[part] then
                    paint(x,y+1,place,'Крепление '..attached[part])
                end
            else
                local container,packed=nil,false
                if df.adventure_environment_place_in_it_containerst:is_instance(opt) then
                    if opt.container then container=G.owned_supply(opt.container,true) end
                elseif df.adventure_option_remove_itemst:is_instance(opt) then
                    packed=not opt.invitem
                end
                ru=action(old,selected,container,fluid,packed)
            end
            if bottom and #old==length and text(start+length,y,1)~=' ' then ru=nil end
            if ru and old~='' and #old<=length and #ru<=length and not ru:find('[a-zA-Z]') then paint(start,y,old,ru) end
        end
        idx=idx+1
    end
    if bottom and text(edge+20,bottom-6,19)=='Не показыватьГотово' then
        -- At 67 lines the main menu's Done button runs straight into
        -- the tutorial checkbox. It becomes available when help closes.
        paint(edge+33,bottom-6,'Готово','      ')
    end
end
local function small_name(name,limit,short)
    if #name<=limit then return name end
    local tail=name:match(' %[%d+%]$') or ''
    if #tail>0 and limit>#tail+5 then
        name=name:sub(1,-#tail-1)
        limit=limit-#tail
    else tail='' end
    local v=name:gsub('бриллиантовой огранки','брилл. огранки'):gsub('инструмент «','«')
    v=v:gsub('^приготовленн(..) ','готов%1 ')
    if #v>limit then v=v:gsub(' огранки$',' огр.'):gsub('^крупный ','кр. '):gsub('^крупная ','кр. ') end
    if #v>limit then v=v:gsub('серебряная монета','монета из серебра'):gsub('серебряные монеты','серебр. монеты') end
    return short(v,limit)..tail
end
-- The character sheet expands the first level of a container. Its scroll
-- offset therefore differs from both unit.inventory and the inventory menu.
local function worn(v,w,h,text,paint,short)
    if w<113 or h<32 or #v.viewing_unid~=1 then return end
    local unit=df.unit.find(v.active_id)
    if not unit then return end
    local offset=v.scroll_position_inventory
    local index=0
    local function draw(item,depth)
        local y=18+(index-offset)*3
        index=index+1
        if y<18 or y+1>h-6 then return end
        local x=w-89+depth
        local n=39-depth
        local old=text(x,y,n):gsub(' +$','')
        if old=='' or old:sub(1,1)==' ' or (depth==1 and text(x-1,y,1)~=' ') then return end
        local raw=dfhack.items.getDescription(item,0)
        local decorated=dfhack.items.getDescription(item,0,true)
        local ru=G.owned_supply(item,old==raw)
        local prefix=old:gsub('%.%.%.$',''):gsub(' +$','')
        local match=raw:find(prefix,1,true)==1 or decorated:find(prefix,1,true)==1
        if ru and not match then
            -- The underlying translation can already have supplied an
            -- adjective or a metal for the item before the ends are clipped.
            match=ru:find(prefix,1,true)==1
            if not match then
                for part in prefix:gmatch('[^ ]+') do
                    if #part>=4 and (raw:find(part,1,true) or ru:find(part,1,true)) then
                        match=true
                        break
                    end
                end
            end
        end
        if ru and match then
            paint(x,y,old,small_name(ru,n-1,short))
        end
        if depth==0 then
            local place=text(x,y+1,36):gsub(' +$','')
            local part=place:match('^Пристёгнут к (.+)$')
            if part and attached[part] then paint(x,y+1,place,'Крепление '..attached[part]) end
        end
    end
    for _,k in ipairs(unit.inventory) do
        if 19+(index-offset)*3>h-6 then break end
        draw(k.item,0)
        for _,child in ipairs(dfhack.items.getContainedItems(k.item)) do
            draw(child,1)
        end
    end
end
local function contents(p,item,w,h,text,paint)
    local x=w-91
    local offset=p.scroll_position_item_contents
    local n=0
    for _,obj in ipairs(dfhack.items.getContainedItems(item)) do
        local y=24+3*(n-offset)
        n=n+1
        if y>=24 and y<=h-6 then
            local old=text(x,y,36):gsub(' +$','')
            local name=G.owned_supply(obj,true)
            if name and old~='' and old~=name and not old:find('^Вместилище') then
                local first,second=G.fit_pack_name(name,35)
                if second and y+1<h and not text(x,y+1,#second):find('[^ ]') then
                    local pen=dfhack.screen.readTile(x,y,false)
                    if pen then
                        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,second,false)
                        paint(x,y,old,first)
                    end
                elseif not second then paint(x,y,old,first) end
            end
        end
    end
end
local function weight(p,w,h,text,paint)
    if not p.open or w<114 or h<24 then return end
    local x=w-91
    for y=6,9 do
        -- The original unit glyph at byte 0xe2 looks like a Russian
        -- tonne abbreviation in this font. Retain the game's exact value.
        local old=text(x,y,29):match('^Вес: [<%d.,]+т')
        if old then paint(x,y,old,old:sub(1,-2)) end
    end
end
local function sheet(p,w,h,text,paint,short)
    if not p.open or #p.viewing_itid~=1 or w<114 or h<24 then return end
    local item=df.item.find(p.viewing_itid[0])
    if not item then return end
    weight(p,w,h,text,paint)
    contents(p,item,w,h,text,paint)
    local x=w-91
    local y=5
    local first=text(x,y,38):gsub(' +$','')
    if first=='' then y=6 first=text(x,y,38):gsub(' +$','') end
    local name=G.owned_supply(item,true)
    if first~='' and name and not first:find('^Владелец:') then
        paint(x,y,first,small_name(name,38,short))
    end
    local owner=text(x,6,40):gsub(' +$','')
    if owner:find('^Владелец:') and owner:find('%.%.%.$') then
        local who=owner:match('^(Владелец: [^,]+),')
        if who then paint(x,6,owner,who) end
    end
    for i=20,h-5,3 do
        local old=text(x,i,63):gsub(' +$','')
        local parent=old:match('^In (.+)$')
        if parent then
            local box=dfhack.items.getContainer(item)
            local target=box and G.owned_supply(box,true) or fallback(parent)
            local next='Вместилище — '..target
            if #next<=62 then paint(x,i,old,next) end
        end
    end
end
return {item_card_label=small_name,item_weight=weight,inventory_draw=draw,inventory_sheet=sheet,inventory_action=action,inventory_acc=accuse,worn_gear=worn,
    inventory_ground=ground,inventory_report=report,adventure_bearings=bearings}
end
