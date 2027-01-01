-- Building reports use several different naming conventions. In particular
-- the game can concatenate a translated material and a capitalized building
-- type without an article. Do not treat custom building names as materials.
return function(G)
local buildings={}
for index,group in ipairs({'fort_m','fort_f','fort_n','fort_p'}) do
    for key,ru in pairs(G.d[group]) do
        local entry={ru,index}
        buildings[key],buildings[ru]=entry,entry
    end
end
-- Historical orders can include the unaccented singular noun.
buildings['жернов']=buildings.millstone
-- The site-building list also names workshops by trade. Reuse the job
-- vocabulary for those labels only (it also contains entire instructions
-- ending in "workshop"). Keep player-defined workshop names out of this map.
function G.register_workshops(terms)
    for _,trade in ipairs({'armorsmithing','metal crafting','carpentry','stoneworking',
        'forging','tanning','cloth clothing','leather clothing','bone carving','gem cutting',
        'weaponsmithing','bowmaking','blacksmithing','animal','cloth','custom'}) do
        local key=trade..' workshop'
        local name=terms[key]
        if name then
            local entry=buildings[name] or {name,trade=='animal' and 1 or 2}
            buildings[key],buildings[name]=entry,entry
        end
    end
end
local materials={}
for _,group in ipairs({G.d.gear_wood,G.d.gear_solid}) do
    for _,ru in pairs(group) do materials[ru]=true end
end
for m in ('камень|кожа|древесина|стекло|кость|дуб|сосна|ель|ясень|берёза|ива|яблоня'):gmatch('[^|]+') do
    materials[m]=true
end
local mixed={
    ['дерево']='древесина',['зелёное стекло']='green glass',['прозрачное стекло']='clear glass',
    ['хрусталь']='crystal glass',['зелёный стекло']='green glass',['прозрачный стекло']='clear glass',
}
local function building_parts(raw)
    local s=G.lower(G.trim(raw)):gsub('^the ',''):gsub('^an? ','')
    local entry=buildings[s]
    if entry then return entry[1],entry[1] end
    for at in s:gmatch('() ') do
        local head=s:sub(1,at-1)
        local item=buildings[s:sub(at+1)]
        if item then
            local m=mixed[head] or G.gear_material(head)
            if materials[m] or G.modifier[m] or m~=head or head:match(' glass$') then
                local name=G.material_name(m,item[1],item[2])
                if not name:find('[a-zA-Z]') then return name,item[1] end
            end
        end
    end
end
local function structure(raw)
    return (building_parts(raw))
end
G.report_structure=structure

local residents={
    ['dwarf child']='ребёнок-дварф',['dwarf baby']='младенец-дварф',
    ['human child']='ребёнок-человек',['human baby']='младенец-человек',
    ['elf child']='ребёнок-эльф',['elf baby']='младенец-эльф',
    ['goblin child']='ребёнок-гоблин',['goblin baby']='младенец-гоблин',
    ['baby boy']='мальчик',['baby girl']='девочка',boy='мальчик',girl='девочка',
    ['outpost broker']='торговый посредник',['outpost trader']='торговец',
    ['work order']='рабочий заказ',workers='рабочие',builders='строители',masons='каменщики',
    miners='шахтёры',mechanics='механики',carpenters='плотники',laborers='рабочие',
    merchants='торговцы',traders='торговцы',citizens='жители',settlers='поселенцы',
    migrants='переселенцы',soldiers='солдаты',visitors='гости',guards='стражники',
}
-- Creature nouns and adjectives can both precede the delegation type.
-- These are affiliations, never material + item descriptions.
for _,row in ipairs({
    {'human|человек|человеческий|людской','людской','людей'},
    {'elf|elven|эльф|эльфийский','эльфийский','эльфов'},
    {'dwarf|dwarven|дварф|дварфийский','дварфийский','дварфов'},
    {'goblin|гоблин|гоблинский','гоблинский','гоблинов'},
    {'kobold|кобольд|кобольдский','кобольдский','кобольдов'},
}) do
    for who in row[1]:gmatch('[^|]+') do
        residents[who..' caravan']=row[2]..' караван'
        residents[who..' diplomat']='дипломат '..row[3]
        residents[who..' merchant']=row[2]..' купец'
        residents[who..' trader']=row[2]..' торговец'
    end
end
local young,young_gender={},{}
for line in ([[
kitten|cat kitten=котёнок,котёнка,котята,котят
puppy|pup|dog puppy=щенок,щенка,щенки,щенков
calf|cow calf=телёнок,телёнка,телята,телят
foal|horse foal=жеребёнок,жеребёнка,жеребята,жеребят
piglet|pig piglet=поросёнок,поросёнка,поросята,поросят
kid|goat kid=козлёнок,козлёнка,козлята,козлят
lamb|sheep lamb=ягнёнок,ягнёнка,ягнята,ягнят
chick|chicken chick=цыплёнок,цыплёнка,цыплята,цыплят
duckling|duck duckling=утёнок,утёнка,утята,утят
gosling|goose gosling=гусёнок,гусёнка,гусята,гусят
baby|dwarven baby=младенец,младенца,младенцы,младенцев
girl|baby girl=девочка,девочку,девочки,девочек
boy|baby boy=мальчик,мальчика,мальчики,мальчиков
]]):gmatch('[^\r\n]+') do
    local keys,one,acc,many,pl=line:match('^(.+)=(.+),(.+),(.+),(.+)$')
    for key in keys:gmatch('[^|]+') do
        local plural=key:gsub('puppy$','puppie'):gsub('calf$','calve'):gsub('baby$','babie')..'s'
        young[key],young[plural]=acc,pl
        if not key:find('baby',1,true) then residents[key],residents[plural]=one,many end
    end
    young[one],young[many]=acc,pl
    if not keys:find('baby',1,true) then young_gender[one],young_gender[many]=1,4 end
end
young.twins,young.triplets='двойню','тройню'
young_gender['крольчонок'],young_gender['крольчата']=1,4
young_gender['детёныш'],young_gender['детёныши']=1,4
-- A raw such as "телёнок яка" already contains the species. Only omit
-- that qualifier if the mother identifies the same species.
local parent_species={
    ['осла']='осёл',['мула']='мул',['лошади']='лошадь',['коровы']='корова',['козы']='коза',
    ['морской свинки']='морская свинка',['буйвола']='буйволица',['северного оленя']='важенка',
    ['яка']='самка яка',['ламы']='лама',['альпаки']='альпака',
}
function G.juvenile_gender(label)
    if young_gender[label] then return young_gender[label] end
    local noun,species=label:match('^([^ ]+) (.+)$')
    if parent_species[species] then return young_gender[noun] end
end
local function newborn(raw,parent)
    local key=G.lower(raw):gsub('^an? ','')
    if young[key] then return young[key] end
    local label=G.thing(key)
    if not label or not G.cases[label] then return end
    local noun,species=label:match('^([^ ]+) (.+)$')
    local mother=parent_species[species]
    if not (mother and (young[noun] or noun=='детёныш' or noun=='детёныши'))
        and label~='крольчонок' and label~='крольчата' then return end
    local acc=G.inflect(label,4)
    if acc==label then return end
    if mother and parent:find(mother,1,true) then return acc:match('^[^ ]+') end
    return acc
end
local chicks,eggs={},{}
for _,row in ipairs({
    {'цыплята','цыплёнок','курицы'},{'гусята','гусёнок','гуся'},{'утята','утёнок','утки'},
    {'индюшата','индюшонок','индейки'},{'цесарята','цесарёнок','цесарки'},
    {'павлинята','павлинёнок','павлина'},
}) do
    chicks[row[1]]=row[2]
    young_gender[row[1]],young_gender[row[2]]=4,1
    eggs['яйца '..row[3]]=row[1]
end
local function hatchlings(raw,ending)
    local name=G.lower(raw):gsub('^the ','')
    local n,bird=name:match('^(%d+) (.+)$')
    local kind=G.thing(bird or name)
    if eggs[kind] and not n then return 'Из яиц вылупились '..eggs[kind]..ending end
    local one=chicks[kind]
    if not one then return end
    if not n then return 'Вылупились '..kind..ending end
    local form=G.fort_count_form(n)
    local verb=({'Вылупился ','Вылупились ','Вылупилось '})[form]
    return verb..n..' '..(form==1 and one or G.inflect(form==2 and one or kind,2))..ending
end
-- Same sixteen grades as the skills panel. Only pair a grade with a
-- recognised occupation. "Master Thief" is a profession in its own right.
local grades={
    dabbling='начинающий',novice='неопытный',adequate='сносный',competent='толковый',
    skilled='умелый',proficient='знающий',talented='талантливый',adept='искусный',
    expert='опытный',professional='бывалый',accomplished='маститый',great='великолепный',
    master='мастер',['high master']='высший мастер',['grand master']='великий мастер',
    legendary='легендарный',
}
local translated_grades,office_aliases={},{}
for _,grade in pairs(grades) do translated_grades[grade]=grade end
for raw,office in pairs(G.d.office) do
    local name=G.lower(raw)
    if name~=raw then office_aliases[name]=office end
end
local common_gender={['владыка']=true,['воевода']=true,['глава']=true,['судья']=true,
    ['старейшина']=true,['староста']=true,['пьяница']=true}
local function rank_gender(name,role)
    local head=role:match('^[^ ]+')
    if name=='doyenne' then return 2 end
    if head:find('[ая]$') and not common_gender[head] then return 2 end
    if head:find('[ое]е$') or head=='охотничье' then return 3 end
    return 1
end
local function graded_role(key)
    if G.d.profession[key] or G.d.office[key] then return end
    for pos in key:gmatch('() ') do
        local lead=key:sub(1,pos-1)
        local grade=grades[lead] or translated_grades[lead]
        if grade then
            local name=key:sub(pos+1)
            if grade=='мастер' and G.d.profession['master '..name] then
                return G.d.profession['master '..name]
            end
            local role=G.d.profession[name] or G.d.office[name] or office_aliases[name]
                or (G.report_role and G.report_role(name))
            if not role then return end
            if grade:find('мастер$') then
                if role:find('^мастер[ %-]') then return (role:gsub('^мастер',grade)) end
                return grade..'-'..role
            end
            return G.agree(grade,rank_gender(name,role))..' '..role
        end
    end
end
function G.resident_term(key)
    if residents[key] then return residents[key] end
    if office_aliases[key] then return office_aliases[key] end
    local stray=key:match('^stray (.+)$')
    if stray and young[stray] and residents[stray] then
        return residents[stray]..' без хозяина'
    end
    return graded_role(key)
end
-- Visitors are also printed as "The <office> <personal name>". Do not
-- pass the name through material inflection, or consume an unknown title.
function G.named_official(src)
    local raw,name=src:match('^([A-Za-z][A-Za-z %-]+) ([А-ЯЁ].*)$')
    if not raw then return end
    for word in name:gmatch('[^ ]+') do
        if not word:match('^[А-ЯЁ][а-нр-яёоп%-]+$') then return end
    end
    local key=G.lower(raw):gsub('^the ',''):gsub('^an? ','')
    local role=G.resident_term(key) or G.d.office[key] or G.d.profession[key]
    if role then return role..' '..name end
end

local collective={}
for word in ('дварфы|люди|гоблины|эльфы|строители|рабочие|механики|плотники|жители|каменщики|шахтёры|ремесленники|поселенцы|они'):gmatch('[^|]+') do
    collective[word]=true
end
local function suspension(s)
    local who,action,tail=s:match('^(.+) suspended (.-) of (.+)$')
    local source,target,building,base
    if action=='the construction' then
        building,base=building_parts(tail)
        target=building or G.thing(tail)
    else
        who,source,tail=s:match('^(.+) suspended a linkage from (.-) to (.+)$')
        if not who then return end
        local first,last=structure(source),structure(tail)
        building=first and last
        source=first or G.thing(source)
        target=last or G.thing(tail)
    end
    who=who:gsub(' have$',''):gsub(' has$','')
    local actor=G.conversation_descriptor and G.conversation_descriptor(who,1) or G.report_actor(who)
    local verb=collective[G.lower(actor)] and ' приостанавливают ' or ' приостанавливает '
    local prefix=G.cap(actor)..verb
    if source and building then
        local gen,dat=G.inflect(source,2),G.inflect(target,3)
        if gen~=source and dat~=target then return prefix..'подключение '..gen..' к '..dat..'.' end
    end
    if source then return prefix..'соединение объектов «'..source..'» и «'..target..'».' end
    if building then
        local gen=G.inflect(target,2)
        local act=G.d.fort_work and G.d.fort_work[base] or 'строительство'
        if gen~=target then return prefix..act..' '..gen..'.' end
    end
    return prefix..'строительство объекта «'..target..'».'
end
local function completion(raw)
    local name,amount=raw:match('^(.-) %((%d+)%)$')
    name=name or raw
    name=name:gsub('^[Ww]ork [Oo]rder:? ',''):gsub('^Рабочий заказ:? ','')
    local job=G.report_job(name)
    if job then
        return 'Выполнен заказ '..G.quoted_job(job)..(amount and ' ('..amount..')' or '')..'.'
    end
end
-- The origin is a proper name. Passing it through the item parser can
-- remove an initial "The". Some old messages already supply the genitive.
local function origin(place)
    if place:find('^«.+»$') then return place end
    if place:find('[a-zA-Z]') then return '«'..place..'»' end
    if place:find('^[^ ]+[ыи]х ') or place:find('^[^ ]+[ое]го ') then return place end
    local gen=G.inflect(place,2)
    if place:find('%-[А-ЯЁ]') or (gen==place and (place:find('^[А-ЯЁ][а-нр-яёоп]+$')
        or place:find('^[^ ]+[ая]я [А-ЯЁа-нр-яёоп]') or place:find('^[^ ]+[ыио]й [А-ЯЁа-нр-яёоп]')
        or place:find(' и ',1,true))) then
        local inflected=G.gen(place)
        if not place:find('%-[А-ЯЁ]') or G.lower(gen)==G.lower(inflected) then return inflected end
    end
    return gen
end
local winter_supply='Although it is a grim reminder of the winter hardships to come, the supply caravan from '
local departures={
    {'^The merchants from (.+) will be leaving soon$','Торговцы из ',' скоро отправятся в путь.'},
    {'^The merchants from (.+) have embarked on their journey$','Торговцы из ',' отправились в обратный путь.'},
    {'^The annual tribute from (.+) has arrived$','Прибыла ежегодная дань из ','.'},
    {'^The annual tribute from (.+) is a welcome sight$','Как приятно видеть ежегодную дань из ','!'},
    {'^'..winter_supply..'(.+) is a welcome sight$',
        'Караван с припасами из ',' радует глаз, хоть и напоминает о тяготах грядущей зимы.'},
}
local function absent_delegation(text,ending)
    local raw=text:match('^No (.+)$') or text:match('^Нет (.+)$')
    if not raw then return end
    local group,place=raw:match('^(.+) from (.+)%? How curious%.%.$')
    if not group then group,place=raw:match('^(.+) from (.+)%? Интересно%.%.$') end
    local curious=group and ending=='.'
    if not group then group,place=raw:match('^(.+) from (.+) has come$') end
    if not group or not (group:find(' diplomat$') or group:find(' caravan$')) then return end
    local title=residents[G.lower(group)]
    if title then
        return G.cap(title)..' из '..origin(place)..' так и не прибыл'..(curious and '? Как странно...' or ending)
    end
end
local function caravan(text,ending)
    if text:find('^No ') or text:find('^Нет ') then return absent_delegation(text,ending) end
    if text:find(' is a welcome sight$') then
        text=text:gsub('^Ежегодная дань из ','The annual tribute from ')
    end
    local envoy,home=text:match('^(.+ diplomat) from (.+) has come$')
    if not envoy then envoy,home=text:match('^(.+ diplomat) from (.+) has arrived$') end
    if envoy then
        local title=residents[G.lower(envoy):gsub('^the ',''):gsub('^an? ','')]
        if title then return 'Из '..origin(home)..' прибывает '..title..ending end
        return
    end
    local party,place=text:match('^(.+ caravan) from (.+) has arrived$')
    if party then
        local title=G.report_actor(party)
        if not title:find('[a-zA-Z]') then
            return G.cap(title)..' из '..origin(place)..' прибыл в крепость'..ending
        end
    elseif ending=='.' or text:find(' is a welcome sight$') then
        for _,rule in ipairs(departures) do
            local source=text:match(rule[1])
            if source then return rule[2]..origin(source)..rule[3] end
        end
        party,place=text:match('^(.+ caravan) from (.+) is a welcome sight$')
        if party then
            local title=residents[G.lower(party):gsub('^the ',''):gsub('^an? ','')]
            if title then return 'Как приятно видеть '..title..' из '..origin(place)..'!' end
        end
    end
end
local inspect='Their eyes are alight with the anticipation of inspecting the splendid products of your industrious '
local trade_notes={
    [inspect..'craftsmen.']='Глаза торговцев горят. Им не терпится взглянуть на лучшие изделия ваших мастеров.',
    ['Trade relations remain strengthened by recent negotiations.']=
        'Недавние переговоры по-прежнему идут на пользу торговле.',
    ['overall trade sentiments are cautious.']='Общее отношение к торговле настороженное.',
    ['overall trade sentiments are lukewarm.']='Общее отношение к торговле нейтральное.',
    ['overall trade sentiments are good.']='Торговцы настроены благожелательно.',
    ['overall trade sentiments are very good.']='Торговцы очень довольны.',
    ['overall trade sentiments are tenuous at best.']='Торговцы едва готовы иметь с нами дело.',
    ['overall trade sentiments are terrible.']='Торговцы крайне недовольны.',
    ['overall trade sentiments are great.']='Торговцы в восторге.',
    ['overall trade sentiments are fantastic.']='Торговцы в полном восторге!',
    ['Your status as a major land has attracted much more trade than usual.']=
        'Слава крупного владения привлекла к вам гораздо больше торговцев, чем обычно.',
    ['The presence of your ruler has attracted great riches.']=
        'Присутствие правителя привлекло в ваши края несметные богатства.',
    ['Your status as a minor land has attracted a bit more trade than usual.']=
        'С тех пор как вы стали малым владением, торговцев стало чуть больше.',
    ['Your status as a middling land has attracted more trade than usual.']=
        'С тех пор как вы стали средним владением, торговцев стало больше обычного.',
}
trade_notes[inspect..'ремесленников.']=trade_notes[inspect..'craftsmen.']
local function trade_note(s)
    if trade_notes[s] then return trade_notes[s] end
    local rest=s:match('^However, (overall trade sentiments .+)$') or s:match('^Однако (overall trade sentiments .+)$')
    if trade_notes[rest] then return 'Однако '..G.uncap(trade_notes[rest]) end
end
-- DF can join the arrival, the merchants' greeting and several economic
-- notices in one log entry. Never drop a tail we don't recognise.
local function trade_news(s)
    local lead,stop,tail=s:match('^(.+ is a welcome sight)([.!]) (.+)$')
    if not lead then lead,stop,tail=s:match('^(.+ has arrived)([.!]) (.+)$') end
    if not lead then return end
    local first=caravan(lead,stop)
    if not first then return end
    local parts={first}
    while tail do
        local line,more=tail:match('^(.-[.!?]) (.+)$')
        line=line or tail
        local note=trade_note(line) or (not line:find('[a-zA-Z]') and line)
        if not note and line:find('^What these merchants offer ') then note=G.quotes[line] end
        if not note then return end
        parts[#parts+1]=note
        tail=more
    end
    return table.concat(parts,' ')
end
-- "Head" can be an anatomy label. Only use the office sense in a title
-- after a character name or in the explicit position slot of a report.
function G.position_title(raw)
    local key=G.lower(raw)
    if key=='head' or key=='guard' or key=='adventurer' or key=='dead master'
        or key:find('^head ') or key:find('^high ') or key:find('^lord ') then
        return G.d.office[key]
    end
end
-- The local MAYOR can be a староста even when the generic town title is мэр.
-- Leave names in the nominative. Decline only a recognised position.
local ranks={baron=true,baroness=true,count=true,countess=true,duke=true,duchess=true,king=true,queen=true}
local function appointment(text,ending)
    local who,action,post=text:match('^(.+) has (.-) the position of ([a-zA-Z -]+)$')
    local key=post and G.lower(post)
    local verb=action=='been elected to' and ' побеждает на выборах '
        or action=='been appointed to' and ' вступает в должность '
        or action=='claimed' and ranks[key] and ' получает титул '
    if verb and G.d.office[key] then
        local label=G.report_occupation(key)
        local gen=G.inflect(label,2)
        local actor=G.report_actor(who)
        if gen~=label and not actor:find('[a-zA-Z]') and not gen:find('[a-zA-Z]') then
            return G.cap(actor)..verb..gen..ending
        end
    end
    local prefix,title=text:match('^(.+ position of )([a-zA-Z -]+)$')
    if not prefix then prefix,title=text:match('^(.+ has been elected )([a-zA-Z -]+)$') end
    local label=title and G.position_title(title)
    if label and not label:find('[a-zA-Z]') then
        -- The Cyrillic slot cannot match again. Reuse the report grammar
        -- for the prefix, including inheritance and rival negotiations.
        return G.translate_report(prefix..label..ending)
    end
end
-- The generic report slot also parses materials and strips "The".
-- A guild or congregation name is already complete and may be quoted.
local function community_name(name)
    return G.quoted_job(name:match('^«([^«»]+)»$') or name:match('^"([^"]+)"$') or name)
end
local communities={temple='храма для ',guildhall='зала гильдии '}
local agreements={satisfied=' выполнено.',abandoned=' расторгнуто.'}
local applications={residency='праве на проживание',citizenship='гражданстве'}
local function petition(text)
    local subject,applicant=text:match('^The ([a-z]+) petition of (.+) has been ignored$')
    if applications[subject] then
        local name,job=applicant:match('^(.+), ([^,]+)$')
        local who=G.named_official(applicant)
        if job then
            local title=G.report_occupation(job)
            if not title:find('[a-zA-Z]') then who=name..', '..G.uncap(title) end
        end
        if who then return 'Прошение о '..applications[subject]..' осталось без ответа. Заявитель — '..who..'.' end
    end
    local kind,name,verb=text:match('^The ([a-z]+) agreement with (.+) has been ([a-z]+)$')
    if communities[kind] and agreements[verb] then
        return 'Соглашение о строительстве '..communities[kind]..community_name(name)..agreements[verb]
    end
    kind,name=text:match('^The ([a-z]+) petition by (.+) has been ignored$')
    if kind=='guildhall' then
        return 'Прошение гильдии '..community_name(name)..' о собственном зале осталось без ответа.'
    elseif kind=='temple' then
        return 'Прошение общины '..community_name(name)..' о строительстве храма осталось без ответа.'
    end
    kind,name=text:match("^The ([a-z ]+) of (.+) is ready to be recognized %(from the temple's location menu%.%) This will satisfy the agreement$")
    local title=kind=='priesthood' and 'жречество общины ' or kind=='high priest' and 'верховного жреца общины '
    if title then return 'Чтобы выполнить соглашение, признайте '..title..community_name(name)..' в меню храма.' end
end
-- The food alert is assembled after the individual fragments have passed
-- through different translation tables. Require every clause to belong to
-- this notice, and keep an already translated clause unchanged.
local food={
    ['Are your farmplots working?']='Засеяны ли грядки?',
    ['Make sure you are planting edible plants.']='Убедитесь, что дварфы выращивают съедобные растения.',
    ['Do you have any livestock to slaughter?']='Есть ли у вас скот, который можно пустить на мясо?',
}
for _,source in ipairs({
    'Your fortress is out of food!','Take careful stock of your own stores.',
    'Consider placing a farmplot on some underground soil and planting seeds.',
    "Try building a butcher's shop and slaughtering some livestock.",
    'Perhaps you can gather plants, fruit, or go fishing.',
}) do food[source]=G.quotes[source] end
local known_food={
    ['Попробуйте построить бойню и забить часть скота.']=true,
    ['Попробуйте собирать растения и плоды или ловить рыбу.']=true,
}
for _,line in pairs(food) do known_food[line]=true end
local function food_alert(s)
    local parts={}
    while s do
        local line,next_line=s:match('^([^.!?]+[.!?]) (.+)$')
        line=line or s
        local ru=food[line] or (known_food[line] and line)
        if not ru then return end
        parts[#parts+1]=ru
        s=next_line
    end
    return table.concat(parts,' ')
end
local royal_notes={
    {'Everything is properly royal, properly furnished. And yet?',
     'Всё обставлено как подобает королевскому двору. И всё же чего-то не хватает...'},
    {'A true Mountainhome must have a true throne!','Настоящей Горной обители нужен настоящий трон!'},
    {'And a true ruler requires seven symbols, symbols not of this world. Mere steel will not suffice.',
     'Истинному правителю полагаются семь символов власти, и все семь должны быть из иного мира. Обычной сталью тут не обойтись.'},
}
local function issuer(raw)
    if raw=='Your ruler' then return 'ваш правитель',1 end
    local actor=G.report_actor(raw)
    local head=G.lower(actor:match('^[^ ]+'))
    if G.report_role and G.report_role(head) then return actor,rank_gender('',head) end
    local title=raw:match(', ([^,]+)$')
    if title and G.d.office[G.lower(title)] then return actor,rank_gender(G.lower(title),actor) end
    return actor
end
local function expired_mandate(text)
    local single=text:match("^(.+)'s mandate has ended$") or text:match('^(.+)поручение окончено$')
    local who=single or text:match("^(.+)'s mandates have ended$") or text:match('^(.+)поручения закончились$')
    if not who then return end
    local actor,gender=issuer(G.trim(who))
    if not gender then
        return 'Срок действия '..(single and 'указа' or 'указов')..' истёк. Автор — '..actor..'.'
    end
    local head=single and 'Указ, который ' or 'Указы, которые '
    local verb=gender==2 and 'издала ' or 'издал '
    return head..verb..actor..', больше не '..(single and 'действует.' or 'действуют.')
end
local function royal_notice(s)
    local raw,tail=s:match('^([^.!?]+) is satisfied with their position here%.(.*)$')
    if not raw then return end
    local actor,gender=issuer(raw)
    local phrase=' считает своё положение в крепости вполне удовлетворительным.'
    if gender then
        local state=gender==2 and ' довольна' or ' доволен'
        phrase=state..' своим положением в крепости.'
    end
    local parts={G.cap(actor)..phrase}
    while tail~='' do
        local before=tail
        for _,pair in ipairs(royal_notes) do
            for _,word in ipairs(pair) do
                if tail:find(' '..word,1,true)==1 then
                    parts[#parts+1]=pair[2]
                    tail=tail:sub(#word+2)
                    break
                end
            end
            if before~=tail then break end
        end
        if before==tail then return end
    end
    return table.concat(parts,' ')
end
function G.fortress_report(s)
    if s=='A diplomat could not complete a meeting and has left unhappy.' then return G.quotes[s] end
    -- The lead and the greeting are separate dictionary fragments. Only
    -- normalise the supply caravan. Let trade_news keep any later notices.
    if s:find(' радует глаз',1,true) or s:find(' is a welcome sight',1,true) then
        s=s:gsub('^Прибыл осенний караван из ',winter_supply)
            :gsub('^Караван с припасами напоминает о тяготах грядущей зимы, но его прибытие из ',winter_supply)
        if s:find(winter_supply,1,true)==1 then
            s=s:gsub(' радует глаз([.!])',' is a welcome sight%1',1)
        end
    end
    local note=trade_note(s)
    if note then return note end
    if food[s] then return food[s] end
    local first=s:match('^([^.!?]+[.!?]) ')
    if food[first] or known_food[first] then return food_alert(s) end
    if s:find(' is satisfied with their position here.',1,true) then return royal_notice(s) end
    local text,ending=s:match('^(.-)([.!])$')
    if not text then return end
    if ending=='.' and (text:find("'s mandate",1,true) or text:find('поручени',1,true)) then
        local expired=expired_mandate(text)
        if expired then return expired end
    end
    if ending=='.' and (text:find(' petition ',1,true) or text:find(' agreement',1,true)) then
        return petition(text)
    end
    if text:find(' guild, has been established$',1) then
        local name,trade=text:match('^(.+), an? (.+) guild, has been established$')
        local members=trade and G.guild_members(trade)
        if members then return 'Основана гильдия '..members..' '..community_name(name)..ending end
    end
    if text:find(' suspended ',1,true) then return suspension(text) end
    if text:find(' position of ',1,true) or text:find(' has been elected ',1,true) then
        return appointment(text,ending)
    end
    local raw=text:match('^(.+) has been completed$') or text:match('^(.+%)) было завершено$')
    if raw then return completion(raw) end
    local owner,shop=text:match('^(.+) has claimed (.+)$')
    if owner then
        local site=structure(shop)
        if site then return G.cap(G.report_actor(owner))..' занимает '..G.inflect(site,4)..ending end
    end
    local hatch=text:match('^(.+) have hatched$')
    if hatch then return hatchlings(hatch,ending) end
    local pet,possessive=text:match('^(.+) has forgotten ([a-z]+) training$')
    if possessive=='its' or possessive=='his' or possessive=='her' then
        local label,gender=G.report_animal(pet)
        if label then
            local female=possessive=='her' or possessive=='its' and gender==2
            return G.cap(label)..' забывает всё, чему '..(female and 'её' or 'его')..' учили'..ending
        end
    end
    local wild=text:match('^(.+) has reverted to a wild state$')
    if wild then
        local label=G.report_animal(wild)
        if label then return G.cap(label)..' снова дичает'..ending end
    end
    local animal,adult=text:match('^(.+%)) has grown to become (.+)$')
    if animal then
        local juvenile=G.report_actor(animal)
        local grown=G.report_actor(adult:gsub('^an? ',''))
        if juvenile:find('^ручн') and not grown:find('[a-zA-Z]') then
            return G.cap(juvenile)..' вырастает. Теперь это '..grown..ending
        end
    end
    local mother,child=text:match('^(.+) has given birth to (.+)$')
    if mother then
        local parent=G.report_actor(mother)
        local acc=newborn(child,parent)
        if acc then
            parent=parent:gsub('^ручной осёл','ручная ослица'):gsub('^осёл$','ослица')
            return G.cap(parent)..' рожает '..acc..ending
        end
    end
    if text:find(' from ',1,true) or text:find(' is a welcome sight',1,true) then
        return caravan(text,ending) or trade_news(s)
    end
end
end
