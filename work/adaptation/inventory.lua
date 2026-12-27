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
-- DF uses the same "Eat" menu command for food and equipment. For an
-- inedible object the resulting event is "You lick the ...". Its contents
-- have separate options, even for the water in a carried flask.
local gear={WEAPON=true,SHIELD=true,ARMOR=true,HELM=true,GLOVES=true,SHOES=true,PANTS=true,
            FLASK=true,BACKPACK=true,QUIVER=true,AMMO=true,COIN=true}
local function action(s,title,container,liquid,packed,kind)
    local v,name=s:match('^(.+) — (.+)$')
    if not name then return end
    if v=='Вместилище' then
        local pos=container or fallback(name)
        return (liquid and 'Перелить в ' or 'Убрать в ')..accuse(pos)
    end
    if v=='Дать имя' then return 'Дать имя предмету' end
    if not verbs[v] then return end
    if v=='Снять' and packed then v='Достать' end
    if v=='Съесть' and gear[kind] and not liquid then v='Лизнуть' end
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
    {'You lick the ','Вы облизываете '},{'Вы облизываете ','Вы облизываете '},
    {'Вы пробуете на язык ','Вы облизываете '},
}
local attached={['Верх тела']='на туловище',['Низ тела']='на поясе',['Голова']='на голове',
    ['Правая кисть']='на правой руке',['Левая кисть']='на левой руке',
    ['Правая ступня']='на правой ноге',['Левая ступня']='на левой ноге'}
local grip={['левая кисть']='левой рукой',['правая кисть']='правой рукой',
    ['left hand']='левой рукой',['right hand']='правой рукой',
    ['левая рука']='левой рукой',['правая рука']='правой рукой'}
local function slot(place,raw,item)
    if place=='Верх тела' or place=='верх тела' then return 'Верхняя часть тела' end
    if place=='Низ тела' or place=='низ тела' then return 'Нижняя часть тела' end
    local part=place:match('^Пристёгнут к (.+)$')
    if part and attached[part] then return 'Крепление '..attached[part] end
    local stuck=place:match('^Застрял в (.+)$') or place:match('^Stuck in (.+)$')
    local inside=stuck or place:match('^In (.+)$')
    if not inside then return end
    local name=G.encounters.body(G.lower(inside))
    if not name then return end
    local site=G.inflect(name,6)
    local prep=site:find('^втор') and 'во ' or 'в '
    if not stuck then return G.cap(prep)..site end
    if not raw and item then raw=dfhack.items.getDescription(item,0) end
    local _,gender=G.item_name(raw or '')
    local verb=({'Застрял','Застряла','Застряло','Застряли'})[gender]
    if verb and site~=name then
        local label=verb..' '..prep..site
        if #label<=38 then return label end
    end
    return 'В ране ('..name..')'
end
-- DF can draw the entire material name past the inventory column. Erase
-- that tail only if every cell belongs to this exact item.
local function source_width(x,y,old,limit,text,...)
    if #old<limit then return old end
    for i=1,select('#',...) do
        local name=select(i,...)
        if name and #name>limit and #name<=82 and name:sub(1,limit)==old
            and text(x,y,#name)==name then return name end
    end
    return old
end
local function burden(s)
    -- Both occurrences of 0xe2 are the game's weight symbol. In our font
    -- it reads as the Cyrillic abbreviation for tonnes. Keep the ratio.
    local a,b=s:match('^Груз: ([<%d.,]+)т/([<%d.,]+)т$')
    if a then return 'Груз: '..a..' из '..b end
end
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
    s=s:gsub('^Вы pick up ','You pick up '):gsub('^Вы drop ','You drop ')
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
            local held,hand=raw:match('^(.-) with your (.+)$')
            local how=hand and grip[G.lower(hand)]
            if pickup and how then raw=held else how=nil end
            local body,container=raw:match('^(.-) и кладёте в (.+)$')
            if not body then body,container=raw:match('^(.-) and put it in (.+)$') end
            if not body then body,container=raw:match('^(.-) into (.+)$') end
            local function item(v)
                v=v:gsub('^the ',''):gsub('^an? ',''):gsub('^your ','')
                return accuse(G.supply_text(v) or fallback(v))
            end
            local name=item(body or raw)
            local output=pair[2]..(how and how..' ' or '')..name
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
-- A newly opened log can display the parent's words while the preview is
-- still empty. Replace only complete lines that agree with their own event.
-- The HUD is centred and the journal is left aligned, even for the same row.
local function item_event(row)
    local raw=row and row.parent and row.parent.text
    if raw and #raw<=96 and (raw:find('^You drop ') or raw:find('^You pick up ')) then return raw end
end
local function rendered_event(old,raw,limit)
    if not (old:find('^Вы drop ') or old:find('^Вы pick up ') or old:find('^You drop ') or old:find('^You pick up ')) then return end
    local value=report(raw,false)
    if value and #value<=limit and report(old,false)==value then return value end
end
function G.inventory_feedback(upper,log,w,h,text,paint)
    if w<110 or h<36 then return end
    local x=math.floor(w/2)-49
    local raw=#upper==1 and item_event(upper[0])
    if raw then
        local line=text(x,7,98)
        local old=G.trim(line)
        local ru=rendered_event(old,raw,96)
        if ru then
            local start=x+line:find(old,1,true)-1
            local dest=math.floor((w-#ru-1)/2)
            if math.abs(start*2+#old-w)<=4 then
                local left=math.min(start,dest)
                local right=math.max(start+#old,dest+#ru)
                paint(left,7,line:sub(left-x+1,right-x),string.rep(' ',dest-left)..ru,start,7)
            end
        end
    end
    if not log or #log==0 or #log>h-9 then return end
    local top=h-8-#log
    if text(x,top,9)~='Сообщения' or text(x+92,top,6)~='Готово' then return end
    for i=0,#log-1 do
        local source=item_event(log[i])
        if source then
            local y=top+2+i
            local old=text(x,y,92):gsub(' +$','')
            local ru=rendered_event(old,source,80)
            if ru then paint(x,y,old,ru) end
        end
    end
end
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
-- A right click on the map anchors the option list at the mouse.
-- The Look command instead puts the same actions at the bottom centre.
local function map_header(a,w,h,text)
    local label='Что вы хотите сделать?'
    local function at(x,y)
        return x>=0 and x+65<=w and y>=1 and y+3<h
            and text(x,y,#label)==label and text(x+59,y,6)=='Отмена'
            and text(x+6,y+3,2)=='a '
    end
    local x,y=a.context_tmx+6,a.context_tmy
    if at(x,y) then return x,y end
    -- DF shifts a menu away from an edge. Require both the full title
    -- and the first shortcut before touching any labels in that case.
    for row=1,h-4 do
        local pos=text(0,row,w):find(label,1,true)
        if pos and at(pos-1,row) then return pos-1,row end
    end
end
local function ground(mi,scr,w,h,text,paint)
    local a=mi.adventure.option_list
    if not a.open or mi.view_sheets.open or w<94 or h<35
        or not dfhack.gui.matchFocusString('dungeonmode/OptionList',scr) then return end
    local pointer=a.context==3 or a.context==6
    if mi.help.open and not (a.context==6 and mi.help.context==50) then return end
    local x=math.floor(w/2)-34
    if a.doing_pickup_amount then
        if pointer then return end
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
    local near=pointer or a.context==7
    if not near and a.context~=0 then return end
    local header
    if pointer then
        x,header=map_header(a,w,h,text)
        if mi.help.open and (not header or header<23) then return end
    else
        for y=h-11,math.max(1,h-60),-3 do
            if text(x,y,12)=='Что вы хотит' then header=y break end
        end
    end
    if not header then return end
    local idx=a.scroll_position
    for y=header+3,(pointer and h-2 or h-8),3 do
        if idx>=#a.option then break end
        local opt=a.option[idx]
        local start=x+8+opt.depth
        local width=near and (55-opt.depth) or 54
        local old=text(start,y,width):gsub(' +$','')
        if near and #old==width and old:find('%.%.$') and text(start+width,y,1)=='.' then
            old=old..'.'
        end
        local ru
        if near then
            local ranged=old:find('выстрелить ',1,true) or old:find('метнуть ',1,true) or old:find('^Стрелять ')
                or old:find('Метнуть в ',1,true) or old:find(' shoot ',1,true) or old:find(' throw at ',1,true)
            if not (ranged and G.projectile_row and G.projectile_row(opt,start,y,width,text,paint,w-start)) then
                ru=G.encounters.near_action(old,width,opt)
            end
        elseif df.adventure_environment_pick_up_ground_itemst:is_instance(opt) and opt.item then
            local name=G.owned_supply(opt.item,true)
            if name then ru='Подобрать '..accuse(name)
            elseif old:find('^Get ') then ru='Подобрать '..accuse(fallback(old:sub(5))) end
        else
            local dir=old:match('^Развести костёр %((.-)%)$')
            if dir and directions[dir] then ru='Развести костёр ('..directions[dir]..')' end
        end
        if ru and #ru<=width then paint(start,y,old,ru) end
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
        local pos,weight=raw:match('()(Груз: [<%d.,]+т/[<%d.,]+т)$')
        if pos and not bottom then paint(base+pos-1,header,weight,burden(weight)) end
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
            else
                local container,packed,kind=nil,false
                if df.adventure_environment_place_in_it_containerst:is_instance(opt) then
                    if opt.container then container=G.owned_supply(opt.container,true) end
                elseif df.adventure_option_remove_itemst:is_instance(opt) then
                    packed=not opt.invitem
                elseif df.adventure_option_eat_drink_itemst:is_instance(opt) and opt.item then
                    kind=df.item_type[opt.item:getType()]
                end
                ru=action(old,selected,container,fluid,packed,kind)
            end
            if list or a.context==9 then
                local place=text(x,y+1,36):gsub(' +$','')
                local label=slot(place,nil,list and opt.item or a.context_item)
                if label and #label<=38 then paint(x,y+1,place,label) end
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
    local coins,mint=name:match('^(.- монет[аы]) %((.+)%)$')
    if coins and not mint:match(', %d+$') and #name>limit and limit>#coins+7 then
        return coins..' ('..short(mint,limit-#coins-3)..')'..tail
    end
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
            old=source_width(x,y,old,n,text,ru,raw,decorated)
            paint(x,y,old,small_name(ru,n-1,short))
        end
        if depth==0 then
            local place=text(x,y+1,36):gsub(' +$','')
            local label=slot(place,raw)
            if label and #label<=38 then paint(x,y+1,place,label) end
        end
    end
    for _,k in ipairs(unit.inventory) do
        if 19+(index-offset)*3>h-6 then break end
        draw(k.item,0)
        for _,child in ipairs(dfhack.items.getContainedItems(k.item)) do
            draw(child,1)
        end
    end
    -- Unit contaminants follow the expanded gear rows. Never infer blood
    -- from the character's name: tears can have the very same owner.
    for y=18,h-7,3 do
        local x=w-89
        local old=text(x,y,41):gsub(' +$','')
        if old:find(' of ',1,true) then
            -- An uncut owner + species can be a little wider than the
            -- normal column. Never clear a separate control or icon.
            if #old==41 and not old:find('%.%.%.$') then
                local tail=text(x+41,y,22):match('^([\128-\255]+)  ')
                if tail then old=old..tail end
            end
            local where=text(x,y+1,39):gsub(' +$','')
            local slot=offset+math.floor((y-18)/3)-index
            local hint=G.encounters.spatter_hint(unit,slot,old,where)
            local label=G.encounters.spatter_label(old,38,hint)
            if label then paint(x,y,old,label) end
            local site=G.encounters.body(G.lower(where))
            if site and #site<=38 then paint(x,y+1,where,G.cap(site)) end
        end
    end
end
-- A native substitution may extend a single label one or two cells
-- left of the sheet column. Remove only a confirmed part of this label.
local function put_title(item,name,x,y,old,shown,text,paint)
    if old~=shown then
        local left=text(x-2,y,2)
        if left:sub(-1)~=' ' then
            local raw=dfhack.items.getDescription(item,0)
            local prefix=raw:match('^([^ ]+ )')
            for n=1,2 do
                local full=left:sub(-n)..old
                if full==name or full==shown or full==raw or
                    (prefix and #prefix>n and full:sub(1,#prefix)==prefix) then
                    paint(x-n,y,left:sub(-n),string.rep(' ',n))
                    break
                end
            end
        end
        paint(x,y,old,shown)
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
                        put_title(obj,name,x,y,old,first,text,paint)
                    end
                elseif not second then put_title(obj,name,x,y,old,first,text,paint) end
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
local function people(item,w,h,text,paint)
    if w<114 or h<24 then return end
    local x=w-91
    local owner=text(x,6,40):gsub(' +$','')
    local name=owner:match('^Владелец: (.+)$')
    if name then
        local who=dfhack.items.getOwner(item)
        local label='Владелец: '..G.item_person(name,who,30)
        if label~=owner and #label<=40 then paint(x,6,owner,label) end
    end
    -- In fortress mode the native link ends at column 34 without an
    -- ellipsis. A separate button starts at offset 41 and must stay intact.
    for y=20,h-5,3 do
        local old=text(x,y,40):gsub(' +$','')
        local person=old:match('^У кого — (.+)$')
        if person then
            local who=dfhack.items.getHolderUnit(item)
            if who then
                local label='Несёт '..G.item_person(person,who,34,#old==34 or #old==33)
                if #label<=40 then paint(x,y,old,label) end
            end
        end
    end
end
local function sheet(p,w,h,text,paint,short)
    if not p.open or #p.viewing_itid~=1 or w<114 or h<24 then return end
    local item=df.item.find(p.viewing_itid[0])
    if not item then return end
    weight(p,w,h,text,paint)
    G.item_refresh(p,w,h,text,paint)
    contents(p,item,w,h,text,paint)
    local x=w-91
    local y=5
    local first=text(x,y,38):gsub(' +$','')
    if first=='' then y=6 first=text(x,y,38):gsub(' +$','') end
    local name=G.owned_supply(item,true)
    if first~='' and name and not first:find('^Владелец:') then
        put_title(item,name,x,y,first,small_name(name,38,short),text,paint)
    end
    people(item,w,h,text,paint)
    for i=20,h-5,3 do
        local row=text(x-2,i,65):gsub(' +$','')
        local pos=row:find('In ',1,true)
        if pos and pos<=3 and #row>pos+2 then
            local box=dfhack.items.getContainer(item)
            if box or pos==3 then
                local target=box and G.owned_supply(box,true) or fallback(row:sub(pos+3))
                local next='Вместилище — '..target
                local shift=3-pos
                if #next<=62 then paint(x-shift,i,row:sub(pos),string.rep(' ',shift)..next) end
            end
        end
    end
end
return {item_card_label=small_name,item_weight=weight,item_people=people,inventory_draw=draw,inventory_sheet=sheet,inventory_action=action,inventory_acc=accuse,worn_gear=worn,
    inventory_slot=slot,inventory_burden=burden,inventory_source=source_width,
    inventory_ground=ground,inventory_report=report,adventure_bearings=bearings}
end
