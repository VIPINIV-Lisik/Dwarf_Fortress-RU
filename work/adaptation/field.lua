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
local function ability(x,h,text,paint)
    local prompt=text(x,h-9,77):gsub(' +$','')
    local ru=target(prompt)
    if ru and #ru<=76 then paint(x,h-9,prompt,ru) end
    local ctl=text(x,h-8,77):gsub(' +$','')
    local key=ctl:match('^Click a target or move the cursor and press (.-)%.$')
    if key and #key<18 then paint(x,h-8,ctl,'Щёлкните по цели или наведите курсор и нажмите '..key..'.') end
end
local stage_names={[0]='Рассказать историю',[1]='Прочесть стихи',[2]='Сыграть музыку',
    [3]='Станцевать',[20]='Произнести проповедь',[30]='Сочинить стихи'}
local function perform(p,x,h,text,paint)
    if not (p.mode==0 or p.mode==1 or p.mode==11) or p.scroll_position_choice~=0
        or p.entering_filter or p.filter_str~='' or #p.choice>16 or h<52 then return end
    local y0
    -- The space below the header is rounded to a whole number of rows.
    for y=math.max(h-54,1),h-12 do
        if text(x+83,y,1)=='Г' and text(x+83,y,6)=='Готово' then y0=y+3 break end
    end
    if not y0 then return end
    local screen=dfhack.screen
    local keypen
    local lines={}
    for i=0,#p.choice-1 do
        local y=y0+3*i
        if y>=h-7 then break end
        local key=string.char(97+i)
        local entry=p.choice[i]
        local s=entry.print_name
        if s and #s>1 and #s<78 then
            local left=x-9
            local line=text(left,y,97)
            local pos=line:find(s,1,true)
            if pos then
                local st=left+pos-1
                if st>x and text(x,y,1)==key then keypen=screen.readTile(x,y,false) end
                local ru=p.mode==0 and stage_names[entry.type] or s
                if st~=x+2 or ru~=s then
                    lines[#lines+1]={y=y,from=st,name=ru,orig=s,pen=screen.readTile(st,y,false),key=key}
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
    if mi.help.open then
        local kind=a.movement_options.open and 'movement' or a.sleep.open and 'sleep'
        local bottom=kind and G.popup_limit(w,h,text,kind)
        if not bottom or h-13<=bottom then return end
        if kind=='movement' then G.popup_text(mi.help,w,h,text,paint) end
    end
    if a.assume_identity.open and G.identity_draw then G.identity_draw(a.assume_identity,w,h,text,paint) return end
    if a.barter.open and G.barter_draw then G.barter_draw(a.barter,w,h,text,paint) return end
    if a.conversation.open and G.dialogue_draw then G.dialogue_draw(a.conversation,w,h,text,paint) end
    if a.sleep.open then
        local prompt=text(x,h-13,82):gsub(' +$','')
        local phrase=sleep_phrase(prompt)
        if phrase then paint(x,h-13,prompt,phrase) end
    elseif a.movement_options.open then movement(x,h,text,paint)
    elseif a.create.open then create(a.create,x-5,h,text,paint)
    elseif a.abilities.open and a.abilities.targeting then ability(x,h,text,paint)
    elseif a.perform.open then perform(a.perform,x-1,h,text,paint) end
    if text(0,0,2)=='W'..string.char(176) and text(w-2,0,2)==string.char(176)..'E' then
        paint(0,0,'W','З')
        paint(w-1,0,'E','В')
    end
end
return {adventure_view=draw,rest_time=sleep_phrase,ability_target=target}
end
