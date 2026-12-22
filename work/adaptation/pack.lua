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
    if kind=='EGG' then
        local bird=s:match('^(.+) eggs?$') or s:match('^(.+) яйцо$') or s:match('^(.+) яйца$')
        if bird and stacked then return 'яйца '..G.item_genitive(bird),4 end
        if bird then return 'яйцо '..G.item_genitive(bird),3 end
    elseif kind=='COIN' and G.coin_title then return G.coin_title(s,stacked)
    elseif kind=='LIQUID_MISC' and (s=='water' or s=='вода') then return 'вода',2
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
local function label(s,decorated,kind,def)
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
    local dir=s:match('^([^ ]+) ')
    local size=sizes[dir]
    if size and kind=='GEM' then size='крупный' end
    if size then s=s:sub(#dir+2) end
    local name,g
    if kind=='MEAT' then name,g=meat(s,stack~='')
    elseif def then name=G.instrument_name(s,def) end
    if not name then name,g=uncommon(s,kind,stack~='') end
    if not name then name,g=G.item_name(s) end
    if not name or name:find('[a-zA-Z]') then return end
    if size then
        if not g then return end
        name=G.agree(size,g)..' '..name
    end
    return before..name..stack..after
end
local function owned(item,plain)
    local kind=df.item_type[item:getType()]
    local def
    if kind=='INSTRUMENT' or kind=='TOOL' then
        local defs=df.global.world.raws.itemdefs
        local all=kind=='INSTRUMENT' and defs.instruments or defs.tools
        local sub=item:getSubtype()
        if sub>=0 and sub<#all and all[sub].id:find('^ENT%d+ IN') then def=all[sub] end
    end
    local raw=dfhack.items.getDescription(item,0)
    return label(raw,plain and raw or dfhack.items.getDescription(item,0,true),kind,def)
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
G.describe_supply=function(s)
    local count,what=s:match('^пачка (%d+) (.+)$')
    if not count then count,what=s:match('^stack of (%d+) (.+)$') end
    what=what or s
    local kind
    if what=='water' or what=='вода' then kind='LIQUID_MISC'
    elseif what:find(' eggs?$') or what:find(' яйцо$') then kind='EGG'
    elseif what:find('лист бумаги$') then kind='SHEET'
    elseif what:find('огранки',1,true) or what:find(' кабошон$') then kind=what:find('^large ') and 'GEM' or 'SMALLGEM'
    elseif what:find(' монет[аы]$') then kind='COIN'
    elseif what:find('^приготовленный ') or what:find('^рубленый ') or what:find(' мясо$')
        or what:find(' поджелудочн') or (count and meat(what)) then kind='MEAT' end
    local suffix=count and ' ['..count..']' or ''
    local title=label(what..suffix,nil,kind)
    if not title then return end
    if not count then return 'Это '..title end
    title=title:sub(1,#title-#suffix)
    local n=tonumber(count)
    if kind=='LIQUID_MISC' or kind=='MEAT' then
        local unit=(n%100>=11 and n%100<=14) and 'порций' or n%10==1 and 'порция'
            or n%10>=2 and n%10<=4 and 'порции' or 'порций'
        if kind=='LIQUID_MISC' then return 'Здесь '..count..' '..unit..' воды' end
        return G.cap(title)..'. Здесь '..count..' '..unit
    end
    return G.cap(title)..'. В стопке '..count..' шт.'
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
local function draw(scr,w,h,text,paint)
    if not scr or not df.viewscreen_setupadventurest:is_instance(scr) then return end
    local index=scr.active_sheet_index
    if index<0 or index>=#scr.csheet then return end
    local a=scr.csheet[index]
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
return {pack_label=label,pack_draw=draw,pack_fit=fit}
end
