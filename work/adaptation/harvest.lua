-- A plant, its seeds and the edible part can have the same material
-- name. Use the actual item type only on whole, recognized labels.
return function(G)
local crops={SEEDS=true,PLANT=true,PLANT_GROWTH=true}
function G.harvest_description(s,kind,n)
    if not crops[kind] or not n then return end
    s=G.clean(s)
    local label
    if n==1 then
        label=s:match('^These are (.-)%.$') or s:match('^This is an? (.-)%.$')
            or s:match('^This is (.-)%.$') or s:match('^Это (.-)%.$')
    else
        local count
        count,label=s:match('^Это пачка (%d+) (.-)%.$')
        if not count then count,label=s:match('^This is a stack of (%d+) (.-)%.$') end
        if tonumber(count)~=n then return end
    end
    local name=label and G.harvest_form(kind,label,n)
    if name then return (n==1 and 'Это ' or 'Здесь ')..name..'.' end
end
function G.harvest_title(s,kind,header)
    if not crops[kind] then return end
    local outer=s:match('^%((.+)%)$')
    local body=outer or s
    local suffix=body:match('( %[%d+%])$') or ''
    body=body:sub(1,#body-#suffix)
    local inner=body:match('^%((.+)%)$')
    local raw=inner or body
    if header then raw=G.uncap(raw) end
    local n=tonumber(suffix:match('%d+') or '1')
    local name=G.harvest_form(kind,raw,n,true)
    if not name then return end
    if header then name=G.cap(name) end
    if inner then name='('..name..')' end
    name=name..suffix
    return outer and '('..name..')' or name
end
local function harvest_row(item,x,y,cap,text,paint)
    local kind=df.item_type[item:getType()]
    if not crops[kind] then return end
    local old=G.trim(text(x,y,cap))
    local raw=dfhack.items.getDescription(item,0)
    local label=old
    if old~=raw and old~='('..raw..')' then
        -- A complete item description can be longer than the visible row.
        -- Require the full row prefix and use only this item's original label.
        if cap~=40 then return end
        local wrapped='('..raw..')'
        if #raw>cap and old==G.trim(raw:sub(1,cap)) then label=raw
        elseif #wrapped>cap and old==G.trim(wrapped:sub(1,cap)) then label=wrapped
        else return end
    end
    local value=G.harvest_title(label,kind,false)
    -- Keep full names in the description and in any row with enough room.
    if value and #value>cap then
        value=value:gsub('бамбарского земляного ореха','бамбарского ореха')
            :gsub('пластинки листа кокосовой пальмы','листья кокосовой пальмы')
            :gsub('пластинки листа финиковой пальмы','листья финиковой пальмы')
            :gsub('пыльцевые серёжки грецкого ореха','пыльц. серёжки грецкого ореха')
    end
    if value and #value<=cap then paint(x,y,old,value) end
end
local function harvest_contents(p,item,x,h,text,paint)
    local offset=p.scroll_position_item_contents
    for i,child in ipairs(dfhack.items.getContainedItems(item)) do
        local y=24+3*(i-1-offset)
        if y>=24 and y<=h-6 then harvest_row(child,x,y,40,text,paint) end
    end
end
local function harvest_stock(stocks,w,h,text,paint)
    local kind=df.item_type[stocks.current_type]
    if not crops[kind] or w<134 then return end
    local x=w//3-3
    -- Group counts and stack sizes are independent. Read their own suffix
    -- on each visible line, including partially scrolled and folded groups.
    for y=10+(-stocks.scroll_position_item)%3,h-6,3 do
        local line=text(x,y,w-52-x)
        local indent=line:sub(1,5)=='     ' and 5 or 0
        local old=G.trim(line)
        if old~='' then
            local value=G.harvest_title(old,kind,indent==0)
            if value and #value+indent<=#line then paint(x+indent,y,old,value) end
        end
    end
end
return {harvest_row=harvest_row,harvest_stock=harvest_stock,harvest_contents=harvest_contents}
end
