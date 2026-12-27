-- Attack choices have two ratings. Hit difficulty and the angle of a
-- successful hit must remain independent, including the native +/- column.
return function(G)
local E=G.encounters
local risk={}
local speed={}
local impact={}
local function define(dict,label,...)
    for _,k in ipairs({...}) do dict[k]=label end
end
define(risk,'Попасть просто','Простой','Simple')
define(risk,'Очень легко попасть','Очень легкий','Очень лёгкий','Довольно легкий','Довольно лёгкий','Easier')
define(risk,'Легко попасть','Легкий','Лёгкий','Easy')
define(risk,'Обычная сложность','Нормальный','Обычный','Normal')
define(risk,'Непросто попасть','Сложноватый','Непростой','Tricky')
define(risk,'Сложно попасть','Сложный','Difficult')
define(risk,'Не попасть','Невозможно','Невозможный','Impossible')
define(speed,'','удар','strike')
define(speed,'медленно','Медленный','Slow')
define(speed,'оч. медленно','Оч. медленный','V Slow')
define(speed,'крайне медленно','Сверхмедленный','VVSlow')
define(speed,'быстро','Быстрый','Fast')
define(speed,'оч. быстро','Оч. быстрый','V Fast')
define(speed,'крайне быстро','Сверхбыстрый','VVFast')
define(impact,'удар вскользь','can only graze','может только пастись','только вскользь')
define(impact,'удар наискось',"can't land squarely",'не может попасть прямо','только наискось')
define(impact,'неполный контакт',"can't quite connect",'не совсем достанет','едва достанет','неполный контакт')
define(impact,'плотный удар','fairly solid','довольно точный','довольно плотный')
define(impact,'прямой удар','square','квадрат')
define(impact,'почти идеальный удар','very square','очень точный','почти прямой удар','почти идеальный удар')
define(impact,'прямое попадание','direct hit','прямое попадание')
local function rating(s)
    local main,degree=s:match('^(.-), (.+)$')
    if not impact[degree] then return end
    for cut in main:gmatch('() ') do
        local first=risk[main:sub(1,cut-1)]
        local tempo=speed[main:sub(cut+1)]
        if first and tempo then
            local tail=impact[degree]
            local limit=49
            local mid=tempo=='' and '' or ' · '..tempo
            if #first+#mid+#tail+3>limit then
                first=first:gsub(' попасть$',''):gsub('Обычная сложность','Средне')
                tail=tail:gsub('почти идеальный удар','почти идеально')
            end
            return first..mid..' · '..tail
        end
    end
end
local blows={
    ['бьёте']='Удар',['колотите']='Удар',['рубите']='Рубящий удар',['колете']='Укол',
    ['полосуете']='Режущий удар',['ударяете']='Удар',['шлёпаете']='Удар',
    ['пинаете']='Пинок',['режете']='Режущий удар',['хлещете']='Удар',
    ['колотить']='Удар',['рубить']='Рубящий удар',['резать']='Режущий удар',['колоть']='Укол',
    ['бить']='Удар',['бить кулаком']='Удар',['кусаете']='Укус',['жалите']='Укол',
    strike='Удар',bash='Удар',punch='Удар',kick='Пинок',stab='Укол',hack='Рубящий удар',
    slash='Режущий удар',bite='Укус',lash='Удар',pommel='Удар навершием',
}
local limb={
    ['правая кисть']='правой рукой',['левая кисть']='левой рукой',
    ['правая ступня']='правой ногой',['левая ступня']='левой ногой',
}
local function weapon(s,raw,limit)
    local verb,equip=s:match('^([^/]+)/(.+)$')
    local action=blows[verb]
    if not action then return end
    if limb[equip] then return action..' '..limb[equip] end
    local face,item=equip:match('^([^/]+)/(.+)$')
    local shown=item or equip
    -- The game truncates the text before adding the dot leaders. Expand
    -- only a matching prefix of this choice's actual weapon.
    if raw and #shown>=3 and #shown<#raw and raw:sub(1,#shown)==shown then shown=raw end
    local name=G.item_name(shown) or E.body(shown)
    if not name or name:find('[a-zA-Z]') then return end
    local label
    if face then
        local endname=({['древко']='древком',['навершие']='навершием',['рукоять']='рукоятью',
            ['плоская сторона']='плашмя',shaft='древком',pommel='навершием',flat='плашмя'})[face]
        if not endname then return end
        label=action..' '..endname..' '..G.inflect(name,endname=='плашмя' and 5 or 2)
    else label=action..' '..G.inflect(name,5) end
    if limit and #label>limit then
        label=label:gsub('^Удар навершием ','Навершием '):gsub('^Удар древком ','Древком ')
            :gsub('^Удар плашмя ','Плашмя '):gsub('^Режущий удар ','Разрез '):gsub('^Рубящий удар ','Рубка ')
    end
    return label
end
local function attack_item(a,row)
    local key=row:match('^...([a-z]) ')
    if not key or not a.custom_combat then return end
    local moves=a.custom_combat.aim_mod
    local i=a.scroll_position_aim_attack+key:byte()-97
    if i<0 or i>=#moves then return end
    local move=moves[i]
    if move and move.attack_item then return dfhack.items.getDescription(move.attack_item,0) end
end
-- The wrestling menu and its log use the same body and item nouns. A
-- digit has a second, comma-separated parent (e.g. "палец, правая кисть").
local function grip_part(s,case)
    if not s or s=='' then return end
    local digit,parent=s:match('^(.-), (.+)$')
    if digit and E.body(parent) then
        digit=digit:gsub(' палец ноги$',' палец')
        return G.inflect(digit,case)..' '..G.inflect(parent,2)
    end
    local before,core,after=s:match('^([xX«%{%(<>%[%]%*%+%-%=]*)(.-)([xX»%}%)<>%[%]%*%+%-%=]*)$')
    local word=E.body(core) or G.item_name(core) or core
    if word:find('[a-zA-Z]') or word=='' then return end
    return before..G.inflect(word,case)..after
end
local move={
    ['Хватать']='Схватить за ',['Grab']='Схватить за ',
    ['Подсечка']='Повалить, удерживая за ',['Take-down by']='Повалить, удерживая за ',
    ['Бросить с помощью']='Бросить, удерживая за ',['Throw by']='Бросить, удерживая за ',
    ['Запереть']='Заломить ',['Lock']='Заломить ',
    ['Щипок']='Ущипнуть за ',['Pinch']='Ущипнуть за ',
    ['Удушение']='Сдавить ',['Choke']='Сдавить ',
}
local function wrestle(s)
    local title=s:match('^Борьба (.+)$') or s:match('^Wrestle (.+)$')
    if title then
        local name=E.actor(title,5)
        if name then return 'Борьба с '..name end
    end
    local src=s:match('^Хватать with (.+)$') or s:match('^Grab with (.+)$')
    if src then
        local hand=grip_part(src,5)
        if hand then return 'Захват '..hand end
        return
    end
    src=s:match('^Бороться с помощью (.+)$') or s:match('^Wrestle using (.+)$')
    if src then
        local hand=grip_part(src,5)
        if hand then return 'Приёмы '..hand end
        return
    end
    local left,right=s:match('^(.-) with (.+)$')
    if left then
        local hand=grip_part(right,5)
        if not hand then return end
        for verb,label in pairs(move) do
            if left:sub(1,#verb+1)==verb..' ' then
                local part=grip_part(left:sub(#verb+2),4)
                if part then
                    local title=label..part
                    return title..' ('..hand..')',label=='Схватить за ' and hand or nil,title
                end
            end
        end
    end
    local held,target=s:match('^Освободить захват (.-) on (.+)$')
    if not held then held,target=s:match('^Release grip of (.-) on (.+)$') end
    if held then
        local hand,part=grip_part(held,5),grip_part(target,4)
        if hand and part then return 'Отпустить '..part..' (захват '..hand..')' end
    end
end
local defenses={
    ['Блок']='Блок',['Парирование']='Парирование',['Парировать']='Парирование',['Уклонение']='Уклонение',
    Dodge='Уклонение',Parry='Парирование',Block='Блок',
}
local function defense(s)
    if s=='Атака you' or s=='Attacking you' then return 'Атакует вас' end
    local word,dir=s:match('^([^ ]+) ([^ ]+)$')
    if dir then
        local side=E.bearing(dir)
        if side and defenses[word]=='Уклонение' then return 'Уклониться на '..side end
        if side and (word=='Двигаясь' or word=='Moving') then return 'Движется на '..side end
    end
    local action,grade=s:match('^(.+) %(([^()]+)%)$')
    if not action then return end
    if defenses[action] then return G.rank_label(defenses[action],grade) end
    local verb,hit,raw=action:match('^([^ ]+) (.-) with (.+)$')
    if not blows[hit] or not defenses[verb] then return end
    local tool=grip_part(raw,5)
    if not tool then return end
    local act=defenses[verb]=='Блок' and 'Блокировать ' or 'Парировать '
    local label=act..G.uncap(blows[hit])..' '..tool
    return G.rank_label(label,grade) or label..' ('..grade..')'
end
-- Leave the coloured attitude prefix and the action icon untouched.
local function opponent(x,y,n,text,paint)
    local row=text(x,y,n):gsub(' +$','')
    local prefix,name=row:match('^(.-: )(.+)$')
    name=name or row
    name=name:gsub('^[Tt]he ','')
    local shown=E.actor(name,1)
    if not shown and not row:find('The ',1,true) and not prefix then return end
    local offset=prefix and #prefix or 0
    if offset+#(shown or name)<=n then paint(x+offset,y,row:sub(offset+1),G.cap(shown or name)) end
    for r=y+1,y+5 do
        if text(x+3,r,1)~=' ' then
            local old=text(x+3,r,n-3):gsub(' +$','')
            local new=defense(old)
            if new and #new<=n-3 then paint(x+3,r,old,new) end
        end
    end
    return true
end
-- These two columns flank the grip icon. The right column sometimes
-- contains the target and a long name with no space left between them.
local function held_row(x,y,name,text,paint)
    if text(x,y,2)~='Вы' then return end
    local old=text(x+55,y,42):gsub(' +$','')
    if G.lower(old:sub(-#name))~=G.lower(name) then return end
    local part=old:sub(1,-#name-1):gsub('[Tt]he $',''):gsub(' +$','')
    local label=E.actor(name,1) or name
    label=label:match('%(([^()]+)%)$') or G.cap(label)
    local value=(grip_part(part,1) or part)..' — '..label
    if #value>42 then value=part..' — '..label end
    if #value<=42 then paint(x+55,y,old,value) end
end
local function wrestle_draw(a,x,h,text,paint)
    local head,title,heading
    for y=h-8,math.max(1,h-90),-1 do
        if text(x,y,1)=='Б' then
            local line=text(x,y,90):gsub(' +$','')
            title=line:match('^Борьба (.+)$')
            if title then
                head,heading=y,line
                break
            end
        end
    end
    if not head then return end
    local first=head+3
    if #a.wrestle>0 then
        for i=1,#a.wrestle do
            if first>h-8 then return end
            held_row(x,first,title,text,paint)
            first=first+3
        end
        first=first+1
    end
    -- Keys are assigned to visible rows, even when the native translation
    -- overwrites the key glyph. Read the actual bindings on each page.
    local rows,same,hand={},true
    for y=first,h-8,3 do
        local i=(y-first)//3+1
        if i+a.scroll_position_cl>#a.cl_type then break end
        local code=df.interface_key['OPTION'..i]
        local key=code and dfhack.screen.getKeyDisplay(code) or ''
        local row=text(x+8,y,89):gsub(' +$','')
        local label=G.trim(row)
        if #key>0 and label:sub(1,#key)==key then label=G.trim(label:sub(#key+1)) end
        local new,item,short=wrestle(label)
        if not item or (hand and hand~=item) then same=false end
        hand=item
        rows[i]={y=y,key=key,src=row,at=x+8+#row-#label,full=new,short=short}
    end
    -- When every row names the same implement, display it once. Otherwise
    -- armour and jewellery with long material names can obscure the keys.
    local banner=wrestle(heading) or heading
    local common=same and hand and banner..' · Захват '..hand
    if common and #common>90 then common=nil end
    if #banner<=90 then paint(x,head,heading,common or banner) end
    for _,r in ipairs(rows) do
        local key,y=r.key,r.y
        local new=common and r.short or r.full
        if new and #key<=7 then
            local gap=math.max(5,#key+1)
            if #new+gap<=83 then
                local p=dfhack.screen.readTile(r.at,y,false)
                paint(x+8,y,r.src,string.rep(' ',gap)..new,r.at,y)
                if p and key~='' then
                    dfhack.screen.paintString({fg=2,bg=p.bg,bold=true},x+7+gap-#key,y,key,false)
                end
            end
        end
    end
end
-- The throw/shoot popup shortens the *target*, even when the status
-- prefix has already consumed much of the available space.
local projectile_verbs={
    {'Прицельно метнуть в ','Прицельно метнуть в ','Прицельно'},
    {'Быстро метнуть в ','Быстро метнуть в ','Быстро'},
    {'Метнуть в ','Метнуть в ','Бросок'},
    {'Прицельно выстрелить ','Прицельно выстрелить в ','Прицельно'},
    {'Быстро выстрелить ','Быстро выстрелить в ','Быстро'},
    {'Стрелять ','Выстрелить в ','Выстрел'},
    {'Aim carefully and throw at ','Прицельно метнуть в ','Прицельно'},
    {'Quickly throw at ','Быстро метнуть в ','Быстро'},
    {'Aim carefully and shoot ','Прицельно выстрелить в ','Прицельно'},
    {'Quickly shoot ','Быстро выстрелить в ','Быстро'},
    {'Shoot ','Выстрелить в ','Выстрел'},{'Throw at ','Метнуть в ','Бросок'},
}
local function complete_target(s,native)
    if not native or native=='' then return s end
    local stub=s:match('^(.-)%.%.%.$')
    if not stub then return s end
    local original=G.lower(native)
    for pos in (' '..stub):gmatch('() ') do
        local shown=stub:sub(pos)
        if #shown>=3 and #shown<=#original and G.lower(shown)==original:sub(1,#shown) then
            return stub:sub(1,pos-1)..native:gsub('[^ ]+',G.cap)
        end
    end
    return s
end
local function projectile_choice(s,native,limit)
    for _,v in ipairs(projectile_verbs) do
        if s:sub(1,#v[1])==v[1] then
            local raw=complete_target(s:sub(1+#v[1]):gsub('^в ',''),native):gsub('^[Tt]he ','')
            local noun=E.actor(raw,4)
            if not noun and G.cases[G.uncap(raw)] then noun=G.inflect(G.uncap(raw),4) end
            if not noun and raw:find('[a-zA-Z]') then return end
            -- The careful and quick actions for a given target should use
            -- the same level of detail even with a long attitude prefix.
            local longest=v[2]:gsub('^Быстро ','Прицельно ')
            if noun and #longest+#noun<=limit then return v[2]..noun end
            local person=E.actor(raw,1) or raw
            local title,lead=v[3],'Прицельно'
            if v[2]:find('выстрелить',1,true) and (title=='Быстро' or title=='Прицельно') then
                title=title=='Быстро' and 'Быстрый выстрел' or 'Прицельный выстрел'
                lead='Прицельный выстрел'
            end
            if #lead+3+#person>limit then person=person:match('%(([^()]+)%)$') or person end
            local label=title..' — '..person
            if #label>limit then label=label:sub(1,limit-3)..'...' end
            return label
        end
    end
end
local function target_name(opt)
    if not opt then return end
    if df.adventure_movement_throw_item_at_creaturest:is_instance(opt)
        or df.adventure_movement_shoot_creaturest:is_instance(opt) then
        local u=df.unit.find(opt.target)
        if u and u.name.has_name then return dfhack.translation.translateName(u.name,false) end
    end
end
-- The context menu and dedicated projectile picker share these rows.
-- Status is drawn in a separate colour and does not count towards DF's
-- clipping limit, so an old label may extend past the edge of the popup.
local function projectile_row(opt,x,y,limit,text,paint,available)
    local span=math.min(limit+13,available or limit+13)
    local row=text(x,y,span):gsub(' +$','')
    local status,action=row:match('^(.-: )(.+)$')
    local offset=status and #status or 0
    local raw=action or row
    if limit-offset<20 then return end
    local native=raw:find('%.%.%.$') and target_name(opt) or nil
    local new=projectile_choice(raw,native,limit-offset)
    if new then paint(x+offset,y,raw,new) return true end
end
G.projectile_row=projectile_row
local function target_options(a,x,h,text,paint)
    local first
    for y=h-11,math.max(1,h-65),-3 do
        if text(x,y,7)=='В кого ' then first=y+3 break end
    end
    if not first then return end
    local idx=a.scroll_position
    for y=first,h-8,3 do
        if idx>=#a.option then break end
        local opt=a.option[idx]
        projectile_row(opt,x+8+opt.depth,y,55-opt.depth,text,paint)
        idx=idx+1
    end
end
local function projectile(a,scr,w,h,text,paint)
    if not a.aim_projectile.open or not dfhack.gui.matchFocusString('dungeonmode/AimProjectile',scr) then return end
    if a.option_list.open then return target_options(a.option_list,math.floor(w/2)-34,h,text,paint) end
    if not a.aim_projectile.aiming_carefully then return end
    local x=math.floor(w/2)-49
    -- This list is centered vertically. Both 66 and 67 lines can put
    -- its header at y=8. Keep the chance, its colour and +, - or ! intact.
    local first
    for y=1,h-7 do
        if text(x,y,1)=='К' and text(x,y,5)=='Куда ' then first=y+3 break end
    end
    if not first then return end
    for y=first,h-6,3 do
        local label,dots=text(x+5,y,45):match('^([^·]+)(·+)')
        if label then
            local name=E.body(label) or (label:find(', ',1,true) and grip_part(label,1))
            local length=#label+#dots
            if name and #name<length and name~=label then
                local leader=string.rep('·',length-#name)
                paint(x+5+#name,y,(label..dots):sub(#name+1),leader,x+5+#label,y)
                paint(x+5,y,(label..dots):sub(1,#name),name)
            end
        end
    end
end
G.projectile_draw=projectile
local function draw(mi,scr,w,h,text,paint)
    local a=mi.adventure.attack
    if not a.open or mi.view_sheets.open or w<108 or h<32
        or not dfhack.gui.matchFocusString('dungeonmode/Attack',scr) then return end
    -- The first wrestling lesson and the confirmation stay on screen
    -- together. Translate only the question below the visible lesson.
    if mi.help.open then
        local bottom=a.mode==1 and G.popup_limit(w,h,text,'wrestle')
        if not bottom or h-9<=bottom then return end
    end
    local x=math.floor(w/2)-49
    if a.mode==8 or a.mode==9 then return wrestle_draw(a,x,h,text,paint) end
    if a.mode==0 then
        for y=h-13,math.max(1,h-5-8*#a.unit_choice),-8 do
            opponent(x+14,y,78,text,paint)
        end
        return
    end
    if a.mode==1 then
        local old=text(x,h-9,94):gsub(' +$','')
        local name=old:match('^Начать бой с (.+)%?$')
        local actor=name and E.actor(name,5)
        if actor and #actor<78 then paint(x,h-9,old,'Начать бой с '..actor..'?') end
        local target,ending=old:match('^(.-)( сдаётся%. Всё равно атаковать%?)$')
        if target then
            local who=E.actor(target,1) or target:gsub('^[Tt]he ','')
            if #who+#ending<=94 then paint(x,h-9,old,G.cap(who)..ending) end
        end
        return
    end
    if a.mode==2 or a.mode==5 or a.mode==6 or a.mode==7 then
        for y=h-11,math.max(1,h-50),-3 do
            if text(x-1,y,2):match('^[a-z] $') then
                local old=text(x+1,y,89):gsub(' +$','')
                local new=defense(old)
                if new and #new<=89 then paint(x+1,y,old,new) end
            end
        end
        for y=h-13,math.max(1,h-57),-3 do
            if text(x+13,y,1)~=' ' and opponent(x+13,y,78,text,paint) then break end
        end
        return
    end
    if a.mode~=3 and a.mode~=4 then return end
    -- Preserve the characters used for shortcuts, dotted leader and status
    -- marker, as well as each line's ink and the highlighted background.
    for y=h-8,math.max(1,h-65),-3 do
        local row=text(x,y,93)
        local target=row:match('^Атаковать (.-):')
        if target then
            local value=E.body(target) or (target:find(', ',1,true) and grip_part(target,1))
            if value then paint(x,y,'Атаковать '..target..':','Цель — '..value) end
            break
        end
        if row:find('^Куда ') then break end
        local choice=row:sub(6)
        local label,dots,raw=choice:match('^([^·]+)(··+)(.+)$')
        if label then
            local old=raw:gsub(' +$','')
            local new=rating(old)
            local length=#label+#dots
            if new and #new<=#raw and length>=24 then
                paint(x+5+length,y,old,new)
                local name
                if a.mode==3 then name=E.body(label) or (label:find(', ',1,true) and grip_part(label,1))
                elseif label:find('/',1,true) then
                    local full=#dots==2 and attack_item(a,row) or nil
                    name=weapon(label,full,length-2)
                end
                if name and #name<length-1 and name~=label then
                    paint(x+5,y,label..dots,name..string.rep('·',length-#name))
                end
            end
        end
    end
end
return {aim_draw=draw,aim_rating=rating,aim_weapon=weapon,wrestle_label=wrestle,defense_label=defense,
    projectile_choice=projectile_choice,projectile_draw=projectile}
end
