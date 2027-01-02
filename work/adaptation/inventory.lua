-- Only the visible label of an existing inventory option is replaced.
-- Each option retains its native hotkey, target, enabled state and colour.
return function(G)
local function fallback(s)
    local raw=s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    return G.supply_text(raw) or raw
end
-- DF also calls the neck of an instrument "гриф". Here it is inanimate,
-- while the ordinary noun table also covers the bird. Use the part's own
-- case forms without changing either the material or the instrument name.
local function component_case(s,c)
    if not G.music_part or not s:find(' для «',1,true) then return end
    local body,tail=s:match('^(.-)( для «[^»]+».*)$')
    if not body then return end
    local head,mat=body:match('^(.-)( из .+)$')
    head=head or body
    for pos in (' '..head):gmatch('() ') do
        local noun=head:sub(pos)
        local part=G.music_part(noun)
        if part and part.n==noun then
            local form=({[2]=part.gen,[4]=part.acc,[5]=part.ins,[6]=part.pre})[c]
            if not form then return end
            local prefix=head:sub(1,pos-1):gsub('[^ ]+',function(w) return G.inflect(w,c) end)
            return prefix..form..(mat or '')..tail
        end
    end
end
local function accuse(s)
    local name,prefix,last,count=G.gear_marks(s)
    local v=component_case(name,4)
    if v then return prefix..v..last..count end
    v=G.gear_case(name,4)
    if v==name then
        local first,tail=name:match('^(.-)( из .+)$')
        first=first or name
        local changed=G.gear_case(first,4)
        if changed~=first then v=changed..(tail or '') end
        local coin,place=name:match('^(.- монета)( .*)$')
        if coin and coin:match('ая монета$') then v=coin:gsub('ая монета$','ую монету')..place end
        v=v:gsub('^шляпа ','шляпу '):gsub('^рукавица ','рукавицу '):gsub('^чашка ','чашку ')
            :gsub('^вода([ %[])','воду%1'):gsub('^вода$','воду')
    end
    return prefix..v..last..count
end
-- Parse a whole object, including its quality marks and count. The marks
-- delimit the item, not the possessive or the following preposition.
local possessors={my=true,our=true,your=true,his=true,her=true,its=true,their=true,thy=true}
local function bare_item(raw)
    local value=raw:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    local owner,rest=value:match('^([A-Za-z]+) (.+)$')
    if owner then owner=owner:lower() end
    if possessors[owner] then
        local own=rest:match('^own (.+)$')
        return own or rest,owner,own~=nil
    end
    local noun,whose=value:match('^(.+) of ([a-z]+) own$')
    if possessors[whose] then return noun,whose,true end
    return value
end
-- On replay a possessive before «серебряные монеты» is not the mint.
-- Leave names and issue years to the normal coin parser.
local coin_prefix={['все']=true,['обе']=true,['свои']=true,['собственные']=true}
for owner in pairs(possessors) do coin_prefix[G.possessive(owner,4,1)]=true end
local function basic_item(raw,c,subject,explicit,depth)
    if not raw then return end
    local pro=G.personal(raw,c)
    if pro then return pro end
    local value,owner,emphasis=bare_item(raw)
    local base,pre,post,stack=G.gear_marks(value)
    if not owner and (c==1 or c==4) and base:find(' монеты$') and coin_prefix[base:match('^[^ ]+')] then
        local lead,money=base:match('^(.+) ([^ ]+ монеты)$')
        if lead and G.item_name(money) then
            for word in lead:gmatch('[^ ]+') do
                if not coin_prefix[word] and not word:find('^%d+$') then lead=nil break end
            end
            if lead then return value,4 end
        end
    end
    local fixed,gender=G.counted_gear(base,c)
    if not fixed then fixed,gender=G.container_form(base,c,subject,depth) end
    if not fixed then fixed,gender=G.titled_item(base,c) end
    local label=fixed
    if not label then label,gender=G.supply_parts(base..stack,subject,depth) end
    if not label and not base:find('[a-zA-Z]') and not G.clipped_item(base) then label=base..stack end
    if not label or (G.gear_latin(label) and not G.minted_label(label)) then return end
    local name=fixed or label:sub(1,#label-#stack)
    local head=name:match('^(.-) из ') or name
    local _,g=G.item_name(head)
    local adj=G.modifier[head:match('^[^ ]+')]
    g=g or gender or G.gender[head] or G.gear_gender[head] or G.gear_gender[head:match('^[^ ]+')]
        or (adj and ({m=1,f=2,n=3,p=4})[adj[1]])
    if not g and G.natural_item then _,g=G.natural_item(head) end
    local form=fixed or c==4 and accuse(name) or component_case(name,c) or G.gear_case(name,c)
    local pron=''
    if owner and (owner~=subject or explicit or emphasis) then
        -- A catch can be animate: «своего окуня», «своих окуней».
        local case=c
        if c==4 and (g==1 or g==4) and form~=name and form==G.gear_case(name,2) then case=2 end
        local possessive=G.possessive(owner==subject and 'self' or owner,g,case)
        if possessive then pron=possessive..' ' elseif owner~=subject then return end
        if emphasis then
            if not g then return end
            local word=G.agree('собственный',g)
            pron=(owner==subject and '' or pron)..G.modifier[word][(case or 1)+1]..' '
        end
    end
    return pron..pre..form..post..stack,g
end
-- "One of her picks" agrees with a single pick. The set stays in the
-- genitive, even for "with one of her picks" or "from one of the chests".
local counts={
    one={{'один','одного','одному','один','одним','одном'},
         {'одна','одной','одной','одну','одной','одной'},
         {'одно','одного','одному','одно','одним','одном'}},
    two={{'два','двух','двум','два','двумя','двух'},
         {'две','двух','двум','две','двумя','двух'}},
    three={{'три','трёх','трём','три','тремя','трёх'}},
    four={{'четыре','четырёх','четырём','четыре','четырьмя','четырёх'}},
    both={{'оба','обоих','обоим','оба','обоими','обоих'},
          {'обе','обеих','обеим','обе','обеими','обеих'}},
    all={{'все','всех','всем','все','всеми','всех'}},
}
local function count_word(word,g,c)
    local forms=counts[word]
    if forms then return (forms[g] or forms[1])[c or 1] end
    return word
end
-- A pair is a single feminine unit; the boots in the pair are masculine.
-- For a stack the number is not part of the name of each member.
local function set_unit(base)
    local count,body=G.gear_count(base)
    if not count then count,body=G.stack_parts(base) end
    if not count then
        body,count=base:match('^(.-) %[(%d+)%]$')
    end
    body=body or base
    if body:find('^pairs? of ') then return 'пара',2,tonumber(count) end
    local name,g=G.stack_item(body,'1')
    if not name and body:find(' монеты$') and G.coin_title and G.coin_title(body) then
        name,g='монета',2
    end
    return name,g,tonumber(count)
end
local function selection(raw)
    local key,body=raw:match('^([^ ]+) of (.+)$')
    if not key then
        key,body=raw:match('^([^ ]+) (.+)$')
        if key~='all' and key~='both' then return end
    elseif not counts[key] and not key:find('^%d+$') then return end
    return key,body
end
local function portion(raw,c,subject,depth)
    local key,body=selection(raw)
    if not key or (depth or 0)>=5 then return end
    local whole=key=='all' or key=='both'
    local base,owner,own=bare_item(body)
    local set,g=basic_item(body,whole and c or 2,subject,true,(depth or 0)+1)
    if not set then return end
    local _,gender,count=set_unit(base)
    if count and count<2 or g~=4 and not count then return end
    if key=='all' then return count_word(key,4,c)..' '..set,4 end
    if not gender or gender==4 then return end
    local word=count_word(key,gender,c)
    if key=='both' then
        if count then return end
        -- «Обе свои кирки», but «оба своих меча» and «оба своих копья».
        if gender~=2 and (c==1 or c==4) then
            local two=G.counted_gear('2 '..base,c)
            if not two then return end
            local pron=owner and G.possessive(owner==subject and 'self' or owner,4,2)
            local prefix=pron and pron..' ' or ''
            if own then prefix=(owner==subject and '' or prefix)..'собственных ' end
            set=prefix..two:sub(3)
        end
        return word..' '..set,4
    end
    local one=key=='one' or tonumber(key)==1
    return word..' из '..set,one and gender or 4
end
local function single(raw,c,subject,explicit,depth)
    if raw and (raw:find(' of ',1,true) or raw:find('^both ') or raw:find('^all ')) then
        local name,g=portion(raw,c,subject,depth)
        if name then return name,g end
    end
    return basic_item(raw,c,subject,explicit,depth)
end
local function thing(raw,c,subject,explicit,depth,prep)
    if not raw or (depth or 0)>5 then return end
    local text,restore=G.protect_titles(raw,true)
    if restore then
        local name,g=thing(text,c,subject,explicit,depth,prep)
        return restore(name),g
    end
    -- «Либо в рюкзак, либо в мешок» needs both prepositions inside
    -- the alternative. An ordinary list may share its first one.
    local paired=prep and (raw:find('^both ') and raw:find(' and ',1,true)
        or raw:find('^either ') or raw:find('^neither '))
    local function attach(name)
        return G.gear_preposition(prep,name)..' '..name
    end
    local value,g=G.item_series(raw,function(part)
        local name,gender=single(part,c,subject,explicit,depth)
        if name and paired then name=attach(name) end
        return name,gender
    end)
    if not value then value,g=single(raw,c,subject,explicit,depth) end
    if not value then return end
    if prep and not paired then value=attach(value) end
    return value,g
end
G.gear_phrase=thing
local heat_sources={
    ['near magma']='рядом с магмой',['near lava']='рядом с лавой',
    ['near campfire']='возле костра',['near fire']='возле огня',
    ['near burning trunk']='рядом с горящим стволом',['рядом горящий ствол']='рядом с горящим стволом',
    ['near burning cap']='рядом с горящей шляпкой гриба',['рядом с горящей шляпкой']='рядом с горящей шляпкой гриба',
    ['near burning branches']='рядом с горящими ветвями',
    ['near burning twigs']='рядом с горящими веточками',['рядом с горящими ветками']='рядом с горящими веточками',
}
local function heat_place(s)
    for raw,place in pairs(heat_sources) do
        if s:sub(-#raw-1)==' '..raw then return s:sub(1,-#raw-2),' '..place end
        if s:sub(-#place-1)==' '..place then return s:sub(1,-#place-2),' '..place end
    end
    if not s:find(' near ',1,true) and not s:find(' рядом ',1,true)
        and not s:find(' возле ',1,true) then return s,'' end
end
local function heat_command(s,title)
    local raw=s:match('^Heat (.+)$') or s:match('^Нагреть (.+)$')
    if not raw then return end
    local item,place=heat_place((raw:gsub('^— ','')))
    if not item then return end
    local label=title and not G.gear_latin(title) and accuse(title) or thing(item,4,'your')
    if label then return 'Нагреть '..label..place end
end
local verbs={['Осмотреть']='Осмотреть',['Выбросить']='Бросить на землю',['Снять']='Снять',
    ['Надеть']='Надеть',['Съесть']='Съесть',['Выпить']='Выпить',['Метнуть']='Метнуть',
    ['Достать']='Достать',['Пристегнуть']='Пристегнуть',['Подобрать']='Подобрать',
    ['Бросить на землю']='Бросить на землю',
    ['Положить или поставить']='Положить или поставить',['Put or place']='Положить или поставить',
    Draw='Достать',Strap='Пристегнуть',Ignite='Поджечь',['Поджечь']='Поджечь',
    ['Опустошить']='Опустошить',['Взять']='Взять',['Наполнить']='Наполнить',
    View='Осмотреть',Inspect='Осмотреть',Examine='Осмотреть',Drop='Бросить на землю',Remove='Снять',
    Wear='Надеть',Eat='Съесть',Drink='Выпить',Throw='Метнуть',Empty='Опустошить',Get='Взять',
    Fill='Наполнить',Read='Прочитать',Wield='Взять в руку',Use='Использовать',Lick='Лизнуть',
    Open='Открыть',Close='Закрыть',Unlock='Отпереть',Lock='Запереть',Push='Толкнуть',
    Pull='Потянуть за',Cut='Разрезать',Take='Взять',Give='Отдать',Load='Зарядить',Unload='Разрядить',
    ['Take off']='Снять',['Pull off']='Снять',['Put on']='Надеть',['Take out']='Достать',['Pick up']='Подобрать',
    ['Put in']='Вместилище',['Убрать в']='Вместилище',['Положить в']='Вместилище',Name='Дать имя'}
-- DF offers Drop and Throw separately for a liquid and for its vessel.
local liquid_verbs={['Бросить на землю']='Вылить',['Метнуть']='Выплеснуть'}
local function is_water(item)
    local raw=bare_item(item)
    return G.water_label(raw)~=nil
end
-- L25181 and L25186 can surround several translated fragments. Split
-- a native «с» only before an identified liquid, never inside a title.
local function fill_parts(raw)
    local box,what=raw:match('^(.+) with (.+)$')
    if what then return box,what end
    box,what=raw:match('^(.+) с (.+)$')
    if what and is_water(what) then return box,what end
end
local function fill_command(s,title)
    local raw=s:match('^Fill (.+)$') or s:match('^Наполнить (.+)$')
    if not raw then return end
    local box,what=fill_parts(raw)
    if not box then return end
    -- Keep the original command if its contents cannot be translated.
    -- Falling through to the short Fill label would drop the liquid.
    local name=thing(box,4,'your') or title and not G.gear_latin(title) and accuse(title)
    local fluid=thing(what,5,'your')
    if name and fluid then return 'Наполнить '..name..' '..fluid,true end
    return nil,true
end
local function put_in(target,liquid)
    return (liquid and 'Перелить ' or 'Убрать ')..G.gear_preposition('в',target)..' '..target
end
-- DF can supply a translated command and an untranslated object. Keep
-- the three-word commands intact before looking for a short verb.
local function command_parts(s)
    local v,item=s:match('^([^ ]+ [^ ]+ [^ ]+) (.+)$')
    if not verbs[v] then v,item=s:match('^([^ ]+ [^ ]+) (.+)$') end
    if not verbs[v] then v,item=s:match('^([^ ]+) (.+)$') end
    if verbs[v] and not (liquid_verbs[verbs[v]] and item:find('^в ')) then return v,item end
end
local function command(s)
    if s:find('^Heat ') or s:find('^Нагреть ') then return heat_command(s) end
    local filled,complete=fill_command(s)
    if complete then return filled end
    local verb,what=command_parts(s)
    if not verb then return end
    local value,g=thing(what,4,'your')
    if not value or not g and not verb:find('^[A-Z]') then return end
    if verbs[verb]=='Вместилище' then return put_in(value,false) end
    if verb=='Name' then return 'Дать имя предмету' end
    local v=verbs[verb]
    if liquid_verbs[v] and is_water(what) then v=liquid_verbs[v] end
    return v..' '..value
end
G.gear_command=command
-- DF uses the same "Eat" menu command for food and equipment. For an
-- inedible object the resulting event is "You lick the ...". Its contents
-- have separate options, even for the water in a carried flask.
local gear={WEAPON=true,SHIELD=true,ARMOR=true,HELM=true,GLOVES=true,SHOES=true,PANTS=true,
            FLASK=true,BACKPACK=true,QUIVER=true,AMMO=true,COIN=true}
local function action(s,title,container,liquid,packed,kind)
    if s:find('^Heat ') or s:find('^Нагреть ') then return heat_command(s,title) end
    local filled,complete=fill_command(s,title)
    if complete then return filled end
    local v,name=s:match('^(.+) — (.+)$')
    if not name then v,name=command_parts(s) end
    if not name or not (verbs[v] or v=='Вместилище' or v=='Дать имя') then return end
    v=verbs[v] or v
    if v=='Вместилище' then
        local pos=container or thing(name,1,'your') or fallback(name)
        return put_in(accuse(pos),liquid)
    end
    if v=='Дать имя' then return 'Дать имя предмету' end
    if liquid then v=liquid_verbs[v] or v end
    if v=='Снять' and packed then v='Достать' end
    if v=='Съесть' and gear[kind] and not liquid then v='Лизнуть' end
    local label=title and not G.gear_latin(title) and accuse(title) or thing(title or name,4,'your')
    if label then return v..' '..label end
end
local function title(s)
    local normal=G.cap(s)..'. Что сделать?'
    if #normal<=79 then return normal end
    return 'Действия — '..s
end
-- Match long verbs before their short forms (put on / put). The actor
-- selects the column. Never replace a pronoun inside an item's name.
local reports={
    {'take out','takes out','достаёте','достаёт','достают','достаю','достаём'},
    {'pull out','pulls out','вынимаете','вынимает','вынимают','вынимаю','вынимаем'},
    {'take off','takes off','снимаете','снимает','снимают','снимаю','снимаем'},
    {'pull off','pulls off','снимаете','снимает','снимают','снимаю','снимаем'},
    {'put on','puts on','надеваете','надевает','надевают','надеваю','надеваем'},
    {'put away','puts away','убираете','убирает','убирают','убираю','убираем'},
    {'pack','packs','убираете','убирает','убирают','убираю','убираем'},
    {'pick up','picks up','подбираете','подбирает','подбирают','подбираю','подбираем'},
    {'wear','wears','надеваете','надевает','надевают','надеваю','надеваем'},
    {'remove','removes','снимаете','снимает','снимают','снимаю','снимаем'},
    {'drop','drops','бросаете на землю','бросает на землю','бросают на землю','бросаю на землю','бросаем на землю'},
    {'throw','throws','бросаете','бросает','бросают','бросаю','бросаем'},
    {'eat','eats','съедаете','съедает','съедают','съедаю','съедаем'},
    {'drink','drinks','выпиваете','выпивает','выпивают','выпиваю','выпиваем'},
    {'put','puts','кладёте','кладёт','кладут','кладу','кладём'},
    {'lick','licks','облизываете','облизывает','облизывают','облизываю','облизываем'},
    {'fill','fills','наполняете','наполняет','наполняют','наполняю','наполняем'},
    {'heat','heats','греете','греет','греют','грею','греем'},
    {'empty','empties','опустошаете','опустошает','опустошают','опустошаю','опустошаем'},
    {'draw','draws','извлекаете','извлекает','извлекают','извлекаю','извлекаем'},
    {'take','takes','берёте','берёт','берут','беру','берём'},
    {'hold','holds','держите','держит','держат','держу','держим'},
    {'give','gives','отдаёте','отдаёт','отдают','отдаю','отдаём'},
    {'hand','hands','передаёте','передаёт','передают','передаю','передаём'},
    {'show','shows','показываете','показывает','показывают','показываю','показываем'},
    {'open','opens','открываете','открывает','открывают','открываю','открываем'},
    {'close','closes','закрываете','закрывает','закрывают','закрываю','закрываем'},
    {'read','reads','читаете','читает','читают','читаю','читаем'},
    {'pour','pours','переливаете','переливает','переливают','переливаю','переливаем'},
    {'strap','straps','закрепляете','закрепляет','закрепляют','закрепляю','закрепляем'},
    {'wield','wields','берёте в руку','берёт в руку','берут в руку','беру в руку','берём в руку'},
    {'use','uses','используете','использует','используют','использую','используем'},
    {'inspect','inspects','осматриваете','осматривает','осматривают','осматриваю','осматриваем'},
    {'examine','examines','изучаете','изучает','изучают','изучаю','изучаем'},
    {'unlock','unlocks','отпираете','отпирает','отпирают','отпираю','отпираем'},
    {'lock','locks','запираете','запирает','запирают','запираю','запираем'},
    {'load','loads','заряжаете','заряжает','заряжают','заряжаю','заряжаем'},
    {'unload','unloads','разряжаете','разряжает','разряжают','разряжаю','разряжаем'},
    {'pick','picks','срываете','срывает','срывают','срываю','срываем'},
    {'gather','gathers','собираете','собирает','собирают','собираю','собираем'},
    {'buy','buys','покупаете','покупает','покупают','покупаю','покупаем'},
    {'sell','sells','продаёте','продаёт','продают','продаю','продаём'},
    {'receive','receives','получаете','получает','получают','получаю','получаем'},
    {'lose','loses','теряете','теряет','теряют','теряю','теряем'},
}
local subjects={['вы']={3,'your'},['он']={4,'his'},['она']={4,'her'},['оно']={4,'its'},
    ['они']={5,'their'},['я']={6,'my'},['мы']={7,'our'},['кто-то']={4,''},['все']={5,'their'}}
local occupations={fighter=true,warrior=true,['боец']=true,['воин']=true}
for key,label in pairs(G.d.profession) do
    occupations[key],occupations[G.lower(label)]=true,true
end
local family_owners={['ваш']='your',['ваша']='your',['ваши']='your',['мой']='my',['моя']='my',['мои']='my',
    ['наш']='our',['наша']='our',['наши']='our',['его']='his',['её']='her',['их']='their',
    ['свой']='self',['своя']='self',['свои']='self'}
-- Some group names coincide with an oblique singular («матери»,
-- «супруги»). Only use them for people in a conversation or an action.
local groups={fathers='отцы',mothers='матери',brothers='братья',sisters='сёстры',children='дети',
    uncles='дяди',friends='друзья',['half-brothers']='сводные братья',['half-sisters']='сводные сёстры'}
local group_forms={}
for _,row in ipairs({
    'sons сыновья сыновей сыновьям сыновьями сыновьях',
    'daughters дочери дочерей дочерям дочерьми дочерях',
    'parents родители родителей родителям родителями родителях',
    'husbands мужья мужей мужьям мужьями мужьях',
    'wives жёны жён жёнам жёнами жёнах',
    'spouses супруги супругов супругам супругами супругах',
    'aunts тёти тётей тётям тётями тётях',
    'grandfathers дедушки дедушек дедушкам дедушками дедушках',
    'grandmothers бабушки бабушек бабушкам бабушками бабушках',
    'nephews племянники племянников племянникам племянниками племянниках',
    'nieces племянницы племянниц племянницам племянницами племянницах',
    'cousins кузены кузенов кузенам кузенами кузенах',
    'grandsons внуки внуков внукам внуками внуках',
    'granddaughters внучки внучек внучкам внучками внучках',
    'companions спутники спутников спутникам спутниками спутниках',
    'companion спутник спутника спутнику спутником спутнике',
    'guards стражники стражников стражникам стражниками стражниках',
    'followers последователи последователей последователям последователями последователях',
}) do
    local key,n,r,d,t,p=table.unpack(G.name_words(row))
    groups[key]=n
    group_forms[n]={n,r,d,r,t,p}
end
local native_groups={}
for _,name in pairs(groups) do native_groups[name]=name end
-- A party can also be a celebration. Require a possessor here, as on
-- the party roster, and decline the collective noun as an inanimate.
local collectives={party='отряд',group='группа',['отряд']='отряд',['группа']='группа'}
local function relative_name(s,c,subject,group_only)
    if not G.road_speaker then return end
    local raw=s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    local first,noun=raw:match('^([^ ]+) (.+)$')
    if first then first=G.uncap(first) end
    local owner=possessors[first] and first or family_owners[first]
    if not owner then noun=raw end
    if noun~=G.uncap(noun) or #noun>35 then return end
    -- Test the entire noun in the dialogue dictionary. In particular,
    -- "her mother" has a possessor, while "show her the book" does not.
    local collective=owner and collectives[noun]
    local name=collective or groups[noun] or native_groups[noun]
    local g
    if collective then g=collective=='группа' and 2 or 1
    elseif name then
        g=name=='спутник' and 1 or 4
    elseif group_only then return
    else
        local pair=G.paired_relative and G.paired_relative(noun,c,owner==subject and 'self' or owner)
        if pair then return pair,false end
        local label=G.road_speaker('your '..noun)
        if not label then return end
        local adjective
        adjective,name=label:match('^(ваша?) (.+)$')
        if not name then return end
        g=adjective=='ваша' and 2 or 1
    end
    local forms=group_forms[name]
    local form=forms and forms[c] or G.inflect(name,c)
    if owner then
        local pron=G.possessive(owner==subject and 'self' or owner,g,c==4 and g~=2 and not collective and 2 or c)
        if not pron then return end
        form=pron..' '..form
    end
    return form,g==4
end
-- Consult only the explicit group list from dialogue. Looking up single
-- relatives here would call road_speaker again.
function G.party_members(s,c,subject)
    if s=='все' or s=='Все' then return G.personal('everyone',c),true end
    return relative_name(s,c,subject,true)
end
local function known_person(s,c,prep,subject)
    local name=G.personal(s,c,prep)
    if name then return name end
    local relative,plural=relative_name(s,c,subject)
    if relative then return relative,plural end
    local title=G.lower(s):gsub('^the ',''):gsub('^an? ',''):gsub(' %d+$','')
    -- A bare, capitalised profession may be a given name. Keep the
    -- spelling in the target slot even when that word has a dictionary key.
    if s:match('^[A-Z]') and G.lower(s)==title and (occupations[title] or G.d.office[title]) then return s end
    if G.road_speaker and G.d.office[title] then
        local bearer=G.road_speaker(s)
        if bearer=='священный берег' or bearer=='возвышенный лагерь' then
            bearer='носитель титула «'..G.cap(bearer)..'»'
        end
        if bearer and bearer:find('^носитель титула «') then return G.inflect(bearer,c) end
    end
    name=G.encounters.actor(s,c)
    local race,job=title:match('^([^ ]+) (.+)$')
    if G.combat_actor and (name or occupations[title]
        or (race and G.gear_species(race) and (occupations[job] or G.road_speaker and G.road_speaker(s)))
        or (s:find(' %d+$') and G.encounters.actor(title,1))) then
        name=G.combat_actor(s,c,prep,true) or name
    end
    if name then return name end
    local animal=G.gear_species(s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
    if animal then return G.inflect(animal,c) end
end
-- Exact action phrases. The object can be a person, a reflexive or a
-- pronoun after a preposition (с ней, за ним, от них).
local interactions={
    {'talk to','talks to','говорите с','говорит с','говорят с','говорю с','говорим с',5,true},
    {'speak to','speaks to','обращаетесь к','обращается к','обращаются к','обращаюсь к','обращаемся к',3,true},
    {'follow','follows','следуете за','следует за','следуют за','следую за','следуем за',5,true},
    {'join','joins','присоединяетесь к','присоединяется к','присоединяются к','присоединяюсь к','присоединяемся к',3,true},
    {'run away from','runs away from','убегаете от','убегает от','убегают от','убегаю от','убегаем от',2,true},
    {'look at','looks at','смотрите на','смотрит на','смотрят на','смотрю на','смотрим на',4,true},
    {'wave to','waves to','машете','машет','машут','машу','машем',3},
    {'help','helps','помогаете','помогает','помогают','помогаю','помогаем',3},
    {'smile at','smiles at','улыбаетесь','улыбается','улыбаются','улыбаюсь','улыбаемся',3},
    {'see','sees','видите','видит','видят','вижу','видим',4},
    {'hear','hears','слышите','слышит','слышат','слышу','слышим',4},
    {'notice','notices','замечаете','замечает','замечают','замечаю','замечаем',4},
    {'greet','greets','приветствуете','приветствует','приветствуют','приветствую','приветствуем',4},
    {'thank','thanks','благодарите','благодарит','благодарят','благодарю','благодарим',4},
    {'hug','hugs','обнимаете','обнимает','обнимают','обнимаю','обнимаем',4},
    {'protect','protects','защищаете','защищает','защищают','защищаю','защищаем',4},
    {'push','pushes','толкаете','толкает','толкают','толкаю','толкаем',4},
    {'attack','attacks','атакуете','атакует','атакуют','атакую','атакуем',4},
    {'catch','catches','ловите','ловит','ловят','ловлю','ловим',4},
    {'release','releases','отпускаете','отпускает','отпускают','отпускаю','отпускаем',4},
    {'ask','asks','спрашиваете','спрашивает','спрашивают','спрашиваю','спрашиваем',4},
    {'call','calls','зовёте','зовёт','зовут','зову','зовём',4},
    {'listen to','listens to','слушаете','слушает','слушают','слушаю','слушаем',4},
    {'heal','heals','лечите','лечит','лечат','лечу','лечим',4},
    {'save','saves','спасаете','спасает','спасают','спасаю','спасаем',4},
    {'chase','chases','преследуете','преследует','преследуют','преследую','преследуем',4},
    {'approach','approaches','подходите к','подходит к','подходят к','подхожу к','подходим к',3,true},
    {'wait for','waits for','ждёте','ждёт','ждут','жду','ждём',4},
    {'hide from','hides from','прячетесь от','прячется от','прячутся от','прячусь от','прячемся от',2,true},
    {'fight','fights','сражаетесь с','сражается с','сражаются с','сражаюсь с','сражаемся с',5,true},
    {'trade with','trades with','торгуете с','торгует с','торгуют с','торгую с','торгуем с',5,true},
    {'bow to','bows to','кланяетесь','кланяется','кланяются','кланяюсь','кланяемся',3},
}
local movements={
    {'stand up','stands up','встаёте','встаёт','встают','встаю','встаём'},
    {'sit down','sits down','садитесь','садится','садятся','сажусь','садимся'},
    {'lie down','lies down','ложитесь','ложится','ложатся','ложусь','ложимся'},
    {'fall over','falls over','падаете','падает','падают','падаю','падаем'},
    {'fall down','falls down','падаете','падает','падают','падаю','падаем'},
    {'fall asleep','falls asleep','засыпаете','засыпает','засыпают','засыпаю','засыпаем'},
    {'wake up','wakes up','просыпаетесь','просыпается','просыпаются','просыпаюсь','просыпаемся'},
    {'step back','steps back','отступаете на шаг','отступает на шаг','отступают на шаг','отступаю на шаг','отступаем на шаг'},
    {'dodge','dodges','уклоняетесь','уклоняется','уклоняются','уклоняюсь','уклоняемся'},
    {'roll away','rolls away','откатываетесь в сторону','откатывается в сторону','откатываются в сторону','откатываюсь в сторону','откатываемся в сторону'},
    {'jump away','jumps away','отпрыгиваете','отпрыгивает','отпрыгивают','отпрыгиваю','отпрыгиваем'},
    {'jump aside','jumps aside','отпрыгиваете в сторону','отпрыгивает в сторону','отпрыгивают в сторону','отпрыгиваю в сторону','отпрыгиваем в сторону'},
    {'are asleep','is asleep','спите','спит','спят','сплю','спим'},
    {'are already sleeping','is already sleeping','уже спите','уже спит','уже спят','уже сплю','уже спим'},
    {'run away','runs away','убегаете','убегает','убегают','убегаю','убегаем'},
    {'stop','stops','останавливаетесь','останавливается','останавливаются','останавливаюсь','останавливаемся'},
    {'wait','waits','ждёте','ждёт','ждут','жду','ждём'},
    {'rest','rests','отдыхаете','отдыхает','отдыхают','отдыхаю','отдыхаем'},
    {'sleep','sleeps','спите','спит','спят','сплю','спим'},
    {'hide','hides','прячетесь','прячется','прячутся','прячусь','прячемся'},
    {'kneel','kneels','встаёте на колени','встаёт на колени','встают на колени','встаю на колени','встаём на колени'},
    {'get up','gets up','поднимаетесь','поднимается','поднимаются','поднимаюсь','поднимаемся'},
    {'lose balance','loses balance','теряете равновесие','теряет равновесие','теряют равновесие','теряю равновесие','теряем равновесие'},
    {'regain balance','regains balance','восстанавливаете равновесие','восстанавливает равновесие','восстанавливают равновесие','восстанавливаю равновесие','восстанавливаем равновесие'},
    {'run','runs','бежите','бежит','бегут','бегу','бежим','running','бежать'},
    {'walk','walks','идёте','идёт','идут','иду','идём','walking','идти'},
    {'move','moves','движетесь','движется','движутся','движусь','движемся','moving','двигаться'},
    {'sprint','sprints','мчитесь','мчится','мчатся','мчусь','мчимся','sprinting','бежать изо всех сил'},
    {'swim','swims','плывёте','плывёт','плывут','плыву','плывём','swimming','плыть'},
    {'crawl','crawls','ползёте','ползёт','ползут','ползу','ползём','crawling','ползти'},
    {'jump','jumps','прыгаете','прыгает','прыгают','прыгаю','прыгаем','jumping','прыгать'},
    {'climb','climbs','карабкаетесь','карабкается','карабкаются','карабкаюсь','карабкаемся','climbing','карабкаться'},
    {'sneak','sneaks','крадётесь','крадётся','крадутся','крадусь','крадёмся','sneaking','красться'},
    {'fly','flies','летите','летит','летят','лечу','летим','flying','лететь'},
}
-- Index once at load time. An unrelated announcement should never need
-- to scan a catalogue of every verb or every possible character.
local actions,steps={},{}
for _,row in ipairs(movements) do
    steps[row[1]],steps[row[2]]=row,row
    if row[8] then
        local begin,finish={},{}
        for i,v in ipairs({'начинаете','начинает','начинают','начинаю','начинаем'}) do
            begin[i+2]=v..' '..row[9]
            finish[i+2]=({'перестаёте','перестаёт','перестают','перестаю','перестаём'})[i]..' '..row[9]
        end
        for _,aux in ipairs({'start ','starts ','begin ','begins '}) do
            steps[aux..row[8]],steps[aux..'to '..row[1]]=begin,begin
        end
        steps['stop '..row[8]],steps['stops '..row[8]]=finish,finish
    end
end
for _,rows in ipairs({reports,interactions}) do
    for _,row in ipairs(rows) do
        for i=1,7 do actions[row[i]]=row end
    end
end
-- Native eat/drink prompts and older drop reports use different verbs.
-- Keep their wording while agreeing the following noun.
for word,source in pairs({['едите']='eat',['пьёте']='drink',['выбрасываете']='drop'}) do
    local v=actions[source]
    actions[word]={v[1],v[2],word}
end
local verb_start={}
for _,words in ipairs({actions,steps}) do
    for word in pairs(words) do verb_start[word:match('^[^ ]+')]=true end
end
local function action_subject(raw)
    local first,rest=raw:match('^([^ ]+) (.+)$')
    if not first then return end
    local who=G.personal(first,1)
    local form=subjects[who]
    if not form then
        local article=first=='The' or first=='A' or first=='An'
        if not article and not possessors[G.uncap(first)] and not family_owners[G.uncap(first)] then return end
        for pos in rest:gmatch('() ') do
            local tail=rest:sub(pos+1)
            if verb_start[tail:match('^[^ ]+')] then
                local plural
                local person=rest:sub(1,pos-1)
                if article then who,plural=known_person(person,1)
                else who,plural=G.party_members(first..' '..person,1) end
                if who then form=plural and subjects['они'] or {4,''} rest=tail break end
            end
        end
    end
    if form then return who,form,rest end
end
local function action_parts(raw)
    local who,form,rest=action_subject(raw)
    if not form then return end
    local movement=steps[rest]
    if movement then return G.cap(who)..' '..movement[form[1]] end
    local motion,dir=rest:match('^([a-z]+) ([A-Za-z]+)$')
    if not motion then motion,dir=rest:match('^([a-z]+) to the ([A-Za-z]+)$') end
    if steps[motion] and steps[motion][8] then
        local bearing=G.encounters.bearing(dir)
        local place=bearing and 'на '..bearing or ({up='вверх',down='вниз',forward='вперёд',backward='назад'})[dir]
        if place then return G.cap(who)..' '..steps[motion][form[1]]..' '..place end
    end
    -- Separable English verbs can put their particle after the object.
    local take,item,position=rest:match('^(takes?) (.-) off (.+)$')
    if not take then take,item,position=rest:match('^(pulls?) (.-) off (.+)$') end
    if position and possessors[position:match('^([^ ]+) ')] then
        rest=take..' off '..item..' from '..position
    end
    local pull,object,source=rest:match('^(pulls?) (.-) out of (.+)$')
    if pull then rest=pull..' out '..object..' from '..source end
    local v,noun,particle=rest:match('^([a-z]+) (.+) ([a-z]+)$')
    if v and actions[v..' '..particle] then rest=v..' '..particle..' '..noun end
    for _,pattern in ipairs({'^([^ ]+ [^ ]+ [^ ]+) (.+)$','^([^ ]+ [^ ]+) (.+)$','^([^ ]+) (.+)$'}) do
        local word,what=rest:match(pattern)
        local verb=actions[word]
        if verb and (word==verb[form[1]==4 and 2 or 1] or word==verb[form[1]]) then
            return nil,verb,what,who,form
        end
    end
end
-- Only direct objects can supply the gender of a following "it".
-- A recipient and the target of a throw have their own pronouns.
local object_pronouns={'he','she','it','they'}
local preposition=G.gear_preposition
local function recipients(s,c,p,repeat_word,owner)
    local function person(part)
        if repeat_word then part=part:gsub('^'..repeat_word..' ','') end
        local name=known_person(part,c,p~=nil,owner)
        if name and p then return preposition(p,name)..' '..name end
        return name
    end
    return G.gear_series(s,person) or person(s)
end
local function transfer(s,owner)
    local item,to=s:match('^(.-) to (.+)$')
    if to then
        local target=G.item_owner_target and G.item_owner_target(to)
        return item,target or recipients(to,3,nil,'to',owner)
    end
    -- In "show him and her the flask" the recipients precede the item.
    -- Split only after a complete person or series of people.
    local recipient
    for pos in s:gmatch('() ') do
        local rest=s:sub(pos+1)
        if not rest:find('^and ') and not rest:find('^or ') then
            local who=recipients(s:sub(1,pos-1),3,nil,nil,owner)
            if who then
                item,recipient=rest,who
                if rest:find('^the ') or rest:find('^an? ') or possessors[rest:match('^([^ ]+) ')] then break end
            end
        end
    end
    return item,recipient
end
-- The head of "21 стрелу" is singular but "them" refers to all 21.
-- Conversely, berries or grapes may have a singular collective name.
local function members(item)
    if not item then return end
    local group,set=selection(item)
    local raw=G.gear_marks(bare_item(set or item))
    if group and group~='one' and group~='1' then return 4 end
    local count,body=G.gear_count(raw)
    if group and not (body or raw):find('^pairs? of ') then return end
    if (count and tonumber(count)>1) or (body or raw):find('^pairs? of ') or raw:find('^пара ') then return 4 end
    if G.natural_item and raw:find('s$') then
        local _,g=G.natural_item(raw)
        return g
    end
end
local function interaction(verb,what,who,form,referent,context)
    local label=verb[form[1]]
    local stem,prep=label:match('^(.*) ([^ ]+)$')
    local gear=verb[1]=='see' or verb[1]=='catch' or verb[1]=='look at'
    local lead=G.cap(who)..(what:find('^neither ') and ' не ' or ' ')..(verb[9] and stem or label)..' '
    local function recipient(part)
        if gear and part=='it' and referent then part=object_pronouns[referent] end
        if gear and what=='them' and context then part=object_pronouns[members(context.item)] or part end
        local name=known_person(part,verb[8],verb[9],form[2])
        if name and prep and verb[9] then
            return preposition(prep,name)..' '..name
        end
        return name
    end
    local people=G.gear_series(what,recipient) or recipient(what)
    if people then
        return lead..people,referent
    end
    if gear then
        local case=verb[1]=='see' and what:find('^neither ') and 2 or 4
        local item,g=thing(what,case,form[2],true,nil,verb[9] and prep)
        if item then return lead..item,g,what end
    end
end
local attached={
    ['верх тела']='туловище',['низ тела']='пояс',['верхняя часть тела']='туловище',['нижняя часть тела']='пояс',
    ['правая кисть']='правая рука',['левая кисть']='левая рука',
    ['правая ступня']='правая нога',['левая ступня']='левая нога',
    ['левый плечевой сустав']='левое плечо',['правый плечевой сустав']='правое плечо',
    ['левый бедренный сустав']='левое бедро',['правый бедренный сустав']='правое бедро',
    ['левый тазобедренный сустав']='левое бедро',['правый тазобедренный сустав']='правое бедро',
    ['пояс']='пояс',belt='пояс',waist='пояс',chest='грудь',hand='рука',foot='нога',
    shoulder='плечо',wrist='запястье',arm='рука',leg='нога',
    hands='руки',feet='ноги',arms='руки',legs='ноги',
    pocket='карман',['left pocket']='левый карман',['right pocket']='правый карман',
}
local attachment_gender={['туловище']=3,['пояс']=1,['плечо']=3,['запястье']=3,
    ['карман']=1,['левый карман']=1,['правый карман']=1,['рука']=2,['руки']=4,['ноги']=4}
local grip={['левая кисть']='левой рукой',['правая кисть']='правой рукой',
    ['left hand']='левой рукой',['right hand']='правой рукой',
    ['левая рука']='левой рукой',['правая рука']='правой рукой'}
-- Locations use a few second prepositional forms. A description about
-- an eye still takes «о глазе»; an embedded item is «в глазу».
local locatives={['рот']='рту',['нос']='носу',['глаз']='глазу',['лоб']='лбу',['бок']='боку'}
local function body_location(name)
    local form=G.inflect(name,6)
    local last=locatives[name:match('[^ ]+$')]
    if last then form=form:gsub('[^ ]+$',last) end
    return form
end
local function attachment(raw,owner,c,prep)
    local key=G.lower(raw)
    c=c or 6
    local whose,body=key:match('^([a-z]+) (.+)$')
    if possessors[whose] then key=body else whose=nil end
    local limb,g=G.encounters.body(key)
    local label=attached[G.d.gear_limb[key] or key] or limb
    if not label then return end
    local pron=''
    if whose and whose~=owner then
        local form=G.possessive(whose,attachment_gender[label] or G.gender[label] or g,c)
        if not form then return end
        pron=form..' '
    end
    local form=pron..(c==6 and body_location(label) or G.inflect(label,c))
    return preposition(prep or 'на',form)..' '..form
end
local function interior(raw)
    local owner=raw:match('^([^ ]+) ')
    if possessors[owner] then
        local site=raw:match(' ([^ ]+)$')
        if site=='hand' or site=='pocket' or site=='mouth' then return site end
    end
end
local fill_water={'наливаете','наливает','наливают','наливаю','наливаем'}
local water_actions={
    drop={'выливаете','выливает','выливают','выливаю','выливаем'},
    throw={'выплёскиваете','выплёскивает','выплёскивают','выплёскиваю','выплёскиваем'},
}
local garments={}
local function garment(name)
    -- One ring, two rings and a pair of gauntlets use different head forms.
    garments[name:match('[^ ]+$')]=true
    garments[G.gear_case(name,2):match('[^ ]+$')]=true
end
for _,item in ipairs(G.words('перчатка рукавица варежка наруч сапог ботинок сандалия туфля башмак носок браслет кольцо серьга ожерелье амулет корона шлем шляпа шапка капюшон маска плащ накидка пояс щит доспехи поножи штаны рубаха шарф кольчуга жилет кафтан платье юбка',' ')) do
    garment(item)
    local plural=G.item_plurals[item]
    if plural then garment(plural) end
end
garment('латная рукавица')
garment('латные рукавицы')
local function item_type(raw,owner)
    -- A different owner puts a possessive *outside* the quality marks.
    -- Ignore it here only. The full translation still keeps it and the title.
    local _,part=selection(raw)
    local label=part and set_unit(bare_item(part)) or thing(bare_item(raw),1,owner)
    if not label then return end
    local box=G.gear_marks(label:match('^(.-) со? ') or label)
    box=box:gsub(' [^ ]+ работы$',''):gsub(' [^ ]+ качества$',''):gsub('^пара ','')
    local plain=G.gear_marks((box:gsub(' \3+%d+\4$','')))
    local head=plain:match('^(.-) из ') or plain
    return head:match('[^ ]+$')
end
local sling={'','','закидываете','закидывает','закидывают','закидываю','закидываем'}
-- A long anatomical position can overflow the 38-cell slot. Keep the
-- ordinal and both directions, shortening them only when necessary.
local compact_part={
    ['первом']='1-м',['втором']='2-м',['третьем']='3-м',['четвёртом']='4-м',['пятом']='5-м',
    ['первых']='1-х',['вторых']='2-х',['третьих']='3-х',['четвёртых']='4-х',['пятых']='5-х',
    ['первой']='1-й',['второй']='2-й',['третьей']='3-й',['четвёртой']='4-й',['пятой']='5-й',
}
local compact_side={
    ['левом']='лев.',['левой']='лев.',['левых']='лев.',['правом']='пр.',['правой']='пр.',['правых']='пр.',
    ['средних']='сред.',
    ['переднем']='пер.',['передней']='пер.',['передних']='пер.',['заднем']='зад.',['задних']='зад.',
    ['верхних']='верх.',['нижних']='нижн.',['нижней']='нижн.',['верхней']='верх.',
    ['левого']='лев.',['правого']='пр.',['задней']='зад.',
    ['верхнего']='верх.',['среднего']='сред.',['нижнего']='нижн.',
}
local function slot_text(prefix,location)
    if #prefix+#location>38 then location=location:gsub('[^ ]+',compact_part) end
    if #prefix+#location>38 then location=location:gsub('[^ ]+',compact_side) end
    if #prefix+#location<=38 then return prefix..location end
end
local function slot(place,raw,item)
    local position=place:match('^Strapped to (.+)$') or place:match('^Пристёгнут[аоы]? к (.+)$')
    if position then
        local site=attachment(position)
        if site then return slot_text('Крепление ',site) or slot_text('Крепл. ',site) or slot_text('',G.cap(site)) end
        return
    end
    -- A sewn item takes the accusative, a wrapping the genitive.
    -- Describe only known attachment points and keep the item's gender.
    local sewn=place:match('^Sewn into (.+)$') or place:match('^Вшит[аоы]? в (.+)$')
    local wrapped=place:match('^Wrapped around (.+)$') or place:match('^Обёрнут[аоы]? вокруг (.+)$')
    if sewn or wrapped then
        local site=attachment(sewn or wrapped,nil,sewn and 4 or 2,sewn and 'в' or 'вокруг')
        if not site then return end
        if not raw and item then raw=dfhack.items.getDescription(item,0) end
        local _,gender=thing(raw,1)
        local suffix=({'','а','о','ы'})[gender]
        if suffix then return slot_text((sewn and 'Вшит' or 'Обёрнут')..suffix..' ',site) end
        return
    end
    local native=G.d.gear_limb[G.lower(place)]
    if native then place=G.cap(native) end
    if place=='Верх тела' or place=='верх тела' then return 'Верхняя часть тела' end
    if place=='Низ тела' or place=='низ тела' then return 'Нижняя часть тела' end
    local stuck=place:match('^Застрял[аои]? в (.+)$') or place:match('^Stuck in (.+)$')
    local inside=stuck or place:match('^In (.+)$')
    if not inside then return native and place end
    local name=G.encounters.body(G.lower(inside))
    if not name then return end
    local site=body_location(name)
    local prep=(site:find('^втор') or site=='рту' or site=='ртах' or site=='лбу') and 'во ' or 'в '
    if not stuck then return slot_text(G.cap(prep),site) end
    if not raw and item then raw=dfhack.items.getDescription(item,0) end
    local _,gender=thing(raw,1)
    local verb=({'Застрял','Застряла','Застряло','Застряли'})[gender]
    if verb and (site~=name or name=='сердце') then
        local label=slot_text(verb..' '..prep,site)
        if label then return label end
    end
    if #name<=29 then return 'В ране ('..name..')' end
    return slot_text(G.cap(prep),site)
end
-- DF can draw the entire material name past the inventory column. Erase
-- that tail only if every cell belongs to this exact item.
local function source_width(x,y,old,limit,text,...)
    if #old<limit then return old end
    for i=1,select('#',...) do
        local name=select(i,...)
        if name and #name>limit and #name<=82 and name:sub(1,limit)==old
            and text(x,y,#name)==name then return name end
    end
    return old
end
local function burden(s)
    -- Both occurrences of 0xe2 are the game's weight symbol. In our font
    -- it reads as the Cyrillic abbreviation for tonnes. Keep the ratio.
    local a,b=s:match('^Груз: ([<%d.,]+)т/([<%d.,]+)т$')
    if a then return 'Груз: '..a..' из '..b end
end
local function settlement(s,short)
    local raw=s:match('^You receive (.+)') or s:match('^Вы receive (.+)') or s:match('^Вы получаете (.+)')
    if not raw then return end
    local goods=raw:match('^(.-)[ \t\r\n]*, чтобы завершить сделку%.$') or raw:match('^(.-) to conclude the transaction%.$')
    if not goods then return end
    -- Names, contents and the items themselves may each contain "and".
    -- Resolve the whole list just as in an ordinary handover.
    local items=thing(goods,4)
    if items then return (short and 'Вы получили ' or 'По сделке вы получили ')..items..'.' end
end
-- The natural-item dictionary also includes cut stones. Only harvested
-- items can change "pull off" from removing gear to picking a crop.
local gems={}
for one,many in pairs(G.d.gem_pair or {}) do gems[one],gems[many]=true,true end
local function gathered(s)
    if not G.natural_item then return end
    local raw=G.gear_marks(bare_item(s))
    local _,part=G.gear_count(raw)
    if part then raw=G.gear_marks(part) end
    if raw=='ash' or raw=='ashes' then return end
    local name=G.natural_item(raw)
    if name and not gems[name] then return name end
end
local function picked_from(source,items,owner)
    if not G.field_plant then return end
    local fruit=gathered(items) or G.item_series(items,gathered)
    if not fruit then return end
    local plant,whose=bare_item(source)
    local label,g=G.field_plant(plant,true)
    if not label then return end
    if label=='куст '..G.gear_case(fruit,2) then label='куст' end
    local form=G.gear_case(label,2)
    if whose and whose~=owner then
        local pronoun=G.possessive(whose,g,2)
        if not pronoun then return end
        form=pronoun..' '..form
    end
    return preposition('с',form)..' '..form
end
local wear_action={['take out']=true,['pull out']=true,['put on']=true,wear=true,remove=true,['take off']=true}
local matching_recipient={'ему','ей','ему','им'}
local independent={mine='my',ours='our',yours='your',his='his',hers='her',theirs='their',thine='thy'}
local function owned_object(raw,owner,g,context)
    if not g or not context or not context.item then return end
    local whose=independent[raw] or raw:match('^([a-z]+) own$')
    if not possessors[whose] then return end
    local case=4
    if g==1 or g==4 then
        local noun=bare_item(context.item)
        local form=thing(noun,4,owner)
        if form and form~=thing(noun,1,owner) and form==thing(noun,2,owner) then case=2 end
    end
    return G.possessive(whose==owner and 'self' or whose,g,case)
end
-- English can omit the noun after "one". Recover it only from a known,
-- homogeneous set. The recipient of a transfer is never its antecedent.
local function chosen_object(raw,owner,referent,context,changed)
    if not referent or not context or not context.item then return end
    local another=raw=='another' or raw=='another one'
    local other=raw=='the other' or raw=='the other one'
    local key,of=selection(raw)
    if not key then
        if raw~='one' and not another and not other then return end
        key='one'
    elseif of~='them' and not (key=='one' and independent[of]) then return end
    local group,set=selection(context.item)
    local base=bare_item(set or context.item)
    local pair=base:match('^pair of (.+)$')
    local unit,g,count=set_unit(pair or base)
    if not unit or not g or g==4 then return end
    local one=count_word('one',g,4)
    if other or another then
        if changed or other then return ({'другой','другую','другое'})[g],g,unit,true end
        return 'ещё '..one,g,unit
    end
    local whose=independent[of]
    if whose then
        local pron=G.possessive(whose==owner and 'self' or whose,4,2)
        -- «Одна из своих» is complete, but «одна из её» requires a noun.
        if pron=='его' or pron=='её' or pron=='их' then
            local kind=item_type(unit,owner)
            local many=kind and G.stack_item(kind,'2')
            if not many then return end
            pron=pron..' '..G.gear_case(many,2)
        end
        return one..' из '..pron,g,unit,true
    end
    if group=='one' or group=='1' then return end
    if referent~=4 and not pair and not (count and count>1) then return end
    if key=='one' or key=='1' then return (key=='1' and key or one)..(of and ' из них' or ''),g,unit end
    if key=='all' then return 'их все',4 end
    if key=='both' then return count_word(key,g,4),4 end
    return count_word(key,g,4)..' из них',4
end
local function object_action(verb,raw,actor,form,short,referent,context)
    local who,owner=G.cap(actor)..' ',form[2]
    local changed_actor=context and context.actor and context.actor~=actor
    -- Retain the original object as well as gender. A key and a helmet
    -- both take «его», but only the helmet is worn.
    local function original(value)
        if context and context.item and (value=='it' or value=='them') then return context.item end
        local _,_,unit=chosen_object(value,owner,referent,context,changed_actor)
        if unit then return unit end
        return value
    end
    local op=verb[1]
    local lead=who..verb[form[1]]..' '
    local tail=''
    local vessel
    -- The antecedent can be the container, not the new direct object.
    -- Without a noun, use «туда» or «оттуда» instead of guessing its gender.
    local function location(s,c,prep)
        if s=='it' or s=='them' then
            local g=s=='them' and 4 or referent
            if s=='it' and context and context.vessel and context.vessel~=4 and
                (op=='put' or op=='pack' or op=='take' or op=='take out' or op=='remove') then
                g=context.vessel
            end
            if g then return ' '..prep..' '..G.personal(object_pronouns[g],c,true),g end
            lead=lead..(c==2 and 'оттуда ' or 'туда ')
            return ''
        end
        if (prep=='из' or prep=='в') and interior(s) then
            local place=attachment(s,owner,c,prep)
            if place then return ' '..place end
        end
        local label,g=thing(s,c,owner,nil,nil,prep)
        if label then return ' '..label,g end
    end
    if op=='drink' and raw:find('^from ') then
        local source=raw:sub(6)
        local label,g
        if source=='it' or source=='them' then
            g=source=='them' and 4 or referent
            if g then label='из '..G.personal(object_pronouns[g],2,true) end
        else label,g=thing(source,2,owner,nil,nil,'из') end
        if label then
            local drink=({'пьёте','пьёт','пьют','пью','пьём'})[form[1]-2]
            return who..(label:find('^ни ') and 'не ' or '')..drink..' '..label,g
        end
        return
    elseif op=='give' or op=='hand' or op=='show' then
        local item,person=transfer(raw,owner)
        if not person then return end
        if person:find('^ни ') then lead=who..'не '..verb[form[1]]..' ' end
        -- With a new subject the object cannot be shared by ellipsis.
        -- Keep the short pronoun before the recipient ("она отдаёт её ему").
        if item=='it' or item=='them' then
            if item=='it' and referent and not changed_actor and not (context and context.interrupted) then
                return lead..person,referent
            end
            -- Avoid strings of similar pronouns («её ей», «их им»).
            -- Only repeat a known head with the same gender and number.
            if context and context.item and person==matching_recipient[referent]
                and not context.item:find(' and ',1,true) and not context.item:find(' и ',1,true) then
                local kind=item_type(context.item,owner)
                if kind then
                    local noun,g=G.item_name(kind)
                    if noun and g==referent then return lead..person..' '..G.gear_case(noun,4),g end
                end
            end
            tail=' '..person
        else
            lead=lead..person..' '
        end
        raw=item
    elseif op=='put' and raw:match(' on '..owner..' back$') then
        raw=raw:gsub(' on '..owner..' back$','')
        local kind=item_type(original(raw),owner)
        local action=(kind=='рюкзак' or kind=='мешок' or kind=='сумка') and sling or actions['put away']
        lead=who..action[form[1]]..' '
        tail=' за спину'
    elseif op=='strap' then
        local item,body=raw:match('^(.-) to (.+)$')
        if body then
            local place=attachment(body,owner)
            if not place then return end
            raw,tail=item,' '..place
        end
    elseif op=='throw' then
        local item,to=raw:match('^(.-) at (.+)$')
        if to then
            local person=recipients(to,4,is_water(original(item)) and 'на' or 'в','at',owner)
            if not person then return end
            raw,tail=item,' '..person
        end
    elseif op=='fill' then
        local item,what=fill_parts(raw)
        if what then
            local liquid=thing(what,5,owner)
            if not liquid then return end
            raw,tail=item,' '..liquid
        end
    elseif op=='heat' then
        local item=raw:match('^(.+) to no effect$') or raw:match('^(.+) без всякого результата$')
        raw,tail=heat_place(item or raw)
        if not raw then return end
        if item then tail=tail..' без всякого результата' end
    end
    local held,hand=raw:match('^(.-) with '..owner..' (.+)$')
    if hand and grip[G.lower(hand)] then
        if held=='it' or held=='them' then tail=' '..grip[G.lower(hand)]..tail
        else lead=lead..grip[G.lower(hand)]..' ' end
        raw=held
    end
    -- In a lock action the key is a tool, not a second item inside
    -- the chest. Keep its owner and all quality markers in the phrase.
    if op=='lock' or op=='unlock' or op=='open' or op=='close' then
        local target,tool=raw:match('^(.-) with (.+)$')
        if tool=='it' or tool=='them' then
            local g=tool=='them' and 4 or referent
            if not g then return end
            lead=lead..G.personal(object_pronouns[g],5)..' '
            raw=target
        elseif tool then
            local kind=item_type(tool,owner)
            if kind=='ключ' or kind=='ключи' then
                local key=thing(tool,5,owner)
                if not key then return end
                raw,tail=target,' '..key
            end
        end
    end
    local event,place=raw:match('^(.-) ([^ ]+ the [^ ]+)$')
    local ground=place and G.ground_destination[place]
    if ground and (op=='put' or op=='throw' or op=='drop' or op=='pick up' or op=='take') then
        if op=='pick up' or op=='take' then ground=G.ground_location[place] or ground end
        if op=='drop' then lead=lead:gsub(' на землю $',' ') end
        raw,tail=event,' '..ground
    end
    local item,placed,box=raw:match('^(.-) и ([^ ]+) в (.+)$')
    if placed~=actions.put[form[1]] then item,placed,box=nil,nil,nil end
    if not box and op=='pick up' then
        local linked=raw:gsub(' и put',' and put'):gsub(' into ',' in ')
        item,box=linked:match('^(.-) and put[s]? it in (.+)$')
        if not box then item,box=linked:match('^(.-) and put[s]? them in (.+)$') end
    end
    if not box then item,box=raw:match('^(.-) into (.+)$') end
    if not box and (op=='put' or op=='pack' or op=='put away') then
        item,box=raw:match('^(.-) in (.+)$')
        if not box then item,box=raw:match('^(.-) в (.+)$') end
    end
    if box then
        local container,g=location(box,4,'в')
        if not container then return end
        if op=='put' and G.water_label((original(item):gsub('^the ',''))) then
            lead=who..fill_water[form[1]-2]..' '
        end
        if op=='put' or op=='pack' or op=='put away' then
            vessel=g
            if (box=='it' or box=='them') and item~='it' and item~='them' then
                lead,container=G.trim(lead)..container..' ',''
            end
        end
        if op=='pick up' or placed then
            if short and actor=='вы' and op=='pick up' then lead='Вы убираете '
            else tail=' и '..actions.put[form[1]] end
        end
        if op=='pour' then
            local liquid,source=item:match('^(.-) from (.+)$')
            if source then
                local origin=location(source,2,'из')
                if not origin then return end
                item=liquid
                if source=='it' or source=='them' then lead=G.trim(lead)..origin..' '
                else tail=origin end
            end
        end
        raw,tail=item,tail..container
    else
        if (op=='put' or op=='put on') and not ground then
            local what,surface=raw:match('^(.-) on (.+)$')
            if surface then
                local worn=possessors[surface:match('^([^ ]+) ')] and attachment(surface,owner,4)
                local where=worn and ' '..worn or location(surface,4,'на')
                if not where then return end
                if worn and garments[item_type(original(what),owner)] then
                    lead=who..actions.wear[form[1]]..' '
                end
                raw,tail=what,where
            end
        end
        local contents,from=raw:match('^(.-) from (.+)$')
        if not from then contents,from=raw:match('^(.-) out of (.+)$') end
        if not from and raw:find('[a-zA-Z]') then contents,from=raw:match('^(.-) из the (.+)$') end
        if not from and G.gear_containers
            and (op=='take out' or op=='pull out' or op=='remove' or op=='take') then
            -- In «фляга из серебра из рюкзак из кожи» only the middle
            -- «из» introduces a container. Keep both material phrases.
            for cut in raw:gmatch('() из ') do
                local source=raw:sub(cut+#' из ')
                if G.gear_containers[item_type(source,owner)] then
                    -- «из сумки» is already genitive singular. Reading it as
                    -- nominative plural here would change it to «из сумок».
                    contents,from=raw:sub(1,cut-1),G.container_genitive[source] or source
                    break
                end
            end
        end
        local site
        if from and possessors[from:match('^([^ ]+) ')] and not from:find(' chest$') then
            local inner=interior(from)
            if inner and (op=='take' or op=='take out' or op=='pull out' or op=='remove' and inner~='hand') then
                site=attachment(from,owner,2,'из')
                if op=='remove' or op=='take' and inner=='mouth' then lead=who..actions['take out'][form[1]]..' ' end
            elseif op=='remove' or op=='take off' or op=='pull off' or op=='take' then
                site=attachment(from,owner,2,'с')
            end
        end
        if from and not site and op=='pull off' then site=picked_from(from,contents,owner) end
        if from and not site and op=='remove' then lead=who..actions['take out'][form[1]]..' ' end
        if site then
            raw,tail=contents,' '..site
        elseif (contents=='it' or contents=='them') and (from=='it' or from=='them') and op~='receive' then
            -- Two successive pronouns need not have the same antecedent.
            -- «Достаёте её оттуда» also works when both nouns are feminine.
            if op=='take' and raw:find(' out of ',1,true) then lead=who..actions['take out'][form[1]]..' ' end
            raw,tail=contents,' оттуда'
            vessel=context and context.vessel
        elseif from=='it' or (from=='them' and op~='receive' and
            (referent==4 or context and (context.vessel==4 or members(context.item)==4))) then
            local origin,g=location(from,2,'из')
            vessel=g
            lead,raw=G.trim(lead)..origin..' ',contents
        elseif from then
            local source=recipients(from,2,op=='receive' and 'от' or 'у','from',owner)
            local container=source
            if not container then container,vessel=thing(from,2,owner,nil,nil,'из') end
            if not container then return end
            raw,tail=contents,' '..container
            if contents:find('^[^ ]+ of ') and container:find('^из ') then
                local key=contents:match('^[^ ]+')
                if counts[key] and key~='all' and key~='both' or key:find('^%d+$') then
                    lead,tail=lead..container..' ',''
                end
            end
        end
    end
    -- In the harvesting message "pull off" has the sense of picking
    -- a fruit. In a clothing action it still means removing the item.
    if op=='pull off' and (gathered(raw) or G.item_series(raw,gathered)) then
        lead=who..actions.pick[form[1]]..' '
    end
    if water_actions[op] and is_water(original(raw)) then
        lead=who..water_actions[op][form[1]-2]..' '
        if op=='drop' and tail=='' then tail=' на землю' end
    end
    local name,g=owned_object(raw,owner,referent,context)
    if name then
        -- Keep the type of the earlier item for "takes yours and puts it on".
        context.contrast=true
        g=referent
    elseif raw=='it' or raw=='them' then
        if context and wear_action[op] then vessel=vessel or context.vessel end
        g=referent or (raw=='them' and 4 or nil)
        if raw=='them' and g~=4 and context then g=members(context.item) or g end
        name=G.personal(object_pronouns[g],4) or 'это'
        if not changed_actor and referent and ((name=='его' and tail==' в него') or (name=='её' and tail==' в неё')
            or (op=='put' and tail:find(' в '..name..' ',1,true)==1)) then
            return G.trim(lead)..tail,referent,vessel
        end
        if op=='drop' and lead:find(' на землю $') then
            lead,tail=lead:gsub(' на землю $',' '),' на землю'..tail
        end
    else
        local unit,contrast
        name,g,unit,contrast=chosen_object(raw,owner,referent,context,changed_actor)
        if name then
            context.item,context.contrast=unit or context.item,contrast
        else
            name,g=thing(raw,4,owner,true)
            if name and context then context.item=raw end
        end
    end
    if name then
        if (name:find('^ни ') or tail:find('^ ни ')) and lead:sub(#who+1,#who+3)~='не ' then
            lead=who..'не '..lead:sub(#who+1)
        end
        return lead..name..tail,g,vessel
    end
end
local limits={
    {'You do not have a free grasp for ', 'У вас нет свободной руки, чтобы взять ',4},
    {'У вас нет свободной руки, чтобы взять ', 'У вас нет свободной руки, чтобы взять ',4},
    {"It won't fit in your ", 'Это не поместится ',4,'в'},
    {'Это не поместится в ', 'Это не поместится ',4,'в'},
    {'You have no ammunition for ', 'У вас нет боеприпасов для ',2},
    {"You don't have any ammunition for ", 'У вас нет боеприпасов для ',2},
    {'У вас нет боеприпасов для ', 'У вас нет боеприпасов для ',2},
    {'You lose hold of ', 'Вы выпускаете из рук ',4},
}
local function vessel_state(raw)
    local vessel,predicate=G.gear_predicate(raw)
    if not vessel or not G.gear_state(predicate,1) then return end
    vessel=vessel:gsub('^Ваш[аеи]? ','your ')
    local label,g=thing(vessel,1)
    if not g and vessel~=G.uncap(vessel) then label,g=thing(G.uncap(vessel),1) end
    local state=G.gear_state(predicate,g)
    if label and state then return G.cap(label)..' '..state end
end
-- The verb can govern several distinct transfers. Try this only after
-- normal item and recipient lists, so "his key and her flask" stays a list.
local transfers={give=true,show=true,hand=true}
local function distributed(verb,raw,actor,form,context)
    local op,owner=verb[1],form[2]
    if not (transfers[op] or op=='take' or op=='receive' or op=='put' or op=='pack') then return end
    if #raw>512 or not (raw:find(' and ',1,true) or raw:find(' и ',1,true))
        or raw:find(' or ',1,true) or raw:find(' nor ',1,true) or raw:find(' или ',1,true) then return end
    local function pair(part)
        local item,place
        if transfers[op] then
            item,place=transfer(part,owner)
        elseif op=='take' or op=='receive' then
            local source
            item,source=part:match('^(.-) from (.+)$')
            if not source or source=='it' then return end
            place=recipients(source,2,op=='take' and 'у' or 'от','from',owner)
                or thing(source,2,owner,nil,nil,'из')
        else
            local destination
            item,destination=part:match('^(.-) into (.+)$')
            if not destination then item,destination=part:match('^(.-) in (.+)$') end
            local prep='в'
            if not destination and op=='put' then
                item,destination=part:match('^(.-) on (.+)$')
                prep='на'
            end
            if not destination or destination=='it' or destination=='them'
                or G.water_label((item:gsub('^the ',''))) then return end
            if possessors[destination:match('^([^ ]+) ')] and attachment(destination,owner,4) then return end
            place=thing(destination,4,owner,nil,nil,prep)
        end
        if not place or not item or G.personal(item,4) or place:find('^ни ') then return end
        -- In "... to her and him and the key to the farmer", "him"
        -- belongs to the first recipient list, never to the second item.
        local first=item:match('^(.-) and ') or item:match('^(.-) и ') or item:match('^(.-), ')
        if first and G.personal(first,4) then return end
        local name=thing(item,4,owner,true)
        if not name or name:find('^ни ') then return end
        if op=='put' or op=='pack' then return {name,place} end
        return {place,name}
    end
    local parts={}
    local list=G.gear_series(raw,function(part)
        local result=pair(part)
        if result then parts[#parts+1]=result return '1' end
    end)
    if not list then
        -- Either half may itself contain a list of items or people.
        parts={}
        for pos in raw:gmatch('() ') do
            local word=raw:match('^([^ ]+) ',pos+1)
            if word=='and' or word=='и' then
                local a=pair((raw:sub(1,pos-1):gsub(',$','')))
                local b=a and pair(raw:sub(pos+#word+2))
                if b then parts={a,b} break end
            end
        end
    end
    if #parts<2 then return end
    local out={}
    for i,part in ipairs(parts) do
        local join=i==1 and '' or i==#parts and ', а ' or ', '
        out[i]=join..part[1]..(i==1 and ' ' or ' — ')..part[2]
    end
    if context then context.item=nil end
    return G.cap(actor)..' '..verb[form[1]]..' '..table.concat(out),4
end
local container_actions={close=true,lock=true,unlock=true,open=true}
local function one_report(s,short,context)
    local referent=context and context.gender
    local vessel=context and context.vessel
    local payment=settlement(s,short)
    if payment then return payment end
    if s=='You have nothing left to fire.' or s=='Вы have nothing left to fire.' then return 'Боеприпасы закончились.' end
    local raw,stop=s:match('^(.+)([.!])$')
    if not raw then return end
    local state=vessel_state(raw)
    if state then return state..stop end
    raw=raw:gsub('^Вы пробуете на язык ','Вы облизываете '):gsub('^Вы достаёте оружие ','You draw ')
        :gsub('^Вы ([a-z])','You %1')
    for _,rule in ipairs(limits) do
        if raw:find(rule[1],1,true)==1 then
            local item=thing(raw:sub(#rule[1]+1),rule[3],'your')
            if item then
                local prep=rule[4] and preposition(rule[4],item)..' ' or ''
                return rule[2]..prep..item..stop
            end
            return
        end
    end
    local simple,verb,what,who,form=action_parts(raw)
    -- Movement and conversation do not introduce a new item.
    local output,g,container=simple,referent
    local interrupted=simple~=nil
    if verb and verb[8] then
        local item
        output,g,item=interaction(verb,what,who,form,referent,context)
        if context and item then context.item=item end
        interrupted=not item
    elseif verb then
        -- Opening or locking the box should not lose track of its contents.
        -- Singular «it» cannot refer to a preceding set of boxes.
        local target=what:match('^(.-) with ') or what
        local use_vessel=vessel and container_actions[verb[1]] and
            (target=='it' and vessel~=4 or target=='them' and vessel==4)
        output,g,container=object_action(verb,what,who,form,short,use_vessel and vessel or referent,context)
        if not output then output,g=distributed(verb,what,who,form,context) end
        if use_vessel then
            g,container=referent,vessel
            interrupted=true
        end
    end
    if output then
        if context then context.interrupted=interrupted end
        return output..stop,g,interrupted and vessel or container
    end
end
-- A comma or "and" may still be part of a list of objects. Start another
-- clause only at a recognised verb, with or without a new subject.
local clause_links={['and then']=', а затем ',['and also']=', а также ',['but']=', но ',
    ['then']=', затем ',['и затем']=', а затем ',['а затем']=', а затем ',['но']=', но ',
    ['and']=' и ',['or']=' или ',['и']=' и ',['или']=' или '}
local function parse_report(s,short)
    local translated=one_report(s,short)
    -- "Drink" and "drinks" are nouns, too. In "takes a flask and
    -- drinks from it", give an agreeing verb a chance before a list.
    -- On replay e.g. «из раковины ... и кладёте» ends the material
    -- phrase at the second action, not at the end of the report.
    local next_action=s:match(' из .- и ([^ ]+) ')
    if (translated and not s:find(' drinks? from ') and not verb_start[next_action])
        or #s>512 or not s:find('[.!]$') then return translated end
    local raw=s:sub(1,-2)
    local who,_,rest=action_subject(raw)
    if not who then return translated end
    local actor=raw:sub(1,#raw-#rest)
    local start,parts=#actor+1,{}
    local context,join={}
    local function append(last)
        context.contrast=nil
        local line,g,container=one_report(actor..raw:sub(start,last)..'.',short,context)
        if not line then return end
        line=line:sub(1,-2)
        if join then
            local prefix=G.cap(who)..' '
            if context.actor==who and line:sub(1,#prefix)==prefix then
                line=line:sub(#prefix+1)
                if join==' и ' and parts[#parts-1]==join then parts[#parts-1]=', ' end
            else
                join=context.contrast and join==' и ' and ', а ' or join:gsub('^ ', ', ')
                line=G.uncap(line)
            end
            parts[#parts+1]=join
        end
        parts[#parts+1]=line
        context.actor,context.gender,context.vessel=who,g,container
        return true
    end
    for pos in raw:gmatch('() ') do
        if pos>start then
            local comma=raw:sub(pos-1,pos-1)==','
            local pair=raw:match('^([^ ]+ [^ ]+) ',pos+1)
            local key=clause_links[pair] and pair or raw:match('^([^ ]+) ',pos+1)
            local link=clause_links[key]
            if link or comma then
                local after=pos+1+(link and #key+1 or 0)
                local tail=raw:sub(after)
                local subject,_,verb=action_subject(G.cap(tail))
                verb=verb or tail
                if verb_start[verb:match('^[^ ]+')] and append(pos-(comma and 2 or 1)) then
                    if subject then
                        who,actor=subject,G.cap(tail:sub(1,#tail-#verb))
                    end
                    start,join=#raw-#verb+1,link or ', '
                end
            end
        end
    end
    if join and append(#raw) then return table.concat(parts)..s:sub(-1) end
    return translated
end
local function report(s,short,screen)
    local text,restore=G.protect_titles(s,true)
    -- When the journal reuses an already translated line, a clause after
    -- ", и" has its own subject. Passing that subject through the noun
    -- list would drop the comma and put e.g. «фермер» in the accusative.
    local value
    local lead,reply,stop=text:match('^(.-), и (.+)([.!])$')
    if lead and not G.gear_latin(reply) then
        if lead:find(' и ',1,true) and not G.gear_latin(lead) then value=text end
        for word in reply:gmatch(' ([^ ,]+)') do
            if verb_start[word] then
                local first=parse_report(lead..stop,short)
                if first then value=first:sub(1,-2)..', и '..reply..stop end
                break
            end
        end
    end
    value=value or parse_report(text,short)
    -- In L24144 the giver can be a named individual without an article.
    -- Keep these names out of the general action parser.
    if not value and G.adventure_handover then value=G.adventure_handover(text) end
    -- Check for untranslated words while the title is still protected.
    -- A quoted work can contain Latin letters, even embedded full stops.
    if screen and value and G.gear_latin(value) then return end
    if restore then return restore(value) end
    return value
end
G.inventory_report=report
-- A translated action prefix can hide a noun still in the nominative.
-- Limit the HUD pass to the verbs supplied by the inventory itself.
local item_leads={['достаёте']=true,['снимаете']=true,['надеваете']=true,['подбираете']=true,['берёте']=true,
    ['вынимаете']=true,['опустошаете']=true,['наполняете']=true,['греете']=true,['облизываете']=true,
    ['едите']=true,['пьёте']=true,['получаете']=true,
    ['кладёте']=true,['убираете']=true,['закрепляете']=true,['выбрасываете']=true}
function G.inventory_native_lead(s)
    return item_leads[s:match('^Вы ([^ ]+) ')] or s:find('^Вы бросаете на землю ')
        or s:find('^Вы пробуете на язык ') or s:find(' переда[еёю]т вам ')
end
-- A newly opened log can display the parent's words while the preview is
-- still empty. Replace only complete lines that agree with their own event.
-- The HUD is centred and the journal is left aligned, even for the same row.
local function item_event(row)
    local raw=row and row.parent and row.parent.text
    if not raw or #raw>120 then return end
    if raw:find('^You ') or raw:find('^Вы ') or raw:find('^Flying ')
        or raw:find('^Spinning ') or raw:find('^The flying ') or raw:find('^The spinning ') then return raw end
    if raw:find(' gives you ',1,true) or raw:find(' give you ',1,true) or raw:find(' переда[еёю]т вам ') then
        return raw,true
    end
    local first=raw:match('^([^ ]+) ')
    if first and (first=='The' or first=='A' or first=='An' or subjects[G.personal(first,1)]) then
        return raw,true
    end
end
local function rendered_event(old,raw,limit,items_only)
    if not old:find('[.!]$') or not (old:find('[A-Za-z]') or G.inventory_native_lead(old)) then return end
    local value=report(raw,false,true)
    if not value and not items_only then
        value=G.combat(raw)
        if value and G.gear_latin(value) then return end
    end
    if not value or value==old or #value>limit then return end
    if raw==old or (report(old,false,true) or not items_only and G.combat(old))==value then return value end
end
function G.inventory_feedback(upper,log,w,h,text,paint)
    if w<110 or h<36 then return end
    local x=math.floor(w/2)-49
    -- Loading, firing and impact may all arrive on the same frame.
    -- Check each centred line against its own event, never a neighbour.
    for i=0,math.min(#upper,h-8)-1 do
        local raw,items_only=item_event(upper[i])
        local y=7+i
        local line=raw and text(x,y,98)
        local old=line and G.trim(line)
        local ru=old and rendered_event(old,raw,96,items_only)
        if ru then
            local start=x+line:find(old,1,true)-1
            local dest=math.floor((w-#ru-1)/2)
            if math.abs(start*2+#old-w)<=4 then
                local left=math.min(start,dest)
                local right=math.max(start+#old,dest+#ru)
                paint(left,y,line:sub(left-x+1,right-x),string.rep(' ',dest-left)..ru,start,y)
            end
        end
    end
    if not log or #log==0 or #log>h-9 then return end
    local top=h-8-#log
    if text(x,top,9)~='Сообщения' or text(x+92,top,6)~='Готово' then return end
    for i=0,#log-1 do
        local source,items_only=item_event(log[i])
        if source then
            local y=top+2+i
            local old=text(x,y,92):gsub(' +$','')
            local ru=rendered_event(old,source,80,items_only)
            if ru then paint(x,y,old,ru) end
        end
    end
end
local directions={['Запад']='З',['Север']='С',['Восток']='В',['Юг']='Ю',W='З',N='С',E='В',S='Ю',
    NW='СЗ',NE='СВ',SW='ЮЗ',SE='ЮВ'}
-- Single-letter directions are also keyboard keys in other contexts.
-- Limit the conversion to the column of bearings beside the map icons.
local function bearings(w,h,text,paint)
    if w<86 or h<32 then return end
    local rows={}
    local count=0
    for y=1,9 do
        local word=text(3,y,4):gsub(' +$','')
        if word:match('^[СЗЮВ][СЗЮВ][СЗЮВ]?$') then count=count+1 end
        if word:match('^[NWES]$') then rows[y]=word end
    end
    if count>0 then
        -- A second list of bearings can open below the nine landmarks.
        -- Only touch an isolated direction beside an icon in that panel.
        if text(0,10,11)=='├         ┤' then
            for y=11,19 do
                local line=text(0,y,11)
                if line=='           ' then break end
                local word=line:match('^ [^ ] ([NWES]) +$')
                if word then rows[y]=word end
            end
        end
        for y,word in pairs(rows) do paint(3,y,word,directions[word]) end
    end
end
-- A right click on the map anchors the option list at the mouse.
-- The Look command instead puts the same actions at the bottom centre.
local function map_header(a,w,h,text)
    local label='Что вы хотите сделать?'
    local function at(x,y)
        return x>=0 and x+65<=w and y>=1 and y+3<h
            and text(x,y,#label)==label and text(x+59,y,6)=='Отмена'
            and text(x+6,y+3,2)=='a '
    end
    local x,y=a.context_tmx+6,a.context_tmy
    if at(x,y) then return x,y end
    -- DF shifts a menu away from an edge. Require both the full title
    -- and the first shortcut before touching any labels in that case.
    for row=1,h-4 do
        local pos=text(0,row,w):find(label,1,true)
        if pos and at(pos-1,row) then return pos-1,row end
    end
end
local function ground(mi,scr,w,h,text,paint)
    local a=mi.adventure.option_list
    if not a.open or mi.view_sheets.open or w<94 or h<35
        or not dfhack.gui.matchFocusString('dungeonmode/OptionList',scr) then return end
    local pointer=a.context==3 or a.context==6
    if mi.help.open and not (a.context==6 and mi.help.context==50) then return end
    local x=math.floor(w/2)-34
    if a.doing_pickup_amount then
        if pointer then return end
        local y=h-17
        local prompt=text(x,y+1,60):gsub(' +$','')
        if prompt:find('^Pick up how many%?') or prompt:find('^Сколько под') then
            local idx=a.pickup_amount_index
            if idx>=0 and idx<#a.option then
                local opt=a.option[idx]
                if df.adventure_environment_pick_up_ground_itemst:is_instance(opt) and opt.item then
                    local title=G.owned_supply(opt.item,true)
                    if title and #title<=62 then paint(x,y,text(x,y,62):gsub(' +$',''),title) end
                end
            end
            paint(x,y+1,prompt,'Сколько подобрать? (0-'..a.pickup_amount_max..')')
        end
        return
    end
    local near=pointer or a.context==7
    if not near and a.context~=0 then return end
    local header
    if pointer then
        x,header=map_header(a,w,h,text)
        if mi.help.open and (not header or header<23) then return end
    else
        for y=h-11,math.max(1,h-60),-3 do
            if text(x,y,12)=='Что вы хотит' then header=y break end
        end
    end
    if not header then return end
    local idx=a.scroll_position
    for y=header+3,(pointer and h-2 or h-8),3 do
        if idx>=#a.option then break end
        local opt=a.option[idx]
        local start=x+8+opt.depth
        local width=near and (55-opt.depth) or 54
        local old=text(start,y,width):gsub(' +$','')
        if near and #old==width and old:find('%.%.$') and text(start+width,y,1)=='.' then
            old=old..'.'
        end
        local ru
        if near then
            local ranged=old:find('выстрелить ',1,true) or old:find('метнуть ',1,true) or old:find('^Стрелять ')
                or old:find('Метнуть в ',1,true) or old:find(' shoot ',1,true) or old:find(' throw at ',1,true)
            if not (ranged and G.projectile_row and G.projectile_row(opt,start,y,width,text,paint,w-start)) then
                ru=G.encounters.near_action(old,width,opt)
            end
        elseif df.adventure_environment_pick_up_ground_itemst:is_instance(opt) and opt.item then
            local name=G.owned_supply(opt.item,true)
            if name then ru='Подобрать '..accuse(name)
            elseif old:find('^Get ') then ru='Подобрать '..accuse(fallback(old:sub(5))) end
        else
            local dir=old:match('^Развести костёр %((.-)%)$')
            if dir and directions[dir] then ru='Развести костёр ('..directions[dir]..')' end
        end
        -- The ground menu uses the actual item, bypassing near_action.
        -- Give long gem cuts the same shortening before the width check.
        if not near and ru and #ru>width and G.encounters.fit_pickup then
            ru=G.encounters.fit_pickup(ru,width)
        end
        if ru and #ru<=width then paint(start,y,old,ru) end
        idx=idx+1
    end
end
-- The tutorial can hide the Done button while the weight remains fully
-- visible. Respect the same limits as the item rows, including buttons.
local function exposed_right(y,bottom,edge)
    return y<=bottom-8 and edge-1 or y==bottom-6 and edge+19 or edge+27
end
local function draw_burden(base,y,raw,paint)
    local pos,weight=raw:match('()(Груз: [<%d.,]+т/[<%d.,]+т)$')
    if pos then paint(base+pos-1,y,weight,burden(weight)) end
end
local function draw(mi,scr,w,h,text,paint)
    local a=mi.adventure.inventory
    if not a.open or mi.view_sheets.open or w<108 or h<37 then return end
    local bottom,edge=G.popup_limit(w,h,text,'inventory')
    if not bottom and (mi.help.open or not dfhack.gui.matchFocusString('dungeonmode/Inventory',scr)) then return end
    local base=math.floor(w/2)-44
    local x=base+6
    local header
    local list=a.context>=0 and a.context<=5 or a.context==10
    if not list and (bottom or a.context~=9 and a.context~=7) then return end
    for y=h-11,math.max(1,h-60),-3 do
        local done=text(base+82,y,6)=='Готово'
        if bottom and y<=bottom and a.context==0 then
            local width=math.min(81,exposed_right(y,bottom,edge)-base)
            if width>0 then
                local shown=text(base,y,width)
                if shown:find('^Ваш инвентарь +Груз: ') then
                    -- The revised ratio needs one extra blank cell.
                    if shown:sub(-1)==' ' then draw_burden(base,y,shown:gsub(' +$',''),paint) end
                    if not done then return end
                end
            end
        end
        if done then header=y break end
    end
    if not header then return end
    local raw=text(base,header,81):gsub(' +$','')
    local selected,fluid
    if list then
        if not raw:find('^Ваш инвентарь') and not raw:find('^Что вы хотите ') then return end
        if not bottom or header>bottom then draw_burden(base,header,raw,paint) end
    elseif a.context==7 then
        if not a.context_item then return end
        local v=raw:match('^Where do you put (.+)%?$') or raw:match('^Куда положить (.+)%?$')
            or raw:match('^Куда вы хотите положить (.+)%?$')
        selected=G.owned_supply(a.context_item,true) or v and fallback(v)
        if not selected then return end
        fluid=a.context_item:getType()==df.item_type.LIQUID_MISC
        local ru=(fluid and 'Куда перелить ' or 'Куда положить ')..accuse(selected)..'?'
        if #ru<=80 then paint(base,header,raw,ru) end
    else
        local s=raw:match('^Для чего вам (.+)%?$') or raw:match('^Что сделать с предметом (.+)%?$')
            or raw:match('^What will you do with (.+)%?$') or raw:match('^Как поступить с предметом — (.+)%?$')
        -- A long object can push the final question mark off the panel.
        -- Recover its name only from the actual item in that case.
        if not a.context_item or not s and not raw:find('^Как поступить с предметом — ') then return end
        selected=G.owned_supply(a.context_item,true) or s and fallback(s)
        if not selected then return end
        fluid=a.context_item:getType()==df.item_type.LIQUID_MISC
        local ru=title(selected)
        if #ru<=80 then paint(base,header,raw,ru) end
    end
    local ops=a.option_current
    local idx=a.scroll_position
    for y=header+3,h-8,3 do
        if idx>=#ops then break end
        local opt=ops[idx]
        local offset=opt.depth
        if offset<0 or offset>9 then offset=0 end
        local start=x+offset+2
        local length=base+84-start
        if bottom and y<=bottom then
            -- Above the buttons an item can extend past the left edge
            -- of the panel. Keep the labels of its own buttons out.
            local right=exposed_right(y,bottom,edge)
            length=math.max(0,math.min(length,right-start))
        end
        local key=text(start-2,y,2)
        if key:match('^[a-zA-Z] $') then
            local old=text(start,y,length):gsub(' +$','')
            local ru
            if list then
                if opt.item then
                    ru=G.owned_supply(opt.item,true)
                    if ru and old:find('^Полный бурдюк') then ru='полный '..ru end
                    if ru and old:find('^Пустой бурдюк') then ru='пустой '..ru end
                end
            else
                local container,packed,kind=nil,false
                if df.adventure_environment_place_in_it_containerst:is_instance(opt) then
                    if opt.container then container=G.owned_supply(opt.container,true) end
                elseif df.adventure_option_remove_itemst:is_instance(opt) then
                    packed=not opt.invitem
                elseif df.adventure_option_eat_drink_itemst:is_instance(opt) and opt.item then
                    kind=df.item_type[opt.item:getType()]
                end
                ru=action(old,selected,container,fluid,packed,kind)
                -- Preserve the whole item, including quantity and quality,
                -- when the full drop command does not fit the option column.
                if ru and #ru>length and ru:find('^Бросить на землю ') then
                    ru='На землю — '..selected
                end
            end
            if list or a.context==9 then
                local place=text(x,y+1,36):gsub(' +$','')
                local label=slot(place,nil,list and opt.item or a.context_item)
                if label and #label<=38 then paint(x,y+1,place,label) end
            end
            if bottom and #old==length and text(start+length,y,1)~=' ' then ru=nil end
            if ru and old~='' and #old<=length and #ru<=length and not G.gear_latin(ru) then paint(start,y,old,ru) end
        end
        idx=idx+1
    end
    if bottom and text(edge+20,bottom-6,19)=='Не показыватьГотово' then
        -- At 67 lines the main menu's Done button runs straight into
        -- the tutorial checkbox. It becomes available when help closes.
        paint(edge+33,bottom-6,'Готово','      ')
    end
end
local function small_name(name,limit,short)
    if #name<=limit then return name end
    local tail=name:match(' %[%d+%]$') or ''
    if #tail>0 and limit>#tail+5 then
        name=name:sub(1,-#tail-1)
        limit=limit-#tail
    else tail='' end
    local coins,mint=name:match('^(.- монет[аы]) %((.+)%)$')
    if coins and not mint:match(', %d+$') and #name>limit and limit>#coins+7 then
        return coins..' ('..short(mint,limit-#coins-3)..')'..tail
    end
    local v=name:gsub('бриллиантовой огранки','брилл. огранки'):gsub('инструмент «','«')
    v=v:gsub('^приготовленн(..) ','готов%1 ')
    if #v>limit then v=v:gsub(' огранки$',' огр.'):gsub('^крупный ','кр. '):gsub('^крупная ','кр. ') end
    if #v>limit then v=v:gsub('серебряная монета','монета из серебра'):gsub('серебряные монеты','серебр. монеты') end
    return short(v,limit)..tail
end
-- The character sheet expands the first level of a container. Its scroll
-- offset therefore differs from both unit.inventory and the inventory menu.
local function worn(v,w,h,text,paint,short)
    if w<113 or h<32 or #v.viewing_unid~=1 then return end
    local unit=df.unit.find(v.active_id)
    if not unit then return end
    local offset=v.scroll_position_inventory
    local index=0
    local function draw(item,depth)
        local y=18+(index-offset)*3
        index=index+1
        if y<18 or y+1>h-6 then return end
        local x=w-89+depth
        local n=39-depth
        local old=text(x,y,n):gsub(' +$','')
        if old=='' or old:sub(1,1)==' ' or (depth==1 and text(x-1,y,1)~=' ') then return end
        local raw=dfhack.items.getDescription(item,0)
        local decorated=dfhack.items.getDescription(item,0,true)
        local ru=G.owned_supply(item,old==raw)
        local prefix=old:gsub('%.%.%.$',''):gsub(' +$','')
        local match=raw:find(prefix,1,true)==1 or decorated:find(prefix,1,true)==1
        if ru and not match then
            -- The underlying translation can already have supplied an
            -- adjective or a metal for the item before the ends are clipped.
            match=ru:find(prefix,1,true)==1
            if not match then
                for part in prefix:gmatch('[^ ]+') do
                    if #part>=4 and (raw:find(part,1,true) or ru:find(part,1,true)) then
                        match=true
                        break
                    end
                end
            end
        end
        if ru and match then
            old=source_width(x,y,old,n,text,ru,raw,decorated)
            paint(x,y,old,small_name(ru,n-1,short))
        end
        if depth==0 then
            local place=text(x,y+1,36):gsub(' +$','')
            local label=slot(place,raw)
            if label and #label<=38 then paint(x,y+1,place,label) end
        end
    end
    for _,k in ipairs(unit.inventory) do
        if 19+(index-offset)*3>h-6 then break end
        draw(k.item,0)
        for _,child in ipairs(dfhack.items.getContainedItems(k.item)) do
            draw(child,1)
        end
    end
    -- Unit contaminants follow the expanded gear rows. Never infer blood
    -- from the character's name: tears can have the very same owner.
    for y=18,h-7,3 do
        local x=w-89
        local old=text(x,y,41):gsub(' +$','')
        if old:find(' of ',1,true) then
            -- An uncut owner + species can be a little wider than the
            -- normal column. Never clear a separate control or icon.
            if #old==41 and not old:find('%.%.%.$') then
                local tail=text(x+41,y,22):match('^([\128-\255]+)  ')
                if tail then old=old..tail end
            end
            local where=text(x,y+1,39):gsub(' +$','')
            local slot=offset+math.floor((y-18)/3)-index
            local hint=G.encounters.spatter_hint(unit,slot,old,where)
            local label=G.encounters.spatter_label(old,38,hint)
            if label then paint(x,y,old,label) end
            local site=G.encounters.body(G.lower(where))
            if site and #site<=38 then paint(x,y+1,where,G.cap(site)) end
        end
    end
end
-- A native substitution may extend a single label one or two cells
-- left of the sheet column. Remove only a confirmed part of this label.
local function put_title(item,name,x,y,old,shown,text,paint)
    if old~=shown then
        local left=text(x-2,y,2)
        if left:sub(-1)~=' ' then
            local raw=dfhack.items.getDescription(item,0)
            local prefix=raw:match('^([^ ]+ )')
            for n=1,2 do
                local full=left:sub(-n)..old
                if full==name or full==shown or full==raw or
                    (prefix and #prefix>n and full:sub(1,#prefix)==prefix) then
                    paint(x-n,y,left:sub(-n),string.rep(' ',n))
                    break
                end
            end
        end
        paint(x,y,old,shown)
    end
end
local function contents(p,item,w,h,text,paint)
    local x=w-91
    local offset=p.scroll_position_item_contents
    local n=0
    for _,obj in ipairs(dfhack.items.getContainedItems(item)) do
        local y=24+3*(n-offset)
        n=n+1
        if y>=24 and y<=h-6 then
            local old=text(x,y,36):gsub(' +$','')
            local name=G.owned_supply(obj,true)
            if name and old~='' and old~=name and not old:find('^Вместилище') then
                local first,second=G.fit_pack_name(name,35)
                if second and y+1<h and not text(x,y+1,#second):find('[^ ]') then
                    local pen=dfhack.screen.readTile(x,y,false)
                    if pen then
                        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,second,false)
                        put_title(obj,name,x,y,old,first,text,paint)
                    end
                elseif not second then put_title(obj,name,x,y,old,first,text,paint) end
            end
        end
    end
end
local function weight(p,w,h,text,paint)
    if not p.open or w<114 or h<24 then return end
    local x=w-91
    for y=6,9 do
        -- The original unit glyph at byte 0xe2 looks like a Russian
        -- tonne abbreviation in this font. Retain the game's exact value.
        local old=text(x,y,29):match('^Вес: [<%d.,]+т')
        if old then paint(x,y,old,old:sub(1,-2)) end
    end
end
local function people(item,w,h,text,paint)
    if w<114 or h<24 then return end
    local x=w-91
    local owner=text(x,6,40):gsub(' +$','')
    local name=owner:match('^Владелец: (.+)$')
    if name then
        local who=dfhack.items.getOwner(item)
        local label='Владелец: '..G.item_person(name,who,30)
        if label~=owner and #label<=40 then paint(x,6,owner,label) end
    end
    -- In fortress mode the native link ends at column 34 without an
    -- ellipsis. A separate button starts at offset 41 and must stay intact.
    for y=20,h-5,3 do
        local old=text(x,y,40):gsub(' +$','')
        local person=old:match('^У кого — (.+)$')
        if person then
            local who=dfhack.items.getHolderUnit(item)
            if who then
                local label='Несёт '..G.item_person(person,who,34,#old==34 or #old==33)
                if #label<=40 then paint(x,y,old,label) end
            end
        end
    end
end
local function sheet(p,w,h,text,paint,short)
    if not p.open or #p.viewing_itid~=1 or w<114 or h<24 then return end
    local item=df.item.find(p.viewing_itid[0])
    if not item then return end
    weight(p,w,h,text,paint)
    G.item_refresh(p,w,h,text,paint)
    contents(p,item,w,h,text,paint)
    local x=w-91
    local y=5
    local first=text(x,y,38):gsub(' +$','')
    if first=='' then y=6 first=text(x,y,38):gsub(' +$','') end
    local name=G.owned_supply(item,true)
    if first~='' and name and not first:find('^Владелец:') then
        put_title(item,name,x,y,first,small_name(name,38,short),text,paint)
    end
    people(item,w,h,text,paint)
    for i=20,h-5,3 do
        local row=text(x-2,i,65):gsub(' +$','')
        local pos=row:find('In ',1,true)
        if pos and pos<=3 and #row>pos+2 then
            local box=dfhack.items.getContainer(item)
            if box or pos==3 then
                local target=box and G.owned_supply(box,true) or fallback(row:sub(pos+3))
                local next='Вместилище — '..target
                local shift=3-pos
                if #next<=62 then paint(x-shift,i,row:sub(pos),string.rep(' ',shift)..next) end
            end
        end
    end
end
return {item_card_label=small_name,item_weight=weight,item_people=people,inventory_draw=draw,inventory_sheet=sheet,inventory_action=action,inventory_acc=accuse,worn_gear=worn,
    inventory_slot=slot,inventory_burden=burden,inventory_source=source_width,
    inventory_ground=ground,inventory_report=report,adventure_bearings=bearings}
end
