-- Only the rendered captions of an adventure-mode exchange are changed here.
return function(G)
local function contents(s)
    local n,unit=s:match('^Содержит (%d+) ([^ ]+)$')
    if not n then n,unit=s:match('^Contains (%d+) ([^ ]+)$') end
    if not n or not (unit=='item' or unit=='items' or unit=='предмет' or unit=='предметы'
        or unit=='предмета' or unit=='предметов') then return end
    local i=tonumber(n)
    local a,b=i%10,i%100
    local word='предметов'
    if b<11 or b>14 then
        if a==1 then word='предмет' elseif a>=2 and a<=4 then word='предмета' end
    end
    return 'Внутри '..n..' '..word
end
-- Match a cut-off caption to an actual item on that side. Some native
-- strings put the material first when the row has decoration markers.
local genitive={['шёлка']='шёлк',['шерсти']='шерсть',['кожи']='кожа',['ткани']='ткань',
    ['кости']='кость',['ногтя']='ноготь',['зуба']='зуб',['рога']='рог'}
local function alternative(s)
    local body,left,right,stack=G.gear_marks(s)
    local name,kind,mat=body:match('^(.-) из ([^ ]+) (.+)$')
    if name and genitive[kind] then return left..genitive[kind]..' '..mat..' '..name..right..stack end
end
local cache={}
local function candidates(b,side)
    local goods=b.good[side]
    local n=#goods
    if n==0 then return {} end
    local key=tostring(b.merchant)..'/'..n..'/'..goods[0].id..'/'..goods[n-1].id
    local v=cache[side]
    if v and v.key==key then return v.options end
    local rows={}
    for _,obj in ipairs(goods) do
        local title=G.owned_supply(obj)
        if title then rows[#rows+1]={title,alternative(title),dfhack.items.getDescription(obj,0,true)} end
    end
    -- Cache strings only. Item references do not survive an exchange.
    cache[side]={key=key,options=rows}
    return rows
end
local function matching(prefix,rows)
    prefix=G.trim(prefix:gsub('%.+$',''))
    if #prefix<4 then return end
    local value
    for _,row in ipairs(rows) do
        if row[1]:sub(1,#prefix)==prefix or (row[2] and row[2]:sub(1,#prefix)==prefix)
            or row[3]:sub(1,#prefix)==prefix then
            if value and value~=row[1] then return end
            value=row[1]
        end
    end
    return value
end
local function caption(b,side,x,y,cap,limit,text,paint)
    local old=G.trim(text(x,y,cap+1))
    if #old<cap-2 and not old:find('[a-zA-Z]') and not old:find('%.+$') then return end
    local ru=matching(old,candidates(b,side))
    if not ru then return end
    if #ru<=cap then paint(x,y,old,ru) return end
    local two=G.wrap(ru,cap)
    if #two==2 and #two[1]<=cap and #two[2]<=cap and y<limit and G.trim(text(x,y+1,cap))=='' then
        local pen=dfhack.screen.readTile(x,y,false)
        if pen then
            paint(x,y,old,two[1])
            dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,two[2],false)
            return
        end
    end
    local small=ru:gsub('гигантского пещерного паука','гиг. пещ. паука')
        :gsub('гигантской пещерной ','гиг. пещ. '):gsub('левая ','лев. '):gsub('правая ','пр. ')
    if #small<=cap then paint(x,y,old,small) end
end
local function draw(b,w,h,text,paint)
    if w<132 or h<45 then return end
    local half=math.floor(w/2)
    local step=half-10
    local y=h-7
    local show=half+28
    if text(show,y,4)=='Show' then paint(show,y,'Show','Показать') end
    -- Give transfers the selected goods or money. Show leaves the
    -- offer open. Keep the shared 'Give' label unchanged in other menus.
    local commit=G.trim(text(half+3,y,8))
    if commit=='Торговля' or commit=='Trade' then paint(half+3,y,commit,'Обменять')
    elseif commit=='Дать' or commit=='Give' then paint(half+3,y,commit,'Отдать') end
    for side=0,1 do
        local x=19+side*step
        local edge=step*(side+1)
        local pos=b.scroll_position_item[side]
        for j=19+(-pos)%3,h-12,3 do
            if text(x,j,7)=='Жидкий ' then paint(x,j,'Жидкий','Жидкости') end
            -- Weight is in game units. The original symbol at 0xe2
            -- looks like Cyrillic т in this font, suggesting tonnes.
            -- The right edge moves two cells when no scrollbar is needed.
            local at,weight=text(edge-15,j,18):match('()(Вес: [<%d]+т?)')
            if at then
                local start=edge-16+at
                if weight:sub(-1)=='т' then paint(start,j,weight,weight:sub(1,-2)) end
                caption(b,side,x+5,j,start-x-6,h-12,text,paint)
            end
        end
        for j=19+(1-pos)%3,h-12,3 do
            local sample=text(x+5,j,1)
            if sample=='С' or sample=='C' then
                local old=G.trim(text(x+5,j,math.min(34,step-24)))
                local label=contents(old)
                if label then paint(x+5,j,old,label) end
            end
        end
    end
end
G.barter_draw=draw
return {barter_draw=draw,barter_contents=contents,barter_alternative=alternative,barter_match=matching}
end
