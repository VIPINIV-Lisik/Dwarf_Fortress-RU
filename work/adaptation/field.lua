-- Dynamic choice panels in Adventure. Never change ids, selection or timing.
return function(G)
local hours={}
for i,v in ipairs({'one','two','three','four','five','six','seven','eight','nine','ten',
    'eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen',
    'twenty','twenty-one','twenty-two','twenty-three','twenty-four'}) do hours[v]=i end
local function sleep_phrase(s)
    local wait=s:find('staying awake',1,true) or s:find('бодрствовать',1,true)
        or s:find('без сна',1,true)
    local sleep=s:find('sleep as necessary',1,true) or s:find('поспите',1,true)
        or s:find('отдохнёте',1,true)
    if not wait and not sleep then return end
    if s:find('dawn',1,true) or s:find('до рассвета',1,true) or s:find('рассвета без сна',1,true) then
        return wait and 'Вы дождётесь рассвета без сна.' or 'Вы отдохнёте до рассвета и поспите, если понадобится.'
    end
    local v=s:match('([a-z%d%-]+) час') or s:match('([a-z%d%-]+) hour')
    local n=v and (tonumber(v) or hours[v])
    if not n or n<1 or n>24 then return end
    local phrase=tostring(n)..((n==1 or n==21) and ' час' or (n<=4 or n>=22) and ' часа' or ' часов')
    return wait and 'Вы проведёте '..phrase..' без сна.' or 'Вы отдохнёте '..phrase..' и поспите, если понадобится.'
end
local gait={
    ['Фантастический']='Исключительная',['Хороший']='Хорошая',['Великолепный']='Великолепная',
    ['Наилучший возможный']='Наилучшая',['Средне']='Средняя',['Плохой']='Плохая',
    ['Ужасный']='Очень плохая',['Отвратительный']='Крайне низкая',['Худший из возможных']='Наихудшая',
    ['Великий']='Отличная',['Нормальный']='Обычная',['Прекрасный']='Прекрасная',
}
local function movement(x,h,text,paint)
    local y=h-48
    if y<0 then return end
    local title=text(x,y,34):gsub(' +$','')
    local name=title:match('^Как (.-) будете двигаться%?$') or title:match('^Как (.-) будет двигаться%?$')
    if name and (name=='you' or name=='Вы' or name=='вы') then
        paint(x,y,title,'Как вы будете двигаться?')
    end
    if text(x,h-22,10)~='Скрытность' then return end
    local old=text(x,h-20,44):gsub(' +$','')
    if gait[old] then paint(x,h-20,old,gait[old]) end
    local light=text(x+54,h-19,28):gsub(' +$','')
    if light=='Очистить' or light=='Clear' then paint(x+54,h-19,light,'Ясная погода') end
end
local craft_lines={
    ['Мясник']='Разделать тушу',
    ['Butcher']='Разделать тушу',
    ['Нет туши.']='Поблизости нет туши.',
    ['Изготовить острый камень']='Заострить камень',
    ['Изготовление поделок из кости с помощью острого оружия или инструмента.']='Для резьбы по кости нужно острое оружие или инструмент.',
    ['Нужно: Камешек [расходуется], Камешек [сохранится]']='Один камешек для заготовки, второй для обработки. Второй останется у вас.',
    ['Нужно: Тупой камешек [расходуется], Камешек [сохранится]']='Нужны тупой камешек и второй для обработки. Второй останется у вас.',
    ['Нужно: Ветка [расходуется], Острый предмет [сохранится]']='Нужны ветка и острый предмет. Вы потратите только ветку.',
    ['Нужно: Растительная ветка [расходуется], Острый предмет [сохранится]']='Нужны ветка и острый предмет. Вы потратите только ветку.',
    ['Нужно: Топорище [расходуется], Острый камешек [расходуется]']='На изготовление уйдут топорище и острый камешек.',
    ['Нужно: Свежая костяная часть тела [расходуется], Острый предмет [сохранится]']='Нужны свежая кость и острый предмет. Вы потратите только кость.',
}
local function create(c,x,h,text,paint)
    if c.mode~=0 or c.scroll_position<0 then return end
    for y=h-8,math.max(1,h-8-3*(#c.reaction_list-1)),-3 do
        if text(x+1,y,2):match('^[a-zA-Z] $') then
            local line=text(x+3,y,85):gsub(' +$','')
            if craft_lines[line] then paint(x+3,y,line,craft_lines[line]) end
            local desc=text(x+4,y+1,84):gsub(' +$','')
            if craft_lines[desc] then paint(x+4,y+1,desc,craft_lines[desc]) end
        end
    end
end
local targets={creature='существо',unit='существо',item='предмет',location='место',tile='клетку',
    ['существо']='существо',['предмет']='предмет',['место']='место',['клетка']='клетку'}
local function target(s)
    local entity,i,n,more=s:match('([^ ]+) %((%d+) of (%d+)(.-)%)%.?$')
    if not entity then entity,i,n,more=s:match('([^ ]+) %((%d+) из (%d+)(.-)%)%.?$') end
    if not (entity and targets[entity]) then return end
    if more:find('adjacent',1,true) or more:find('смежн',1,true) or more:find('соседн',1,true) then
        more=', только на соседней клетке'
    elseif more:find('own tile',1,true) or more:find('сво',1,true) then
        more=', только на своей клетке'
    elseif more~='' then
        more=more:gsub('range ','дальность '):gsub('граница ','дальность '):gsub('disturber only','только источник помехи')
    end
    if more:find('[A-Za-z]') then return end
    return 'Выберите '..targets[entity]..' ('..i..' из '..n..more..').'
end
-- The same prompt belongs to both ability selection and projectile aiming.
-- Carry the displayed key and its original emphasis over to the Russian text.
local function key_hint(x,y,width,ctl,pos,key,prefix,suffix,paint)
    if not key or #key==0 or #key>=18 or #prefix+#key+#suffix>width then return end
    local screen=dfhack.screen
    local ink=screen and screen.readTile and screen.readTile(x+pos-1,y,false)
    paint(x,y,ctl,prefix..key..suffix)
    if ink and screen.paintString then
        screen.paintString({fg=ink.fg,bg=ink.bg,bold=ink.bold},x+#prefix,y,key,false)
    end
end
local function target_prompt(x,y,width,text,paint)
    local ctl=text(x,y,width):gsub(' +$','')
    local pos,key=ctl:match('^Click a target or move the cursor and press ()(.-)%.$')
    key_hint(x,y,width,ctl,pos,key,'Щёлкните по цели или наведите курсор и нажмите ','.',paint)
end
local function aim_prompt(p,x,h,text,paint)
    if not p.show_no_prepped_ammo_warning then return target_prompt(x,h-8,66,text,paint) end
    target_prompt(x,h-11,66,text,paint)
    local warning=text(x,h-9,88):gsub(' +$','')
    if warning:find('^Предупреждение: перед выстрелом оружие будет заряжено ') then
        paint(x,h-9,warning,'Сначала нужно зарядить оружие. Это займёт время.')
    end
    local ctl=text(x,h-8,80):gsub(' +$','')
    local pos,key=ctl:match('^Вы can prepare in advance with ()(.-) or from the inventory menu%.$')
    if not key then pos,key=ctl:match('^You can prepare in advance with ()(.-) or from the inventory menu%.$') end
    key_hint(x,h-8,66,ctl,pos,key,'Зарядить заранее можно клавишей ',' или через инвентарь.',paint)
end
local function ability(x,h,text,paint)
    local prompt=text(x,h-9,77):gsub(' +$','')
    local ru=target(prompt)
    if ru and #ru<=76 then paint(x,h-9,prompt,ru) end
    target_prompt(x,h-8,77,text,paint)
end
local stage_names={[0]='Рассказать историю',[1]='Прочесть стихи',[2]='Сыграть музыку',
    [3]='Станцевать',[20]='Произнести проповедь',[30]='Сочинить стихи'}
local stage_titles={
    [1]='О ком или о чём рассказать?',[2]='О каком месте рассказать?',
    [3]='О ком рассказать?',[4]='Выберите тему рассказа.',[5]='О каком крае рассказать?',
    [6]='Выберите событие для рассказа.',
    [7]='Какие стихи прочесть?',[8]='Что сыграть?',[10]='Что станцевать?',
    [11]='О чём будет проповедь?',[12]='Кому посвятить проповедь?',
    [13]='Выберите тему проповеди.',[14]='Какую ценность поддержать?',
    [15]='Против какой ценности выступить?',
}
local function perform(p,x,h,text,paint,edge)
    local title=stage_titles[p.mode]
    if (p.mode~=0 and not title) or p.entering_filter or p.filter_str~='' or h<52 then return end
    local offset=p.scroll_position_choice
    if offset<0 or offset>=#p.choice then return end
    local y0
    -- The space below the header is rounded to a whole number of rows.
    for y=math.max(h-54,1),h-12 do
        if text(x+83,y,1)=='Г' and text(x+83,y,6)=='Готово' then y0=y+3 break end
    end
    if not y0 then return end
    -- DF clamps its last page at draw time, leaving the raw offset
    -- unchanged. The 67-row window shows one more shortcut than 66.
    local page=math.floor((h-9-y0)/3)
    if page<1 then return end
    offset=math.min(offset,math.max(0,#p.choice-page))
    local old='Что вы хотите сделать?'
    if title and (not edge or x+1+#title<=edge) and text(x+1,y0-3,#old)==old then
        paint(x+1,y0-3,old,title)
    end
    -- Names are centred using the original byte count. Some long labels
    -- cover their shortcut. Borrow its colour from an intact neighbour.
    local screen=dfhack.screen
    local keypen
    local lines={}
    for i=0,math.min(25,page-1,#p.choice-1-offset) do
        local y=y0+3*i
        if y>=h-7 then break end
        local key=string.char(97+i)
        local entry=p.choice[i+offset]
        local s=entry.print_name
        if s and #s>1 and #s<=78 then
            local left=x-9
            local line=text(left,y,97)
            local shown=s
            local pos=line:find(s,1,true)
            -- The tutorial can hide the right end of a topic. Only
            -- reposition the exact visible prefix up to the panel edge.
            if edge and not pos and (p.mode==1 or p.mode==11) then
                local visible=line:sub(1,edge+2-left)
                local start=visible:find(s:sub(1,8),1,true)
                local prefix=start and visible:sub(start)
                if prefix and #prefix>=8 and #prefix<#s and prefix==s:sub(1,#prefix) then
                    pos=start
                    shown=prefix
                end
            end
            -- A personal name can look like an inflected common noun.
            -- Restore a story title only when its key, beginning and end
            -- still match the active event. Keep the saved event intact.
            if not pos and p.mode==6 and entry.type==12 and not edge and #s>=24 then
                local actual=line:sub(10,91):match('^'..key..' *(.-) *$')
                if actual and #actual>=24 and actual:sub(1,10)==s:sub(1,10)
                    and actual:sub(-10)==s:sub(-10) then
                    shown=actual
                    pos=line:find(actual,1,true)
                end
            end
            if pos then
                local st=left+pos-1
                local has_key=text(x,y,1)==key
                if st>x and has_key then keypen=screen.readTile(x,y,false) end
                local ru=p.mode==0 and stage_names[entry.type] or s
                if (p.mode==14 and entry.type==27) or (p.mode==15 and entry.type==28) then
                    ru=G.value_caption(s)
                end
                if (st<=x or has_key) and (st~=x+2 or ru~=shown) and (not edge or x+2+#ru<=edge) then
                    lines[#lines+1]={y=y,from=st,name=ru,orig=shown,pen=screen.readTile(st,y,false),key=key}
                end
            end
        end
    end
    for _,row in ipairs(lines) do
        if row.pen and (row.from>x or keypen) then
            local pen={fg=row.pen.fg,bg=row.pen.bg,bold=row.pen.bold}
            local left=math.min(row.from,x+1)
            local len=math.max(row.from+#row.orig,x+2+#row.name)-left
            screen.paintString(pen,left,row.y,string.rep(' ',len),false)
            screen.paintString(pen,x+2,row.y,row.name,false)
            if row.from<=x then
                screen.paintString({fg=keypen.fg,bg=keypen.bg,bold=keypen.bold},x,row.y,row.key,false)
            end
        end
    end
end
local function draw(mi,scr,w,h,text,paint)
    if mi.view_sheets.open or w<110 or h<36 then return end
    local a=mi.adventure
    local x=math.floor(w/2)-44
    if text(0,0,2)=='W'..string.char(176) and text(w-2,0,2)==string.char(176)..'E' then
        paint(0,0,'W','З')
        paint(w-1,0,'E','В')
    end
    if mi.help.open then
        -- The projectile guide leaves the entire instruction line visible
        -- beneath it. The exact prompt match refuses a partially covered row.
        if a.aim_projectile and a.aim_projectile.open and not a.aim_projectile.aiming_carefully
            and not a.option_list.open and h>=55 then
            return aim_prompt(a.aim_projectile,x+10,h,text,paint)
        end
        if a.perform.open and mi.help.context==62 then
            local _,edge=G.popup_limit(w,h,text,'perform')
            if edge then perform(a.perform,x-1,h,text,paint,edge) end
            return
        end
        local kind=a.movement_options.open and 'movement' or a.sleep.open and 'sleep'
        local bottom=kind and G.popup_limit(w,h,text,kind)
        if not bottom or h-13<=bottom then return end
        if kind=='movement' then G.popup_text(mi.help,w,h,text,paint) end
    end
    if not mi.help.open then
        local log=a.announcements
        G.inventory_feedback(df.global.world.status.adv_announcement,log.open and log.adv_announcement,w,h,text,paint)
    end
    if a.assume_identity.open and G.identity_draw then G.identity_draw(a.assume_identity,w,h,text,paint) return end
    if a.barter.open and G.barter_draw then G.barter_draw(a.barter,w,h,text,paint) return end
    if a.aim_projectile and a.aim_projectile.open and G.projectile_draw then
        if not a.option_list.open and not a.aim_projectile.aiming_carefully then
            return aim_prompt(a.aim_projectile,x+10,h,text,paint)
        end
        return G.projectile_draw(a,scr,w,h,text,paint)
    end
    if a.conversation.open and G.dialogue_draw then G.dialogue_draw(a.conversation,w,h,text,paint) end
    if a.sleep.open then
        local prompt=text(x,h-13,82):gsub(' +$','')
        local phrase=sleep_phrase(prompt)
        if phrase then paint(x,h-13,prompt,phrase) end
    elseif a.movement_options.open then movement(x,h,text,paint)
    elseif a.create.open then create(a.create,x-5,h,text,paint)
    elseif a.abilities.open and a.abilities.targeting then ability(x,h,text,paint)
    elseif a.perform.open then perform(a.perform,x-1,h,text,paint) end
end
return {adventure_view=draw,rest_time=sleep_phrase,ability_target=target}
end
