-- Text in the fortress preparation screens is assembled from several
-- native fragments. Keep the buttons, skills and selected values intact.
return function(G)
local function points(n)
    local x=n%100
    local form='очков'
    if x<11 or x>14 then
        local y=x%10
        if y==1 then form='очко'
        elseif y>=2 and y<=4 then form='очка' end
    end
    return n..' '..form
end
local function confirm(budget,skills)
    local a={}
    if budget>0 then a[#a+1]=points(budget)..' на покупки' end
    if skills>0 then a[#a+1]=points(skills)..' навыков' end
    if #a==0 then return 'Вы уверены?' end
    return 'Вы уверены? Осталось '..table.concat(a,' и ')..'.'
end
local function fixrange(line)
    local a,b=line:match('^Допустимо от (%-?%d+) to (%-?%d+)$')
    if a then return 'Можно задать от '..a..' до '..b end
end
local function ranges(w,h,text,paint)
    for y=11,h-6,3 do
        local old=text(9,y,55):gsub(' +$','')
        local ru=fixrange(old)
        if ru then paint(9,y,old,ru) end
    end
end
local function footer(s,w,h,text,paint)
    local y=h-5
    local row=text(0,y,w)
    if s.embark_confirmation then
        local l=row:find('Вы уверены?',1,true)
        local r=row:find('Всё готово!',1,true)
        if l and r and r>l then
            local skills=0
            for _,u in ipairs(s.dwarf_info) do skills=skills+u.skill_picks_left end
            local ru=confirm(s.points_remaining,skills)
            if #ru<=r-l-2 then paint(l-1,y,row:sub(l,r-2):gsub(' +$',''),ru) end
        end
    elseif s.saving_profile~=0 then
        local l=row:find('СохранитьОтмена',1,true)
        if l then paint(l-1,y,'Сохранить','Записать') end
    end
end
local function prep(s,w,h,text,paint,fns)
    if w<112 or h<42 then return end
    if s.doing_custom_settings then ranges(w,h,text,paint) return end
    if dfhack.gui.matchFocusString('setupdwarfgame/Default',s) then return end
    footer(s,w,h,text,paint)
    if dfhack.gui.matchFocusString('setupdwarfgame/Items',s) then
        fns.outfit_draw(s,w,h,text,paint,fns)
        return
    end
    if dfhack.gui.matchFocusString('setupdwarfgame/Animals',s) then
        fns.animal_list(s,w,h,text,paint)
        return
    end
    if dfhack.gui.matchFocusString('setupdwarfgame/Dwarves',s) then
        local x=math.floor(w/2)+8
        if not text(x,5,21):find('Доступные навыки',1,true) then return end
        local who=s.selected_u
        if who<0 or who>=#s.dwarf_info then return end
        local u=s.dwarf_info[who]
        local tail=text(w-35,5,31)
        local lo=tail:find('%d+ очк')
        if lo then
            local old=tail:sub(lo):gsub(' +$','')
            local ru=u.skill_picks_left==0 and 'Все очки распределены' or 'Доступно '..points(u.skill_picks_left)..' навыков'
            if #ru<=31 then
                local a=w-35+lo-1
                local pen=dfhack.screen.readTile(a,5,false)
                if pen then
                    local skip=math.max(0,#old-#ru)
                    dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},
                        a+#old-#ru-skip,5,string.rep(' ',skip)..ru,false)
                end
            end
        end
        local tab=s.current_skill_tab
        if tab<0 or tab>=#s.embark_skills then return end
        local list=s.embark_skills[tab]
        local off=s.scroll
        local width=w-17-x
        for y=9,h-12,3 do
            if off<0 or off>=#list then break end
            local j=list[off]
            local old=text(x,y,width):gsub(' +$','')
            if old~='' then
                local code=df.job_skill[j]
                local level=u.skilllevel[j]
                local ru=level==0 and fns.skill_names[code] or fns.skill_label(code,level,nil,width)
                if ru and level==0 and 11+#ru<=width then ru=ru..' — нет опыта' end
                if ru and #ru<=width then paint(x,y,old,ru) end
            end
            off=off+1
        end
    end
end
return {embark_draw=prep,embark_points=points,embark_confirm=confirm,embark_range=fixrange}
end
