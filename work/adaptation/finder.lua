-- The site finder reuses English adjectives for options of different
-- genders. Keep all filter IDs, selected values and arrows in native code.
return function(G)
local grades={'Низкая','Средняя','Высокая'}
local cases={
    [2]={'Спокойные','Дикие','Нетронутые'},
    [3]={'Добрый','Обычный','Злой'},
    [4]=grades,[5]=grades,
    [6]={'Скудные','Умеренные','Обильные'},
    [7]={'Слабый','Средний','Сильный'},
    -- Positive choices are upper limits, verified against region finder ranks.
    [19]={'Нет почвы','Тонкий слой','Средний слой','Глубокий слой'},
}
local titles={[2]='Окрестности',[3]='Дух края',[8]='Камень для флюса',
              [9]='Слабый аквифер',[10]='Мощный аквифер',[19]='Почва (макс.)'}
local function label(id,value,s)
    if id<=1 then return end
    if id>=30000 then
        if s=='Любое' or s=='Any' then return 'Неважно' end
        return
    end
    if value==-1 then return 'Неважно' end
    if cases[id] then return cases[id][value+1] end
end
local function draw(scr,w,h,text,paint)
    if w<100 or h<42 or not scr.doing_site_finder then return end
    local first=scr.scroll_position_param
    local ids=scr.find_param_list
    local x=w-42
    local status=text(x,37,29)
    local numerator,denominator=status:match('^(%D*%d+) of (%d+)')
    if numerator and denominator then
        local before=numerator..' of '..denominator
        paint(x,37,before,numerator..' из '..denominator)
    end
    for j=0,math.min(10,#ids-first-1) do
        local y=3+3*j
        local id=ids[first+j]
        local left=G.trim(text(x,y,18))
        local old=G.trim(text(x+18,y,16))
        if left~='' and old~='' then
            local title=titles[id]
            if title then paint(x,y,left,title) end
            local choice=id>=0 and id<#scr.find_param and scr.find_param[id] or nil
            local shown=label(id,choice,old)
            if shown then paint(x+18,y,old,shown) end
        end
    end
end
-- Map cards are laid out independently from the search filters. Only
-- replace known labels within a complete card, leaving map names intact.
local trees={
    ['Нет']='Деревьев нет',['Очень мало']='Деревьев очень мало',
    ['Редко']='Деревья растут редко',['Редколесье']='Редколесье',
    ['Густой лес']='Густой лес',
}
local plants={
    ['Нет']='нет',['Очень мало']='скудная',['Редко']='редкая',
    ['Умеренно']='умеренная',['Густо']='густая',
}
local surroundings={
    ['Тихое']='безмятежные',['Спокойное']='спокойные',['Радостное']='радостные',
    ['Жуткое']='зловещие',['Проклятое']='проклятые',['Ужасающее']='ужасающие',
    ['Дикие дебри']='дикие дебри',['Радостные дебри']='радостные дебри',['Глушь']='глушь',
}
local deposits={
    ['Глина близко']='Глина у поверхности',
    ['Песок близко']='Песок у поверхности',
    ['Глина близко  Песок близко']='Глина и песок у поверхности',
    ['Глина близко  Песок']='Глина у поверхности, песок',
    ['Глина         Песок близко']='Глина, песок у поверхности',
}
local function settlement(value,site)
    local dark=value:match('^Тёмный (гоблинский .+)$')
    if dark then return site('Тёмный '..G.uncap(site(dark))) end
    if value:match('^[^ ]+ий .+$') then return site(value) end
end
local features={
    Mountain='Гора',Volcano='Вулкан',Brook='Ручей',Stream='Поток',
    ['Minor River']='Малая река',['Major River']='Крупная река',River='Река',
}
local function trip(body)
    local n,dir=body:match('^(%d+) дней пути на ([СЮЗВ]+)$')
    if n then
        local x=tonumber(n)
        local days=(x%100>=11 and x%100<=14) and 'дней' or x%10==1 and 'день'
            or (x%10>=2 and x%10<=4) and 'дня' or 'дней'
        return n..' '..days..' пути на '..dir
    end
    local when=body:match('^(.+) на [СЮЗВ]+$')
    if when=='День пути' or when=='Полдня пути' or when=='Почти день пути'
        or when=='Больше дня пути' then return G.uncap(body) end
end
local function landscape(w,h,text,paint,site)
    if w<100 or h<42 then return end
    local x=w-38
    if text(x,5,12)~='Температура:' or text(x,8,12)~='Окрестности:' then return end
    local function change(y,dx,fn)
        local old=text(x+dx,y,37-dx):gsub(' +$','')
        local val=fn(old)
        if val and val~=old and #val<=37-dx then
            local p=old:match('^.-: ')
            if p and val:sub(1,#p)==p then
                paint(x+dx+#p,y,old:sub(#p+1),val:sub(#p+1))
            else paint(x+dx,y,old,val) end
        end
    end
    change(5,0,function(s)
        local v=s:match('^Температура: (.+)$')
        if v then return 'Температура: '..G.uncap(v) end
    end)
    change(6,0,function(s) return trees[s:match('^Деревья: (.+)$')] end)
    change(7,0,function(s)
        local name=plants[s:match('^Прочая растительность: (.+)$')]
        if name then return 'Прочая растительность: '..name end
    end)
    change(8,0,function(s)
        local name=surroundings[s:match('^Окрестности: (.+)$')]
        if name then return 'Окрестности: '..name end
    end)
    for y=10,16 do
        if text(x,y,1):find('[A-Z]') then
            change(y,0,function(s)
                local kind,name=s:match('^([A-Za-z ]+): (.+)$')
                if features[kind] then return features[kind]..': '..name end
            end)
        end
    end
    if text(x+1,11,1)=='"' then
        change(12,1,function(s) return settlement(s,site) end)
    end
    change(17,0,function(s) return deposits[s] end)
    if text(x,25,7)~='Соседи:' then return end
    for y=28,h-2,2 do
        if text(x+1,y,14)~='До поселения: ' and text(x+1,y,9)~='Поселение' then break end
        change(y,1,function(s)
            local body=s:match('^До поселения: (.+)$')
            if not body then return end
            if body=='Здесь' then return 'Поселение здесь' end
            local dir=body:match('^Рукой подать на ([СЮЗВ]+)$')
            if dir then return 'Поселение рядом, на '..dir end
            local val=trip(body)
            if val then return 'До поселения: '..val end
        end)
    end
end
return {site_finder=draw,finder_value=label,landscape=landscape}
end
