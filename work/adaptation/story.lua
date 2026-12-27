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
    ['master of beasts']='повелитель зверей',['head advisor']='главный советник',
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
    return 'из '..G.gen(bare(s))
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
local function competition(s)
    if s=='ceremony' then return 'Церемония' end
    if s=='procession' then return 'Шествие' end
    if s=='foot race' then return 'Состязание в беге' end
    if s=='story recital' then return 'Вечер сказаний' end
    if s=='wrestling competition' then return 'Состязание по борьбе' end
    if s=='dance' then return 'Танец' end
    if s=='musical performance' then return 'Музыкальное выступление' end
    if s=='poetry recital' then return 'Чтение стихов' end
    local a=s:match('^performance of (.+)$')
    if a then return 'Исполнение '..quote(a) end
    a=s:match('^recital of (.+)$')
    if a then return 'Чтение '..quote(a) end
    a=s:match('^(.+) throwing competition$')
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
        local val=G.item_name(s)
        if val then return val end
    end
    return (s:gsub('^хрусталь (.+)$','%1 из хрусталя'):gsub('^зелёное стекло (.+)$','%1 из зелёного стекла'):gsub('^прозрачное стекло (.+)$','%1 из прозрачного стекла'))
end
local months={spring='весны',summer='лета',autumn='осени',winter='зимы'}
local function date_part(s)
    local b,d,y=s:match('^(.-) in (the [a-z]+ ?[a-z]*) of (%d+)$')
    if b and G.d.whenl[d] then
        local season=d:gsub('^the early ',''):gsub('^the late ',''):gsub('^the mid','')
        local phase=d:find('early') and 'начало' or d:find('late') and 'конец' or 'середина'
        if months[season] then return b,phase..' '..months[season]..' '..y..' года',y end
        return b,y..' г.',y
    end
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
local function named_office(tail)
    local r,q=tail:match('^(.*) of (.-)$')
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
local function topic(s,short)
    local a,b,c,d,e,f
    local function who(x)return person(x,short)end
    local function lead(x)return actor(x,short)end
    local function target(x)return obj(x,short)end
    a,b,c,d,e=s:match('^(.-)trading of (.-) from (.-) to (.-) by (.+)$')
    if a then
        local how=({['favorable ']='Выгодная сделка',['unfavorable ']='Убыточная сделка',['disastrous ']='Разорительная сделка',['extremely favorable ']='Редкая удача в торговле'})[a] or 'Торговля'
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
    if a then return lead(a)..' и '..who(b)..' снова встречаются '..loc(c) end
    a,b,c=s:match('^(.-) mood of (.-) in (.+)$')
    if a then
        local mood=({fey='Творческий порыв',secretive='Загадочное настроение',possessed='Одержимость',
            fell='Мрачное наваждение',macabre='Зловещий замысел',strange='Странное настроение'})[a]
        if mood then return mood..'. '..lead(b)..' '..loc(c) end
    end
    a,b=s:match('^rampage of (.-) after failing to create an artifact in (.+)$')
    if a then return lead(a)..' впадает в буйство после неудачи с артефактом '..loc(b) end
    a,b,c=s:match('^(.-) of (.-) after failing to create an artifact in (.+)$')
    if a then
        local how=({insanity='теряет рассудок',melancholy='впадает в уныние',starkmad='сходит с ума'})[a]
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
        if short then return 'Подношение '..quote(a)..'. '..lead(b)..' и '..who(c) end
        return lead(b)..' преподносит '..quote(a)..' в дар. Получатель — '..who(c)..' ('..country(d)..')'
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
        local crime=({treason='измену',murder='убийство',theft='кражу',embezzlement='растрату',kidnapping='похищение',bribery='взяточничество'})[b] or b
        return 'Приговор за '..crime..'. '..lead(a)..' ('..country(c)..')'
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
    if a then return lead(b)..' берёт в ученики '..target(a)..' '..loc(c) end
    a,b,c=s:match('^entombment of (.-) in (.-) within (.+)$')
    if a then return 'Погребение. '..lead(a)..' обретает покой '..loc(b)..' ('..bare(c)..')' end
    a,b=s:match("^(.-)'s surprising of (.+)$")
    if a then return lead(a)..' застаёт врасплох '..target(b) end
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
    a,b,c,d=s:match('^wrongful conviction of (.-) for (.-) by (.-) and the corrupt (.+)$')
    if a then
        local crime=({treason='измену',murder='убийство',theft='кражу',embezzlement='растрату'})[b] or b
        if short then return 'Несправедливый приговор за '..crime..'. '..lead(a) end
        return 'Несправедливый приговор. За '..crime..' осуждают '..target(a)..' по вине '..quote(c)..'. В деле замешан '..who(d)
    end
    a,b,c,d=s:match('^(.-) held by (.-) in (.-) as part of (.+)$')
    if a then
        local tale=a:match('^story of (.+)$')
        if tale and short then return 'Сказание о событии «'..events(tale,true):gsub('^%d+ г%. ','')..'»' end
        local title=tale and ('Сказание «'..events(tale,true)..'»') or competition(a)
        if short then return title..' '..loc(c)..' ('..bare(d)..')' end
        return attributed(title..' на празднике '..quote(d),b,c,false)
    end
    a,b=s:match('^rise of (.-) as an enemy of (.+)$')
    if a then return lead(a)..' становится врагом '..G.gen(bare(b)) end
    a,b=s:match('^settling of (.-) in (.+)$')
    if a then return lead(a)..' селится '..loc(b) end
    for _,action in ipairs({{'appointment','Назначение'},{'ascension','Вступление в должность'},{'election','Выборы'},{'selection','Избрание'},{'removal','Снятие с должности'}}) do
        a,b=s:match('^'..action[1]..' of (.-) to the position of (.+)$')
        if not a then a,b=s:match('^'..action[1]..' of (.-) from the position of (.+)$') end
        if a then
            local role,group=named_office(b)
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
    if a then return G.cap(bare(c))..(a=='acceptance' and ' принимает ' or ' отклоняет ')..'мирное предложение '..G.gen(bare(b)) end
    a,b,c=s:match('^foundation of (.-) by (.-) of (.+)$')
    if a then return 'Основание поселения '..quote(a)..'. Основатели — '..bare(b)..' ('..bare(c)..')' end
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
    a,b,c,d,e=s:match('^theft of (.-) from (.-) by (.-) during (.-) at (.+)$')
    if a then
        local what=item(a)
        local what_event=bare(d):gsub('^(.-) Кража$',function(q)return G.cap(G.agree(G.uncap(q),2))..' кража' end)
        local extra=short and '' or '. Событие — '..what_event..(not b:find(e,1,true) and ' '..loc(e) or '')
        return lead(c)..' крадёт предмет «'..what..'» '..from(b)..extra
    end
    a,b,c,d,e=s:match('^theft of (.-) from (.-) by (.-) during (.-) in (.+)$')
    if a then
        d=bare(d):gsub('Rampage of the (.*)$','Набег'):gsub('Rampage','Набег')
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
    a,b=s:match('^scuffle between (.-) and (.+)$')
    if a then return 'Потасовка. '..lead(a)..' и '..who(b) end
    a,b=s:match('^escape of (.-) from (.-) after a punishing fight$')
    if a then return lead(a)..' ускользает от '..G.gen(who(b))..(short and '' or ' после тяжёлой схватки') end
    a,b=s:match("^escape of (.-) from (.-) despite the latter's wounds$")
    if a then return lead(a)..' спасается бегством. Позади остаётся раненый преследователь — '..who(b) end
    a,b,c=s:match('^attack on (.-) at (.-) by (.+)$')
    if a and not a:find(' of ',1,true) then return 'Атака. '..bare(c)..' против '..G.gen(bare(a))..' '..loc(b) end
    a,b,c=s:match('^attack by (.-) on (.-) in (.+)$')
    if a then return 'Войска '..G.gen(bare(a))..' нападают на '..quote(b)..' '..loc(c) end
    a,b,c,d=s:match('^attack on (.-) of (.-) at (.-) by (.+)$')
    if a then return G.cap(bare(d))..' атакует '..quote(a)..' ('..bare(b)..') '..loc(c) end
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
    local w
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
    w=topic(bare(text),short)
    if not w or w:find('[A-Za-z]') then return raw end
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
local function small(s,n,full)
    local v=full or events(s,false)
    if #v<=n then return v end
    v=events(s,true)
    if #v<=n then return v end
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
        return 'крадёт '..(G.cap(x)==x and quote(x) or G.place(x,true))
    end):gsub('по имени ',''):gsub('становится врагом ','против ')
    z=z:gsub('Потасовка%. ','Схватка. '):gsub('%. Победа — ',', победа — ')
    z=z:gsub('оставляет работу в заведении ','увольняется из '):gsub('присоединяются к группе ','примыкают к ')
    z=z:gsub(' при поддержке народа учреждает должность ',' учреждает пост '):gsub('осваивает профессию ','осваивает дело ')
    z=z:gsub('Члены объединения (.-) сообща учреждают должность ','Новый пост в %1 — ')
    z=z:gsub(' принимает мирное предложение ',' принимает мир от '):gsub(' отклоняет мирное предложение ',' отвергает мир от ')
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
    if #z>n then z=z:gsub(' — [^—«»]+$','') end
    if #z>n then
        if z:find(' крадёт ',1,true) then
            local theft=bare(date_part(G.clean(s))):match('^theft of (.-) from ')
            if theft then
                local what=item(theft)
                z=z:match('^(.- крадёт )')..(G.cap(what)==what and quote(what) or G.place(what,true))
            end
        end
        if z:find(' похищает ') or z:find(' пожирает ') then z=z:gsub(' из [^«»]+$','') end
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
        z=z:gsub('([^ ,%.«»]+) ([^ ,%.«»]+)',function(first,last)
            if G.uncap(first)~=first and G.uncap(last)~=last and #first>2 and #last>5
                and (last:match('ов[ау]?$') or last:match('ев[ау]?$') or last:match('ин[ау]?$')) then
                return first:sub(1,1)..'. '..last
            end
            return first..' '..last
        end)
    end
    if #z<12 then z=v end
    return limit(z,n)
end
local season_names={winter='Зима',spring='Весна',summer='Лето',autumn='Осень'}
local function compact(s,n,full)
    local v=small(s,n,full)
    local yr=v:match('^(%d+) г%. ')
    if not yr then return v end
    local phase,season,year=s:match(' in the ([a-z]+) ([a-z]+) of (%d+)$')
    if not phase then
        season,year=s:match(' in the mid([a-z]+) of (%d+)$')
        phase='mid'
    end
    if yr~=year or not months[season] or (phase~='early' and phase~='mid' and phase~='late') then return v end
    local when=phase=='early' and 'Начало' or phase=='late' and 'Конец' or 'Середина'
    local detail=when..' '..months[season]..' '..v
    if #detail<=n then return detail end
    local brief=season_names[season]..' '..v
    if #brief<=n then return brief end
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
    if not raw:find('[A-Za-z]') or #raw>4096 then return end
    local ent=seen[raw]
    if not ent then
        local val=events(raw,false)
        if val==raw then val=false end
        ent={text=val}
        seen[raw]=ent
    end
    if not ent.text then return end
    if ent.cap~=cap then
        ent.short=compact(raw,cap,ent.text)
        ent.cap=cap
    end
    q.print_name=ent.short
    q.list_name=ent.text
    q.simple_filter_name=G.lower(ent.text):gsub('ё','е')
end
local index,offset='',0
local function adapt(p)
    if not p.open then return end
    local start=math.max(p.scroll_position_choice-2,0)
    local n=#p.choice
    local cap=p.para_tex_width
    if cap<22 then cap=78 end
    for i=start,math.min(start+30,n-1) do row(p.choice[i],cap) end
    -- Search uses the source menu as well as the visible choices.
    -- Translate small portions to avoid pausing input on long histories.
    local total=#p.base_choice
    local stamp=table.concat({p.mode,p.relevant_choice,p.relevant_id,n,total,cap},'/')
    if stamp~=index then offset=0 index=stamp end
    local stop=math.min(offset+52,math.max(n,total))
    for i=offset,stop-1 do
        if i<n and (i<start or i>start+30) then row(p.choice[i],cap) end
        if i<total then row(p.base_choice[i],cap) end
    end
    offset=stop
end
return {event_title=events,event_short=compact,perform=adapt,perform_clear=function() seen={} index='' offset=0 end}
end

