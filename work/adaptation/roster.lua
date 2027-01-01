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
дварфийский ребёнок|дварфийский младенец|эльфийский ребёнок
гоблинский ребёнок|человеческий ребёнок|эльфийский младенец|гоблинский младенец|человеческий младенец
]]):gmatch('[^|\r\n]+') do add(line) end
-- A figure's occupational title can differ from their current weapon
-- profession. The old roster shortened MONSTER_SLAYER to "... на чудищ".
local hunts={
    ['monster slayer']='истребитель чудовищ',['убийца чудовищ']='истребитель чудовищ',
    ['охотник на монстров']='истребитель чудовищ',['охотник на чудищ']='истребитель чудовищ',
    ['охотница на монстров']='истребительница чудовищ',['охотница на чудищ']='истребительница чудовищ',
    ['истребитель чудовищ']='истребитель чудовищ',['истребительница чудовищ']='истребительница чудовищ',
    ['beast hunter']='охотник на чудовищ',['охотник на чудовищ']='охотник на чудовищ',
    ['охотница на чудовищ']='охотница на чудовищ',
}
local function hunting_role(raw,sex)
    local role=hunts[raw]
    if sex==0 then
        if role=='истребитель чудовищ' then return 'истребительница чудовищ' end
        if role=='охотник на чудовищ' then return 'охотница на чудовищ' end
    end
    return role
end
for role in pairs(hunts) do add(role) end
local prefixes={}
for s in pairs(roles) do
    for i=3,#s do
        local k=s:sub(1,i)
        if prefixes[k] and prefixes[k]~=s then prefixes[k]=true else prefixes[k]=s end
    end
end
-- A report can contain a title-cased profession after the citizen's name.
-- Limit case changes to the same known occupations as the on-screen roster.
function G.report_role(s)
    local low=G.lower(s)
    return hunts[low] or (roles[low] and low or nil)
end
local function parsed(s,detached)
    local prefix,name=s:match('^(.*, )([^,]+),?$')
    if not name and detached then prefix,name='',s:gsub(',$','') end
    if not name then return end
    local low=G.lower(name)
    if roles[low] then return prefix,hunts[low] or low end
    local head=low:match('^(.-)%.%.%.$')
    if not head then return end
    local role=prefixes[head]
    if role then return prefix,type(role)=='string' and (hunts[role] or role) or low end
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
-- The work detail grid has a separate 21-cell skill column. Leave every
-- unfamiliar title (including a truncated one) as the game supplied it.
local detail_skills={
    ['шахтёр']='Горное дело',['лесоруб']='Рубка леса',['рыбак']='Рыбалка',
    ['земледелец']='Земледелие',['каменотёс']='Тёска камня',['гравёр']='Гравировка',
}
local function detail_label(s)
    local grade,role=s:match('^(.+) ([^ ]+)$')
    local skill=role and detail_skills[G.lower(role)]
    if not skill then return end
    local label=G.rank_label(skill,grade)
    if label and #label<=21 then return label end
end
-- The workshop selector has a separate rank column. A title can contain
-- spaces both in the grade ("Высший мастер") and in the trade.
local function workshop_rank(title)
    local stone=title:match('^(.+) Резчик по камню$')
    if stone then return G.rank_label('Камнерез',stone) end
    local grade,role=title:match('^(.+) ([^ ]+)$')
    if grade and G.report_role(role) then return G.rank_label(G.cap(G.lower(role)),grade) end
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
        if official=='chief medical dwarf' then official=G.d.office[official] or official end
        if roles[official] and official:sub(1,#role-3)==role:sub(1,-4) then return official end
    end
    return role
end
-- Item sheets can name two different units. Expand only a recognised
-- profession in the visible caption, preserving personal names as written.
function G.item_person(s,person,limit,cut)
    if not person or person.custom_profession~='' then return s end
    local prefix,role=parsed(s,false)
    if not role and cut then prefix,role=parsed(s..'...',false) end
    if not role then return s end
    role=actual(role,person)
    role=hunting_role(role,person.sex) or role
    if role:find('%.%.%.$') or #prefix+#role>limit then return prefix:sub(1,-3) end
    return prefix..role
end
local races={['дварф']=true,['гоблин']=true,['эльф']=true,['человек']=true,['кобольд']=true}
local titles={
    ['молотодварф']='молотобоец',['мечедварф']='мечник',['копьедварф']='копейщик',
    ['булаводварф']='булавоносец',['топородварф']='топорщик',['арбалетодварф']='арбалетчик',
}
-- A saved sheet can still contain the former note below a translated
-- name. Restrict these aliases to the relationship line of each card.
local relation_notes={
    Lover='Возлюбленный',['Любовник']='Возлюбленный',['Любовница']='Возлюбленная',
    Spouse='Супруг',Companion='Спутник',Master='Мастер',Apprentice='Ученик',
    ['Former master']='Бывший наставник',['Former apprentice']='Бывший ученик',
    ['Pet owner']='Хозяин питомца',['Владелец домашнего животного']='Хозяин питомца',
    ['Considers killer']='Считает убийцей',['Считает наемным убийцей']='Считает убийцей',
    ['Considers violent']='Считает склонным к насилию',['Считает насильником']='Считает склонным к насилию',
    ['Considers psychotic']='Считает безумным',['Считает психом']='Считает безумным',
}
local feminine={['Давний знакомый']='Давняя знакомая',['Мимолётный знакомый']='Мимолётная знакомая',
    ['Друг']='Подруга',['Близкий друг']='Близкая подруга',['Друг детства']='Подруга детства',
    ['Супруг']='Супруга',['Возлюбленный']='Возлюбленная',['Спутник']='Спутница',
    ['Ученик']='Ученица',['Бывший ученик']='Бывшая ученица',['Бывший наставник']='Бывшая наставница',
    ['Мастер']='Наставница',['Хозяин питомца']='Хозяйка питомца',
    ['Коллега-художник']='Коллега-художница',['Коллега-учёный']='Коллега-учёная',
    ['Деловой соперник']='Деловая соперница',['Спортивный соперник']='Спортивная соперница',
    ['Считает безумным']='Считает безумной',['Считает склонным к насилию']='Считает склонной к насилию'}
-- Use the sex of the linked figure, never the active hero's. Leave custom
-- titles and professions without an established feminine form unchanged.
local female_role={
    ['связной']='связная',['повелитель подземелий']='повелительница подземелий',['чемпион']='чемпионка',
}
local female_race={['дварф']='дварфийка',['эльф']='эльфийка',['гоблин']='гоблинка',['человек']='женщина'}
local function relation(s,cap,sex)
    local name,role=s:match('^(.-), ([^,]+)$')
    if not name or not role then return end
    local key=G.lower(role)
    local kind,job=key:match('^([^ \t\r\n]+) (.+)$')
    if hunts[key] then role=hunting_role(key,sex)
    elseif sex==0 and female_role[key] then role=female_role[key]
    elseif roles[key] then role=key
    elseif titles[key] then role=titles[key]
    elseif kind and races[kind] and roles[job] then
        if hunts[job] and sex==0 then kind=female_race[kind] or kind end
        role=kind..'-'..(hunting_role(job,sex) or job)
    else return end
    local ru=name..', '..role
    if #ru<=cap then return ru end
    if #name<=cap and #role<=cap then return name,G.cap(role) end
end
local function adventure_heading(caption,person)
    local name,role=caption:match('^(.+), ([^,]+)$')
    if not role or role:find('%.%.%.$') then return end
    local old=G.lower(role)
    local label=hunting_role(old,person.sex) or G.adventure_title(df.profession[person.profession],old,person.sex)
    if label~=old and #name+2+#label<=46 then return name..', '..label end
end
-- The prayer names a deity by the meaning of its epithet. The relation
-- names the very same figure in its native language. Use the figure's
-- actual word slots for the second reading, never split a translated name.
local function deity_gloss(n,native)
    if not n or not n.has_name or n.nickname~='' or n.first_name=='' then return end
    local w=n.words
    if w[0]>=0 or w[1]>=0 or w[5]<0 then return end
    local first=G.cap(n.first_name)
    if native:sub(1,#first+1)~=first..' ' then return end
    local title=G.generated_name({has_name=true,words=w,parts_of_speech=n.parts_of_speech})
    if not title then return end
    local name=first..' '..title
    if #name<=36 and name~=native and not name:find('[a-zA-Z]') then return '«'..name..'»' end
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
        local sex=hf and hf.sex
        if sex~=0 and sex~=1 and un then sex=un.sex end
        if title and (not un or un.custom_profession=='') then
            local raw=title.value
            local old=text(x,y,39):gsub(' +$','')
            local name,more=relation(raw,38,sex)
            if not name and hf and old==raw and v.relation[index]==15 and text(x,y+1,8)=='Божество' then
                more=deity_gloss(hf.name,raw)
                if more then name=raw end
            end
            if old~='' and name and (old==raw or G.lower(raw):find(G.lower(old:gsub('%.%.%.$','')),1,true)==1) then
                if not more then paint(x,y,old,name)
                elseif y+2<h-4 and G.trim(text(x,y+2,38))=='' then
                    paint(x,y,old,name)
                    paint(x,y+2,'',more,x,y)
                end
            end
        end
        local note=text(x,y+1,36):gsub(' +$','')
        local base=relation_notes[note] or note
        local label=sex==0 and feminine[base] or base
        if base=='Мастер' and sex~=0 then label='Наставник' end
        if base=='Супруг' and sex~=0 and sex~=1 then label='Супруг или супруга' end
        if base=='Возлюбленный' and sex~=0 and sex~=1 then label='Любимый человек' end
        if label~=note and (#label<=#note or not text(x+#note,y+1,#label-#note):find('%S')) then
            paint(x,y+1,note,label)
        end
        index=index+1
    end
end
local room_needs={['кабинет']='Нужен', ['зал']='Нужен',
    ['столовая']='Нужна', ['спальня']='Нужна', ['гробница']='Нужна',
    ['жильё']='Нужно', ['покои']='Нужны', ['усыпальница']='Нужна'}
local function room_request(s)
    local name=s:match('^Потребности (.+)$')
    if not name then return end
    local noun=G.lower(name:match('[^ ]+$'))
    local need=room_needs[noun]
    if need then return need..' '..G.uncap(name) end
end
local function family_count(s)
    local count,kind=s:match('^(%d+) (.+)$')
    if not count then return end
    local words
    if kind=='дети' or kind=='children' then words={'ребёнок','ребёнка','детей'}
    elseif kind=='любовника' or kind=='lovers' then words={'возлюбленный','возлюбленных','возлюбленных'}
    else return end
    local n=tonumber(count)
    local k=n%10
    local index=n%100>=11 and n%100<=14 and 3 or k==1 and 1 or k>=2 and k<=4 and 2 or 3
    return count..' '..words[index]
end
-- The overview uses a translated family name, while Relations and the
-- citizens list use its native reading. Resolve the partner by the link
-- on the selected figure. Never search for a person by their first name.
local function partner(unit,old)
    if not unit or unit.hist_figure_id<0 then return end
    local gloss=old:match('^Пара: ([^ ]+ [^ ]+)$')
    if not gloss then return end
    local owner=df.historical_figure.find(unit.hist_figure_id)
    if not owner then return end
    local target
    for _,link in ipairs(owner.histfig_links) do
        if link._type==df.histfig_hf_link_loverst then
            if target then return end
            target=link.target_hf
        end
    end
    if not target or target<0 then return end
    local other=df.historical_figure.find(target)
    local n=other and other.name
    if G.name_style(n)~='family' or G.lower(gloss:match('^[^ ]+'))~=G.lower(n.first_name) then return end
    local native=dfhack.translation.translateName(n,false)
    if not native or native:find('[a-zA-Z]') or not native:match('^[^ ]+ [^ ]+$') then return end
    native=native:gsub('[^ %-]+',G.cap)
    if native==gloss or #native>24 then return end
    return 'Пара: '..native,'«'..gloss..'»'
end
-- These captions also occur as climate labels or descriptions of a
-- passing emotion. Only interpret them as traits in the Overview column.
local overview_traits={
    Temperate='Умеренность',Lustful='Сильное влечение',Hateful='Склонность к ненависти',
}
overview_traits['Умеренно']=overview_traits.Temperate
overview_traits['Любвеобильность']=overview_traits.Lustful
overview_traits['Легко ненавидит']=overview_traits.Hateful
local function overview(w,text,paint,fort,unit)
    local x=w-97
    for y=17,22 do
        local old=text(x+30,y,30):gsub(' +$','')
        local label=overview_traits[old]
        if label then paint(x+30,y,old,label) end
    end
    if fort then
        -- The sex icon is a separate tile following the newborn age.
        -- Require the isolated numeric field and enough blank space.
        local field=text(x,17,22)
        local pos=field:find('0 лет, ',1,true)
        if pos and pos<=4 and G.trim(field:sub(1,pos-1))=='' and G.trim(field:sub(pos+7))=='' then
            local symbol=dfhack.screen.readTile(x+pos+6,17,false)
            if symbol and (symbol.ch==11 or symbol.ch==12) then
                paint(x+pos-1,17,field:sub(pos,pos+13),'Меньше года '..string.char(symbol.ch))
            end
        end
    end
    for y=18,22 do
        if text(x,y,1):find('%d') then
            local old=text(x,y,30):gsub(' +$','')
            local label=family_count(old)
            if label then paint(x,y,old,label) end
        elseif fort and y<22 and text(x,y,6)=='Пара: ' and G.trim(text(x,y+1,30))=='' then
            local old=text(x,y,30):gsub(' +$','')
            local name,meaning=partner(unit,old)
            if name then
                paint(x,y,old,name)
                paint(x,y+1,'',meaning,x,y)
            end
        end
    end
    for y=24,30 do
        if text(x+30,y,1)=='П' then
            local old=text(x+30,y,35):gsub(' +$','')
            local label=room_request(old)
            if label then paint(x+30,y,old,label) end
        end
    end
    if fort then
        if text(x+30,31,10)=='Отряд: Нет' then paint(x+30,31,'Отряд: Нет','Нет отряда') end
        for y=32,36 do
            if text(x+30,y,1)==' ' then break end
            local old=text(x+30,y,29):gsub(' +$','')
            local grade=old:match('^(.-) Боец$')
            if grade then paint(x+30,y,old,G.rank_label('Ближний бой',grade)) end
        end
    end
end
-- Wound headings and their details scroll separately. Recognise only
-- genuine body labels and never extend a row into the scrollbar.
local function injuries(w,h,text,paint,adventure)
    local x=w-96
    for y=20,h-6 do
        local old=text(x,y,53):gsub(' +$','')
        local body,material,short
        if adventure then
            body,material,short=G.combat_wound_heading(old)
        else
            local part,tissue=old:match('^([^,]+), (.+)$')
            body,material=part and G.encounters.body(part),tissue
        end
        if body then
            local title=G.cap(body)..' — '
            if short and #title+#material>52 then material=short end
            local value=title..material
            if value~=old and #value<=52 then paint(x,y,old,value) end
        end
    end
end
local function current_job(x,y,text,paint,unit)
    -- "Fish" is a verb only in the current job slots. The stock counter
    -- and food filters deliberately keep the noun.
    if text(x,y,9)=='Рыба     ' then paint(x,y,'Рыба','Рыбачить')
    elseif unit then
        local old=G.trim(text(x,y,31))
        local value=G.fitting_job(old,unit.job.current_job)
        if value then paint(x,y,old,value) end
    end
end
-- For a handful of long material names, use a noun phrase for the product
-- rather than losing the material or the end of the item name.
local products={
    ['Сделать крупный самоцвет']='Крупный самоцвет',
    ['Сделать оружейную стойку']='Оружейная стойка',
    ['Сделать стойку для доспехов']='Стойка для доспехов',
    ['Выковать большой зубчатый диск']='Зубчатый диск',
    ['Выковать гигантское лезвие топора']='Лезвие секиры',
    ['Выковать грозный шип']='Грозный шип',
    ['Выковать боевой молот']='Боевой молот',
    ['Выковать боевой топор']='Боевой топор',
    ['Выковать валики для свитка']='Валики для свитка',
    ['Выковать гнездовой ящик']='Гнездовой ящик',
    ['Выковать игральную кость']='Игральная кость',
    ['Выковать книжный шкаф']='Книжный шкаф',
    ['Выковать короткий меч']='Короткий меч',
    ['Выковать ловушку для животных']='Звероловка',
    ['Выковать наконечник стрелы для баллисты']='Остриё для баллисты',
    ['Выковать огромный штопор']='Огромный штопор',
    ['Выковать пару ботинок']='Пара ботинок',
    ['Выковать пару латных рукавиц']='Латные рукавицы',
    ['Выковать секцию трубы']='Секция трубы',
    ['Выковать шипастый шар']='Шипастый шар',
    ['Собрать стрелу для баллисты']='Стрела для баллисты',
}
local function product_title(s)
    local product,material=s:match('^(.-)( из .+)$')
    if products[product] then return products[product]..material end
    local goods,inlay=s:match('^Инкрустировать (.+) (огранёнными самоцветами)$')
    if not goods then goods,inlay=s:match('^Инкрустировать (.+) (полированными камнями)$') end
    if goods then return G.cap(goods)..' с '..inlay end
    if s=='Выковать адамантиновый наконечник стрелы для баллисты' then
        return 'Адамантиновый наконечник стрелы для баллисты'
    end
    return (s:gsub(' ловушку для животных$',' звероловку'))
end
-- An active job has 17 text cells, then a gap of three cells before the
-- first job button. Keep at least one cell of that gap and use at most
-- the three rows belonging to this citizen. Keep short noun phrases together.
local function resident_lines(value,width)
    if not value or width<17 or value:find('[a-zA-Z]') then return end
    local lines=G.wrap(value,17)
    if #lines<=2 then return lines end
    lines=G.wrap(value,width)
    if #lines>3 and value:find('^Изготовить ') then
        value=value:gsub('^Изготовить ','Сделать ')
        lines=G.wrap(value,width)
    end
    if #lines>3 then lines=G.wrap(product_title(value),width) end
    if #lines<=3 then return lines end
end
local function resident_job(list,y,text,paint)
    local x=50
    local old=G.trim(text(x,y,17))
    local fitting=old=='Построить здание' or old=='Снести здание'
    if not fitting and old:sub(-3)~='...' then return end
    local idx=list.scroll+(y-13)//3
    if idx<0 or idx>=#list.children then return end
    local gui=dfhack.gui
    local row=gui.getWidget(list,idx)
    if not row or row.flag.whole~=7 or row.rect.y1~=y-1 or row.rect.y2~=y+1 then return end
    local field=gui.getWidget(row,4,0)
    local buttons=gui.getWidget(row,4,1)
    if not field or not buttons or not df.widget_text_truncated:is_instance(field)
        or field.rect.x1~=x or field.rect.y1~=y or field.str~=old then return end
    local value
    if fitting then
        local name=gui.getWidget(row,1)
        if not name or not df.widget_unit_name:is_instance(name) or not name.u then return end
        value=G.fitting_job(old,name.u.job.current_job)
    else
        -- Many different orders start with the same "Изготовить: ro...".
        -- Read the actual widget in the filtered and sorted list.
        local full=field.original_str
        if full:sub(1,#old-3)~=old:sub(1,-4) then return end
        value=G.shop_order(full) or G.report_job(full)
    end
    local width=math.min(19,buttons.rect.x1-x-1)
    local lines=resident_lines(value,width)
    if not lines then return end
    local start=#lines==3 and y-1 or y
    for i=1,#lines do
        local at=start+i-1
        if at~=y and G.trim(text(x,at,width))~='' then return end
    end
    for i,label in ipairs(lines) do
        local at=start+i-1
        paint(x,at,at==y and old or '',label,x,y)
    end
end
-- DF uses "Background" for both a character biography and a symbol's
-- second colour. The same symbol picker opens at different positions
-- for a burrow, a work detail and a squad.
local detail_x,detail_y
local function symbol_picker(w,h,text,paint)
    local function legend(x,y,heading)
        if x<0 or y>=h or x+1+#heading>w then return end
        if text(x+1,y-14,#heading)==heading and text(x,y,4)=='Знак' then
            if text(x+11,y,9)=='Биография' then paint(x+11,y,'Биография','   Фон') end
            return true
        end
    end
    if legend(10,29,'Выберите обозначение участка.') or legend(w-62,37,'Выбрать знак отряда.') then return end
    local title='Выбрать знак бригады.'
    if detail_x and legend(detail_x,detail_y,title) then return end
    for y=0,h-15 do
        local start=text(0,y,w):find(title,1,true)
        if start and legend(start-2,y+14,title) then
            detail_x,detail_y=start-2,y+14
            return
        end
    end
end
local function draw(mi,scr,w,h,text,paint)
    if mi.help.open then return end
    local function focus(s) return dfhack.gui.matchFocusString('dwarfmode/'..s,scr) end
    if focus('CustomSymbol') then
        symbol_picker(w,h,text,paint)
        return
    end
    if w<132 or h<39 then return end
    -- A sex indicator is a separate font symbol (11/12), not normal
    -- whitespace. Keep it when reflowing an animal name in a narrow cell.
    local function pet(x,y,limit,livestock)
        local old=text(x,y,limit)
        local name,tail=old:match('^([^,]+),   (%(.*)$')
        if not name or not G.lower(tail):find('^%(руч') then return false end
        local kind,adj,dom=animal(name)
        if not kind then return false end
        local marker=x+#name+2
        local a=dfhack.screen.readTile(marker,y,false)
        if not a or (a.ch~=11 and a.ch~=12) then return false end
        local val=G.cap(kind)..' '..string.char(a.ch)..' ('..adj..')'
        if #val>limit then return false end
        local sub=text(x+1,y+1,limit-1)
        local status=G.trim(sub)
        local s2='Без хозяина'
        if status=='Требуется пастбище' then s2=s2..'. Нужно пастбище'
        elseif status~='' then return false end
        if #s2>limit-1 then return false end
        -- An empty second line takes its colour from the original sex marker.
        if status=='' then paint(x+1,y+1,'',s2,marker,y)
        else paint(x+1,y+1,status,s2) end
        paint(x,y,old,val)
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
        -- A wide office list already fits the entire title in both
        -- columns. Keep distinct occupations, just as on narrow screens.
        if heading and not original:find('%.%.%.$') then
            local prefix,role=parsed(original,false)
            if role and G.lower(heading)==role then
                paint(x,y,original,prefix:sub(1,-3))
                return
            end
        end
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
                    paint(x,y,original,prefix:sub(1,-3))
                    paint(x,y+1,'',G.cap(role),x,y)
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
            local fort=focus('ViewSheets/UNIT')
            if who and who.custom_profession=='' then
                local x=w-84
                local caption=G.trim(text(x,6,53))
                local pet_title=fort and not who.name.has_name and nameplate(caption)
                local hero_title=not fort and adventure_heading(caption,who)
                if pet_title and #pet_title<=53 then
                    paint(x,6,caption,pet_title)
                elseif hero_title then
                    paint(x,6,caption,hero_title)
                else
                    row(x,6,46,false,false,nil,who)
                end
                -- Some offices also appear on a separate line below the
                -- gloss. Match the role in the header before changing case.
                if fort and who.name.has_name then
                    local role=G.trim(text(x,8,50))
                    if role~='' and G.lower(caption:sub(-#role-2))==', '..G.lower(role) then
                        row(x,8,50,true,false)
                    end
                end
            end
            if fort then current_job(w-84,9,text,paint,who) end
            if focus('ViewSheets/UNIT/Overview') or dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Overview',scr) then
                overview(w,text,paint,fort,who)
            elseif focus('ViewSheets/UNIT/Health/Wounds') or dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Health/Wounds',scr) then
                injuries(w,h,text,paint,not fort)
            end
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
        local residents=text(7,7,6)=='Жители' and text(34,10,4)=='Роль'
        local list=residents and dfhack.gui.getWidget(mi.info.creatures,0,0,0,0,1)
        if list and not df.widget_scroll_rows:is_instance(list) then list=nil end
        for y=13,h-6,3 do
            if not pet(11,y,31,true) then
                row(11,y,31,false,false)
                row(11,y+1,31,true,false)
                if residents then current_job(50,y,text,paint) end
                if list then resident_job(list,y,text,paint) end
            end
        end
    elseif mi.info.open and focus('Info/LABOR/WORK_DETAILS/Default') and text(47,19,3)=='Имя' then
        for y=22,h-6,3 do
            row(42,y,30,false,false)
            row(42,y+1,30,true,false)
            local old=G.trim(text(73,y,21))
            local label=detail_label(old)
            if label then paint(73,y,old,label) end
        end
    elseif mi.info.open and focus('Info/ADMINISTRATORS/Candidates') then
        local a=mi.info.administrators
        local column=63+(w-160)//2
        for y=9,h-6,3 do
            local i=a.scroll_position_candidate+(y-9)//3
            if i>=#a.candidate then break end
            local u=a.candidate[i].un
            if u and u.custom_profession=='' then row(13,y,48,false,false) end
            if u then
                -- A candidate can have multiple rows of relevant skills.
                -- Do not overwrite separators or adjacent character names.
                for j=y-1,y+1 do
                    for x=column,w-21,22 do
                        local old=text(x,j,20):gsub(' +$','')
                        local value=G.candidate_skill(old)
                        if value then paint(x,j,old,value) end
                    end
                end
            end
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
        -- The worker column has 30 cells and one free line before the
        -- next job. Resolve a clipped profession against this row's worker.
        local jobs=mi.info.jobs
        for y=9,h-6,3 do
            local i=jobs.scroll_position_cri_job+(y-9)//3
            if i>=#jobs.cri_job then break end
            local job=i>=0 and jobs.cri_job[i].jb
            local u=job and dfhack.job.getWorker(job)
            if u and u.custom_profession=='' then row(57,y,30,false,true,nil,u) end
        end
    end
    if focus('UnitSelector') then
        local x=mi.unit_selector.rect.x1+6
        local cage=focus('UnitSelector/ZONE_PEN_ASSIGNMENT') or focus('UnitSelector/ZONE_PIT_ASSIGNMENT')
        local narrow=focus('UnitSelector/SQUAD_FILL_POSITION') or focus('UnitSelector/BURROW_ASSIGNMENT')
        local workshop=focus('UnitSelector/WORKER_ASSIGNMENT')
        local limit=narrow and 30 or 54
        if x>0 and x+limit<w then
            for y=mi.unit_selector.rect.y1+4,h-6,3 do
                if cage then pet(x,y,29,false)
                else row(x,y,limit,false,false) row(x,y+1,limit,true,false) end
                if workshop then
                    local title=G.trim(text(x+31,y,23))
                    local value=workshop_rank(title)
                    if value and #value<=23 then paint(x+31,y,title,value) end
                end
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
        if s:match('^Выберите вагонетку для маршрута № %d+%.$') then return end
        local route=s:match('^Choose a vehicle for (.+)%.$')
            or s:match('^Выберите вагонетку для маршрута «(.+)»%.$')
            or s:match('^Выберите вагонетку для линии «(.+)»%.$')
            or s:match('^Выберите вагонетку для «(.+)»%.$')
            or s:match('^Выберите вагонетку для (.+)%.$')
        if route then
            local n=route:match('^Маршрут (%d+)$')
            local target=n and '№ '..n or '«'..route..'»'
            local value='Выберите вагонетку для маршрута '..target..'.'
            if #value>52 then value='Вагонетка для «'..route..'»' end
            if #value<=52 then paint(62,6,s,value) end
        end
    end
end
return {roster_draw=draw,roster_normal=normalized,roster_animal=nameplate,headcount=headcount,relation_label=relation,
    room_request=room_request,family_count=family_count,detail_label=detail_label,resident_lines=resident_lines}
end
