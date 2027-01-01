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
local brief_risk={
    ['Попасть просто']='Просто',['Очень легко попасть']='Очень легко',['Легко попасть']='Легко',
    ['Обычная сложность']='Средне',['Непросто попасть']='Непросто',['Сложно попасть']='Сложно',
}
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
                first=brief_risk[first] or first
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
    ['пинать']='Пинок',['хватать']='Захват',['кусать']='Укус',['жалить']='Укол',
    ['плеть']='Удар',['хлестнуть']='Удар',['пощёчина']='Удар',['навершие']='Удар',
    strike='Удар',bash='Удар',punch='Удар',kick='Пинок',stab='Укол',hack='Рубящий удар',
    slash='Режущий удар',bite='Укус',lash='Удар',pommel='Удар',
    slap='Удар',snatch='Захват',sting='Укол',
    ['snatch at']='Захват',['цапаете']='Захват',['хватаете']='Захват',
    ['stab at']='Укол',['тычете']='Укол',stick='Укол',['втыкаете']='Укол',
    gore='Удар',['бодаете']='Удар',claw='Режущий удар',['полосуете когтями']='Режущий удар',
    slice='Режущий удар',scratch='Удар',['царапаете']='Удар',
    drill='Удар',['сверлите']='Удар',saw='Удар',['пилите']='Удар',
    peck='Удар',['клюёте']='Удар',pummel='Удар',hit='Удар',whip='Удар',pierce='Укол',['пронзаете']='Укол',
}
-- Name the action in the attack picker. In a defense description,
-- "parry a blow with ..." still takes a noun and its own case.
local actions={scratch='Царапнуть',['царапаете']='Царапнуть',drill='Сверлить',['сверлите']='Сверлить',
    saw='Пилить',['пилите']='Пилить'}
-- Quality and wear marks enclose the inflected noun. Requiring a matching
-- closing sequence also keeps an ordinary final x inside the item name.
local closing={['«']='»',['{']='}',['(']=')',['[']=']',['<']='>',['>']='<'}
function G.combat_marks(s)
    local core,pre,post,stack=G.gear_marks(s)
    if pre~='' then return core,pre,post,stack end
    local first=core:match('^[xX«{(<%[>%*%+%-%=]+')
    if first then
        local last=first:reverse():gsub('.',closing)
        if core:sub(-#last)==last and #core>#first+#last then
            return core:sub(#first+1,-#last-1),first,last,stack
        end
    end
    return core,pre,post,stack
end
local function equipment(s,case,allow_label)
    local core,pre,post,stack=G.combat_marks(s)
    local body=G.combat_limb(core)
    -- A material followed by a truncated word can look like a phrase
    -- even when the noun is incomplete. Only inflect a recognized item.
    local item=not body and (G.item_name(core) or G.supply_text(core))
    local gear=item and G.combat_item(core,case)
    if gear and not gear:find('[a-zA-Z]') then return pre..gear..post..stack end
    local name=body or item or (allow_label and core)
    if not name or name=='' or name:find('[a-zA-Z]') then return end
    local label=case==5 and G.combat_instrument[name] or body and G.combat_limb(core,case) or G.inflect(name,case)
    return pre..label..post..stack
end
-- Combat reports use "the shaft of his spear", while the attack menu
-- uses "bash/shaft/spear". Both name the same striking surface.
G.combat_face={
    ['древко']='древком',['навершие']='навершием',['колотить']='навершием',['рукоять']='рукоятью',
    ['плоская сторона']='плашмя',['flat of the blade']='плашмя',['остриё']='остриём',
    ['лезвие']='лезвием',['клинок']='клинком',shaft='древком',haft='древком',pommel='навершием',
    flat='плашмя',handle='рукоятью',hilt='рукоятью',tip='остриём',blade='клинком',edge='лезвием',
}
local function weapon(s,raw,limit,wrap)
    local verb,equip=s:match('^([^/]+)/(.+)$')
    local action=actions[verb] or blows[verb]
    if not action then return end
    local face,item=equip:match('^([^/]+)/(.+)$')
    if not face and (verb=='pommel' or verb=='навершие' or verb=='колотить') then face='pommel' end
    local shown=item or equip
    -- The game truncates the text before adding the dot leaders. Expand
    -- only a matching prefix of this choice's actual weapon.
    if raw and #shown>=3 and #shown<#raw and raw:sub(1,#shown)==shown then shown=raw end
    local endname
    if face then
        endname=G.combat_face[face]
        if not endname then return end
    end
    local name=equipment(shown,face and endname~='плашмя' and 2 or 5)
    if not name then return end
    local lead=action..(endname and ' '..endname or '')
    local label=lead..' '..name
    if limit and #label>limit then
        label=label:gsub('^Удар навершием ','Навершием '):gsub('^Удар древком ','Древком ')
            :gsub('^Удар плашмя ','Плашмя '):gsub('^Режущий удар ','Разрез '):gsub('^Рубящий удар ','Рубка ')
        if wrap and #label>limit and #lead<=limit then return lead,name end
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
    s=s:gsub('^[Tt]he ','')
    local digit,parent=s:match('^(.-), (.+)$')
    local whole=parent and G.combat_limb(parent)
    if whole then
        digit=(G.combat_limb(digit) or digit):gsub(' палец ноги$',' палец')
        if digit:find('[a-zA-Z]') then return end
        return G.inflect(digit,case)..' '..G.inflect(whole,2)
    end
    return equipment(s,case,true)
end
local move={
    ['Хватать']='Схватить за ',['Grab']='Схватить за ',
    ['Подсечка']='Повалить, удерживая за ',['Take-down by']='Повалить, удерживая за ',
    ['Бросить с помощью']='Бросить, удерживая за ',['Throw by']='Бросить, удерживая за ',
    ['Запереть']='Заломить ',['Lock']='Заломить ',
    ['Щипок']='Ущипнуть за ',['Pinch']='Ущипнуть за ',
    ['Удушение']='Сдавить ',['Choke']='Сдавить ',
    ['Душить']='Сдавить ',Strangle='Сдавить ',
    ['Выбить']='Выдавить ',Gouge='Выдавить ',
    ['Трясти']='Встряхнуть, удерживая за ',Shake='Встряхнуть, удерживая за ',
    ['Повалить, удерживая за']='Повалить, удерживая за ',['Бросить, удерживая за']='Бросить, удерживая за ',
    ['Ущипнуть за']='Ущипнуть за ',['Выдавить']='Выдавить ',
}
-- The native prefixes for releasing a joint lock and a normal hold overlap.
-- Match the longer forms first, regardless of the ordering of Lua tables.
local release_options={
    {'Break joint lock of ','Разбить захват сустава ','Высвободить ',4,' из болевого захвата'},
    {'Break choke of ','Разбить удушающий захват ','Высвободить ',4,' из удушающего захвата'},
    {'Release joint lock of ','Освободить захват сустава ','Снять болевой захват с ',2},
    {'Loosen joint lock of ','Ослабить захват сустава ','Ослабить болевой захват ',2},
    {'Release choke of ','Освободить удушающий захват ','Снять удушающий захват с ',2},
    {'Loosen choke of ','Ослабить удушающий захват ','Ослабить удушающий захват ',2},
    {'Break grip of ','Разбить захват ','Высвободить ',4},
    {'Release grip of ','Освободить захват ','Отпустить ',4},
}
local release_alias={
    ['Release joint lock of ']='Снять болевой захват ',['Loosen joint lock of ']='Ослабить болевой захват ',
    ['Release choke of ']='Снять удушающий захват ',['Break grip of ']='Вырваться из захвата ',
    ['Release grip of ']='Разжать хватку ',
}
local shared_items={
    {'Gain possession of ','Захватывает ','Завладеть ',5},
    {'Both holding ','Оба держат ','Оба держат ',4},
    {'Sharing ','Делит ','Вместе держите ',4},
}
local function grip_status(s)
    for _,row in ipairs(shared_items) do
        local en,ru,label,c=table.unpack(row)
        local prefix=s:sub(1,#en)==en and en or s:sub(1,#ru)==ru and ru or s:sub(1,#label)==label and label
        if prefix then
            local gear=G.combat_gear(s:sub(1+#prefix),c)
            if gear then return label..gear end
            return
        end
    end
    local yours=s:match('^Grabbed your (.+)$') or s:match('^Хватает ваш (.+)$') or s:match('^В захвате у противника — (.+)$')
    local raw=yours or s:match('^Grabbed their (.+)$') or s:match('^Хватает их (.+)$') or s:match('^У вас в захвате — (.+)$')
    if not raw then return end
    local _,gender=G.combat_limb(raw:match('^[^,]+'))
    local body=gender and grip_part(raw,1)
    if body then
        local name=yours and G.possessive('your',gender,1)..' '..body or body..' противника'
        return 'В захвате — '..name
    end
end
local function wrestle(s)
    local title=s:match('^Борьба (.+)$') or s:match('^Wrestle (.+)$')
    if title and G.combat_fighter(title) then
        local name=G.combat_actor(title,5,true,true)
        if name then return 'Борьба '..G.combat_with(name) end
    end
    local status=grip_status(s)
    if status then return status end
    local src=s:match('^Хватать with (.+)$') or s:match('^Grab with (.+)$')
        or s:match('^Хватать со? (.+)$') or s:match('^Grab со? (.+)$')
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
    if not left then left,right=s:match('^(.+) со? (.+)$') end
    local joint=(left or s):match('^Break (.+)$') or (left or s):match('^Разбить (.+)$') or (left or s):match('^Сломать (.+)$')
    if joint and G.combat_limb(joint) then
        local hand=right and grip_part(right,5)
        if right and not hand then return end
        return 'Сломать '..grip_part(joint,4)..(hand and ' ('..hand..')' or '')
    end
    local action=left or s
    for verb,label in pairs(move) do
        if action:sub(1,#verb+1)==verb..' ' then
            local raw=action:sub(#verb+2)
            -- A compact action can omit the implement. Only an exact
            -- limb name can stand alone after a verb such as "Lock".
            if not right and not G.combat_limb(raw) then return end
            local part=grip_part(raw,4)
            if not part then return end
            local title=label..part
            if not right then return title end
            local hand=grip_part(right,5)
            if hand then
                return title..' ('..hand..')',label=='Схватить за ' and hand or nil,title
            end
            return
        end
    end
    local held,target=s:match('^(.+) on (.+)$')
    if not held then held,target=s:match('^(.+) на (.+)$') end
    if not held then return end
    for _,entry in ipairs(release_options) do
        local en,ru,label,c,kind=table.unpack(entry)
        local alias=release_alias[en]
        local prefix=held:sub(1,#en)==en and en or held:sub(1,#ru)==ru and ru or alias and held:sub(1,#alias)==alias and alias
        if prefix then
            local hand,part=grip_part(held:sub(#prefix+1),5),grip_part(target,c)
            if hand and part then
                local prefix=label:match('^(.* )с $')
                local action=prefix and prefix..G.combat_with(part) or label..part
                return action..(kind or '')..(c==4 and not kind and ' (захват ' or ' (')..hand..')'
            end
            return
        end
    end
end
local defenses={
    ['Блок']='Блок',['Парирование']='Парирование',['Парировать']='Парирование',['Уклонение']='Уклонение',
    Dodge='Уклонение',Parry='Парирование',Block='Блок',
}
local evaded={
    ['Удар']='удара',['Укол']='укола',['Пинок']='пинка',['Укус']='укуса',['Захват']='захвата',
    ['Режущий удар']='режущего удара',['Рубящий удар']='рубящего удара',
}
-- These short strings have unrelated uses in inventory and world menus.
-- Limit their combat sense to action rows under a fighter's heading.
local battle_choice={
    Recover='Восстановиться',['Вернуть']='Восстановиться',
    Nock='Наложить стрелу на тетиву',['Зарядить']='Наложить стрелу на тетиву',
    Load='Зарядить оружие',['Загрузить']='Зарядить оружие',
    ['Shoot weapon']='Выстрелить',['Стрелять']='Выстрелить',
    ['Throw item']='Метнуть предмет',['Метнуть']='Метнуть предмет',
    ['Stand Up']='Встать',['Lie Down']='Лечь',
}
local opponent_state={}
local function state(one,many,...)
    define(opponent_state,{one,many},one,...)
end
state('Накладывает стрелу на тетиву','Накладывают стрелу на тетиву','Nocking','Готовит оружие к выстрелу')
state('Восстанавливается после выстрела','Восстанавливаются после выстрела',
    'Recovering after shooting','Восстановление после выстрела')
state('Восстанавливается после атаки','Восстанавливаются после атаки',
    'Recovering from attacking','Восстановление после атаки')
state('Восстанавливается после отражения удара','Восстанавливаются после отражения удара',
    'Recovering from deflection','Восстановление после отражения удара')
state('Восстанавливает равновесие','Восстанавливают равновесие','Regaining balance')
state('Стреляет','Стреляют','Shooting weapon')
state('Метает предмет','Метают предмет','Throwing item')
state('Ложится','Ложатся','Lying Down')
state('Встаёт','Встают','Standing Up')
state('Отпускает предмет','Отпускают предмет','Releasing hold on item')
state('Толкает предмет','Толкают предмет','Pushing Object')
state('Говорит','Говорят','Talking')
state('Работает','Работают','Working')
state('Пьёт кровь','Пьют кровь','Sucking Blood')
state('Спешивается','Спешиваются','Dismounting')
state('Ведёт животное','Ведут животное','Leading animal')
state('Держит предмет','Держат предмет','Holding item')
state('Держится за опору','Держатся за опору','Holding terrain')
state('Отпускает опору','Отпускают опору','Releasing hold on terrain')
local techniques={}
define(techniques,'Яростная атака','wild','дикая','яростная')
define(techniques,'Точная атака','precise','точная')
define(techniques,'Быстрая атака','quick','быстрая')
define(techniques,'Мощная атака','heavy','тяжелый','тяжёлый','мощная')
define(techniques,'Атака с захватом','with grab','с захватом')
define(techniques,'Борцовский приём','with wrestling','с борьбой','с борцовским приёмом')
local function incoming(s,plural)
    local tail=s:match('^Attacking (.+)$') or s:match('^Атака (.+)$')
    if not tail then return end
    local action,part=tail:match('^(.-), aiming for (.+)$')
    if not action then action,part=tail:match('^(.-), с прицелом на (.+)$') end
    if not action then action,part=tail:match('^(.-), цель — (.+)$') end
    local target,method=(action or tail):match('^([^ ]+) (.+)$')
    target=target or action or tail
    if target~='you' and target~='вас' and target~='вы' then return end
    local label=plural and 'Атакуют вас' or 'Атакует вас'
    if method then
        local title=techniques[method:match('^%((.-)%)$') or method]
        if not title then return end
        label=title..' против вас'
    end
    if not part then return label end
    local body=G.combat_limb(part) or (part:find(', ',1,true) and grip_part(part,1))
    if body then return label..', цель — '..body end
end
local vertical={upward='вверх',downward='вниз',['вверх']='вверх',['вниз']='вниз'}
local level={above='выше',below='ниже',['выше']='выше',['ниже']='ниже'}
local function defense(s,plural)
    local forms=opponent_state[s]
    local status=forms and forms[plural and 2 or 1] or incoming(s,plural)
    if status and status~=s then return status end
    local base,height=s:match('^(.+) %(([^()]+)%)$')
    local word,dir=(level[height] and base or s):match('^([^ ]+) ([^ ]+)$')
    if dir then
        local side=E.bearing(dir)
        local dest=side and 'на '..side or vertical[dir]
        if dest then
            if level[height] then dest=dest..' ('..level[height]..')' end
            if defenses[word]=='Уклонение' then return 'Уклониться '..dest end
            if word=='Двигаясь' or word=='Moving' or word=='Движется' then
                local label=(plural and 'Движутся ' or 'Движется ')..dest
                if label~=s then return label end
            end
        end
    end
    local action,grade=base,height
    if not action then return end
    if defenses[action] then return G.rank_label(defenses[action],grade) end
    local verb,hit,raw=action:match('^([^ ]+) (.-) with (.+)$')
    if not verb then verb,hit,raw=action:match('^([^ ]+) (.-) со? (.+)$') end
    if not blows[hit] or not defenses[verb] then return end
    local tool=grip_part(raw,5)
    if not tool then return end
    local label
    if defenses[verb]=='Уклонение' then
        label='Уклониться от '..evaded[blows[hit]]..' '..tool
    else
        local act=defenses[verb]=='Блок' and 'Блокировать ' or 'Парировать '
        label=act..G.uncap(blows[hit])..' '..tool
    end
    return G.rank_label(label,grade) or label..' ('..grade..')'
end
-- Leave the coloured attitude prefix and the action icon untouched.
local function opponent(x,y,n,text,paint)
    local row=text(x,y,n):gsub(' +$','')
    local prefix,name=row:match('^(.-: )(.+)$')
    name=name or row
    name=name:gsub('^[Tt]he ','')
    local shown=G.combat_actor(name,1,false,true)
    if not shown and not row:find('The ',1,true) and not prefix then return end
    local offset=prefix and #prefix or 0
    if offset+#(shown or name)<=n then paint(x+offset,y,row:sub(offset+1),G.cap(shown or name)) end
    local plural=G.combat_plural(name)
    for r=y+1,y+5 do
        if text(x+3,r,1)~=' ' then
            local old=text(x+3,r,n-3):gsub(' +$','')
            local new=defense(old,plural)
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
    if old:find(' — ',1,true) then return end
    local actor=G.combat_actor(name,1,false,true) or name
    local personal=actor:match('%(([^()]+)%)$')
    local label=personal or G.cap(actor)
    local part
    if G.lower(old:sub(-#name))==G.lower(name) then
        local field=old:sub(1,-#name-1)
        part=field:gsub('[Tt]he $',''):gsub(' +$','')
        -- A left-aligned body part can overwrite the start of the article.
        if #old==42 and field:sub(-1)==' ' and not G.combat_limb(part) then
            local body=part:match('^(.-)he$') or part:match('^(.-)e$')
            if body and G.combat_limb(body) then part=body end
        end
    end
    -- If the body overwrote the title, its final letter can even coincide
    -- with the start of the title. Require a complete limb and the visible
    -- suffix of the heading. A translated title retains the personal name.
    if #old==42 and personal and not (part and G.combat_limb(part)) then
        local expected=name:find('^со? ') and name:sub(-1)==')' and personal or name
        local lower=G.lower(expected)
        if G.lower(old:sub(-5))==lower:sub(-5) then
            for n=37,1,-1 do
                local length=math.min(42-n,#expected)
                if G.lower(old:sub(-length))==lower:sub(-length) then
                    local body=old:sub(1,n)
                    if G.combat_limb(body) then part=body break end
                end
            end
        end
    end
    if not part then return end
    local body=grip_part(part,1) or part
    local value=body..' — '..label
    if #value>42 then
        if #body<=42 and #label<=40 and not text(x+55,y+1,42):find('%S') then
            paint(x+55,y+1,string.rep(' ',#label+2),'— '..label,x+55,y)
            value=body
        else value=part..' — '..label end
    end
    if #value<=42 then paint(x+55,y,old,value) end
end
-- Each wrestling option occupies three rows. Keep the tool in one
-- piece below a long action, without touching either neighbouring icon.
local function grip_lines(label,limit)
    if #label<=limit then return label end
    local action,tool=label:match('^(.-) (%b())$')
    if action and #action<=limit and #tool<=limit then return action,tool end
    local rows=G.wrap(label,limit)
    if #rows==2 and rows[1]..' '..rows[2]==label then return rows[1],rows[2] end
end
local function wrestle_draw(a,x,h,text,paint,bottom)
    local head,title,heading
    for y=h-8,math.max(1,h-90,(bottom or 0)+1),-1 do
        local initial=text(x,y,1)
        if initial=='Б' or initial=='W' then
            local line=text(x,y,90):gsub(' +$','')
            title=line:match('^Борьба (.+)$') or line:match('^Wrestle (.+)$')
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
        local full=G.trim(row)
        local label=full
        if #key>0 and label:sub(1,#key)==key then label=G.trim(label:sub(#key+1)) end
        local new,item,short=wrestle(label)
        -- A native label can overwrite its own key. "B" may be the
        -- first letter of "Break", not a separate choice binding.
        if not new and label~=full then
            label=full
            new,item,short=wrestle(label)
        end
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
            local label,tool=grip_lines(new,83-gap)
            local next_x=x+8+gap
            if label and (not tool or not text(next_x,y+1,83-gap):find('%S')) then
                local p=dfhack.screen.readTile(r.at,y,false)
                if tool then paint(next_x,y+1,string.rep(' ',#tool),tool,r.at,y) end
                paint(x+8,y,r.src,string.rep(' ',gap)..label,r.at,y)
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
            local noun=G.combat_actor(raw,4,true,true)
            if not noun and native and G.lower(raw)==G.lower(native) then noun=raw end
            if not noun and raw:find('[a-zA-Z]') then return end
            -- The careful and quick actions for a given target should use
            -- the same level of detail even with a long attitude prefix.
            local lead=noun and noun:find('^вз') and v[2]:gsub(' в $',' во ') or v[2]
            local longest=lead:gsub('^Быстро ','Прицельно ')
            if noun and #longest+#noun<=limit then return lead..noun end
            local person=G.combat_actor(raw,1,false,true) or raw
            local title,lead=v[3],'Прицельно'
            if v[2]:find('выстрелить',1,true) and (title=='Быстро' or title=='Прицельно') then
                title=title=='Быстро' and 'Быстрый выстрел' or 'Прицельный выстрел'
                lead='Прицельный выстрел'
            end
            if #lead+3+#person>limit then
                local role,name=person:match('^(.-) %(([^()]+)%)$')
                if name then person=name..(role:match(' %d+$') or '') end
            end
            if #lead+3+#person>limit then title=v[3] end
            local label=title..' — '..person
            if #label>limit then
                local number=person:match(' %d+$') or ''
                if limit<=#number+3 then return end
                label=label:sub(1,limit-3-#number)..'...'..number
            end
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
        local head=text(x,y,7)
        if head=='В кого ' or head=='Who or ' or head=='At whom' then first=y+3 break end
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
    -- Require the lesson's own title and bottom button. Never search for
    -- wrestling headers or bindings inside the panel.
    local bottom
    if mi.help.open then
        if a.mode~=1 and a.mode~=8 and a.mode~=9 then return end
        bottom=G.popup_limit(w,h,text,'wrestle')
        if not bottom or h-9<=bottom then return end
    end
    local x=math.floor(w/2)-49
    if a.mode==8 or a.mode==9 then return wrestle_draw(a,x,h,text,paint,bottom) end
    if a.mode==0 then
        for y=h-13,math.max(1,h-5-8*#a.unit_choice),-8 do
            opponent(x+14,y,78,text,paint)
        end
        return
    end
    if a.mode==1 then
        local old=text(x,h-9,94):gsub(' +$','')
        -- Starting a fight takes an instrumental. Confirming an attack
        -- takes an accusative. The surrender notice names the subject.
        local name=old:match('^Начать бой со? (.+)%?$') or old:match('^Really start a conflict with (.+)%?$')
        local direct=old:match('^Действительно атаковать (.+)%?$') or old:match('^Really attack (.+)%?$')
        if name or direct then
            local actor=G.combat_actor(name or direct,name and 5 or 4,name~=nil,true)
            if not actor then return end
            local question=(name and 'Начать бой '..G.combat_with(actor) or 'Действительно атаковать '..actor)..'?'
            if #question<=94 then paint(x,h-9,old,question) end
            return
        end
        local target=old:match('^(.-) сдаётся%. Всё равно атаковать%?$') or old:match('^(.-) has yielded%. +Attack anyway%?$')
            or old:match('^(.-) have yielded%. +Attack anyway%?$')
        if target then
            local who=G.combat_actor(target,1,false,true) or target:gsub('^[Tt]he ','')
            local ending=G.combat_plural(target) and ' сдаются. Всё равно атаковать?' or ' сдаётся. Всё равно атаковать?'
            if #who+#ending<=94 then paint(x,h-9,old,G.cap(who)..ending) end
        end
        return
    end
    if a.mode==2 or a.mode==5 or a.mode==6 or a.mode==7 then
        for y=h-11,math.max(1,h-50),-3 do
            if text(x-1,y,2):match('^[a-z] $') then
                local old=text(x+1,y,89):gsub(' +$','')
                local new=battle_choice[old] or defense(old)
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
                local name,second
                if a.mode==3 then name=E.body(label) or (label:find(', ',1,true) and grip_part(label,1))
                elseif label:find('/',1,true) then
                    local full=#dots==2 and attack_item(a,row) or nil
                    name,second=weapon(label,full,length-2,true)
                end
                -- Keep the complete marked item together below the action.
                -- The modifier at x+93 and neighbouring rows belong to DF.
                if name and #name<length-1 and name~=label
                    and (not second or (#second<=88 and not text(x+5,y+1,88):find('%S'))) then
                    if second then paint(x+5,y+1,string.rep(' ',#second),second,x+5,y) end
                    paint(x+5,y,label..dots,name..string.rep('·',length-#name))
                end
            end
        end
    end
end
return {aim_draw=draw,aim_rating=rating,aim_weapon=weapon,wrestle_label=wrestle,defense_label=defense,
    projectile_choice=projectile_choice,projectile_draw=projectile}
end
