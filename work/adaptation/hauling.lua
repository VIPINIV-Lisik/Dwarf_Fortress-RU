-- Localize the two lines above each minecart departure rule. The game
-- stores the delay in ticks and makes the dropdown state available in
-- plotinfo. Reading state here avoids parsing partially translated clauses.
return function(G)
local mode={[0]='Толкнуть',[1]='Ехать',[2]='Вести'}
local dir={[0]='на север',[1]='на юг',[2]='на восток',[3]='на запад'}
local function days(n)
    local word='дней'
    if n%100<11 or n%100>14 then
        if n%10==1 then word='день'
        elseif n%10>=2 and n%10<=4 then word='дня' end
    end
    return n..' '..word
end
local function description(m,d,t,p,desired,most)
    if not mode[m] or not dir[d] or t<0 or t%1200~=0 or p<0 or p>100 then return end
    local when=days(t//1200)
    local a=mode[m]..' '..dir[d]..(t==0 and ' без задержки' or ' через '..when)
    local b
    if most and p==100 then b='При любой загрузке (до 100%)'
    elseif not most and p==0 then b='При любой загрузке (от 0%)'
    elseif p==0 then b=desired and 'В вагонетке нет нужного груза' or 'Вагонетка пуста'
    elseif p==100 then b=desired and 'Вагонетка заполнена нужным грузом' or 'Вагонетка полна'
    else b=(desired and 'Нужный груз занимает ' or 'Весь груз занимает ')..
        (most and 'не более ' or 'не менее ')..p..'% объёма'
    end
    if #when>8 then when=(t//1200)..' дн.' end
    if #when>8 then when=(t//1200)..'д' end
    return a,b,when
end
local function find(list,id)
    if id>=1 and id<=#list and list[id-1] and list[id-1].id==id then return list[id-1] end
    for _,v in ipairs(list) do if v.id==id then return v end end
end
local function draw(mi,scr,w,h,text,paint)
    local a=mi.hauling_stop_conditions
    if w<128 or h<37 or not a.open or mi.help.open then return end
    if not dfhack.gui.matchFocusString('dwarfmode/HaulingStopConditions',scr) then return end
    -- Leave the short dictionary caption in place beside the Done button
    -- when the full hint cannot fit between columns 62 and w-48.
    local hint='Для отправления хватит одного условия.'
    local short='Достаточно одного.'
    if 62+#hint<=w-47 then
        -- DF centres the short hint in some layouts. The current QHD
        -- layout starts it at 81, while the panel still starts at 62.
        local slot=text(62,7,w-47-62)
        if G.trim(slot)==short then
            local start=slot:find(short,1,true)
            if start then
                paint(62,7,slot:sub(1,start+#short-1),hint,61+start,7)
            end
        end
    end
    local route=find(df.global.plotinfo.hauling.routes,a.route_id)
    local stop=route and find(route.stops,a.stop_id)
    if not stop then return end
    -- The Done button moves left with the window. Keep it out of the
    -- title match, even if a generated stop name was cut off before it.
    local width=math.min(52,w-47-62)
    local title=G.trim(text(62,6,width))
    local name=title:match('^Set conditions for (.+)%.$') or title:match('^Настроить условия (.+)%.$')
    local generated=stop.name=='' and (title:find('^Set conditions for') or title:find('^Настроить условия'))
    if generated then name='Остановка '..stop.id end
    if name then
        local v=name..'. Условия отправления'
        if #v>width then v='Отправление — '..name end
        if #v>width and generated then v='Ост. '..stop.id..'. Условия' end
        if #v<=width then paint(62,6,title,v) end
    end
    local rows=stop.conditions
    local first=math.max(0,a.scroll_position)
    for j=0,math.min(2,#rows-first-1) do
        local c=rows[first+j]
        local y=14+7*j
        -- Some native captions extend through the remove button. Clear
        -- their actual tail too, without writing past the window.
        local original=G.trim(text(62,y,math.min(72,w-62)))
        -- With three or more digits the native text starts one cell
        -- before the left edge of the numeric field.
        local area=text(63,y+3,13)
        local before=G.trim(area)
        local percent=G.trim(text(100,y+3,6))
        local n=tonumber(before:match('^(%d+)'))
        local p=tonumber(percent:match('^(%d+)%%'))
        if c and p==c.load_percent and n and n*1200==c.timeout and G.trim(original)~='' then
            local line,load,number=description(c.mode,c.direction,c.timeout,p,c.flags.desired,c.flags.at_most)
            if line and #line<=59 and #load<=59 and #number<=8 then
                paint(62,y+1,text(62,y+1,#load),load,62,y)
                paint(62,y,original,line)
                -- The day picker is eight cells wide. Preserve the button's
                -- colour even when centering a shorter translated number.
                local at=62+(area:find('%d') or 4)
                local left,right=math.min(at,66),math.max(at+#before,74)
                local padding=66-left+(8-#number)//2
                local value=string.rep(' ',padding)..number
                paint(left,y+3,text(left,y+3,right-left),value,at,y+3)
            end
        end
    end
end
return {haul_draw=draw,haul_rule=description}
end
