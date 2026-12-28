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
    if w<132 or h<37 or not a.open or mi.help.open then return end
    if not dfhack.gui.matchFocusString('dwarfmode/HaulingStopConditions',scr) then return end
    -- Leave the short dictionary caption in place beside the Done button
    -- when the full hint cannot fit between columns 62 and w-48.
    local hint='Для отправления хватит одного условия.'
    local short='Достаточно одного.'
    if 62+#hint<=w-47 and text(62,7,#short)==short then
        paint(62,7,short,hint)
    end
    local route=find(df.global.plotinfo.hauling.routes,a.route_id)
    local stop=route and find(route.stops,a.stop_id)
    if not stop then return end
    local title=G.trim(text(62,6,52))
    local name=title:match('^Set conditions for (.+)%.$')
    if name then
        local v=name..'. Условия отправления'
        if #v>51 then v='Отправление — '..name end
        if #v<=51 then paint(62,6,title,v) end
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
                local pen=dfhack.screen.readTile(62,y,false)
                local ink={fg=pen.fg,bg=pen.bg,bold=pen.bold}
                paint(62,y,original,line)
                dfhack.screen.paintString(ink,62,y+1,load,false)
                -- The day picker is eight cells wide. Preserve the button's
                -- colour even when centering a shorter translated number.
                local at=62+(area:find('%d') or 4)
                local pday=dfhack.screen.readTile(at,y+3,false)
                if pday and pday.ch and pday.ch>=48 and pday.ch<=57 then ink={fg=pday.fg,bg=pday.bg,bold=pday.bold} end
                local left=math.floor((8-#number)/2)
                if at<66 then dfhack.screen.paintString(ink,at,y+3,string.rep(' ',66-at),false) end
                if at+#before>74 then dfhack.screen.paintString(ink,74,y+3,string.rep(' ',at+#before-74),false) end
                dfhack.screen.paintString(ink,66,y+3,string.rep(' ',left)..number..string.rep(' ',8-#number-left),false)
            end
        end
    end
end
return {haul_draw=draw,haul_rule=description}
end
