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
return {site_finder=draw,finder_value=label}
end
