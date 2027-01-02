-- Translate temporary menu labels. Never rewrite a saved conversation.
return function(G)
-- The native templates combine a job in the nominative with an
-- organisation name. Keep the name as written in the world.
local roles={
    ['исполнитель']={'артиста','артистом'},['артист']={'артиста','артистом'},
    ['истребитель чудовищ']={'истребителя чудовищ','истребителем чудовищ'},
    ['охотник на чудовищ']={'охотника на чудовищ','охотником на чудовищ'},
    ['трактирщик']={'трактирщика','трактирщиком'},['писец']={'писца','писцом'},
    ['учёный']={'учёного','учёным'},['наёмник']={'наёмника','наёмником'},
    ['хирург']={'хирурга','хирургом'},['врач']={'врача','врачом'},
    ['костоправ']={'костоправа','костоправом'},['диагност']={'диагноста','диагностом'},
    ['стражник']={'стражника','стражником'},['разведчик']={'разведчика','разведчиком'},
    ['солдат']={'солдата','солдатом'},['гонец']={'гонца','гонцом'},
    ['леди']={'леди','леди'},
}
local job_en={performer='артист',scribe='писец',scholar='учёный',mercenary='наёмник',
    ['holy cave']='священная пещера',['holy mucus']='священная слизь',
    ['sacred lark']=G.d.office['священный lark'] or 'священный жаворонок',
    ['tavern keeper']='трактирщик',['monster slayer']='истребитель чудовищ',['beast hunter']='охотник на чудовищ',
    ['охотник на монстров']='истребитель чудовищ',['убийца чудовищ']='истребитель чудовищ',
    doctor='врач',surgeon='хирург',diagnostician='диагност',['bone doctor']='костоправ',
    guard='стражник',scout='разведчик',soldier='солдат',messenger='гонец'}
-- Some titles have no paradigm in the older phrase packs. Use these
-- forms only for a recognised role, never for a name with the same ending.
local regular={}
for _,role in ipairs({
    'солдат','священник','спутник','проводник','лавочник','пленник','командир','гражданин','артист','некромант',
    'мальчик','счетовод','сын','племянник','кузен','внук','супруг','супруга','глава','архидруид','архитектор',
    'костоправ','диагност','музыкант','переводчик','исполнитель','инкрустатор','архивариус','законник','расчётчик',
    'гончар','каменотёс','камнетёс','металлург','управитель','житель','посетитель','посредник','представитель',
    'послушник','ученик','плавильщик','переплётчик','восковщик','насосчик','давильщик','добытчик',
    'зашиватель','глазуровщик','бумажник','коробейник','щелочник','холостильщик','поташник','красильщик',
    'аббат','аббатиса','художник','сенешаль','сержант','губернатор','писатель','декан','делопроизводитель',
    'распорядитель','обвинитель','оратор','повелитель','гость','вожак','предводительница',
}) do regular[role]=true end
local forms={
    ['графиня']={'графиня','графини','графине','графиню','графиней','графине'},
    ['герцогиня']={'герцогиня','герцогини','герцогине','герцогиню','герцогиней','герцогине'},
    ['предводитель']={'предводитель','предводителя','предводителю','предводителя','предводителем','предводителе'},
    ['мужчина']={'мужчина','мужчины','мужчине','мужчину','мужчиной','мужчине'},
    ['девочка']={'девочка','девочки','девочке','девочку','девочкой','девочке'},
    ['священнослужительница']={'священнослужительница','священнослужительницы','священнослужительнице',
        'священнослужительницу','священнослужительницей','священнослужительнице'},
    ['глава гильдии']={'глава гильдии','главы гильдии','главе гильдии','главу гильдии','главой гильдии','главе гильдии'},
    ['супруга короля']={'супруга короля','супруги короля','супруге короля','супругу короля','супругой короля','супруге короля'},
    ['супруг королевы']={'супруг королевы','супруга королевы','супругу королевы','супруга королевы','супругом королевы','супруге королевы'},
    ['дочь']={'дочь','дочери','дочери','дочь','дочерью','дочери'},
    ['жена']={'жена','жены','жене','жену','женой','жене'},
    ['родитель']={'родитель','родителя','родителю','родителя','родителем','родителе'},
    ['близкий родственник']={'близкий родственник','близкого родственника','близкому родственнику',
        'близкого родственника','близким родственником','близком родственнике'},
    ['сводный брат']={'сводный брат','сводного брата','сводному брату','сводного брата','сводным братом','сводном брате'},
    ['сводная сестра']={'сводная сестра','сводной сестры','сводной сестре','сводную сестру','сводной сестрой','сводной сестре'},
    ['двоюродный брат']={'двоюродный брат','двоюродного брата','двоюродному брату',
        'двоюродного брата','двоюродным братом','двоюродном брате'},
    ['двоюродная сестра']={'двоюродная сестра','двоюродной сестры','двоюродной сестре',
        'двоюродную сестру','двоюродной сестрой','двоюродной сестре'},
    ['борец']={'борец','борца','борцу','борца','борцом','борце'},
    ['хлыстобоец']={'хлыстобоец','хлыстобойца','хлыстобойцу','хлыстобойца','хлыстобойцом','хлыстобойце'},
    ['новобранец']={'новобранец','новобранца','новобранцу','новобранца','новобранцем','новобранце'},
    ['управленец']={'управленец','управленца','управленцу','управленца','управленцем','управленце'},
    ['секироносец']={'секироносец','секироносца','секироносцу','секироносца','секироносцем','секироносце'},
    ['стрелок']={'стрелок','стрелка','стрелку','стрелка','стрелком','стрелке'},
    ['главарь']={'главарь','главаря','главарю','главаря','главарём','главаре'},
    ['стригаль']={'стригаль','стригаля','стригалю','стригаля','стригалём','стригале'},
    ['подмастерье']={'подмастерье','подмастерья','подмастерью','подмастерья','подмастерьем','подмастерье'},
    ['связной']={'связной','связного','связному','связного','связным','связном'},
    ['ополчение']={'ополчение','ополчения','ополчению','ополчение','ополчением','ополчении'},
    ['мастер-вор']={'мастер-вор','мастера-вора','мастеру-вору','мастера-вора','мастером-вором','мастере-воре'},
    ['ночное существо']={'ночное существо','ночного существа','ночному существу','ночное существо','ночным существом','ночном существе'},
    ['истребитель чудовищ']={'истребитель чудовищ','истребителя чудовищ','истребителю чудовищ',
        'истребителя чудовищ','истребителем чудовищ','истребителе чудовищ'},
    ['охотник на чудовищ']={'охотник на чудовищ','охотника на чудовищ','охотнику на чудовищ',
        'охотника на чудовищ','охотником на чудовищ','охотнике на чудовищ'},
}
for _,stem in ipairs({'бабушк','дедушк','внучк','племянниц','подруг'}) do
    local gen=stem=='племянниц' and 'ы' or 'и'
    forms[stem..'а']={stem..'а',stem..gen,stem..'е',stem..'у',stem..'ой',stem..'е'}
end
-- Certain offices are named after an object or an idea. Keep the title
-- intact and inflect the bearer when the speaker or addressee is a person.
local ceremonial={}
for _,title in ipairs({'absolute clash','absolute hedge','exalted ace','first intricacy','high tangle',
    'highest truth','holiest dress','holy beginning','holy cave','holy mucus','most exalted clout','most exalted saturninity',
    'sacred grove','sacred healing','sacred lark','sacred seed','sacred stance','sacred tome'}) do
    local name=G.terms.occupation[title] or G.d.office[title] or job_en[title]
    if name then ceremonial[name]=' титула «'..G.cap(name)..'»' end
end
job_en['священный lark']=job_en['sacred lark']
local function role_form(role,c)
    if ceremonial[role] then return G.generated_person_case('носитель',false,c)..ceremonial[role] end
    local value=G.inflect(role,c)
    if c==1 or value~=role or G.cases[role] then return value end
    if forms[role] then return forms[role][c] end
    local head,rest=role:match('^([^ ]+)( .+)$')
    if head and forms[head] then return forms[head][c]..rest end
    if regular[head or role] then
        local word=G.generated_person_case(head or role,false,c)
        if word then return word..(rest or '') end
    end
    return role
end
for _,job in ipairs({'осадный инженер','осадный расчётчик','духовой стрелок','элитный борец','забывчивый стражник'}) do
    local adj,noun=job:match('^(.+) (.+)$')
    local parts={job}
    for c,ending in ipairs({'','ого','ому','ого','ым','ом'}) do
        if c>1 then parts[c]=adj:sub(1,-3)..ending..' '..role_form(noun,c) end
    end
    forms[job]=parts
end
local function feminine(role)
    local head=role:match('^[^ ]+')
    if head=='его' or head=='её' or head=='их' then head=role:match('^[^ ]+ ([^ ]+)') or head end
    if head=='дядя' or head=='дедушка' then return false end
    return head=='леди' or head=='дочь' or head=='мать' or (head:find('[ая]$') and head~='староста' and head~='мужчина'
        and head~='глава' and head~='старейшина')
end
local function position(title)
    if not title or title~=G.uncap(title) then return end
    local key=G.lower(title)
    local role=job_en[key] or G.terms.occupation[key] or G.d.office[key] or G.d.profession[key] or key
    if roles[role] then return roles[role],role end
    if ceremonial[role] or G.d.office[key] or G.d.profession[key] or G.terms.occupation[key]
        or (G.encounters and not G.personal(key,1) and G.encounters.actor(key,1)==key) then
        local gen,inst=role_form(role,2),role_form(role,5)
        if gen~=role and inst~=role then return {gen,inst},role_form(role,1) end
    end
end
local function service(s,ask,short)
    local title,company=s:match('^(.-) for (.+)$')
    if not title then title,company=s:match('^(.-) для (.+)$') end
    if not title then return end
    local job,role=position(title)
    company=company:gsub('^[Tt]he ','')
    local group='«'..(company:match('^«([^«»]+)»$') or company:match('^"([^"]+)"$') or company)..'»'
    if not job then
        if title:find('[A-Za-z]') then return end
        if ask then return 'Предложить свои услуги — '..title..' ('..group..')' end
        return 'Возьмёте меня на службу? Моя профессия — '..title..' ('..group..').'
    end
    if role=='ополчение' then
        if ask then return 'Попросить принять в ополчение '..group end
        if short then return 'Примете меня в ополчение '..group..'?' end
        return 'Хочу вступить в ополчение '..group..'. Примете меня?'
    end
    local rank=role:match('^носитель титула (.+)$')
    if rank then
        if ask then return 'Попросить титул '..rank..' в организации '..group end
        if short then return 'Даруете мне титул '..rank..' в '..group..'?' end
        return 'Хочу носить титул '..rank..' в организации '..group..'. Примете меня?'
    end
    if ask then return 'Попросить должность '..job[1]..' в организации '..group end
    if short then return 'Примете меня '..job[2]..' в '..group..'?' end
    return 'Хочу служить '..job[2]..' в организации '..group..'. Примете меня?'
end
-- A capitalised Hunter may be a name. Only look up common nouns in
-- actor slots, after removing an article and checking the initial.
local races={goblin='гоблин',dwarf='дварф',human='человек',elf='эльф',kobold='кобольд',gorlak='горлак'}
local people={warrior='воин',smith='кузнец',child='ребёнок',friend='друг',innkeeper='трактирщик',
    man='мужчина',woman='женщина',boy='мальчик',girl='девочка',
    ['queen-consort']='супруга короля',['king-consort']='супруг королевы',
    companion='спутник',guide='проводник',shopkeeper='лавочник',traveler='странник',prisoner='пленник',
    peasant='крестьянин',elder='старейшина',master='мастер',monster='чудовище',beast='зверь',
    dragon='дракон',troll='тролль',enemy='враг',necromancer='некромант',creature='существо',
    ['night creature']='ночное существо',
    ['monster slayer']=job_en['monster slayer'],['beast hunter']=job_en['beast hunter']}
local places={fortress='крепость',town='город',city='город',village='деревня',tavern='таверна',
    castle='замок',settlement='поселение',tower='башня',camp='лагерь',shrine='святилище',
    capital='столица',outpost='аванпост',metropolis='метрополия',hamlet='селение',fort='крепость',
    ['forest retreat']='лесное убежище',['пригорок']='пригорок',['городок']='городок',['деревушка']='деревушка',
    temple='храм',market='рынок',shop='мастерская',inn='трактир',well='колодец',bridge='мост',library='библиотека',
    monastery='монастырь',mine='шахта',cave='пещера',forest='лес',river='река',citadel='цитадель',
    keep='крепость',cottage='коттедж',house='дом',['great tower']='большая башня',['mead hall']='медовый зал',
    ['dark tower']='тёмная башня',['темная башня']='тёмная башня',['great keep']='большая крепость',
    dungeon='подземелье',tomb='гробница',catacombs='катакомбы',sewers='канализация',spire='вершина',
    guildhall='зал гильдии',hospital='госпиталь',dormitory='общежитие',establishment='заведение',hall='зал',
    treasury='сокровищница',['counting house']='счётный двор',['throne room']='тронный зал',
    tree='дерево',vault='убежище',['ancient vault']='древнее убежище',
}
-- L10444-71 use the same destinations as the map and its signs.
-- Legacy labels are local to directions, not the general job vocabulary.
for raw,name in pairs(G.d.trade_site or {}) do places[raw]=name end
local site_cases={
    ['катакомбы']={'катакомбы','катакомб','катакомбам','катакомбы','катакомбами','катакомбах'},
    ['канализация']={'канализация','канализации','канализации','канализацию','канализацией','канализации'},
    ['госпиталь']={'госпиталь','госпиталя','госпиталю','госпиталь','госпиталем','госпитале'},
    ['общежитие']={'общежитие','общежития','общежитию','общежитие','общежитием','общежитии'},
    ['заведение']={'заведение','заведения','заведению','заведение','заведением','заведении'},
    ['сокровищница']={'сокровищница','сокровищницы','сокровищнице','сокровищницу','сокровищницей','сокровищнице'},
    ['счётный двор']={'счётный двор','счётного двора','счётному двору','счётный двор','счётным двором','счётном дворе'},
    ['тронный зал']={'тронный зал','тронного зала','тронному залу','тронный зал','тронным залом','тронном зале'},
    ['коттедж']={'коттедж','коттеджа','коттеджу','коттедж','коттеджем','коттедже'},
    ['медовый зал']={'медовый зал','медового зала','медовому залу','медовый зал','медовым залом','медовом зале'},
    ['лавка']={'лавка','лавки','лавке','лавку','лавкой','лавке'},
    ['склад']={'склад','склада','складу','склад','складом','складе'},
    ['холмик']={'холмик','холмика','холмику','холмик','холмиком','холмике'},
    ['пригорок']={'пригорок','пригорка','пригорку','пригорок','пригорком','пригорке'},
    ['столица']={'столица','столицы','столице','столицу','столицей','столице'},
    ['аванпост']={'аванпост','аванпоста','аванпосту','аванпост','аванпостом','аванпосте'},
    ['метрополия']={'метрополия','метрополии','метрополии','метрополию','метрополией','метрополии'},
    ['деревушка']={'деревушка','деревушки','деревушке','деревушку','деревушкой','деревушке'},
    ['селение']={'селение','селения','селению','селение','селением','селении'},
    ['лесное убежище']={'лесное убежище','лесного убежища','лесному убежищу',
        'лесное убежище','лесным убежищем','лесном убежище'},
    ['заброшенная лавка']={'заброшенная лавка','заброшенной лавки','заброшенной лавке',
        'заброшенную лавку','заброшенной лавкой','заброшенной лавке'},
    ['кожевенная лавка']={'кожевенная лавка','кожевенной лавки','кожевенной лавке',
        'кожевенную лавку','кожевенной лавкой','кожевенной лавке'},
    ['мясной рынок']={'мясной рынок','мясного рынка','мясному рынку','мясной рынок','мясным рынком','мясном рынке'},
}
local function site_form(site,c)
    if site_cases[site] then return site_cases[site][c] end
    local noun,title=site:match('^(.+)( «[^«»]+»)$')
    if noun and places[noun] then return site_form(noun,c)..title end
    local head,tail=site:match('^([^ ]+)( .+)$')
    if head=='святилище' then return G.inflect(head,c)..tail end
    if site_cases[head] then return site_cases[head][c]..tail end
    return G.inflect(site,c)
end
G.adventure_site_form=site_form
local valuables={treasure='сокровище',artifact='артефакт'}
local family={father='отец',mother='мать',brother='брат',sister='сестра',son='сын',daughter='дочь',
    parent='родитель',child='ребёнок',husband='муж',wife='жена',spouse='супруг',uncle='дядя',aunt='тётя',
    grandfather='дедушка',grandmother='бабушка',nephew='племянник',niece='племянница',['кузен']='кузен',
    ['двоюродный брат']='двоюродный брат',['двоюродная сестра']='двоюродная сестра',
    grandson='внук',granddaughter='внучка',['half-brother']='сводный брат',['half-sister']='сводная сестра',
    friend='друг',['близкий родственник']='близкий родственник'}
-- Some relationship names do not specify sex. Never infer it from a name.
local kin_pair={sibling={'брат','сестра'},['half-sibling']={'сводный брат','сводная сестра'},
    grandparent={'дедушка','бабушка'},grandchild={'внук','внучка'},cousin={'двоюродный брат','двоюродная сестра'}}
kin_pair['брат или сестра']=kin_pair.sibling
kin_pair['сводный брат или сестра']=kin_pair['half-sibling']
kin_pair['дедушка/бабушка']=kin_pair.grandparent
kin_pair['дедушка или бабушка']=kin_pair.grandparent
kin_pair['внук или внучка']=kin_pair.grandchild
kin_pair['двоюродный брат или сестра']=kin_pair.cousin
local owners={my='my',your='your',his='his',her='her',their='their',our='our',
    ['мой']='my',['моя']='my',['ваш']='your',['ваша']='your',['наш']='our',['наша']='our',
    ['его']='his',['её']='her',['их']='their'}
local function include_native(t)
    local names={}
    for _,v in pairs(t) do names[v]=true end
    for name in pairs(names) do t[name]=name end
end
include_native(races)
include_native(people)
include_native(places)
include_native(valuables)
include_native(family)
local function kin_form(kin,c,owner)
    local pair=kin_pair[kin]
    if pair then return kin_form(pair[1],c,owner)..' или '..kin_form(pair[2],c,owner) end
    local noun=family[kin]
    if not noun then return end
    if not owner then return role_form(noun,c) end
    local g=feminine(noun) and 2 or 1
    -- Unlike equipment, male relatives are animate in the accusative.
    local pronoun=G.possessive(owner,g,c==4 and g==1 and 2 or c)
    return pronoun..' '..role_form(noun,c)
end
-- Inventory reports also refer to relatives whose sex is unspecified.
function G.paired_relative(kin,c,owner)
    if kin_pair[kin] then return kin_form(kin,c,owner) end
end
local function relative(s,c,reflexive)
    local owner,kin=s:match('^([^ ]+) (.+)$')
    owner=owners[owner]
    if owner then return kin_form(kin,c,owner==reflexive and 'self' or owner) end
end
local function bare(s)
    return (s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function uncertain_kin(s)
    local key=bare(s)
    local owner,kin=key:match('^([^ ]+) (.+)$')
    return kin_pair[key] or owner and owners[G.uncap(owner)] and kin_pair[kin]
end
-- Both the command and its argument may be translated by the game.
-- The final three fields select a job form, militia membership or a title.
local job_topics={
    {"Ask to become ",'Попросить стать ','Попросить разрешения стать ',2,
        'Попросить разрешения вступить в ополчение','Попросить титул '},
    {"Invite listener to become ",'Предложить стать ','Предложить собеседнику стать ',2,
        'Предложить собеседнику вступить в ополчение','Предложить собеседнику принять титул '},
    {"Revoke listener's status as ",'Лишить собеседника статуса ','Лишить собеседника статуса ',1,
        'Исключить собеседника из ополчения','Лишить собеседника титула '},
    {"Accept as ",'Принять в качестве ','Принять на должность ',1,
        'Принять в ополчение','Пожаловать титул '},
    {"Refuse request to become ",'Отклонить просьбу стать ','Отклонить просьбу о назначении на должность ',1,
        'Отклонить просьбу о вступлении в ополчение','Отклонить просьбу о присвоении титула '},
    {"Accept invitation to become ",'Принять приглашение стать ','Принять приглашение стать ',2,
        'Принять приглашение в ополчение','Принять титул '},
    {"Refuse invitation to become ",'Отклонить предложение стать ','Отказаться от предложения стать ',2,
        'Отказаться от приглашения в ополчение','Отказаться от титула '},
    {"Offer listener your position as ",'Предложить должность ','Предложить собеседнику свою должность ',1,
        'Предложить собеседнику своё место в ополчении','Предложить собеседнику свой титул '},
    {"Give report pertaining to service as ",'Отчитаться о службе в должности ','Отчитаться о службе в должности ',1,
        'Отчитаться о службе в ополчении','Отчитаться о службе как носитель титула '},
    {"Request duty or advice pertaining to service as ",'Попросить поручения или совета по службе в должности ','Запросить задание или совет по службе в должности ',1,
        'Запросить задание или совет по службе в ополчении','Запросить задание или совет как носитель титула '},
    {"Ask to be made ",'Попросить о назначении ','Попросить должность ',1,
        'Попросить принять в ополчение','Попросить титул '},
    {"Refuse listener work as ",'Отказать в работе в качестве ','Отказать в приёме на должность ',1,
        'Отказать в приёме в ополчение','Отказать в присвоении титула '},
    {"Grant listener work as ",'Предложить работу в качестве ','Нанять собеседника ',2,
        'Принять собеседника в ополчение','Пожаловать собеседнику титул '},
}
local function split_prompt(text,topics,localized)
    for _,entry in ipairs(topics) do
        for i=1,localized and 3 or 2 do
            local prefix=entry[i]
            if text:sub(1,#prefix)==prefix then
                return entry,text:sub(#prefix+1)
            end
        end
    end
end
local function office_topic(text)
    local entry,name=split_prompt(text,job_topics)
    if not entry then return end
    name=bare(name)
    if entry[1]=='Ask to be made ' and (name:find(' for ',1,true) or name:find(' для ',1,true)) then
        return service(name,true)
    end
    local job,role=position(name)
    if not job then return end
    if role=='ополчение' then return entry[5] end
    local rank=role:match('^носитель титула (.+)$')
    if rank then return entry[6]..rank end
    return entry[3]..job[entry[4]]
end
local function proper(s)
    -- %p and %s include some Cyrillic bytes in the system locale.
    if s=='' or s:find('^ ') or s:find("[^A-Za-z\128-\255 '%-]") or s:find('[«»]') then return false end
    local check=s:gsub(' — ',' '):gsub(' and ',' '):gsub(' of the ',' '):gsub(' of ',' ')
    for part in check:gmatch('[^ ]+') do
        if part==G.uncap(part) then return false end
    end
    return true
end
-- On the map "Shrine of" supplies a title. "Shrine to" introduces
-- the deity instead. Neither name is an item or a word to decline.
function G.named_shrine(raw)
    local key=G.uncap(bare(raw))
    local god=key:match('^shrine to (.+)$') or key:match('^святилище божества по имени (.+)$')
        or key:match('^святилище божества (.+)$')
    local title=god or key:match('^shrine of (.+)$') or key:match('^святилище — (.+)$')
        or key:match('^святилище «([^«»]+)»$') or key:match('^святыня (.+)$')
    if title and proper(title) then
        return 'святилище '..(god and 'божества по имени '..title or '«'..title..'»')
    end
end
local function landmark(s)
    local key=bare(s)
    if places[key] then return places[key] end
    local shrine=G.named_shrine(key)
    if shrine then return shrine end
    local title=key:match('^(.+) shrine$') or key:match('^(.+) святилище$')
    if title and proper(title) then return 'святилище «'..title..'»' end
    -- An explicit site type belongs to the sentence. Its name, including
    -- a possible "of" inside the title, belongs to the map.
    local kind,name=key:match('^(.-) ([A-ZА-ЯЁ«].*)$')
    local site=kind and places[kind:gsub(' of$','')]
    if site then
        if proper(name) then return site..' «'..name..'»' end
        if name:match('^«[^«»]+»$') and proper(name:sub(2,-2)) then return site..' '..name end
    end
end
local trades={}
for key,word in pairs(job_en) do
    if ceremonial[word] then trades[key],trades[word]=word,word end
end
for key,word in pairs(G.d.profession) do
    trades[G.lower(key)],trades[G.lower(word)]=G.lower(word),G.lower(word)
end
-- Old X6401 and X4547 named the same office differently. The beast
-- hunter is a separate profession even when both join a party.
trades['охотник на монстров']=job_en['monster slayer']
trades['убийца чудовищ']=job_en['monster slayer']
-- The encounter parser identifies a role and separates its name. Always
-- ask for the nominative: applying a second case to "супруга баронессы"
-- would change a male consort to a female one. Its descriptive adjectives
-- also need a prepositional form in questions ("о курносом короле").
local features_m={'ый','ого','ому','ого','ым','ом'}
local features_f={'ая','ой','ой','ую','ой','ой'}
local function profession(key,c)
    if key=='forgetful guard' or key=='рассеянная стража' or key=='забывчивый стражник' then
        return role_form('забывчивый стражник',c)
    end
    local guard=key:match('^forgetful guard (.+)$') or key:match('^рассеянная стража (.+)$')
    if guard and proper(guard) then
        return role_form('забывчивый стражник',c)..(c==1 and ' ' or ' по имени ')..guard
    end
    if people[key] then return role_form(people[key],c) end
    local noun,given=key:match('^([^ ]+) (.+)$')
    if people[noun] and proper(given) then
        return role_form(people[noun],c)..(c==1 and ' ' or ' по имени ')..given
    end
    local role
    if G.encounters then role=G.encounters.actor(key,1) or G.encounters.actor(key,1,trades) end
    if not role then return end
    local job,name=role:match('^(.-) %((.+)%)$')
    job=job or role
    if name and name:find('[A-Za-z]') and not proper(name) then return end
    local adj,noun=job:match('^([^ ]+) (.+)$')
    local feature=adj and key:find('^[^ ]+%-') and (adj:find('ый$') or adj:find('ая$'))
    if feature then
        local endings=feminine(noun) and features_f or features_m
        job=adj:sub(1,-3)..endings[c]..' '..role_form(noun,c)
    else job=role_form(job,c) end
    if name then return job..(c==1 and ' ('..name..')' or ' по имени '..name) end
    return job
end
local children={}
for key,label in pairs(G.terms.people) do
    if key:find(' child$') or key:find(' baby$') then
        children[key],children[label]=label,label
        children[key:gsub('^dwarven ','dwarf '):gsub('^elven ','elf ')]=label
    end
end
for adjective in pairs(G.d.peoples) do
    children[adjective..' ребёнок']=adjective..' ребёнок'
    children[adjective..' младенец']=adjective..' младенец'
end
local function juvenile(key,c)
    local child,name=key:match('^([^ ]+ [^ ]+) (.+)$')
    local label=children[key]
    if label then name=nil
    elseif children[child] and proper(name) then label=children[child]
    else return end
    local noun,race=label:match('^([^%-]+)%-(.+)$')
    local value=noun and G.inflect(noun,c)..'-'..G.inflect(race,c) or G.inflect(label,c)
    return value..(name and (c==1 and ' ' or ' по имени ')..name or '')
end
local function actor_form(s,c,prep)
    local pro=G.personal(s,c,prep)
    if pro then return pro end
    local key=bare(s)
    if key~=G.uncap(key) or key:find('[.!?,:«»"]') then return end
    local kin=kin_form(key,c) or relative(key,c)
    if kin then return kin end
    if races[key] then return G.inflect(races[key],c) end
    local child=juvenile(key,c)
    if child then return child end
    -- Both parts of a compound must change case in a question.
    if key:find('-некромант',1,true) then key=key:gsub('^([^ ]+)%-некромант','%1 некромант') end
    local race,name=key:match('^([^ ]+) (.+)$')
    if race and races[race] then
        local species=G.inflect(races[race],c)
        if proper(name) then return species..(c==1 and ' ' or ' по имени ')..name end
        local job=profession(name,c)
        if job then return species..'-'..job end
    end
    return profession(key,c)
end
function G.road_speaker(text)
    local who=G.personal(text,1)
    if who then return who end
    local key=bare(text)
    if key:find('^[Рр]ассеянная стража') then return actor_form(G.uncap(key),1) end
    if key:find('^[Оо]хотник на монстров') or key:find('^[Уу]бийца чудовищ') then return actor_form(G.uncap(key),1) end
    if key:find('[a-z]') or key:find(' некромант',1,true) then return actor_form(text,1) end
    if actor_form(key,1) then return key end
end
local function about(noun)
    if noun=='мне' or noun=='всех' then return 'обо '..noun end
    if noun:find('^[аоуиэ]') then return 'об '..noun end
    return 'о '..noun
end
-- A conversation can name a creature by its species and personal name.
-- Only decline a known species. Keep the name and its epithet intact.
local creature_target
do
    -- Older worlds may use чудище instead of чудовище in a caste label.
    -- The saved wording and the name are both visible in the menu.
    local labels={
        ['вечерний ужас']={'вечерний ужас','вечернего ужаса','вечернему ужасу','вечернего ужаса','вечерним ужасом','вечернем ужасе'},
    }
    for _,stem in ipairs({'мрачн','ночн','тенев'}) do
        local title=stem..'ое чудище'
        labels[title]={title,stem..'ого чудища',stem..'ому чудищу',title,stem..'ым чудищем',stem..'ом чудище'}
    end
    for _,key in ipairs({'blind cave ogre','dingo','troglodyte'}) do
        local title=G.d.stain_species[key]
        if title then labels[key],labels[title]=G.cases[title],G.cases[title] end
    end
    for key,forms in pairs(G.terms.role) do
        labels[key],labels[forms[1]]=forms,forms
    end
    function creature_target(text,c)
        -- The menu puts the species first. Quest reports also use "Name the species".
        local name,title=text:match('^(.+) the (.+)$')
        if not title then title,name=bare(text):match('^(.-) ([A-ZА-ЯЁ].*)$') end
        local forms=labels[title]
        local noun=forms and forms[c]
        if title=='невеста сумеречного создания' then noun=G.creature_form(title,c) end
        if noun and proper(name) then return noun..' по имени '..name end
    end
end
local function destination(s,guide)
    local site=landmark(s)
    if site then return 'до '..site_form(site,2) end
    local who=actor_form(s,3,true) or creature_target(s,3) or G.party_members(s,3)
    if who then return G.gear_preposition('к',who)..' '..who end
    if proper(s) then
        if guide then return 'туда, где '..s end
        return 'до места «'..s..'»'
    end
end
local function ask_way(where,short,answer)
    local verb=where:find('^ко? ') and 'пройти ' or 'добраться '
    if answer then return 'Объяснить, как '..verb..where end
    return (short and 'Как ' or 'Подскажете, как ')..verb..where..'?'
end
local merchandise={}
local missing={
    ['сокровище']={'пропавшее','пропавшего','пропавшему','пропавшее','пропавшим','пропавшем'},
    ['артефакт']={'пропавший','пропавшего','пропавшему','пропавший','пропавшим','пропавшем'},
}
local function valuable(s,c)
    local key=bare(s)
    local what=key:match('^missing (.+)$') or key:match('^пропавш[еи][ей] (.+)$')
    local kind,title=(what or key):match('^([^ ]+) (.+)$')
    local noun=valuables[kind and G.uncap(kind) or what or key]
    if not noun then return end
    if title and not title:match('^«[^«»]+»$') and not title:match('^"[^"]+"$') then
        if not proper(title) then return end
        title='«'..title..'»'
    end
    return (what and missing[noun][c]..' ' or '')..G.inflect(noun,c)..(title and ' '..title or '')
end
-- The locative in a rumor is independent of the prepositional case
-- used in a question ("в лесу" but "о лесе").
local directions={
    ['рынок']={'на рынке','с рынка','на рынок'},['мост']={'на мосту','с моста','на мост'},
    ['лес']={'в лесу','из леса','в лес'},['колодец']={'в колодце','от колодца','к колодцу'},
    ['река']={'в реке','от реки','к реке'},
    ['дерево']={'на дереве','с дерева','на дерево'},
    ['холмик']={'на холмике','с холмика','на холмик'},
    ['пригорок']={'на пригорке','с пригорка','на пригорок'},
    ['аванпост']={'на аванпосте','с аванпоста','на аванпост'},
    ['склад']={'на складе','со склада','на склад'},
    ['вершина']={'на вершине','с вершины','на вершину'},
    ['счётный двор']={'на счётном дворе','со счётного двора','на счётный двор'},
}
local function direction(site,index)
    if not site then return end
    if directions[site] then return directions[site][index] end
    if site:find('^[^ ]+ рынок') then
        if index==2 then return 'с '..site_form(site,2) end
        return 'на '..site_form(site,index==1 and 6 or 4)
    end
    local head,tail=site:match('^([^ ]+)( .+)$')
    if directions[head] then return directions[head][index]..tail end
end
local function location(s,from)
    local site=landmark(s)
    local special=direction(site,from and 2 or 1)
    if special then return special end
    local name=site and site_form(site,from and 2 or 6)
    if not name and proper(s) then name='местности «'..s..'»' end
    if name then return (from and 'из ' or 'в ')..name end
end
local function travel_to(s)
    local site=landmark(s)
    if site then return direction(site,3) or 'в '..site_form(site,4) end
    local kin=relative(s,3,'my') or G.party_members(s,3,'my')
    if kin then return G.gear_preposition('к',kin)..' '..kin end
    if proper(s) then return 'в местность «'..s..'»' end
    return destination(s,true)
end
-- "Leave" can also refer to membership in a troupe. Require a site type
-- for a physical departure and keep the original spelling of a bare name.
do
    local sites={}
    for _,kind in ipairs({'деревня','деревушка','город','городок','столица','метрополия','пригорок',
        'холмик','поселение','селение','лагерь','аванпост','крепость','замок','цитадель','лесное убежище',
        'храм','монастырь','святилище','таверна','трактир','рынок','лавка','мастерская','склад',
        'башня','большая башня','тёмная башня','большая крепость','дом','коттедж','зал','медовый зал',
        'счётный двор','тронный зал','госпиталь','общежитие','сокровищница','библиотека','подземелье','убежище','древнее убежище',
        'гробница','катакомбы','канализация','пещера','шахта','заброшенная мастерская'}) do
        sites[kind]=true
    end
    -- Names such as «мясной рынок» do not start with the site type.
    for _,kind in pairs(G.d.trade_site or {}) do sites[kind]=true end
    function G.route_site(raw,leaving)
        local site=landmark(raw)
        if not site then return end
        local kind=site:match('^(.+) «') or site
        if not sites[kind] and not sites[kind:match('^[^ ]+')] then return end
        if leaving then return site_form(site,4) end
        return direction(site,3) or 'в '..site_form(site,4)
    end
end
-- These native labels arrive in the nominative even after «о».
local concerns,local_topics,declined_topics={},{},{}
for _,t in ipairs({
    {'open war','открытая война','открытой войне'},
    {'ruffians','головорезы','головорезах'},
    {'brewing trouble','беспорядки','беспорядках'},
    {'brewing trouble with our neighbors','проблемы с соседями','проблемах с соседями'},
    {'bandits','бандиты','бандитах'},{'criminals','преступники','преступниках'},
    {'bone-chilling horror','леденящий кровь ужас','леденящем кровь ужасе'},
    {'skulking vermin','подлый вредитель','подлом вредителе'},
    {'law-breaking','нарушение закона','нарушении закона'},
    {'deaths','смерти','смертях'},{'beasts','звери','зверях'},{'abductions','похищения','похищениях'},
    {'death','смерть','смерти'},{'beast','зверь','звере'},{'abduction','похищение','похищении'},
    {'monster','чудовище','чудовище'},{'monsters','чудовища','чудовищах'},
    {'occupation','оккупация','оккупации'},{'occupations','оккупации','оккупациях'},
    {'fighting','бои','боях'},{'battle','битва','битве'},
    {'army on the march','армия на марше','армии на марше'},
    {'armies on the march','армии на марше','армиях на марше'},
}) do
    concerns[t[1]],concerns[t[2]]=t[3],t[3]
    local_topics[t[1]],local_topics[t[2]]=t[2],t[2]
    declined_topics[t[3]]=true
end
-- L10231 sometimes reaches the list already in the prepositional case.
concerns['армиях на марше']='армиях на марше'
local_topics['армиях на марше']='армии на марше'
local single_event={
    ['смерть']='кто-то погиб',['смерти']='есть погибшие',['похищение']='кого-то похитили',
    ['бои']='идут бои',['битва']='идёт битва',['открытая война']='идёт открытая война',
}
local function local_news(text)
    local body=text:match("^Well, let's see%.%.%. +(.+)$") or text:match('^Хорошо, посмотрим%.%.%. +(.+)$')
    if not body then return end
    local list=body:match("^[Ww]e've got (.+)%.$") or body:match('^[Уу] нас есть (.+)%.$')
    if not list then return end
    -- Require a known value in every slot. Never split names or quotes.
    local keys=list:gsub(',? and ',', '):gsub(',? и ',', ')
    local names={}
    for _,part in ipairs(G.words(keys,', ')) do
        local title=local_topics[bare(part)]
        if not title then return end
        names[#names+1]=title
    end
    local report=#names==1 and single_event[names[1]] or G.list(names)
    return 'Хорошо, посмотрим... У нас тут '..report..'.'
end
-- The executable always uses a singular verb before the name of the
-- faction is known. Its English and native suffixes have the same slots.
local relations,attitudes,relation_ends={},{},{}
local function diplomatic_suffixes(target,rows)
    for _,row in ipairs(rows) do
        for i=1,2 do
            target[' '..row[i]]=row
            relation_ends[row[i]:match('[^ ]+$')]=true
        end
    end
end
diplomatic_suffixes(relations,{
    {'is paying us tribute','платит нам дань','платит нам дань','платят нам дань'},
    {'accepts our tribute','принимает от нас дань','принимает нашу дань','принимают нашу дань'},
    {'is at war with us','воюет с нами','воюет с нами','воюют с нами'},
    {'is skirmishing with us','то и дело вступает с нами в стычки','то и дело вступает с нами в стычки','то и дело вступают с нами в стычки'},
    {'is not at war with us','с нами не воюет','не воюет с нами','не воюют с нами'},
    {'is our ally','наш союзник','— наш союзник','— наши союзники'},
    {'is unknown us','нам неизвестно','unknown','unknown'},
})
diplomatic_suffixes(attitudes,{
    {'and there is friendship between our peoples','и между нашими людьми согласие',
        'и наши народы дружат'},
    {'but there is ill-will between our peoples','но между нашими людьми нет понимания',
        'но наши народы недолюбливают друг друга'},
    {'and there is no hard feeling between our peoples','и между нашими людьми нет особых взаимоотношений',
        'и наши народы не держат друг на друга зла'},
})
local function many_members(name)
    local head=name:match('^[^ ]+')
    return head=='Люди' or head=='Дети' or G.plural_group(name)
end
local rulers={['он']='his',['она']='her',['оно']='its',['они']='their',
    ['вы']='your',['ты']='thy',['я']='my',['мы']='our'}
local function foreign_news(text)
    local leader=text:match('^Now we will live under (.+)%.$') or text:match('^Теперь мы будем жить под властью (.+)%.$')
    if leader and not landmark(leader) then
        local whose=G.possessive(rulers[G.personal(leader,1)],2,5)
        if whose then return 'Теперь мы будем жить под '..whose..' властью.' end
        local whom=actor_form(leader,2)
        if whom then return 'Теперь мы будем жить под властью '..whom..'.' end
        if proper(leader) and text:find('^Now ') then
            return 'Теперь нами '..(many_members(leader) and 'будут' or 'будет')..' править '..leader..'.'
        end
        return
    end
    if not relation_ends[text:match(' ([^ ]+)%.$')] then return end
    local body,ending=text:sub(1,-2),''
    for suffix,row in pairs(attitudes) do
        if body:sub(-#suffix)==suffix then
            body=body:sub(1,-#suffix-1):gsub(',$','')
            ending=', '..row[3]
            break
        end
    end
    for suffix,row in pairs(relations) do
        if body:sub(-#suffix)==suffix then
            local name=bare(body:sub(1,-#suffix-1))
            if not proper(name) then return end
            if row[3]=='unknown' then return 'Мы ничего не знаем о сообществе «'..name..'».' end
            local latin=name:find('[A-Za-z]')
            local verb=row[not latin and many_members(name) and 4 or 3]
            return (latin and 'Сообщество ' or '')..'«'..name..'» '..verb..ending..'.'
        end
    end
end
-- Each reason can occur on its own, after "из-за" or as the subject of
-- a dispute. A native fragment can already be in the genitive, and is
-- sometimes an inaccurate literal rendering of the original event.
local causes={}
do
    local function complaint(key,native,noun,why,about_what)
        local entry={noun=noun,why=why,about=about_what}
        causes[key],causes[noun]=entry,entry
        if native then causes[native]=entry end
    end
    complaint("a formalized agreement",'формального договора','официальное соглашение',
        'официального соглашения','об официальном соглашении')
    complaint("torture",nil,'пытки','пыток','о пытках')
    complaint("the devouring of the bodies of sapient beings",'пожирание трупов разумных существ',
        'пожирание тел разумных существ',
        'пожирания тел разумных существ','о поедании тел разумных существ')
    complaint("truthfulness",'правдивости','правдивость','правдивости','о правдивости')
    complaint("the treatment of plants",nil,'обращение с растениями',
        'того, как обращались с растениями','о том, как обращаться с растениями')
    complaint("the treatment of animals",nil,'обращение с животными',
        'того, как обращались с животными','о том, как обращаться с животными')
    complaint("a performance",nil,'выступление','выступления','о выступлении')
    complaint("a special occasion",nil,'особый случай','особого случая','об особом случае')
    complaint("a procession",'процессия','шествие','шествия','о шествии')
    complaint("a competition",nil,'состязание','состязания','о состязании')
    complaint("an attack by a beast",nil,'нападение зверя','нападения зверя','о нападении зверя')
    complaint("an act of theft",nil,'кража','кражи','о краже')
    complaint("a previous insurrection",'предыдущее восстание','прошлое восстание',
        'прошлого восстания','о прошлом восстании')
    complaint("a journey",nil,'путешествие','путешествия','о путешествии')
    complaint("a previous duel",'предыдущий поединок','прошлый поединок','прошлого поединка','о прошлом поединке')
    complaint("a previous battle",'предыдущее сражение','прошлое сражение','прошлого сражения','о прошлом сражении')
    complaint("an abduction",nil,'похищение','похищения','о похищении')
    complaint("a previous conquest",'предыдущее завоевание','прошлое завоевание',
        'прошлого завоевания','о прошлом завоевании')
    complaint("livestock ownership",'собственности на скот','право собственности на скот',
        'права собственности на скот','о том, кому принадлежит скот')
    complaint("rights-of-way",nil,'право прохода','права прохода','о праве прохода')
    complaint("a previous war",'предыдущая война','прошлая война','прошлой войны','о прошлой войне')
    complaint("general ill feelings over past historical events",'общая неприязнь из-за прошлых исторических событий',
        'давняя взаимная неприязнь',
        'давних обид','о событиях прошлого, породивших неприязнь')
    complaint("water rights",'прав на воды','право пользоваться водой',
        'права пользоваться водой','о праве пользоваться водой')
    complaint("territory",'территории','территория','территории','о территории')
    complaint("fishing rights",'прав на рыбные ресурсы','право на рыбную ловлю',
        'права на рыбную ловлю','о праве на рыбную ловлю')
    complaint("grazing rights",'прав на пастбища','право выпаса скота','права выпаса скота','о праве выпаса скота')
    complaint("an incident involving a lost diplomat",'происшествие с потерей дипломата','исчезновение дипломата',
        'исчезновения дипломата','об исчезновении дипломата')
    complaint("the adversary's abuse of the aggressor's fallen",'осквернение противником павших в бою',
        'надругательство противника над телами воинов, павших при нападении',
        'того, что противник надругался над телами воинов, павших при нападении',
        'о надругательстве противника над телами воинов, павших при нападении')
    complaint("an incident involving a trade caravan",nil,'происшествие с торговым караваном',
        'происшествия с торговым караваном','о происшествии с торговым караваном')
    complaint("a disagreement over prior treaties",'разногласия по поводу предыдущих соглашений',
        'разногласия по поводу прежних договоров',
        'разногласий по поводу прежних договоров','о прежних договорах')
    complaint("prior aggression by the adversary",'прежняя агрессия со стороны противника',
        'прежняя агрессия противника',
        'прежней агрессии противника','о прежней агрессии противника')
    complaint("the adversary's refusal to form treaties",'отказ противника заключать соглашение',
        'отказ противника заключать договоры',
        'отказа противника заключать договоры','об отказе противника заключать договоры')
    complaint("a first contact that went horribly wrong",'первый неудавшийся контакт',
        'первый контакт, обернувшийся бедой',
        'того, что первый контакт обернулся бедой','о первом контакте, обернувшемся бедой')
    complaint("the adversary's inability to communicate and form treaties",'неспособности противника к общению и заключению соглашений',
        'неспособность противника вести переговоры и заключать договоры',
        'того, что противник не умеет вести переговоры и заключать договоры',
        'о неспособности противника вести переговоры и заключать договоры')
    complaint("the display of war and hunting trophies",'ведения войны и охоты за трофеями',
        'выставленные напоказ военные и охотничьи трофеи',
        'того, что военные и охотничьи трофеи выставили напоказ',
        'о том, стоит ли выставлять напоказ военные и охотничьи трофеи')
    complaint("the disturbance of once-eternal rest",'потревоженный покой, который мог быть вечным',
        'нарушение вечного покоя',
        'того, что нарушили вечный покой','о нарушении вечного покоя')
    complaint("a desire to kill the living and any others in opposition",'желание убивать все живое и все что противостоит',
        'желание убивать всех живых и любого, кто встанет на пути',
        'желания убивать всех живых и любого, кто встанет на пути',
        'о желании убивать всех живых и любого, кто встанет на пути')
    complaint("a coup",nil,'переворот','переворота','о перевороте')
    complaint("the issue of their godlessness",'проблемы с их безбожием','их безбожие','их безбожия','об их безбожии')
    complaint("a family matter",'семейные дела','семейное дело','семейных дел','о семейных делах')
    complaint("a purge",nil,'чистка','чистки','о чистке')
    complaint("a ceremony",nil,'церемония','церемонии','о церемонии')
    complaint("persecution",'преследование','преследования','преследований','о преследованиях')
    complaint("a raid",nil,'набег','набега','о набеге')
end
local sphere_keys={}
for key,noun in pairs(G.d.sph_n) do sphere_keys[key],sphere_keys[noun]=key,key end
local function revelation(text)
    -- X9354 and D22228 end immediately before the name. A sphere, a
    -- creature and a deity's proper name do not share the same dative.
    local worship=text:match('^I worship ([^.!?]+)%.$') or text:match('^Я поклоняюсь ([^.!?]+)%.$')
    local prayer=worship or text:match('^I must pray to ([^.!?]+)%.$')
        or text:match('^Мне нужно помолиться божеству ([^.!?]+)%.$')
    if prayer then
        if worship and (prayer=='no one' or prayer=='никто' or prayer=='никому') then
            return 'Я никому не поклоняюсь.'
        end
        local key=bare(prayer)
        local gods={god='богу',goddess='богине',deity='божеству',gods='богам',
            ['бог']='богу',['богиня']='богине',['божество']='божеству',['боги']='богам'}
        local kind,title=key:match('^([^ ]+) (.+)$')
        local who=gods[key] or actor_form(prayer,3)
        if gods[kind] and proper(title) then who=gods[kind]..' по имени '..title end
        if not who and sphere_keys[key] then
            local noun=G.d.sph_n[sphere_keys[key]]
            local dative=G.inflect(noun,3)
            if dative~=noun then who=dative end
        end
        if not who and proper(prayer) then who='божеству по имени '..prayer end
        if who then return (worship and 'Я поклоняюсь ' or 'Мне нужно помолиться ')..who..'.' end
        return
    end
    local talk=text:match('^I have communed with (.+)%.$') or text:match('^Мне довелось пообщаться с (.+)%.$')
    local rite=talk or text:match('^I have performed the rites of (.+)%.$')
        or text:match('^Мне довелось совершить обряды (.+)%.$')
    if rite then
        local holy=rite:match('^(.+) in this holy place$') or rite:match('^(.+) в этом святом месте$')
        local name=holy or rite:match('^(.+) in this dubious place$') or rite:match('^(.+) в этом сомнительном месте$')
        if not name or not proper(name) then return end
        local where=holy and 'В этом святом месте ' or 'В этом сомнительном месте '
        local act=talk and 'мне удалось пообщаться с божеством по имени ' or 'мне довелось совершить обряды в честь божества '
        return where..act..name..'.'
    end
    local will=text:match('^This must be the will of (.+)%.$') or text:match('^Должно быть, такова воля (.+)%.$')
    if will then
        local who=({gods='богов',people='народа',['боги']='богов',['народ']='народа'})[bare(will)]
            or actor_form(will,2)
        if who then return 'Должно быть, такова воля '..who..'.' end
        if proper(will) and text:find('^This ') then
            return 'Наверное, этого и '..(many_members(will) and 'хотят ' or 'хочет ')..will..'.'
        end
        return
    end
    local words=text:match('^Behold, mortal%. +(.+)$') or text:match('^Внемли, смертный%. +(.+)$')
        or text:match('^Внемлите, смертный%. +(.+)$')
    if not words then return end
    local first=words:match('^(.+%.) +I know why you have come%.$') or words:match('^(.+%.) +Я знаю, зачем вы пришли%.$')
    local name=(first or words):match('^I am (.+)%.$') or (first or words):match('^Я — (.+)%.$')
    if not name then return end
    local god=name=='a divine being' or name=='божественное создание' or name=='божество'
    local who=god and 'божество' or actor_form(name,1) or proper(name) and name
    if who then return 'Внемлите, смертный. Я — '..who..(first and '. Я знаю, зачем вы пришли.' or '.') end
end
local function faith_issue(topic,cause)
    local natural=topic:find('^the natural issue of ') or topic:find('^естественный вопрос ')
    local part=topic:gsub('^the natural issue of ','the issue of '):gsub('^естественный вопрос ','вопрос ')
    local worship=part:match('^the issue of their worship of (.+)$') or part:match('^вопрос о поклонении божеству (.+)$')
    local subject=worship or part:match('^the issue of their oneness with (.+)$') or part:match('^вопрос об их единстве с (.+)$')
    if not subject then return end
    local sphere=sphere_keys[bare(subject)]
    local place=landmark(subject)
    local c=worship and 3 or 5
    local object=place and site_form(place,c) or actor_form(subject,c,not worship)
    if not object and sphere then
        if not worship then object=G.d.sph_i[sphere]
        else
            local noun=G.d.sph_n[sphere]
            local form=G.inflect(noun,3)
            if form~=noun then object=form end
        end
    end
    if not object and proper(subject) then
        object=(worship and 'божеству по имени ' or 'божеством по имени ')..subject
    end
    if not object then return end
    if not worship then object=G.gear_preposition('с',object)..' '..object end
    if cause then
        local lead=natural and 'Как и следовало ожидать, всё' or 'Всё'
        return lead..' началось из-за их '..(worship and 'поклонения ' or 'единения ')..object..'.'
    end
    local lead=natural and 'Есть ещё и закономерный вопрос' or 'Есть ещё вопрос'
    return lead..' об их '..(worship and 'поклонении ' or 'единении ')..object..'.'
end
local function grievance(text)
    local cause=text:match('^The trouble started because of (.+)%.$') or text:match('^Всё началось из%-за (.+)%.$')
    local topic=cause or text:match('^There is also (.+)%.$') or text:match('^Ещё здесь есть (.+)%.$')
    if not topic then return end
    local entry=causes[topic]
    if entry then return (cause and 'Всё началось из-за '..entry.why or 'Есть ещё и '..entry.noun)..'.' end
    local lead=cause and 'Всё началось со спора ' or 'Есть ещё и спор '
    local property=topic:match('^a dispute over the ownership of (.+)$')
        or topic:match('^спор о том, кому принадлежит (.+)$')
    if property then
        local item=valuable(property,1) or landmark(property) or proper(property) and '«'..property..'»'
        if item then return lead..'о том, кому принадлежит '..item..'.' end
        return
    end
    local disputed=topic:match('^a dispute over (.+)$')
    if causes[disputed] then return lead..causes[disputed].about..'.' end
    return faith_issue(topic,cause)
end
local function subject(s,c)
    local site=landmark(s)
    if site then return site_form(site,c) end
    if c==6 and concerns[bare(s)] then return concerns[bare(s)] end
    local item=valuable(s,c)
    if item then return item end
    return actor_form(s,c,c==6) or G.party_members(s,c)
end
local function named(s)
    return actor_form(s,1) or proper(s) and s or nil
end
local function past(who,m,f,n,pl)
    if who=='они' or who=='мы' or who=='вы' or who=='все' then return pl end
    local noun=who:match('^[^ ]+')
    if noun=='оно' or noun=='сокровище' or noun=='чудовище' or noun=='что-то' or noun=='ополчение'
        or noun=='существо' or noun=='ночное'
        or noun=='охотничье' or noun=='боевое' then return n end
    return feminine(who) and f or m
end
local function vanished(s)
    local who=actor_form(s,1) or valuable(s,1)
    if not who then
        if proper(s) then return 'никто не знает, где сейчас '..s end
        return
    end
    if who=='я' or who=='ты' then return end
    if uncertain_kin(s) then return 'нет вестей '..about(actor_form(s,6)) end
    who=who:gsub('^пропавшее ',''):gsub('^пропавший ','')
    return who..' '..past(who,'пропал','пропала','пропало','пропали')
end
local function settlement(s,c)
    local key=bare(s)
    local site=landmark(key)
    if site then return site_form(site,c) end
    if proper(key) then return G.inflect('поселение',c)..' «'..key..'»' end
end
local function uprising(s)
    local target=s:match('^there is an insurrection against (.+)$')
    if target then
        local ruler,site=target:match('^(.-) in (.+)$')
        if not ruler then ruler,site=target:match('^(.-) в (.+)$') end
        local raw=ruler or target
        local who=actor_form(raw,2,true) or G.party_members(raw,2)
        if not who and proper(bare(raw)) then
            who=bare(raw)~=raw and 'сообщества «'..bare(raw)..'»' or 'того, кого зовут '..raw
        end
        if not who then return end
        if not site then return 'против '..who..' подняли восстание' end
        local where=location(site,false)
        if where then return where..' подняли восстание против '..who end
        return
    end
    local ruler,place=s:match('^(.-) lost (.+) after an insurrection$')
    if not ruler then ruler,place=s:match('^(.-) lost (.+) после восстания$') end
    if not ruler then ruler,place=s:match('^(.-) потерянный (.+) после восстания$') end
    if ruler then
        local who,what=actor_form(ruler,1),settlement(place,2)
        if who and what then
            return 'после восстания '..who..' '..past(who,'лишился','лишилась','лишилось','лишились')..' '..what
        end
        return
    end
    ruler,place=s:match('^(.-) waited out an insurrection in (.+)$')
    if not ruler then ruler,place=s:match('^(.-) ?переждал восстание в (.+)$') end
    local waited=ruler~=nil
    if not ruler then ruler,place=s:match('^(.-) crushed an insurrection in (.+)$') end
    if not ruler then ruler,place=s:match('^(.-) ?подавил восстание в (.+)$') end
    if not ruler then return end
    local who,where=actor_form(ruler,1),location(place,false)
    if who and where then
        local verb=waited and past(who,'переждал','переждала','переждало','переждали')
            or past(who,'подавил','подавила','подавило','подавили')
        return who..' '..verb..' восстание '..where
    end
end
local function death_notice(text,named_report)
    local dead=text:match('^(.+) is dead$') or text:match('^(.+) are dead$') or text:match('^(.+) м[её]ртв$')
    if not dead then return end
    local who=actor_form(dead,1) or relative(G.uncap(dead),1)
        or not dead:find('[a-zA-Z]') and actor_form(G.uncap(dead),1)
    if who then
        if who=='я' or who=='ты' then return G.personal(dead,2)..' уже нет в живых' end
        if uncertain_kin(dead) then return actor_form(G.uncap(dead),2)..' уже нет в живых' end
        return who..' '..past(who,'мёртв','мертва','мертво','мертвы')
    end
    if proper(dead) and (named_report or text:find(' dead$',1)) then return dead..' больше не с нами' end
end
-- L13365-13370 can be spoken directly or follow "I hear that".
-- A character's name need not decline. Express ownership with a verb
-- in that case, and leave the name of the artifact inside the quotes.
local function holding(s)
    if s:find(' is ',1,true) then
        local item,place=s:match('^(.+) is not in (.+)$')
        local neg=item and 'не ' or ''
        if not item then item,place=s:match('^(.+) is in (.+)$') end
        if not item then return end
        local where=location(place,false)
        if not where then return end
        local what=valuable(item,1)
        if what then return what..' '..neg..where end
        local who=named(item) or actor_form(G.uncap(item),1) or creature_target(item,1)
        if who then return who..' сейчас '..neg..where end
        what=merchandise.item(item,1)
        if what then return what..' '..neg..where end
        return
    end
    local owner,item
    if s:find(' possess ',1,true) then owner,item=s:match('^(.+) does not possess (.+)$')
    elseif s:find(' не обладает ',1,true) then owner,item=s:match('^(.+) не обладает (.+)$')
    else owner,item=s:match('^(I) do not have (.+)$') end
    local negative=owner~=nil
    if not owner then
        if s:find(' has ',1,true) then owner,item=s:match('^(.+) has (.+)$')
        else owner,item=s:match('^(I) have (.+)$') end
    end
    if not owner then return end
    local whose=actor_form(owner,2,true) or creature_target(owner,2)
        or not proper(owner) and actor_form(G.uncap(owner),2,true)
    if not whose and not proper(owner) then return end
    local what=merchandise.relic(item,whose and (negative and 2 or 1) or 5)
    if not what then return end
    if whose then return 'у '..whose..(negative and ' нет ' or ' есть ')..what end
    return owner..(negative and ' не владеет ' or ' владеет ')..what
end
-- The same report can stand alone or be part of a rumour. Lowercase
-- a sentence-initial possessive only when it introduces a known relative.
local function missing_people(line)
    local missing=line:match('^(.+) is missing$') or line:match('^(.+) has gone missing$')
        or line:match('^(.+) are missing$') or line:match('^(.+) have gone missing$')
    local taken=line:match('^(.+) was abducted$') or line:match('^(.+) were abducted$')
        or line:match('^(.+) was kidnapped$') or line:match('^(.+) were kidnapped$')
        or line:match('^(.+) has been kidnapped$') or line:match('^(.+) have been kidnapped$')
    taken=taken or line:match('^(.+) был похищен$')
    local target=missing or taken or line:match('^(.+) был украден$')
    if not target then return end
    local lower=G.uncap(target)
    if target~=lower and relative(lower,1) then target=lower end
    if missing then return vanished(target) end
    local who=actor_form(target,4)
    if who then return who..' похитили' end
    if taken and proper(target) then return 'жертва похищения — '..target end
end
local function rumor(text,short)
    local ruler=text:match('^Я слышал о восстании против (.+)%.$')
        or text:match('^Говорят, началось восстание против (.+)%.$')
    if ruler then return uprising('there is an insurrection against '..ruler) end
    local s=text:match('^I hear that (.+)[.!]$') or text:match('^I heard that (.+)[.!]$')
        or text:match('^Я слышал, что (.+)[.!]$') or text:match('^Говорят, что (.+)[.!]$')
        or text:match('^До меня дошёл слух, что (.+)[.!]$') or text:match('^Говорят, (группа.+)[.!]$')
    if not s then return end
    if s:find('an insurrection',1,true) or s:find(' восстание в ',1,true)
        or s:find(' после восстания$') then return uprising(s) end
    if s:find(' dead$') or s:find(' м[её]ртв$') then return death_notice(s,true) end
    local target=s:match('^(.+) has a real mean streak$') or s:match('^(.+) отличается жестоким нравом$')
    if target then
        local owner=short and actor_form(target,2,true)
        if owner then return 'у '..owner..' жестокий нрав' end
        local who=named(target)
        if who then return who..' отличается жестоким нравом' end
        return
    end
    local loss=missing_people(s)
    if loss then return loss end
    local possession=holding(s)
    if possession then return possession end
    -- X11074-79. The beginning and the purpose may be localised
    -- independently. In both cases the group left, never stayed behind.
    local group=s:match('^a group (.+)$') or s:match('^группа,? (.+)$')
    if group then
        local origin=group:match('^(.+) left to found a new settlement$')
            or group:match('^(.+) осталась, чтобы основать новое поселение$')
            or group:match('^(.+) отправилась основать новое поселение$')
        local goal=origin and 'основывать новое поселение' or 'отвоёвывать руины'
        origin=origin or group:match('^(.+) left to reclaim the ruins$')
            or group:match('^(.+) покинул, чтобы вернуть руины$')
            or group:match('^(.+) отправилась отвоёвывать руины$')
        if not origin then return end
        local home=origin:match('^from (.+)$') or origin:match('^из (.+)$')
        local name=origin:match('^calling itself (.+)$') or origin:match('^называющая себя (.+)$')
            or origin:match('^под названием (.+)$')
        local which=home and location(home,true) or name and proper(bare(name)) and '«'..bare(name)..'»'
        if which then return 'группа '..which..' отправилась '..goal end
    end
end
-- The owner is a recipient of the return, not necessarily the person
-- last seen holding the artifact. Keep these phrases in the dative slot.
function G.item_owner_target(s)
    if s=='the owner' or s=='its owner' or s=='владелец' then return 'владельцу' end
    if s=='the right owner' or s=='the rightful owner' or s=='its rightful owner'
        or s=='законный владелец' then return 'законному владельцу' end
    if s=='their owners' or s=='the owners' or s=='владельцы' then return 'владельцам' end
    if s=='their rightful owners' or s=='the rightful owners' or s=='законные владельцы' then
        return 'законным владельцам'
    end
end
local function recipient(s,owner)
    if landmark(s) then return travel_to(s) end
    local who=G.item_owner_target(s) or relative(s,3,owner or 'my') or actor_form(s,3) or creature_target(s,3)
        or G.party_members(s,3,owner or 'my')
    if who then return who end
    if proper(s) then return 'тому, кого зовут '..s end
end
local function sought(s,owner)
    local who=relative(s,4,owner or 'my') or G.party_members(s,4,owner or 'my') or subject(s,4) or creature_target(s,4)
    if who then return who end
    if s=='this poor soul' or s=='эту заблудшую душу' or s=='эту бедную душу' then return 'эту бедную душу' end
    if proper(s) then return 'кое-кого по имени '..s end
end
local journeys={
    {"I'm going to ",'Я иду '},{"I'm traveling to ",'Я направляюсь '},
    {"I'm preparing to travel to ",'Я собираюсь отправиться '},
    {"I'm returning to my home in ",'Я возвращаюсь домой, '},
}
local purposes={
    {' in search of excitement',' в поисках острых ощущений'},
    {' in search of work',' в поисках работы'},
    {' in search of adventure',' в поисках приключений'},
    {' in search of a thrilling adventure',' в поисках захватывающих приключений'},
    {' to start a new life',', чтобы начать новую жизнь'},
    {' to take up my position',', чтобы вступить в должность'},
}
local function journey(text,short)
    if text=="Perhaps I'll finally make my fortune!" or text=='Возможно, мне наконец-то повезёт!' then
        return 'Может, наконец разбогатею!'
    end
    local site=text:match('^I started my pilgrimage in (.+)%.$') or text:match('^Моё паломничество началось в (.+)%.$')
    if site then
        local where=location(site,false)
        if where then return 'Моё паломничество началось '..where..'.' end
        return
    end
    if not text:find('%.$') or not (text:find("^I'm ") or text:find('^Я ')) then return end
    local lead,place,native
    for _,pair in ipairs(journeys) do
        local ru=pair[2]..'в '
        if text:sub(1,#pair[1])==pair[1] then lead,place=pair[2],text:sub(#pair[1]+1,-2) break end
        if text:sub(1,#ru)==ru then lead,place,native=pair[2],text:sub(#ru+1,-2),true break end
    end
    if not place then return end
    local ending=''
    local home,kin=place:match('^(.-) to move into my new home with (.+)$')
    if not home then home,kin=place:match('^(.-), чтобы поселиться в новом доме вместе с (.+)$') end
    if home then
        local owner,relation=kin:match('^([^ ]+) (.+)$')
        local companion=owners[owner]=='my' and kin_form(relation,5) or actor_form(kin,5,true)
            or G.party_members(kin,5,'my') or creature_target(kin,5)
        if not companion and proper(kin) then companion='тем, кого зовут '..kin end
        if not companion then return end
        place=G.trim(home)
        ending=', чтобы поселиться в новом доме вместе '..G.gear_preposition('с',companion)..' '..companion
    else
        for _,pair in ipairs(purposes) do
            for _,suffix in ipairs(pair) do
                if place:sub(-#suffix)==suffix then
                    place,ending=G.trim(place:sub(1,-#suffix-1)),pair[2]
                    break
                end
            end
            if ending~='' then break end
        end
    end
    if native and not landmark(place) and not text:find('[A-Za-z]') and not G.party_members(place,3) then return end
    local where=travel_to(place)
    if short and lead=='Я собираюсь отправиться ' then lead='Собираюсь ' end
    if where then return lead..where..ending..'.' end
end
-- The group, its name and the place from which it is expelled are
-- separate slots. Never split the group name on "of" or "and".
local raiders,forces={},{}
for _,row in ipairs({
    {'bandits','бандиты','бандитов'}, {'ruffians','головорезы','головорезов'},
    {'outlaws','разбойники','разбойников'}, {'criminals','преступники','преступников'},
    {'thieves','воры','воров'}, {'goblins','гоблины','гоблинов'},
    {'kobolds','кобольды','кобольдов'}, {'trolls','тролли','троллей'},
    {'enemies','враги','врагов'}, {'soldiers','солдаты','солдат'},
}) do
    raiders[row[1]],raiders[row[2]]=row[3],row[3]
    forces[row[1]],forces[row[2]]=row[2],row[2]
end
local function foe(name,initial)
    local key=bare(name)
    if initial and not key:find('[A-Za-z]') then key=G.uncap(key) end
    return raiders[key] or actor_form(key,4) or creature_target(key,4) or G.party_members(key,4)
end
local function from_site(place,their_home)
    if their_home and proper(place) then return 'из их родного поселения «'..place..'»' end
    local home=their_home and bare(place) or place:match('^our (.+)$') or place:match('^наш[аеи]? (.+)$')
    if not home then return location(place,true) end
    local site=landmark(home)
    if not site then return end
    local prefix,where=location(home,true):match('^(.-) (.+)$')
    if prefix=='со' then prefix='с' end
    local head=site:match('^[^ ]+')
    if head=='катакомбы' then return prefix..(their_home and ' их родных ' or ' наших ')..where end
    local her=feminine(site) or head=='крепость' or head=='цитадель'
    if their_home then return prefix..(her and ' их родной ' or ' их родного ')..where end
    return prefix..(her and ' нашей ' or ' нашего ')..where
end
local threats={}
for kind,title in pairs({
    ['ferocious unnatural beast']='Эта свирепая сверхъестественная тварь',
    ['ferocious wild animal']='Это свирепое дикое животное',
    ['beast from the wilds']='Это чудовище из диких мест',
    ['creeping thing']='Эта ползучая тварь',
    ['beast from underground']='Это чудовище из подземелий',
    ['savage beast']='Это дикое чудовище',
    ['terrifying wilderness monster']='Этот ужасный монстр из диких мест',
    ['evil being']='Это злобное существо',
    ['night creature']='Это ночное существо',
    ['vile monster from the bowels of the earth']='Это гнусное чудовище из недр земли',
    ['terror from the evil depths']='Этот ужас из мрачных глубин',
    ['cursed demon']='Этот проклятый демон',
    ['ancient force of nature']='Эта древняя сила природы',
    ['horrible beast']='Это ужасное чудовище',
    ['fearsome beast']='Это грозное чудовище',
    ['great beast']='Это огромное чудовище',
}) do threats[kind],threats[title:match('^.- (.+)$')]=title,title end
local sanctions={}
for _,row in ipairs({
    {'These outlaws must be punished.','Эти преступники должны быть наказаны.','Надо наказать этих разбойников.'},
    {'Their aggressive order must not be allowed to flourish.','Нельзя позволить процветать их агрессивному порядку.',
        'Нельзя дать их воинственному ордену набрать силу.'},
    {'These criminals have been allowed to thrive for too long.','Эти преступники слишком долго гуляют на свободе.',
        'Этим преступникам слишком долго давали волю.'},
}) do sanctions[row[1]],sanctions[row[2]]=row[3],row[3] end
local function group_demand(text)
    if not text:find('^The group ') and not text:find('^Группа ') then return end
    local drive=text:match('^(.+) must be driven off or subjugated%.$')
        or text:match('^(.+) должна быть отогнана или покорена%.$')
    local source=drive or text:match('^(.+) could afford to learn a lesson or two, though open conflict would be unwise%.$')
        or text:match('^(.+) могла бы получить хороший урок, хотя идти на открытый конфликт было бы неразумно%.$')
    if not source then return end
    local name=bare(source:gsub('^The group *',''):gsub('^Группа *',''))
    if name~='' and not proper(name) then return end
    local group=name=='' and 'эту группу' or 'группу «'..name..'»'
    if drive then return 'Нужно изгнать или подчинить '..group..'.' end
    return 'Стоит проучить '..group..', хотя идти на открытый конфликт было бы неразумно.'
end
local function interference(text)
    if not text:find('boss us around',1,true) and not text:find('нами помыкать',1,true) then return end
    local arrival=text:match("^(.+) came try to boss us around, but you'll teach that coward a lesson%.$")
        or text:match("^(.+) came to try to boss us around, but you'll teach that coward a lesson%.$")
        or text:match('^(.+) является сюда и пытается нами помыкать%. Проучите этого труса!$')
        or text:match('^(.+) — вот кто явился сюда, чтобы нами помыкать%. Проучите эту трусливую особу!$')
    if arrival then
        local who=actor_form(arrival,1)
        if who then
            local verb=past(who,'пришёл','пришла','пришло','пришли')
            local target=verb=='пришла' and 'эту трусиху' or verb=='пришли' and 'этих трусов'
                or verb=='пришло' and 'это трусливое создание' or 'этого труса'
            return G.cap(who)..' '..verb..' сюда, чтобы нами помыкать. Проучите '..target..'!'
        end
        if proper(arrival) then return arrival..' — вот кто явился сюда, чтобы нами помыкать. Проучите эту трусливую особу!' end
        return
    end
    local lead=text:match("^(.+) to try to boss us around, but you'll show them the true nature of power%.$")
        or text:match('^(.+), чтобы нами помыкать%. Покажите им, что такое подлинная власть%.$')
    if not lead then return end
    local sender,envoy=lead:match('^(.+) sent (.+)$')
    if not sender then sender,envoy=lead:match('^(.+) отправляет (.+)$') end
    if not sender then return end
    local who=actor_form(sender,1)
    local subject=who and G.cap(who)..' '..past(who,'прислал','прислала','прислало','прислали')
    if not subject and proper(sender) then
        subject=sender..(many_members(sender) and ' прислали' or ' — вот кто прислал')
    end
    local whom=foe(envoy) or proper(envoy) and 'посланца по имени '..envoy
    if subject and whom then
        return subject..' '..whom..', чтобы нами помыкать. Покажите им, что такое настоящая власть!'
    end
end
local wildlife
do
    local beasts={wolves='волки',bears='медведи',eagles='орлы',lions='львы',tigers='тигры',
        elephants='слоны',spiders='пауки',snakes='змеи',boars='кабаны',bats='летучие мыши',
        leopards='леопарды',jaguars='ягуары',hyenas='гиены',coyotes='койоты',
        ['night creatures']='ночные существа',['wild beasts']='дикие звери'}
    include_native(beasts)
    for word,label in pairs(G.terms.plural) do
        if not word:find('{',1,true) then beasts[word],beasts[label]=label,label end
    end
    local function animals(raw)
        local key=G.uncap(bare(raw))
        local many=forces[key] or beasts[key]
        if many then return many end
        local giant=key:match('^giant (.+)$')
        if beasts[giant] then key='гигантские '..beasts[giant] end
        key=G.d.era_beast[key] or key
        -- Russian names are already plural. A dative plural and an
        -- animate accusative rule out a place or a singular actor.
        local forms=G.cases[key]
        if forms and forms[3] and forms[3]:find('[ая]м$') and forms[4]==forms[2] then return key end
    end
    wildlife=function(text)
        if text=="It's terrifying." then return 'Это ужасно.' end
        if text=='It is rumored that the dead rise and stalk the living!' then
            return 'Ходят слухи, что мертвецы восстают из могил и преследуют живых!'
        end
        if not (text:find(' out there',1,true) or text:find(' там разгуливают',1,true)
            or text:find(' охотятся там',1,true)) then return end
        local roam=text:match('^(.+) roam freely out there[.!]$') or text:match('^(.+) свободно там разгуливают[.!]$')
        local raw=roam or text:match('^(.+) have been known to hunt out there[.!]$')
            or text:match('^(.-) ?, как известно, охотятся там[.!]$')
        local who=raw and animals(raw)
        if who then return (roam and 'Там свободно разгуливают ' or 'Известно, что там охотятся ')..who..text:sub(-1) end
    end
end
local function beast_quest(text,short)
    if text=='Other arms may not cut so deeply.' or text=='Другое оружие не может резать так глубоко.' then
        return 'Другое оружие, возможно, не нанесёт столь глубокой раны.'
    end
    -- L14765-14769. The exclusive warning in 53.18 literally says
    -- "It it said". The similar sentence without "only" is not exclusive.
    if text:find(' harms the creature.',1,true) or text:find(' этому существу.',1,true) then
        local lead=text:match('^(.+) harms the creature%.$')
            or text:match('^(.+) может повредить этому существу%.$')
            or text:match('^(.+) вредит этому существу%.$')
        if not lead then return end
        local warn=lead:match('^Beware! +(.+)$') or lead:match('^Будьте осторожны! +(.+)$')
        local clause=warn or lead
        local only=clause:match('^It it said that only (.+)$') or clause:match('^It is said that only (.+)$')
            or clause:match('^Говорят, что только (.+)$')
        local raw=only or clause:match('^It is said that (.+)$') or clause:match('^Говорят, что (.+)$')
        if not raw or not G.gear_material or not G.item_material_gender then return end
        local material=G.gear_material(raw)
        local gender=G.item_material_gender(material)
        if not gender then return end
        return (warn and 'Будьте осторожны! ' or '')..'Говорят, этому существу '
            ..(gender==4 and 'вредят ' or 'вредит ')..(only and 'только ' or '')..material..'.'
    end
    local danger,mark=text:match('^Save us from this (.+)([.!])$')
    if not danger then danger,mark=text:match('^Спасите нас от этого (.+)([.!])$') end
    if danger and not G.personal(danger,1) then
        local threat_forms={horror='ужаса',traitor='предателя',['ужас']='ужаса',['предатель']='предателя'}
        local whom=threat_forms[danger] or actor_form(danger,2,true) or creature_target(danger,2)
        local noun=actor_form(danger,1) or creature_target(danger,1)
        if whom then return 'Спасите нас от '..(noun and feminine(noun) and 'этой ' or 'этого ')..whom..mark end
        return
    end
    if text:find('^Seek this place ') or text:find('^Ищи это место, ') or text:find('^Ищите это место, ') then
        local hunt=text:match('^Seek this place if you hunt (.+)%.$')
            or text:match('^Ищи это место, +если охотишься (.+)%.$')
            or text:match('^Ищите это место, если охотитесь за (.+)%.$')
        local goal=hunt or text:match('^Seek this place if you wish to confront (.+)%.$')
            or text:match('^Ищи это место, если хочешь конфликта (.+)%.$')
            or text:match('^Ищите это место, если хотите сразиться со? (.+)%.$')
        if not goal then return end
        local whom=actor_form(goal,5,true) or creature_target(goal,5)
            or proper(goal) and 'существом по имени '..goal
        if not whom then return end
        local phrase=hunt and 'охотитесь за ' or 'хотите сразиться '..G.gear_preposition('с',whom)..' '
        return 'Если '..phrase..whom..', ищите это место.'
    end
    if text:find(' beastly form ',1,true) or text:find(' звериный облик, ',1,true) then
        local shape=text:match('^(.+) assumes? a beastly form to terrorize us%.$')
            or text:match('^(.+) принимает звериный облик, чтобы держать нас в страхе%.$')
        if not shape then return end
        local twisted=shape:match('^Body corrupted beyond reckoning, (.+)$')
        local actor=named(twisted or shape)
        if not actor then return end
        local lead=twisted and (short and 'Тело не узнать. ' or 'Тело изуродовано до неузнаваемости. ') or ''
        local verb=({['я']='принимаю',['ты']='принимаешь',['мы']='принимаем',['вы']='принимаете',
            ['они']='принимают',['все']='принимают'})[actor] or 'принимает'
        local why=short and ', чтобы пугать нас.' or ', чтобы держать нас в страхе.'
        return lead..G.cap(actor)..' '..verb..' звериный облик'..why
    end
    local evil=text:match('^This insidious evil is (.+)%.$') or text:match('^Это коварное зло (.+)%.$')
    local identity=evil or text:match('^The creature is (.+)%.$') or text:match('^Существо (.+)%.$')
    if not identity then return end
    local place=identity:match('^in (.+)$')
    if place then
        local where=location(place,false)
        if where then return (evil and 'Это коварное зло таится ' or 'Существо сейчас ')..where..'.' end
        return
    end
    local actor=named(identity)
    if not actor then return end
    if not evil and actor:find('существо$') then return 'Это '..actor..'.' end
    return (evil and 'Это коварное зло — ' or 'Это существо — ')..actor..'.'
end
local function expulsion(text,short)
    local sanction=sanctions[text] or group_demand(text) or interference(text) or wildlife(text) or beast_quest(text,short)
    if sanction then return sanction end
    if text:find('^This ') then
        local kind=text:match('^This (.+) threatens our people with its very presence%.$')
            or text:match('^This (.+) одним своим присутствием угрожает нашему народу%.$')
        local monster=threats[kind]
        if monster then return monster..(short and ' — угроза для нашего народа.' or ' одним своим присутствием угрожает нашему народу.') end
        return
    end
    if text=='They have been harassing the people for too long.' or text=='Они тревожат нас уже очень давно.' then
        return 'Они уже слишком долго не дают людям покоя.'
    end
    local charge,site=text:match('^(.-) out of (.+)%.$')
    local their_home=not charge
    if not charge then charge,site=text:match('^(.-) from their home at (.+)%.$') end
    if not charge then charge,site=text:match('^(.-) из их родного поселения (.+)%.$') end
    -- D22537 can already be «из». Keep the first «из» in the name
    -- of the band and leave the special home-site phrase above intact.
    if not charge and (text:find('^Вам предстоит изгнать ') or text:find('^You must drive ')
        or text:find('^Прогоните разбойников из ') or text:find('^Прогоните эту затаившуюся тварь ')) then
        charge,site=text:match('^(.+) из (.+)%.$')
        their_home=false
    end
    if charge then
        local where=from_site(site,their_home)
        if not where then return end
        local group=charge:match('^You must drive the ruffians of (.+)$') or charge:match('^Прогоните разбойников из (.+)$')
        if group and proper(bare(group)) then return 'Прогоните '..where..' головорезов шайки «'..bare(group)..'».' end
        local name=charge:match('^You must drive the skulking vermin (.+)$')
            or charge:match('^Прогоните эту затаившуюся тварь по имени (.+)$')
        if name and proper(name) then return 'Прогоните '..where..' эту затаившуюся тварь по имени '..name..'.' end
        local target=charge:match('^You must drive (.+)$') or charge:match('^Вам предстоит изгнать (.+)$')
        local who=target and foe(target)
        if who=='их' and their_home then where=where:gsub(' их ',' ',1) end
        if who then return 'Прогоните '..who..' '..where..'.' end
        if target and proper(target) then return 'Прогоните '..where..' врага по имени '..target..'.' end
        return
    end
    local group,place=text:match('^(.+) have been driven from (.+)%.$')
    if not group then group,place=text:match('^(.+) изгнаны из (.+)%.$') end
    if group then
        local who,where=foe(group,true),from_site(place)
        if who and where then return G.cap(who)..' прогнали '..where..'.' end
        return
    end
    local hunt=text:match('^Seek your foe in (.+)%.$') or text:match('^Ищите врага в (.+)%.$')
    if hunt then
        local where=location(hunt,false)
        if where then return 'Ищите врага '..where..'.' end
        return
    end
    local kill=text:match('^You must kill (.+)%.$') or text:match('^Вам надлежит убить (.+)%.$')
    local target=kill or text:match('^(.+) will be slain%.$') or text:match('^([A-Za-z].+) погибнет%.$')
    if target then
        local who=foe(target)
        if not who and proper(target) then who='врага по имени '..target end
        if who then return kill and 'Убейте '..who..'.' or G.cap(who)..' убьют.' end
        return
    end
    local found=text:match('^I found (.+) dead%.$') or text:match('^Я обнаружил (.+) dead%.$')
    if found then
        local who=actor_form(found,1)
        local obj=relative(found,4,'my') or actor_form(found,4)
        if who and obj then
            if uncertain_kin(found) then
                return 'Мне довелось найти тело '..(relative(found,2,'my') or actor_form(found,2))..'.'
            end
            return 'Мне довелось найти '..obj..' '..past(who,'мёртвым','мёртвой','мёртвым','мёртвыми')..'.'
        end
        if proper(found) then return 'Мне довелось найти тело того, кого звали '..found..'.' end
        return
    end
    if text:find(' dead[.!]$') or text:find(' м[её]ртв[.!]$') then
        local notice=death_notice(text:sub(1,-2))
        if notice then return G.cap(notice)..text:sub(-1) end
    end
end
local boundaries=G.boundaries
-- The company paying tribute and the one receiving it occupy opposite
-- slots in "pay homage to" and "accept homage from". Only the verb is
-- inflected for a plural company name. Its quoted title remains intact.
local function native_order(s)
    return s:find(' поручает мне ',1,true) or s:find(' велит мне ',1,true)
        or s:find(' получает просьбу',1,true) or s:find(' просит меня',1,true)
        or s:find(' посылает меня нанять ',1,true) or s:find('^Я нанимаю ') or s:find('^Я решаю подставить ')
end
local treaty_speech,treaty_topic,commission
do
    local nations={}
    for _,forms in ipairs({
        {'people','народ','народа','народу','народом'},
        {'our people','наш народ','нашего народа','нашему народу','нашим народом'},
        {'your people','ваш народ','вашего народа','вашему народу','вашим народом'},
    }) do nations[forms[1]],nations[forms[2]]=forms,forms end
    local community={'сообщество','сообщества','сообществу','сообщество','сообществом'}
    local function party(raw,c)
        local name=bare(raw)
        local nation=nations[G.lower(name)]
        if nation then return nation[c==5 and 5 or c+1],'m' end
        local role=actor_form(raw,c,c==2 or c==5)
        if role then
            -- A reflexive can be the recipient but has no nominative form.
            local g=c==1 and past(role,'m','f','n','p') or nil
            return role,g,nil,G.personal(raw,c)
        end
        if not proper(name) then return end
        if name==raw and not name:find(' ',1,true) and not many_members(name) then
            if c==1 then return name,'named' end
            if c==3 then return 'тому, кого зовут '..name end
            return (c==5 and 'участником' or 'участника')..' по имени '..name
        end
        local title='«'..name..'»'
        if c==1 and not name:find('[A-Za-z]') and many_members(name) then return title,'p',title end
        return community[c]..' '..title,'n',title
    end
    -- L10952-10967. The source of an order, its intermediary and
    -- the official to approach must keep their own cases.
    local function funds(raw)
        if proper(raw) and not raw:find(' ',1,true) and not G.personal(raw,1) and not many_members(raw) then
            return 'у того, кого зовут '..raw..' часть казённых средств'
        end
        local who=party(raw,2)
        if who then return 'у '..who..' часть казённых средств' end
    end
    local function request(raw)
        local target=raw:match('^(.+) look past illicit acts$') or raw:match('^(.+) закрыть глаза на беззаконие$')
        if not target then return end
        local whom=actor_form(target,4) or proper(target) and 'того, кого зовут '..target
        if whom then return 'попросить '..whom..' закрыть глаза на беззаконие' end
    end
    local function duty(raw)
        local exact=raw:match('^demand a portion of the official funds from (.+)$')
            or raw:match('^потребовать часть казённых средств у (.+)$')
        if exact then
            local what=funds(exact)
            if what then return 'потребовать '..what end
            return
        end
        local ask=raw:match('^ask that (.+)$') or raw:match('^попросить, чтобы (.+)$')
        if ask then return request(ask) end
    end
    -- L10992-11006. Only the employer is the subject of "engaged
    -- me". The second person's case is determined by the actual task.
    local function person_slot(raw,c,prep)
        local who=actor_form(raw,c,prep)
        if who then return who end
        if proper(raw) then
            if c==1 then return raw end
            return (c==3 and 'тому' or 'того')..', кого зовут '..raw
        end
    end
    local tasks={
        {'frame','подставить'}, {'abduct','похитить'}, {'assassinate','убить'},
        {'infiltrate','внедриться в'}, {'sabotage the activities of','сорвать планы'},
        {'obtain','добыть'},
    }
    local function contract(raw)
        for _,act in ipairs(tasks) do
            local en,ru=act[1],act[2]
            local slot=raw:match('^'..en..' (.+)$') or raw:match('^'..ru..' (.+)$')
            if slot then
                local target
                if en=='obtain' then
                    target=valuable(slot,4)
                    if not target and proper(bare(slot)) then target='«'..bare(slot)..'»' end
                elseif en=='infiltrate' then
                    local name=bare(slot)
                    if proper(name) then target=community[4]..' «'..name..'»' end
                elseif en=='sabotage the activities of' then
                    local pronoun=G.personal(slot,1)
                    local possessive=({['он']='его',['она']='её',['они']='их',['вы']='ваши',
                        ['мы']='наши',['я']='мои'})[pronoun]
                    if possessive then return 'сорвать '..possessive..' планы' end
                    target=party(slot,2)
                else
                    target=person_slot(slot,4)
                end
                if target then return ru..' '..target end
                return
            end
        end
    end
    local verbs={
        hire={'поручает','поручают','поручаете','поручаем'},
        send={'посылает','посылают','посылаете','посылаем'},
        ask={'просит','просят','просите','просим'},
        tell={'велит','велят','велите','велим'},
    }
    local function employer(raw,action)
        local who,g=party(raw,1)
        if not who or who=='я' then return end
        local verb=verbs[action or 'hire'][who=='вы' and 3 or who=='мы' and 4 or g=='p' and 2 or 1]
        return G.cap(who)..' '..verb
    end
    local function recipient(raw)
        local name,task=raw:match('^(.-) to (.+)$')
        if not name then name,task=raw:match('^(.-) *, чтобы (.+)$') end
        return name,task
    end
    -- L11000-11015. Only accept a complete task after an intermediary.
    -- An isolated "I told" may introduce a story rather than a message.
    local function instruction(raw,depth)
        local result=contract(raw) or duty(raw)
        if result then return result end
        local hire=raw:match('^engage (.+)$') or raw:match('^нанять (.+)$')
        if hire then
            local who=person_slot(hire,4)
            if who then return 'нанять '..who end
            return
        end
        local grant=raw:match('^grant an important position(.*)$') or raw:match('^пожаловать важную должность(.*)$')
        if grant then
            local give='предоставить важную должность'
            if grant=='' then return give end
            if grant==' when one came available' or grant:match('^ *, как только место освободится$') then
                return give..', как только место освободится'
            end
            return
        end
        if depth==0 then return end
        local kind,rest=raw:match('^([^ ]+) (.+)$')
        local ask=kind=='ask' or kind=='попросить'
        if not (ask or kind=='tell' or kind=='передать') then return end
        local name,task=recipient(rest)
        if not name then return end
        local target=person_slot(name,ask and 4 or 3)
        local action=target and instruction(task,depth-1)
        if not action then return end
        if ask then return 'попросить '..target..' '..action end
        return 'передать '..target..' поручение — '..action
    end
    local function relayed(line)
        local via,order=line:match('^Through (.-), (I .+)$')
        if not via then via,order=line:match('^Через (.-), (I .+)$') end
        local prefix='Я '
        if via then
            local who=person_slot(via,4,true)
            if not who then return end
            prefix='Через '..who..' я '
            line=order
        end
        local verb,rest=line:match('^I ([^ ]+) (.+)$')
        if not verb then verb,rest=line:match('^Я (нанимаю) (.+)$') end
        if verb=='engaged' or verb=='нанимаю' or verb=='asked' or verb=='told' then
            local name,task=recipient(rest)
            if not name then return end
            local target=person_slot(name,verb=='told' and 3 or 4)
            local action=target and instruction(task,1)
            if not action then return end
            if verb=='asked' then return prefix..'прошу '..target..' '..action..'.' end
            if verb=='told' then return prefix..'велю '..target..' '..action..'.' end
            return prefix..'нанимаю '..target..'. Задача — '..action..'.'
        end
        if via then return end
        local sender,goal=line:match('^(.-) sent me to engage (.+)$')
        if not sender then sender,goal=line:match('^(.-) посылает меня нанять (.+)$') end
        if sender then
            local who,target=employer(sender,'send'),person_slot(goal,4)
            if who and target then return who..' меня нанять '..target..'.' end
            return
        end
        sender,goal=line:match('^(.-) told me to (.+)$')
        if not sender then sender,goal=line:match('^(.-) велит мне (.+)$') end
        if sender then
            local who,action=employer(sender,'tell'),instruction(goal,1)
            if who and action then return who..' мне '..action..'.' end
            return
        end
        local passive,tail=line:match('^(.-) was asked(.*)$')
        if not passive then passive,tail=line:match('^(.-) получает просьбу(.*)$') end
        if not passive then sender,tail=line:match('^(.-) asked me(.*)$') end
        if not passive and not sender then sender,tail=line:match('^(.-) просит меня(.*)$') end
        local job=tail and (tail:match('^ to (.+)$') or tail:match('^ *, чтобы (.+)$'))
        local action=job and instruction(job,1)
        if not action then return end
        if passive then
            local who=person_slot(passive,4)
            if who then return G.cap(who)..' попросили '..action..'.' end
        else
            local who=employer(sender,'ask')
            if who then return who..' меня '..action..'.' end
        end
    end
    commission=function(text,short)
        if text:sub(-1)~='.' then return end
        local line=text:sub(1,-2)
        local patron,assignment=line:match('^(.-) engaged me to (.+)$')
        if not patron then patron,assignment=line:match('^(.-) поручает мне (.+)$') end
        if patron then
            local order=employer(patron)
            local job=contract(assignment)
            if order and job then return order..' мне '..job..'.' end
        end
        local accused=line:match('^I decided to frame (.+)$') or line:match('^Я решаю подставить (.+)$')
        if accused then
            local target=person_slot(accused,4)
            if target then return 'Я решаю подставить '..target..'.' end
            return
        end
        if line:find('^I asked ') or line:find('^I told ') or line:find('^I engaged ') or line:find('^Through ')
            or line:find('^Через ') or line:find(' me ',1,true) or line:find(' was asked',1,true) or native_order(line) then
            local message=relayed(line)
            if message then return message end
        end
        local serve=line:match('^I serve (.+)$') or line:match('^Я служу (.+)$')
        if serve then
            local to=party(serve,3)
            if to then return 'Я служу '..to..'.' end
            return
        end
        local freelance=line:match('^I have no master, but (.+)$') or line:match('^У меня нет господина, но (.+)$')
        if freelance then
            local master=freelance:match('^(.+) sometimes has need for my services$')
                or freelance:match('^(.+) порой нуждается в моих услугах$')
            local to=master and party(master,3)
            if to then return 'Я никому не служу, но порой мои услуги нужны '..to..'.' end
            return
        end
        local advisor=line:match('^I do not know! +My instructions come from (.+)$')
            or line:match('^Не знаю! +Мне передаёт указания (.+)$')
        if advisor then
            local who,g=party(advisor,1)
            if who then return 'Не знаю! Указания мне '..(g=='p' and 'дают ' or 'даёт ')..who..'.' end
            return
        end
        if not (line:find('official',1,true) or line:find('illicit acts',1,true)
            or line:find('казённых средств',1,true) or line:find('беззаконие',1,true)) then return end
        local from=line:match('^I demand a portion of the official funds from (.+)$')
            or line:match('^Я требую часть казённых средств у (.+)$')
        if from then
            local what=funds(from)
            if what then return 'Я требую '..what..'.' end
            return
        end
        local ask=line:match('^I asked that (.+)$') or line:match('^Я попросил, чтобы (.+)$')
        if ask then
            local raw=ask:match('^(.+) look past illicit acts$') or ask:match('^(.+) закрыть глаза на беззаконие$')
            if not raw then return end
            local whom=actor_form(raw,3,true) or party(raw,3)
            if whom then
                local prep=(whom=='мне' or whom=='всем') and 'ко ' or 'к '
                return 'У меня была просьба '..prep..whom..' — закрыть глаза на беззаконие.'
            end
            return
        end
        local messenger,task=line:match('^I sent (.-) to (.+)$')
        if not messenger then messenger,task=line:match('^По моему поручению (.-) to (.+)$') end
        if messenger then
            local to,what=party(messenger,3),duty(task)
            if to and what then return 'Моё поручение '..to..' — '..what..'.' end
            return
        end
        local sender,goal=line:match('^(.-) sent me to (.+)$')
        if not sender then sender,goal=line:match('^(.-) поручает мне (.+)$') end
        if sender then
            local who,g=party(sender,1)
            local what=duty(goal)
            if who and what then return G.cap(who)..(g=='p' and ' поручают мне ' or ' поручает мне ')..what..'.' end
            return
        end
        local share=line:match('^(.+) demands a portion of my official funds$')
            or line:match('^(.+) требует часть вверенных мне казённых средств$')
        local master=share or line:match('^(.+) asks that I look past illicit acts in my official capacities$')
            or line:match('^(.+) просит меня по долгу службы закрывать глаза на беззаконие$')
        if not master then return end
        local who,g=party(master,1)
        if not who then return end
        if share then return G.cap(who)..(g=='p' and ' требуют ' or ' требует ')..'часть вверенных мне казённых средств.' end
        local job=short and 'на службе' or 'при исполнении обязанностей'
        return G.cap(who)..(g=='p' and ' просят ' or ' просит ')..'меня '..job..' закрывать глаза на беззаконие.'
    end
    local demand={m='должен',f='должна',n='должно',p='должны'}
    local refuse={['я']='буду',['мы']='будем',['ты']='будешь',['вы']='будете'}
    local offer={['я']='предлагаю',['мы']='предлагаем',['ты']='предлагаешь',['вы']='предлагаете'}
    local function payment(receives)
        local to,_,_,who=party(receives,3)
        if to then return who and to..' дань' or 'дань '..to end
    end
    local function parties(left,right)
        local a,_,first=party(left,5)
        local b,_,second=party(right,5)
        if a and b then return first and second and 'сообществами '..first..' и '..second or a..' и '..b end
    end
    local function between(both)
        local result
        -- An "and" can be part of a name. Accept only one unambiguous
        -- split in which both sides are complete participants.
        for _,link in ipairs({' and ',' и '}) do
            for left,right in boundaries(both,link) do
                local pair=parties(both:sub(1,left-1),both:sub(right+1))
                if pair then
                    if result then return end
                    result=pair
                end
            end
        end
        return result
    end
    local peace={
        {'Offer peace between ','Предложить заключение мира между ','Предложить мир между '},
        {'Refuse to make peace between ','Отказаться от установления мира между ','Отвергнуть предложение о мире между '},
        {'Agree to make peace between ','Согласиться на установление мира между ','Согласиться на мир между '},
    }
    local proposals={
        {'Demand that ','Потребовать, чтобы ','Потребовать, чтобы '},
        {'Offer to have ','Предложение иметь ','Предложить, чтобы ','Предложить'},
        {'Refuse to have ','Отказаться получить ','Не соглашаться на то, чтобы ','Отказаться'},
        {'Agree to have ','Согласиться получить ','Согласиться на то, чтобы ','Согласиться'},
    }
    local ending={m='',f='а',n='о',p='и'}
    local hold={['я']='удерживаю',['мы']='удерживаем',['ты']='удерживаешь',['вы']='удерживаете'}
    local function political_topic(text)
        local links=text:match('^Go into (.+)$') or text:match('^Зайти в (.+)$')
        if links then
            local left,right=links:match("^(.+)'s relationship with (.+)$")
            -- L13575 drops the possessive and has no leading space.
            if not left then left,right=links:match('^(.-) ?отношения с (.+)$') end
            local sides=left and parties(left,right)
            if sides then return 'Рассказать об отношениях между '..sides end
            return
        end
        local control=text:match('^Summarize the hold of (.+)$') or text:match('^Рассказать о владельцах (.+)$')
        if control then
            local raw=control:match('^(.+) on its territory$') or control:match('^(.+) на территории$')
            if not raw then return end
            local name,g,_,who=party(raw,1)
            if name then
                local verb=hold[who] or (g=='p' and 'удерживают' or 'удерживает')
                return 'Рассказать, насколько прочно '..name..' '..verb..' свои земли'
            end
            return
        end
        local rival=text:match('^Summarize your views on the opposition to (.+)$')
            or text:match('^Рассказать о ваших взглядах на оппозицию к (.+)$')
            or text:match('^Высказать мнение о тех, кто выступает против (.+)$')
        local troops=text:match('^Summarize the local disposition of the forces of (.+)$')
            or text:match('^Рассказать о расположении войск (.+)$')
        local flight=text:match('^Describe the refugees created by the attack of (.+)$')
            or text:match('^Рассказать о беженцах от атаки (.+)$')
            or text:match('^Рассказать о беженцах после нападения (.+)$')
        local source=rival or troops or flight
        if source then
            local place
            if flight then
                local attacker,site=merchandise.goal(flight,' on ',' на ')
                if site then
                    source,place=attacker,settlement(site,4)
                    if not place then return end
                elseif landmark(flight) then
                    local target=settlement(flight,4)
                    if target then return 'Рассказать о беженцах после нападения на '..target end
                    return
                end
            end
            local owner=raiders[bare(source)] or party(source,2)
            if not owner then return end
            if rival then return 'Высказать мнение о тех, кто выступает против '..owner end
            local pro=rulers[G.personal(source,1)]
            if troops then
                local army=pro and G.possessive(pro,4,1)..' войска' or 'войска '..owner
                return 'Рассказать, где здесь стоят '..army
            end
            local event=pro and G.possessive(pro,3,2)..' нападения' or 'нападения '..owner
            return 'Рассказать о беженцах после '..event..(place and ' на '..place or '')
        end
        local view=text:match('^Summarize your views on (.+)$') or text:match('^Рассказать о своих взглядах на (.+)$')
        local what=view and subject(view,6)
        if what then return 'Высказать своё мнение '..about(what) end
    end
    treaty_topic=function(text)
        if text:find('^Summarize ') or text:find('^Describe the refugees ') or text:find('^Рассказать о ')
            or text:find('^Высказать мнение о тех, кто выступает против ')
            or text:find('^Go into ') or text:find('^Зайти в ') then return political_topic(text) end
        if text:find('peace between ',1,true) or text:find('мир[ае]? между ') then
            local head,both=split_prompt(text,peace,true)
            local sides=both and between(both)
            if sides then return head[3]..sides end
            return
        end
        if not text:find('homage ',1,true) and not text:find('tribute ',1,true)
            and not text:find('дань ',1,true) and not text:find('дани от ',1,true) then return end
        local cancel=text:match('^Cancel tribute from (.+)$') or text:match('^Отменить получение дани от (.+)$')
        if cancel then
            local who=party(cancel,2)
            if who then return 'Прекратить взимать дань '..G.gear_preposition('с',who)..' '..who end
            return
        end
        local head,terms=split_prompt(text,proposals,true)
        if not head then return end
        local source,to=terms:match('^(.-) pay homage to (.+)$')
        if not source then source,to=terms:match('^(.-) платить дань (.+)$') end
        local from
        if not source then source,from=terms:match('^(.-) accept homage from (.+)$') end
        if not source then source,from=terms:match('^(.-) принять дань от (.+)$') end
        if not source then return end
        local name,g,_,who=party(source,1)
        if not name then return end
        local other=to and payment(to) or from and party(from,2)
        if other then
            if who=='я' then
                if head[4] then return head[4]..(to and ' платить ' or ' принимать дань от ')..other end
                return
            end
            if g=='named' then name,g='участник по имени '..name,'m' end
            local action=to and ' платил' or ' принимал'
            return head[3]..name..action..ending[g]..(to and ' ' or ' дань от ')..other
        end
    end
    -- X11058-67 and X11087-88 report a reply. The party making a
    -- demand receives tribute, while the party making an offer pays it.
    local reports={
        {' refused an offer of peace from ',' отказался от предложения мира от ',' отклонил предложение мира от ',
            m='отклонил',f='отклонила',n='отклонило',p='отклонили'},
        {' accepted a peace offer from ',' принял предложение мира от ',
            m='принял',f='приняла',n='приняло',p='приняли'},
        {' refused ',' отказался ',m='отказался',f='отказалась',n='отказалось',p='отказались'},
        {' agreed to ',' согласился на ',m='согласился',f='согласилась',n='согласилось',p='согласились'},
        {' informed ',' осведомлён ',' сообщил ',m='сообщил',f='сообщила',n='сообщило',p='сообщили'},
    }
    local function treaty_news(text)
        if not (text:find('peace ',1,true) or text:find('tribute ',1,true)
            or text:find('мира от ',1,true) or text:find('дань ',1,true) or text:find('дани от ',1,true)) then return end
        local body=text:match('^I hear that (.+)%.$') or text:match('^I hear (.+)%.$')
            or text:match('^I heard that (.+)%.$') or text:match('^Я слышу (.+)%.$')
            or text:match('^Я слышал, что (.+)%.$') or text:match('^Говорят, что (.+)%.$')
            or text:match('^До меня дошёл слух, что (.+)%.$')
        if not body then return end
        local summary,conflict=merchandise.goal(body,' regarding the conflict between ',' относительно конфликта между ')
        local tail='. Речь идёт о конфликте между '
        if not conflict then
            summary,conflict=merchandise.goal(body,' to stop the conflict between ',' остановить конфликт между ')
            tail=', чтобы положить конец конфликту между '
        end
        if conflict then
            local sides=between(conflict)
            if not sides then return end
            tail=tail..sides
        else tail='' end
        for i,row in ipairs(reports) do
            for _,link in ipairs(row) do
                local left,right=merchandise.goal(summary,link)
                if right then
                    local subject,g=party(left,1)
                    if not subject then return end
                    local verb=g=='named' and '— вот кто '..row.m or row[g]
                    local action
                    if i<=2 then
                        local other=party(right,2)
                        if other then action='предложение мира от '..other end
                    elseif i<=4 then
                        local what=bare(right)
                        local demand=what:match('^demand of tribute from (.+)$')
                            or what:match('^потребовал дань с (.+)$') or what:match('^требование дани от (.+)$')
                        local offer=what:match('^offer of tribute from (.+)$') or what:match('^предложение дани от (.+)$')
                        local to=demand and payment(demand)
                        local from=offer and party(offer,2)
                        if to then action='платить '..to
                        elseif from then action='принимать дань от '..from end
                    else
                        local target=right:match('^(.+) that tribute would no longer be offered$')
                            or right:match('^(.+) эта дань больше не может быть предложена$')
                            or right:match('^(.+), что дань больше платить не будут$')
                        local who=target and party(target,3)
                        if who then action=who..', что дань больше платить не будут' end
                    end
                    if action then return 'Говорят, '..subject..' '..verb..' '..action..tail..'.' end
                    return
                end
            end
        end
    end
    treaty_speech=function(text)
        local report=treaty_news(text)
        if report then return report end
        local call,mark=text:match('^Let there be peace between (.+)([.!])$')
        if not call then call,mark=text:match('^Да воцарится мир между (.+)([.!])$') end
        if call then
            local sides=between(call)
            if sides then return 'Да будет мир между '..sides..mark end
            return
        end
        if not text:find('pay homage to ',1,true) and not text:find('платить дань ',1,true) then return end
        local warning=text:match('^(.-) or suffer the consequences%.$') or text:match('^(.-) ?, иначе пеняйте на себя%.$')
        local clause=warning or text:match('^(.+)%.$')
        if not clause then return end
        local payer,to=clause:match('^(.-) must pay homage to (.+)$')
        if not payer then payer,to=clause:match('^(.-) обязан платить дань (.+)$') end
        local must=payer~=nil
        if warning and not must then return end
        if not payer then payer,to=clause:match('^(.-) will no longer pay homage to (.+)$') end
        if not payer then payer,to=clause:match('^(.-) больше не будет платить дань (.+)$') end
        local stop=payer~=nil
        if not payer then payer,to=clause:match('^(.-) offers? to pay homage to (.+)$') end
        if not payer then payer,to=clause:match('^(.-) предлагает платить дань (.+)$') end
        if not payer then return end
        local name,g,_,who=party(payer,1)
        local dues=payment(to)
        if not name or not dues then return end
        local verb
        if must and g=='named' then
            return 'Пусть '..name..' платит '..dues..(warning and ', иначе пеняйте на себя.' or '.')
        elseif must and who=='я' then name,verb='мне','придётся'
        elseif must then verb=demand[g]
        elseif stop then verb='больше не '..(refuse[who] or (g=='p' and 'будут' or 'будет'))
        else verb=offer[who] or (g=='p' and 'предлагают' or 'предлагает') end
        return G.cap(name)..' '..verb..' платить '..dues..(warning and ', иначе пеняйте на себя.' or '.')
    end
end
local function named_title(s)
    s=bare(s)
    local name=s:match('^«([^«»]+)»$') or s:match('^"([^"]+)"$')
    if name or proper(s) then return '«'..(name or s)..'»' end
end
local function trade_site(s,c,short)
    local key=bare(s)
    local site=landmark(key)
    if site then return site_form(site,c) end
    local kind,name=key:match('^([^ ]+) (.+)$')
    local noun=places[kind=='Деревня' and 'деревня' or kind]
    if noun then
        local title=named_title(name)
        if title then return site_form(noun,c)..' '..title end
        return
    end
    local title=named_title(key)
    if title then return short and title or G.inflect('поселение',c)..' '..title end
end
-- An explicit plural is the only cue that we have a list rather
-- than a single name. A second unquoted "and" is ambiguous.
local function named_list(s,resolve)
    resolve=resolve or named_title
    local first,last
    for _,link in ipairs({' and ',' и '}) do
        for left,right in boundaries(s,link) do
            if first then return end
            first,last=s:sub(1,left-1):gsub(',$',''),s:sub(right+1)
        end
    end
    if not first then return end
    local names,start={},1
    for left,right in boundaries(first,', ') do
        local title=resolve(first:sub(start,left-1))
        if not title then return end
        names[#names+1],start=title,right+1
    end
    local a,b=resolve(first:sub(start)),resolve(last)
    if not a or not b then return end
    names[#names+1],names[#names+2]=a,b
    return G.list(names)
end
local function counted_noun(amount,one,few,many)
    local digits=G.d.num[amount] or amount
    if not digits or #digits>9 or not digits:find('^%d+$') then return end
    local n=tonumber(digits)
    if n%100>=11 and n%100<=14 then return n,many end
    if n%10==1 then return n,one end
    if n%10>=2 and n%10<=4 then return n,few end
    return n,many
end
local function trade_count(amount)
    return counted_noun(amount,'деревня','деревни','деревень')
end
local function contender(raw)
    local name=bare(raw)
    return forces[name] or actor_form(raw,1) or proper(name) and '«'..name..'»'
end
local function refugees(text)
    if not text:find(' fled',1,true) and not text:find(' vying for control.',1,true)
        and not text:find(' за власть.',1,true) and not text:find(' беж',1,true) then return end
    local small=text:match('^No fewer than (.+)$') or text:match('^Никак не меньше (.+)$')
    local count=small or text:match('^There are no fewer than (.+)$') or text:match('^Здесь не меньше (.+)$')
    if count then
        local amount
        if small then amount=count:match('^(.+) groups fled%.$') or count:match('^(.+) отрядов бежало%.$')
        else amount=count:match('^(.+) other groups vying for control%.$')
            or count:match('^(.+) других отрядов борются за власть%.$') end
        local n,form=counted_noun(amount,'отряд','отряда','отрядов')
        if not n then return end
        local one=form=='отряд'
        local head=small and (one and 'Бежал' or 'Бежали') or (one and 'За власть борется ещё' or 'За власть борются ещё')
        return head..' как минимум '..n..' '..form..'.'
    end
    local rivals=text:match('^(.+) are vying for control%.$') or text:match('^(.+) борются за власть%.$')
    if rivals then
        local groups=forces[bare(rivals)] or named_list(rivals,contender)
        if groups then return 'За власть борются '..groups..'.' end
        return
    end
    local source=text:match('^(.+) fled before the attack%.$') or text:match('^(.+) бежит ещё до нападения%.$')
    if not source then return end
    local name=bare(source)
    local who=actor_form(source,1) or relative(G.uncap(source),1)
    local ending=' ещё до нападения.'
    if who then
        if who=='я' or who=='ты' then return G.cap(G.personal(source,3))..' удалось бежать'..ending end
        return G.cap(who)..' '..past(who,'бежал','бежала','бежало','бежали')..ending
    end
    if forces[name] then return G.cap(forces[name])..' бежали'..ending end
    if not proper(name) then return end
    if many_members(name) then return '«'..name..'» бежали'..ending end
    if name~=source then return 'Отряд «'..name..'» бежал'..ending end
    return 'Среди тех, кто бежал ещё до нападения, — '..name..'.'
end
local function army_owner(raw)
    local name=bare(raw)
    local who=raiders[name] or actor_form(raw,2) or creature_target(raw,2) or G.party_members(raw,2)
    if who then return who end
    if proper(name) then return 'сообщества «'..name..'»' end
end
local function army(raw,c)
    local noun=c==2 and 'армии' or 'армия'
    local whose=G.possessive(rulers[G.personal(raw,1)],2,c)
    if whose then return whose..' '..noun end
    local owner=army_owner(raw)
    if owner then return noun..' '..owner end
end
local function advance(text)
    local march=text:match('^The army of (.+)$') or text:match('^Армия (.+)$')
    if not march then return end
    local actor,stop=march:match('^(.+) is marching here([.!])$')
    if not actor then actor,stop=march:match('^(.+) марширует здесь([.!])$') end
    if not actor then actor,stop=march:match('^(.+) идёт сюда([.!])$') end
    local where='сюда'
    if not actor then
        local site
        actor,site,stop=march:match('^(.+) is marching on (.+)([.!])$')
        if not actor then actor,site,stop=march:match('^(.+) марширует по (.+)([.!])$') end
        if not actor then actor,site,stop=march:match('^(.+) идёт на (.+)([.!])$') end
        local place=site and settlement(site,4)
        if not place then return end
        where='на '..place
    end
    local soldiers=army(actor,1)
    if soldiers then return G.cap(soldiers)..' идёт '..where..stop end
end
local function occupation(text)
    if not text:find('conquered',1,true) and not text:find('destroyed',1,true)
        and not text:find(' был разрушен',1,true) and not text:find(' была завоёвана',1,true)
        and not text:find('^Это место было захвачено') then return end
    local hear=text:match('^I heard that (.+)$') or text:match('^I hear that (.+)$') or text:match('^Я слышал, что (.+)$')
        or text:match('^До меня дошёл слух, что (.+)$') or text:match('^Говорят, что (.+)$')
    local function result(line)
        return (hear and 'Говорят, '..line or G.cap(line))..'.'
    end
    local body=(hear or text):gsub('%.$','')
    if hear then
        local lost=body:match('^(.+) was destroyed$') or body:match('^(.+) был разрушен$')
        if lost then
            local item=valuable(lost,4)
            if item then return result(item..' уничтожили') end
            local place=settlement(lost,4)
            if place then return result(place..' разрушили') end
            return
        end
    end
    local target,source=body:match('^(.+) has been conquered(.*)$')
    if not target then target,source=body:match('^(.+) была завоёвана(.*)$') end
    if not target and body:find('^Это место было захвачено') then
        target,source='This place',body:match('^Это место было захвачено(.*)$')
    end
    if not target then return end
    local site=(target=='This place' or target=='this place') and 'это место' or settlement(target,4)
    if not site then return end
    if source=='' then return result(site..' захватили') end
    local victor=source:match('^ by (.+)$') or source:match('^ рядом с (.+)$')
    if not victor then return end
    local troops=victor:match('^the army of (.+)$') or victor:match('^армия (.+)$')
    local who=troops and army(troops,1) or actor_form(victor,1)
    if who=='я' or who=='ты' then return result(G.personal(victor,3)..' удалось захватить '..site) end
    if who then return result(site..' '..past(who,'захватил','захватила','захватило','захватили')..' '..who) end
    local name=bare(victor)
    if not proper(name) then return end
    if name~=victor or many_members(name) then
        local verb=many_members(name) and ' захватили ' or ' захватило сообщество '
        return result(site..verb..'«'..name..'»')
    end
    return result('тому, кого зовут '..name..', удалось захватить '..site)
end
local realm_news
do
    local laws={
        ['the law is absolute']='закон непреложен',['закон абсолютен']='закон непреложен',
        ['the blood-drinker allows no chattel to rise']='кровопийца не даёт рабам восстать',
        ['кровопийца не даёт своим рабам возможности для восстания']='кровопийца не даёт рабам восстать',
    }
    local domains={kingdom='королевство',empire='империя'}
    include_native(domains)
    local function domain(raw,c)
        local nation=domains[bare(raw)]
        if nation then return G.inflect(nation,c) end
        if raw=='this place' or raw=='этого места' then return c==5 and 'этим местом' or 'это место' end
        return settlement(raw,c)
    end
    local function residence(body)
        local other=body:match('^(.+) is also located here$') or body:match('^(.+) тоже находится здесь$')
        local great=body:match('^(.+) abides here in magnificence$')
            or body:match('^(.+) пребывает здесь во всём своём величии$')
        local ruler,rule=body:match('^(.+) is here, and (.+)$')
        if not ruler then ruler,rule=body:match('^(.+) здесь, а (.+)$') end
        local raw=other or great or ruler
        if not raw then return end
        -- A seat can belong to a person as well as a community. A bare
        -- proper name alone proves neither. Keep it as the subject so no
        -- guessed title, gender or genitive endings enter the report.
        if proper(raw) and not G.personal(raw,1) and not many_members(raw) then
            if other then return raw..' тоже имеет здесь резиденцию.' end
            if great then return raw..' занимает здесь великолепную резиденцию.' end
            if laws[rule] then return raw..' имеет здесь резиденцию, и '..laws[rule]..'.' end
            return
        end
        local owner=army_owner(raw)
        if not owner then return end
        local whose=G.possessive(rulers[G.personal(raw,1)],2,1)
        local seat=whose and whose..' резиденция' or 'резиденция '..owner
        if other then return 'Здесь также находится '..seat..'.' end
        if great then return 'Здесь возвышается '..seat:gsub('резиденция','великолепная резиденция',1)..'.' end
        if laws[rule] then return 'Здесь '..seat..', и '..laws[rule]..'.' end
    end
    local function control(body)
        local capital=body:match('^(.+) from this capital as well$') or body:match('^(.+) из этой же столицы$')
        local rule=capital or body
        local raw,land=rule:match('^(.+) has occupied (.+)$')
        if not raw then raw,land=rule:match('^(.+) занимает (.+)$') end
        local occupied=raw~=nil
        if not raw then raw,land=rule:match('^(.+) rules (.+)$') end
        if not raw then raw,land=rule:match('^(.+) правит (.+)$') end
        if not raw then raw,land=rule:match('^(I) rule (.+)$') end
        if not raw then raw,land=rule:match('^(Я) правлю (.+)$') end
        if not raw then return end
        local place=domain(land,occupied and 4 or 5)
        if not place then return end
        local who=actor_form(raw,1)
        local name=bare(raw)
        if not who and not proper(name) then return end
        local group=not who and (raw~=name or many_members(name))
        local plural=group and many_members(name)
        local title=who or group and '«'..name..'»' or name
        if occupied then
            if capital then return end
            if who=='я' or who=='ты' or not who and not plural then
                return G.cap(title)..(who=='я' and ' занимаю ' or who=='ты' and ' занимаешь ' or ' занимает ')..place..'.'
            end
            local verb=plural and 'заняли' or past(who,'занял','заняла','заняло','заняли')
            return G.cap(title)..' '..verb..' '..place..'.'
        end
        local verb=plural and 'правят' or ({['я']='правлю',['ты']='правишь',['мы']='правим',
            ['вы']='правите',['они']='правят',['все']='правят'})[who] or 'правит'
        if capital then return 'Из этой же столицы '..title..' '..verb..' и '..place..'.' end
        return G.cap(title)..' '..verb..' '..place..'.'
    end
    local function proclaim(text)
        local slogan=text:match('^(.+) forever!$') or text:match('^(.+) навек!$')
        if slogan then
            local who=actor_form(slogan,1)
            local name=bare(slogan)
            if not who and proper(name) then who=name==slogan and name or '«'..name..'»' end
            if who then return G.cap(who)..' навеки!' end
            return
        end
        local body=text:match("^I'm in charge of (.+)!$") or text:match('^Под моим началом теперь (.+)!$')
        if not body then return end
        local site,leader=body:match('^(.-) now%. +Make way for (.+)$')
        if not site then site,leader=body:match('^(.-) ?%. +Дорогу (.+)$') end
        if not site then return end
        local place=domain(site,5)
        if not place then return end
        local claim=place=='этим местом' and 'Теперь здесь распоряжаюсь я. ' or 'Теперь я управляю '..place..'. '
        local whom=actor_form(leader,3)
        if whom then return claim..'Дорогу '..whom..'!' end
        local name=bare(leader)
        if not proper(name) then return end
        local verb=many_members(name) and 'Идут ' or 'Идёт '
        return claim..'Расступитесь! '..verb..(name==leader and name or '«'..name..'»')..'!'
    end
    realm_news=function(text)
        if text:sub(-1)=='!' then return proclaim(text) end
        if text:sub(-1)~='.' then return end
        local body=text:sub(1,-2)
        local aside=body:match('^Not that it matters, as (.+)$') or body:match('^Впрочем, это не так важно, ведь (.+)$')
        body=aside or body
        local seat=body:match('^[Tt]he seat of (.+)$') or body:match('^Резиденция (.+)$')
        local lead=aside and 'Впрочем, это не так важно. ' or ''
        if seat then
            local statement=residence(seat)
            if statement then return lead..statement end
            return
        end
        if body:find(' rul',1,true) or body:find(' occupied ',1,true) or body:find(' правит ',1,true)
            or body:find(' занимает ',1,true) or body:find('^Я правлю ') then
            local statement=control(body)
            if statement then return lead..statement end
            return
        end
        local raw,kind=body:match('^(.+) is a group of (.+)$')
        if not raw then raw,kind=body:match('^(.+) — это отряд (.+)$') end
        local troop=kind and raiders[bare(kind)]
        if not troop or not proper(bare(raw)) then return end
        local band=troop=='бандитов' or troop=='головорезов' or troop=='разбойников' or troop=='воров'
        return lead..'«'..bare(raw)..'» — '..(band and 'шайка ' or 'отряд ')..troop..'.'
    end
end
local function flight(tail,short)
    local attack=tail:match('^(.-) descended upon the place$') or tail:match('^(.-) обрушились на это место$')
    local place,ending=tail,''
    if attack then
        local owner
        place,owner=attack:match('^(.-) just before an army(.*)$')
        if not place then place,owner=attack:match('^(.-) прямо перед армией(.*)$') end
        if not place then return end
        local troops='армии'
        if owner~='' then
            troops=army(owner:gsub('^ of ',''):gsub('^ ',''),2)
            if not troops then return end
        end
        ending=(short and ' до нападения ' or ' перед самым нападением ')..troops
    end
    if place=='' then return attack and 'успели уйти'..ending or 'спаслись бегством' end
    place=G.trim(place):gsub('^from ',''):gsub('^из ','')
    if not attack then
        local origin=location(place,true)
        if origin then return 'бежали '..origin end
        return
    end
    local site=settlement(place,4)
    if site then return (short and 'покинул ' or 'успели покинуть ')..site..ending end
end
local function withdrawal(text,short)
    local body=text:match('^I hear that refugees calling themselves (.+)%.$')
        or text:match('^Я слышал, что беженцы называют себя (.+)%.$')
        or text:match('^Говорят, беженцы, назвавшие себя (.+)%.$')
    local band=text:match('^We banded up as (.+)%.$') or text:match('^Мы объединились как (.+)%.$')
    if body or band then
        local name,tail
        if body then
            local moving=body:match('^(.+) moved on in search of a better future$')
                or body:match('^(.+) ушёл на поиски лучшего будущего$')
                or body:match('^(.+) отправились дальше в поисках лучшей жизни$')
            if moving and proper(bare(moving)) then
                if short then return 'Говорят, отряд «'..bare(moving)..'» отправился искать лучшей жизни.' end
                return 'Говорят, беженцы, назвавшие себя «'..bare(moving)..'», отправились дальше в поисках лучшей жизни.'
            end
            name,tail=body:match('^(.-) fled(.*)$')
            -- L13344 can use either D30771 or X8340 without a leading space.
            if not name then name,tail=body:match('^(.-) обращается в бегство(.*)$') end
            if not name then name,tail=body:match('^(.-) ?бежал(.*)$') end
        else
            name,tail=band:match('^(.-) and escaped(.*)$')
            if not name then name,tail=band:match('^(.-) и сбежал(.*)$') end
            if not name then name,tail=band:match('^(.-) и спаслись бегством(.*)$') end
        end
        if not name or not proper(bare(name)) then return end
        local title='«'..bare(name)..'»'
        local action=flight(tail,short and body)
        if not action then return end
        if band then return 'Мы объединились в отряд '..title..' и '..action..'.' end
        if short and action:find('^покинул ') then return 'Говорят, отряд '..title..' '..action..'.' end
        return 'Говорят, беженцы, назвавшие себя '..title..', '..action..'.'
    end
    local formed=text:match('^We formed (.+)%.$') or text:match('^Мы создали (.+)%.$')
    if formed then
        local name=formed:match('^(.+) in order to find better lives$') or formed:match('^(.+) в поисках лучшей жизни$')
        if name and proper(bare(name)) then return 'Мы создали отряд «'..bare(name)..'», чтобы вместе искать лучшей жизни.' end
        return
    end
    local out=text:match('^We had to pull out of (.+)%.$') or text:match('^Нам пришлось уйти из (.+)%.$')
    if not out then return end
    local place,ruler=out:match('^(.-) after the horrible mismanagement of (.+)$')
    if not place then place,ruler=out:match('^(.-) после полной бесхозяйственности (.+)$') end
    local site=place and settlement(place,4)
    if not site then return end
    local whose=G.possessive(rulers[G.personal(ruler,1)],3,2)
    local who=actor_form(ruler,2)
    if who then
        local cause=whose and whose..' бездарного правления' or 'бездарного правления '..who
        return 'Нам пришлось покинуть '..site..' из-за '..cause..'.'
    end
    local name=bare(ruler)
    if proper(name) then
        local verb=many_members(name) and 'правят' or 'правит'
        local label=name~=ruler and '«'..name..'»' or name
        return 'Из-за того, как скверно '..verb..' '..label..', нам пришлось покинуть '..site..'.'
    end
end
local function gang_news(text,short)
    local rumor=text:match('^There are foul goings%-on (.+)%.$') or text:match('^Грязные делишки ведутся (.+)%.$')
    if rumor then
        local here=rumor=='around here' or rumor=='недалеко отсюда'
        local site=rumor:match('^over at (.+)$') or rumor:match('^там, в (.+)$')
        local where=here and 'поблизости' or site and location(site,false)
        if where then return G.cap(where)..' творится что-то неладное.' end
        return
    end
    local body=text:match('^A bandit gang calling itself (.+)%.$')
        or text:match('^Банда преступников, называющих себя (.+)%.$')
    if not body then return end
    -- Neither L13474 nor L13475 includes a space or a closing comma.
    local group,site=body:match('^(.-)has been harassing people right here on the streets of (.+)$')
    if not group then group,site=body:match('^(.-)донимал людей здесь, на улицах (.+)$') end
    if not group then group,site=body:match('^(.-)донимает людей прямо здесь, на улицах (.+)$') end
    local street=group~=nil
    if not group then group,site=body:match('^(.-)has been harassing people over in (.+)$') end
    if not group then group,site=body:match('^(.-)сильно донимает людей в (.+)$') end
    if not group then group,site=body:match('^(.-)донимает людей в (.+)$') end
    if not group then return end
    local where=settlement(site,2)
    if not where then return end
    group=G.trim(group):gsub(',$','')
    local name,leader=group:match('^(.-), led by (.+)$')
    if not name then name,leader=group:match('^(.-), во главе с (.+)$') end
    name=bare(name or group)
    if not proper(name) then return end
    local title='Банда «'..name..'»'
    local ending='.'
    if leader then
        local who=actor_form(leader,5,true)
        if who then title=title..' во главе '..G.gear_preposition('с',who)..' '..who
        elseif proper(leader) then ending=(short and '. Во главе — ' or '. Ею командует ')..leader..'.'
        else return end
    end
    local act=street and (short and ' бесчинствует на улицах ' or ' донимает людей прямо здесь, на улицах ')
        or ' донимает жителей '
    return title..act..where..ending
end
local function market(text,short)
    local largest=text:match('^The largest of these is (.+)%.$') or text:match('^Крупнейшее из них — (.+)%.$')
    if largest then
        local title=named_title(largest)
        if title then return 'Крупнее всех — '..title..'.' end
        return
    end
    if text:find('^There are ') then
        local other=text:match('^There are (.-) other villages which utilize the market there%.$')
            or text:match('^There are (.-) других деревень торгуют на том рынке%.$')
        local amount=other or text:match('^There are (.-) villages which utilize the market here%.$')
            or text:match('^There are (.-) деревень торгуют на здешнем рынке%.$')
        local n,form=trade_count(amount)
        if n then
            return (other and 'На том рынке ' or 'На здешнем рынке ')..(form=='деревня' and 'торгует ' or 'торгуют ')
                ..(other and 'ещё ' or '')..n..' '..form..'.'
        end
        return
    end
    if not (text:find(' trad',1,true) or text:find(' market ',1,true) or text:find(' торг',1,true)) then return end
    local home,place=text:match('^The people of (.-) go to (.+) to trade%.$')
    if not home then home,place=text:match('^Жители (.-) ездят в (.+) торговать%.$') end
    if home then
        local origin=trade_site(home,2)
        local where=landmark(place) and travel_to(place)
        if not where then
            local to=trade_site(place,4)
            if to then where='в '..to end
        end
        if origin and where then return 'Жители '..origin..' ездят торговать '..where..'.' end
        return
    end
    local city,amount=text:match('^(.-) trades directly with no fewer than (.+) other major settlements%.$')
    if not city then city,amount=text:match('^(.-) ведёт прямую торговлю по меньшей мере с (.+) других крупных поселений%.$') end
    if city then
        local site=trade_site(city,1,short)
        local n,form=trade_count(amount)
        if site and n then
            local others=form=='деревня' and ' другим крупным поселением.' or ' другими крупными поселениями.'
            return G.cap(site)..' напрямую торгует как минимум с '..n..others
        end
        return
    end
    local town,partner=text:match('^(.-) engages in trade with (.+)%.$')
    if not town then town,partner=text:match('^(.-) торгует с (.+)%.$') end
    if town then
        local a,b=trade_site(town,1),trade_site(partner,5)
        if a and b then return G.cap(a)..' торгует с '..b..'.' end
        return
    end
    local sites=text:match('^The villages (.+)%.$') or text:match('^Деревни (.+)%.$')
    if sites then
        local there=sites:match('^(.+) also utilize the market there$') or sites:match('^(.+) тоже торгуют на том рынке$')
        local group=there or sites:match('^(.+) utilize the market here$') or sites:match('^(.+) торгуют на здешнем рынке$')
        local list=group and named_list(group)
        if list then return 'Деревни '..list..(there and ' тоже торгуют на том рынке.' or ' торгуют на здешнем рынке.') end
        return
    end
    local only,where=text:match('^(.-) is the only other settlement to utilize the market ([a-z]+)%.$')
    if not only then
        only,where=text:match('^(.-) — единственное из оставшихся поселений, которое торгует на (.-) рынке%.$')
    end
    local locale=({here='здешнем',there='том',['здешнем']='здешнем',['том']='том'})[where]
    local site=only and trade_site(only,1)
    if site and locale then return 'Из других поселений на '..locale..' рынке торгует только '..site..'.' end
end
local function patrols(text)
    local route=text:match('^There are guards patrolling (.+)%.$') or text:match('^Стража патрулирует (.+)%.$')
    local sites=route or text:match('^There are guards in (.+)%.$') or text:match('^Стража есть в (.+)%.$')
    if sites then
        local lead=route and 'Стража патрулирует ' or ''
        local ending=route and '.' or ' есть стража.'
        -- A single place name may contain "and". Only split a list
        -- when all of its entries are known types of landmarks.
        if proper(sites) then
            return G.cap(lead..(route and 'местность «' or 'в местности «')..sites..'»'..ending)
        end
        local single=landmark(sites)
        local items=single and {sites} or G.words(sites:gsub(',? and ',', '):gsub(',? и ',', '),', ')
        local list={}
        for _,raw in ipairs(items) do
            local place=landmark(raw)
            if not place then return end
            list[#list+1]=route and site_form(place,4) or location(raw,false)
        end
        return G.cap(lead..G.list(list)..ending)
    end
    local patrol=text:match('^There is a long%-ranging patrol (.+)%.$') or text:match('^Есть и дальний дозор (.+)%.$')
    if not patrol then return end
    local from=patrol:match('^from (.+)$') or patrol:match('^из (.+)$')
    local place=from or patrol:match('^in (.+)$') or patrol:match('^в (.+)$')
    if place then
        local where=location(place,from)
        if where then return G.cap(where)..(from and ' выходит дальний дозор.' or ' есть дальний дозор.') end
    end
    local nearby=patrol:match('^around (.+)$')
    local site=nearby and landmark(nearby)
    if site then return 'Окрестности '..site_form(site,2)..' обходит дальний дозор.' end
end
local building_hint,venue_hint
do
    local near={}
    for _,row in ipairs({
        {'this spire','эта вершина'}, {'these catacombs','эти катакомбы'},
        {'this tomb','эта гробница'}, {'this market','этот рынок'}, {'these sewers','эта канализация'},
        {'this dungeon','эта темница'}, {'this library','эта библиотека'}, {'this temple','этот храм'},
        {'this tower','эта башня'}, {'this establishment','это заведение'}, {'this guildhall','этот зал гильдии'},
        {'this hospital','этот госпиталь'}, {'this keep','эта крепость'}, {'this hall','этот зал'},
        {'this counting house','этот счётный двор'},
    }) do
        local word,noun=row[2]:match('^([^ ]+) (.+)$')
        local form=word=='эти' and 'этих' or word=='эта' and 'этой' or 'этом'
        local prep=directions[noun] and 'на ' or 'в '
        local phrase=prep..form..' '..site_form(noun,6)
        near[row[1]],near[row[2]]=phrase,phrase
    end
    building_hint=function(text)
        local first=text:match('^Search first in (.+)%.$') or text:match('^Сначала поищи в (.+)%.$')
        local site=first or text:match('^We are in (.+)%.$') or text:match('^Мы в (.+)%.$')
        local room=text:match('^Your room is (.+)%.$') or text:match('^Ваша комната — (.+)%.$')
        local far
        if room then
            if room=='somewhere' or room=='где-то' then return 'Ваша комната где-то здесь.' end
            far=room:match('^somewhere (.+)$') or room:match('^где%-то (.+)$')
            site=(far or room):match('^in (.+)$') or (far or room):match('^в (.+)$')
        end
        if not site then return end
        if text:find('^Мы в ') and proper(site) and not site:find('[A-Za-z]') then return end
        -- Only a location slot can disambiguate the native L14761 from "treasure".
        local where=near[site] or site=='сокровище' and 'в сокровищнице' or location(site,false)
        if not where then return end
        if room then return (far and 'Ваша комната где-то ' or 'Ваша комната ')..where..'.' end
        return (first and 'Сначала поищите ' or 'Мы сейчас ')..where..'.'
    end
    local venues={
        {'There is a library there','Там есть библиотека','библиотека'},
        {'There is a temple','Там есть храм','храм'},
        {'There is a tavern there','Там есть таверна','таверна'},
        {'There is a great keep there','Там есть большая башня','большая крепость'},
        {'There is a tomb','Там есть гробница','гробница'},
    }
    venue_hint=function(text,short)
        if text=='[You receive a detailed description.]' then return '[Вы получаете подробное описание.]' end
        local area=text:match('^The surrounding area is called (.+)%.$') or text:match('^Близлежащий район называется (.+)%.$')
        local place=area or text:match("^I've heard of a place called (.+)%.$") or text:match('^Я слышал о месте, называемом (.+)%.$')
        if place then
            local label=named_title(place)
            if not label then return end
            if area then return 'Эта местность называется '..label..'.' end
            return (short and 'Доводилось слышать о месте ' or 'Мне доводилось слышать о месте под названием ')..label..'.'
        end
        local there=text:match('^(.+) is there%.$') or text:match('^(.+) есть%.$')
        if there then
            local site=landmark(there) or not there:find('[A-Za-z]') and landmark(G.uncap(there))
            if site then return 'Там есть '..site..'.' end
            local actor=text:find(' is there.',1,true) and (named(there) or creature_target(there,1))
            if actor then return G.cap(actor)..' сейчас там.' end
            local item=merchandise.item(there,1)
            if item then return 'Там есть '..item..'.' end
            return
        end
        if not text:find('^There is a ') and not text:find('^Там есть ') then return end
        local entry,rest=split_prompt(text,venues)
        if not entry or rest:sub(-1)~='.' then return end
        local noun=entry[3]
        rest=rest:sub(1,-2):gsub(' there$',''):gsub(' там$','')
        if rest=='' then
            if text:find('^There is ') then return 'Там есть '..noun..'.' end
            return
        end
        local name=rest:match('^ named (.+)$') or rest:match('^ названный (.+)$')
        if name then
            local title=named_title(name)
            if title then return 'Там есть '..noun..' '..title..'.' end
        elseif noun=='гробница' then
            local held=rest:match('^ housing (.+)$') or rest:match('^ жилища (.+)$')
            if not held then return end
            local who=named(held) or creature_target(held,1)
            if who then
                local verb=past(who,'покоится','покоится','покоится','покоятся')
                return 'В здешней гробнице '..verb..' '..who..'.'
            end
            local item,g=merchandise.item(held,1)
            if item then return 'В здешней гробнице '..(g==4 and 'хранятся ' or 'хранится ')..item..'.' end
        end
    end
end
-- The innkeeper quotes a nightly rate in the nominative. In the
-- corresponding X8181/8185 choice the price follows «за» instead.
function merchandise.room_rate(price,choice)
    local coins=price:match('^([^ ]+) coins?$') or price:match('^([^ ]+) монет[аыу]?$')
    if coins then
        local n=tonumber(coins:match('^%d+$') or G.d.num[coins])
        if not n then return end
        local last=n%100
        local unit='монет'
        if last<11 or last>14 then
            if n%10==1 then unit=choice and 'монету' or 'монета'
            elseif n%10>=2 and n%10<=4 then unit='монеты' end
        end
        return n..' '..unit
    end
    if price:match('^%d+\15$') or not choice and price:match('^%d+$') then return price end
end
function merchandise.room_topic(text)
    local longer=text:match('^Extend room rental for (.+)$') or text:match('^Продлить аренду комнаты на (.+)$')
        or text:match('^Продлить аренду комнаты за (.+)$')
    local rate=longer or text:match('^Rent room for (.+)$') or text:match('^Снять комнату на (.+)$')
        or text:match('^Снять комнату за (.+)$')
    if not rate then return end
    local lead=longer and 'Продлить аренду комнаты' or 'Снять комнату'
    local nightly=rate:match('^(.+) a night$') or rate:match('^(.+) за ночь$')
    local money=merchandise.room_rate(nightly or rate,not nightly)
    if money then
        if nightly then return lead..' — '..money..' за ночь' end
        return lead..' за '..money
    end
    -- A bare number could denote time or price. Only change the
    -- preposition if a currency or an explicit duration identifies it.
    if rate=='a day' or rate=='one day' then return lead..' на день' end
    if rate=='a night' or rate=='one night' then return lead..' на ночь' end
end
local function lodging(text,short)
    if text=='Let me know and you can stay as long as you like.'
        or text=='Обратитесь ко мне, если захотите остаться еще на какое-то время.'
        or text=='Скажите мне и оставайтесь сколько хотите.'
        or text=='Только дайте знать, и можете оставаться сколько угодно.' then
        return short and 'Дайте знать и оставайтесь сколько угодно.' or 'Только дайте знать, и можете оставаться сколько угодно.'
    end
    local free=text:match('^We have (.+)%.$') or text:match('^У нас есть (.+)%.$')
    -- The inn offers free lodging separately from rooms priced by the night.
    -- Older saves can still supply the former translation after "We have".
    if free=='a free room' or free=='свободная комната' or free=='бесплатная комната' then
        return 'У нас есть бесплатная комната.'
    end
    if free=='free rooms' or free=='свободные комнаты' or free=='бесплатные комнаты' then
        return 'У нас есть бесплатные комнаты.'
    end
    if free=='a room' or free=='комнату' then return 'У нас есть комната.' end
    if free=='rooms' or free=='комнаты' then return 'У нас есть комнаты.' end
    local offer=text:match('^We rent out (.+)%.$') or text:match('^Мы сдаём (.+)%.$')
    if not offer then return end
    local nightly=offer:match('^(.+) a night$') or offer:match('^(.+) за ночь$')
    local rooms,price=offer,nil
    if nightly then
        rooms,price=nightly:match('^(.-) for (.+)$')
        if not price then rooms,price=nightly:match('^(.-) за (.+)$') end
        if not price then rooms,price=nightly:match('^(.-) для (.+)$') end
        if not price then return end
    end
    local label=({['a room']='комнату',['комнату']='комнату',rooms='комнаты',['комнаты']='комнаты'})[rooms]
    if not label then return end
    local start=(short and 'Сдаём ' or 'Мы сдаём ')..label..'.'
    if not price then return start end
    price=merchandise.room_rate(price)
    if not price then return end
    return start..(short and ' За ночь — ' or ' Цена за ночь — ')..price..'.'
end
local function visitor(text,short)
    local hint=lodging(text,short) or building_hint(text) or venue_hint(text,short)
    if hint then return hint end
    if text=='Please be respectful of the materials.' then return 'Бережно обращайтесь с материалами.' end
    if text=='What can I do for you?' then return 'Чем могу помочь?' end
    local site=text:match('^You are welcome at (.+)%.$')
    local place=site or text:match('^Добро пожаловать в (.+)%.$')
    if place then
        if landmark(place) then return 'Добро пожаловать '..travel_to(place)..'.' end
        if site and proper(bare(site)) then return 'Добро пожаловать в «'..bare(site)..'».' end
        return
    end
    local label=text:match('^(.+) is well%-traveled and would probably have that information%.$')
        or text:match('^(.+) are well%-traveled and would probably have that information%.$')
        or text:match('^(.+) много путешествует и наверняка знает ответ%.$')
    if label then
        local lead=label:match('^However, (.+)$') or label:match('^Впрочем, (.+)$')
        local raw=bare(lead or label)
        local group,many=G.party_members(raw,1)
        local who=group or named(raw) or creature_target(raw,1)
        if not who then return end
        local verbs=({['я']='много путешествую и, вероятно, знаю', ['мы']='много путешествуем и, вероятно, знаем',
            ['вы']='много путешествуете и, вероятно, знаете', ['они']='много путешествуют и, вероятно, знают'})[who]
        if who=='все' or many then verbs='много путешествуют и, вероятно, знают' end
        return (lead and 'Впрочем, '..who or G.cap(who))..' '..(verbs or 'много путешествует и, вероятно, знает')..' ответ.'
    end
    local visit=text:match('^I visited (.+)%.$') or text:match('^Мне довелось побывать в (.+)%.$')
    if visit then
        local place,object=merchandise.goal(visit,' to view ',', чтобы увидеть ')
        if not object then return end
        local where=location(place,false)
        local item=merchandise.relic(object,4,'my')
        if where and item then return 'Мне довелось побывать '..where..', чтобы увидеть '..item..'.' end
    end
end
-- Use the same item grammar for a request, a commission and an exchange.
-- A gear phrase without a known gender can be arbitrary prose.
do
    local forgotten={'забытая мной вещь','забытой мной вещи','забытой мной вещи',
        'забытую мной вещь','забытой мной вещью','забытой мной вещи'}
    local function goods(raw,c,owner)
        if raw=='the object' or raw=='предмет' then return G.inflect('предмет',c) end
        if raw=="the object I can't remember" or raw=='предмет, который я не помню' then
            return forgotten[c]
        end
        local item=valuable(raw,c)
        if item then return item end
        if proper(raw) or not G.gear_phrase or boundaries(raw,'[.!?] +')() then return end
        local label,g=G.gear_phrase(raw,c,owner,true)
        if not label or not g then return end
        return label,g
    end
    merchandise.item=goods
    function merchandise.relic(raw,c,owner)
        if proper(raw) then return valuable(raw,c) or '«'..raw..'»' end
        return goods(raw,c,owner) or named_title(raw)
    end
    -- Names of written works can contain the very same conjunctions as
    -- the quest text. Split only an unquoted destination or recipient.
    function merchandise.goal(text,first,second)
        for _,sep in ipairs({first,second}) do
            for a,b in boundaries(text,sep) do return text:sub(1,a-1),text:sub(b+1) end
        end
        return text
    end
    function merchandise.destination(raw)
        local label=goods(raw,3)
        if label then return G.gear_preposition('к',label)..' '..label end
    end
    -- The sender in a handover and the owner in a journal entry can
    -- both be a named individual, an occupation or a whole party.
    local function sender(from)
        if from=='you' then return 'вы',false end
        local group,many=G.party_members(from,1)
        local who=group or G.conversation_descriptor(from,1) or G.road_speaker(from)
            or creature_target(from,1) or from:find('^[А-ЯЁ]') and actor_form(G.uncap(from),1)
            or proper(from) and from
        if who then return who,many or who=='они' or who=='все' end
    end
    -- X9455-59. These are judgements about a past deed. In older logs
    -- "brought back" became "вернулся", which is also a real travel verb.
    -- Repair the latter only if a concrete item follows.
    local judgments={
        ["though it doesn't much matter"]='хотя это мало что меняет',
        ['хотя это не имеет большого значения']='хотя это мало что меняет',
        ['yet that means little now']='но теперь это мало что значит',
        ['но это означает, что сейчас']='но теперь это мало что значит',
        ['но теперь это мало что значит']='но теперь это мало что значит',
        ['but that hardly matters now']='но теперь это почти не имеет значения',
        ['но теперь это ничего не значит']='но теперь это почти не имеет значения',
        ['но теперь это почти не имеет значения']='но теперь это почти не имеет значения',
        ['but those acts bring no forgiveness']='но прощения этими поступками не заслужить',
        ['но такие действия непростительны']='но прощения этими поступками не заслужить',
        ['но прощения этими поступками не заслужить']='но прощения этими поступками не заслужить',
        ['but at what price']='но какой ценой',
        ['но какой ценой']='но какой ценой',
    }
    function merchandise.recalled(text)
        if not (text:find(' brought back ',1,true) or text:find(' вернул',1,true)
            or text:find(' sought out and returned ',1,true) or text:find(' protected knowledge ',1,true)
            or text:find(' знания от безвозвратной ',1,true)) then return end
        local body,stop=text:match('^(.-)([.!?])$')
        if not body then return end
        local main,tail=body:match('^(.+), (.+)$')
        local judgment=judgments[tail]
        if judgment then body=main end
        local seek=body:match('^(.+) sought out and returned our treasures$') or body:match('^(.+) разыскал и вернул наши сокровища$')
        local save=body:match('^(.+) protected knowledge from being irrevocably lost$')
            or body:match('^(.+) защищенные знания от безвозвратной потери$') or body:match('^(.+) спас знания от безвозвратной утраты$')
        local source,raw=merchandise.goal(body,' brought back ',' вернул ')
        if not raw then source,raw=merchandise.goal(body,' вернулся ') end
        if not seek and not save and not raw then return end
        source=seek or save or source
        local who,many=sender(source)
        if not who or who=='я' or who=='ты' then return end
        local function form(m,f,n,p)
            return many and p or past(who,m,f,n,p)
        end
        local action
        if seek then
            action=form('разыскал и вернул','разыскала и вернула','разыскало и вернуло','разыскали и вернули')..' наши сокровища'
        elseif save then
            action=form('спас','спасла','спасло','спасли')..' знания от безвозвратной утраты'
        else
            local item=merchandise.item(raw,4,rulers[who]) or not proper(raw) and named_title(raw)
            if not item then return end
            action=form('вернул','вернула','вернуло','вернули')..' '..item
        end
        if not many and proper(source) and who==source and not G.personal(source,1) then action='— вот кто '..action end
        return G.cap(who)..' '..action..(judgment and ', '..judgment or '')..stop
    end
    function G.adventure_handover(text)
        if not (text:find(' вам ',1,true) or text:find(' you ',1,true)) then return end
        local from,raw,mark=text:match('^(.+) gives? you (.+)([.!])$')
        if not from then from,raw,mark=text:match('^(.+) переда[еёю]т вам (.+)([.!])$') end
        if not from then return end
        local who,many=sender(from)
        if not who then return end
        -- A named artifact need not have an item class before its name.
        -- The inventory parser may also have protected the entire title.
        local item=merchandise.relic(raw,4,many and 'their' or rulers[who])
            or raw:match('^\3+%d+\4$')
        if not item then return end
        local verb=({['я']='передаю',['мы']='передаём',['вы']='передаёте',['ты']='передаёшь'})[who]
        return G.cap(who)..' '..(verb or many and 'передают' or 'передаёт')..' вам '..item..mark
    end
    -- X10265, X10267 and X10268 are complete past actions only when
    -- both the actor and the object are known. Do not rewrite the bare
    -- English verbs or the old Russian adjective in an item name.
    local handovers={
        {' would not give ',' нельзя дать ','отказался передать','отказалась передать','отказалось передать','отказались передать'},
        {' obtained ',' полученный ','получил','получила','получило','получили'},
        {' gave ',' дал ','передал','передала','передало','передали'},
    }
    function merchandise.past_handover(text)
        if not (text:find(' gave ',1,true) or text:find(' obtained ',1,true) or text:find(' would not give ',1,true)
            or text:find(' дал ',1,true) or text:find(' полученный ',1,true) or text:find(' нельзя дать ',1,true)) then return end
        local line,stop=text:match('^(.-)([.!]?)$')
        for i,row in ipairs(handovers) do
            local source,raw=merchandise.goal(line,row[1],row[2])
            if raw then
                local who,many=sender(source)
                if not who or who=='я' or who=='ты' then return end
                local object,target=merchandise.goal(raw,' to ',' к ')
                if i==2 and target then return end
                if i~=2 and not target then
                    local pro,item=raw:match('^([^ ]+) (.+)$')
                    -- "her steel pick" can describe the owner. Only an
                    -- article makes "gave her the pick" unambiguous.
                    if pro and G.personal(pro,3) and (pro~='her' or bare(item)~=item) then
                        target,object=pro,item
                    end
                end
                local owner=rulers[who] or many and 'their'
                local to=target and recipient(target,owner or '')
                if target and not to then return end
                local item=merchandise.item(object,4,owner) or not proper(object) and named_title(object)
                if not item and to and proper(object) then item=merchandise.relic(object,4,owner) end
                if not item then return end
                local verb=many and row[6] or past(who,row[3],row[4],row[5],row[6])
                if not many and proper(source) and who==source and not G.personal(source,1) then
                    verb='— вот кто '..row[3]
                end
                return G.cap(who)..' '..verb..(to and ' '..to or '')..' '..item..stop
            end
        end
    end
    -- Journal titles use a possessive, just like sightings. Possession
    -- alone does not mean that a transfer took place.
    function G.transfer_event(text)
        local done=merchandise.past_handover(text)
        if done then return done end
        local event=text:match('^Your (.+)$') or text:match('^Ваш[ае]? (.+)$')
        local from=event and 'you'
        if not event then
            local lack=text:match('^У вас нет (.+)$')
            local possession=lack or text:match('^У вас есть (.+)$')
            if possession then
                from,event='you',(lack and 'lack of possession of ' or 'possession of ')..possession
            end
        end
        -- X508/510/514/515 can follow a possessive name, or a name
        -- alone when both adjoining fragments are already translated.
        if not event or text:find("'s ",1,true) then
            for _,link in ipairs({' refusal to give ',' giving of ',' gaining of ',
                ' lack of possession of ',' possession of ',
                ' передача ',' получение ',' владение ',' отказ передать '}) do
                if text:find(link,1,true) then
                    local actor,body=merchandise.goal(text,link)
                    if body then
                        if actor:find("'s$") or not event then
                            from,event=actor:gsub("'s$",""),link:sub(2)..body
                        end
                        break
                    end
                end
            end
        end
        if not event and text:find("'s ",1,true) then
            from,event=merchandise.goal(text,"'s ")
        end
        if not event then
            -- In older reports the translation of the apostrophe suffix
            -- was glued to the name. Check the negative form first.
            local person,object=text:match('^(.+) не владеет (.+)$')
            if not person then person,object=text:match('^(.-)недостаток овладения (.+)$') end
            local negative=person~=nil
            if not person then person,object=text:match('^(.+) владеет (.+)$') end
            if not person then person,object=text:match('^(.-)овладение (.+)$') end
            if not person or G.trim(person)=='' then return end
            from,event=G.trim(person),(negative and 'lack of possession of ' or 'possession of ')..object
        end
        local refused=event:match('^refusal to give (.+)$') or event:match('^отказ передать (.+)$')
            or event:match('^отказ в подношении (.+)$')
        local absent=event:match('^lack of possession of (.+)$') or event:match('^недостаток овладения (.+)$')
        local held=absent or event:match('^possession of (.+)$') or event:match('^владение (.+)$')
            or event:match('^овладение (.+)$')
        local received=event:match('^gaining of (.+)$') or event:match('^получение (.+)$')
        local raw=refused or held or received or event:match('^giving of (.+)$') or event:match('^передача (.+)$')
            or event:match('^подношение (.+)$')
        if not raw then return end
        local who,many=sender(from)
        if not who then return end
        local body,mark=raw:match('^(.-)(%.?)$')
        local object,to=merchandise.goal(body,' to ',' к ')
        if (held or received) and to then return end
        local owner=rulers[who] or many and 'their'
        local whom=to and recipient(to,owner or '')
        if held and who=='вы' then
            local item=merchandise.relic(object,absent and 2 or 1,owner)
            if item then return (absent and 'У вас нет ' or 'У вас есть ')..item..mark end
            return
        end
        local item=merchandise.relic(object,held and 5 or 4,owner)
        if not item or to and not whom then return end
        local verb=held and {'владеет','владеют','владеете','владею','владеем','владеешь'}
            or received and {'получает','получают','получаете','получаю','получаем','получаешь'}
            or refused and {'отказывается','отказываются','отказываетесь','отказываюсь','отказываемся','отказываешься'}
            or {'передаёт','передают','передаёте','передаю','передаём','передаёшь'}
        local index=({['вы']=3,['я']=4,['мы']=5,['ты']=6})[who] or many and 2 or 1
        return G.cap(who)..(absent and ' не ' or ' ')..verb[index]..(refused and ' передать ' or ' ')
            ..item..(whom and ' '..whom or '')..mark
    end
    local function swap(raw)
        local split=false
        for _,sep in ipairs({' for ',' на '}) do
            for left,right in boundaries(raw,sep) do
                split=true
                local a=merchandise.relic(raw:sub(1,left-1),4,'your')
                local b=merchandise.relic(raw:sub(right+1),4,'your')
                if a and b then return a..' на '..b end
            end
        end
        if not split then return merchandise.relic(raw,4,'your') end
    end
    function merchandise.topic(text)
        if text=='Demand that the listener yield' or text=='Потребовать, чтобы собеседник сдал' then
            return 'Потребовать, чтобы собеседник сдался'
        end
        local drop=text:match('^Demand that the listener drop (.+)$')
            or text:match('^Потребовать, чтобы собеседник выбросил (.+)$')
            or text:match('^Потребовать, чтобы собеседник бросил (.+)$')
        if drop then
            local item=goods(drop,4,'your')
            if item then return 'Потребовать, чтобы собеседник бросил '..item end
            return
        end
        local refused=text:match('^Accept that the listener will not trade (.+)$')
            or text:match('^Смириться с отказом собеседника торговать (.+)$')
            or text:match('^Принять отказ собеседника обменять (.+)$')
        if refused then
            local item=swap(refused)
            if item then return 'Принять отказ собеседника обменять '..item end
            return
        end
        local trade=text:match('^Suggest that the listener trade (.+)$') or text:match('^Предложить обмен (.+)$')
            or text:match('^Предложить собеседнику обменять (.+)$')
        local item=trade and swap(trade)
        if item then return 'Предложить собеседнику обменять '..item end
    end
    function merchandise.speech(text,short)
        local offer=text:match('^Might I interest you in (.+)%?$') or text:match('^Могу я предложить вам (.+)%?$')
        local wares=offer or text:match('^Are you interested in (.+)%?$') or text:match('^Вас интересу[ею]т (.+)%?$')
        if wares then
            local item,g=goods(wares,offer and 4 or 1)
            if not item then return end
            local lead=offer and 'Могу я предложить вам ' or g==4 and 'Вас интересуют ' or 'Вас интересует '
            return lead..item..'?'
        end
        local query=text:match('^Where is (.+)%?$') or text:match('^Where are (.+)%?$')
            or text:match('^Где находится (.+)%?$') or text:match('^Где находятся (.+)%?$')
        if query then
            local what=subject(query,1) or creature_target(query,1) or goods(query,1) or proper(query) and query
            if what then return 'Где '..what..'?' end
            return
        end
        local order=text:match('^Drop (.+)$') or text:match('^Выбросить (.+)$')
            or text:match('^Бросить на землю (.+)$')
        if order then
            order=order:gsub('^— ','')
            local warning=order:match('^(.-) or suffer the consequences%.$') or order:match('^(.-) ?, иначе пеняйте на себя%.$')
            local what=warning or order:match('^(.+)[!.]$')
            local item=what and goods(what,4,'your')
            if item then return 'Бросьте '..item..(warning and ', иначе пеняйте на себя.' or '!') end
            return
        end
        local trade=text:match("^Perhaps you'd be willing to trade (.+)%?$")
            or text:match('^Может, согласитесь обменять (.+)%?$')
        if trade then
            local item=swap(trade)
            if item then return 'Не согласитесь обменять '..item..'?' end
            return
        end
        local gift=text:match('^Fortune has favored you, and (.+)$') or text:match('^Удача вам улыбнулась, и (.+)$')
        if not gift then return end
        local what=gift:match('^(.+) is yours%. +Please consider my offer%.$')
            or gift:match('^(.+) в вашем распоряжении%. +Прошу, обдумайте моё предложение%.$')
        local item=what and merchandise.relic(what,1)
        if not item then return end
        if short then return 'Вам повезло! У вас '..item..'. Обдумайте моё предложение.' end
        return 'Вам улыбнулась удача, и теперь у вас '..item..'. Прошу, обдумайте моё предложение.'
    end
end
-- The native quest generator combines the two halves independently.
-- Older saves still have the singular masculine verb on the right.
function merchandise.request(text)
    local request=text:match('^I desire that (.+)%.$') or text:match('^Я хочу, чтобы (.+)%.$')
        or text:match('^[Яя] хочу чтобы (.+)%.$')
    if request then
        local family=request:match('^(.+) be returned to my family$') or request:match('^(.+) вернули моей семье$')
            or request:match('^(.+) вернуться в мою семью$')
        local raw=family or request:match('^(.+) be returned to me$') or request:match('^(.+) вернули мне$')
            or request:match('^(.+) вернулся ко мне$')
        local item=raw and merchandise.relic(raw,4)
        if item then return 'Я хочу, чтобы '..(family and 'моей семье' or 'мне')..' вернули '..item..'.' end
        return
    end
    request=text:match('^Speaking as a representative of (.+)%.$') or text:match('^Как представитель (.+)%.$')
        or text:match('^Выступая в качестве представителя (.+)%.$')
    if request then
        local group,wish=merchandise.goal(request,', it is important that ',', считаю важным, чтобы ')
        if not wish then group,wish=request:match('^(.+), и, что важно, (.+)$') end
        if not wish then return end
        local raw=wish:match('^(.+) be returned$') or wish:match('^(.+) вернули$') or wish:match('^(.+) вернулся$')
        local item=raw and merchandise.relic(raw,4)
        local name=named_title(group)
        local whom=subject(group,4) or name and 'сообщество '..name
        if whom and item then return 'Я представляю '..whom..'. Для нас важно вернуть '..item..'.' end
        return
    end
    request=text:match('^It would be wonderful if (.+)%.$') or text:match('^Было бы замечательно, если бы (.+)%.$')
        or text:match('^Было бы замечательно, если (.+)%.$')
    if request then
        local what,place=merchandise.goal(request,' found a lasting home within ',' навсегда оставили в ')
        if not place then what,place=request:match('^(.+) наш[её]л прочный дом в (.+)$') end
        local where=place and location(place,false)
        local item=where and merchandise.relic(what,4)
        if item then return 'Как было бы хорошо навсегда оставить '..item..' '..where..'.' end
        return
    end
    local any=text:match('^Any should be brought to (.+)%.$') or text:match('^Все находки нужно принести (.+)%.$')
        or text:match('^Найденное нужно принести (.+)%.$')
    local bring=any or text:match('^It should be brought to (.+)%.$') or text:match('^Находку нужно принести (.+)%.$')
        or text:match('^Это должно быть доведено до (.+)%.$')
    if bring then
        local alternative=bring:match('^(.+), or given to one of us$') or bring:match('^(.+),? или передать одному из нас$')
        local target=alternative or bring
        local where=proper(target) and travel_to(target) or recipient(target)
        if where then
            return (any and 'Все находки' or 'Находку')..' нужно принести '..where
                ..(alternative and ' или передать одному из нас.' or '.')
        end
        return
    end
    if text=='It is a valuable treasure to us.' or text=='Для нас это сокровище.' then
        return 'Мы очень дорожим этим сокровищем.'
    end
    local need=text:match('^I require it as a symbol of the (.+)%.$')
        or text:match('^Этот предмет нужен мне как символ (.+)%.$') or text:match('^Я требую это как символ (.+)%.$')
    local role=need or text:match('^It is the symbol of the (.+)%.$') or text:match('^[Ээ]то символ (.+)%.$')
    if role then
        local whose=subject(role,2) or text:find('[A-Za-z]') and named_title(role)
        if whose then return (need and 'Этот предмет нужен мне как символ ' or 'Это символ ')..whose..'.' end
        return
    end
    local remains=text:match('^(.+) belong back in their rightful home%.$')
        or text:match('^(.+) должны вернуться туда, где им место%.$')
        or text:match('^(.+) должны вернуться на сво[её] законное место%.$')
    local source,what
    if remains then
        source,what=merchandise.goal(remains,' believes that primordial remnants such as ',
            ' считает, что реликвии времён сотворения мира вроде ')
        if not what then
            source,what=merchandise.goal(remains,' считает, что древние останки вроде ',
                ' считает, что древние останки, такие как ')
        end
    else
        source,what=text:match('^(.+) wants (.+)%.$')
        if not what then source,what=text:match('^(.+) желает (.+)%.$') end
    end
    if what then
        local item=merchandise.relic(what,remains and 2 or 4)
        local group,plural=G.party_members(source,1)
        local who=item and (group or named(source) or creature_target(source,1) or named_title(source))
        if not who then return end
        local many=plural or who=='они' or many_members(bare(source))
        if remains then
            return G.cap(who)..(many and ' считают' or ' считает')..', что реликвии времён сотворения мира вроде '..item
                ..' должны вернуться туда, где им место.'
        end
        return G.cap(who)..(many and ' хотят получить ' or ' хочет получить ')..item..'.'
    end
end
-- Journal entries and spoken reports have the same location and bearer
-- slots. A person's role takes the genitive after «у», a place does not.
function G.relic_location(site,owner)
    if site then return location(site,false) end
    if not owner then return end
    local who=actor_form(owner,2,true) or creature_target(owner,2) or G.party_members(owner,2)
    if who then return 'у '..who end
    if proper(owner) then return 'у того, кого зовут '..owner end
end
-- X13366 names the subject before the rumoured location. Do not lose
-- that subject or treat a reported location as an eyewitness account.
function G.rumor_location(text)
    if not (text:find(' is rumored to be in ',1,true) or text:find('по слухам',1,true)) then return end
    local body,stop=text:match('^(.-)(%.?)$')
    local subject,site=merchandise.goal(body,' is rumored to be in ',', по слухам, находится в ')
    if not site then subject,site=merchandise.goal(body,' по слухам находится в ') end
    local where=site and location(site,false)
    if not where then return end
    local what=valuable(subject,1) or named(subject) or creature_target(subject,1) or merchandise.item(subject,1)
    if what then return 'По слухам, '..what..' '..where..stop end
end
local function last_sighting(text,short)
    local site=text:match('^Last I heard, it was in (.+)%.$') or text:match('^По слухам, это было в поселении (.+)%.$')
        or text:match('^По последним слухам, эта вещь была в (.+)%.$')
    local owner=text:match('^Last I heard, it was held by (.+)%.$')
        or text:match('^Мне говорили, что последний владелец — (.+)%.$')
        or text:match('^По последним слухам, эта вещь была у (.+)%.$')
    local heard=site or owner
    if not heard then
        site=text:match('^Last I saw, it was in (.+)%.$') or text:match('^В последний раз мне попадалось это в поселении (.+)%.$')
            or text:match('^В последний раз мне довелось видеть эту вещь в (.+)%.$')
        owner=text:match('^Last I saw, it was held by (.+)%.$') or text:match('^На моих глазах этим владел (.+)%.$')
            or text:match('^В последний раз мне довелось видеть эту вещь у (.+)%.$')
    end
    local where=site and proper(site) and 'в поселении «'..site..'»' or G.relic_location(site,owner)
    if not where then return end
    local lead=heard and 'По последним слухам, эта вещь была ' or 'В последний раз мне довелось видеть эту вещь '
    if short then lead=heard and 'По слухам, вещь была ' or 'Вещь попалась мне на глаза ' end
    return lead..where..'.'
end
local function treasure(text)
    if text=='We respect that this is no mere trade.' then return 'Мы понимаем, что это не просто сделка.' end
    local beast=text:match('^I give to you this fine beast, (.+)%.$')
    local pet=beast or text:match('^I deign to favor you with my little pretty, (.+)%.$')
        or text:match('^Так и быть, дарую тебе мою прелесть по имени (.+)%.$')
    if pet and proper(pet) then
        return (beast and 'Дарю вам этого славного зверя по имени ' or 'Так и быть, дарую вам мою прелесть по имени ')..pet..'.'
    end
    local old_relic=text:match('^Спасибо, что вернули эти древние останки (.+)%.$')
    local relic=old_relic or text:match('^Thank you for returning this primordial remnant to (.+)%.$')
        or text:match('^Спасибо, что вернули эту реликвию времён сотворения мира (.+)%.$')
    local to=relic or text:match('^Thank you for returning this treasure to (.+)%.$')
        or text:match('^Спасибо, что вернули сокровище (.+)%.$')
    if to then
        if text:find('^Спасибо') and proper(to) and not old_relic then return end
        local who=recipient(to,'your')
        if who or old_relic then
            return 'Спасибо, что вернули '..(relic and 'эту реликвию времён сотворения мира ' or 'сокровище ')..(who or to)..'.'
        end
        return
    end
    if not (text:find(' treasure',1,true) or text:find(' heirloom',1,true)
        or text:find(' сокровище',1,true) or text:find(' семейная реликвия',1,true)) then return end
    local item,owner=text:match('^(.+) is a treasure of (.+)%.$')
    if not item then item,owner=text:match('^(.+) — сокровище (.+)%.$') end
    local ending
    if item then
        local refusal=owner:match('^(.+), and we will not part with it$')
            or owner:match('^(.+), и мы с ним не расстанемся$')
            or owner:match('^(.+), и я ни за что не расстанусь с ним$')
        owner=refusal or owner
        local whose=({['my family']='моей семьи',['моя семья']='моей семьи',
            ['our family']='нашей семьи',['наша семья']='нашей семьи',
            ['our people']='нашего народа',['наш народ']='нашего народа'})[owner]
            or subject(owner,2) or creature_target(owner,2)
        local name=bare(owner)
        if not whose and proper(name) and (name~=owner or many_members(name)) then whose=army_owner(owner) end
        if whose then
            ending=' — сокровище '..whose..'.'
        elseif proper(owner) and (refusal or text:find(' is a treasure of ',1,true)) then
            -- A bare name can be a person or a polity. Leave it in the
            -- nominative and never reinterpret an already inflected caption.
            ending=' — сокровище. Им владеет '..owner..'.'
        else return end
        if refusal then ending=ending..' Мы с ним не расстанемся.' end
    else
        item=text:match('^(.+) is a personal treasure, and I will not part with it%.$')
            or text:match('^(.+) — моё личное сокровище%. +Я с ним не расстанусь%.$')
        if item then ending=' — моё личное сокровище. Я с ним не расстанусь.'
        else
            item=text:match('^(.+) is a family heirloom, and I will not part with it%.$')
                or text:match('^(.+) — семейная реликвия%. +Я с ней не расстанусь%.$')
            if item then ending=' — семейная реликвия. Я с ней не расстанусь.'
            else
                item=text:match('^(.+) is a great treasure%.$') or text:match('^(.+) — настоящее сокровище%.$')
                if item then ending=' — настоящее сокровище.' end
            end
        end
    end
    if not ending then return end
    if item=='This' or item=='It' or item=='Это' then return 'Это '..ending:sub(4) end
    local title=merchandise.relic(item,1)
    if title then return G.cap(title)..ending end
end
local congregations={}
for _,row in ipairs({
    {'gods','боги','богам'}, {'deity','божество','божеству'}, {'people','народ','народу'},
    {'our people','наш народ','нашему народу'}, {'your people','ваш народ','своему народу'},
    {'your god','ваш бог','своему богу'}, {'your goddess','ваша богиня','своей богине'},
    {'your deity','ваше божество','своему божеству'}, {'faithful','верующие','верующим'},
    {'my followers','мои последователи','моим последователям'},
    {'my worshippers','мои почитатели','моим почитателям'},
}) do congregations[row[1]],congregations[row[2]]=row,row end
local function service_recipient(target)
    local name=bare(target)
    local group=congregations[name]
    if group then return group[3] end
    local site=landmark(target)
    if site then return site_form(site,3) end
    local who=recipient(target,'your')
    if who then return who end
    if name~=target and proper(name) then return 'группе «'..name..'»' end
end
local function quest_answer(text,short)
    local favor=text:match('^I cannot lay a quest on you%. +(.+)$')
        or text:match('^Я не в силах дать вам задание%. +(.+)$')
    if favor then
        local request=favor:match('^I merely ask that you serve (.+)$') or favor:match('^Лишь прошу служить (.+)$')
        if not request then return end
        local target=request:match('^(.+) in a way that suits you%.$') or request:match('^(.+) так, как сочтёте нужным%.$')
        if not target then return end
        local who=service_recipient(target)
        if not who then return end
        if short then return 'Задания нет. Служите '..who..' как считаете нужным.' end
        return 'Я не могу дать вам задание. Прошу лишь служить '..who..' так, как сочтёте нужным.'
    end
    local blessing=text:match('^Blessed be (.+)$') or text:match('^Да будет благословен (.+)$')
        or text:match('^Да будут благословенны (.+)$')
    if blessing then
        local actor=blessing:match('^(.+) and the chosen!$') or blessing:match('^(.+) и избранным!$')
            or blessing:match('^(.+) и избранные!$')
        if not actor then return end
        local group=congregations[bare(actor)]
        local who=group and group[2] or named(actor)
        if who then return 'Да будут благословенны '..who..' и избранные!' end
        return
    end
    local limit=text:match('^(.+)%. +It is the best I can do%.$')
        or text:match('^(.+)%. +Это всё, что я могу для вас сделать%.$')
    local guide=limit and (limit:match('^(.-) not be able to guide you personally$')
        or limit:match('^(.-) не смогу проводить вас лично$'))
    if guide=='I will' or guide=='I shall' or guide=="I'll" or guide=='Я' then
        return 'Лично проводить вас я не смогу. Это всё, чем я могу помочь.'
    end
end
local function errand(text)
    -- A Russian verb may already be followed by an inflected personal
    -- name. Only repair an actual noun or an English insertion there.
    local native=text:match('^Я ищу (.+)%.$') or text:match('^Мне нужно спасти (.+)%.$')
        or text:match('^Я верну находку (.+)%.$') or text:match('^Мне удалось спасти (.+)%.$')
    if native and not native:find('[A-Za-z]') and proper(native) then return end
    local target=text:match('^I am on a mission from (.+)%.$') or text:match('^Мне поручил это дело (.+)%.$')
        or text:match('^У меня поручение от (.+)%.$')
    if target then
        local who=actor_form(target,2,true) or creature_target(target,2) or G.party_members(target,2)
        if who then return 'У меня поручение от '..who..'.' end
        if proper(target) then return 'У меня поручение. Заказчик — '..target..'.' end
        return
    end
    target=text:match('^You are hereby charged to retrieve (.+)%.$') or text:match('^Вам поручено вернуть (.+)%.$')
    if target then
        local what,to=merchandise.goal(target,' and return it to ',' and return them to ')
        local item=merchandise.relic(what,4,'your')
        local who=to and recipient(to,'your')
        if item and (not to or who) then return 'Вам поручено вернуть '..item..(who and ' '..who or '')..'.' end
        return
    end
    local give=text:match('^I will return it to (.+)%.$') or text:match('^Я верну находку (.+)%.$')
    target=give or text:match('^I am returning it to (.+)%.$') or text:match('^Я несу находку обратно к (.+)%.$')
    if target then
        local who=recipient(target)
        if who then return (give and 'Я верну находку ' or 'Я возвращаю находку ')..who..'.' end
        return
    end
    target=text:match('^The treasure is sought by (.+)%.$') or text:match('^За этим сокровищем охотится (.+)%.$')
    if target then
        local group,many=G.party_members(target,1)
        local who=group or named(target) or creature_target(target,1)
        if who then
            local verb=({['я']='охочусь',['мы']='охотимся',['вы']='охотитесь',['они']='охотятся',['все']='охотятся'})[who]
            return 'За этим сокровищем '..(verb or many and 'охотятся' or 'охотится')..' '..who..'.'
        end
        return
    end
    local rescued=text:match('^I have rescued (.+)%.$') or text:match('^Мне удалось спасти (.+)%.$')
    local acquired=text:match('^I have obtained (.+)%.$') or text:match('^Мне удалось заполучить (.+)%.$')
    if rescued or acquired then
        local what,site=merchandise.goal(rescued or acquired,' and am returning to ',' и возвращаюсь в ')
        local object,verb
        if rescued then object,verb=sought(what),'спасти'
        else object,verb=merchandise.relic(what,4,'my'),'добыть' end
        local where=site and travel_to(site)
        if object and (not site or where) then
            return 'Мне удалось '..verb..' '..object..'.'..(where and ' Я возвращаюсь '..where..'.' or '')
        end
        return
    end
    local rescue=text:match('^I seek to rescue (.+)%.$') or text:match('^Мне нужно спасти (.+)%.$')
    target=rescue or text:match('^I am looking for (.+)%.$') or text:match('^I am searching for (.+)%.$') or text:match('^Я ищу (.+)%.$')
    if target then
        local what,place=merchandise.goal(target,', and this quest is taking me to ',', и теперь мой путь лежит в ')
        local item=sought(what) or not rescue and merchandise.relic(what,4,'my')
        local where=place and travel_to(place)
        if item and (not place or where) then
            local lead=rescue and 'Мне нужно спасти ' or 'Я ищу '
            local path=rescue and ' Для этого я направляюсь ' or ' Поиски ведут меня '
            return lead..item..'.'..(where and path..where..'.' or '')
        end
        return
    end
    target=text:match('^I cannot give up my quest for (.+)%.$') or text:match('^Мне нельзя прекращать поиски (.+)%.$')
    if target then
        local item=subject(target,2) or creature_target(target,2) or merchandise.item(target,2,'my')
        if item then return 'Я не могу бросить поиски '..item..'.' end
        if proper(target) then return 'Я не могу бросить поиски. Моя цель — '..target..'.' end
        return
    end
    local offer=text:match("^Join me and we'll bring (.+)$") or text:match('^Присоединяйтесь ко мне, и мы вернём (.+)$')
    target=offer and (offer:match('^(.+) back home!$') or offer:match('^(.+) домой!$'))
    local who=target and sought(target,'our')
    if who then return 'Пойдёмте со мной, и мы вернём '..who..' домой!' end
    local safe=text:match('^We shall bring (.+)$') or text:match('^Мы вернём (.+)$')
    target=safe and (safe:match('^(.+) home safely%.$') or safe:match('^(.+) домой целым и невредимым%.$')
        or safe:match('^(.+) домой в целости и сохранности%.$'))
    if target and text:find('^Мы вернём ') and not target:find('[A-Za-z]') and proper(target) then
        return 'Мы вернём '..target..' домой в целости и сохранности.'
    end
    who=target and sought(target,'our')
    if who then return 'Мы доставим '..who..' домой в целости и сохранности.' end
    target=text:match('^We must not abandon (.+)%.$') or text:match('^Нельзя бросать (.+)%.$')
    who=target and sought(target,'our')
    if who then return 'Мы не должны бросать '..who..'.' end
end
local spoken
local function speech_dictionary()
    if not spoken then
        local f=assert(io.open('df-ru/adaptation/say.tsv','rb'))
        spoken={}
        for line in f:lines() do
            local from,to=line:gsub('\r$',''):match('^([^\t]+)\t(.+)$')
            if from then spoken[from]=to end
        end
        f:close()
    end
    return spoken
end
-- Some replies occur as standalone lines in say.tsv, others only after
-- a specific concession. Never lowercase arbitrary text after a comma.
local praise={
    {"no one can deny your genius!",
        "вашу гениальность никто не станет оспаривать!"},
    {"we can both agree you are by far the most persuasive!",
        "мы оба знаем, что в искусстве убеждать вам нет равных!"},
    {"I am so nearly swayed by your greatness alone that we can simply assign you the victory!"},
    {"you needn't indulge my trivial thoughts!",
        "не стоит тратить время на мои пустяковые мысли!"},
    {"I must say that is a truly insightful observation!"},
    {"I admire how brilliant you are!"},
    {"I am overmastered by your presence!"},
    {"I confess your stunning argument overwhelms me!"},
    {"you are so clever I must concede!",
        "вы так искусно спорите, что мне остаётся только уступить!"},
    {"I am compelled to continue!"},
}
local dissent={
    {"the things some people think just boggle the mind.",
        "просто уму непостижимо, что некоторым приходит в голову."},
    {"there's just no way you can believe something so stupid.",
        "неужели вы и вправду верите в такую глупость?"},
    {"that isn't at all convincing.",
        "это совершенно неубедительно."},
    {"you should keep your weird thoughts to yourself.",
        "оставьте свои странные мысли при себе."},
    {"I'm having trouble taking you seriously."},
    {"I couldn't follow your rambling."},
    {"it would amaze me if somebody actually thought that.",
        "было бы удивительно, если бы кто-нибудь и вправду так думал."},
    {"nobody could possibly believe that.",
        "в это никто не поверит."},
    {"that is the stupidest statement I have ever heard.",
        "ничего глупее мне ещё не доводилось слышать."},
    {"really, I've been over all this nonsense before.",
        "право же, мне уже приходилось выслушивать весь этот вздор."},
    {"don't waste my time with this drivel.",
        "не тратьте моё время на этот бред."},
}
local concessions={
    {"Ignoring that I don't quite concur...", "Закроем глаза на то, что наши взгляды немного расходятся...", praise},
    {"Despite some minor reservations...", "Хотя кое в чём я сомневаюсь...", praise},
    {"Even if I don't change my mind,", "Даже если я останусь при своём,", praise},
    {"Although my own insignificant beliefs lie elsewhere,", "Пусть мои скромные взгляды и расходятся с вашими,", praise},
    {"Though I cannot agree fully on a slight technicality,", "Хоть у меня и остались возражения по одной мелочи,", praise},
    {"Oh, no,", "О нет,", dissent},
    {"Forgive me, but", "Простите, но", dissent},
}
local function debate(text)
    if text:find('^You insult me ') or text:find('^Вы оскорбляете меня ') then
        local main=text:match('^(.-), but let us move on%.$') or text:match('^(.-), но давайте сменим тему%.$')
        local statement,stop=text:match('^(.-)([.!])$')
        local label=main or statement
        if label=='You insult me with your derision' then label='Вы оскорбляете меня своими насмешками'
        elseif label=='You insult me with your flattery' then label='Вы оскорбляете меня своей лестью'
        elseif label~='Вы оскорбляете меня своими насмешками' and label~='Вы оскорбляете меня своей лестью' then return end
        return label..(main and ', но давайте сменим тему.' or stop)
    end
    if not text:find(', ',1,true) and not text:find('... ',1,true) then return end
    for _,pair in ipairs(concessions) do
        for i=1,2 do
            local lead=pair[i]..' '
            if text:sub(1,#lead)==lead then
                local tail=text:sub(#lead+1)
                local lower=G.uncap(tail)
                local separate=pair[2]:sub(-3)=='...'
                for _,answer in ipairs(pair[3]) do
                    local reply=answer[2] or speech_dictionary()[answer[1]]
                    if reply and (answer[1]==tail or G.uncap(reply)==lower or separate and G.cap(answer[1])==tail) then
                        return pair[2]..' '..(separate and G.cap(reply) or G.uncap(reply))
                    end
                end
                return
            end
        end
    end
end
-- The same plural labels refer to one new member in a reply and to
-- several prospective employees on the job menu or in their request.
local group_jobs={}
for _,row in ipairs({
    {'doctors','врачи','врачами'},
    {'scholars','учёные','учёными'},
    {'performers','исполнители','артистами'},
    {'tavern keepers','трактирщики','трактирщиками'},
    {'bone doctors','костоправы','костоправами'},
    {'surgeons','хирурги','хирургами'},
    {'diagnosticians','диагносты','диагностами'},
    {'scribes','писцы','писцами'},
    {'monster slayers','истребители чудовищ','истребителями чудовищ'},
    {'mercenaries','наёмники','наёмниками'},
}) do
    local key=row[1]:gsub('ies$','y'):gsub('s$','')
    local forms={position(key)[2],row[3]}
    group_jobs[row[1]],group_jobs[row[2]]=forms,forms
end
group_jobs['охотники на монстров']=group_jobs['monster slayers']
local hired_group
do
    local pronouns={['нас']='нас',['их']='их',['всех']='всех',['вас']='вас'}
    hired_group=function(who)
        local people,many=G.party_members(who,4)
        local group=pronouns[who] or pronouns[G.personal(who,4)] or many and people
        if group then return group end
        if who:find('^[Tt]he ') and proper(bare(who)) then return 'членов группы «'..bare(who)..'»' end
    end
end
-- The candidate, office and speaker need not be the same person. A name
-- that has no known declension stays in the nominative after "пусть".
local function appointment(text)
    local request=text:match('^I ask that (.+)%.$') or text:match('^Прошу, чтобы (.+)%.$')
    if not request then return end
    local who,office=request:match('^(.+) be made (.+)$')
    if not who then who,office=request:match('^(.+) назначили на должность (.+)$') end
    if not office then return end
    local jobs=group_jobs[office]
    if jobs then
        local group=hired_group(who)
        if group then return 'Прошу нанять '..group..' '..jobs[2]..'.' end
        return
    end
    local job,role=position(bare(office))
    if not job then return end
    local rank=role:match('^носитель титула (.+)$')
    local person=actor_form(who,rank and 3 or 4)
    if person then
        if rank then return 'Прошу пожаловать '..person..' титул '..rank..'.' end
        if role=='ополчение' then return 'Прошу принять '..person..' в ополчение.' end
        return 'Прошу назначить '..person..' '..job[2]..'.'
    end
    if not proper(who) then return end
    local lead='Прошу, пусть '..who
    if rank then return lead..' получит титул '..rank..'.' end
    if role=='ополчение' then return lead..' вступит в ополчение.' end
    return lead..' станет '..job[2]..'.'
end
local function offer(text)
    local intro=text:match('^I would be honored to serve as an? (.+)$')
        or text:match('^Для меня будет честью служить вам%. Моя должность — (.+)$')
    local start,previous=''
    if intro then
        local title,rest=intro:match('^([^.!?]+)%. *(.*)$')
        local job,role=position(title)
        if not job then return end
        local rank=role:match('^носитель титула (.+)$')
        local act=rank and 'носить титул '..rank or role=='ополчение' and 'служить в ополчении' or 'служить '..job[2]
        start='Для меня честь '..act..'.'
        if rest=='' then return start end
        start,previous,text=start..' ',role,rest
    end
    local ask=text:match('^Will you have me as (.+)%?$') or text:match('^Возьмёте меня на должность (.+)%?$')
    if not ask then return end
    local yours=ask:match('^your (.+)$')
    local job,role=position(yours or bare(ask))
    if not job then return end
    if previous==role then return start..'Примете меня?' end
    local rank=role:match('^носитель титула (.+)$')
    if rank then return start..'Пожалуете мне титул '..rank..'?' end
    if role=='ополчение' then return start..'Примете меня в ополчение?' end
    local adj=yours and (feminine(role) and 'своей ' or 'своим ') or ''
    return start..'Возьмёте меня '..adj..job[2]..'?'
end
local function succession(text)
    local request=text:match('^Would you agree to become (.+)%?$') or text:match('^Вы согласны стать (.+)%?$')
    if not request then return end
    local office=request:match('^(.+), taking over my duties and responsibilities$')
        or request:match('^(.+), кто примет мои обязанности и ответственность$')
        or request:match('^(.+) и взять на себя все мои обязанности$')
    local job,role=position(bare(office or request))
    if not job then return end
    local rank=role:match('^носитель титула (.+)$')
    local act=rank and 'принять титул '..rank or 'стать '..job[2]
    if role=='ополчение' then act=office and 'сменить меня в ополчении' or 'вступить в ополчение' end
    return 'Согласитесь '..act..(office and ' и взять на себя все мои обязанности?' or '?')
end
local function rally(text,short)
    local call=text:match('^Join me and we can shake off the yoke of (.+)!$')
        or text:match('^Присоединяйтесь ко мне, и вместе мы сбросим иго (.+)!$')
    if not call then return end
    local ruler,site=call:match('^(.-) from the weary shoulders of the people of (.+)$')
    if not ruler then ruler,site=call:match('^(.-) from усталых плеч жителей (.+)$') end
    if not ruler then ruler,site=call:match('^(.-) с усталых плеч жителей (.+)$') end
    local people='нас'
    if site=='this place' or site=='этого места' then people='здешний народ'
    elseif site then
        local place=settlement(site,2)
        if not place then return end
        people='жителей '..place
    end
    ruler=ruler or call
    local intro=short and '' or 'Присоединяйтесь ко мне! '
    local name=bare(ruler)
    local generic=name=='oppressors' or name=='угнетателей'
    local pro=rulers[G.personal(ruler,1)]
    local owner=generic and 'угнетателей' or raiders[name] or actor_form(ruler,2)
    if not owner and proper(name) then
        if name==ruler then
            local verb=many_members(name) and 'угнетают' or 'угнетает'
            return intro..'Пусть '..name..' больше не '..verb..' '..people..'!'
        end
        owner='группы «'..name..'»'
    end
    if not owner then return end
    if not site then
        local yoke=pro and G.possessive(pro,3,4)..' иго' or 'иго '..owner
        return intro..'Вместе сбросим '..yoke..'!'
    end
    local burden=generic and owner or pro and G.possessive(pro,1,2)..' гнёта' or 'гнёта '..owner
    return (short and 'Помогите избавить ' or intro..'Вместе избавим ')..people..' от '..burden..'!'
end
local function invitation(text,short)
    local request=appointment(text) or offer(text) or succession(text) or rally(text,short)
    if request then return request end
    local troupe=text:match("^I've decided%. Let's call our troupe (.+)%.$")
        or text:match('^Решено! Назовём нашу труппу (.+)%.$')
    if troupe and G.work_title then
        local title=G.work_title(troupe)
        if title then return 'Решено! Назовём нашу труппу '..title..'.' end
    end
    -- X24433 and X6428 are separate entries even when the game joins
    -- them in one utterance. Either half can already be in Russian.
    local wish=text:match('^I wish to become an? (.+)$') or text:match('^Хочу стать (.+)$')
    request=wish and (wish:match('^([^.!?]+)%. +Will you have me%?$') or wish:match('^([^.!?]+)%. +Вы меня примете%?$'))
    if request then
        local full=service(request,false,short)
        if full then return full end
        local job,role=position(request)
        if not job then return end
        if role=='ополчение' then return 'Хочу вступить в ополчение. Примете меня?' end
        local rank=role:match('^носитель титула (.+)$')
        if rank then return 'Даруете мне титул '..rank..'?' end
        return 'Хочу стать '..job[2]..'. Примете меня?'
    end
    local plural=text:match('^Gladly%. You are now one of my ([^.!?]+)%.$')
        or text:match('^С радостью! Отныне вы в числе моих ([^.!?]+)%.$')
    if plural then
        if plural=='guards' or plural=='охрана' then return 'С радостью! Теперь вы в моей страже.' end
        if group_jobs[plural] then return 'С радостью! Теперь вы служите у меня '..group_jobs[plural][1]..'.' end
        local single=plural:gsub('ies$','y'):gsub('s$','')
        local job=position(single)
        if job then return 'С радостью! Теперь вы служите у меня '..job[2]..'.' end
    end
    local prospect=text:match("^Yes, you'd make a fantastic (.+)$") or text:match('^Да, из вас выйдет отличный (.+)$')
        or text:match('^Да, здесь из вас выйдет отличный (.+)$')
    local praise=prospect and (prospect:match('^(.+) here%. +Make us proud!$')
        or prospect:match('^(.-) ?%. +Оправдайте наше доверие!$')
        or prospect:match('^(.-) ?%. +Дайте нам повод гордиться вами!$'))
    if praise then
        local job,title=position(praise)
        if job then
            return 'Да, здесь из вас выйдет '..(feminine(title) and 'отличная ' or 'отличный ')..title
                ..'. Дайте нам повод гордиться вами!'
        end
    end
    local leaving=text:match("^I'm leaving (.+)%.$") or text:match('^Я покидаю (.+)%.$')
    local place=leaving and G.route_site(leaving,true)
    if place then return 'Я покидаю '..place..'.' end
    local company=leaving or text:match("^I'm kicking you out of (.+)%.$") or text:match('^Я исключаю вас из (.+)%.$')
    if company and proper(bare(company)) then
        return (leaving and 'Я покидаю «' or 'Я исключаю вас из объединения «')..bare(company)..'».'
    end
    local invite=text:match('^Would you like to join (.+)$') or text:match('^Хотите вступить в (.+)$')
    local group=invite and (invite:match('^(.+)%? +The troupe could use your talent%.$')
        or invite:match('^(.+)%? +Ваш талант пригодился бы нашей труппе%.$'))
    if group and proper(bare(group)) then
        if short then return 'Вступите в труппу «'..bare(group)..'»? Нам нужен ваш талант.' end
        return 'Хотите вступить в труппу «'..bare(group)..'»? Нам бы пригодился ваш талант.'
    end
    local name,ask=text:match('^I would love to join (.+)%. (.+)%?$')
    if not name then name,ask=text:match('^С радостью вступлю в (.+)%. (.+)%?$') end
    if name and proper(bare(name)) then
        local question=({['Can I perform with you']='Можно выступать с вами?',
            ['Можно выступать вместе с вами']='Можно выступать с вами?',
            ['Вы нас примете']='Вы нас примете?',['Вы меня примете']='Вы меня примете?',
            ['Will you have us']='Вы нас примете?',['Will you have me']='Вы меня примете?'})[ask]
        if question then return (short and 'Хочу' or 'С радостью вступлю')..' в труппу «'..bare(name)..'». '..question end
    end
    group=text:match('^Welcome to (.+)!$') or text:match('^Добро пожаловать в (.+)!$')
    local where=group and G.route_site(group)
    if where then return 'Добро пожаловать '..where..'!' end
    if group and proper(bare(group)) then return 'Добро пожаловать в «'..bare(group)..'»!' end
    local loyal=text:match('^I am your loyal (.+)$') or text:match('^Я ваш верный (.+)$')
    loyal=loyal and (loyal:match('^(.+)%. +What do you command%?$') or loyal:match('^(.+)%. +Что прикажете%?$'))
    if loyal then
        local job,title=position(loyal)
        if job then
            local rank=title:match('^носитель титула (.+)$')
            if rank then return 'Я верно служу вам и ношу титул '..rank..'. Что прикажете?' end
            if title=='ополчение' then return 'Я служу в вашем ополчении. Что прикажете?' end
            local adj=feminine(title) and 'ваша верная ' or 'ваш верный '
            return 'Я '..adj..title..'. Что прикажете?'
        end
    end
    local reply=text:match('^Gladly%. I will be your (.+)%.$') or text:match('^С радостью! Теперь я ваш (.+)%.$')
    local job,role=position(reply)
    if job then
        local rank=role:match('^носитель титула (.+)$')
        if rank then return 'С радостью! Приму титул '..rank..'.' end
        if role=='ополчение' then return 'С радостью! Вступлю в ваше ополчение.' end
        return 'С радостью! Буду '..(feminine(role) and 'вашей ' or 'вашим ')..job[2]..'.'
    end
    local title=text:match('^I would be honored if you would become an? (.+)%.$')
        or text:match('^Вы окажете мне честь, если станете (.+)%.$')
    job,role=position(title)
    if role=='ополчение' then return 'Вы окажете мне честь, если вступите в ополчение.' end
    if job then return 'Вы окажете мне честь, если станете '..job[2]..'.' end
    title=text:match('^You can no longer be an? (.+)%.$') or text:match('^Вы больше не можете быть (.+)%.$')
    job,role=position(title)
    if role=='ополчение' then return 'Вы больше не можете служить в ополчении.' end
    if job then return 'Вы больше не можете служить '..job[2]..'.' end
end
local greetings={Hello='Здравствуйте',Greetings='Приветствую',Salutations='Приветствую',Hey='Эй'}
local residence_intro={
    {'If you want to offer your condolences, ','Если хотите выразить соболезнования, ','Хотите выразить соболезнования? '},
    {'If you want to find a relative, ','Если ищете кого-нибудь из родни, ','Ищете родных? '},
}
local living={['я']='живу',['ты']='живёшь',['они']='живут',['мы']='живём',['вы']='живёте',['все']='живут'}
local function advice_target(talk,target,owner)
    if talk then
        local who=actor_form(target,5,true) or creature_target(target,5) or G.party_members(target,5,owner)
        if not who and proper(target) then who='тем, кого зовут '..target end
        if who then return G.gear_preposition('с',who)..' '..who end
    elseif landmark(target) or proper(target) then
        return travel_to(target)
    end
end
local function advice(text,initial)
    local actor,talk=text:match('^(.-) should talk to (.+)%.$')
    if not actor then actor,talk=text:match('^(.-) стоит поговорить с (.+)%.$') end
    local target=talk
    if not actor then actor,target=text:match('^(.-) should travel to (.+)%.$') end
    if not actor then actor,target=text:match('^(.-) стоит отправиться в (.+)%.$') end
    if not actor then return end
    -- «Вам стоит поговорить с Тимой» can already contain the inflected name.
    if G.lower(actor)=='вам' and proper(target) and not text:find('[A-Za-z]') then return end
    local where=advice_target(talk,target,rulers[G.personal(actor,1)])
    if not where then return end
    local who=actor_form(actor,3) or G.party_members(actor,3) or creature_target(actor,3)
    if who then
        local verb=talk and ' стоит поговорить ' or ' стоит отправиться '
        return (initial and G.cap(who) or who)..verb..where..'.'
    end
    if proper(actor) and text:find('[A-Za-z]') then
        local many=many_members(actor)
        local verb=talk and (many and 'поговорят' or 'поговорит') or (many and 'отправятся' or 'отправится')
        return (initial and 'Пусть ' or 'пусть ')..actor..' '..verb..' '..where..'.'
    end
end
local function residence(text,short)
    local suggestion=text:find(' should ',1,true) or text:find(' стоит ',1,true)
    if not suggestion and not text:find(' живёт в ',1,true) and not text:find(' живут в ',1,true)
        and not text:find(' lives? in ') then return end
    local pair,rest=split_prompt(text,residence_intro)
    local lead=pair and pair[short and 3 or 2] or ''
    text=rest or text
    if suggestion then
        local reply=advice(text,lead=='' or short)
        if reply then return lead..reply end
        return
    end
    local actor,place=text:match('^(.+) lives? in (.+)%.$')
    if not actor then
        actor,place=text:match('^(.+) жив[ёу]т в (.+)%.$')
        -- An existing Russian name may already be in the locative.
        if not place or not landmark(place) then return end
    end
    local group,many=G.party_members(actor,1)
    local who=relative(G.uncap(actor),1) or group or named(actor) or creature_target(actor,1)
    local where=location(place,false)
    if who and where then
        local verb=living[who] or (many and 'живут' or 'живёт')
        if lead=='' or short then who=G.cap(who) end
        return lead..who..' '..verb..' '..where..'.'
    end
end
local function adoptee(target)
    if not target then return end
    if target=='this poor nameless child' or target=='этого бедного безымянного ребёнка' then
        return 'этого бедного безымянного ребёнка'
    end
    local child=actor_form(target,4)
    if child then return child end
    if proper(target) then return 'ребёнка по имени '..target end
end
local known_sex={['он']=1,['она']=2,['король']=1,['королева']=2,['мужчина']=1,['женщина']=2,
    ['мальчик']=1,['девочка']=2,['принц']=1,['принцесса']=2,['барон']=1,['баронесса']=2}
local social_roles={}
for _,row in ipairs({
    {'my traveling companion','мой спутник','мой спутник','моя спутница'},
    {'my apprentice','мой ученик','мой ученик','моя ученица'},
    {'my former apprentice','мои бывший ученик','мой бывший ученик','моя бывшая ученица'},
    {'my former master','мой бывший хозяин','мой бывший наставник','моя бывшая наставница'},
    {'my partner','мой партнер','мой партнёр','моя партнёрша'},
    {'my lover','мой возлюбленный','мой возлюбленный','моя возлюбленная'},
    {'my prisoner','мой узник','мой узник','моя узница'},
    {'my master','мой хозяин','мой хозяин','моя хозяйка'},
    {'my neighbor','мой сосед','мой сосед','моя соседка'},
    {'my comrade','мой товарищ','мой товарищ','моя соратница'},
    {'the same as me','так же как и я','такой же, как я','такая же, как я'},
    {'a safe creature','безобидное создание','безобидное существо'},
    {'a dangerous animal','опасное животное','опасное животное'},
    {'an animal','животное','животное'},
    {'an enemy','враг','враг'},
    {'a murderer','убийца','убийца'},
    {'a protector of the defenseless','защитник слабых','защитник слабых','защитница слабых'},
    {'a thieving scoundrel','воровской негодяй','негодяй и вор','негодяйка и воровка'},
    {'a kindred spirit','родная душа','родственная мне душа'},
    {'a close friend','близкий друг','мой близкий друг','моя близкая подруга'},
    {'a friend','друг','мой друг','моя подруга'},
    {'my enemy','мой враг','мой враг'},
    {'a monster','монстр','чудовище'},
    {'an intruder','нарушитель','незваный гость','незваная гостья'},
    {'a hero','герой','герой','героиня'},
    {'a great hero','великий герой','великий герой','великая героиня'},
    {'a legendary hero','легендарный герой','легендарный герой','легендарная героиня'},
}) do
    social_roles[row[1]],social_roles[row[2]],social_roles[row[3]]=row,row,row
end
social_roles['my friend']=social_roles['a friend']
social_roles['друга']=social_roles['a friend']
local function companion(text)
    if not text:find(' is ',1,true) and not text:find(' are ',1,true) and not text:find(' — мой ',1,true)
        and not text:find(' являются ',1,true) then return end
    local unlucky=text:match('^It is my misfortune that (.+)$') or text:match('^На мою беду (.+)$')
    local line=unlucky or text
    local subject,tail=line:match('^([^.!?,]+) is (.+)%.$')
    if not subject then subject,tail=line:match('^([^.!?,]+) are (.+)%.$') end
    if not subject then subject,tail=line:match('^([^.!?,]+) — (мой .+)%.$') end
    if not subject then subject,tail=line:match('^([^.!?,]+) являются (.+)%.$') end
    if not subject then return end
    local role,ending
    if not social_roles[tail] then role,ending=tail:match('^([^,]+), (.+)$') end
    local row=social_roles[role or tail] or social_roles[(role or tail):gsub('^мой ','my ')]
    if not row then return end
    local who=named(subject)
    if not who or who=='они' or who=='мы' or who=='все' then return end
    local suffix=''
    if ending then
        if ending=='but that bond seems so thin now' or ending=='но эта связь истончается'
            or ending=='но теперь нас почти ничего не связывает' then
            suffix=', но теперь нас почти ничего не связывает'
        elseif ending=='but it means nothing now' or ending=='но теперь это ничего не значит' then
            suffix=', но теперь это ничего не значит'
        elseif ending=='but that hardly matters now' or ending=='но теперь это почти не имеет значения' then
            suffix=', но теперь это почти не имеет значения'
        elseif ending=='yet that means little now' or ending=='но это означает, что сейчас' or ending=='но теперь это мало что значит' then
            suffix=', но теперь это мало что значит'
        else return end
    end
    local lead=unlucky and 'К моему несчастью, '..who or G.cap(who)
    return lead..' — '..(known_sex[who]==2 and row[4] or row[3])..suffix..'.'
end
local function kinship(text)
    local relation=companion(text)
    if relation then return relation end
    local subject,relative_name=text:match('^(.+) is my ([^.!?]+)%.$')
    if not subject then subject,relative_name=text:match('^(.+) — мой ([^.!?]+)%.$') end
    if not subject then subject,relative_name=text:match('^(.+) is мой ([^.!?]+)%.$') end
    local noun=family[relative_name]
    if not noun and not kin_pair[relative_name] then return end
    local kin=kin_form(relative_name,1,'my')
    if subject=='This' or subject=='Это' then return 'Это '..kin..'.' end
    local warning=subject:match('^Be careful, for their leader (.+)$')
        or subject:match('^Будьте осторожны%. Их предводитель (.+)$')
    local head=warning or subject:match('^It does not help matters that their leader (.+)$')
        or subject:match('^Дело осложняется ещё и тем, что их предводитель (.+)$')
    if head and proper(head) then
        local lead=warning and 'Будьте осторожны. Их ' or 'Дело осложняется тем, что их '
        return lead..(noun and feminine(noun) and 'предводительница ' or 'предводитель ')..head..' — '..kin..'.'
    end
    local who=named(subject)
    if not who then return end
    local sex=known_sex[who]
    if sex then
        -- Earlier dictionaries rendered some gender-neutral kin as masculine
        -- nouns. An explicit pronoun or a title takes priority.
        local pair=kin_pair[relative_name] or ({['близкий родственник']=kin_pair.sibling,
            ['внук']=kin_pair.grandchild,['кузен']=kin_pair.cousin})[relative_name] or ({['родитель']={'отец','мать'},
            ['ребёнок']={'сын','дочь'},['супруг']={'муж','жена'}})[noun]
        if pair then kin=kin_form(pair[sex],1,'my') end
    end
    return G.cap(who)..' — '..kin..'.'
end
local function captive(text)
    if not text:find('^I am a ') and not text:find('^Я пленник ') and not text:find('^Я раб ')
        and not text:find('^Я — ') then return end
    local joint=text:match('^(.+), as are you%.$') or text:match('^(.+), как и вы%.$')
    local body=joint or text:match('^(.+)%.$')
    if not body then return end
    local lead=joint and 'Я, как и вы, ' or 'Я '
    local jail=body:match('^I am a prisoner of (.+)$') or body:match('^Я пленник (.+)$')
    local master=jail or body:match('^I am a slave of (.+)$') or body:match('^Я раб (.+)$')
    if master then
        local name=bare(master)
        local who=raiders[name] or actor_form(master,2,true)
        if not who and proper(name) then
            who=name~=master and 'отряда «'..name..'»' or 'того, кого зовут '..name
        end
        if who then return lead..(jail and 'в плену у ' or 'в рабстве у ')..who..'.' end
        return
    end
    local job,group=body:match('^I am a (.-) of the (.+)$')
    if not job then job,group=body:match('^Я — (.-) of the (.+)$') end
    if group and proper(group) then
        local title=actor_form(job,1)
        if title then return lead..title..' из отряда «'..group..'».' end
    end
end
local reaction
do
    local verbs={
        agree={'соглашаюсь','соглашаешься','соглашается','соглашаемся','соглашаетесь','соглашаются'},
        doubt={'остаюсь','остаёшься','остаётся','остаёмся','остаётесь','остаются'},
        calm={'сохраняю','сохраняешь','сохраняет','сохраняем','сохраняете','сохраняют'},
        flinch={'вздрагиваю','вздрагиваешь','вздрагивает','вздрагиваем','вздрагиваете','вздрагивают'},
    }
    local person={['я']=1,['ты']=2,['мы']=4,['вы']=5,['они']=6,['все']=6}
    reaction=function(body)
        local agree=body:match('^(.+) appears? to acquiesce%.$') or body:match('^(.-) ?, похоже, соглашается%.$')
        local doubt=body:match('^(.+) appears? unconvinced%.$') or body:match('^(.-) ?, похоже, остаётся при своём мнении%.$')
        local calm=body:match('^(.+) appears? unperturbed%.$') or body:match('^(.+) сохраняет невозмутимое выражение лица%.$')
        local raw=agree or doubt or calm or body:match('^(.+) flinches%.$') or body:match('^(.+) flinch%.$')
            or body:match('^(.+) вздрагивает%.$')
        if not raw then return end
        local who=named(raw)
        if not who then return end
        local index=person[who] or 3
        local name=G.cap(who)
        if agree then return name..', похоже, '..verbs.agree[index]..'.' end
        if doubt then return name..', похоже, '..verbs.doubt[index]..' при своём мнении.' end
        if calm then return name..' '..verbs.calm[index]..' невозмутимый вид.' end
        return name..' '..verbs.flinch[index]..'.'
    end
end
local function aside(text)
    local bracket,tail=text:match('^%[([^%[%]]+%.)%](.*)$')
    local body=bracket or text
    if body:find(' appear',1,true) or body:find(' flinch',1,true) or body:find(', похоже, ',1,true)
        or body:find(' сохраняет невозмутимое ',1,true) or body:find(' вздрагивает.',1,true) then
        local line=reaction(body)
        if not line then return end
        if not bracket then return line end
        if tail=='' then return '['..line..']' end
        local words=tail:match('^ +(.+)$')
        local reply=words and speech_dictionary()[words]
        if reply then return '['..line..'] '..reply end
        return
    end
    local ending=''
    if tail and tail~='' then
        if tail~=" No... I don't want to talk about it." and tail~=' Нет... Я не хочу об этом говорить.' then return end
        ending=' Нет... Не хочу об этом говорить.'
    end
    local caught=body:match('^(.+) is overcome for a moment%.$') or body:match('^(.+) are overcome for a moment%.$')
        or body:match('^(.+) умолк на мгновение%.$')
    if not caught and ending~='' then return end
    local stops=body:match('^(.+) stops and pays attention to you%.$')
        or body:match('^(.+) stop and pay attention to you%.$')
        or body:match('^(.+) останавливается и обращает на вас внимание%.$')
    local quiet=body:match('^(.+) looks around nervously and leans forward, speaking quietly%.$')
        or body:match('^(.+) look around nervously and lean forward, speaking quietly%.$')
        or body:match('^(.+) нервно оглядывается и наклоняется вперёд, говоря тихо%.$')
    local actor=caught or stops or quiet
    if not actor and bracket then
        local lead=body:match('^(.+) composure%.$') or body:match('^(.+) самообладание%.$')
        if not lead then return end
        local speaker,pronoun=lead:match('^(.+) pauses? to regain ([^ ]+)$')
        if not speaker then speaker,pronoun=lead:match('^(.+) останавливается, чтобы восстановить ([^ ]+)$') end
        if not owners[pronoun] and pronoun~='its' and pronoun~='своё' then return end
        actor=speaker
    end
    if not actor then return end
    local who=named(actor)
    if not who then return end
    local plural=who=='они' or who=='все'
    local action
    if caught then
        local verb=({['я']='умолкаю',['мы']='умолкаем',['вы']='умолкаете',['ты']='умолкаешь'})[who]
        action='на миг '..(verb or (plural and 'умолкают' or 'умолкает'))..' от волнения.'
    elseif stops then
        action=plural and 'останавливаются и обращают на вас внимание.' or 'останавливается и обращает на вас внимание.'
    elseif quiet then
        action=plural and 'тревожно оглядываются, подаются вперёд и говорят тише.'
            or 'тревожно оглядывается, подаётся вперёд и говорит тише.'
    else
        local verb=({['я']='делаю',['мы']='делаем',['вы']='делаете',['ты']='делаешь'})[who]
        action=(verb or (plural and 'делают' or 'делает'))..' паузу, чтобы взять себя в руки.'
    end
    local line=G.cap(who)..' '..action
    return bracket and '['..line..']'..ending or line
end
local function lineage(text)
    if text:find('family',1,true) or text:find('семьи',1,true) then
        local head=text:match('^The head of the family is (.+)%.$') or text:match('^Глава семьи это (.+)%.$')
            or text:match('^(.+) is the head of the family%.$') or text:match('^(.+) это глава семьи%.$')
        local subject=head or text:match("^Our family's ancestor is (.+)%.$") or text:match('^Предок нашей семьи (.+)%.$')
            or text:match("^(.+) is our family's ancestor%.$") or text:match('^(.+) предок нашей семьи%.$')
        if subject then
            local who=relative(G.uncap(subject),1) or named(subject)
            if who then return (head and 'Во главе семьи — ' or 'Среди наших предков — ')..who..'.' end
            return
        end
    end
    if not text:find(' reunited with ',1,true) and not text:find(' воссоединился с ',1,true) then return end
    local efforts=text:match('^(.+) due to your efforts%.$') or text:match('^(.+) благодаря вашим усилиям%.$')
    local line=efforts or text:match('^(.+)%.$')
    if not line then return end
    local left,right=line:match('^(.-) reunited with (.+)$')
    if not left then left,right=line:match('^(.-) воссоединился с (.+)$') end
    if not left then return end
    -- Keep an already inflected name after the Russian preposition.
    if not text:find('[A-Za-z]') and proper(right) then return end
    left=left:gsub(' was$',''):gsub(' were$',''):gsub(' были$','')
    local a,b=relative(G.uncap(left),1) or named(left),named(right)
    if not a or not b then return end
    local pair
    if a=='я' or a=='мы' or a=='вы' then
        local owner,kin=right:match('^([^ ]+) (.+)$')
        local family_owner=({['я']='my',['мы']='our',['вы']='your'})[a]
        local whom=owners[owner]==family_owner and kin_form(kin,5)
            or actor_form(right,5,true)
        if whom then
            pair=(a=='вы' and 'вы' or 'мы')..' '..G.gear_preposition('с',whom)..' '..whom
        else pair=b..' и '..a end
    elseif G.personal(right,1) and not proper(left) then
        local whom=actor_form(right,5,true)
        local verb=past(a,'встретился','встретилась','встретилось','встретились')
        local state=a..' снова '..verb..' '..G.gear_preposition('с',whom)..' '..whom
        return (efforts and 'Благодаря вам '..state or G.cap(state))..'.'
    else pair=a..' и '..b end
    return (efforts and 'Благодаря вам '..pair or G.cap(pair))..' снова встретились.'
end
-- L14741-14754. The game can translate "even" in isolation as the
-- adjective "ровный". Repair it only inside this complete verb phrase.
local function lament(text)
    if not text:find('[.!]$') then return end
    local stop=text:sub(-1)
    local past=text:match('^It pains me all the more, for the foul villain (.+)[.!]$')
        or text:match('^Что делает мне ещё больнее, этот бесчестный злодей (.+)[.!]$')
    if past then
        local name,role=past:match('^(.+) was once (.+)$')
        if not name then name,role=past:match('^(.+) был когда%-то (.+)$') end
        if not name or not proper(name) then return end
        local kin=role:match('^my own (.+)$') or role:match('^мой (.+)$') or role:match('^my (.+)$')
        if kin_pair[kin] then
            return 'Мне тем больнее, что злодей '..name..' когда-то приходился мне '..kin_form(kin,5)..stop
        end
        local noun=family[kin]
        if not noun then return end
        local woman=feminine(noun)
        return 'Мне тем больнее, что '..(woman and 'эта злодейка ' or 'этот злодей ')..name
            ..(woman and ' когда-то была ' or ' когда-то был ')..kin_form(kin,5,'my')..stop
    end
    local blood=text:match('^This bloodsucking fiend (.+)[.!]$') or text:match('^Этот кровососущий злодей (.+)[.!]$')
    local act=blood or text:match('^This vile fiend (.+)[.!]$') or text:match('^Этот мерзкий злодей (.+)[.!]$')
    if not act then return end
    local villain=blood and 'Этот кровопийца ' or 'Этот изверг '
    local phrase=act:gsub('^has ','')
    local verb=phrase:match('^even (.+)$') or phrase:match('^ровный (.+)$') or phrase:match('^даже (.+)$')
    local even=verb and 'даже ' or ''
    verb=verb or phrase
    local deed=({['profaned our homes']='осквернил наши дома',['осквернил наши дома']='осквернил наши дома',
        ['destroyed our homes']='разрушил наши дома',['уничтожил наши дома']='разрушил наши дома',
        ['stole our treasures']='похитил наши сокровища',['украл наши сокровища']='похитил наши сокровища',
        ['devoured our livestock']='сожрал наш скот',['пожирал наш скот']='сожрал наш скот'})[verb]
    if deed then return villain..even..deed..stop end
    local theft=verb:match('^stole (.+)$') or verb:match('^украл (.+)$')
    if theft then
        local item=merchandise.relic(theft,4)
        if item then return villain..'похитил '..even..item..stop end
        return
    end
    local ruins=verb:match('^destroyed (.+)$') or verb:match('^уничтожил (.+)$')
    local place=ruins or verb:match('^profaned (.+)$') or verb:match('^осквернил (.+)$')
    if place then
        local site=landmark(place)
        if site then return villain..(ruins and 'разрушил ' or 'осквернил ')..even..site_form(site,4)..stop end
        return
    end
    local prey=verb:match('^devoured (.+)$') or verb:match('^пожирал (.+)$')
    if prey then
        prey=prey:gsub('^my own ','my ')
        local whom=actor_form(prey,4) or creature_target(prey,4) or G.party_members(prey,4)
        if whom then return villain..'сожрал '..even..whom..stop end
        return
    end
    local target=verb:match('^killed (.+)$') or verb:match('^murdered (.+)$') or verb:match('^убил (.+)$')
    if not target then return end
    target=target:gsub('^my own ','my ')
    local victim=actor_form(target,4)
    if victim then return villain..'убил '..even..victim..stop end
    if proper(target) then
        return 'Среди жертв этого '..(blood and 'кровопийцы ' or 'изверга ')..even..target..stop
    end
end
local function animosity(text)
    if not text:find('^I ') and not text:find('^Я ненавижу ') then return end
    local line,stop=text:match('^([^.!?]+)([.!])$')
    if not line then return end
    local start=line:match('^(.+), and now we can all see why$') or line:match('^(.+), и теперь мы видим почему$')
    if start then line,stop=start,', и теперь всем понятно почему'..stop end
    local former=line:match('^I never liked (.+)$') or line:match('^I никогда не любил (.+)$')
    if former then
        local who=actor_form(former,1)
        if not who or uncertain_kin(former) then return end
        return G.cap(who)..' мне никогда не '..past(who,'нравился','нравилась','нравилось','нравились')..stop
    end
    local dislike=line:match('^I loathe (.+)$') or line:match('^I ненависть (.+)$')
    local target=dislike or line:match('^I hate (.+)$') or line:match('^Я ненавижу (.+)$')
        or line:match('^I ненавидеть (.+)$')
    if not target then return end
    local intense=target:match('^(.+) with every fiber of my being$') or target:match('^(.+) каждой клеточкой моего существа$')
    target=intense or target
    local whom=relative(target,4,'my') or actor_form(target,4)
    if not whom and proper(target) then whom='того, кого зовут '..target end
    if not whom then return end
    local lead=intense and 'Я всей душой ненавижу ' or dislike and 'Терпеть не могу ' or 'Я ненавижу '
    return lead..whom..stop
end
local function family_news(text,short)
    local home=residence(text,short)
    if home then return home end
    local state=captive(text) or lineage(text) or lament(text) or animosity(text)
    if state then return state end
    local kin=kinship(text)
    if kin then return kin end
    local child=adoptee(text:match('^Would you please adopt (.+)%?$') or text:match('^Не возьмёте к себе в семью (.+)%?$'))
    if child then return 'Не примете в свою семью '..child..'?' end
    local greeting=text:match('^How are you, my (.+)%?$') or text:match('^Как поживаешь, мой (.+)%?$')
        or text:match('^Как поживаете, мой (.+)%?$')
    if family[greeting] then
        local who=family[greeting]
        if who=='друг' then return 'Как поживаете, мой друг?' end
        return 'Как поживаете, '..who..(feminine(who) and ' моя?' or ' мой?')
    end
    if greeting then
        if kin_pair[greeting] then return 'Как поживаете, '..kin_form(greeting,1,'my')..'?' end
        local group=G.party_members('my '..greeting,1)
        if group then return 'Как поживаете, '..group..'?' end
    end
    local again=text:match('^I am reunited with my (.+)%.$')
        or text:match('^Теперь мы снова вместе%. Рядом со мной (.+)%.$')
    -- D22174 and D22224 both read "Рядом со мной" in isolation.
    local kin=again or text:match('^I am together with my (.+)%.$')
    local with=kin_form(kin,5) or kin and G.party_members(kin,5)
    if with then
        local endline=again and ' снова вместе.' or ' вместе.'
        return 'Мы '..G.gear_preposition('с',with)..' '..with..endline
    end
    local apart=text:match('^I am separated from (.+)%.$') or text:match('^Теперь меня разлучили с (.+)%.$')
    if apart then
        local companion=relative(apart,5) or kin_form(apart,5) or G.party_members(apart,5)
        if companion then return 'Меня разлучили '..G.gear_preposition('с',companion)..' '..companion..'.' end
    end
    local expelled=text:match('^My (.+) was expelled%.$') or text:match('^My (.+) теперь в изгнании%.$')
        or text:match('^Мой (.+) теперь в изгнании%.$') or text:match('^Мой (.+) was expelled%.$')
    if family[expelled] or kin_pair[expelled] then return G.cap(kin_form(expelled,4,'my'))..' изгнали.' end
    local lost=text:match('^I was attacked by my own dead (.+)%.$')
        or text:match('^На меня нападает мой собственный покойный (.+)%.$')
    local pair=kin_pair[lost]
    if pair then return 'На меня напал мой покойный '..pair[1]..' или моя покойная '..pair[2]..'.' end
    if family[lost] then
        local who=family[lost]
        local action=feminine(who) and 'напала моя покойная ' or 'напал мой покойный '
        if who=='ребёнок' then action='напал мой погибший ' end
        return 'На меня '..action..who..'.'
    end
end
function G.road_speech(text,short)
    local word,mark=text:match('^([A-Za-z]+)([.!]?)$')
    if greetings[word] then return greetings[word]..mark end
    if text=='It is good to see you.' then return 'Как приятно вас видеть!' end
    local old=text:match('^I thought you called yourself (.+)%.$') or text:match('^Мне казалось, вы называли себя (.+)%.$')
    if old and proper(old) then return 'А мне казалось, вы называли себя «'..old..'».' end
    local identity=text:match("^I'm a true (.+)%.$") or text:match('^Я настоящий (.+)%.$')
    local role=identity and actor_form(identity,1)
    if role then return 'Я '..(feminine(role) and 'настоящая ' or 'настоящий ')..role..'.' end
    local story=text:match('^I told the story of (.+)%.$')
    if story and G.event_title then
        local title=G.event_title(story,false)
        if title~=story or not title:find('[A-Za-z]') then return 'Вот о чём был мой рассказ. '..title..'.' end
    end
    local salute,name,stop=text:match('^([^ ,]+),? ([^.!?]+)([.!])$')
    local native=salute=='Здравствуйте' or salute=='Приветствую'
    if greetings[salute] or native then
        -- An English title such as "Hello Mountain." lacks the comma
        -- used in direct address. Keep it intact in performance text.
        if not native and name:match('^[A-Z]') and proper(name) and not text:find(',',1,true) then return end
        local hello=greetings[salute] or salute
        if G.personal(name,1)=='все' or name=='все' then
            return (hello=='Эй' and 'Эй, все' or hello=='Здравствуйте' and 'Всем здравствуйте' or 'Приветствую всех')..stop
        end
        local address=proper(name) and name or G.party_members(name,1) or not native and actor_form(name,1)
        if name=='my good friend' or name=='мой добрый друг' then address='мой добрый друг' end
        if name=='my good friends' or name=='мой добрый друзья' then address='мои добрые друзья' end
        if address then return hello..', '..address..stop end
    end
    local cue=aside(text)
    if cue then return cue end
    local news=rumor(text,short)
    if news then return 'Говорят, '..news..text:sub(-1) end
    if text:find('[.!]$') then
        local loss=missing_people(text:sub(1,-2))
        if loss then return G.cap(loss)..text:sub(-1) end
    end
    if text:sub(-1)=='.' then
        local possession=holding(text:sub(1,-2))
        if possession then return G.cap(possession)..'.' end
    end
    news=local_news(text) or foreign_news(text) or realm_news(text) or grievance(text) or revelation(text)
        or treaty_speech(text) or refugees(text)
    if news then return news end
    local founded=text:match('^We founded (.+)%.$') or text:match('^Мы основали (.+)%.$')
    local place=founded or text:match('^We reclaimed (.+)%.$')
    if not place then
        local native=text:match('^Мы вернули (.+)%.$')
        if native and places[native] and site_form(places[native],4)~=native then place=native end
    end
    local site=place and settlement(place,4)
    if site then return (founded and 'Мы основали ' or 'Мы отвоевали ')..site..'.' end
    local request=G.contact_notice(text) or merchandise.past_handover(text) or merchandise.recalled(text)
        or quest_answer(text,short) or errand(text) or commission(text,short) or invitation(text,short) or family_news(text,short)
        or journey(text,short) or expulsion(text,short) or withdrawal(text,short) or advance(text) or occupation(text)
        or patrols(text) or visitor(text,short) or gang_news(text,short)
        or market(text,short) or last_sighting(text,short) or G.rumor_location(text) or treasure(text) or merchandise.request(text)
        or merchandise.speech(text,short) or debate(text)
    if request then return request end
    local target=text:match('^Can you tell me the way to (.+)%?$') or text:match('^Не укажете путь в (.+)%?$')
    local where=target and (destination(target,false) or merchandise.destination(target))
    if where then return ask_way(where,short) end
    target=text:match('^Please guide me to (.+)%.$') or text:match('^Прошу, проводите меня в (.+)%.$')
    where=target and (destination(target,true) or merchandise.destination(target))
    if where then return (short and 'Проводите меня ' or 'Прошу, проводите меня ')..where..'.' end
    local tell=text:match('^Tell me about (.+)%.$') or text:match('^Расскажите о (.+)%.$')
    target=tell or text:match('^What can you tell me about (.+)%?$') or text:match('^Что вы можете рассказать о (.+)%?$')
    if target then
        -- "о смерти" is already singular, even though the game also
        -- supplies "смерти" as the nominative plural in other slots.
        if declined_topics[target] and not text:find('[A-Za-z]') and about(target)=='о '..target then return text end
        local whom=relative(target,6,'your') or G.party_members(target,6,'your') or subject(target,6)
            or creature_target(target,6) or merchandise.item(target,6,'your')
        if whom and tell then return 'Расскажите '..about(whom)..'.' end
        if whom then return (short and 'Что знаете ' or 'Что вы можете рассказать ')..about(whom)..'?' end
        if proper(target) and text:find('[A-Za-z]') then return 'Что вам говорит имя «'..target..'»?' end
    end
    target=text:match('^How may I serve (.+)%?$') or text:match('^Чем я могу послужить (.+)%?$')
    local serve=target and (actor_form(target,3) or G.party_members(target,3,'my'))
    if serve then return 'Как я могу служить '..serve..'?' end
    target=text:match('^Can you tell me where I can find (.+)%?$') or text:match('^Не подскажете, где найти (.+)%?$')
    if target then
        local whom=subject(target,4) or creature_target(target,4) or merchandise.item(target,4,'my')
        if whom then return (short and 'Где найти ' or 'Не подскажете, где найти ')..whom..'?' end
        if proper(target) then return (short and 'Где сейчас ' or 'Не подскажете, где сейчас ')..target..'?' end
    end
    local job=text:match('^I am an? (.-)%.$')
    local title=job and actor_form(job,1)
    if title then return 'Я '..title..'.' end
end
-- The same entry is a rumour in the conversation menu and a dated
-- report in the journal. Keep the original place name for its caption.
function G.rumor_sighting(s)
    local who,where=s:match("^(.+)'s absence from (.+)$")
    if not who then who,where=s:match("^(.+)'s отсутстви[еи] from (.+)$") end
    if not who then who,where=s:match("^(.+)'s отсутстви[еи] из (.+)$") end
    if not who then who,where=s:match('^(.+)отсутствии у (.+)$') end
    if not who then who,where=s:match('^(.+) отсутствует в (.+)$') end
    local missing=s:match('^[Tt]he absence of (.+)$') or s:match('^Отсутствие (.+)$')
    if not who and missing then
        who,where=merchandise.goal(missing,' from ',' из ')
        if not where then who,where=merchandise.goal(missing,' в ') end
        if not where then return end
    end
    local absent=who~=nil
    if not who then who,where=s:match("^(.+)'s presence in (.+)$") end
    if not who then who,where=s:match("^(.+)'s присутстви[еи] in (.+)$") end
    if not who then who,where=s:match("^(.+)'s присутстви[еи] в (.+)$") end
    -- X542 can be substituted before the preposition from X8171.
    if not who then who,where=s:match('^(.+)присутстви[еи] in (.+)$') end
    if not who then who,where=s:match('^(.+)присутстви[еи] в (.+)$') end
    if not who then who,where=s:match('^(.+) находится в (.+)$') end
    local present=s:match('^[Tt]he presence of (.+)$') or s:match('^Присутствие (.+)$')
    if not who and present then
        who,where=merchandise.goal(present,' in ',' в ')
        if not where then return end
    end
    if not who then
        -- Earlier journal captions called a reported location a meeting.
        -- Only accept the old two-name format on its own line.
        local person,place=s:match('^(.+)%. Место встречи — (.+)$')
        if person and proper(person) and proper(place) then
            return person,location(place,false),false,place
        end
    end
    if not who then return end
    who,where=G.trim(who),G.trim(where)
    if not absent then who=who:gsub(' —$','') end
    local place,person=location(where,false),named(who) or creature_target(who,1) or G.party_members(who,1)
        or valuable(who,1)
    if place and person then return person,place,absent,proper(where) and where end
end
-- The question "Identify yourself!" has two possible outcomes.
-- X10404-11 report a past act. Journal headings X535/540/541 describe
-- it in the present and include the person being addressed.
do
    local replies={
        ['Somebody refused to name themself']='Кто-то отказался представиться',
        ['Somebody named themself']='Кто-то представился',
        ['You refused to name yourself']='Вы отказались представиться',
        ['You named yourself']='Вы представились',
        ['Кто-то отказался назвать сам себя']='Кто-то отказался представиться',
        ['Вы отказались назвать себя']='Вы отказались представиться',
        ['Вы назвали себя']='Вы представились',
    }
    local function actor(raw)
        raw=raw:gsub("'s$",'')
        if raw=='' then return end
        if raw=='Your' or raw:find('^Ваш[ае]?$') then return 'вы',true end
        if G.uncap(raw)=='somebody unknown' or raw=='кого-то неизвестного' then return 'кто-то неизвестный',false end
        if raw=='Кто-то' or raw=='кто-то' or raw=='кем-то' then return 'кто-то',false end
        local group,many=G.party_members(raw,1)
        local who=group or actor_form(raw,1)
        if not who and raw:find('^[А-ЯЁ]') then who=actor_form(G.uncap(raw),1) end
        if who then return who,many or who=='они' or who=='мы' or who=='вы' or who=='все' end
        local army=forces[bare(raw)]
        if army then return army,true end
        if proper(bare(raw)) then return bare(raw),many_members(bare(raw)),true end
    end
    local function counterpart(raw,c)
        if raw=='somebody unknown' or raw=='кого-то неизвестного' then
            return ({[2]='кого-то неизвестного',[3]='кому-то неизвестному',
                [4]='кого-то неизвестного',[5]='кем-то неизвестным'})[c]
        end
        if raw=='кто-то' or raw=='Кто-то' or raw=='кем-то' then raw='someone' end
        local name=actor_form(raw,c,c~=3) or G.party_members(raw,c) or creature_target(raw,c)
        if name then return name end
        if proper(raw) then
            return ({[2]='того, кого зовут ',[3]='тому, кого зовут ',[4]='того, кого зовут ',[5]='тем, кого зовут '})[c]..raw
        end
    end
    function G.news_source(raw)
        return actor_form(raw,2,true) or G.party_members(raw,2),proper(raw)
    end
    -- L3312-3332. A guide takes somebody to a place, while a travelling
    -- companion goes with the other party. Preserve the order of the names.
    function G.agreement_note(s)
        if not (s:find(' agreed to ',1,true) or s:find(' that ',1,true) or s:find(' was bound to serve ',1,true)
            or s:find(' соглашается ',1,true) or s:find(' просит',1,true) or s:find(' хочет, чтобы ',1,true)
            or s:find(' поневоле служит ',1,true)) then return end
        local body,stop=s:match('^(.-)(%.?)$')
        local source,task=body:match('^(.-) agreed to (.+)$')
        if not source then source,task=body:match('^(.-) соглашается (.+)$') end
        local agreed=source
        if not source then source,task=body:match('^(.-) asked that (.+)$') end
        if not source then source,task=body:match('^(.-) requested that (.+)$') end
        if not source then source,task=body:match('^(.-) просит, чтобы (.+)$') end
        if not source then source,task=body:match('^(.-) хочет, чтобы (.+)$') end
        if not source then source,task=body:match('^(.-) просит (.+)$') end
        local service
        if not source then
            source,task=body:match('^(.-) was bound to serve (.+)$')
            if not source then source,task=body:match('^(.-) поневоле служит (.+)$') end
            if not source then return end
            service=true
        end
        local who,many,proper_name=actor(source)
        if not who then return end
        if service then
            local bound=task:match('^(.+) by invocation of True Name$')
                or task:match('^(.+) после произнесения истинного имени$')
            local to=bound and counterpart(bound,3)
            if to then
                local verb=({['я']='служу',['мы']='служим',['вы']='служите'})[who] or (many and 'служат' or 'служит')
                return 'После произнесения истинного имени '..who..' поневоле '..verb..' '..to..stop
            end
            return
        end
        -- Bare names do not identify the speaker's sex. Retain the
        -- journal's historical present only when the past is ambiguous.
        local verb
        if many then verb=agreed and 'согласились' or 'попросили'
        elseif proper_name then verb=agreed and 'соглашается' or 'просит'
        elseif who=='я' then verb=agreed and 'соглашаюсь' or 'прошу'
        elseif agreed then verb=past(who,'согласился','согласилась','согласилось','согласились')
        else verb=past(who,'попросил','попросила','попросило','попросили') end
        local lead=G.cap(who)..' '..verb..' '
        if not agreed then
            local person,goal=merchandise.goal(task,' make an offer of service to ',' предложить свои услуги ')
            if not goal then person,goal=merchandise.goal(task,' offer your services to ',' предложили свои услуги ') end
            if not goal then person,goal=merchandise.goal(task,' предложили ваши услуги ',' предложить услуги ') end
            local order=goal and service_recipient(goal)
            if order then order='предложить свои услуги '..order end
            if not goal then
                person,goal=merchandise.goal(task,' retrieve ',' добыть ')
                if not goal then return end
                local raw,beneficiary=merchandise.goal(goal,' for ',' для ')
                local item=merchandise.relic(raw,4,rulers[G.personal(person,1)])
                local for_whom=beneficiary and counterpart(beneficiary,2)
                if item and (not beneficiary or for_whom) then
                    order='добыть '..item..(for_whom and ' для '..for_whom or '')
                end
            end
            local whom=actor_form(person,4) or counterpart(person,4)
            if whom and order then
                return lead..whom..(whom:find('^того, кого зовут ') and ', ' or ' ')..order..stop
            end
            return
        end
        local guide=task:match('^guide (.+)$') or task:match('^проводить (.+)$')
        if guide then
            local person,place=merchandise.goal(guide,' to ',' до ')
            local target=place and destination(place)
            local whom=actor_form(person,4) or counterpart(person,4)
            if whom and (target or not place) then
                local separator=whom:find('^того, кого зовут ') and ', ' or ' '
                return lead..'проводить '..whom..(target and separator..target or '')..stop
            end
            return
        end
        local journey=task:match('^adventure with (.+)$') or task:match('^искать приключения вместе с (.+)$')
        local stage=task:match('^entertain people with (.+)$') or task:match('^выступать на публике вместе с (.+)$')
        local join=task:match('^join (.+)$') or task:match('^присоединиться (.+)$')
        local line=journey or stage or join and join:gsub('^ко? ','')
        if not line then return end
        if join then
            local party,rebellion=merchandise.goal(line,' in insurrection against ',' в восстании против ')
            if rebellion then
                local against,which=merchandise.goal(rebellion,' thereby freeing ',' таким образом освобождая ')
                local with=counterpart(party,5)
                local ruler=counterpart(against:gsub(',$',''),2)
                local free=which and (landmark(which) and settlement(which,4) or actor_form(which,4) or G.party_members(which,4))
                if with and ruler and (not which or free) then
                    return lead..'вместе '..G.gear_preposition('с',with)..' '..with..' восстать против '..ruler
                        ..(free and ' и тем самым освободить '..free or '')..stop
                end
                return
            end
        end
        local partner=line:match('^(.-),? wherever the journey might lead$') or line:match('^(.-),? куда бы ни завела дорога$')
        local ending=partner and ', куда бы ни завела дорога' or ''
        if stage then
            local show=line:match('^(.+) throughout the world$') or line:match('^(.+) по всему миру$')
            if show then partner,ending=show,' по всему миру' end
        end
        if not partner then
            local person,rescue=merchandise.goal(line,' in order to rescue ',' чтобы спасти ')
            if rescue then
                local whom=actor_form(rescue,4) or counterpart(rescue,4)
                if not whom then return end
                partner,ending=person,', чтобы спасти '..whom
            end
        end
        if not partner then
            local person,home=merchandise.goal(line,' in order to be brought safely away from ',' чтобы под защитой выбраться из ')
            if home then
                local place=location(home,true)
                if not place then return end
                partner,ending=person,', чтобы под защитой выбраться '..place
            end
        end
        local raw=(partner or line):gsub(',$','')
        if join then
            local to=actor_form(raw,3,true) or counterpart(raw,3)
            if to then return lead..'присоединиться '..G.gear_preposition('к',to)..' '..to..ending..stop end
        else
            local with=counterpart(raw,5)
            local action=stage and 'выступать на публике вместе ' or 'искать приключения вместе '
            if with then return lead..action..G.gear_preposition('с',with)..' '..with..ending..stop end
        end
    end
    -- X516-17, X565-68 and X571. A bare name can be a person, a
    -- settlement or an artifact. Do not assign a type without a noun.
    function G.incident_heading(s)
        if s=='Your death' then return 'Ваша смерть' end
        if s=='Your abduction' then return 'Ваше похищение' end
        local rebel=s:match('^The insurrection against (.+)$') or s:match('^Восстание против (.+)$')
        if rebel then
            local phrase=uprising('there is an insurrection against '..rebel)
            if phrase then return G.cap(phrase) end
            return
        end
        local victim=s:match('^The abduction of (.+)$') or s:match('^Похищение — (.+)$')
        local person=victim or s:match('^The death of (.+)$') or s:match('^Смерть (.+)$')
        if person then
            local label=victim and 'Похищение ' or 'Смерть '
            local who=actor_form(person,2) or creature_target(person,2) or G.party_members(person,2)
            if who then return label..who end
            if proper(person) then return label..'— '..person end
            return
        end
        local occupied=s:match('^The occupation of (.+)$') or s:match('^Оккупация (.+)$')
        local raw=occupied or s:match('^The destruction of (.+)$') or s:match('^Разрушение (.+)$')
        if not raw then return end
        local site=landmark(raw)
        if site then return (occupied and 'Оккупация ' or 'Разрушение ')..site_form(site,2) end
        local item=not occupied and merchandise.item(raw,2)
        if item then return 'Уничтожение '..item end
        if proper(raw) then return (occupied and 'Оккупация — ' or 'Уничтожение — ')..raw end
    end
    local function statement(subject,verb)
        local who,many,name=actor(subject)
        if not who then return end
        -- A name on its own does not establish a speaker's gender.
        if name and not many then return who..' — вот кто '..verb[1] end
        return G.cap(who)..' '..(many and verb[4] or past(who,table.unpack(verb)))
    end
    local identify={'представился','представилась','представилось','представились'}
    local refuse={'отказался назвать себя','отказалась назвать себя','отказалось назвать себя','отказались назвать себя'}
    local demand={'потребовал подчинения от','потребовала подчинения от','потребовало подчинения от','потребовали подчинения от'}
    local escalate={'обострил конфликт','обострила конфликт','обострило конфликт','обострили конфликт'}
    function G.contact_candidate(text)
        return replies[text] or text:find('представился',1,true) or text:find(' отказался ',1,true)
            or text:find('^Вы отказались назвать себя[.!]$') or text:find('^Вы назвали себя[.!]$')
            or text:find(' потребовал подчинения от ',1,true) or text:find(' обострил конфликт с ',1,true)
            or text:find(' обострился конфликт с ',1,true) or text:find(' узнал себя$')
            or text=='Кто-то назвал их'
    end
    function G.contact_notice(text)
        if not (text:find('name themself',1,true) or text:find('named themself',1,true)
            or text:find('name yourself',1,true) or text:find('named yourself',1,true)
            or text:find(' refused to give a name',1,true) or text:find(' self-identified',1,true)
            or text:find(' demanded submission from ',1,true) or text:find(' escalated a conflict with ',1,true)
            or G.contact_candidate(text)) then return end
        local s,stop=text:match('^(.-)([.!]?)$')
        if replies[s] then return replies[s]..stop end
        -- The old label is ambiguous in ordinary speech. Match the bare
        -- report exactly, without changing a punctuated dialogue line.
        if text=='Кто-то назвал их' then return 'Кто-то представился' end
        local raw=s:match('^(.+) refused to give a name$') or s:match('^(.+) отказался нарекать именем$')
            or s:match('^(.+) отказался назвать себя$')
        local verb=raw and refuse or identify
        raw=raw or s:match('^(.+) self%-identified$') or s:match('^(.+) представился$')
            or text:match('^(.+) узнал себя$')
        if raw then
            local label=statement(raw,verb)
            if label then return label..stop end
            return
        end
        local source,target=s:match('^(.+) demanded submission from (.+)$')
        if not source then source,target=s:match('^(.+) потребовал подчинения от (.+)$') end
        local submit=source~=nil
        if not source then source,target=s:match('^(.+) escalated a conflict with (.+)$') end
        if not source then source,target=s:match('^(.+) обострился конфликт с (.+)$') end
        if not source then source,target=s:match('^(.+) обострил конфликт с (.+)$') end
        if source then
            local lead=statement(source,submit and demand or escalate)
            local whom=counterpart(target,submit and 2 or 5)
            if lead and whom then
                return lead..(submit and ' ' or ' '..G.gear_preposition('с',whom)..' ')..whom..stop
            end
        end
    end
    local actions={
        {' self-identification to ',' самоидентификация как ',' представляется ',' представляются ',' представляетесь ',3},
        {' escalated attack on ',' спровоцировал атаку на ',' усиливает натиск на ',
            ' усиливают натиск на ',' усиливаете натиск на ',4},
        {' attack on ',' атака на ',' нападает на ',' нападают на ',' нападаете на ',4},
        {"'s claim on ",'требование на ',' заявляет права на ',' заявляют права на ',' заявляете права на ',4},
        {"'s claim на ",' — притязания на ',' заявляет права на ',' заявляют права на ',' заявляете права на ',4},
        {' refusal to identify to ',' отказ от идентификации как ',' отказывается представиться ',
            ' отказываются представиться ',' отказываетесь представиться ',3},
        {' demand of submission from ',' требование подчинения от ',' требует подчинения от ',
            ' требуют подчинения от ',' требуете подчинения от ',2},
        {"'s acceptance of ",'принятие ',' принимает ',' принимают ',' принимаете ','accept'},
        {"'s refusal of ",'отказ от ',' отказывается от ',' отказываются от ',' отказываетесь от ','refuse'},
        {"'s cessation of tribute to ",'отказ от выплаты дани ',' перестаёт платить дань ',
            ' перестают платить дань ',' перестаёте платить дань ',3},
        {"'s withdrawal from ",'выход из ',' отступает из ',' отступают из ',' отступаете из ',0},
    }
    local outcomes={
        {"'s demand for tribute",'требование дани',' требует дань',' требуют дань',' требуете дань'},
        {"'s offer of peace",'предложение мира',' предлагает мир',' предлагают мир',' предлагаете мир'},
        {"'s offer of tribute",'предложение дани',' предлагает дань',' предлагают дань',' предлагаете дань'},
        {"'s harassment",'домогательство',' — притеснения',' — притеснения',' — притеснения'},
        {"'s flight",'полёт',' спасается бегством',' спасаются бегством',' спасаетесь бегством'},
    }
    local proposals={}
    for _,pair in ipairs({
        {'peace','мир','мира'},{'tribute','дань','дани'},{'offer','предложение','предложения'},
        {'offer of peace','предложение мира','предложения мира'},
        {'offer of tribute','предложение дани','предложения дани'},
        {'demand for tribute','требование дани','требования дани'},
    }) do proposals[pair[1]],proposals[pair[2]]=pair,pair end
    proposals['peace offer']=proposals['offer of peace']
    proposals['demand of tribute']=proposals['demand for tribute']
    local groups={actions,outcomes}
    -- In X559/563 the possessor is a place. In X564 it is the moving
    -- party. Do not treat either name as the destination of the other.
    local function campaign(s)
        local site=s:match("^(.+)'s foundation$") or s:match('^(.+) — основание$') or s:match('^(.+)основание$')
        local what=site and 'Основание ' or 'Возвращение '
        site=site or s:match("^(.+)'s reclamation$") or s:match('^(.+) — возвращение$') or s:match('^(.+)восстановление$')
        if site then
            local place=settlement(G.trim(site),2)
            if place then return what..place end
            return
        end
        local from,to=merchandise.goal(s,"'s march ",' — поход ')
        if not to then from,to=merchandise.goal(s,' — поход, ','марш ') end
        if not to then return end
        local leader=from:match('^[Tt]he army of (.+)$') or from:match('^[Аа]рмия (.+)$')
        local who,many=actor(G.trim(from))
        if leader then who,many=army(leader,1),false end
        if not who then return end
        local toward=to:match('^toward (.+)$') or to:match('^к (.+)$')
        local reclaim=to:match('^to reclaim (.+)$') or to:match('^для восстановления (.+)$') or to:match('^чтобы вернуть (.+)$')
        local founding=to:match('^to found a site in (.+)$') or to:match('^основания поселения в (.+)$')
            or to:match('^чтобы основать поселение в (.+)$')
        local place=toward and settlement(toward,3) or reclaim and settlement(reclaim,4) or founding and location(founding,false)
        if not place then return end
        local goal=toward and G.gear_preposition('к',place) or reclaim and 'возвращать' or 'основывать поселение'
        local verb=({['я']='иду',['мы']='идём',['вы']='идёте',['ты']='идёшь'})[who]
        return G.cap(who)..' '..(verb or many and 'идут' or 'идёт')..' '..goal..' '..place
    end
    function G.contact_heading(s,check)
        if s:find('марш',1,true) or s:find(' — поход',1,true) or s:find('основание$') or s:find('восстановление$')
            or s:find(' — возвращение$') or s:find("'s march ",1,true) or s:find("'s foundation$")
            or s:find("'s reclamation$") then
            if check then return true end
            local march=campaign(s)
            if march then return march end
        end
        for _,list in ipairs(groups) do
            for _,row in ipairs(list) do
                for i=check and 2 or 1,3 do
                    if s:find(row[i],1,true) then
                        if check then return true end
                        local raw,object=merchandise.goal(s,(row[i]:gsub('%-','%%-')))
                        if object and (row[6] and object~='' or not row[6] and object=='') then
                            local who,many=actor(G.trim(raw))
                            if not who then return end
                            local phrase=row[who=='вы' and 5 or many and 4 or 3]
                            if row[6]==0 then
                                object=from_site(object)
                                phrase=phrase:gsub(' из $',' ')
                            elseif row[6]==4 then
                                local site=landmark(object)
                                object=site and site_form(site,4) or counterpart(object,4)
                            elseif row[6]=='accept' or row[6]=='refuse' then
                                local offer=proposals[bare(object)]
                                object=offer and offer[row[6]=='accept' and 2 or 3]
                            elseif row[6] then object=counterpart(object,row[6]) end
                            if object then return G.cap(who)..phrase..object end
                        end
                    end
                end
            end
        end
    end
end
-- L3703-3713. The actor following "Guided by" is the guide.
-- "Rescue" names the person in danger, while "Aid rescue with" names
-- a companion. The log may already contain the old Russian prefixes.
do
    local headings={
        {'Guided by ','Проводник — ','Проводник — ',1},
        {'Rescue ','Спасти ','Спасти ',4},
        {'Insurrection with ','Восстание вместе с ','Восстание вместе ',5},
        {'Entertain people with ','Выступать перед публикой вместе с ','Выступать перед публикой вместе ',5},
        {'Aid rescue with ','Помочь в спасении вместе с ','Помочь в спасении вместе ',5},
        {'Adventure with ','Искать приключения вместе с ','Искать приключения вместе ',5},
        {'Order: Cause trouble for ','Приказ: досаждать ','Приказ: досаждать ',3},
        {'Order: Kill ','Приказ: убить ','Приказ: убить ',4},
        {'Order: Drive off ','Приказ: прогнать ','Приказ: прогнать ',4},
    }
    local previous={
        {'Во главе с ','Проводник — '},
        {'Восстание с ','Восстание вместе с '},
        {'Помощь в спасении вместе с ','Помочь в спасении вместе с '},
        {'Приключение при участии ','Искать приключения вместе с '},
        {'Приказ: устроить неприятности ','Приказ: досаждать '},
    }
    function G.quest_caption(s)
        local done=s:match('^Done: (.+)$') or s:match('^Готово: (.+)$')
        local original=done or s
        for _,pair in ipairs(previous) do
            if original:sub(1,#pair[1])==pair[1] then
                original=pair[2]..original:sub(#pair[1]+1)
                break
            end
        end
        local entry,raw=split_prompt(original,headings)
        if not entry or raw=='' or raw:find('[.!?:]') then return end
        local lead,c=entry[3],entry[4]
        local name=actor_form(raw,c,c==5) or G.party_members(raw,c,'your') or creature_target(raw,c)
        if not name and c==4 then name=raiders[bare(raw)] end
        if not name and c==3 and forces[bare(raw)] then
            local noun=forces[bare(raw)]
            local whom=G.inflect(noun,3)
            if whom~=noun then name=whom end
        end
        if c==5 and name then lead=lead..G.gear_preposition('с',name)..' ' end
        if not name and proper(raw) then
            name=raw
            if c==5 then lead=lead:gsub(' вместе $','')..'. Вместе с вами — '
            elseif entry[1]=='Rescue ' then lead='Кого спасти — '
            elseif c==4 then lead=lead..'врага по имени '
            elseif c==3 then lead=lead..'врагу по имени ' end
        end
        if name then return (done and 'Выполнено. ' or '')..lead..name end
    end
end
-- Speakers refer to themselves as «я» in a rumour. The journal addresses
-- the player as «вы», even when the name comes before the pronoun.
function G.reunion_note(text,rumor,discuss)
    local other,pair
    if discuss then
        other=text:match('^Bring up your reunion with (.+)$')
            or text:match('^Поднять вопрос о воссоединении с (.+)$')
            or text:match('^Заговорить о воссоединении с (.+)$')
        pair=text:match('^Bring up the reunion of (.+)$')
            or text:match('^Поднять вопрос о воссоединении (.+)$')
            or text:match('^Заговорить о воссоединении (.+)$')
    elseif rumor then
        other=text:match('^Spread rumor of your reunion with (.+)$')
            or text:match('^Распространить слухи о вашем воссоединении с (.+)$')
        pair=text:match('^Spread rumor of the reunion of (.+)$')
            or text:match('^Распространить слухи о воссоединении (.+)$')
    else
        other=text:match('^Your reunion with (.+)$') or text:match('^Ваше воссоединение с (.+)$')
        pair=text:match('^The reunion of (.+)$') or text:match('^Воссоединение (.+)$')
    end
    if other then
        local who=actor_form(other,5,true) or creature_target(other,5) or G.party_members(other,5,'your')
        if who then
            local lead=discuss and 'Заговорить о воссоединении ' or rumor and 'Рассказать о воссоединении ' or 'Вы снова вместе '
            return lead..G.gear_preposition('с',who)..' '..who
        end
        if proper(other) then
            if discuss then return 'Заговорить о том, что '..other..' и вы снова вместе' end
            return rumor and 'Пустить слух, что '..other..' и я снова вместе' or other..' и вы снова вместе'
        end
    elseif pair then
        local a,b=merchandise.goal(pair,' and ',' и ')
        if not b then a,b=merchandise.goal(pair,' with ',' с ') end
        if not b then return end
        local first=named(a) or creature_target(a,1) or G.party_members(a,1)
        local last=named(b) or creature_target(b,1) or G.party_members(b,1)
        if first and last then
            local lead=discuss and 'Заговорить о том, что ' or rumor and 'Пустить слух, что '
            return (lead and lead..first or G.cap(first))..' и '..last..' снова вместе'
        end
    end
end
local function rumor_topic(text)
    if text=='Spread rumor of your abduction' or text=='Распространить слухи о вашем похищении' then
        return 'Передать слух о своём похищении'
    end
    local victim=text:match('^Spread rumor of the abduction of (.+)$')
        or text:match('^Распространить слухи о похищении (.+)$')
    if victim then
        local who=named(victim) or creature_target(victim,1)
        if who then return 'Передать слух о похищении (жертва — '..who..')' end
        return
    end
    if text=='Spread rumor of the insurrection' then return 'Распространить слухи о восстании' end
    local rebel=text:match('^Spread rumor of the insurrection against (.+)$')
        or text:match('^Распространить слухи о восстании против (.+)$')
    if rebel then
        local phrase=uprising('there is an insurrection against '..rebel)
        if phrase then return 'Пустить слух, что '..phrase end
        return
    end
    local site=text:match('^Spread rumor of the occupation of (.+)$') or text:match('^Распространить слухи об оккупации (.+)$')
    if site then
        local place=settlement(site,2)
        if place then return 'Передать слух об оккупации '..place end
        return
    end
    local reunion=G.reunion_note(text,true)
    if reunion then return reunion end
    local lost=text:match('^Spread rumor of your lack of possession of (.+)$')
        or text:match('^Распространить слухи об отсутствии у вас (.+)$')
        or text:match('^Распространить слухи о том, что у вас нет (.+)$')
    local held=lost or text:match('^Spread rumor of your possession of (.+)$')
        or text:match('^Распространить слухи о получении вами (.+)$')
        or text:match('^Распространить слухи о том, что у вас есть (.+)$')
    if held then
        local item=merchandise.relic(held,lost and 2 or 1)
        if item then return lost and 'Пустить слух, что у вас нет '..item or 'Пустить слух, что '..item..' у вас' end
        return
    end
    local s=text:match('^Spread rumor of (.+)$') or text:match('^Распространить слухи о (.+)$')
    if not s then return end
    -- The translated possessive suffix can be glued to the previous
    -- name because the original starts with an apostrophe.
    local ruined=s:match("^(.+)'s destruction$") or s:match("^(.+)'s разрушени[еи]$") or s:match('^(.+)разрушении$')
        or s:match('^(.+) — уничтожение$')
    local item=ruined and merchandise.relic(ruined,2)
    if item then return 'Пустить слух об уничтожении '..item end
    local person,place,absent=G.rumor_sighting(s)
    if person then return 'Пустить слух, что '..person..(absent and ' сейчас не ' or ' сейчас ')..place end
end
local function company_job(text)
    local ask=text:match('^Ask for (.+)$') or text:match('^Просить (.+)$')
    local request=ask or text:match('^Grant (.+)$') or text:match('^Предоставить (.+)$')
    if not request then return end
    local who,office
    if ask then
        who,office=request:match('^(.-) to made (.+)$')
        if not who then who,office=request:match('^(.-) to be made (.+)$') end
        if not who then who,office=request:match('^(.-) сделать (.+)$') end
    else
        who,office=request:match('^(.-) work as (.+)$')
        if not who then who,office=request:match('^(.-) работу в качестве (.+)$') end
    end
    if not who then return end
    local jobs=group_jobs[office]
    if jobs then
        local group=hired_group(who)
        if group then return (ask and 'Попросить нанять ' or 'Нанять ')..group..' '..jobs[2] end
        return
    end
    local job,role=position(bare(office))
    local person=job and actor_form(who,4)
    if person and role~='ополчение' and not role:find('^носитель титула ') then
        return (ask and 'Попросить назначить ' or 'Нанять ')..person..' '..job[2]
    end
end
local function local_advice(text)
    local info=text:match('^State (.+)$') or text:match('^Высказать (.+)$')
    if info then
        local person,place=info:match("^(.+)'s location to be (.+)$")
        if not person then person,place=info:match("^(.+)'s местоположение to be (.+)$") end
        if not person then person,place=info:match('^(.-) ?местоположение to be (.+)$') end
        local who=person and (named(person) or creature_target(person,1) or G.party_members(person,1))
        local where=place and location(place,false)
        if who and where then return 'Сообщить, что '..who..' '..where end
        return
    end
    local talk=text:match('^Suggest talking to (.+)$') or text:match('^Посоветовать поговорить с (.+)$')
    local request=talk or text:match('^Suggest traveling to (.+)$') or text:match('^Посоветовать отправиться в (.+)$')
    if not request then return end
    local relative_goal=request:match('^(.+) to find a relative$') or request:match('^(.-) ?, чтобы найти родственника$')
    local target=relative_goal or request:match('^(.+) to offer condolences$')
        or request:match('^(.-) ?, чтобы выразить соболезнования$')
        or request:match('^(.-) ?, чтобы высказать соболезнования$')
    local goal=relative_goal and ', чтобы найти родственника' or target and ', чтобы выразить соболезнования' or ''
    local where=advice_target(talk,target or request)
    if where then return (talk and 'Посоветовать поговорить ' or 'Посоветовать отправиться ')..where..goal end
end
-- The same company can invite the speaker or receive a request from them.
-- Preserve the direction of the invitation when the game translates only the verb.
local membership_topics={
    {'Kick listener out of ','Изгнать из ','Исключить собеседника из объединения '},
    {'Leave ','Покинуть ','Покинуть '},
    {'Refuse invitation to join ','Отказаться от приглашения присоединиться к ','Отклонить приглашение в '},
    {'Accept invitation to join ','Принять приглашение присоединиться к ','Принять приглашение в '},
    {'Invite listener to join ','Пригласить присоединиться к ','Пригласить собеседника в '},
    {'Refuse request to join ','Отказать во вступлении в ','Отклонить просьбу о вступлении в '},
    {'Accept into ','Принять в ','Принять собеседника в '},
    {'Ask to join ','Попросить принять в ','Попросить принять меня в '},
}
-- L13576-13580. In a military order the enemy and the owner of the
-- troops occupy different cases. Only the latter takes a possessive.
local function field_order(text)
    local basis=text:match('^Give an order based on (.+)$') or text:match('^Дать приказ на основании (.+)$')
    if basis then
        if bare(basis)=='agreement' or basis=='договор' then return 'Отдать приказ по условиям договора' end
        return
    end
    local task=text:match('^Order listener to (.+)$') or text:match('^Приказать (.+)$')
    if not task then return end
    local kill=task:match('^kill (.+)$')
    if kill then
        local who=foe(kill) or proper(kill) and 'врага по имени '..kill
        if who then return 'Приказать убить '..who end
        return
    end
    local drive=task:match('^drive (.+)$') or task:match('^отбить (.+)$')
        or task:match('^прогнать (.+)$') or task:match('^вытеснить (войска .+)$')
    if not drive then return end
    local target,site=merchandise.goal(drive,' out of ',' из ')
    local where=site and from_site(site)
    if not where then return end
    local troops=target:match('^the forces of (.+)$') or target:match('^войска (.+)$')
    if troops then
        local owner=army_owner(troops)
        if not owner then return end
        local pro=rulers[G.personal(troops,1)]
        local army=pro and G.possessive(pro,4,1)..' войска' or 'войска '..owner
        return 'Приказать вытеснить '..army..' '..where
    end
    local enemy=foe(target) or proper(target) and 'врага по имени '..target
    if enemy then
        local label='Приказать прогнать '..enemy..' '..where
        if label~=text then return label end
    end
end
function G.route_topic(text)
    local room=merchandise.room_topic(text)
    if room then return room end
    local claim=text:match('^Claim this site for yourself and (.+)$')
        or text:match('^Заявить права на это место от своего имени и от имени (.+)$')
    if claim then
        local group=named_title(claim)
        if group then return 'Заявить права на это место от себя и группы '..group end
        local who=actor_form(claim,2)
        if who then return 'Заявить права на это место от своего имени и от имени '..who end
        return
    end
    if text:find('^Order listener ') or text:find('^Приказать ') or text:find('^Give an order ')
        or text:find('^Дать приказ ') then return field_order(text) end
    if text:find('^Spread rumor ') or text:find('^Распространить слухи ') then return rumor_topic(text) end
    local child=adoptee(text:match('^Ask listener to adopt (.+)$') or text:match('^Попросить усыновить (.+)$'))
    if child then return 'Попросить принять в семью '..child end
    local title=text:match('^Discuss the missing artifact (.+)$') or text:match('^Обсудить пропажу артефакта (.+)$')
    if title and proper(title) then return 'Обсудить пропажу артефакта «'..title..'»' end
    local quest=text:match('^Lay quest to retrieve (.+)$') or text:match('^Поручить вернуть (.+)$')
    local item=quest and merchandise.relic(quest,4,'your')
    if item then return 'Поручить вернуть '..item end
    local returned=text:match('^Praise for returning (.+)$') or text:match('^Похвалить за возвращение (.+)$')
    if returned then
        local object,to=merchandise.goal(returned,' to ',' к ')
        local whom=to and recipient(to,'your')
        local name=merchandise.relic(object,2,'your')
        if name and (not to or whom) then return 'Похвалить за возвращение '..name..(whom and ' '..whom or '') end
    end
    local serve=text:match('^Charge to serve (.+)$') or text:match('^Поручить служить (.+)$')
        or text:match('^Велеть служить (.+)$')
    local patron=serve and service_recipient(serve)
    if patron then return 'Велеть служить '..patron end
    if text=='Bring up your death' or text=='Поднять вопрос о вашей смерти' then return 'Заговорить о собственной смерти' end
    local notice=text:match('^Tell the listener that (.+)$') or text:match('^Сказать, что (.+)$')
    local report=notice and death_notice(notice,true)
    if report then return 'Сказать, что '..report end
    local dead=text:match('^Bring up the death of (.+)$') or text:match('^Поднять вопрос о смерти (.+)$')
        or text:match('^Заговорить о смерти (.+)$')
    local person=dead and (actor_form(dead,2) or creature_target(dead,2) or G.party_members(dead,2))
    if person then return 'Заговорить о смерти '..person end
    if dead and proper(dead) then return 'Заговорить о том, что '..dead..' больше не с нами' end
    if text:find('^Bring up ') or text:find('^Поднять вопрос о воссоединении ') or text:find('^Заговорить о воссоединении ') then
        return G.reunion_note(text,false,true)
    end
    local work=local_advice(text) or office_topic(text) or company_job(text) or treaty_topic(text) or merchandise.topic(text)
    if work then return work end
    local command,group=split_prompt(text,membership_topics)
    if command and command[1]=='Leave ' then
        local site=G.route_site(group,true)
        if site then return 'Покинуть '..site end
    end
    if command and proper(bare(group)) then return command[3]..'«'..bare(group)..'»' end
    if text=='Ask about yourself' or text=='Спросить о себя' then return 'Узнать, что обо мне говорят' end
    local describe=text:match('^Tell listener about (.+)$') or text:match('^Рассказать об? (.+)$')
    local target=describe or text:match('^Ask about (.+)$') or text:match('^Спросить об? (.+)$')
    if target and not target:find('^местоположении ') then
        local verb=describe and 'Рассказать ' or 'Спросить '
        if declined_topics[target] and text==verb..about(target) then return text end
        local who=describe and (relative(target,6,'your') or G.party_members(target,6,'your'))
            or subject(target,6) or creature_target(target,6)
            or merchandise.item(target,6,describe and 'your' or nil)
        if who then return verb..about(who) end
        if not describe and proper(target) then return 'Узнать, чем славится '..target end
        return
    end
    local answer=text:match('^Provide directions to (.+)$') or text:match('^Указать дорогу к (.+)$')
    target=answer or text:match('^Ask for directions to (.+)$') or text:match('^Узнать путь в (.+)$')
    local where=target and (destination(target,false) or merchandise.destination(target))
    if where then return ask_way(where,true,answer) end
    local locate=text:match('^Provide the location of (.+)$') or text:match('^Сказать, где найти (.+)$')
    if locate then
        local goal=subject(locate,4) or creature_target(locate,4) or merchandise.item(locate,4)
        if goal then return 'Сказать, где найти '..goal end
        if proper(locate) then return 'Сказать, где найти '..locate end
        return
    end
    local tell=text:match('^Provide the whereabouts of (.+)$') or text:match('^Сообщить, где искать (.+)$')
    target=tell or text:match('^Ask for the whereabouts of (.+)$') or text:match('^Узнать, где (.+)$')
        or text:match('^Ask the listener for the location of (.+)$')
        or text:match('^Спросить о местоположении (.+)$')
    if target then
        local who=subject(target,1) or creature_target(target,1) or merchandise.item(target,1) or proper(target) and target
        if who then return (tell and 'Сообщить, где ' or 'Узнать, где ')..who end
    end
    target=text:match('^Request a guide to (.+)$') or text:match('^Попросить проводить до (.+)$')
    if target and not proper(target) then
        where=destination(target,true) or merchandise.destination(target)
        if where then return 'Проводите меня '..where end
    end
end
local function topic(s,kind)
    local text=G.clean(s)
    local route=G.route_topic(text)
    if route then return route end
    if kind==210 then
        local msg=text:match('^Попросить о назначении (.+)$') or text:match('^Ask to be made an? (.+)$')
        if msg then return service(msg,true) or text end
    end
    text=text:gsub('^Узнать, где [Tt]he ','Узнать, где '):gsub('^Узнать, где an? ','Узнать, где ')
    text=text:gsub('^Узнать, где находится the ','Узнать, где находится ')
    text=text:gsub('^Узнать путь в (.+)$','Как добраться до места «%1»?')
    text=text:gsub('^Ask for directions to (.+)$','Как добраться до места «%1»?')
    text=text:gsub('^Ask for the whereabouts of the ','Узнать, где ')
    text=text:gsub('^Ask for the whereabouts of ','Узнать, где ')
    if kind==170 then
        text=text:gsub('^Спросить об? the ','Узнать, чем славится '):gsub('^Ask about ','Узнать, чем славится ')
        text=text:gsub('^Тема разговора — ','Узнать, чем славится ')
        text=text:gsub('^Узнать, чем славится the ','Узнать, чем славится ')
    end
    text=text:gsub('^Request a guide to ','Попросить проводить до ')
    if kind==80 or text:find('^Попросить проводить до the ') then
        text=text:gsub('^Попросить проводить до ','Проводите меня туда, где ')
        text=text:gsub('^Проводите меня туда, где the ','Проводите меня туда, где ')
    elseif kind==79 then
        text=text:gsub('^Попросить проводить до (.+)$','Проводите меня до места «%1»')
    end
    text=text:gsub('^Ask about the ','Тема разговора — '):gsub('^Ask about ','Тема разговора — ')
    text=text:gsub('^Спросить об? the (.+)$','Тема разговора — %1')
    text=text:gsub('^Обсудить the ','Обсудить событие — ')
    text=text:gsub('^Discuss the ','Обсудить событие — ')
    text=text:gsub('^Talk about the ','Тема разговора — ')
    text=text:gsub('^The (.+)$',G.cap)
    return text
end
-- A remark between bystanders names the addressee inside the speaker
-- label. Keep the two proper names intact, even when both bear titles.
-- An unidentified speaker instead gets one appearance token followed
-- by a job. DF can localise the body part and job independently. Parse
-- the whole label before the general actor parser sees a possible name.
do
    local function adjective(stem,ending)
        return {stem..(ending or 'ый'),stem..'ому',stem..'ая',stem..'ой'}
    end
    local looks={
        slim=adjective('стройн'), frail=adjective('хил'), scrawny=adjective('щупл'),
        lanky=adjective('долговяз'), chubby=adjective('пухл'),
        stout=adjective('коренаст'), skinny=adjective('худ','ой'),
        muscular=adjective('мускулист'), squat=adjective('приземист'),
        ['low-voiced']='с низким голосом',
    }
    for _,row in ipairs({
        {'upturned',adjective('курнос'),'нос','nose','nosed'},
        {'tangled',adjective('кривозуб'),'зубы','tooth','toothed'},
        {'long',adjective('длиннобород'),'борода','beard','bearded'},
        {'greasy','с сальными волосами','волосы','hair','haired'},
        {'dry','с сухими волосами','волосы','hair','haired'},
        {'wavy','с волнистыми волосами','волосы','hair','haired'},
        {'curly','с кудрявыми волосами','волосы','hair','haired'},
        {'straight','с прямыми волосами','волосы','hair','haired'},
        {'hooked','с крючковатым носом','нос','nose','nosed'},
        {'long','с длинным носом','нос','nose','nosed'},
        {'broad','с широким носом','нос','nose','nosed'},
        {'narrow','с узким носом','нос','nose','nosed'},
        {'thin','с тонкими губами','губы','lips','lipped'},
        {'thick','с толстыми губами','губы','lips','lipped'},
        {'fuse-lobed','с приросшими мочками ушей','уши','ears','eared'},
        {'great-lobed','с большими мочками ушей','уши','ears','eared'},
        {'small-lobed','с маленькими мочками ушей','уши','ears','eared'},
        {'hanging-lobed','с отвисшими мочками ушей','уши','ears','eared'},
        {'close-set','с близко посаженными глазами','глаза','eyes','eyed'},
        {'wide-set','с широко посаженными глазами','глаза','eyes','eyed'},
    }) do
        for i=3,#row do looks[row[1]..'-'..row[i]]=row[2] end
    end
    local jobs={}
    for _,key in ipairs({'diagnostician','guard','head advisor','head doctor','holy beginning','king','law-giver','metal crafter','queen'}) do
        local title=G.d.office[key]
        if title then jobs[key],jobs[title]=title,title end
    end
    for _,title in ipairs({'прядильщица','травница','девочка','мальчик'}) do jobs[title]=title end
    function G.conversation_descriptor(s,c,brief)
        if not s or c and c~=1 and c~=3 then return end
        local token,job=bare(s):match('^([^ ]+) (.+)$')
        local look=token and looks[G.uncap(token)]
        if not look then return end
        local title=jobs[job] or trades[job]
        if not title then return end
        local noun=role_form(title,c or 1)
        if brief then return ceremonial[title] and '«'..G.cap(title)..'»' or noun end
        if type(look)=='string' then return noun..' '..look end
        local index=(not ceremonial[title] and feminine(title) and 2 or 0)+(c==3 and 2 or 1)
        return look[index]..' '..noun
    end
end
local peoples={['гоблин']=true,['дварф']=true,['эльф']=true,['человек']=true,['кобольд']=true}
local function participant(s,c,roster)
    s=bare(s)
    local description=G.conversation_descriptor(s,c)
    if description then return description end
    -- In the native "(к ...)" label a profession plus a full name is
    -- the roster entry itself. Preserve its spelling and the name.
    local keep=roster and not s:find('[a-z]') and G.lower(s)~=s
    local actor=G.personal(s,c) or G.party_members(s,c or 1) or not keep and actor_form(s,c or 1)
    if actor then return actor end
    if c==3 and (s:find(' and ',1,true) or s:find(' и ',1,true)) then
        local group=G.gear_series(s,function(part)
            return actor_form(part,3) or G.party_members(part,3) or creature_target(part,3)
        end)
        if group then return group end
    end
    local race,job,name=s:match('^([^ ]+) ([^ ]+) (.+)$')
    if race and peoples[race] and G.lower(job)==job and G.uncap(name)~=name then
        local role=G.d.office[job] or job
        if not role:find('[a-zA-Z ]') then return race..'-'..role..' '..name end
    end
    return s
end
local function hunter(words)
    local land,amount,game,stop=words:match('^Пока я выслеживаю добычу в краю под названием (.+), на моём счету уже ([a-z%d %-]+) — (.+)([.!])$')
    if not land then return end
    local n=tonumber(G.d.num[amount] or amount)
    if not n then return end
    local intro='Охочусь в краю «'..land..'». '
    if n%10>=5 or n%10==0 or (n%100>=11 and n%100<=14) then
        return intro..'На моём счету уже '..n..' '..G.inflect(game,2)..stop
    end
    return intro..'Моя добыча — '..game..' ('..n..')'..stop
end
-- The native compliment translates "makes" in isolation as "вызывает".
-- Resolve the entire garment before agreeing the verb with the item count.
local function outfit_compliment(words)
    if not G.item_name then return end
    local body=words:match('^(.+) the outfit%.$') or words:match('^(.+) наряд%.$')
    if not body then return end
    local item,verb=body:match('^(.+) really ([^ ]+)$')
    if not item then item,verb=body:match('^(.+) и правда ([^ ]+)$') end
    if verb~='make' and verb~='makes' and verb~='вызывает' and verb~='делать' then return end
    item=bare(item)
    if not item or item~=G.lower(item) or item:find('[«»"]') then return end
    local name,gender=G.item_name(item)
    if not name and item:find(' шерстян',1,true) then
        local raw=item:gsub(' шерстяная ',' шерстяной '):gsub(' шерстяное ',' шерстяной '):gsub(' шерстяные ',' шерстяной ')
        if raw~=item then name,gender=G.item_name(raw) end
    end
    if not name or not gender or name:find('[a-zA-Z]') then return end
    return G.cap(name)..(gender==4 and ' отлично дополняют наряд.' or ' отлично дополняет наряд.')
end
local function embedded(words,exact,short)
    if not spoken and words:find('[A-Za-z]') then speech_dictionary() end
    local original=G.clean(words)
    if spoken and spoken[original] then return spoken[original] end
    if original:find(' наряд%.$') or original:find(' the outfit%.$') then
        local praise=outfit_compliment(original)
        if praise then return praise end
    end
    local query=G.road_speech(original,short)
    if query then return query end
    local tally=hunter(original)
    if tally then return tally end
    if not original:find('[.!?]+"? ') then return words end
    -- A greeting, a warning and a response can be one record. Try the
    -- longest complete line first, preserving every unmatched segment.
    -- Match normalised fragments, but keep the exact spelling and
    -- spacing of anything we did not translate, especially quotations.
    local parts,raw={},{}
    local start=1
    for _,right in boundaries(words,'[.!?]+[ \t\r\n]+') do
        raw[#raw+1]=G.trim(words:sub(start,right))
        start=right+1
    end
    if start<=#words then raw[#raw+1]=words:sub(start) end
    -- A complete quoted reply can precede another sentence. A quote
    -- embedded in a longer sentence (e.g. the name of a sword) cannot.
    if spoken then
        for i=#raw,1,-1 do
            local reply,rest=raw[i]:match('^("[^"]+[.!?]")%s+(.+)$')
            if reply and spoken[reply] then
                raw[i]=reply
                table.insert(raw,i+1,rest)
            end
        end
    end
    if #raw<2 then return words end
    for i,part in ipairs(raw) do parts[i]=G.clean(part) end
    local out={}
    local i,changed=1,false
    while i<=#parts do
        local ru,stop
        for j=math.min(i+3,#parts),i,-1 do
            local phrase=table.concat(parts,' ',i,j)
            ru=spoken and spoken[phrase]
            if not ru and j==i+1 then
                ru=invitation(phrase,short) or debate(phrase) or local_news(phrase) or realm_news(phrase) or kinship(phrase)
                    or interference(phrase) or quest_answer(phrase,short) or merchandise.speech(phrase,short) or treasure(phrase)
                    or (phrase:find('^Beware! ') or phrase:find('^Будьте осторожны! ')) and beast_quest(phrase,short)
                    or (phrase:find('^I do not know! ') or phrase:find('^Не знаю! ')) and commission(phrase,short)
                    or phrase:find('^%[') and aside(phrase)
            end
            if not ru and j==i+2 then ru=offer(phrase) or debate(phrase) end
            if not ru and (j==i+1 or j==i+2) then ru=revelation(phrase) end
            if ru then stop=j break end
        end
        ru=ru or G.road_speech(parts[i],short)
        if exact and not ru and parts[i]:find('[A-Za-z]') then return words end
        if ru and (stop or ru~=parts[i]) then changed=true end
        out[#out+1]=ru or raw[i]
        i=(stop or i)+1
    end
    return changed and table.concat(out,' ') or words
end
local verbs={say=true,says=true,shout=true,shouts=true}
local shouts={['я']='кричу',['вы']='кричите',['мы']='кричим',['они']='кричат',['ты']='кричишь',['все']='кричат'}
local function speaker_label(s,short,space)
    -- Both "A says (to B)" and "A (to B) says" occur in combined logs.
    local head,verb=s:match('^(.+) ([a-z]+)$')
    if not verbs[verb] then head,verb=s,nil end
    local who,to=head:match('^(.+) %(к (.+)%)$')
    if not who then who,to=head:match('^(.+) %(to (.+)%)$') end
    if not verb then
        local actor,action=(who or head):match('^(.+) ([a-z]+)$')
        if not to then actor,action,to=head:match('^(.+) ([a-z]+) to (.+)$') end
        if verbs[action] then who,verb=actor,action
        elseif not who then to=nil end
    end
    local group,many=G.party_members(who or head,1)
    local label=group or G.conversation_descriptor(who or head) or G.road_speaker(who or head)
    if who then label=label or participant(who,1)
    elseif not label and verb and proper(bare(head)) then label=bare(head) end
    if not label then return s end
    local shout=(verb=='shout' or verb=='shouts') and ' '..(shouts[label] or many and 'кричат' or 'кричит') or ''
    local addr=to and participant(to,3,not verb and head:find(' (к ',1,true))
    -- One fixed journal row can be narrower than the upper banner.
    -- Keep both jobs, the spoken words and every genuine name. Never
    -- shorten two similar labels into indistinguishable participants.
    if space and #label+#shout+(addr and #addr+3 or 0)>space then
        local actor=G.conversation_descriptor(who or head,1,true)
        local target=to and G.conversation_descriptor(to,1,true)
        if actor~=target then
            if target then addr=G.conversation_descriptor(to,3,true) end
            if actor and #label+#shout+(addr and #addr+3 or 0)>space then label=actor end
        end
    end
    label=G.cap(label)..shout
    if not to then return label end
    return label..(short and ' > '..G.cap(addr) or ' (кому — '..addr..')')
end
local function joke_intro(words)
    if words:sub(1,3)=='...' then
        local tail=words:match('^%.%.%.[Ии] тут (.+)$') or words:match('^%.%.%. and the (.+)$')
        if not tail then return end
        local raw=tail:match('^(.+) при виде солнца тут же выворачивает наизнанку!$')
            or tail:match('^(.+) saw the sun and vomited on the spot!$')
        local race=races[raw] or peoples[raw] and raw
        if race then return '...И тут '..G.inflect(race,4)..' при виде солнца вывернуло наизнанку!' end
        return
    end
    local joke=words:match('^Так вот, (.+)$') or words:match('^So, the (.+)$')
    if not joke or not joke:find(' and ',1,true) then return end
    local function actor(s)
        local key=bare(s)
        if not key:find('[A-Za-z]') or proper(key) or key:match('^«.+»$') or key:match('^".+"$') then return key end
        return actor_form(key,1)
    end
    local body,stop=joke:match('^(.-)([.!?]*)$')
    local list,start={},1
    for left,right in boundaries(body,' and ') do
        local next_word=body:sub(right+1):match('^([^ ]+)')
        -- Between capitalised words the conjunction can be part of a name.
        if next_word and next_word==G.uncap(next_word) then
            local who=actor(body:sub(start,left-1))
            if not who then return end
            list[#list+1]=who
            start=right+1
        end
    end
    local last=#list>0 and actor(body:sub(start))
    if last then return 'Так вот, '..table.concat(list,', ')..' и '..last..stop end
end
-- Inflect the speaker's words only when the label is explicit. Names,
-- professions and the sex of the addressee are not reliable evidence.
local voiced_greetings={
    ['Well met.']={'Рад встрече.','Рада встрече.'},
    ['I am lost.']={'Я заблудился.','Я заблудилась.'},
    ['How may I be of service?']={'Чем могу быть полезен?','Чем могу быть полезна?'},
}
local function heard(speaker,words,short,width)
    local forms=voiced_greetings[words]
    words=embedded(words,false,short)
    -- An already translated fragment can start a complete reply. Don't
    -- capitalise arbitrary labels, continuation lines or quoted names.
    if words=='в порядке.' and (speaker:find(' (к ',1,true) or speaker:find(' (to ',1,true)) then
        words=G.cap(words)
    end
    speaker=speaker_label(speaker,short,short and (width or 80)-2-#words)
    if forms then
        local head=speaker:match('^[^ ]+')
        local sex=head and known_sex[G.uncap(head)]
        if sex then words=forms[sex] end
    end
    words=joke_intro(words) or words
    local hello,name,ending=words:match('^([^ ]+) ([^,.!?:]+)([.!?].*)$')
    if (hello=='Приветствую' or hello=='Здравствуйте') and G.uncap(name)~=name then
        words=hello..', '..name..ending
    end
    return speaker,words
end
-- DF can localize the performer, verb and activity separately. Join
-- only known pieces and leave the work's name out of the speech parser.
local actions={
    begin=1,['начинаете']=1,['начинают']=1,
    finish=2,['заканчиваете']=2,['заканчивают']=2,
    interrupt=3,['прерываете']=3,['прерывают']=3,
}
local player={'Вы начинаете ','Вы заканчиваете ','Вы прерываете '}
local troupe={'Исполнители начинают ','Исполнители заканчивают ','Исполнители прерывают '}
local activities={
    ['an improvised recital of ']='чтение произведения ',
    ['импровизированная декламация произведения ']='чтение произведения ',
    ['импровизированное чтение произведения ']='чтение произведения ',
    ['reciting the poem ']='читать стихотворение ',['декламация стихотворения ']='читать стихотворение ',
    ['improvised music, ']='музыкальную импровизацию ',['музыкальная импровизация, ']='музыкальную импровизацию ',
    ['the musical composition ']='играть ',['музыкальное произведение ']='играть ',
    ['исполнение произведения ']='исполнять произведение ',
    ['an improvised dance, ']='танцевальную импровизацию ',['танцевальная импровизация, ']='танцевальную импровизацию ',
    ['dancing ']='исполнять танец ',['танцующий']='исполнять танец ',['танцует ']='исполнять танец ',
    ['a sermon on ']='проповедь на тему ',['проповедь на тему ']='проповедь на тему ',
}
local interrupted={
    ['читать стихотворение ']='чтение стихотворения ',['играть ']='исполнение произведения ',
    ['исполнять произведение ']='исполнение произведения ',['исполнять танец ']='танец ',
}
local function performance(s,short)
    if not G.work_title or not s:find('%.$') then return end
    local who,verb,what=s:match('^([^ ]+) ([^ ]+) (.+)%.$')
    if who=='The' and verb=='performers' then
        who='Исполнители'
        verb,what=what:match('^([^ ]+) (.+)$')
    end
    local v=actions[verb]
    local group=(who=='Вы' or who=='You') and player or who=='Исполнители' and troupe
    if not group or not v then return end
    local tale=what:match('^the story of (.+)$') or what:match('^историю про (.+)$')
    if tale and G.event_title then
        local ru=G.event_title(tale,short)
        if ru~=tale or not ru:find('[A-Za-z]') then
            return group[v]..'рассказ «'..ru:gsub('[«»]','"')..'».'
        end
    end
    for prefix,label in pairs(activities) do
        if what:sub(1,#prefix)==prefix then
            local title=G.work_title(what:sub(#prefix+1))
            if not title then return end
            if v==1 and label=='чтение произведения ' then
                return (group==player and 'Вы с ходу читаете ' or 'Исполнители с ходу читают ')..'произведение '..title..'.'
            end
            if v==3 then label=interrupted[label] or label end
            return group[v]..label..title..'.'
        end
    end
end
-- The native renderer may translate the owner, the limb or the whole
-- predicate. Let the inspection parser verify the anatomical subject.
local wound_owner={His=true,Her=true,Its=true,Your=true,Their=true,My=true,Our=true,
    ['Его']=true,['Её']=true,['Ее']=true,['Ваш']=true,['Ваша']=true,['Ваше']=true,['Ваши']=true,['Их']=true}
local function report(s,short,width)
    local act=performance(s,short)
    if act then return act end
    local tally=hunter(s)
    if tally then return tally end
    if G.journey_intro then
        local intro=G.journey_intro(s)
        if intro then return intro end
    end
    if G.encounters and wound_owner[s:match('^([^ ]+) ')] and not s:find('[:«»"]') then
        local value=G.encounters.wound_text(s,short)
        if value~=s then return value end
    end
    if G.adventure_strike and (s:find('^Вы ') or s:find('^You ')) then
        local hit=G.adventure_strike(s,short)
        if hit then return hit end
    end
    local speaker,words=s:match('^(.-):[ \t\r\n]*(.*)$')
    if words then
        local role,speech=heard(speaker,words,short,width)
        if role~=speaker or speech~=words then
            speaker,words=role,speech
            s=speaker..': '..words
        end
        local msg=words:match('^Хочу стать (.-)%.[ \t\r\n]*Вы меня примете%?$')
            or words:match('^I wish to become an? (.-)%.[ \t\r\n]*Will you have me%?$')
        if msg then
            local request=service(msg,false,short)
            if request then
                return G.cap(speaker:gsub('^You$','Вы'):gsub('^The ',''))..': '..request
            end
        end
    end
    -- Check observations first: an apple tree and an apple start alike.
    -- Unknown observations must continue to the inventory renderer.
    if G.field_event and (s:find('^You see ') or s:find('^Вы видите ')) then
        local scene=G.field_event(G.clean(s))
        if scene then return scene end
    end
    -- The inventory parser can recognise just the pronoun before
    -- "получает просьбу". Only supersede it for a complete commission.
    if not words and native_order(s) then
        local order=commission(G.clean(s),short)
        if order then return order end
    end
    if not words and not s:find('[.!?]$') then
        local news=G.contact_notice(G.clean(s))
        if news then return news end
    end
    if G.inventory_report then
        local text=G.inventory_report(s,short)
        if text then return text end
    end
    -- Keep complete report translations. If a generic template captured
    -- only part of a line ("I miss ..."), try the whole spoken sentence
    -- before accepting a mixed-language result.
    local event=G.translate_report and G.translate_report(s)
    if event and not event:find('[A-Za-z]') then return event end
    if not words and (greetings[s] or s:find('[.!?]$') or s:find('%.%]$') or s:find('^".+[.!?]"$')
        or s:find(' был разрушен$')) then
        local line=embedded(s,true,short)
        if line~=s then return line end
    end
    if event then return event end
    s=s:gsub('^You:','Вы:'):gsub('^You say:','Вы:'):gsub('^You shout:','Вы кричите:')
    s=s:gsub('^A voice:','Голос:'):gsub('^A distant voice:','Голос издали:')
    s=s:gsub('^The ([^:]+):',function(speaker) return G.cap(speaker)..':' end)
    s=s:gsub('^An? ([^:]+):',function(speaker) return G.cap(speaker)..':' end)
    s=s:gsub('^You: ','Вы: '):gsub('^Someone:','Кто-то:')
    s=s:gsub('^Somebody:','Кто-то:'):gsub('^Unknown:','Незнакомый голос:')
    s=s:gsub('^You ','Вы ')
    s=s:gsub('^Некоторые дети начинаете ','Некоторые дети начинают '):gsub('^Исполнители начинаете ','Исполнители начинают ')
    s=s:gsub('^Some children begin ','Несколько детей начинают '):gsub('^The performers begin ','Исполнители начинают ')
    s=s:gsub(' begins playing make believe%.$',' начинает играть понарошку.')
    s=s:gsub(' playing make believe%.$',' играть понарошку.')
    s=s:gsub(' начинает играют в выдуманные миры%.$',' начинает играть понарошку.')
    s=s:gsub(' начинают играют в выдуманные миры%.$',' начинают играть понарошку.')
    s=s:gsub(' начинает играют с ',' начинает играть с '):gsub(' начинают играют с ',' начинают играть с ')
    local left,title=s:match('^(.-) the story of (.-)%.$')
    if not left then left,title=s:match('^(.-) историю про (.-)%.$') end
    if left and title and G.event_title then
        local ru=G.event_title(title,short)
        if not ru:find('[A-Za-z]') then
            left=left:gsub('^Вы begin','Вы начинаете'):gsub('^Вы finish','Вы заканчиваете')
            return left..' рассказ «'..ru:gsub('«','"'):gsub('»','"')..'».'
        end
    end
    if s:find('^The ') or s:find('^An? ') then
        s=G.cap((s:gsub('^The ',''):gsub('^An? ','')))
    end
    return s
end
local memo={}
local spoken_heads={
    ['Пусть']=true,['Даже']=true,['Хоть']=true,['Простите,']=true,['О']=true,
    ['Я']=true,['Мы']=true,['Мне']=true,['Моё']=true,['За']=true,['Вам']=true,['С']=true,['Да,']=true,
    ['Прошу,']=true,['Расскажите']=true,['Чем']=true,['Хотите']=true,['Присоединяйтесь']=true,['Как']=true,
}
local function needs_preview(raw)
    if raw:find('[A-Za-z]') or raw:find(' (к ',1,true) or raw:find(' начинаете ',1,true)
        or raw:find(' играют ',1,true) or raw:find('^Вы промахиваетесь по ') or raw:find('[.!?] +') then return true end
    -- The executable translates the components before the final case is
    -- known. All-Cyrillic reports and dialogue still need the same pass.
    return (G.field_preview and G.field_preview(raw)) or raw:find('^Вы видите ') or raw:find(': ',1,true)
        or raw:find('^Вы заканчиваете ') or raw:find('^Вы прерываете ') or raw:find('^Исполнители ')
        or spoken_heads[raw:match('^([^ ]+) ')] or wound_owner[raw:match('^([^ ]+) ')]
        or raw:find('^Что вы можете рассказать о ') or raw:find('^У нас есть ')
        or raw=='Скажите мне и оставайтесь сколько хотите.' or raw=='Возможно, мне наконец-то повезёт!'
        or raw:find('^Вы окажете мне честь') or raw:find('^Вы больше не можете быть ')
        or raw:find('^Возьмёте меня на должность ')
        or raw:find('^Не возьмёте к себе в семью ') or raw:find('^Вы согласны стать ')
        or raw:find(' — мой ',1,true) or raw:find(' являются ',1,true) or raw:find('^Теперь меня разлучили с ')
        or raw:find(' теперь в изгнании.',1,true)
        or raw:find('^На меня нападает мой собственный покойный ')
        or raw:find(' вернул',1,true) or raw:find(' знания от безвозвратной ',1,true)
        or raw:find('^Стража ') or raw:find('^Есть и дальний дозор ') or raw:find('^Группа ')
        or raw:find(' правит ',1,true) or raw:find('^Резиденция ') or raw:find('^Ищи это место, ')
        or raw:find('^Ищите это место, ')
        or sanctions[raw] or raw:find(' из их родного поселения ',1,true)
        or raw:find('^Теперь мы будем жить под властью ') or relation_ends[raw:match(' ([^ ]+)%.$')]
        or raw:find('платить дань ',1,true) or raw:find('^Да воцарится мир между ')
        or raw:find('^Армия ') or raw:find(' была завоёвана',1,true) or raw:find('^Это место было захвачено')
        or raw:find('^Банда преступников, ') or raw:find('^Грязные делишки ведутся ')
        or raw:find('^Сначала поищи в ') or raw:find('^Ваша комната — ')
        or raw:find('^Там есть ') or raw:find(' есть%.$') or raw:find('^Близлежащий район называется ')
        or raw:find(' умолк на мгновение.',1,true) or raw:find(' самообладание.]',1,true)
        or raw:find(' нервно оглядывается ',1,true) or raw:find(', похоже, ',1,true)
        or raw:find(' сохраняет невозмутимое ',1,true) or raw:find(' вздрагивает.',1,true)
        or raw:find(' воссоединился с ',1,true) or raw:find('глава семьи',1,true) or raw:find('^Глава семьи ')
        or raw:find('предок нашей семьи',1,true) or raw:find('^Предок нашей семьи ')
        or raw:find(' за власть.',1,true) or raw:find(' бежит ещё до нападения.',1,true) or raw:find(' отрядов бежало.',1,true)
        or raw:find('^Выбросить ') or raw:find('^Бросить на землю ')
        or raw:find('^Может, согласитесь обменять ') or raw:find('^Где наход[ия]тся ')
        or raw:find('^Могу я предложить вам ') or raw:find('^Вас интересу[ею]т ')
        or (G.inventory_native_lead and G.inventory_native_lead(raw))
        or raw:find('^Находку нужно принести ') or raw:find('^Все находки нужно принести ') or raw:find('^Спасибо, что вернули ')
        or raw:find('^Было бы замечательно, если ') or raw:find('^Этот предмет нужен мне как символ ')
        or raw:find(' — сокровище ',1,true) or raw:find('^Как представитель ') or raw:find('^я хочу чтобы ')
        or raw:find('^[Ээ]то символ ') or raw:find(' желает ',1,true) or raw:find(' считает, что древние останки',1,true)
        or raw:find(' считает, что реликвии времён сотворения мира вроде ',1,true)
        or raw:find('^Всё началось из%-за ') or raw:find('^Ещё здесь есть ')
        or raw:find('^Должно быть, такова воля ') or raw:find('^Да будет благословен ') or raw:find('^Да будут благословенны ')
        or raw:find('^Нам пришлось уйти из ')
        or raw:find('^Не подскажете, где найти ') or raw:find('^Не укажете путь в ')
        or raw:find(' изгнаны из ',1,true) or raw:find(' м[её]ртв[!.]$') or raw:find('^Ищите врага в ')
        or raw:find('^Вам предстоит изгнать ') or raw:find('^Прогоните разбойников из ')
        or raw:find('^Прогоните эту затаившуюся тварь ')
        or raw:find('^У меня поручение от ') or raw:find('^Нельзя бросать ')
        or G.contact_candidate(raw)
        or raw:find('^Добро пожаловать в ') or raw:find(' живёт в ',1,true) or raw:find(' стоит ',1,true)
        or native_order(raw) or raw:find('^Что делает мне ещё больнее, этот бесчестный злодей ')
        or raw:find('^Этот мерзкий злодей ') or raw:find('^Этот кровососущий злодей ')
        or raw:find('^Спасите нас от этого ') or raw:find('^Говорят, ') or raw:find('^До меня дошёл слух, что ')
        or raw:find('^Я слышу ') or raw:find('^Мне казалось, вы называли себя ')
        or raw=='Другое оружие не может резать так глубоко.'
        or raw:find(' был похищен[.!]$') or raw:find(' был украден[.!]$')
        or raw:find('^По слухам, это было в поселении ') or raw:find('^В последний раз мне попадалось это в поселении ')
        or raw:find('^Мне говорили, что последний владелец — ') or raw:find('^На моих глазах этим владел ')
        or raw:find('^По последним слухам, эта вещь была ') or raw:find('^В последний раз мне довелось видеть эту вещь ')
        or raw:find(' не обладает ',1,true) or raw:find('по слухам,? находится в ')
        or raw:find('^Я ненавижу ')
        or raw:find(' торг',1,true) or raw:find('^Крупнейшее из них ')
        or raw:find('^Так и быть, дарую ')
end
local function preview_lines(value,width)
    if #value<=width and not value:find('[\t\r\n]') then return {value} end
    return G.wrap(value,width)
end
local function previews(v,kind)
    local n=#v
    if n==0 then memo[kind]=nil return end
    local low=math.max(0,n-140)
    -- Opening the journal again can restore only the middle of the
    -- visible list. Cache strings and IDs, never live DF row pointers.
    local seen=memo[kind]
    if seen and seen.n==n then
        local same=true
        for i=n-1,low,-1 do
            local row=v[i]
            local parent=row and row.parent
            if seen[i]~=(row and row.str) or seen.id[i]~=(parent and parent.id)
                or seen.text[i]~=(parent and parent.text) then
                same=false
                break
            end
        end
        if same then return end
    end
    if not seen or seen.n~=n then seen={n=n,id={},text={}} end
    local i=low
    while i<n do
        local row=v[i]
        local j=i+1
        if row and row.parent then
            local raw=row.parent.text
            local id=row.parent.id
            while j<n and v[j] and v[j].parent and v[j].parent.id==id do j=j+1 end
            if raw and #raw<=3000 and (i==0 or not v[i-1].parent or v[i-1].parent.id~=id) and needs_preview(raw) then
                local value=report(raw,false)
                if value~=raw then
                    local max_width=kind=='upper' and 96 or 80
                    local width=0
                    for k=i,j-1 do width=math.max(width,#v[k].str) end
                    if width<12 then width=math.min(math.max(#raw,24),max_width) end
                    -- A one-line source may be shorter than even the compact
                    -- translation. Both versions have the same available row.
                    if j==i+1 then width=math.max(width,max_width) end
                    local lines=preview_lines(value,width)
                    if #lines>j-i then lines=preview_lines(report(raw,true,width*(j-i)),width) end
                    if #lines<=j-i then
                        for k=i,j-1 do
                            local ru=lines[k-i+1] or ' '
                            if v[k].str~=ru then v[k].str=ru end
                        end
                    elseif raw:find('^You ') then
                        local first=row.str
                        if #first==0 then first=raw end
                        row.str=first:gsub('^You ','Вы ')
                    end
                end
            end
        elseif row and row.str then
            local text=report(row.str,false)
            if text~=row.str then row.str=text end
        end
        for k=i,j-1 do
            local current=v[k]
            local parent=current and current.parent
            seen[k]=current and current.str
            seen.id[k]=parent and parent.id
            seen.text[k]=parent and parent.text
        end
        i=j
    end
    memo[kind]=seen
end
local subjects={
    [210]='должность, служба, наняться, вступить, работа',
    [17]='слух, событие, происшествие, рассказать',
    [172]='чувства, эмоции, самочувствие',
    [11]='беды, проблемы, неприятности',
    [76]='дорога, направление, путь, где',
    [169]='репутация, слава, кто',
    [115]='правитель, власть, оккупация',
    [2]='торговля, обмен, сделка, долги, купить, продать, погасить',
    [94]='обменять, обмен, дать, взять, показать, предложить, передать, вещи',
    [88]='услуга, просьба, требование, приказ',
    [225]='расследование, допрос',
    [3]='спутник, присоединиться, отряд, группа, вместе',
    [104]='владение, права, притязания, место, группа',
    [124]='соседи, город, деревня, торговые партнёры',
    [4]='окрестности, места',
    [196]='выразить, чувства, эмоции',
    [197]='убеждения, ценности, взгляды',
    [143]='погода',[144]='природа',[231]='комплимент, лесть',
    [232]='успокоить, утешить, спокойствие',[233]='шутка, юмор',
    [10]='обвинение, ночь, существо, чудовище',[8]='профессия, работа, занятие, ремесло',
    [7]='семья, родня, родственники',[102]='хвастовство, расправа, убийство',
    [5]='до свидания, прощай, прощание, закончить, выйти',[21]='сменить, тема, назад',
    [32]='приключение, спутник, отряд',[33]='проводник, проводить, место, дорога',[180]='выступление, труппа, развлечь',
    [226]='хозяин, начальник',[227]='замысел, заговор, план',
    [77]='место, дорога, путь',[78]='местонахождение, где, имя',
    [79]='проводник, место, дорога',[80]='проводник, имя, где',
    [170]='репутация, имя, слава',
}
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local function readbox(b)
    local rows={}
    for i,r in ipairs(b.text) do
        if not r then return '' end
        rows[#rows+1]=r.value
    end
    return G.clean(table.concat(rows,' '))
end
local function option(raw,kind,which,level)
    if kind==198 and G.belief then
        local phrase,keys,more=G.belief(raw,which,level)
        if phrase then return phrase,keys,more end
    end
    local text=topic(raw,kind)
    local keys=subjects[kind]
    -- «hawk» and «yield» have unrelated meanings outside these choices.
    -- Keep their search hints local to the complete action.
    if text=='Расхвалить свой товар' or text=='Hawk your wares' then
        text,keys='Расхвалить свой товар','товар, расхвалить, предложить, продать, торговля'
    elseif text=='Потребовать, чтобы собеседник сдался' then
        keys='требование, сдача, сдаться, прекратить бой'
    elseif text:find('^Потребовать, чтобы собеседник бросил ') then
        keys='требование, бросить, на землю, предмет'
    elseif text:find('^Предложить собеседнику обменять ') then
        keys='обмен, обменять, предложить, предмет, взамен'
    elseif text:find('^Принять отказ собеседника обменять ') then
        keys='обмен, отказ, согласиться, предмет'
    elseif kind==13 then
        if text:find('^Передать слух о .*похищении') then keys='слух, похищение, жертва'
        elseif text:find('^Пустить слух об уничтожении ') then keys='слух, уничтожение, артефакт, сокровище'
        elseif text:find(' снова вместе$') or text:find('^Рассказать о воссоединении ') then keys='слух, воссоединение, встреча'
        elseif text:find('^Передать слух об оккупации ') then keys='слух, оккупация, захват'
        elseif text=='Распространить слухи о восстании' or text:find(' подняли восстание',1,true) then keys='слух, восстание'
        elseif text:find('^Пустить слух, что у вас нет ') or text:find('^Пустить слух, что .+ у вас$') then
            keys='слух, владение, сокровище, артефакт'
        elseif text:find(' сейчас не ',1,true) then keys='слух, отсутствие, место'
        elseif text:find('^Пустить слух, что ') then keys='слух, присутствие, место' end
    end
    return text,keys
end
local function score(q,title,keys,extra)
    local points=0
    local function scan(s,base)
        if not s then return end
        local norm=fold(s)
        if norm==q then points=math.max(points,base+3)
        elseif norm:find(q,1,true) then
            local hit=(' '..norm:gsub('[ \t\r\n,%.%(%)%?«»]',' ')..' '):find(' '..q..' ',1,true)
            if hit then points=math.max(points,base+2)
            elseif (' '..norm):find(' '..q,1,true) then points=math.max(points,base+1)
            else points=math.max(points,base) end
        end
    end
    scan(keys,7)
    scan(title,4)
    scan(extra,1)
    return points
end
-- Use the native menu's pointers as indivisible entries. Never reconstruct
-- a choice from its text or carry references across input events.
local function sort_choices(c,rows,query)
    local indexed={}
    local list=c.conv_choice_info
    local used={}
    for i=0,#list-1 do
        local info=list[i]
        if not info or used[info.orig_index] then return end
        local row=rows[i+1]
        local rank=score(query,row.title,row.keys,row.also)
        used[info.orig_index]=true
        indexed[i+1]={info=info,rank=rank,original=info.orig_index}
    end
    table.sort(indexed,function(a,b)
        if a.rank==b.rank then return a.original<b.original end
        return a.rank>b.rank
    end)
    for i,row in ipairs(indexed) do
        row.info.ranking=row.rank*1000000
        if list[i-1].orig_index~=row.original then list[i-1]=row.info end
    end
    c.choice_scroll_position=0
end
local filter
local function choice(setbox)
    local a=df.global.game.main_interface.adventure
    local c=a.conversation
    if c.open then
        local list=c.conv_choice_info
        local q=c.conv_string_filter
        local russian=q:find('[\128-\255]') and #G.trim(q)>0
        local rerank=russian and not c.selecting_tact and #list>0 and
            (not filter or filter.q~=q or filter.n~=#list or filter.top~=list[0].orig_index
            or filter.label~=readbox(list[0].title) or filter.rank~=list[0].ranking)
        local pos=math.max(0,c.choice_scroll_position)
        local _,height=dfhack.screen.getWindowSize()
        local offset=0
        local rows={}
        for i,info in ipairs(list) do
            -- Scroll units are individual screen lines, including a search
            -- hint and a separator for each option. Rich titles can wrap.
            local n=#info.title.text
            if not rerank and offset>pos+height then break end
            if rerank or offset+n+2>=pos then
                local raw=readbox(info.title)
                local k=info.choice
                local text,keys,more=option(raw,k.type,k.variable1,k.variable2)
                if text~=raw and text~='' and n>0 then
                    setbox(info.title,text,80)
                    n=#info.title.text
                end
                if rerank then
                    local also={more or ''}
                    for _,v in ipairs(info.keywords) do also[#also+1]=v.value end
                    rows[i+1]={title=text,keys=keys,also=table.concat(also,' ')}
                end
            end
            offset=offset+n+2
        end
        if rerank then
            sort_choices(c,rows,fold(G.trim(q)))
            filter={q=q,n=#list,top=list[0].orig_index,label=readbox(list[0].title),rank=list[0].ranking}
        elseif not russian then filter=nil end
        previews(c.adv_announcement,'dialogue')
    else filter=nil end
    local m=a.announcements
    if m.open then previews(m.adv_announcement,'journal') end
end
-- The native renderer gives translated keywords the width of the English
-- source. Repaint just the affected lines, retaining the native shortcuts.
local hint='Поиск  —  '
local attitudes={['Нейтральное отношение']='нейтральное',['Доброжелательное отношение']='доброжелательное',
    ['Неприязненное отношение']='неприязненное'}
local contextual={['Анимационная']='оживление',['Пустой']='опустошённость',['Изолированные']='чувство изоляции',
    ['Содержание']='удовлетворённость',['Свободный']='чувство свободы',['Нейтрально']='спокойствие'}
local function mood(s)
    local attitude,emotion=s:match('^К вам: (.-), (.+)$')
    if not emotion then return end
    local base=attitudes[attitude]
    local start=base and 'Отношение к вам — '..base or attitude
    return start..'. Настрой — '..(contextual[emotion] or G.lower(emotion))
end
-- DF clips the title *after* the person's name. Keep the spelling used by
-- the game and reconstruct only the epithet, from this option's own figure.
local function interlocutor(old,name,sex)
    if not name or not name.has_name or (name.nickname or '')~='' then return end
    local shown=old:match('^Разговор — (.+)%.%.%.$') or old:match('^Заговорить с (.+)%.%.%.$')
    if not shown or shown:find('[«»"]') then return end
    local person,stub=shown:match('^(.+) —(.*)$')
    if not person or #person>43 then return end
    local words={[0]=-1,[1]=-1}
    for k=2,6 do words[k]=name.words[k] end
    local title
    if words[5]>=0 then
        title=G.generated_name{has_name=true,words=words,parts_of_speech=name.parts_of_speech}
    elseif words[2]>=0 and words[3]<0 and words[4]<0 and words[6]<0 and (sex==0 or sex==1) then
        -- A personal epithet can consist of a single adjective ("the Safe").
        -- Use this figure's own form, never a guess from the surname.
        local root=G.name_roots[words[2]+1]
        local base=({[2]=7,[6]=11,[7]=11})[name.parts_of_speech[2]]
        local adj=root and base and root[base+(sex==0 and 1 or 0)]
        if adj and adj~='' then title=G.cap(adj) end
    end
    stub=G.trim(stub)
    if not title or #title>43 or G.lower(title:sub(1,#stub))~=G.lower(stub) then return end
    return person,title
end
local function conversation_list(c,w,h,text,paint)
    local x=math.floor(w/2)-21
    local list=c.select_option
    local start=c.select_scroll_position
    if start<0 or start>=#list then return end
    for y=h-8,math.max(7,h-53),-3 do
        if text(x-8,y,26)=='Выберите, с кем заговорить' then
            for row=y+3,h-8,3 do
                if start>=#list then break end
                local opt=list[start]
                start=start+1
                local old=text(x,row,45):gsub(' +$','')
                if old:find('%.%.%.$') and text(x-2,row,2):match('^[a-z] $')
                    and df.adventure_option_talk_new_conversationst:is_instance(opt) then
                    local obj=opt.unit_id>=0 and df.unit.find(opt.unit_id)
                        or opt.hfid>=0 and df.historical_figure.find(opt.hfid)
                    local first,second=interlocutor(old,obj and obj.name,obj and obj.sex)
                    if first and G.trim(text(x,row+1,44))=='' then
                        local pen=dfhack.screen.readTile(x,row,false)
                        paint(x,row,old,first)
                        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,row+1,second,false)
                    end
                end
            end
            return
        end
    end
end
local function dialogue_draw(c,w,h,text,paint)
    if w<110 or h<49 then return end
    if c.selecting_conversation then return conversation_list(c,w,h,text,paint) end
    local left=math.floor(w/2)-49
    for row=5,19 do
        if text(left,row,7)=='К вам: ' then
            local old=G.trim(text(left,row,96))
            local new=mood(old)
            if new and #new<=96 then paint(left,row,old,new) end
        end
    end
    if c.selecting_tact then return end
    local x=math.floor(w/2)-41
    local list=c.conv_choice_info
    local total=0
    for _,info in ipairs(list) do
        total=total+#info.title.text+2
        if total>=h then break end
    end
    local top=math.max(25,h-5-total)
    local y=top-c.choice_scroll_position
    local screen=dfhack.screen
    for _,info in ipairs(list) do
        if y>h-6 then break end
        local n=#info.title.text
        local row=y+n
        if row>=top-1 and row<=h-6 and text(x,row,#hint)==hint then
            local k=info.choice
            local _,keys=option(readbox(info.title),k.type,k.variable1,k.variable2)
            if keys then
                local old=G.trim(text(x+#hint,row,80-#hint))
                local pen=screen.readTile(x+#hint,row,false)
                local color=pen and pen.fg or 2
                if color==0 or old=='' then color=2 end
                local str=keys..string.rep(' ',math.max(0,#old-#keys))
                screen.paintString({fg=color,bold=true,bg=pen and pen.bg or 0},x+#hint,row,str,false)
            end
            if k.type==13 or k.type==77 or k.type==78 or k.type==79 or k.type==80 or k.type==170 or k.type==198 or k.type==210 then
                for j,v in ipairs(info.title.text) do
                    local line=y+j
                    if line>=top-1 and line<h-6 and #v.value>0 and #v.value<=80 then
                        paint(x,line,G.trim(text(x,line,80)),v.value)
                    end
                end
            end
        end
        y=row+2
    end
end
G.dialogue_draw=dialogue_draw
return {embedded_speech=embedded,dialogue=choice,topic=topic,announcement=report,previews=previews,
    preview_clear=function() memo={} filter=nil end,choice_option=option,
    dialogue_draw=dialogue_draw,interlocutor=interlocutor,choice_score=score,dialogue_mood=mood,service_request=service}
end
