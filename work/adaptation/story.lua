-- Events in adventure mode are selected by numeric game IDs. Adapt only
-- their titles and the strings used by the on-screen search field.
return function(G)
local extra_offices={
    ['master']='мастер',['queen']='королева',['king']='король',['count']='граф',['countess']='графиня',
    ['duke']='герцог',['duchess']='герцогиня',['lord']='лорд',['lady']='госпожа',['law-giver']='законодатель',
    ['priest']='жрец',['high priest']='верховный жрец',['administrator']='управитель',
    ['princess']='принцесса',['prince']='принц',['leader']='предводитель',['chief']='вождь',
    ['druid']='друид',['manager']='управляющий',['broker']='посредник',['bookkeeper']='счетовод',
    ['baron']='барон',['baroness']='баронесса',['mayor']='староста',['general']='полководец',
    ['master of beasts']='повелитель зверей',['head advisor']='старший советник',['high advisor']='главный советник',
}
local function bare(s)
    return (G.trim(s):gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''):gsub('^zombie ','зомби, '):gsub('^undead ','нежить, '))
end
local function office(s)
    s=bare(s)
    return G.d.office[s] or extra_offices[s] or G.d.job[s] or G.uncap(s)
end
local function quote(s)
    return '«'..bare(s)..'»'
end
local function country(s)
    if s=='several groups' then return 'несколько сообществ' end
    return bare(s:gsub('an unknown creature$', '')):gsub(' and the ',' и '):gsub(' and ',' и ')
end
local function loc(s)
    if not s then return '' end
    s=bare(s)
    if s=='wilds' then return 'в диких землях' end
    if s=='underworld' then return 'в подземном мире' end
    local site,region=s:match('^(.-) in (.+)$')
    if site then return 'в '..quote(site)..' ('..bare(region)..')' end
    return 'в краю «'..s..'»'
end
local function from(s)
    local name,town=s:match('^(.-) in (.+)$')
    if name then return 'у '..G.gen(bare(name))..' '..loc(town) end
    local site=bare(s)
    local gen=G.gen(site)
    -- Generated sites include entire clauses («Судно Глушит»),
    -- unattached adjectives and compounds without a known genitive.
    if gen==site or site:match('^[^ ]+ый$') or (gen..' '):find(' [^ ]+[еиё]т ') then
        return 'из поселения '..quote(site)
    end
    return 'из '..gen
end
local function rampage(raw,thief)
    local s=bare(raw)
    local order,enemy=s:match('^(.-)Rampage of the (.+)$')
    if enemy then
        local title=G.cap(order..'набег')
        if bare(enemy)~=bare(thief) then title=title..'. Нападает '..bare(enemy) end
        return title
    end
    local animal=s:match('^(.+) Rampage$')
    if not animal then return s=='Rampage' and 'Набег' or s end
    order=''
    if not G.cases[G.lower(animal)] then
        local ordinal,kind=animal:match('^([^ ]+[ыои]й )(.+)$')
        if ordinal and G.cases[G.lower(kind)] then order,animal=ordinal,kind end
    end
    local species=G.lower(animal)
    if G.cases[species] then return G.cap(order..'набег '..G.gen(species)) end
    return G.cap(order..'набег '..quote(animal))
end
local function namepart(s)
    local species,name
    for i=1,#s do
        if s:sub(i,i)==' ' then
            local u=s:sub(i+1,i+1)
            if G.uncap(u)~=u then
                species,name=s:sub(1,i-1),s:sub(i+1)
                break
            end
        end
    end
    return species,name
end
local function person(s,short)
    s=bare(s)
    -- Keep native roster labels verbatim in indexed titles. A mixed
    -- label needs translation before it can enter the search index.
    if G.road_speaker and s:find(' necromancer ',1,true) then
        s=G.road_speaker(s) or s
    end
    if short then
        local species,name=namepart(s)
        if species and G.cap(s)~=s and name then s=name end
        s=s:gsub(' — .+$','')
    end
    return s
end
local function actor(x,short) return G.cap(person(x,short)) end
local function obj(x,short)
    local s=person(x,short)
    local species,name=namepart(s)
    if species and G.cap(species)~=species then
        local origin=species:match('^([^ ]+)[ %-]некромант$')
        if origin and G.cases[origin] then return G.inflect(origin,4)..'-некроманта по имени '..name end
        local v=G.inflect(species,4)
        if v==species and not G.cases[species] then v=G.gen(species) end
        return v..' по имени '..name
    end
    if G.cases[s] then return G.inflect(s,4) end
    local first,last=s:match('^([^ ]+) ([^ ]+)$')
    if first and last and (last:match('ов$') or last:match('ев$') or last:match('ин$')) then
        if first:match('а$') then first=first:sub(1,-2)..'у'
        elseif first:match('я$') then first=first:sub(1,-2)..'ю'
        elseif ('бвгджзклмнпрстфхцчшщ'):find(first:sub(-1),1,true) then first=first..'а' end
        return first..' '..last..'а'
    end
    if first and last and (last:match('ова$') or last:match('ева$') or last:match('ина$')) then
        if first:match('а$') then first=first:sub(1,-2)..'у' elseif first:match('я$') then first=first:sub(1,-2)..'ю' end
        return first..' '..last:sub(1,-2)..'у'
    end
    return quote(s)
end
-- Permit Latin words only in identified name slots. An untranslated
-- fragment of a template must still fall back to the original event.
local function named(s)
    if not s:find('[A-Za-z]') then return true end
    s=bare(s)
    if s:match('^«[^«»]+»$') or s:match('^"[^"]+"$') then return true end
    if s:find('^[a-z]') or s:find(' [a-z]+$') then return false end
    for word in s:gmatch('[^ ]+') do
        if word:find('[A-Za-z]') and not word:match("^[A-Z][A-Za-z'%-]*$")
            and word~='of' and word~='and' and word~='the' then return false end
    end
    return true
end
function G.work_title(s)
    s=bare(s)
    if s=='' or not named(s) then return end
    return '«'..(s:match('^«(.+)»$') or s:match('^"(.+)"$') or s)..'»'
end
local competitions={
    ceremony='Церемония',procession='Шествие',dance='Танец',concert='Концерт',performance='Выступление',
    ['foot race']='Состязание в беге',['flying race']='Состязание в полёте',
    ['story recital']='Вечер сказаний',['poetry recital']='Чтение стихов',
    ['wrestling competition']='Состязание по борьбе',['dance competition']='Состязание по танцам',
    ['music competition']='Состязание музыкантов',['poetry competition']='Состязание поэтов',
    ['gladiatory competition']='Гладиаторские бои',['musical performance']='Музыкальное выступление',
}
local function competition(s)
    if competitions[s] then return competitions[s] end
    local work=s:match('^performance of (.+)$') or s:match('^recital of (.+)$')
    if work then
        local title=G.work_title(work)
        if title then return (s:find('^recital') and 'Чтение ' or 'Исполнение ')..title,true end
        return
    end
    local a=s:match('^(.+) throwing competition$')
    if a then
        local pl={['короткий меч']='коротких мечей',['боевой топор']='боевых топоров',
            ['копьё']='копий',['нож']='ножей',['кинжал']='кинжалов',['диск']='дисков',
            ['молот']='молотов',['камень']='камней',['боевой молот']='боевых молотов'}
        return 'Состязание в метании '..(pl[a] or G.gen(a))
    end
    return G.cap(s)
end
local function item(s)
    s=bare(s):gsub('^crystal glass ','хрусталь '):gsub('^green glass ','зелёное стекло '):gsub('^clear glass ','прозрачное стекло ')
    local fish,mark=s:match('^сырой (.-)(, [\11\12])$')
    local gender=fish and G.gear_gender and G.gear_gender[fish]
    if gender then return G.agree('сырой',gender)..' '..fish..mark end
    if G.gem_name and (s:find('^large ') or s:find('^крупный ')) then
        local gem=G.gem_name(s,'GEM')
        if gem then return gem end
    end
    s=s:gsub('^large ','крупный '):gsub('^small ','мелкий '):gsub('^coral (.+)$','%1 из коралла')
    local thing=s:match('^(.-) egg$')
    if thing then return 'яйцо '..G.gen(thing) end
    thing=s:match('^крупный (.-) gem$')
    if thing then return 'крупный самоцвет из '..G.gen(thing) end
    s=s:gsub('^крупный (.-)соль$','крупная %1соль')
    s=s:gsub('^крупный (.-)ая ([^ ]+)$','крупная %1ая %2')
    local style,rest=s:match('^(приготовленный) (.+)$')
    if not style then style,rest=s:match('^(рубленый) (.+)$') end
    local beast,part=(rest or s):match('^(.-) ([^ ]+)$')
    local organ=({['почка']=2,['сердце']=3,['мозг']=1,['лёгкое']=3,['селезёнка']=2,['печень']=2,
        ['желудок']=1,['рубец']=1,['хрящ']=1,['язык']=1,['кишки']=4,['мясо']=3,['жир']=1})[part]
    if organ then return (style and G.agree(style,organ)..' ' or '')..part..' '..G.gen(beast) end
    local commodity={crafts='поделки',beds='кровати',weapons='оружие',shields='щиты',clothes='одежда',
        amulets='амулеты',toys='игрушки',goods='изделия',goblets='кубки',rings='кольца',
        tables='столы',chairs='стулья',boxes='ящики',bags='мешки',barrels='бочки',cabinets='шкафы'}
    local mat,form=s:match('^(.-) ([a-z]+)$')
    if mat and commodity[form] then
        return G.material_name(mat,commodity[form],form=='weapons' and 3 or form=='clothes' and 2 or 4)
    end
    if G.item_name then
        -- Resolve the whole item (including shells) before the short
        -- caption puts its head noun in the accusative.
        local val=G.item_name(s)
        if val then return val end
    end
    return (s:gsub('^хрусталь (.+)$','%1 из хрусталя'):gsub('^зелёное стекло (.+)$','%1 из зелёного стекла'):gsub('^прозрачное стекло (.+)$','%1 из прозрачного стекла'))
end
-- Some archived menus contain a Russian season between English "in the"
-- and "of". Only interpret a complete date at the end of the event.
local dates={}
local seasons={spring='весна',summer='лето',autumn='осень',winter='зима'}
for season,gen in pairs({spring='весны',summer='лета',autumn='осени',winter='зимы'}) do
    local name=seasons[season]
    dates[season]={name,name}
    for key,phase in pairs({early='начало',mid='середина',late='конец'}) do
        local label=phase..' '..gen
        local date={label,name}
        dates[label],dates[key..' '..season]=date,date
        if key=='mid' then dates['mid'..season]=date end
    end
end
local function date_part(s)
    local b,d,y=s:match('^(.+) in the ([^ ]+ ?[^ ]*) of (%d+)$')
    local date=dates[d]
    if date then return b,date[1]..' '..y..' года',y,date end
    b,y=s:match('^(.-) in (%d+)$')
    if b then return b,y..' г.',y end
    b,d=s:match('^(.-) in (a time before time)$')
    if b then return b,'в незапамятные времена','' end
    return s,'',''
end
local function artifact(s)
    s=s:gsub('Те Сеттлемент','Поселение'):gsub('Те Фортресс','Крепость'):gsub('Фортресс','Крепость')
    return G.booktitle(s)
end
local function named_office(tail,short)
    local r,q=tail:match('^(.*) of (.-)$')
    local speaker=G.road_speaker and G.road_speaker(r or tail)
    local title=speaker and speaker:match('^носитель титула («[^«»]+»)$')
    if title then return short and title or speaker,q and bare(q) end
    if r then return office(r),bare(q) end
    return office(tail)
end
local function attributed(a,holder,b,short)
    if short then return a..' '..loc(b) end
    return a..' '..loc(b)..'. Устроители — '..bare(holder)
end
local events
-- Only count complete lists with one article per person. Do not
-- infer a count from commas inside a name or an incomplete phrase.
local function people_count(list)
    if list:sub(1,4)~='the ' then return end
    local cleaned=list:gsub(', and the ',' and the ')
    local _,last=cleaned:gsub(' and the ','')
    if last~=1 then return end
    local _,more=cleaned:gsub(', the ','')
    local rest=cleaned:gsub(' and the ',''):gsub(', the ','')
    if rest:find(',',1,true) or rest:find(' and ',1,true) or rest:find(' the ',1,true) then return end
    return more+2
end
local function bodies(n)
    local end2=n%100
    if end2<11 or end2>14 then
        if n%10==1 then return n..' тело' end
        if n%10>=2 and n%10<=4 then return n..' тела' end
    end
    return n..' тел'
end
-- DF supplies a plural species even after a number ending in one.
-- After «против» both the singular and the plural take the genitive.
local singles={['гоблины']='гоблин',['дварфы']='дварф',['эльфы']='эльф',
    ['люди']='человек',['кобольды']='кобольд'}
local function opponents(amount,group)
    local one=amount=='a single' or amount=='один' or amount=='одна' or amount=='одно'
    local n=one and 1 or tonumber(G.d.num[amount] or amount)
    if n==1 then
        if G.road_speaker and group:find('^[a-z]') then group=G.road_speaker(group) or group end
        group=singles[group] or group
        local forms=G.cases[group]
        if not forms or not forms[2] or forms[3] and forms[3]:find('[ая]м$') then return end
        return (forms[2]:find('[ыи]$') and 'одной ' or 'одного ')..forms[2]
    end
    if not n or n<1 or not G.cases[group] then return end
    if n%10==1 and n%100~=11 then
        group=singles[group]
        if not group then return end
    end
    return n..' '..G.inflect(group,2)
end
local crime_names={
    treason='измену',murder='убийство',theft='кражу',embezzlement='растрату',
    kidnapping='похищение',bribery='взяточничество',
    ['измена']='измену',['убийство']='убийство',['кража']='кражу',['растрата']='растрату',
    ['похищение']='похищение',['взяточничество']='взяточничество',
}
local function false_evidence(s,short)
    local case=s:match('^wrongful conviction of (.+)$') or s:match('^[Нн]есправедливое осуждение (.+)$')
    if not case then return end
    local accused,charge,rest=case:match('^(.-) for (.-) by (.+)$')
    if not crime_names[charge] then return end
    local court,account=rest:match('^(.-) after (.+)$')
    if not court then court,account=rest:match('^(.-) после (.+)$') end
    if not court then return end
    local deed,instigator=account:match('^(.-) at the behest of (.+)$')
    if not deed then deed,instigator=account:match('^(.-) по велению (.+)$') end
    local deception=(deed or account):match('^(.+) with fabricated evidence$')
        or (deed or account):match('^(.+) сфабрикованными доказательствами$')
    if not deception then return end
    local agent,dupe=deception:match('^(.-) fooled (.+)$')
    if not agent then agent,dupe=deception:match('^(.-) одурачил (.+)$') end
    if not agent or not named(court) or not named(agent) or not named(dupe)
        or (instigator and not named(instigator)) then return end
    local crime=crime_names[charge]
    if short then return 'Несправедливый приговор за '..crime..'. '..actor(accused,true) end
    local function participant(raw)
        return (person(raw,false):gsub('^([^ ]+) некромант ','%1-некромант '))
    end
    local sentence='Сообщество '..quote(court)..' несправедливо осуждает за '..crime..' '..obj(accused,false)
        ..'. '..G.cap(participant(agent))..' предъявляет подложные улики и вводит в заблуждение '..obj(dupe,false)
    if instigator then sentence=sentence..'. К обману подстрекает '..participant(instigator) end
    return sentence
end
local trade_type={['favorable ']='Выгодная сделка',['unfavorable ']='Убыточная сделка',
    ['disastrous ']='Разорительная сделка',['extremely favorable ']='Редкая удача в торговле'}
local function topic(s,short)
    local a,b,c,d,e,f
    local function who(x)return person(x,short)end
    local function lead(x)return actor(x,short)end
    local function target(x)return obj(x,short)end
    a,b,c,d,e=s:match('^(.-)trading of (.-) from (.-) to (.-) by (.+)$')
    if a then
        local how=trade_type[a] or 'Торговля'
        if short then return how..'. '..lead(e)..', '..item(b)..' ('..bare(c)..' — '..bare(d)..')' end
        return how..'. '..lead(e)..' везёт товар «'..item(b)..'» из '..quote(c)..' в '..quote(d)
    end
    a,b=s:match('^studies of (.-) in (.-) in order to pursue scholarship$')
    if a then return lead(a)..' посвящает себя науке '..loc(b) end
    a,b=s:match('^authoring of by (.-) in (.+)$')
    if a then return lead(a)..' пишет безымянное произведение '..loc(b) end
    a,b,c=s:match('^naming of (.-) in (.-) by (.+)$')
    if a then return lead(c)..' даёт имя '..quote(a)..' '..loc(b) end
    a,b,c=s:match('^reunion of (.-) with (.-) in (.+)$')
    if a then
        if not people_count(b) then return lead(a)..' и '..who(b)..' снова встречаются '..loc(c) end
        -- Only a list of separate named characters can use this form.
        -- A quoted title may itself contain the words "and the".
        if b:find('[«»"]') then return end
        local cast={lead(a)}
        local others=b:gsub(',? and the ',', the ')
        for _,entry in ipairs(G.words(others,', the ')) do
            local kind,name=namepart(bare(entry))
            if not name or G.cap(kind)==kind or kind:find('[A-Za-z]') then return end
            cast[#cast+1]=who(entry)
        end
        local heading=short and 'Воссоединение' or 'Воссоединение '..loc(c)
        return heading..'. '..G.list(cast)
    end
    a,b,c=s:match('^(.-) mood of (.-) in (.+)$')
    if a then
        local mood=({fey='Таинственное вдохновение',secretive='Скрытность',possessed='Одержимость',
            fell='Зловещее вдохновение',macabre='Мрачное вдохновение',strange='Странное настроение'})[a]
        if mood then return mood..'. '..lead(b)..' '..loc(c) end
    end
    a,b=s:match('^rampage of (.-) after failing to create an artifact in (.+)$')
    if a then return lead(a)..' впадает в буйство после неудачи с артефактом '..loc(b) end
    a,b,c=s:match('^(.-) of (.-) after failing to create an artifact in (.+)$')
    if a then
        local how=({insanity='теряет рассудок',melancholy='впадает в тоску',starkmad='сходит с ума'})[a]
        if how then return lead(b)..' '..how..' после неудачи с артефактом '..loc(c) end
    end
    a,b=s:match('^withdrawal from society of (.-) in (.+)$')
    if a then return lead(a)..' сторонится окружающих '..loc(b) end
    a,b=s:match('^possession of (.-) in (.+)$')
    if a then return 'Одержимость. '..lead(a)..' '..loc(b) end
    a,b=s:match('^dark brooding of (.-) in (.+)$')
    if a then return lead(a)..' погружается в мрачные думы '..loc(b) end
    a,b=s:match('^leap of (.-) from a great height in (.+)$')
    if a then return lead(a)..' прыгает с большой высоты '..loc(b) end
    a,b,c,d=s:match('^formation of (.-) by (.-) in (.-) at (.+)$')
    if a then return lead(b)..' основывает объединение '..quote(a)..' в '..quote(c)..' ('..bare(d)..')' end
    a,b,c,d=s:match('^joining of several (.-) from (.-) with (.-) at (.+)$')
    if a then
        local number=({['люди-гракклы']='людей-гракклов',['люди']='людей',['дварфы']='дварфов',['эльфы']='эльфов',['гоблины']='гоблинов'})[a] or G.gen(a)
        if short then return 'Несколько '..number..' вступают в '..quote(c)..' '..loc(d) end
        return 'Несколько '..number..' из '..G.gen(b)..' примыкают к группе '..quote(c)..' '..loc(d)
    end
    a,b,c,d=s:match('^offering of (.-) by (.-) to (.-) of (.+)$')
    if a then
        local offer=lead(b)..' предлагает в дар '..quote(a)..'. Адресат — '..who(c)
        return short and offer or offer..' ('..country(d)..')'
    end
    a,b,c=s:match('^making of (.-) into a symbol of (.-) by (.+)$')
    if a then
        local post,place=bare(b):match('^(.-), (.+)$')
        local holder=office(post or b)
        if place then holder=holder..' ('..country(place)..')' end
        return quote(a)..' становится символом власти. Титул — '..holder..(short and '' or '. Инициатор — '..country(c))
    end
    a,b=s:match('^claiming of (.-) by (.+)$')
    if a then return 'Притязания на '..quote(a)..'. Претендент — '..country(b) end
    a,b,c=s:match('^arrest and interrogation of (.-) by (.-) and (.+)$')
    if a then
        if short then return 'Арест и допрос. '..lead(a)..' ('..country(b)..')' end
        return 'После ареста '..who(c)..' и '..country(b)..' допрашивают '..target(a)
    end
    a,b,c=s:match('^conviction of (.-) for (.-) by (.+)$')
    if a then
        local crime=crime_names[b] or b
        return 'Приговор за '..crime..'. '..lead(a)..' ('..country(c)..')'
    end
    a,b,c=s:match('^bribery of (.-) as (.-) of (.+)$')
    if not a then a,b,c=s:match('^[Дд]ача взятки *(.-) as (.-) of (.+)$') end
    if a then
        local post=office(b)
        if post:find('[A-Za-z]') then return end
        if short then return G.cap(post)..' '..who(a)..' берёт взятки ('..country(c)..')' end
        return lead(a)..' начинает брать взятки на посту '..G.gen(post)..' в сообществе '..quote(c)
    end
    a,b,c=s:match('^creation of (.-) in (.-) by (.+)$')
    if a then return lead(c)..' создаёт '..quote(artifact(a))..' '..loc(b) end
    a,b=s:match('^disappearance of (.-) in (.+)$')
    if a then return 'Пропажа артефакта '..quote(artifact(a))..' '..loc(b) end
    a,b=s:match('^studies of (.-) in (.-) in order to be with the master$')
    if a then return lead(a)..' отправляется учиться у наставника '..loc(b) end
    a,b,c=s:match('^denial of apprenticeship of (.-) under (.-) in (.+)$')
    if a then return lead(b)..(short and ' не берёт в ученики ' or ' отказывается взять в ученики ')..target(a)..' '..loc(c) end
    a,b,c=s:match('^apprenticeship of (.-) under (.-) in (.+)$')
    if not a then a,b=s:match('^apprenticeship of (.+) under (.+)$') end
    if a then return lead(b)..' берёт в ученики '..target(a)..(c and ' '..loc(c) or '') end
    a,b,c=s:match('^entombment of (.-) in (.-) within (.+)$')
    if a then return 'Погребение. '..lead(a)..' обретает покой '..loc(b)..' ('..bare(c)..')' end
    a,b=s:match("^(.-)'s surprising of (.+)$")
    if a then return lead(a)..' застаёт врасплох '..target(b) end
    a,b=s:match("^(.-)'s cornering of (.+)$")
    if not a then a,b=s:match("^(.-)'s окружение (.+)$") end
    if a then return lead(a)..' загоняет в угол '..target(b) end
    a,b,c=s:match('^emergence of (.-) in (.-) from the underworld through the power of (.+)$')
    if a then return lead(c)..' вызывает из преисподней '..quote(a)..' '..loc(b) end
    a,b,c,d=s:match('^(.-) gambling of (.-) in (.-) at (.+)$')
    if a then return (a=='skillful' and 'Удачная игра' or 'Неудачная игра')..'. '..lead(b)..' '..loc(c)..' ('..bare(d)..')' end
    a,b,c=s:match('^Неудачная попытка со стороны (.-) коррумпировать (.-) in (.+)$')
    if a then
        if short then return 'Подкуп сорвался. '..lead(a)..' и '..who(b)..' '..loc(c) end
        return lead(a)..' безуспешно пытается подкупить '..target(b)..' '..loc(c)
    end
    a,b,c=s:match('^Коррумпирование (.-) by (.-) in (.+)$')
    if a then return lead(b)..' подкупает '..target(a)..' '..loc(c) end
    a,b=s:match('^mercenary operation of (.-), based in (.+)$')
    if a then return lead(a)..' становится наёмником. База — '..bare(b) end
    a,b,c=s:match('^working of (.-) at (.-) in (.+)$')
    if a then return lead(a)..(short and ' работает в ' or ' начинает работать в заведении ')..quote(b)..' '..loc(c) end
    a,b,c=s:match('^cease of occupation of (.-) at (.-) in (.+)$')
    if a then return lead(a)..' оставляет работу в заведении '..quote(b)..' '..loc(c) end
    a,b=s:match('^formation of (.-) at (.+)$')
    if a then return 'Возникновение объединения '..quote(a)..' '..loc(b) end
    a,b,c=s:match('^acquisition of (.-) in (.-) by (.+)$')
    if a then return lead(c)..' получает '..quote(a)..' '..loc(b) end
    a,b,c=s:match('^purchase of (.-) in (.-) by (.+)$')
    if a then return lead(c)..' покупает '..G.inflect(bare(a),4)..' '..loc(b) end
    a,b,c=s:match('^relocation of (.-) to (.-) in (.+)$')
    if a then return 'Переезд объединения '..quote(a)..' в '..quote(b)..' '..loc(c) end
    a,b=s:match('^execution of (.-) in (.+)$')
    if a and short then return 'Казнь. '..lead(a)..' '..loc(b) end
    if a then return 'Казнь '..loc(b)..'. Приговор приводят в исполнение. Жертва — '..who(a) end
    a,b,c,d=s:match('^storing of (.-) in (.-) in (.-) by (.+)$')
    if a then return lead(d)..(short and ' хранит ' or ' оставляет на хранение ')..quote(a)..' в '..quote(b)..' ('..bare(c)..')' end
    a,b,c=s:match('^storing of (.-) in (.-) by (.+)$')
    if a then return lead(c)..(short and ' хранит ' or ' оставляет на хранение ')..quote(a)..' '..loc(b) end
    a,b=s:match('^ascendency of the criminal organization (.-) in (.+)$')
    if a then return 'Возвышение преступной группировки '..quote(a)..' '..loc(b) end
    a,b=s:match('^general suspicion of (.-) in (.-) after appearing not to age$')
    if a then return lead(a)..' вызывает подозрения '..loc(b)..', поскольку совсем не стареет' end
    a,b,c,d,e=s:match('^dispute between (.-) of (.-) and (.-) of (.-) over (.+)$')
    if a then
        local reason={['grazing rights']='праве на выпас скота',['water rights']='праве пользоваться водой',['rights-of-way']='праве прохода',
            ['livestock ownership']='принадлежности скота',['fishing rights']='праве на рыбную ловлю',['hunting rights']='праве на охоту',
            ['land rights']='праве на землю',['territory']='границах',['trade rights']='праве на торговлю'}
        return 'Спор о '..(reason[e] or e)..'. '..bare(a)..(short and '' or ' ('..bare(b)..')')..' и '..bare(c)..(short and '' or ' ('..bare(d)..')')
    end
    a,b,c,d=s:match('^moving out of (.-) from (.-) of (.-) in (.+)$')
    if a then return lead(a)..' съезжает из '..quote(b)..' ('..bare(c)..') '..loc(d) end
    a,b,c,d=s:match('^residence of (.-) in (.-) of (.-) in (.+)$')
    if a then return lead(a)..' поселяется в '..quote(b)..' ('..bare(c)..') '..loc(d) end
    a,b,c,d=s:match('^removal of the seat of power of (.-) from (.-) of (.-) in (.+)$')
    if a then return lead(a)..' оставляет резиденцию '..quote(b)..' ('..bare(c)..') '..loc(d) end
    a,b,c=s:match('^Заговор (.-), чтобы (.-) под влиянием (.+)$')
    if a then
        b=b:gsub('^внедриться в (.+)$','внедриться в «%1»')
        return 'Заговор. '..lead(a)..' намеревается '..b..(short and '' or '. Вдохновитель — '..who(c))
    end
    a,b,c,d,e=s:match('^Обещание (.-) to (.-) of (.-) in (.-) под влиянием (.+)$')
    if a then
        if short then return lead(a)..' сулит '..c..'. Адресат — '..who(b) end
        return 'Обещание. '..lead(a)..' сулит '..c..' '..loc(d)..'. Адресат — '..who(b)..', инициатор — '..who(e)
    end
    a,b,c=s:match('^collaborative creation of the position of (.-) by members of (.+)$')
    if a then return 'Члены объединения '..quote(b)..' сообща учреждают должность «'..office(a)..'»' end
    a,b=s:match('^acceptance of (.-) as a member of (.+)$')
    if a then return lead(a)..' вступает в '..quote(b) end
    a,b,c,d,e=s:match('^completion of (.-) connecting (.-) and (.-) by (.-) of (.+)$')
    if a then
        local part,road=a:match('^(.-) as a part of (.+)$')
        if short then return quote(part or a)..' между '..quote(b)..' и '..quote(c) end
        local title=quote(part or a)..' соединяет '..quote(b)..' и '..quote(c)
        if road then title=title..' по дороге '..quote(road) end
        return title..(short and '' or '. Строители — '..bare(d)..' ('..bare(e)..')')
    end
    a,b,c,d=s:match('^replacement of (.-) with (.-) in (.-) by (.+)$')
    if a then
        if short then return 'Замена '..quote(a)..' на '..quote(b)..' '..loc(c) end
        return 'Строители '..quote(d:gsub(' of ',' — '))..' заменяют '..quote(a)..' на '..quote(b)..' '..loc(c)
    end
    a,b,c,d=s:match('^breach of (.-) by (.-) of (.-) at (.+)$')
    if a then return 'Прорыв. '..bare(b)..' ('..bare(c)..') открывает проход в '..quote(a)..' '..loc(d) end
    a,b,c=s:match('^prayer inside of (.-) in (.-) by (.+)$')
    if a then return lead(c)..' молится в святилище '..quote(a)..' '..loc(b) end
    a,b,c,d,e=s:match('^joining of (.-) of (.-) from (.-) with (.-) at (.+)$')
    if a then
        local how=({dozens='Десятки',hundreds='Сотни',thousands='Тысячи',scores='Десятки'})[a] or a
        if short then return how..' '..G.gen(b)..' вступают в '..quote(d)..' '..loc(e) end
        return how..' '..G.gen(b)..' из '..G.gen(c)..' присоединяются к группе '..quote(d)..' '..loc(e)
    end
    a,b,c=s:match('^return of (.-) from the dead as an? (.-) in (.+)$')
    if a then return lead(a)..' восстаёт из мёртвых '..loc(c)..'. Новый облик — '..b end
    a,b=s:match('^flight of (.-) into (.+)$')
    if a then return lead(a)..' спасается бегством '..loc(b) end
    a,b=s:match('^hunting of great beasts of (.-) in (.+)$')
    if a then return lead(a)..' охотится на огромных чудовищ '..loc(b) end
    a,b=s:match('^visit of (.-) to (.+) on a pilgrimage$')
    if a then return lead(a)..' совершает паломничество в '..quote(b) end
    local unjust=false_evidence(s,short)
    if unjust then return unjust end
    a,b,c,d=s:match('^wrongful conviction of (.-) for (.-) by (.-) and the corrupt (.+)$')
    if a then
        local crime=crime_names[b] or b
        if short then return 'Несправедливый приговор за '..crime..'. '..lead(a) end
        return 'Несправедливый приговор. За '..crime..' осуждают '..target(a)..' по вине '..quote(c)..'. В деле замешан '..who(d)
    end
    a,b,c,d=s:match('^(.-) held by (.-) in (.-) as part of (.+)$')
    if a then
        local tale=a:match('^story of (.+)$')
        if tale and short then return 'Сказание о событии «'..events(tale,true):gsub('^%d+ г%. ','')..'»' end
        local title,work
        if tale then title='Сказание «'..events(tale,true)..'»' else title,work=competition(a) end
        if not title then return end
        local names=(work or competitions[a]~=nil) and named(b) and named(c) and named(d)
        if short then return title..' '..loc(c)..' ('..bare(d)..')',names end
        return attributed(title..' на празднике '..quote(d),b,c,false),names
    end
    a,b=s:match('^rise of (.-) as an enemy of (.+)$')
    if a then return lead(a)..' становится врагом '..G.gen(bare(b)) end
    a,b=s:match('^end of the membership of (.+) in (.+)$')
    if a then return lead(a)..' покидает '..quote(b),named(a) and named(b) end
    a,b=s:match('^subduing of (.+) by (.+)$')
    if a then return lead(b)..' одолевает '..obj(a,false),named(a) and named(b) end
    a,b=s:match('^settling of (.-) in (.+)$')
    if a then
        if G.road_speaker and (bare(a):find('^[a-z]') or a:find(' necromancer ',1,true)) then
            a=G.road_speaker(a) or a
        end
        if not named(a) then return end
        return lead(a)..' селится '..loc(b),named(b)
    end
    for _,action in ipairs({{'appointment','Назначение'},{'ascension','Вступление в должность'},{'election','Выборы'},{'selection','Избрание'},{'removal','Снятие с должности'}}) do
        a,b=s:match('^'..action[1]..' of (.-) to the position of (.+)$')
        if not a then a,b=s:match('^'..action[1]..' of (.-) from the position of (.+)$') end
        if a then
            local role,group=named_office(b,short)
            local v=who(a)..' — '..role..(group and ' ('..group..')' or '')
            return action[2]..'. '..G.cap(v)
        end
    end
    a,b,c,d=s:match('^(.-)creation of the position of (.-) by (.-) of (.+)$')
    if a then
        local what=a=='audacious ' and 'смело учреждает' or a=='popularly-supported ' and 'при поддержке народа учреждает' or 'учреждает'
        return lead(c)..' '..what..' должность «'..office(b)..'» ('..bare(d)..')'
    end
    a,b=s:match('^marriage of (.-) and (.+)$')
    if a then return lead(a)..' и '..who(b)..' вступают в брак' end
    a,b=s:match('^divorce of (.-) and (.+)$')
    if a then return lead(a)..' и '..who(b)..' разводятся' end
    a,b,c=s:match('^false friendship of (.-) and (.-) in (.+)$')
    if a then return 'Мнимая дружба. '..lead(a)..' и '..who(b)..' '..loc(c) end
    a,b,c=s:match('^impersonation of (.-) by (.-) before (.+)$')
    if a then return lead(b)..' выдаёт себя за '..target(a)..' ('..bare(c)..')' end
    a,b,c=s:match('^visit of (.-) to (.-) to (.+)$')
    if a then
        local purpose={['gather information']='собрать сведения',['seek work']='найти работу',['spy']='пошпионить',
            ['recruit agents']='завербовать агентов',['meet with a contact']='встретиться со связным'}
        return lead(a)..' посещает '..quote(b)..', чтобы '..(purpose[c] or c)
    end
    a,b=s:match('^scouting of (.-) around (.+)$')
    if a then return lead(a)..' ведёт разведку в окрестностях '..G.gen(bare(b)) end
    a,b=s:match('^wandering of (.-) throughout (.+)$')
    if a and bare(b)=='wilds' then return lead(a)..' странствует по диким землям' end
    if not a then a,b=s:match('^wandering of (.-) in (.+)$') end
    if a then return lead(a)..' странствует '..loc(b) end
    for _,q in ipairs({{'visit','посещает'},{'journey','отправляется в'},{'return','возвращается в'},{'flight','бежит в'},{'migration','переселяется в'},{'escape','спасается бегством в'}}) do
        a,b=s:match('^'..q[1]..' of (.-) to (.+)$')
        if a then return lead(a)..' '..q[2]..' '..quote(b) end
    end
    a,b,c=s:match('^start as an? (.-) of (.-) in (.+)$')
    if a then return lead(b)..' осваивает профессию «'..office(a)..'» '..loc(c) end
    a,b,c=s:match('^giving up on being an? (.-) of (.-) in (.+)$')
    if a then return lead(b)..' оставляет профессию «'..office(a)..'» '..loc(c) end
    a,b,c,d=s:match('^career change from (.-) to (.-) of (.-) in (.+)$')
    if a then
        if short then return 'Новая профессия. '..lead(c)..' — '..office(b)..' '..loc(d) end
        return lead(c)..' меняет профессию «'..office(a)..'» на «'..office(b)..'» '..loc(d)
    end
    a,b,c=s:match('^Растратаthe (.-) as the (.*) of (.+)$')
    if a then return 'Растрата. '..lead(a)..', '..office(b)..' ('..bare(c)..')' end
    a,b=s:match('^baby%-snatching of (.-), based in (.+)$')
    if a then return lead(a)..' похищает детей. База — '..bare(b) end
    a,b,c=s:match('^abduction of (.-) from (.-) by (.+)$')
    if a then return lead(c)..' похищает '..target(a)..' из '..G.gen(bare(b)) end
    a,b,c=s:match('^authoring of (.-) by (.-) in (.+)$')
    if a then return lead(b)..' пишет '..quote(G.booktitle(a))..' '..loc(c) end
    a,b,c,d=s:match('^recruitment of (.-) into (.-) by (.-) in (.+)$')
    if a then
        local label=({['монахs']='монахов',['монах']='монахов',['bard s']='бардов',['бардs']='бардов',['наёмникs']='наёмников'})[a] or a:gsub('s$','')
        return lead(c)..' набирает '..label..' в '..quote(b)..' '..loc(d)
    end
    a,b,c,d=s:match('^seat of power of (.-) at (.-) of (.-) in (.+)$')
    if a then return 'Новая резиденция. '..lead(a)..' занимает '..quote(b)..' '..loc(d)..' ('..bare(c)..')' end
    a,b=s:match('^alliance between (.-) and (.+)$')
    if a then
        local last,member=b:match('^(.*) and (.+)$')
        local parties=country(a)..(last and ', '..country(last):gsub(' и ',', ')..' и '..country(member) or ' и '..country(b))
        return G.cap(parties)..' заключают союз'
    end
    a,b,c=s:match('^(.-) of an offer of peace from (.-) by (.+)$')
    if a=='acceptance' or a=='rejection' then
        local many=G.plural_group(bare(c))
        local verb=a=='acceptance' and (many and 'принимают' or 'принимает') or (many and 'отклоняют' or 'отклоняет')
        return G.cap(bare(c))..' '..verb..' мирное предложение '..G.gen(bare(b))
    end
    a,b,c=s:match('^foundation of (.-) by (.-) of (.+)$')
    if not a then a,b=s:match('^foundation of (.-) by (.+)$') end
    if a then
        local origin=c and ' ('..bare(c)..')' or ''
        return 'Основание поселения '..quote(a)..'. Основатели — '..bare(b)..origin,
            named(a) and named(b) and (not c or named(c))
    end
    a,b,c=s:match('^reclamation of (.-) by (.-) of (.+)$')
    if a then return 'Возрождение поселения '..quote(a)..'. Новые жители — '..bare(b)..' ('..bare(c)..')' end
    a,b,c,d=s:match('^construction of (.-) in (.-) by (.-) of (.+)$')
    if a then
        if short then return 'Строительство '..quote(a)..' '..loc(b)..' ('..bare(c)..')' end
        return 'Возведение '..quote(a)..' '..loc(b)..'. Строители — '..bare(c)..' ('..bare(d)..')'
    end
    a,b,c=s:match('^construction of (.-) by (.-) for (.+)$')
    if a then return lead(b)..' возводит '..quote(a)..' для '..G.gen(bare(c)) end
    a,b,c=s:match('^construction of (.-) in (.-) by (.+)$')
    if a then return 'Возведение '..quote(a)..' '..loc(b)..'. Строители — '..bare(c) end
    a,b,c=s:match('^razing of (.-) in (.-) by (.+)$')
    if a then return 'Войска '..G.gen(bare(c))..' разрушают '..quote(a)..' '..loc(b) end
    a,b,c=s:match('^construction of (.-) by (.-) of (.+)$')
    if a and not a:find('from the bodies',1,true) then return 'Строительство. '..quote(a)..'. Строители — '..bare(b)..' ('..bare(c)..')' end
    a,b=s:match('^construction of (.-) by (.+)$')
    if a and not a:find('from the bodies',1,true) then return 'Строительство. '..quote(a)..'. Строители — '..bare(b) end
    a,b,c,d=s:match('^looting of (.+) from (.+) by (.+) during (.+)$')
    if a then
        local event=bare(d)
        local site=event:match('^Мародёрство of (.+)$') or event:match('^Pillaging of (.+)$')
        if not site or bare(site)~=bare(b) then return end
        local head=short and 'Грабёж. ' or 'Разграбление поселения '..quote(b)..'. '
        return head..lead(c)..' уносит '..quote(artifact(a)),named(a) and named(b) and named(c)
    end
    a,b,c,d,e=s:match('^theft of (.-) from (.-) by (.-) during (.-) at (.+)$')
    if a then
        local what=item(a)
        local what_event=bare(d):gsub('^(.-) Кража$',function(q)return G.cap(G.agree(G.uncap(q),2))..' кража' end)
        local extra=short and '' or '. Событие — '..what_event..(not b:find(e,1,true) and ' '..loc(e) or '')
        return lead(c)..' крадёт предмет «'..what..'» '..from(b)..extra
    end
    a,b,c,d,e=s:match('^theft of (.-) from (.-) by (.-) during (.-) in (.+)$')
    if a then
        d=rampage(d,c)
        return lead(c)..' крадёт предмет «'..item(a)..'» '..from(b)..(short and '' or '. Событие — '..d..(e~=b and ' '..loc(e) or ''))
    end
    a,b,c=s:match('^theft of (.-) from (.-) by (.+)$')
    if a then return lead(c)..' крадёт предмет «'..item(a)..'» '..from(b) end
    a,b=s:match("^(.-)'s attack on (.+)$")
    if a then return lead(a)..' нападает на '..target(b) end
    a,b=s:match("^(.-)'s confrontation of (.+)$")
    if a then return 'Противостояние. '..lead(a)..' и '..who(b) end
    a,b=s:match("^(.-)'s ambush of (.+)$")
    if a then return lead(a)..' устраивает засаду на '..target(b) end
    a,b=s:match("^(.-)'s happening upon (.+)$")
    if a then return 'Случайная встреча. '..lead(a)..' и '..who(b) end
    a,b,c=s:match('^tactical contest between (.-) and the (.-) in (.+)$')
    if not a then a,b,c=s:match('^[Тт]актическое соревнование между (.-) and the (.-) in (.+)$') end
    if a then
        local title=short and 'Поединок тактиков' or 'Поединок тактиков '..loc(c)
        return title..'. '..lead(a)..' и '..who(b)
    end
    a=s:match('^tactical situation in (.+)$') or s:match('^[Тт]актическая ситуация in (.+)$')
    if a then return 'Тактическая ситуация '..loc(a) end
    a,b=s:match('^tactics of (.-) in (.+)$')
    if a then return 'Тактика '..loc(b)..'. '..lead(a) end
    a,b,c,d=s:match('^clash between (.-) and ([%da-z %-]+) (.-) in (.+)$')
    if not a then a,b,c,d=s:match('^clash between (.-) and (од[^ ]+) (.-) in (.+)$') end
    if a then
        local side=opponents(b,c)
        if side then return 'Схватка. '..lead(a)..' против '..side..' '..loc(d) end
    end
    a,b=s:match('^scuffle between (.-) and (.+)$')
    if a then return 'Потасовка. '..lead(a)..' и '..who(b) end
    a,b=s:match('^escape of (.-) from (.-) after a punishing fight$')
    if a then return lead(a)..' ускользает от '..G.gen(who(b))..(short and '' or ' после тяжёлой схватки') end
    a,b=s:match("^escape of (.-) from (.-) despite the latter's wounds$")
    if a and short then return lead(a)..' бежит. Раненый преследователь — '..who(b) end
    if a then return lead(a)..' спасается бегством. Позади остаётся раненый преследователь — '..who(b) end
    a,b,c=s:match('^attack on (.-) at (.-) by (.+)$')
    if a and not a:find(' of ',1,true) then return 'Атака. '..bare(c)..' против '..G.gen(bare(a))..' '..loc(b) end
    a,b,c=s:match('^attack by (.-) on (.-) in (.+)$')
    if a then return 'Войска '..G.gen(bare(a))..' нападают на '..quote(b)..' '..loc(c) end
    a,b,c,d=s:match('^attack on (.-) of (.-) at (.-) by (.+)$')
    if a then
        local verb=G.plural_group(bare(d)) and ' атакуют ' or ' атакует '
        return G.cap(bare(d))..verb..quote(a)..' ('..bare(b)..') '..loc(c)
    end
    a,b,c=s:match('^attack of (.-) on (.-) at (.+)$')
    if a then return lead(a)..' нападает на '..quote(b)..' '..loc(c) end
    a,b,c,d,e=s:match('^defeat of (.-) of (.-) and (.-) of (.-) by (.+)$')
    if a then
        if short then
            return 'Разгром '..quote(a)..' и '..(c=='takeover' and 'захват' or c=='destruction' and 'разрушение' or 'разграбление')..' '..quote(d)..' ('..bare(e)..')'
        end
        return 'Войска '..G.gen(bare(e))..' разбивают '..quote(a)..' ('..bare(b)..') и '..(c=='takeover' and 'захватывают' or c=='destruction' and 'разрушают' or 'грабят')..' '..quote(d)
    end
    a,b,c,d=s:match('^defeat of (.-) and (.-) of (.-) by (.+)$')
    if a then
        if short then return 'Разгром '..quote(a)..' и '..(b=='takeover' and 'захват' or b=='destruction' and 'разрушение' or 'разграбление')..' '..quote(c)..' ('..bare(d)..')' end
        return 'Войска '..G.gen(bare(d))..' разбивают '..quote(a)..' и '..(b=='destruction' and 'разрушают' or b=='takeover' and 'захватывают' or 'грабят')..' '..quote(c)
    end
    a,b,c,d=s:match('^rout of (.-) of (.-) and destruction of (.-) by (.+)$')
    if a then
        if short then return 'Бегство '..quote(a)..' и гибель '..quote(c)..' ('..who(d)..')' end
        return lead(d)..' обращает в бегство '..quote(a)..' ('..bare(b)..') и разрушает '..quote(c)
    end
    a,b,c=s:match('^taming of (.-) of (.-) by (.+)$')
    if a then return lead(c)..' приручает '..target(a)..' из '..G.gen(bare(b)) end
    a,b,c,d=s:match('^killing of (.-) by (.-) with (.-) in (.+)$')
    if a then return lead(b)..' убивает '..target(a)..' '..loc(d)..(short and '' or '. Оружие — '..quote(c)) end
    a,b,c,d=s:match('^(.-) of (.-) by (.-) in (.+)$')
    if a then
        local verbs={killing='убивает',murder='убивает',shooting='стреляет в',devouring='пожирает',wounding='ранит',beheading='обезглавливает',
            drowning='топит',strangling='душит',stabbing='пронзает',beating='избивает',abduction='похищает',eating='съедает',execution='казнит'}
        if verbs[a] then
            local x,y=b:match('^(.-) of (.+)$')
            return lead(c)..' '..verbs[a]..' '..target(x or b)..(y and (' из '..G.gen(bare(y))) or '')..' '..loc(d)
        end
    end
    a,b,c,d=s:match("^(.-) of (.-)'s (.-) by (.+)$")
    if a then
        local verbs={smashing='разбивает',ripping='разрывает',['tearing off']='отрывает',['tearing out']='вырывает',
            ['cutting off']='отсекает',breaking='ломает',severing='отсекает',crushing='дробит',bruising='ушибает',shattering='раздробляет'}
        verbs['slashing']='рассекает'
        verbs['slashing off']='отсекает'
        verbs['slashing out']='вырезает'
        verbs['ripping off']='отрывает'
        verbs['stabbing']='пронзает'
        verbs['stabbing out']='выкалывает'
        if verbs[a] then
            return lead(d)..' '..verbs[a]..' '..G.inflect(G.trim(c),4)..'. Жертва — '..who(b)
        end
    end
    a,b,c,d=s:match('^impalement on (.-) of the body of (.-) by (.-) in (.+)$')
    if a then
        local weapon=item(a)
        if short then return 'Тело на острие. '..lead(b)..' '..loc(d) end
        return 'Тело на острие. Жертва — '..who(b)..', оружие — '..weapon..'. '..G.cap(loc(d))..' ('..bare(c)..')'
    end
    a,b,c,d=s:match('^construction of (.-) from the bodies of (.-) by (.-) in (.+)$')
    if a then
        local form=a=='a grotesque pillar' and 'Чудовищная колонна' or 'Жуткая скульптура'
        local r=form..' из тел погибших '..loc(d)..' ('..bare(c)..')'
        if not short then r=r..'. Погибшие — '..b:gsub(', and ',' и '):gsub(' and ',' и '):gsub('the ','') end
        return r
    end
    a,b,c,d=s:match('^horrible mutilation of the (.-) of (.-) by (.-) in (.+)$')
    if a then
        local what=a=='body' and 'Надругательство над телом' or 'Надругательство над телами'
        local count=short and a=='bodies' and people_count(b)
        if count then
            local form=count%10==1 and count%100~=11 and ' телом' or ' телами'
            what='Надругательство над '..count..form
        end
        return what..' '..loc(d)..' ('..bare(c)..')'..(short and '' or '. Погибшие — '..b:gsub(', and ',' и '):gsub(' and ',' и '):gsub('the ',''))
    end
    a,b,c,d=s:match('^impalement on (.-) of the bodies of (.-) by (.-) in (.+)$')
    if a and short then return 'Тела на остриях '..loc(d)..' ('..bare(c)..')' end
    if a then return 'Тела на остриях. Жертвы — '..b:gsub(' and ',' и '):gsub('the ','')..'. Оружие — '..item(a)..'. '..G.cap(loc(d))..' ('..bare(c)..')' end
    a,b,c,d,e=s:match('^hanging from (.-) on (.-) of the body of (.-) by (.-) in (.+)$')
    if a and short then return 'Тело на дереве. '..lead(c)..' '..loc(e) end
    if a then return 'Тело на дереве '..quote(a)..' '..loc(e)..'. Жертва — '..who(c)..'. '..G.cap(item(b))..' ('..bare(d)..')' end
    a,b,c,d,e=s:match('^hanging from (.-) on (.-) of the bodies of (.-) by (.-) in (.+)$')
    if a then
        local rope=b:gsub(' верёвкаs$','')
        local instrument=({['джут']='джутовые верёвки',['рами']='верёвки из рами',['лён']='льняные верёвки',['конопля']='пеньковые верёвки'})[rope] or 'верёвки из '..G.gen(rope)
        local who_=c:gsub(', and ',' и '):gsub(' and ',' и '):gsub('the ','')
        local count=short and people_count(c)
        local what=count and bodies(count) or 'Тела'
        return what..' на дереве '..quote(a)..' '..loc(e)..' ('..country(d)..')'..(short and '' or '. Использованы '..instrument..'. Погибшие — '..who_)
    end
    a=s:match('^[Bb]y (.+)$')
    if a then return 'Деяния. '..bare(a) end
    return s
end
events=function(raw,short)
    local x=G.clean(raw)
    if not x:find('[A-Za-z]') then return x end
    x=x:gsub('%.+$','')
    local w,names
    local suffix=''
    local priest,site,actdate,group,other=x:match('^[Tt]he sermon of (.-) at (.-) in (.-) setting (.-) against (.+)$')
    if priest then
        local _,when,year=date_part('x in '..actdate)
        if short then return year..' г. Проповедь. '..actor(priest,true)..' против '..G.gen(other) end
        return G.cap(when)..'. Проповедь. '..actor(priest,false)..' настраивает '..quote(group)..' против '..G.gen(other)..' '..loc(site)
    end
    local head,result=x:match('^(.-) in which the (.-) emerged victorious$')
    if head then
        x=head
        local a,b=bare(x):match('^scuffle between (.-) and (.-) in ')
        if a and b then
            local side=result=='former' and a or b
            suffix='. Победа — '..person(side,true)
        else suffix=result=='former' and '. Побеждает первый участник' or '. Побеждает второй участник' end
    end
    local text,when,y=date_part(x)
    w,names=topic(bare(text),short)
    if not w or (names~=true and w:find('[A-Za-z]')) then return raw end
    local dt=''
    if short and y~='' then dt=y..' г. '
    elseif when~='' then dt=G.cap(when)..'. ' dt=dt:gsub('г%.%. ','г. ') end
    return dt..G.cap(w)..suffix
end
G.event_title=events
local function limit(s,n)
    if #s<=n then return s end
    local head=s:sub(1,n-3)
    local shorter=head:match('^(.*) [^ ]*$')
    if shorter and #shorter>n-15 then head=shorter end
    return head:gsub('[ ,%.%-]+$','')..'...'
end
local function stolen(what)
    if G.cap(what)==what then return quote(what) end
    -- Keep the sex glyph out of the noun while declining the short title.
    local fish,mark=what:match('^(.-)(, [\11\12])$')
    if fish then return G.inflect(fish,4)..mark end
    return G.place(what,true)
end
-- DF can reread "<species> <name>" as an object made of a material:
-- e.g. "Человек Луки" becomes "Луки человека". Protect confirmed
-- first names in character slots only. Keep full titles for searching.
local object_names={
    ['Тела']=true,['Луки']=true,['Лук']=true,['Мел']=true,['Окна']=true,['Сало']=true,['Рагу']=true,
}
local function protected_person(who)
    local species,name=namepart(bare(who))
    if name and object_names[name:match('^([^ ]+) ')] and G.cap(species)~=species then
        return name..' ('..species..')',species,name
    end
end
local function protected_lead(s,n,full)
    local candidate=false
    for token in pairs(object_names) do
        if full:find(' '..token..' ',1,true) then candidate=true break end
    end
    if not candidate then return end
    local event=bare(date_part(G.clean(s)))
    local a,b=event:match('^marriage of (.-) and (.+)$')
    if a then
        local x,y=protected_person(a),protected_person(b)
        if not x and not y then return end
        local first,last=full:find(actor(a,false)..' и '..person(b,false),1,true)
        if not first then return end
        local title=full:sub(1,first-1)..(x or actor(a,false))..' и '..(y or person(b,false))..full:sub(last+1)
        if #title<=n then return title end
        return events(s,true)
    end
    local who,victim=event:match("^(.-)'s attack on (.+)$")
    who=who or event:match('^rise of (.-) as an enemy of ') or event:match('^settling of (.-) in ')
        or event:match('^mercenary operation of (.-), based in ')
    if not who then return end
    local label_actor,species,name=protected_person(who)
    if not label_actor then return end
    local first,last=full:find(G.cap(species)..' '..name,1,true)
    if not first then return end
    local prefix=full:sub(1,first-1)
    local rest=full:sub(last+1)
    local label=prefix..label_actor..rest
    if #label<=n then return label end
    prefix=prefix:gsub('(%d+) года%. ','%1 г. ')
    if victim then
        local kind=namepart(bare(victim))
        if kind and G.cases[kind] then rest=' нападает на '..G.inflect(kind,4)..' '..obj(victim,true) end
    end
    label=prefix..label_actor..rest
    if #label<=n then return label end
    return prefix..name..rest
end
-- Only consulted when the regular caption still needs to be cut.
-- Rebuild from the event's slots, not from arbitrary words in a title.
local function narrow_topic(s,n)
    local original=G.clean(s)
    local bout,winner=original:match('^(.-) in which the (.-) emerged victorious$')
    local raw,when,year,date=date_part(bout or original)
    local event,stamp=bare(raw),year~='' and year..' г. ' or ''
    local function given(name)
        if name:find('^«') then return name end
        local first,last=name:match('^([^ ]+) (.+)$')
        return last and G.uncap(last)~=last and first or name
    end
    local function pair(one,two,link,head,prefer_one)
        local function join(left,right)
            local label=stamp..(head or '')..left..link..right
            if #label<=n then return label end
        end
        local full=join(one,two)
        if full then return full end
        -- When a generated three-word name was kept in quotes, inflect
        -- only the familiar outer pair and retain the middle initial if it fits.
        local first,middle,last=two:match('^«([^ ]+) ([^ ]+) ([^ ]+)»$')
        if first and G.uncap(first)~=first and G.uncap(middle)~=middle and G.uncap(last)~=last then
            local inflected=obj(first..' '..last,true)
            if inflected:sub(1,1)~='«' then
                local with_initial=inflected:gsub(' ',' '..middle:sub(1,1)..'. ',1)
                local line=join(one,with_initial) or join(one,inflected)
                if line then return line end
                two=inflected
            end
        end
        local left,right=given(one),given(two)
        return (prefer_one and join(one,right)) or join(left,two)
            or join(one,right) or join(left,right)
    end
    local runner,pursuer=event:match("^escape of (.-) from (.-) despite the latter's wounds$")
    if runner then
        local a,b=actor(runner,true),person(pursuer,true)
        local action=' бежит. Раненый преследователь — '
        local line=stamp..a..action..given(b)
        if #line<=n then return line end
        return stamp..given(a)..action..given(b)
    end
    if year=='' and when~='' then return end
    local function named_line(who,before,after,other)
        local name=actor(who,true)
        local function candidate(person)
            local ending=person:sub(-1)=='.' and after:sub(1,2)=='. ' and after:sub(2) or after
            local label=stamp..before..person..ending
            if #label<=n then return label end
            if other then
                label=stamp..before..person..other
                if #label<=n then return label end
            end
        end
        local line=candidate(name)
        if line then return line end
        local first,last=name:match('^([^ ]+) ([^ ]+)$')
        if not first then
            local f,m,l=name:match('^([^ ]+) ([^ ]+) ([^ ]+)$')
            if f and G.uncap(f)~=f and G.uncap(m)~=m and G.uncap(l)~=l then
                return candidate(f..' '..m:sub(1,1)..'. '..l)
                    or candidate(f:sub(1,1)..'. '..m:sub(1,1)..'. '..l) or candidate(f)
            end
        end
        if first and G.uncap(first)~=first and G.uncap(last)~=last then
            return candidate(first:sub(1,1)..'. '..last) or candidate(first..' '..last:sub(1,1)..'.') or candidate(first)
        end
    end
    local kind,who=event:match('^(.-) mood of (.-) in ')
    local caption=({fey='Таинственное вдохновение',fell='Зловещее вдохновение',macabre='Мрачное вдохновение'})[kind]
    if caption then
        local first=named_line(who,caption..'. ','')
        if first then return first end
        local short=({fey='Вдохновение',fell='Зловещий порыв',macabre='Мрачный порыв'})[kind]
        return named_line(who,short..'. ','')
    end
    local a,b,c=event:match('^scuffle between (.-) and (.+)$')
    if a and (winner=='former' or winner=='latter') then
        if winner=='latter' then a,b=b,a end
        return pair(actor(a,true),obj(b,true),' побеждает ',nil,winner=='latter')
    end
    a,b=event:match('^false friendship of (.-) and (.-) in ')
    if a then return pair(actor(a,true),person(b,true),' и ','Мнимая дружба. ') end
    a,b=event:match('^marriage of (.-) and (.+)$')
    if a then return pair(actor(a,true),person(b,true),' и ','Брак. ') end
    a,b=event:match('^divorce of (.-) and (.+)$')
    if a then return pair(actor(a,true),person(b,true),' и ','Развод. ') end
    a,b=event:match('^reunion of (.-) with (.-) in ')
    if a and not people_count(b) then return pair(actor(a,true),person(b,true),' и ','Воссоединение. ') end
    a,b=event:match('^Коррумпирование (.-) by (.-) in ')
    if a then return pair(actor(b,true),obj(a,true),' подкупает ') end
    a,b=event:match('^Растратаthe (.-) as the (.-) of ')
    if a then return named_line(a,'Растрата. ',', '..office(b)) end
    a,b=event:match('^rise of (.-) as an enemy of (.+)$')
    if a then
        local group=G.gen(bare(b))
        return named_line(a,'',' против '..group) or named_line(a,'Враг '..group..' ','')
    end
    a,b=event:match('^cease of occupation of (.-) at (.-) in ')
    if a then return named_line(a,'',' увольняется из '..quote(b)) end
    a,b=event:match('^hunting of great beasts of (.-) in (.+)$')
    if a then return named_line(a,'',' охотится на огромных чудовищ') end
    a,b=event:match('^prayer inside of (.-) in .- by (.+)$')
    if a then return named_line(b,'',' молится в '..quote(a)) end
    a,b=event:match('^acquisition of (.-) in .- by (.+)$')
    if a then return named_line(b,'',' получает '..quote(a:match('^(.-) — ') or a)) end
    a,b=event:match('^storing of (.-) in .- by (.+)$')
    if a then return named_line(b,'',' хранит '..quote(a:match('^(.-) — ') or a)) end
    a,b=event:match('^making of (.-) into a symbol of (.-) by ')
    if a then
        local title=bare(b):match('^(.-), ') or b
        return stamp..'Символ власти '..G.gen(office(title))..' — '..quote(a:match('^(.-) — ') or a)
    end
    a,b=event:match('^formation of (.-) at (.+)$')
    if a and not a:find(' by ',1,true) then return stamp..'Новое объединение '..quote(a) end
    a=event:match('^ascendency of the criminal organization (.-) in ')
    if a then return stamp..'Возвышение банды '..quote(a) end
    a,b=event:match('^abduction of (.-) from .- by (.+)$')
    if a then return pair(actor(b,true),obj(a,true),' похищает ') end
    a,b=event:match('^subduing of (.+) by (.+)$')
    if a then return pair(actor(b,true),person(a,true),' берёт верх. Противник — ',nil,true) end
    a,b=event:match('^end of the membership of (.+) in (.+)$')
    if a then return named_line(a,'',' покидает '..quote(b)) end
    a,b=event:match('^election of (.+) to the position of (.+)$')
    if a then
        local title=named_office(b,true)
        if title:find('^«') then return named_line(a,'Выборы. ',' — '..title) end
    end
    a,b=event:match('^looting of (.+) from .+ by (.+) during ')
    if a then return named_line(b,'Грабёж. ',' уносит '..quote(artifact(a):match('^(.-) — ') or artifact(a))) end
    a,b=event:match("^(.-)'s happening upon (.+)$")
    if a then return pair(actor(a,true),person(b,true),' и ','Случайная встреча. ') end
    a,b=event:match("^(.-)'s confrontation of (.+)$")
    if a then return pair(actor(a,true),person(b,true),' и ','Противостояние. ') end
    a,b=event:match("^(.-)'s attack on (.+)$")
    if a then return pair(actor(a,true),obj(b,true),' нападает на ') end
    a,b=event:match("^(.-)'s ambush of (.+)$")
    if a then return pair(actor(a,true),obj(b,true),' устраивает засаду на ') end
    a,b,c=event:match('^(.-) of (.-) by (.-) in ')
    if a then
        local link=({killing=' убивает ',murder=' убивает ',devouring=' пожирает ',shooting=' стреляет в ',abduction=' похищает '})[a]
        if link then
            local victim=b:match('^(.-) of ') or b
            local killer=c:match('^(.-) with ') or c
            return pair(actor(killer,true),obj(victim,true),link)
        end
    end
    a,b,c=event:match('^visit of (.-) to (.-) to (.+)$')
    if a then
        local purpose={['gather information']='ищет сведения',['seek work']='ищет работу',['spy']='шпионит',
            ['recruit agents']='вербует агентов',['meet with a contact']='встречается со связным'}
        if purpose[c] then return named_line(a,'',' '..purpose[c]..' в '..quote(b)) end
        return
    end
    a,b=event:match('^visit of (.-) to (.+)$')
    if a and not b:find(' on a pilgrimage$',1) then return named_line(a,'',' посещает '..quote(b)) end
    a,b=event:match('^scouting of (.-) around (.+)$')
    if a then return named_line(a,'Разведка у '..G.gen(bare(b))..'. ','') end
    a,b=event:match('^studies of (.-) in (.-) in order to be with the master$')
    if a then return named_line(a,'',' учится у наставника — '..bare(b),' учится у наставника') end
    a,b=event:match('^return of (.-) to (.+)$')
    if a then return named_line(a,'',' возвращается в '..quote(b)) end
    a,b=event:match('^journey of (.-) to (.+)$')
    if a then return named_line(a,'',' отправляется в '..quote(b),' идёт в '..quote(b)) end
    a,b=event:match('^return of (.-) from the dead as an? (.-) in ')
    if a then return named_line(a,'',' восстаёт из мёртвых. Облик — '..b,' восстаёт из мёртвых') end
    a,b=event:match('^apprenticeship of (.-) under (.+)$')
    if a then return named_line(b:match('^(.-) in ') or b,'',' учит '..obj(a,true)) end
    a,b=event:match('^settling of (.-) in (.+)$')
    if a then return named_line(a,'',' селится в '..quote(b),' селится — '..bare(b)) end
    a=event:match('^foundation of (.-) by ')
    if a then return stamp..'Основание '..quote(a) end
    a,b=event:match('^start as an? (.-) of (.-) in ')
    if not a then a,b=event:match('^career change from .- to (.-) of (.-) in ') end
    if a then return named_line(b,'',' теперь '..office(a)) end
    a,b=event:match('^giving up on being an? (.-) of (.-) in ')
    if a then return named_line(b,'',' больше не '..office(a)) end
    a,b=event:match('^seat of power of (.-) at (.-) of ')
    if a then return named_line(a,'Резиденция. ',' — '..quote(b),' — '..bare(b)) end
    a,b=event:match('^emergence of (.-) in .- from the underworld through the power of (.+)$')
    if a then return named_line(b,'',' вызывает из преисподней '..quote(a),' вызывает '..quote(a)) end
    a,b=event:match('^(.-) of (.-) after failing to create an artifact in ')
    if a then
        local mood=({rampage='впадает в буйство',insanity='теряет рассудок',melancholy='впадает в тоску',
            starkmad='сходит с ума'})[a]
        if mood then return named_line(b,'',' '..mood..' после неудачи с артефактом',' '..mood..' после неудачи') end
    end
    a,b,c=event:match('^(.-)trading of (.-) from .- to .- by (.+)$')
    if b then
        local head=(trade_type[a] or 'Торговля')..'. '
        local goods=item(b)
        return named_line(c,head,', '..goods) or (stamp..head..G.cap(goods))
    end
    a,b=event:match('^theft of (.-) from .- by (.+)$')
    if a then
        local thief=b:match('^(.-) during ') or b
        local goods=item(a)
        local line=named_line(thief,'',' крадёт '..stolen(goods))
        if line then return line end
        -- Keep the material and any marker attached to the item.
        local brief=goods:gsub(' из древесины ',' из '):gsub('^приготовленн[^ ]+ ','')
        if brief~=goods then
            line=named_line(thief,'',' крадёт '..stolen(brief))
            if line then return line end
        end
        line=stamp..'Кража. '..G.cap(goods)
        if #line<=n then return line end
        local bone=goods:match('^(.-) из кости ')
        if bone then
            local material=G.agree('костяной',G.gender[bone] or 1)
            return named_line(thief,'',' крадёт '..stolen(material..' '..bone))
        end
    end
    a,b,c=event:match('^defeat of .- and (.-) of (.-) by (.+)$')
    if a then
        local many=G.plural_group(bare(c))
        local act=({pillaging=many and ' грабят ' or ' грабит ',takeover=many and ' захватывают ' or ' захватывает ',
            destruction=many and ' разрушают ' or ' разрушает '})[a]
        if act then return stamp..quote(c)..act..quote(b) end
    end
    a,b=event:match('^attack by (.-) on (.-) in ')
    if a then
        local line=stamp..quote(a)..(G.plural_group(bare(a)) and ' атакуют ' or ' атакует ')..quote(b)
        if date and #line+#date[2]+1>n then return stamp..'Атака на '..quote(b) end
        return line
    end
    a,b=event:match('^attack on (.-) of .- at .- by (.+)$')
    if a then
        local line=stamp..G.cap(bare(b))..(G.plural_group(bare(b)) and ' атакуют ' or ' атакует ')..quote(a)
        if #line<=n then return line end
        return stamp..'Атака на '..quote(a)
    end
    a,b=event:match('^attack of (.-) on (.-) at ')
    if a then return named_line(a,'',' нападает на '..quote(b)) end
    a,b=event:match('^attack on (.-) at .- by (.+)$')
    if a then return stamp..'Атака. '..bare(b)..' — '..bare(a) end
    a,b=event:match('^razing of (.-) in .- by (.+)$')
    if a then
        local line=stamp..bare(b)..(G.plural_group(bare(b)) and ' разрушают ' or ' разрушает ')..quote(a)
        if #line<=n then return line end
        return stamp..'Разрушение '..quote(a)
    end
    a,b,c=event:match('^rout of (.-) of .- and destruction of (.-) by (.+)$')
    if a then
        local line=stamp..'Разгром. '..bare(a)..' — '..bare(b)
        if #line<=n then return line end
        return named_line(c,'',' разрушает '..quote(b))
    end
    a,b=event:match('^completion of (.-) connecting .- and .- by (.+)$')
    if a then
        local part,road=a:match('^(.-) as a part of (.+)$')
        if part then
            local label=stamp..quote(part)..' на дороге '..quote(road)
            if #label<=n then return label end
        end
        return stamp..'Завершено строительство '..quote(part or a)
    end
    a,b=event:match('^reclamation of (.-) by (.-) of ')
    if a then
        local line=stamp..'Возрождение '..quote(a)..'. '..bare(b)
        if #line<=n then return line end
        return stamp..'Возрождение поселения '..quote(a)
    end
    a,b=event:match('^replacement of (.-) with (.-) in ')
    if a then return stamp..'Замена. '..bare(a)..' — '..bare(b) end
    a,b=event:match('^construction of (.-) by (.-) for ')
    if a then return named_line(b,'',' возводит '..quote(a)) end
    a,b=event:match('^construction of (.-) by (.+)$')
    if a and not a:find('from the bodies',1,true) then
        local group=bare(b:match('^(.-) of ') or b)
        local line=stamp..group..(G.plural_group(group) and ' строят ' or ' строит ')..quote(a)
        if #line<=n then return line end
        return stamp..'Строительство '..quote(a)
    end
    a,b,c=event:match('^(.-) of an offer of peace from (.-) by (.+)$')
    if a=='acceptance' or a=='rejection' then
        local many=G.plural_group(bare(c))
        local act=a=='acceptance' and (many and ' принимают мир' or ' принимает мир')
            or (many and ' отвергают мир' or ' отвергает мир')
        local line=stamp..(a=='acceptance' and 'Мир. ' or 'Отказ от мира. ')..bare(c)..' и '..bare(b)
        if #line<=n then return line end
        return stamp..bare(c)..act
    end
    a,b=event:match('^creation of the position of (.-) by (.-) of ')
    if a then return named_line(b,'',' учреждает пост '..quote(office(a)),' вводит пост '..quote(office(a))) end
    a,b,c=event:match('^([^ ]+) creation of the position of (.-) by (.-) of ')
    if a=='audacious' or a=='forcible' then
        local how=a=='audacious' and ' смело вводит пост ' or ' силой вводит пост '
        return named_line(c,'',how..quote(office(b)))
    end
    a,b=event:match('^story of the ascension of (.-) to the position of (.-) of .- held by ')
    if a then return named_line(a,'Сказание «',' — '..office(b)..'»') end
    a,b,c=event:match('^sermon of (.-) at .- in (.-) setting .- against (.+)$')
    if a then
        local _,_,sermon_year=date_part('x in '..b)
        if sermon_year~='' then
            return named_line(a,sermon_year..' г. Проповедь. ',' против '..G.gen(c))
        end
    end
    a,b=event:match('^authoring of (.-) by (.-) in ')
    if a then
        local title=quote(G.booktitle(a))
        return named_line(b,'',' пишет '..title) or named_line(b,'','. '..title)
    end
    a,b=event:match('^creation of (.-) in .- by (.+)$')
    if a then
        local title=quote(artifact(a))
        return named_line(b,'',' создаёт '..title) or named_line(b,'','. '..title)
    end
    a,b=event:match('^taming of (.-) of .- by (.+)$')
    if a then return named_line(b,'',' приручает '..obj(a,true)) end
    a,b=event:match('^denial of apprenticeship of (.-) under (.-) in ')
    if a then
        local pupil=obj(a,true)
        return named_line(b,'',' не берёт в ученики '..pupil,' не берёт в ученики '..given(pupil))
    end
    a,b=event:match('^impersonation of (.-) by (.-) before ')
    if a then
        local alias=obj(a,true)
        return named_line(b,'',' выдаёт себя за '..alias,' выдаёт себя за '..given(alias))
    end
    a,b,c=event:match('^offering of (.-) by (.-) to (.-) of ')
    if a then
        local giver,recipient=given(actor(b,true)),given(person(c,true))
        local item_name=a:match('^(.-) — ') or a
        local function offer(name)
            return stamp..giver..' предлагает в дар '..quote(name)..'. Адресат — '..recipient
        end
        local label=offer(a)
        if #label<=n then return label end
        label=offer(item_name)
        if #label<=n then return label end
        local lead=stamp..giver..' предлагает '..quote(item_name)
        label=lead..'. Адресат — '..recipient
        if #label<=n then return label end
        label=lead..'. Адр. '..recipient
        if #label<=n then return label end
        return stamp..giver..' предлагает дар. Адресат — '..recipient
    end
    a,b,c=event:match('^dispute between (.-) of .- and (.-) of .- over (.+)$')
    if a then
        local reason={['grazing rights']='выпасе',['water rights']='воде',['rights-of-way']='проходе',
            ['livestock ownership']='скоте',['fishing rights']='рыбалке',['hunting rights']='охоте',
            ['land rights']='земле',['territory']='границах',['trade rights']='торговле'}
        if reason[c] then
            local dispute=stamp..(c=='hunting rights' and 'Спор об ' or 'Спор о ')..reason[c]..'. '
            local line=dispute..bare(a)..' и '..bare(b)
            if #line<=n then return line end
            local x,y=event:match('^dispute between .- of (.-) and .- of (.-) over ')
            if x then return dispute..bare(x)..', '..bare(y) end
        end
    end
    a,b=event:match('^alliance between (.-) and (.+)$')
    if a then
        local rest,last=b:match('^(.*) and (.+)$')
        local line=stamp..'Союз. '..country(a)..(rest and ', '..country(rest)..' и '..country(last) or ' и '..country(b))
        if #line<=n then return line end
        if rest and not rest:find(' and ',1,true) then return stamp..'Союз. '..country(a)..' и ещё два сообщества' end
        if not rest then return stamp..'Союз. '..country(a)..'—'..country(b) end
    end
end
local function injury_label(s,n,v)
    local raw,_,year=date_part(G.clean(s))
    local target,source=bare(raw):match("^.- of (.-)'s .- by (.+)$")
    if not target or year=='' then return end
    local first,last=actor(source,true),person(target,true)
    local stamp=year..' г. '
    local prefix,suffix=stamp..first,'. Жертва — '..last
    if v:sub(1,#prefix)~=prefix or v:sub(-#suffix)~=suffix then return end
    local action=v:sub(#prefix+1,-#suffix-1)
    local victim,family=last:match('^([^ ]+) (.+)$')
    if victim and G.uncap(family)~=family then
        local label=prefix..action..'. Жертва — '..victim:sub(1,1)..'. '..family
        if #label<=n then return label end
    end
    -- Both full names remain searchable. Keep the given names in the
    -- caption when a surname would displace the other participant.
    local who=first:match('^([^ ]+)') or first
    victim=victim or last
    action=action:gsub('палец ноги, правая ступня','палец правой ноги'):gsub('палец ноги, левая ступня','палец левой ноги')
        :gsub('палец, правая кисть','палец правой руки'):gsub('палец, левая кисть','палец левой руки')
    local short='. Жертва — '..victim
    for _,pair in ipairs({{first,short},{who,suffix},{who,short},{who,' ('..victim..')'}}) do
        local label=stamp..pair[1]..action..pair[2]
        if #label<=n then return label end
    end
    local order={['первый']='1-й',['второй']='2-й',['третий']='3-й',['четвёртый']='4-й',['пятый']='5-й'}
    action=action:gsub('([^ ]+) палец',function(word) return (order[word] or word)..' палец' end)
        :gsub('правой ','пр. '):gsub('левой ','лев. '):gsub('коренной зуб','зуб')
    local last_try=stamp..who..action..' ('..victim..')'
    if #last_try<=n then return last_try end
    local other=first:gsub('^([^ ])[^ ]+ (.+)$','%1. %2')
    if #other<#who then who=other end
    action=action:gsub('^ разбивает ',' дробит ')
    last_try=stamp..who..action..' ('..victim..')'
    if #last_try<=n then return last_try end
end
local function small(s,n,full)
    local v=full or events(s,false)
    v=protected_lead(s,n,v) or v
    if #v<=n then return v end
    v=events(s,true)
    if #v<=n then return v end
    -- Generic dash shortening would discard the recipient before the
    -- menu had a chance to shorten the participants' names.
    if s:find('offering of ',1,true) then
        local offer=narrow_topic(s,n)
        if offer and #offer<=n then return offer end
    end
    if n<78 and v:find('Потасовка. ',1,true) and v:find('. Победа — ',1,true) then
        local result=narrow_topic(s,n)
        if result then return result end
    end
    if v:find(' бежит. Раненый преследователь — ',1,true) then
        local escape=narrow_topic(s,n)
        if escape and #escape<=n then return escape end
    end
    if v:find('. Жертва — ',1,true) then
        local both=injury_label(s,n,v)
        if both then return both end
    end
    if v:find(' одолевает ',1,true) and v:find(' по имени ',1,true) then
        local duel=narrow_topic(s,n)
        if duel then return duel end
    end
    -- Omitting the attacker can collapse simultaneous raids on the same
    -- settlement into one label. Keep all three names when they fit.
    if v:find(' и разграбление ',1,true) then
        local topic,_,year=date_part(G.clean(s))
        local lost,site,won=bare(topic):match('^defeat of (.-) and pillaging of (.-) by (.+)$')
        if won and year~='' then
            local many=G.plural_group(bare(won))
            local action=many and ' громят ' or ' громит '
            local plunder=many and ', грабят ' or ', грабит '
            local line=year..' г. '..quote(won)..action..quote(lost)..plunder..quote(site)
            if #line<=n and not line:find('[A-Za-z]') then return line end
        end
    end
    -- Retain the full title for filtering. Menu labels favour the event
    -- and its participants, and use the place as a short qualifier.
    local z=v:gsub(' в краю «(.-)»',' — %1'):gsub(' под влиянием ',' по воле ')
    z=z:gsub('Основание поселения ','Основание '):gsub('%. Основатели — ',', '):gsub('%. Строители — ',', ')
    z=z:gsub('Состязание по борьбе','Борьба'):gsub('Состязание в метании ','Метание ')
    z=z:gsub('Новая резиденция%. ','Резиденция. '):gsub('Вступление в должность%. ','Новая должность. ')
    z=z:gsub('крадёт предмет «(.-)»',function(x)
        return 'крадёт '..stolen(x)
    end):gsub('по имени ',''):gsub('становится врагом ','против ')
    if #z>n and z:find(' крадёт ',1,true) then z=z:gsub(' из поселения «(.-)»$', ' — %1') end
    z=z:gsub('Потасовка%. ','Схватка. '):gsub('%. Победа — ',', победа — ')
    z=z:gsub('оставляет работу в заведении ','увольняется из '):gsub('присоединяются к группе ','примыкают к ')
    z=z:gsub(' при поддержке народа учреждает должность ',' учреждает пост '):gsub('осваивает профессию ','осваивает дело ')
    z=z:gsub('Члены объединения (.-) сообща учреждают должность ','Новый пост в %1 — ')
    z=z:gsub(' принимает мирное предложение ',' принимает мир от '):gsub(' отклоняет мирное предложение ',' отвергает мир от ')
    z=z:gsub(' принимают мирное предложение ',' принимают мир от '):gsub(' отклоняют мирное предложение ',' отвергают мир от ')
    z=z:gsub(' основывает объединение ',' создаёт '):gsub('Заговор%. (.-) намеревается ','%1 замышляет ')
    z=z:gsub(' открывает проход в ',' прорывается в '):gsub('Сказание о событии ','Сказание '):gsub(' оставляет резиденцию ',' покидает ')
    if #z<=n then return z end
    local a,b,c=z:match('Схватка%. (.-) и (.-), победа — (.+)$')
    if a and (c==a or c==b) then
        local mark=z:match('^(.-)Схватка%.') or ''
        z=mark..'Схватка. '..a..(a==c and ' (победа)' or '')..' и '..b..(b==c and ' (победа)' or '')
        if #z<=n then return z end
    end
    z=z:gsub(' %([^%(%)]+%)$','')
    if #z>n and z:find(' селится — ',1,true) and not v:find('[A-Za-z]') then
        local line=narrow_topic(s,n)
        if line then return line end
    end
    if #z>n then z=z:gsub(' — [^—«»]+$','') end
    if #z>n and z:find('Схватка%. .+ против ') then
        z=z:gsub('Схватка%. ','',1)
        if #z>n then z=z:gsub(' против одного ',' против '):gsub(' против одной ',' против ') end
    end
    if #z>n then
        if z:find(' крадёт ',1,true) then
            local theft=bare(date_part(G.clean(s))):match('^theft of (.-) from ')
            if theft then
                local what=item(theft)
                z=z:match('^(.- крадёт )')..stolen(what)
            end
        end
        if z:find(' похищает ') or z:find(' пожирает ') then z=z:gsub(' из [^«»]+$','') end
    end
    if #z>n and z:find(' отправляется в «',1,true) and not v:find('[A-Za-z]') then
        local line=narrow_topic(s,n)
        if line then return line end
    end
    if #z>n then z=z:gsub(' в «[^«»]+»$','') end
    if #z>n then z=z:gsub('^(.-) между «(.-)» и «(.-)»$','%1. %2 — %3') end
    if #z>n then z=z:gsub(' %([^%(%)]+%)','') end
    if #z>n then
        z=z:gsub('«([^«»]+)»',function(x)
            local early=x:match('^(.-) — .+$') or x:match('^(.-)%. .+$')
            return quote(early or x)
        end)
    end
    if #z>n then
        z=z:gsub('()([^ ,%.«»]+) ([^ ,%.«»]+)',function(pos,first,last)
            -- A place like «Вызолоченная Вершина» is not a forename and surname.
            if z:sub(1,pos-1):find('«[^»]*$') then return first..' '..last end
            if G.uncap(first)~=first and G.uncap(last)~=last and #first>2 and #last>5
                and (last:match('ов[ау]?$') or last:match('ев[ау]?$') or last:match('ин[ау]?$')) then
                return first:sub(1,1)..'. '..last
            end
            return first..' '..last
        end)
    end
    if #z<12 then z=v end
    if #z>n and not v:find('[A-Za-z]') then
        local label=narrow_topic(s,n)
        if label and #label<=n then return label end
    end
    return limit(z,n)
end
local function compact(s,n,full)
    local v=small(s,n,full)
    local yr=v:match('^(%d+) г%. ')
    if not yr then return v end
    local _,_,year,date=date_part(s)
    if yr~=year or not date then return v end
    local detail=G.cap(date[1])..' '..v
    if #detail<=n then return detail end
    -- Two attempts by the same person in the same spring need more
    -- precision than a season. Prefer surnames, retain the first names
    -- instead when the date and surnames cannot fit together.
    if v:find(' г. Подкуп сорвался. ',1,true) then
        local a,b=bare(date_part(G.clean(s))):match('^Неудачная попытка со стороны (.-) коррумпировать (.-) in ')
        if a then
            local f,x=person(a,true):match('^([^ ]+) (.+)$')
            local g,y=person(b,true):match('^([^ ]+) (.+)$')
            if f and g then
                local prefix=G.cap(date[1])..' '..yr..' г. '
                local line=prefix..'Срыв подкупа. '..x..' и '..y
                if #line<=n then return line end
                line=prefix..'Подкуп сорвался. '..f..' и '..g
                if #line<=n then return line end
            end
        end
    end
    local brief=G.cap(date[2])..' '..v
    if #brief<=n then return brief end
    -- Raids in different seasons may have the same armies and location.
    -- Prefer the time of the raid over a repeated region qualifier.
    if v:find(' нападают на «',1,true) or v:find(' нападает на «',1,true) then
        local raid=v:match('^(.-») — [^«»]+$')
        if raid then
            for _,period in ipairs(date) do
                local label=G.cap(period)..' '..raid
                if #label<=n then return label end
            end
        end
    end
    if v:find(' возвращается в ',1,true) then
        local label=narrow_topic(s,n-#date[2]-1)
        if label then return G.cap(date[2])..' '..label end
    end
    if v:find(' г. Церемония ',1,true) then
        local ceremony=brief:gsub('Церемония в краю «(.-)»','Церемония — %1',1)
        if #ceremony<=n then return ceremony end
        ceremony=ceremony:gsub(' %([^%(%)]+%)$','')
        local dated=G.cap(date[1])..ceremony:sub(#date[2]+1)
        if #dated<=n then return dated end
        if #ceremony<=n then return ceremony end
    end
    -- Keep the season for two journeys carrying the same commodity.
    local trade=brief:gsub(' г%. Торговля%. ', ' г. Сделка. ',1)
    if trade~=brief then
        trade=trade:gsub(' %((.-) — (.-)%)$', ' (%1—%2)')
        if #trade<=n then return trade end
    end
    return v
end
G.event_short=compact
local seen={}
local function row(q,cap)
    if not q or q.type~=12 then return end
    local raw=q.list_name
    local ent=seen[raw]
    if not ent then
        if not raw:find('[A-Za-z]') or #raw>4096 then return end
        local val=events(raw,false)
        if val==raw then val=false end
        ent={text=val,source=raw}
        seen[raw]=ent
        if val then
            ent.filter=G.lower(val):gsub('ё','е')
            seen[val]=ent
        end
    end
    if not ent.text then return end
    -- On resize both vectors may already contain the Russian title.
    -- Only reflow a caption we generated, never a custom menu entry.
    if raw==ent.text then
        local label=q.print_name
        if label==ent.short and ent.cap==cap then return end
        if label~=ent.short and not (ent.previous and ent.previous[label]) then return end
        if q.simple_filter_name~=ent.filter then return end
    end
    if ent.cap~=cap then
        if ent.short then
            ent.previous=ent.previous or {}
            ent.previous[ent.short]=true
        end
        ent.short=compact(ent.source,cap,ent.text)
        ent.cap=cap
    end
    q.print_name=ent.short
    if raw~=ent.text then
        q.list_name=ent.text
        q.simple_filter_name=ent.filter
    end
end
local index,offset='',0
local function refreshed(q)
    if not q or q.type~=12 then return false end
    local raw=q.list_name
    if #raw>4096 then return false end
    local ent=seen[raw]
    return (not ent or ent.text and ent.source==raw) and raw:find('[A-Za-z]')
end
local function rebuilt(rows,count)
    if count==0 then return false end
    -- Do not mistake the untranslated end of an unfinished pass for a
    -- new menu. A filter may keep the first entry and replace the rest.
    return refreshed(rows[0]) or (count>1 and offset>=count and refreshed(rows[count-1]))
end
local function adapt(p)
    if not p.open then return end
    local start=math.max(p.scroll_position_choice-2,0)
    local n=#p.choice
    -- In the wide Perform list the letter and separator take two of
    -- the 87 cells. Leave the full list and search strings untouched.
    local cap=math.min(p.para_tex_width,85)
    if cap<22 then cap=78 end
    -- Search uses the source menu as well as the visible choices.
    -- Translate small portions to avoid pausing input on long histories.
    local total=#p.base_choice
    local stamp=table.concat({p.mode,p.relevant_choice,p.relevant_id,n,total,cap},'/')
    if stamp~=index or offset>0 and (rebuilt(p.choice,n) or rebuilt(p.base_choice,total)) then
        offset=0
        index=stamp
    end
    -- Look for replaced vectors before translating the visible first row.
    for i=start,math.min(start+30,n-1) do row(p.choice[i],cap) end
    local stop=math.min(offset+52,math.max(n,total))
    for i=offset,stop-1 do
        if i<n and (i<start or i>start+30) then row(p.choice[i],cap) end
        if i<total then row(p.base_choice[i],cap) end
    end
    offset=stop
end
return {event_title=events,event_short=compact,perform=adapt,perform_clear=function() seen={} index='' offset=0 end}
end

