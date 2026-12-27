-- Supply lists use numerical category order for owned items and tab order
-- for available categories. Keep the native buttons, prices and row indices.
return function(G)
local organs={
    ['сердце']=3,['сердца']=4,['лёгкое']=3,['лёгкие']=4,['печень']=2,['желудок']=1,
    ['кишки']=4,['рубец']=1,['мозг']=1,['мозги']=4,['глаз']=1,['глаза']=4,
    ['селезёнка']=2,['почка']=2,['почки']=4,['мясо']=3,['жир']=1,['сало']=3,
}
local plurals={['сердце']='сердца',['лёгкое']='лёгкие',['желудок']='желудки',['рубец']='рубцы',
    ['мозг']='мозги',['глаз']='глаза',['селезёнка']='селезёнки',['почка']='почки'}
for _,v in pairs(plurals) do organs[v]=4 end
local function meat(s,stacked)
    local prep=s:match('^(приготовленный) ') or s:match('^(рубленый) ')
    if prep then s=s:sub(#prep+2) end
    local source=s:match('^(.+) сладкое мясо$') or s:match('^(.+) поджелудочная железа$')
    local plural=s:match('^(.+) поджелудочные железы$')
    if source or plural then
        local g=(stacked or plural) and 4 or 2
        local label=g==4 and 'поджелудочные железы' or 'поджелудочная железа'
        local prefix=prep and G.agree(prep,g)..' ' or ''
        return prefix..label..' '..G.item_genitive(source or plural),g
    end
    local name,part=s:match('^(.+) ([^ ]+)$')
    if stacked and plurals[part] then part=plurals[part] end
    local g=organs[part]
    if not g then return end
    local base=prep and G.agree(prep,g)..' '..part or part
    return base..' '..G.item_genitive(name),g
end
local sizes={small='малый',large='большой',['маленький']='малый',['большой']='большой'}
local function uncommon(s,kind,stacked)
    if kind=='WOOD' then
        local wood=s:match('^(.+) брёвна$') or s:match('^(.+) бревно$')
        if wood then return G.supply_logs(wood,stacked),stacked and 4 or 3 end
    elseif kind=='POWDER_MISC' and s:find('^краситель из ') then
        -- Reflow long dye names in the narrower owned-items column too.
        return s,1
    elseif kind=='EGG' then
        local bird=s:match('^(.+) eggs?$') or s:match('^(.+) яйцо$') or s:match('^(.+) яйца$')
        if bird and stacked then return 'яйца '..G.item_genitive(bird),4 end
        if bird then return 'яйцо '..G.item_genitive(bird),3 end
    elseif kind=='COIN' and G.coin_title then return G.coin_title(s,stacked)
    elseif kind=='LIQUID_MISC' then
        if s=='water' or s=='вода' then return 'вода',2 end
        local fluid=G.encounters.substance(s)
        if fluid then return fluid,G.gender[fluid:match('^[^ ]+')] end
    elseif kind=='SHEET' then
        local source=s:match('^(.+) пергаментный лист бумаги$')
        if source then return 'пергамент из кожи '..G.item_genitive(source),1 end
        if s=='пергамент лист бумаги' then return 'пергамент',1 end
        local plant=s:match('^(.+) лист бумаги$')
        if plant then return G.material_name(plant,'лист бумаги',1),1 end
    elseif kind=='GEM' or kind=='SMALLGEM' then
        local cut,gem=s:match('^(.+ огранки) (.+)$')
        if not cut then cut,gem=s:match('^(огранки «.-») (.+)$') end
        if cut then return gem..' '..cut,G.gem_gender(gem) end
        local shape,stone=s:match('^(.-) (.+) кабошон$')
        if shape and stone then return shape..' кабошон из '..G.item_genitive(stone),1 end
        return s,G.gem_gender(s)
    elseif kind=='PANTS' then
        local mat=s:match('^(.+) кольчужный гамаши$')
        if mat then return G.material_name(mat,'кольчужные гамаши',4),4 end
    end
    local glass,body=s:match('^(%a+ glass) (.+)$')
    if glass then
        local plain,g=G.item_name(body)
        if plain then return G.supply_material(glass,plain,g,'',''),g end
    end
    local wood=s:match('^(.+) cups?$')
    if wood then return G.material_name(wood,'чашка',2),2 end
end
local function label(s,decorated,kind,def,token,adjective)
    if not s or s=='' then return end
    local before,after='',''
    if decorated and decorated~=s then
        local pos=decorated:find(s,1,true)
        if not pos then return end
        before=decorated:sub(1,pos-1)
        after=decorated:sub(pos+#s)
    end
    local stack=s:match('( %[%d+%])$') or ''
    if stack~='' then s=s:sub(1,#s-#stack) end
    local crop=G.harvest_title and G.harvest_title(s..stack,kind,false)
    if crop then return before..crop..after end
    local gem=G.gem_name and G.gem_name(s,kind)
    if gem then return before..gem..stack..after end
    local dir=s:match('^([^ ]+) ')
    local size=sizes[dir]
    if (dir=='высокий' or dir=='tall') and s:find(' щит$') then size='высокий' end
    if size and kind=='GEM' then size='крупный' end
    if adjective and adjective~='' and s:sub(1,#adjective+1)==adjective..' ' then
        size=size or adjective
        s=s:sub(#adjective+2)
    elseif size then s=s:sub(#dir+2) end
    if token and G.palm_wood[token] then
        s=s:gsub('^пальмовый ',G.palm_wood[token]..' ')
    end
    local name,g
    if kind=='SKIN_TANNED' and (token=='CREATURE_MAT:ELK:LEATHER' or token=='CREATURE_MAT:MOOSE:LEATHER') then
        name,g='кожа лося',2
    elseif kind=='MEAT' then name,g=meat(s,stack~='')
    elseif def then name=G.instrument_name(s,def) end
    if not name then name,g=uncommon(s,kind,stack~='') end
    if not name then name,g=G.item_name(s) end
    if not name or name:find('[a-zA-Z]') then return end
    if token and G.supply_is_wapiti(token) then name=name:gsub(' лося$',' вапити') end
    if size then
        if not g then return end
        name=size:gsub('[^ ]+',function(w) return G.agree(w,g) end)..' '..name
    end
    return before..name..stack..after
end
local function owned(item,plain)
    local kind=df.item_type[item:getType()]
    local def,adjective
    if kind=='INSTRUMENT' or kind=='TOOL' then
        local defs=df.global.world.raws.itemdefs
        local all=kind=='INSTRUMENT' and defs.instruments or defs.tools
        local sub=item:getSubtype()
        if sub>=0 and sub<#all and all[sub].id:find('^ENT%d+ IN') then def=all[sub] end
    elseif G.styled_gear[kind] then
        local sub=item:getSubtype()
        if sub>=0 then
            local style=dfhack.items.getSubtypeDef(item:getType(),sub)
            adjective=style and style.adjective
        end
    end
    local raw=dfhack.items.getDescription(item,0)
    local token
    if raw:find('пальмовый ',1,true) or raw:find('лось ',1,true) or raw:find(' лося',1,true) then
        local info=dfhack.matinfo.decode(item:getMaterial(),item:getMaterialIndex())
        token=info and info:getToken()
    end
    return label(raw,plain and raw or dfhack.items.getDescription(item,0,true),kind,def,token,adjective)
end
G.owned_supply=owned
G.supply_text=function(s)
    local raw=s:gsub(' %[%d+%]$','')
    local kind
    if raw:find(' монет[аы]s?$') then kind='COIN'
    elseif raw:find(' eggs?$') or raw:find(' яйцо$') then kind='EGG'
    elseif raw:find('лист бумаги$') then kind='SHEET'
    elseif raw:find('огранки',1,true) or raw:find(' кабошон$') then
        kind=raw:find('^large ') and 'GEM' or 'SMALLGEM'
    elseif raw=='water' or raw=='вода' then kind='LIQUID_MISC'
    elseif raw:find('^приготовленный ') or raw:find('^рубленый ') or raw:find(' поджелудочн')
        or raw:find(' мясо$') then kind='MEAT' end
    local out=label(s,nil,kind)
    if out then return out end
    if raw:find('[a-zA-Z]') then
        for i=1,#raw-1 do
            if raw:sub(i,i)==' ' then
                local name=raw:sub(i+1)
                local key,part=name:match('^([^ ]+) (.+)$')
                if key and G.music_part(part) then return label(s,nil,'TOOL',{name=name}) end
            end
        end
    end
end
local function portions(n)
    return (n%100>=11 and n%100<=14) and 'порций' or n%10==1 and 'порция'
        or n%10>=2 and n%10<=4 and 'порции' or 'порций'
end
G.describe_supply=function(s)
    local count,what=s:match('^пачка (%d+) (.+)$')
    if not count then count,what=s:match('^stack of (%d+) (.+)$') end
    what=what or s
    if count and G.gem_stack and G.counted_natural then
        local gems=G.gem_stack(what,count)
        if gems then return 'Здесь '..gems end
    end
    local kind
    if what=='water' or what=='вода' then kind='LIQUID_MISC'
    elseif what:find(' eggs?$') or what:find(' яйцо$') then kind='EGG'
    elseif what:find('лист бумаги$') then kind='SHEET'
    elseif what:find('огранки',1,true) or what:find(' кабошон$') then kind=what:find('^large ') and 'GEM' or 'SMALLGEM'
    elseif what:find(' монет[аы]$') then kind='COIN'
    elseif what:find('^приготовленный ') or what:find('^рубленый ') or what:find(' мясо$')
        or what:find(' поджелудочн') or (count and meat(what)) then kind='MEAT' end
    if count and not kind then
        local natural=G.counted_natural and G.counted_natural(what,count)
        if natural then return 'Здесь '..natural end
        -- DF puts the sex glyph after a comma even on a stack. These
        -- bytes are not whitespace or a line break in the game font.
        local fish,sex=what:match('^(.+), ([\11\12])$')
        if fish and G.cases[fish] then
            return G.cap(fish)..(sex=='\11' and ' (самец)' or ' (самка)')..
                '. Здесь '..count..' '..portions(tonumber(count))
        end
        if G.cases[what] and what:find(' эль$') then
            return 'Здесь '..count..' '..portions(tonumber(count))..' '..G.gen(what)
        end
    end
    local suffix=count and ' ['..count..']' or ''
    local title=label(what..suffix,nil,kind)
    if not title then return end
    if not count then return 'Это '..title end
    title=title:sub(1,#title-#suffix)
    local n=tonumber(count)
    if kind=='LIQUID_MISC' or kind=='MEAT' then
        local unit=portions(n)
        if kind=='LIQUID_MISC' then return 'Здесь '..count..' '..unit..' воды' end
        return G.cap(title)..'. Здесь '..count..' '..unit
    end
    -- The item sentence renderer retains the original full stop.
    return G.cap(title)..'. В стопке '..count..' шт'
end
local function fit(s,max)
    if #s<=max then return s end
    local pos,best
    for i=math.max(1,#s-max),math.min(#s,max+1) do
        if s:sub(i,i)==' ' then
            local score=math.abs(i-#s*0.57)
            if s:sub(i,i+3)==' из ' or s:sub(i,i+4)==' для ' then score=score-10 end
            if s:sub(i-2,i-1)=='из' or s:sub(i-3,i-1)=='для' then score=score+20 end
            if not best or score<best then pos,best=i,score end
        end
    end
    if pos then return s:sub(1,pos-1),s:sub(pos+1) end
    if #s<=2*max-1 then return s:sub(1,max-1)..'-',s:sub(max) end
    local lines=G.wrap(s,max)
    return lines[1],lines[2]:sub(1,max-3):gsub(' +$','')..'...'
end
G.fit_pack_name=fit
local function row(x,y,price,last,word,text,paint)
    if not word then return end
    local size=price-x
    if size<18 or not text(price,y,6):find('^%d') then return end
    local old=text(x,y,size):gsub(' +$','')
    if old=='' or old==word and #word<size then return end
    local line,extra=fit(word,size-1)
    if extra then
        local up=y==last
        local second=up and y-1 or y+1
        local more=up and line or extra
        if text(x,second,#more):find('[^ \t\r\n]') then return end
        local pen=dfhack.screen.readTile(x,y,false)
        if not pen then return end
        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,second,more,false)
        if up then line=extra end
    end
    paint(x,y,old,line)
end
-- The executable sometimes gives the gloss of a generated dwarf surname
-- the other suffix on the next frame. Leave the first (native) line, custom
-- names, nicknames and all character data alone.
local function translated_surname(n,sex,old,limit)
    if not n.has_name or n.type~=0 or n.nickname~='' or n.first_name=='' then return end
    if sex~=0 and sex~=1 then return end
    local first,stem=old:match('^"([^ "]+) ([^ "]+[ое]в)а?"$')
    if not stem or G.lower(first)~=G.lower(n.first_name) then return end
    if G.lower(stem):find('[^абвгдеёжзийклмнопрстуфхцчшщъыьэюя]') then return end
    local label='"'..first..' '..stem..(sex==0 and 'а' or '')..'"'
    if old~=label and #label<=limit then return label end
end
local function surname(a,w,h,text,paint)
    if not a or w<132 or h<43 or a.race<0 or a.caste<0 or a.entering_name then return end
    if text(2,10,3)~='Имя' or text(10,11,1)~='"' then return end
    if df.global.game.main_interface.name_creator.open then return end
    local race=df.global.world.raws.creatures.all[a.race]
    if not race or race.creature_id~='DWARF' or a.caste>=#race.caste then return end
    local old=text(10,11,42):gsub(' +$','')
    local label=translated_surname(a.name,race.caste[a.caste].sex,old,42)
    if not label then return end
    local native=G.trim(text(10,10,42))
    if G.lower(native)~=G.lower(dfhack.translation.translateName(a.name,false)) then return end
    paint(10,11,old,label)
end
-- The active sheet id can change before the old header disappears. The
-- original name above the gloss must still belong to the selected unit.
local function unit_gloss(v,w,h,text,paint)
    if w<113 or h<24 or not v.open or v.unit_overview_customizing or v.unit_overview_entering_nickname
        or v.unit_overview_entering_profession_nickname or df.global.game.main_interface.name_creator.open then return end
    local count=#v.viewing_unid
    local x=w-84
    if count==0 or v.viewing_unid[count-1]~=v.active_id or text(x,7,1)~='"' then return end
    local u=df.unit.find(v.active_id)
    if not u or u.race<0 then return end
    local race=df.global.world.raws.creatures.all[u.race]
    if not race or race.creature_id~='DWARF' then return end
    local old=text(x,7,53):gsub(' +$','')
    local label=translated_surname(u.name,u.sex,old,53)
    if not label then return end
    local title=G.trim(text(x,6,53))
    local native=title:match('^(.-), ') or title
    if G.lower(native)~=G.lower(dfhack.translation.translateName(u.name,false)) then return end
    paint(x,7,old,label)
end
local function draw(scr,w,h,text,paint)
    if not scr or not df.viewscreen_setupadventurest:is_instance(scr) then return end
    local index=scr.active_sheet_index
    if index<0 or index>=#scr.csheet then return end
    local a=scr.csheet[index]
    surname(a,w,h,text,paint)
    if not a or a.sub_mode~=10 or w<138 or h<44 or text(2,16,13)~='Ваши предметы' then return end
    local y=18-a.scroll_position_item
    local last=17+3*math.floor((h-25)/3)
    local cost=math.floor(w/2)-42
    for k=0,#a.s_item-1 do
        if y>last then break end
        local list=a.s_item[k]
        local n=#list
        if n>0 then
            y=y+2
            if a.item_expander_on[k] then
                local first=math.max(0,math.ceil((17-y)/3))
                for i=first,n-1 do
                    local pos=y+1+i*3
                    if pos>last then break end
                    row(7,pos,cost,last,owned(list[i]),text,paint)
                end
                y=y+n*3
            end
        end
    end
    if G.trim(text(math.floor(w/2)-10,16,19))=='Доступные предметы' then
        G.draw_supplies(a,w,h,text,paint,row)
    end
end
return {pack_label=label,pack_draw=draw,pack_fit=fit,unit_gloss=unit_gloss}
end
