-- NEW is a command in the roster but the literal placeholder for a newly
-- created world-generation preset. Do not write to the native preset.
return function(G)
local function params(s,w,h,text,paint)
    if w<113 or h<32 or text(w-39,3,11)~='Новый набор' then return end
    if text(w-19,3,8)=='  Запись' then
        paint(w-19,3,'  Запись','Записать',w-17,3)
    end
    if text(w-9,3,8)==' Открыть' then
        paint(w-9,3,' Открыть','Открыть ',w-8,3)
    end
    local presets=s.worldgen_presets
    local function placeholder(i,x,y)
        if i<0 or i>=#presets or presets[i].title~='NEW' then return end
        local old=text(x,y,21):gsub(' +$','')
        if old=='Назначить' or old=='NEW' then paint(x,y,old,'НОВЫЙ НАБОР') end
    end
    if s.param_list_open then
        local i=s.scroll_position_param_list
        for y=6,h-5,3 do
            if i>=#presets then break end
            placeholder(i,3,y)
            i=i+1
        end
    elseif not s.entering_param_name then
        placeholder(s.sel_param,4,6)
    end
end
return {world_params=params}
end
