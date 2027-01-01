-- Background, residence and faith on the Adventure character sheet.
return function(G)
local noun_gender={
    ['крепость']=2,['твердыня']=2,['яма']=2,['деревня']=2,['башня']=2,['пещера']=2,['гробница']=2,
    ['селение']=3,['поселение']=3,['убежище']=3,['логово']=3,['кладбище']=3,['подземелье']=3,
    ['город']=1,['городок']=1,['форт']=1,['лагерь']=1,['монастырь']=1,['замок']=1,['рынок']=1,['храм']=1,
    ['руины']=4,['земли']=4,['катакомбы']=4,['ямы']=4,['поля']=4,['пригорки']=4,
}
-- Site types can be translated before the surrounding text or arrive in
-- English. Never apply these names to a settlement's proper name.
local origin={human='человеческий',dwarven='дварфийский',elven='эльфийский',goblin='гоблинский'}
local site_types={fortress='крепость',town='городок',hamlet='селение',hillocks='пригорки',
    ['forest retreat']='лесное убежище',village='деревня',city='город',['mountain halls']='горный город'}
local function location(s)
    s=s:gsub('^an? ',''):gsub('^the ','')
    if site_types[s] then return site_types[s] end
    local adj,noun=s:match('^([^ ]+) (.+)$')
    if not adj then return s end
    adj,noun=origin[adj] or adj,site_types[noun] or noun
    local g=noun_gender[noun] or noun_gender[noun:match('[^ ]+$')] or G.gender[noun]
    if not g then return s end
    return G.agree(adj,g)..' '..noun
end
-- A background and an assumed identity use the same profession IDs.
-- TRADER is a trade, not the appointed broker of a settlement.
local careers={
    TRADER='торговец',MERCHANT='купец',ANIMAL_CARETAKER='смотритель животных',
    BOWYER='лучный мастер',STONECRAFTER='резчик по камню',PAPERMAKER='бумажный мастер',
    SUTURER='специалист по наложению швов',CLERK='писарь',GELDER='кастратор скота',
    SIEGE_OPERATOR='оператор осадных орудий',
    STONEWORKER='мастер по камню',STONE_CARVER='камнерез',STONECUTTER='камнетёс',
    RANGER='егерь',BONE_CARVER='косторез',BONE_SETTER='костоправ',
    WAX_WORKER='восколей',POTASH_MAKER='варщик поташа',LYE_MAKER='варщик щёлока',
    SHEARER='стригальщик',PRESSER='прессовщик',PUMP_OPERATOR='оператор насосов',
    CHEESE_MAKER='сыровар',
}
local old_jobs={
    ['изготовитель луков']='BOWYER',['камнерез']='STONECRAFTER',['ветеринар']='ANIMAL_CARETAKER',
    ['зашиватель ран']='SUTURER',['бумажник']='PAPERMAKER',['клерк']='CLERK',['кастратор']='GELDER',
    ['артиллерист']='SIEGE_OPERATOR',['осадный расчётчик']='SIEGE_OPERATOR',
    ['холостильщик']='GELDER',['давильщик']='PRESSER',['насосчик']='PUMP_OPERATOR',
}
local female_jobs={
    ['смотритель животных']='смотрительница животных',['ткач']='ткачиха',
    ['переплётчик']='переплётчица',['ремесленник']='ремесленница',
    ['резчик по дереву']='резчица по дереву',['резчик по камню']='резчица по камню',
    ['чистильщик рыбы']='чистильщица рыбы',['прессовщик']='прессовщица',
    ['огранщик']='огранщица',['чеканщик']='чеканщица',
}
local male_jobs={}
for m,f in pairs(G.feminine_job or {}) do male_jobs[f]=m end
for m,f in pairs(female_jobs) do male_jobs[f]=m end
local function profession(code,raw,sex)
    local role=careers[code] or raw
    if sex==0 then return (G.feminine_job and G.feminine_job[role]) or female_jobs[role] or role end
    if sex==1 then return male_jobs[role] or role end
    return role
end
G.adventure_profession=profession
-- Titles shown after the journey starts can be offices or custom titles.
-- Translate a legacy job only when the actual profession matches it.
function G.adventure_title(code,raw,sex)
    if code and code:lower():gsub('_',' ')==raw and G.d.profession then
        return profession(code,G.d.profession[raw] or raw,sex)
    end
    return profession(old_jobs[raw]==code and code or nil,raw,sex)
end
local function job_name(raw,sex,code)
    raw=raw:gsub(' of the great ',' на службе у правителя по имени ')
    local role,service=raw:match('^(.-)( на службе у правителя по имени .+)$')
    local v=G.lower(role or raw)
    if v:find('[a-z]') then
        local id=v:upper():gsub(' ','_')
        code=code or (careers[id] and id)
        if G.d.profession then v=G.d.profession[v] or v end
    end
    if v=='fortress guard' then v='стражник крепости'
    elseif v=='hearthperson' then v='доверенное лицо'
    elseif v=='торговый посредник' and not service then v='торговец' end
    return profession(code or old_jobs[v],v,sex)..(service or '')
end
-- Key by the canonical noun from the existing 130-sphere dictionary.
-- The same word can be an unrelated adjective in other parts of the game.
local sphere_genitive={
    ['угасание дня']='угасания дня',['рыбы']='рыб',['рыболовство']='рыболовства',['дар убеждения']='дара убеждения',['песни']='песен',
    ['земледелие']='земледелия',['животные']='животных',['искусство']='искусства',
    ['равновесие']='равновесия',['красота']='красоты',['рождение']='рождения',['порча']='порчи',
    ['границы']='границ',['пещеры']='пещер',['хаос']='хаоса',['милосердие']='милосердия',
    ['дети']='детей',['побережья']='побережий',['утешение']='утешения',['отвага']='отваги',
    ['ремёсла']='ремёсел',['творение']='творения',['танец']='танца',['тьма']='тьмы',
    ['рассвет']='рассвета',['день']='дня',['смерть']='смерти',['уродство']='уродства',
    ['порок']='порока',['дисциплина']='дисциплины',['болезни']='болезней',['сны']='снов',
    ['вечерние сумерки']='вечерних сумерек',['долг']='долга',['земля']='земли',['семья']='семьи',
    ['слава']='славы',['судьба']='судьбы',['плодородие']='плодородия',['празднества']='празднеств',
    ['огонь']='огня',['рыба']='рыб',['рыбалка']='рыбалки',['еда']='еды',['прощение']='прощения',
    ['крепости']='крепостей',['свобода']='свободы',['азартные игры']='азартных игр',['игры']='игр',
    ['щедрость']='щедрости',['счастье']='счастья',['исцеление']='исцеления',
    ['гостеприимство']='гостеприимства',['охота']='охоты',['вдохновение']='вдохновения',
    ['ревность']='ревности',['драгоценности']='драгоценностей',['справедливость']='справедливости',
    ['труд']='труда',['озёра']='озёр',['законы']='законов',['ложь']='лжи',['свет']='света',
    ['молния']='молнии',['долголетие']='долголетия',['любовь']='любви',['верность']='верности',
    ['удача']='удачи',['похоть']='похоти',['брак']='брака',['милость']='милости',
    ['металлы']='металлов',['минералы']='минералов',['страдание']='страданий',['туман']='тумана',
    ['луна']='луны',['горы']='гор',['грязь']='грязи',['убийство']='убийства',['музыка']='музыки',
    ['природа']='природы',['ночь']='ночи',['кошмары']='кошмаров',['клятвы']='клятв',
    ['океаны']='океанов',['порядок']='порядка',['живопись']='живописи',['мир']='мира',
    ['убеждение']='убеждения',['растения']='растений',['поэзия']='поэзии',
    ['беременность']='беременности',['дождь']='дождя',['радуги']='радуг',
    ['возрождение']='возрождения',['веселье']='веселья',['месть']='мести',['реки']='рек',
    ['власть']='власти',['слухи']='слухов',['жертвоприношение']='жертвоприношений',['соль']='соли',
    ['учёность']='учёности',['времена года']='времён года',['тишина']='тишины',['небо']='неба',
    ['песня']='песен',['речь']='речи',['звёзды']='звёзд',['бури']='бурь',['сила']='силы',
    ['самоубийство']='самоубийства',['солнце']='солнца',['воровство']='воровства',
    ['рабство']='рабства',['гром']='грома',['пытки']='пыток',['торговля']='торговли',
    ['путники']='путников',['предательство']='предательства',['деревья']='деревьев',
    ['обман']='обмана',['истина']='истины',['сумерки']='сумерек',['доблесть']='доблести',
    ['победа']='победы',['вулканы']='вулканов',['война']='войны',['вода']='воды',
    ['богатство']='богатства',['погода']='погоды',['ветер']='ветра',['мудрость']='мудрости',
    ['письменность']='письменности',['молодость']='молодости',
}
local function domains(s)
    local nouns=G.spheres(s,false)
    local list=G.words(nouns:gsub(' и ',', '),', ')
    for i,nom in ipairs(list) do
        local gen=sphere_genitive[G.lower(nom)]
        if not gen then return nil,nouns end
        list[i]=gen
    end
    return G.list(list),nouns
end
local sect={
    ['сомневающийся']='Вы сомневаетесь в своей вере.',
    ['обыкновенный']='Вы лишь изредка чтите это божество.',
    ['']='Вы чтите своё божество.',
    ['верный']='Вы верно служите своему божеству.',
    ['горячий']='Ваша вера непоколебима.',
    ['ревностный']='Вы ревностно служите своему божеству.',
}
local nature_faith={
    ['сомневающийся']='Вы сомневаетесь в своей вере.',
    ['обыкновенный']='Вы редко обращаетесь к этой силе.',
    ['']='Вы чтите эту силу.',
    ['верный']='Вы преданы этой силе.',
    ['горячий']='Ваша вера непоколебима.',
    ['ревностный']='Вы ревностно служите этой силе.',
}
local divinity={['бог']='бог',['богиня']='богиня',['божество']='божество',
    god='бог',goddess='богиня',deity='божество'}
local function legend(s)
    local name,form,things=s:match('^(.-), the (.-) of (.+)$')
    if not name then name,form,things=s:match('^(.-), (.-) of (.+)$') end
    if not name then return s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ') end
    local noun=form:match('[^ ]+$')
    local desc=form:sub(1,-#noun-2)
    if divinity[noun] then noun,desc=divinity[noun],origin[desc] or desc else noun,desc=form,'' end
    local guise=''
    if desc~='' then
        if G.cases[desc] then
            guise=' в облике '..G.inflect(desc,2)
        elseif desc:match('ий$') or desc:match('ый$') or desc:match('ой$') then
            local gender=noun=='божество' and 3 or (noun=='богиня' and 2 or 1)
            noun=G.agree(desc,gender)..' '..noun
        else
            guise='. Облик — '..desc
        end
    end
    local gen,spheres=domains(things)
    if gen and gen~='' then return name..', '..noun..' '..gen..guise..'.' end
    local line=name..', '..noun..guise..'.'
    if spheres~='' then line=line..' Сферы влияния — '..spheres..'.' end
    return line
end
local function faith(text)
    text=text:gsub('worshipper of ','поклонник ')
        :gsub(', and you belong to ',', и принадлежите к ')
        :gsub(', the force',', силы'):gsub(' which permeates ',', которая пронизывает ')
    local strength,who=text:match('^(.-)поклонник (.+)$')
    if not who then return legend(text) end
    strength=G.trim(strength:gsub('^—',''))
    local old={casual='обыкновенный',dubious='сомневающийся',faithful='верный',
        ardent='горячий',['n ardent']='горячий'}
    strength=old[strength] or strength
    local name,land=who:match('^(.-), силы, которая пронизывает (.-)%.?$')
    if name then
        local res=name..' — сила, пронизывающая '..land..'.'
        if strength=='горячий' or strength=='сомневающийся' then
            res='Вы почитаете силу по имени '..name..'. Она пронизывает '..land..'.'
        end
        return res..(nature_faith[strength] and ' '..nature_faith[strength] or '')
    end
    local patron,group=who:match('^(.-), и принадлежите к (.-)%.?$')
    local res=legend(patron or who)
    if not res:match('[%.%!%?]$') then res=res..'.' end
    if group then res=res..' Ваша община — «'..group..'».' end
    return 'Ваше божество — '..res..(sect[strength] and ' '..sect[strength] or '')
end
local function background(text,sex)
    local s=G.clean(text)
    local story,belief=s:match('^(.-) *Ваша вера (.+)$')
    if not story then
        story,belief=s:match('^(.-[%.!]) You are an? ([^%.]-worshipper of .+)$')
        if not story then story,belief=s:match('^(.-[%.!]) You are an? ([^%.]-поклонник .+)$') end
    end
    s=story or s
    s=s:gsub('^You are a wanderer of the wilderness%.','Вы странствуете по диким землям.')
       :gsub('^Вы странник из глуши%.','Вы странствуете по диким землям.')
    s=s:gsub('Вы только что вступили в должность%. Вы — ','С недавних пор вы — ')
    s=s:gsub('^Your wanderings have led you to ','Странствия привели вас в ')
    s=s:gsub('^You are a newly%-minted ','С недавних пор вы — ')
    -- In the Wanderer path the newcomer may have had to prove
    -- themselves before taking up the profession recorded in the box.
    s=s:gsub('^Вы emerged from the wilds ','You emerged from the wilds ')
    local settled='Вы пришли из диких земель. Теперь вы — '
    local trusted='Вы пришли из диких земель и заслужили уважение местных жителей. Теперь вы — '
    s=s:gsub('^You emerged from the wilds and came to be an? ',settled)
       :gsub('^Вы вышли из глуши, чтобы стать ',settled)
       :gsub('^You emerged from the wilds and managed to prove yourself to the locals%. Now you are finally an? ',trusted)
       :gsub('^Вы вышли из глуши и сумели проявить себя положительно перед местными%. Наконец, вы стали ',trusted)
    s=s:gsub('^You are an? ','Вы — '):gsub('^Вы are an? ','Вы — ')
    -- Older mixed biographies put the site name after the entire clause
    -- about staying near home. Leave any following faith paragraph intact.
    s=s:gsub('^Вы — ([^%.]+)%. Ваш дом — ([^%.]+), и никогда не бывали вдалеке от дома ([^%.]+)%.',
        function(job,kind,name)
            return 'Вы — '..job_name(job,sex)..'. Ваш дом — '..location(kind)..' '..name..
                '. Вы ещё не бывали далеко от родных мест.'
        end)
    for _,lead in ipairs({'Теперь вы — ','С недавних пор вы — ','Вы — '}) do
        s=s:gsub(lead..'([^%.]-) in ',function(job) return lead..job_name(job,sex)..' in ' end)
        s=s:gsub(lead..'([^%.]-)%. Ваш дом — ',function(job) return lead..job_name(job,sex)..'. Ваш дом — ' end)
    end
    s=s:gsub(', and you have never strayed far from home%.','. Вы ещё не бывали далеко от родных мест.')
    -- Split off the final clause before location() resolves the gender
    -- of "крепость" or "селение". Only the type belongs before the name.
    s=s:gsub(', и никогда не бывали вдалеке от дома%.','. Вы ещё не бывали далеко от родных мест.')
    s=s:gsub(', и вы никогда не уходили далеко от дома%.','. Вы ещё не бывали далеко от родных мест.')
    s=s:gsub('^Ваши странствия привели вас к ','Странствия привели вас в ')
    s=s:gsub('^Странствия привели вас в an unknown place%.','Странствия привели вас в незнакомое место.')
    s=s:gsub('Странствия привели вас в (.-), an? ([^%.]+)%.',function(name,kind)
        return 'Странствия привели вас в '..G.inflect(location(kind),4)..' '..name..'.'
    end)
    s=s:gsub(' in (.-), an? ([^%.]+)%.',function(name,kind)
        return '. Ваш дом — '..location(kind)..' '..name..'.'
    end)
    s=s:gsub('С недавних пор вы — стражник крепости на службе у правителя по имени (.-)%.','С недавних пор вы служите в крепостной страже. Ваш правитель — %1.')
    s=s:gsub('С недавних пор вы — доверенное лицо на службе у правителя по имени (.-)%.','Вы недавно стали доверенным лицом правителя по имени %1.')
    s=s:gsub('Теперь вы — стражник крепости на службе у правителя по имени (.-)%.','Теперь вы служите в крепостной страже. Ваш правитель — %1.')
    s=s:gsub('Теперь вы — доверенное лицо на службе у правителя по имени (.-)%.','Теперь вы — доверенное лицо правителя по имени %1.')
    local outsider=sex==0 and 'Вы здесь чужая.' or sex==1 and 'Вы здесь чужак.' or 'Вы здесь не из местных.'
    s=s:gsub('Судьба зовет!','Судьба зовёт!'):gsub('Destiny is calling!','Судьба зовёт!')
       :gsub('%. You are a stranger here%.','. '..outsider):gsub('%. Вы здесь чужак%.','. '..outsider)
       :gsub('%. Вы здесь чужая%.','. '..outsider):gsub('%. Вы здесь не из местных%.','. '..outsider)
    s=s:gsub(' in the ',' в '):gsub(' in ',' в '):gsub(', an? ([^%.]+)%.',function(kind) return ', '..location(kind)..'.' end)
    s=s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ')
    if belief then s=s..' '..faith(belief) end
    return G.clean(s)
end
local function site(s)
    return G.cap(location(s))
end
-- Older tooltips used a headcount followed by "и контролируется", even
-- when the site was empty. Split the owner off before reading the count.
local population={
    ['пара сотен']='пара сотен',['несколько сотен']='несколько сотен',['тысяча']='около 1000',
    ['пара тысяч']='пара тысяч',['пара десятков']='до нескольких десятков',
    ['несколько десятков']='несколько десятков',['примерно сто']='около 100',
    ['больше сотни']='гораздо больше 100',['несколько']='несколько',['тысячи']='тысячи',
    ['A few hundred']='пара сотен',['Several hundred']='несколько сотен',['A thousand']='около 1000',
    ['A few thousand']='пара тысяч',['A few dozen or less']='до нескольких десятков',
    ['Some dozens']='несколько десятков',['Roughly a hundred']='около 100',
    ['Well over a hundred']='гораздо больше 100',Few='несколько',Thousands='тысячи',
}
local function residents(tail)
    local people,owner=tail:match('^(.-)%. Власть — (.-)%.$')
    if not people then people,owner=tail:match('^(.-) и контролируется (.-)%.$') end
    if not people then people,owner=tail:match('^(.-) and it is controlled by (.-)%.$') end
    people=people or tail:gsub('%.$','')
    local count=people:match('^Здесь жив[еёу]т (.-) человек$') or people:match('^(.+) live there$')
    if count and population[count] then
        people=G.cap(population[count])..' жителей'
    elseif people=='Nobody lives there' or people:match('^Никто здесь не жив[её]т$') then
        people='Здесь никто не живёт'
    end
    return people..'.'..(owner and ' Власть — '..owner..'.' or '')
end
local function description(s)
    s=G.clean(s)
    s=s:gsub(' is the force',' - это сила'):gsub(' which permeates ',', которая пронизывает ')
       :gsub(' is a religion',' - это религия'):gsub(' whose adherents worship ',', чьи последователи поклоняются ')
    local force,land=s:match('^(.-) %- это сила, которая пронизывает (.-)%.?$')
    if force then return force..' — сила, пронизывающая '..land..'.' end
    local sectname,patron=s:match('^(.-) %- это религия, чьи последователи поклоняются (.+)$')
    if sectname then
        local main,place=patron:match('^(.-)%. They worship at (.-)%.?$')
        if not main then main,place=patron:match('^(.-)%. Они поклоняются в (.-)%.?$') end
        -- A ruined temple is named in a separate sentence (X7888/X7882).
        -- Keep it out of the god's spheres and out of current worship sites.
        local ruin
        if not main then
            local deity,temple=patron:match('^(.-)%. Их храм (.+)$')
            if not deity then deity,temple=patron:match('^(.-)%. Their temple (.+)$') end
            if temple then
                ruin=temple:match('^(.-) разрушен%.?$') or temple:match('^(.-) is ruined%.?$')
                if ruin then main=deity end
            end
        end
        local line='«'..sectname..'». Божество — '..legend(main or patron)
        if not line:match('[%.%!%?]$') then line=line..'.' end
        if place then line=line..' Место поклонения — '..place..'.' end
        if ruin then line=line..' Храм «'..ruin..'» разрушен.' end
        return line
    end
    local name,kind,tail=s:match('^(.-) is an? ([^%.]+)%. (.+)$')
    if name then
        return name..' — '..location(kind)..'. '..residents(tail)
    end
    local who,form,spheres=s:match('^(.-) is the (.-) of (.+)$')
    if who then
        local res=legend(who..', the '..form..' of '..spheres)
        if not who:find(' — ',1,true) then res=res:gsub('^([^,]+), ','%1 — ',1) end
        return res
    end
    return site(s)
end
local function tooltip(a,h,text,paint)
    local box=a.background_desc.text
    if #box==0 or #box>h-31 then return end
    local y=h-6-#box
    local title=G.trim(box[0].value)
    -- The animal-name pass may downcase one word inside a site name
    -- (e.g. Волнистый Леопард). Keep the original proper name from the box.
    if title=='' or G.lower(text(55,y,#title))~=G.lower(title) then return end
    local content={}
    for i,line in ipairs(box) do content[#content+1]=line.value end
    local raw=G.clean(table.concat(content,' '))
    local result=description(raw)
    if not result or raw==result then return end
    local lines=G.wrap(result,26)
    if #lines>#box then return end
    for i=0,#box-1 do
        local old=text(55,y+i,26):gsub(' +$','')
        paint(55,y+i,old,lines[i+1] or ' ')
    end
end
-- English number words and Russian fragments are split across separate
-- lines in the game. Use the site count, never the number of viable homes.
local function territory(raw)
    local name,race,amount,pop=raw:match('^(.-) поселились в указанных выше местах%. Это (.-) цивилизация населяют (.-) местоs? with an? (.-)%.$')
    if not name then return end
    local n=tonumber(G.d.num[G.lower(amount)] or amount)
    if not n then return end
    local digit=n%10
    if n%100>=11 and n%100<=14 then digit=0 end
    local few=digit>=2 and digit<=4
    local locations=digit==1 and 'поселение' or few and 'поселения' or 'поселений'
    local verb=few and 'отмечены' or 'отмечено'
    local header=G.cap(G.agree(origin[race] or race,2))..' цивилизация «'..name..'»'
    local tiny=pop=='небольшое население' or pop=='совсем мало жителей' or pop=='tiny population'
    local estimate=tiny and 'Жителей совсем мало.' or 'Население — '..pop..'.'
    return {header,'На карте '..verb..' '..n..' '..locations..'.',estimate}
end
local function territory_help(w,h,text,paint)
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) or s.mode~=4 then return end
    local box=s.civ_desc.text
    -- A new civilization page can inherit an id with no description.
    -- DF then skips the first hover over that id. Invalidate only an
    -- empty tooltip for a listed civilization, never the selection.
    if #box==0 and s.civ_desc_id>=0 then
        for _,id in ipairs(s.valid_civ_id) do
            if id==s.civ_desc_id then s.civ_desc_id=-1 break end
        end
    end
    if #box<3 or #box>h-15 then return end
    local first=h-7-#box
    local lead=G.trim(box[0].value)
    if lead=='' or G.lower(text(55,first,#lead))~=G.lower(lead) then return end
    local parts={}
    for _,v in ipairs(box) do parts[#parts+1]=v.value end
    local lines=territory(G.clean(table.concat(parts,' ')))
    if not lines then return end
    local width=math.min(65,w-57)
    if #lines[1]>width then
        local wrapped=G.wrap(lines[1],width)
        if #wrapped+2>#box then return end
        local sites,pop=lines[2],lines[3]
        lines=wrapped
        lines[#lines+1]=sites
        lines[#lines+1]=pop
    end
    if #lines<#box then table.insert(lines,#lines-1,' ') end
    for i=0,#box-1 do
        local old=text(55,first+i,width):gsub(' +$','')
        local value=lines[i+1] or ' '
        if old~='' or value~=' ' then paint(55,first+i,old,value,55,i==0 and first or first+#box-1) end
    end
end
-- The wilderness menu uses raw race ids for the rows. The selected
-- race and the one under the mouse can be different.
local function wild_forms(r)
    if r.creature_id=='ELK_MAN' then return 'человек-вапити','человека-вапити' end
    local name=r.name[0]
    return name,G.inflect(name,4)
end
local function wild_help(s,h,raws,text,paint)
    local box=s.race_desc.text
    local id=s.race_desc_index
    if id<0 or id>=#raws or #box==0 or #box>h-15 then return end
    local r=raws[id]
    local first=h-7-#box
    local header={}
    for i,line in ipairs(box) do
        local old=G.trim(line.value)
        if old=='' then break end
        if text(55,first+i,#old)~=old then return end
        header[#header+1]=old
    end
    local title=table.concat(header,' ')
    local label
    if title:find(' могут начать в указанных выше местах%.$') then
        local _,choice=wild_forms(r)
        label='Здесь можно начать игру за '..choice..'.'
    elseif r.creature_id=='ELK_MAN' and title:find(' живут в указанных выше местах%.$') then
        label='В отмеченных местах живут люди-вапити.'
    else return end
    if #label<=69 then
        for i,old in ipairs(header) do
            paint(55,first+i-1,old,i==1 and label or ' ')
        end
    end
    if r.creature_id~='ELK_MAN' then return end
    for i=1,#box-1 do
        local old=G.trim(box[i].value)
        if old=='Человек с головой лося.' and text(55,first+i,#old)==old then
            paint(55,first+i,old,'Человек с головой оленя вапити.')
        end
    end
end
-- Animal people can also be citizens. The first menu (valid_race) and
-- the wilderness list (valid_subrace) therefore need the same cases.
local function race_choices(s,h,text,paint)
    local races,index,scroll=s.valid_race,s.selected_race,s.scroll_position_race
    if s.mode==2 then
        races,index,scroll=s.valid_subrace,s.selected_subrace,s.scroll_position_subrace
    end
    local raws=df.global.world.raws.creatures.all
    if index>=0 and index<#races then
        local id=races[index]
        -- DF starts the button in column 1 or 2 depending on the path.
        local x=text(1,h-3,1)==' ' and 2 or 1
        local button=text(x,h-3,50):gsub(' +$','')
        local selected=button:match('^Выбрать (.+)$') or button:match('^Select (.+)$')
        if id>=0 and id<#raws then
            local r=raws[id]
            if selected and G.uncap(selected)==r.name[0] then
                local _,acc=wild_forms(r)
                if #acc<=42 then paint(x,h-3,button,'Выбрать '..acc) end
            end
        elseif selected then
            local option=G.lower(selected)
            if option=='конкретное существо' or option=='specific person' or
                    option=='существующий персонаж' or option=='существующего персонажа' then
                paint(x,h-3,button,'Выбрать существующего персонажа')
            end
        end
    end
    for y=13,h-6,3 do
        local i=scroll+(y-13)//3
        if i>=#races then break end
        local k=races[i]
        if k>=0 and k<#raws and raws[k].creature_id=='ELK_MAN' then
            local old=text(10,y,42):gsub(' +$','')
            if old=='Человек-лось' then paint(10,y,old,'Человек-вапити') end
        elseif k<0 then
            local label=text(10,y,42):gsub(' +$','')
            if label=='Конкретное существо' or label=='Specific person' then
                paint(10,y,label,'Существующий персонаж')
            end
        end
    end
    wild_help(s,h,raws,text,paint)
end
local function civilization(w,h,text,paint)
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) then return end
    if (s.mode==1 or s.mode==2) and w>=125 then return race_choices(s,h,text,paint) end
    local head=text(1,11,45):gsub(' +$','')
    local race,path=head:match('^([^,]+), (.+)$')
    if race=='Человек-лось' and s.chosen_race>=0 then
        local raws=df.global.world.raws.creatures.all
        if s.chosen_race<#raws and raws[s.chosen_race].creature_id=='ELK_MAN' then race='Человек-вапити' end
    end
    if race and (path=='Герой' or path=='Избранник' or path=='Странник') then
        paint(1,11,head,race..' — '..G.lower(path))
    end
    local button=text(2,h-3,50):gsub(' +$','')
    local choice=button:match('^Выбрать (.+)$') or button:match('^Select (.+)$')
    choice=choice and G.lower(choice)
    if choice=='изгой' or choice=='чужак' or choice=='outsider' then
        paint(2,h-3,button,'Стать чужаком')
    end
    if not race then return end
    territory_help(w,h,text,paint)
    for y=15,h-5,3 do
        local old=text(3,y,47):gsub(' +$','')
        if old=='Изгой' or old=='Outsider' or old=='чужак' then paint(3,y,old,'Чужак') end
        local civ,alias=old:match('^Из (.-), (.+)$')
        if civ then
            local label=civ..' — «'..alias..'»'
            if #label<=47 then paint(3,y,old,label) end
        end
    end
end
local strength_labels={[1]='шаткая',[18]='слабая',[50]='умеренная',[82]='крепкая',[100]='непоколебимая'}
-- Some proper names look like common item names to the per-tile
-- translator. Restore case only when the text matches a recorded name.
-- A home need not be selected or hovered to appear in the visible list.
local function restore_names(a,h,text,paint)
    local parts={}
    for i,line in ipairs(a.background_text.text) do
        if i>6 then break end
        local expected=G.trim(line.value)
        parts[#parts+1]=expected
        if #expected>0 and #expected<=52 then
            local now=text(0,16+i,#expected)
            if now~=expected and G.lower(now)==G.lower(expected) then paint(0,16+i,now,expected) end
        end
    end
    if a.active_column==1 then return end
    for _,line in ipairs(a.background_desc.text) do parts[#parts+1]=line.value end
    local source=G.clean(table.concat(parts,' '))
    local lower=G.lower(source)
    for y=26,h-(a.active_column==2 and 8 or 7),3 do
        local old=text(2,y,49):gsub(' +$','')
        if #old>2 and old~='Нет' then
            local key=G.lower(old)
            local expected
            if a.active_column==0 and G.generated_name and G.name_roots then
                local index=a.scroll_st+(y-26)//3
                local home=index>=0 and index<#a.goodsite and a.goodsite[index]
                local name=home and G.generated_name(home.name)
                if name and G.lower(name)==key then expected=name end
            end
            if not expected then
                local start=lower:find(key,1,true)
                if start then expected=source:sub(start,start+#old-1) end
            end
            if expected then paint(2,y,old,expected) end
        end
    end
end
local function worship(a,h,text,paint)
    -- One list can contain nature forces, gods and religious communities.
    -- The first visible row changes on scroll. Only option -1 declines all.
    local options=a.religious_practice_option
    for y=26,h-11,3 do
        local i=a.scroll_rp+(y-26)//3
        if i>=#options then break end
        if i>=0 and options[i]==-1 then
            local old=text(2,y,49):gsub(' +$','')
            if old=='Нет' or old=='None' or old=='Без божества' then paint(2,y,old,'Не поклоняться') end
        end
    end
    local y=h-7
    local up,down=G.trim(text(2,y,8)),G.trim(text(16,y,8))
    if (up~='Верить' and up~='Believe') or (down~='Сомнение' and down~='Doubt') then return end
    paint(2,y,up,'Усилить')
    paint(16,y,down,'Ослабить')
    local degree=strength_labels[a.worship_strength]
    if degree and text(30,y,21):match('^ +$') then paint(30,y,'','Вера — '..degree,2,23) end
end
-- The home list is drawn separately from the biographical paragraph.
-- Only touch the indented site types, never the place names above them.
local function homes(w,h,text,paint)
    if w<100 or h<36 then return end
    if text(1,9,18)=='Создайте персонажа' then return civilization(w,h,text,paint) end
    if text(2,23,3)~='Дом' then return end
    local occupation=text(10,23,11):gsub(' +$','')
    if occupation~='Род занятий' and occupation~='Занятия' and occupation~='Occupation' then return end
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) then return end
    local index=s.active_sheet_index
    if index<0 or index>=#s.csheet then return end
    local a=s.csheet[index]
    if a.sub_mode~=9 then return end
    restore_names(a,h,text,paint)
    tooltip(a,h,text,paint)
    if a.active_column==2 then return worship(a,h,text,paint) end
    if a.active_column==1 then
        local raws=df.global.world.raws.creatures.all
        local race=a.race>=0 and a.race<#raws and raws[a.race]
        local sex=race and a.caste>=0 and a.caste<#race.caste and race.caste[a.caste].sex
        for y=26,h-7,3 do
            local i=a.scroll_bo+(y-26)//3
            if i>=#a.background_option_unit then break end
            local old=text(2,y,46):gsub(' +$','')
            if old~='' and i>=0 then
                local label=G.cap(job_name(old,sex,df.profession[a.background_option_unit[i]]))
                if #label<=46 then paint(2,y,old,label) end
            end
        end
        return
    end
    for y=27,h-5,3 do
        local old=text(4,y,46):gsub(' +$','')
        if old=='' then break end
        local adj,noun=old:match('^([^ ]+ий) (.+)$')
        if adj and (noun_gender[noun] or noun_gender[noun:match('[^ ]+$')]) then
            local label=site(old)
            if label~=old and #label<=46 then paint(4,y,old,label) end
        end
    end
end
return {background_text=background,background_desc=description,legend=legend,site=site,faith=faith,home_list=homes}
end

