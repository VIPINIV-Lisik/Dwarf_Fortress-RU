-- Settings assembled from numbers or generic words by the native UI.
-- Keep key assignments, editable values and the user's macro names intact.
return function()
local key_names={
    ['Дом']='Home',['Удалить']='Delete',Up='Вверх',Space='Пробел',At='@',
}
-- The two screens share an eight-cell button, with different right margins.
local function done(x,y,text,paint)
    if text(x,y,8)=='  Готово' then
        paint(x+1,y,' Готово','Готово ',x+2,y)
    end
end
local function legend_header(w,h,text,paint)
    if w>=64 and h>=3 and text(4,2,11)=='Экспорт XML' then
        done(w-10,2,text,paint)
    end
end
local function options(s,w,h,text,paint)
    if w>=64 and h>=4 and text(3,2,5)=='Видео' and text(40,2,9)=='Сообщения' then
        done(w-12,3,text,paint)
    end
    if s.current_mode==2 and w>=64 then
        for y=8,h-5,3 do
            if text(6,y,1)=='Д' then
                local line=text(6,y,50)
                local i=line:match('^Допустимо от %-?%d+ ()to %-?%d+ *$')
                if i then paint(5+i,y,'to','до') end
            end
        end
    elseif s.current_mode==3 and w>=110 then
        local cat=s.keybinding_selected_category
        if cat<0 or cat>3 then return end
        for y=7,h-6,3 do
            local old=text(85,y,9):gsub(' +$','')
            local name=key_names[old]
            if name then paint(85,y,old,name) end
        end
    end
end
return {options_settings=options,legend_header=legend_header}
end
