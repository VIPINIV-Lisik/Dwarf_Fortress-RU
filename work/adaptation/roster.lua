-- Presentation of people, professions and domestic animals. Names are read
-- only. Leave unknown/custom job descriptions and all user edits alone.
return function(G)
local roles={}
local function add(s) roles[G.lower(s)]=true end
for _,v in pairs(G.d.office or {}) do add(v) end
for line in ([[
шахтёр|мастер по дереву|чеканщик|каменщик|металлург|мастер по камню|рыбопромысловик|рыбак|фермер|земледелец
егерь|ветеринар|дрессировщик|охотник|ловчий|препаратор животных|плавильщик|оружейник|бронник|кузнец
ювелир|огранщик|инкрустатор|ремесленник|резчик по дереву|камнерез|кожевник|косторез|ткач|портной
стеклодув|гончар|глазуровщик|восколей|добытчик нитей|плотник|изготовитель луков|препаратор рыбы|чистильщик рыбы|лесоруб
сыровар|дояр|повар|молотильщик|мельник|мясник|дубильщик|красильщик|гравёр|травник
пивовар|мыловар|варщик поташа|варщик щёлока|углежог|стригальщик|прядильщик|прессовщик|пчеловод|инженер
механик|осадный инженер|артиллерист|оператор насосов|врач|диагност|костоправ|зашиватель ран|хирург
лидер экспедиции|глава экспедиции|командир ополчения|капитан ополчения|главный лекарь|торговый посредник|счетовод|шериф|гонец
чиновник|управленец|управляющий|ребёнок|младенец|дворф|дворфиха|крестьянин|поселянин|носильщик|рабочий|администратор
шут|артист|бард|танцор|поэт|музыкант|учёный|писец|прорицатель|жрец|верховный жрец|проповедник|трактирщик
арбалетчик|лучник|мечник|топорщик|копейщик|борец|булавоносец|молотобоец|новобранец|рекрут|дозорный|стражник
мастер топора|мастер меча|мастер булавы|мастер копья|мастер молота|мастер арбалета|мастер лука|чемпион|воин
охотник на монстров|охотник на чудищ|дварфийский ребёнок|дварфийский младенец|эльфийский ребёнок
гоблинский ребёнок|человеческий ребёнок|эльфийский младенец|гоблинский младенец|человеческий младенец
]]):gmatch('[^|\r\n]+') do add(line) end
local prefixes={}
for s in pairs(roles) do
    for i=3,#s do
        local k=s:sub(1,i)
        if prefixes[k] and prefixes[k]~=s then prefixes[k]=true else prefixes[k]=s end
    end
end
local function parsed(s,detached)
    local prefix,name=s:match('^(.*, )([^,]+),?$')
    if not name and detached then prefix,name='',s:gsub(',$','') end
    if not name then return end
    local low=G.lower(name)
    if roles[low] then return prefix,low end
    local head=low:match('^(.-)%.%.%.$')
    if not head then return end
    local role=prefixes[head]
    if role then return prefix,type(role)=='string' and role or low end
end
local function normalized(s,detached,limit)
    local prefix,role=parsed(s,detached)
    if not role then return end
    local val=prefix..(prefix=='' and G.cap(role) or role)
    if limit and #val>limit then
        local original=s:sub(#prefix+1)
        local lower=G.lower(original)
        return prefix..(prefix=='' and G.cap(lower) or lower)
    end
    return val
end
local domestic={
    ['ничей']={'ручной','одомашненный'},['ничья']={'ручная','одомашненная'},
    ['ничьё']={'ручное','одомашненное'},['ничьи']={'ручные','одомашненные'},
    ['бродячий']={'ручной','одомашненный'},['бродячая']={'ручная','одомашненная'},
    ['бродячее']={'ручное','одомашненное'},['бродячие']={'ручные','одомашненные'},
}
local young={
    ['козлёнок козы']='козлёнок',['ягнёнок овцы']='ягнёнок',['поросёнок свиньи']='поросёнок',
    ['щенок собаки']='щенок',['котёнок кошки']='котёнок',['жеребёнок лошади']='жеребёнок',
    ['утёнок утки']='утёнок',['гусёнок гуся']='гусёнок',['телёнок коровы']='телёнок',
    ['цыплёнок курицы']='цыплёнок',['ослёнок осла']='ослёнок',['крольчонок кролика']='крольчонок',
    ['индюшонок индейки']='индюшонок',['детёныш собаки']='щенок',['детёныш кошки']='котёнок',
}
local function animal(name)
    local a,kind=G.lower(name):match('^([^ \t\r\n]+) (.+)$')
    local d=domestic[a]
    if d and kind and not kind:find('[%(%),]') then return young[kind] or kind,d[1],d[2] end
end
local function nameplate(s)
    local name,tame=G.lower(s):match('^(.+) %((ручн[^%)]*)%)$')
    if not name then return end
    local kind,adj=animal(name)
    if kind then return G.cap(adj)..' '..kind..' без хозяина' end
end
local function headcount(n)
    local v=tonumber(n)
    local word='жителей'
    if v%100<11 or v%100>14 then
        if v%10==1 then word='житель'
        elseif v%10>=2 and v%10<=4 then word='жителя' end
    end
    return n..' '..word
end
local function actual(role,person)
    if person and role and role:find('%.%.%.$') then
        local known=({WOODWORKER='мастер по дереву',STONEWORKER='мастер по камню',
            WOODCRAFTER='резчик по дереву',FISHERY_WORKER='рыбопромысловик',
            METALCRAFTER='чеканщик',ADMINISTRATOR='управленец'})[df.profession[person.profession]]
        if known and known:sub(1,#role-3)==role:sub(1,-4) then return known end
        local official=G.lower(dfhack.units.getProfessionName(person) or '')
        if official=='chief medical dwarf' or official=='главный врач' then official='главный лекарь' end
        if roles[official] and official:sub(1,#role-3)==role:sub(1,-4) then return official end
    end
    return role
end
local races={['дварф']=true,['гоблин']=true,['эльф']=true,['человек']=true,['кобольд']=true}
local titles={
    ['молотодварф']='молотобоец',['мечедварф']='мечник',['копьедварф']='копейщик',
    ['булаводварф']='булавоносец',['топородварф']='топорщик',['арбалетодварф']='арбалетчик',
}
local feminine={['Давний знакомый']='Давняя знакомая',['Мимолётный знакомый']='Мимолётная знакомая',
    ['Друг']='Подруга',['Близкий друг']='Близкая подруга',['Друг детства']='Подруга детства',
    ['Супруг']='Супруга',['Любовник']='Любовница',['Спутник']='Спутница'}
local function relation(s,cap)
    local name,role=s:match('^(.-), ([^,]+)$')
    if not name or not role then return end
    local key=G.lower(role)
    local kind,job=key:match('^([^ \t\r\n]+) (.+)$')
    if roles[key] then role=key
    elseif titles[key] then role=titles[key]
    elseif kind and races[kind] and roles[job] then
        if job=='охотник на монстров' then job='охотник на чудищ' end
        role=kind..'-'..job
    else return end
    local ru=name..', '..role
    if #ru<=cap then return ru end
    if #name<=cap and #role<=cap then return name,G.cap(role) end
end
local function ties(v,w,h,text,paint)
    local index=v.scroll_position_relations
    local x=w-89
    if index<0 then return end
    for y=18,h-7,3 do
        if index>=#v.rel_name then break end
        local title=v.rel_name[index]
        local u=index<#v.rel_unid and v.rel_unid[index] or -1
        local un=u>=0 and df.unit.find(u)
        local hf=index<#v.rel_hf and v.rel_hf[index]
        local sex=hf and hf.sex or un and un.sex
        if title and (not un or un.custom_profession=='') then
            local raw=title.value
            local old=text(x,y,39):gsub(' +$','')
            local name,more=relation(raw,38)
            if old~='' and name and (old==raw or G.lower(raw):find(G.lower(old:gsub('%.%.%.$','')),1,true)==1) then
                if not more then paint(x,y,old,name)
                elseif y+2<h-4 and G.trim(text(x,y+2,38))=='' then
                    local pen=dfhack.screen.readTile(x,y,false)
                    paint(x,y,old,name)
                    dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+2,more,false)
                end
            end
        end
        if sex==0 then
            local note=text(x,y+1,36):gsub(' +$','')
            if feminine[note] then paint(x,y+1,note,feminine[note]) end
        end
        index=index+1
    end
end
local function draw(mi,scr,w,h,text,paint)
    if w<132 or h<39 or mi.help.open then return end
    local function focus(s) return dfhack.gui.matchFocusString('dwarfmode/'..s,scr) end
    -- A sex indicator is a separate font symbol (11/12), not normal
    -- whitespace. Keep it when reflowing an animal name in a narrow cell.
    local function pet(x,y,limit,livestock)
        local old=text(x,y,limit)
        local name,tail=old:match('^([^,]+),   (%(.*)$')
        if not name or not G.lower(tail):find('^%(руч') then return false end
        local kind,adj,dom=animal(name)
        if not kind then return false end
        local a=dfhack.screen.readTile(x+#name+2,y,false)
        if not a or (a.ch~=11 and a.ch~=12) then return false end
        local val=G.cap(kind)..' '..string.char(a.ch)..' ('..adj..')'
        if #val>limit then return false end
        local sub=text(x+1,y+1,limit-1)
        local status=G.trim(sub)
        local s2='Без хозяина'
        if status=='Требуется пастбище' then s2=s2..'. Нужно пастбище'
        elseif status~='' then return false end
        if #s2>limit-1 then return false end
        paint(x,y,old,val)
        -- The empty second line has no text colour, so use the name's pen.
        local b=status=='' and a or dfhack.screen.readTile(x+1,y+1,false)
        dfhack.screen.paintString({fg=b.fg,bg=b.bg,bold=b.bold},x+1,y+1,s2,false)
        if livestock and text(50,y,12)=='Одомашненные' then
            paint(50,y,'Одомашненные',G.cap(dom))
        end
        return true
    end
    local function row(x,y,limit,detached,wrap,heading,person)
        if x<0 or y<0 or x+limit>w or y>=h then return end
        local s=text(x,y,limit)
        local original=G.trim(s:match('^(.-)  +') or s)
        if original=='' or s:sub(1,1)==' ' then return end
        if wrap and original:find('%.%.%.$') then
            local prefix,role=parsed(original,false)
            role=actual(role,person)
            if role and not role:find('%.%.%.$') and #role<=limit then
                local full=prefix..role
                if heading and G.lower(heading)==role then
                    paint(x,y,original,prefix:sub(1,-3))
                    return
                end
                if #full<=limit then paint(x,y,original,full) return end
                if y+1<h and G.trim(text(x,y+1,limit))=='' then
                    local pen=dfhack.screen.readTile(x,y,false)
                    paint(x,y,original,prefix:sub(1,-3))
                    dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,G.cap(role),false)
                    return
                end
            end
        end
        local val=normalized(original,detached,#original)
        if val then paint(x,y,original,val) end
    end
    if mi.view_sheets.open and (focus('ViewSheets/UNIT') or dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT',scr)) then
        local v=mi.view_sheets
        if not v.unit_overview_customizing and not v.unit_overview_entering_nickname
            and not v.unit_overview_entering_profession_nickname then
            local who=df.unit.find(v.active_id)
            if who and who.custom_profession=='' then row(w-84,6,46,false,false,nil,who) end
            if focus('ViewSheets/UNIT/Relations') or dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Relations',scr) then
                ties(v,w,h,text,paint)
            end
        end
        return
    end
    if mi.location_details.open and focus('LocationDetails') and not focus('UnitSelector') then
        local d=mi.location_details
        if d.context==0 and d.selected_ab and df.abstract_building_hospitalst:is_instance(d.selected_ab) then
            local k=d.scroll_position_occupation
            for y=41,h-6,3 do
                if k<0 or k>=#d.loc_occupation then break end
                local occ=d.loc_occupation[k]
                local u=occ and occ.unit_id>=0 and df.unit.find(occ.unit_id)
                if u and u.custom_profession=='' then row(79,y,24,false,true,nil,u) end
                k=k+1
            end
        end
    end
    if mi.info.open and focus('Info/CREATURES') then
        for y=13,h-6,3 do
            if not pet(11,y,31,true) then
                row(11,y,31,false,false)
                row(11,y+1,31,true,false)
            end
        end
    elseif mi.info.open and focus('Info/ADMINISTRATORS/Candidates') then
        local a=mi.info.administrators
        for y=9,h-6,3 do
            local i=a.scroll_position_candidate+(y-9)//3
            if i>=#a.candidate then break end
            local u=a.candidate[i].un
            if u and u.custom_profession=='' then row(13,y,48,false,false) end
        end
    elseif mi.info.open and focus('Info/ADMINISTRATORS/Default') then
        local a=mi.info.administrators
        for y=12,h-6,3 do
            local i=a.scroll_position_noblelist+(y-12)//3
            if i>=#a.noblelist then break end
            local u=a.noblelist[i].un
            local cap=math.max(18,math.min(55,29+(w-160)//2))
            if u and u.custom_profession=='' then row(39,y,cap,false,true,G.trim(text(6,y,21)),u) end
        end
    elseif mi.info.open and focus('Info/JOBS') then
        for y=9,h-6,3 do row(57,y,30,false,false) end
    end
    if mi.view_sheets.open and focus('ViewSheets/UNIT') then
        local a=mi.view_sheets
        if not a.unit_overview_entering_profession_nickname then
            local x=w-84
            local t=G.trim(text(x,6,53))
            local val=nameplate(t)
            if val and #val<=53 then paint(x,6,t,val)
            else row(x,6,53,false,false) end
            row(x,8,50,true,false)
            if focus('ViewSheets/UNIT/Overview') then
                local start=w-97
                local field=text(start,17,22)
                local p=field:find('0 лет, ',1,true)
                if p and p<=4 and G.trim(field:sub(1,p-1))=='' and G.trim(field:sub(p+7))=='' then
                    local symbol=dfhack.screen.readTile(start+p+6,17,false)
                    if symbol and (symbol.ch==11 or symbol.ch==12) then
                        paint(start+p-1,17,field:sub(p,p+13),'Меньше года '..string.char(symbol.ch))
                    end
                end
            end
        end
    end
    if focus('UnitSelector') then
        local x=mi.unit_selector.rect.x1+6
        local cage=focus('UnitSelector/ZONE_PEN_ASSIGNMENT') or focus('UnitSelector/ZONE_PIT_ASSIGNMENT')
        local narrow=focus('UnitSelector/SQUAD_FILL_POSITION') or focus('UnitSelector/BURROW_ASSIGNMENT')
        local limit=narrow and 30 or 54
        if x>0 and x+limit<w then
            for y=mi.unit_selector.rect.y1+4,h-6,3 do
                if cage then pet(x,y,29,false)
                else row(x,y,limit,false,false) row(x,y+1,limit,true,false) end
            end
        end
    end
    if mi.bottom_mode_selected==3 and focus('Zone/Some') then
        if focus('Zone/Some/Bedroom') or focus('Zone/Some/Office') or focus('Zone/Some/DiningHall') or focus('Zone/Some/Tomb') then
            local z=mi.civzone.cur_bld
            local u=z and z.assigned_unit_id>=0 and df.unit.find(z.assigned_unit_id)
            if u and u.custom_profession=='' then row(11,12,25,false,true,nil,u) end
        end
    end
    if mi.bottom_mode_selected==7 and focus('Burrow') and not focus('UnitSelector') then
        for y=14,h-6,6 do
            local s=G.trim(text(12,y,18))
            local n=s:match('^(%d+) назначен$')
            if n then paint(12,y,s,headcount(n)) end
        end
    end
    if mi.bottom_mode_selected==9 and focus('AssignVehicle') then
        local s=G.trim(text(62,6,54))
        local route=s:match('^Choose a vehicle for (.+)%.$')
        if route then
            local value='Выберите вагонетку для линии «'..route..'».'
            if #value>52 then value='Вагонетка для «'..route..'»' end
            if #value<=52 then paint(62,6,s,value) end
        end
    end
end
return {roster_draw=draw,roster_normal=normalized,roster_animal=nameplate,headcount=headcount,relation_label=relation}
end
