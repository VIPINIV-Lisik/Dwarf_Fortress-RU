-- Supplies for a fortress expedition. Work with the native list entries
-- and item instances. Nothing here changes the cost or buys an item.
return function(G)
local misc={LYE='щёлок',['COAL:CHARCOAL']='древесный уголь',POTASH='поташ',
           PEARLASH='очищенный поташ',['COAL:COKE']='кокс',GLASS_GREEN='необработанное зелёное стекло',
           GLASS_CLEAR='необработанное прозрачное стекло',GLASS_CRYSTAL='необработанный хрусталь'}
local function extra(k,kind,mat,token,sp,sub,sex)
    if kind=='PLANT_GROWTH' or kind=='SEEDS' or kind=='PLANT' then
        local id=token:match('^PLANT_MAT:([^:]+):')
        if not id then return end
        if kind=='PLANT_GROWTH' then id=id..'/'..sub end
        return G.d.harvest[kind..'/'..id]
    end
    if kind=='FISH' and sp~='' then
        return sp..(sex==0 and ' (самка)' or sex==1 and ' (самец)' or '')
    end
    if misc[token] then return misc[token] end
    if mat~='' and not mat:find('[a-zA-Z]') then return mat end
end
local function wrap_key(s) return (G.lower(s):gsub('ё','е')) end
local function goods_label(k,kind,mat,token,sp,sg,pl,ad,id,sub,sex,offer)
    local ru=offer(k,kind,mat,token,sp,sg,pl,ad,id)
    if not ru then ru=extra(k,kind,mat,token,sp,sub,sex) end
    if not ru or ru:find('[a-zA-Z]') or ru=='' then return end
    return ru
end
local cache,filter={},nil
local function reset() cache={} filter=nil end
local function entry(k,item,fns)
    local key=table.concat({k,item.item_type,item.item_subtype,item.mattype,item.matindex},'/')
    local info=cache[key]
    if not info then
        local kind,mat,token,sp,sg,pl,ad,id=fns.supply_values(item)
        local sex=-1
        if kind=='FISH' and sp~='' then
            local r=df.global.world.raws.creatures.all[item.mattype]
            if item.matindex>=0 and item.matindex<#r.caste then sex=r.caste[item.matindex].sex end
        end
        local ru=goods_label(k,kind,mat,token,sp,sg,pl,ad,id,item.item_subtype,sex,fns.supply_label)
        info={ru,wrap_key((ru or '')..' '..mat..' '..sp..' '..sg..' '..pl)}
        cache[key]=info
    end
    return info
end
local function search(z,fns)
    local q=z.item_filter
    if q=='' then filter=nil return end
    if filter==q or not q:find('[\128-\255]') then filter=q return end
    local word=wrap_key(q)
    local first
    for k=0,#z.etl.list-1 do
        for _,it in ipairs(z.etl.list[k]) do
            if it.on==0 and entry(k,it,fns)[2]:find(word,1,true) then it.on=1 end
            if not first and it.on~=0 then first=k end
        end
    end
    if first then
        z.current_category=first
        z.scroll_position_category=0
        z.scroll_position_category_item=0
    end
    filter=q
end
-- The centre of a row shares space with the price. Neighbouring lines
-- stop at the edge of the +/- buttons. Prefer whole words and keep "из"
-- with the following noun. Return nil when a font would need clipping.
local function fit(s,centre,outer,up,down)
    if #s<=centre then return '',s,'' end
    local best,a,b,c
    local function score(left,mid,right,cost)
        if #mid==0 or #mid>centre or #left>outer or #right>outer then return end
        if not up and left~='' or not down and right~='' then return end
        if left~='' and right~='' then cost=cost+120 end
        if left:find(' из$') or left:find(' для$') or mid:find(' из$') or mid:find(' для$') then cost=cost+24 end
        if left~='' then cost=cost+math.abs(#left-#mid)+1 end
        if right~='' then cost=cost+math.abs(#right-#mid) end
        if not best or cost<best then best=cost a,b,c=left,mid,right end
    end
    local space={}
    for i in s:gmatch('() ') do space[#space+1]=i end
    for _,i in ipairs(space) do
        local first,last=s:sub(1,i-1),s:sub(i+1)
        if #first<=outer then score(first,last,'',0) end
        if #last<=outer then score('',first,last,0) end
    end
    if best then return a,b,c end
    if not up or not down then return end
    for j,i in ipairs(space) do
        if i>outer+1 then break end
        local left=s:sub(1,i-1)
        for k=j+1,#space do
            local q=space[k]
            if q>i+centre+1 then break end
            score(left,s:sub(i+1,q-1),s:sub(q+1),0)
        end
    end
    if best then return a,b,c end
    -- Instrument parts can have a long material inserted between the
    -- part and the instrument. Move its name next to the part first.
    local body,mat,instrument=s:match('^(.-) (из .+) (для «.-»)$')
    if body then return fit(body..' '..instrument..' '..mat,centre,outer,up,down) end
    -- Last resort for an indivisible adjective: mark real line breaks.
    if #s<=outer+centre+outer-2 then
        local first=s:sub(1,outer-1)
        local middle=s:sub(outer,outer+centre-2)
        local last=s:sub(outer+centre-1)
        if first:sub(-1)~=' ' and middle:sub(1,1)~=' ' then first=first..'-' end
        if middle:sub(-1)~=' ' and last:sub(1,1)~=' ' then middle=middle..'-' end
        return G.trim(first),G.trim(middle),G.trim(last)
    end
end
local function draw_row(x,y,price,edge,first,last,s,text,paint)
    if not s or edge-x<14 or not text(price,y,6):find('^%d') then return end
    local old=text(x,y,price-x)
    if not old:find('[^ ]') then return end
    local before,line,after=fit(s,price-x-1,edge-x-1,y>first,y<last)
    if not line then return end
    if before~='' and text(x,y-1,#before):find('[^ ]') or after~='' and text(x,y+1,#after):find('[^ ]') then return end
    local pen=dfhack.screen.readTile(x,y,false)
    if not pen then return end
    local style={fg=pen.fg,bg=pen.bg,bold=pen.bold}
    if before~='' then dfhack.screen.paintString(style,x,y-1,before,false) end
    if after~='' then dfhack.screen.paintString(style,x,y+1,after,false) end
    paint(x,y,old,line)
end
local function available(z,w,h,text,paint,fns)
    local k=z.current_category
    if k<0 or k>=#z.etl.list then return end
    local list=z.etl.list[k]
    local start=z.scroll_position_category_item
    local count=math.floor((h-12-12)/3)+1
    local rows,n={},0
    if z.item_filter=='' then
        n=#list
        for i=start,math.min(start+count,n)-1 do rows[#rows+1]=list[i] end
    else
        for _,it in ipairs(list) do
            if it.on~=0 then
                if n>=start and n<start+count then rows[#rows+1]=it end
                n=n+1
                if n>count and n>=start+count then break end
            end
        end
    end
    local price=w-(n>count and 25 or 23)
    local x=math.floor(w/2)+37
    for i,it in ipairs(rows) do
        local ru=entry(k,it,fns)[1]
        draw_row(x,12+3*(i-1),price,price+9,11,h-11,ru,text,paint)
    end
end
local function owned(k,item,amount,fns)
    local ru=G.owned_supply(item,true)
    if ru then ru=ru:gsub(' %[%d+%]$','') end
    if not ru then
        local it={item_type=item:getType(),item_subtype=item:getSubtype(),
                  mattype=item:getMaterial(),matindex=item:getMaterialIndex()}
        ru=entry(k,it,fns)[1]
    end
    if ru and amount then ru=ru..' ['..amount..']' end
    return ru
end
local function selected(z,w,h,text,paint,fns)
    local top=8-z.scroll_position_item
    local last=h-11
    local price=math.floor(w/2)-35
    for k=0,#z.s_item-1 do
        if top>last then break end
        local items=z.s_item[k]
        local n=#items
        if n>0 then
            top=top+2
            if z.item_expander_on[k] then
                for j=math.max(0,math.ceil((7-top)/3)),n-1 do
                    local y=top+3*j+1
                    if y>last then break end
                    local cost=price
                    if not text(cost,y,6):find('^%d') and text(cost+2,y,6):find('^%d') then cost=cost+2 end
                    local num=text(14,y,9):match('^(%d+) ')
                    local ru=owned(k,items[j],num,fns)
                    draw_row(14,y,cost,cost+9,8,last,ru,text,paint)
                end
                top=top+3*n
            end
        end
    end
end
local function draw(z,w,h,text,paint,fns)
    if w<152 or h<49 or not dfhack.gui.matchFocusString('setupdwarfgame/Items',z) then return end
    if text(9,5,13)~='Ваши предметы' then return end
    available(z,w,h,text,paint,fns)
    selected(z,w,h,text,paint,fns)
end
return {outfit_draw=draw,outfit_filter=search,outfit_clear=reset,outfit_name=goods_label,outfit_lines=fit}
end
