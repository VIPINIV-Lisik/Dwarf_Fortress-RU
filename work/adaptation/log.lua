-- Presentation strings in the adventurer's log. Only the cached display fields are used.
return function(G)
local months={}
local f=assert(io.open('df-ru/dates.txt','rb'))
for l in f:lines() do
    local en,ru=l:match('^M\t([^\t]+)\t([^\r\n]+)')
    if en then months[en]=ru end
end
f:close()
local function date(d,m,y)
    return d..' '..(months[m] or m)..' '..y..'-го года'
end
local known={
    ['This is common knowledge where you are from.']='В родных краях об этом знают все.',
    ['Это общее знание, откуда вы.']='В родных краях об этом знают все.',
    ['Вы знакомы с his рождения.']='Вы знаете его с рождения.',
    ['Вы знакомы с her рождения.']='Вы знаете её с рождения.',
    ['Вы знакомы с its рождения.']='Вы знакомы с самого рождения.',
    ['You have known this person since his birth.']='Вы знаете его с рождения.',
    ['You have known this person since her birth.']='Вы знаете её с рождения.',
    ['You have known this person since its birth.']='Вы знакомы с самого рождения.',
    ['You have known this person your entire life.']='Вы знакомы всю жизнь.',
    ["You've known this person your entire life."]='Вы знакомы всю жизнь.',
    ['You have known each other your entire lives.']='Вы всю жизнь знаете друг друга.',
    ['You have heard this name suggested as a potential guide to faraway places.']='Это имя вам называли, когда речь шла о проводнике в дальние края.',
    ['This is your lover.']='Это ваш любимый человек.',
    ['This is your former spouse.']='В прошлом вас связывал брак.',
    ['This is your deceased spouse.']='Вы были в браке, пока вас не разлучила смерть.',
    ['You worship this figure.']='Вы почитаете это божество.',
    ['You have recently encountered one of these creatures.']='Недавно вам встречалось такое существо.',
    ['You have encountered these creatures in the past but not recently.']='Когда-то вы встречали таких существ.',
    ['You have not encountered one of these creatures.']='Вам ещё не встречались такие существа.',
    ['Reputation:']='Репутация',['Mountain']='Горы',['Mountains']='Горы',
    ['Glacier']='Ледник',['Tundra']='Тундра',['Taiga']='Тайга',
    ['Badlands']='Бесплодные земли',['Rocky Wasteland']='Каменистая пустошь',
    ['Tropical Ocean']='Тропический океан',['Temperate Ocean']='Умеренный океан',
    ['Arctic Ocean']='Полярный океан',
    ['Dark Ямы']='Тёмные ямы',['Dark ямы']='Тёмные ямы',['Dark Pits']='Тёмные ямы',
    ['Dark Крепость']='Тёмная крепость',['Dark Fortress']='Тёмная крепость',
    ['Mysterious Логово']='Таинственное логово',['Таинственное Логово']='Таинственное логово',
    ['Возможный товарищ']='Возможный соратник',['Site Government']='Власти поселения',['Site government']='Власти поселения',
    ['Civilization']='Цивилизация',['Local Government']='Местная власть',
    ['Secret society']='Тайное общество',['Military order']='Военный орден',
    ['Monastic order']='Монашеский орден',['Religious order']='Религиозный орден',
    ['Religion']='Религия',['Guild']='Гильдия',['Temple']='Храм',['Bandit group']='Шайка разбойников',
    ['Temperate Grassland']='Луга умеренного пояса',['Temperate Savanna']='Саванна умеренного пояса',
    ['Temperate Shrubland']='Кустарники умеренного пояса',['Tropical Grassland']='Тропические луга',
    ['Tropical Savanna']='Тропическая саванна',['Tropical Shrubland']='Тропические кустарники',
}
-- Old logs can still contain both gender alternatives in one caption.
-- Old saves can contain the previous Russian sentence. Resolve it and
-- the English original through the same caption as the current UI.
local aliases={}
for key,old in pairs(known) do
    local current=G.caption(key)
    if current then
        for _,label in ipairs(G.labels(key,{old})) do aliases[label]=current end
    end
end
for label,current in pairs(aliases) do known[label]=current end
known['You have known this person your entire life.']=known["You've known this person your entire life."]
known['Это ваш любовник/любовница.']=known['This is your lover.']
known['Это ваш бывший супруг/супруга.']=known['This is your former spouse.']
known['Это ваш умерший супруг/супруга.']=known['This is your deceased spouse.']
-- Old journal entries keep the original wording, even if the native
-- prefix has since changed. Do not treat the reminder to report as
-- evidence that a report was already made.
for _,row in ipairs({
    {'You have been ordered to clear the forces from this site.',
        'Вам дан приказ очистить это место от врагов.','Вам поручено выбить отсюда войска противника.'},
    {'You have been ordered to cause trouble for these forces.',
        'Вам дан приказ доставить неприятности этим войскам.','Вам поручено досаждать этим войскам.'},
    {'You have been ordered to kill this creature.',
        'Вам дан приказ убить это существо.','Вам поручено убить это существо.'},
    {'You should report the task as complete.',
        'Нужно доложить о завершении задания.','Доложите о выполнении задания.'},
}) do known[row[1]],known[row[2]]=row[3],row[3] end
known['You have been ordered to slay this creature.']=known['You have been ordered to kill this creature.']
known['You have been ordered to drive these forces out.']='Вам поручено изгнать эти войска.'
local function rank(role,group)
    group=group:gsub('^the ','')
    local boss=group:match('^(.+) и ваш командир$') or group:match('^(.+) and your commander$')
        or group:match('^(.+) and your military commander$')
    local subordinate=group:match('^(.+) и ваш военный подчин[её]нный$') or group:match('^(.+) and your military subordinate$')
        or group:match('^(.+) и служит под вашим началом$')
    local relation=boss and 'Ваш командир. ' or subordinate and 'Служит под вашим началом. ' or ''
    group=boss or subordinate or group
    if role=='один из' or role=='one of' then
        local shared=group:match('^(.+) вместе с вами$') or group:match('^(.+) alongside you$') or group:match('^(.+) with you$')
        if shared then return relation..'Вы оба состоите в группе «'..shared..'».' end
        return relation..'Член группы «'..group..'».'
    end
    return relation..G.cap(role)..' («'..group..'»).'
end
local function affiliation(s)
    local member=s:match('^This person is one of the (.+)%.$') or s:match('^Это один из (.+)%.$')
    if member then return rank('один из',(member:gsub('^of ',''))) end
    local raw=s:match('^This person is (.+)%.$') or s:match('^This is (.+)%.$') or s:match('^Это (.+)%.$')
    if not raw or not raw:find('[A-Za-z]') then return end
    local title=G.road_speaker and G.road_speaker(raw)
    if title then return 'Это '..title..'.' end
    if not raw:find(' of ',1,true) then return end
    -- In "captain of the guard of ..." the first "of" belongs to the job.
    local role,group
    for pos in raw:gmatch('() of ') do
        local job=G.road_speaker and G.road_speaker(raw:sub(1,pos-1))
        if job then role,group=job,raw:sub(pos+4) end
    end
    if not role then role,group=raw:gsub('^the ',''):match('^(.-) of (.+)$') end
    if role and group~='' then return rank(role,group) end
end
-- DF may translate just one half of a report («По слухам является
-- held by ...»). Keep the source of the information distinct.
local rumored=G.labels('It was last rumored to be ',{'По слухам является ','По последним слухам, артефакт был '})
local tradition=G.labels('It is traditionally thought to be ',{'Традиционно считается ','По преданию, артефакт находится '})
local sighting=G.labels('It was last seen ',{'В последний раз видели ','В последний раз артефакт видели '})
local holders=G.labels('held by ',{'принадлежит ','у '})
local sites=G.labels('in ',{'в '})
local function artifact(s)
    if not G.relic_location then return end
    local lead='По последним слухам, артефакт был '
    local tail=G.after_label(s,rumored)
    if not tail then
        lead='По преданию, артефакт находится '
        tail=G.after_label(s,tradition)
    end
    if not tail then
        lead='В последний раз артефакт видели '
        tail=G.after_label(s,sighting)
    end
    if not tail then return end
    local value,stop=tail:match('^(.-)(%.?)$')
    local bearer=G.after_label(value,holders)
    local site=not bearer and G.after_label(value,sites)
    local where=G.relic_location(site,bearer)
    if where then return lead..where..stop end
end
local nations={
    ['Дварфийский']='Дварфы',['Гоблинский']='Гоблины',['Эльфийский']='Эльфы',
    ['Человеческий']='Люди',['Кобольдский']='Кобольды',
}
local function deity(race)
    local species=G.lower(race)
    -- Only a known noun phrase in normal sentence case is a species.
    -- Keep proper names, including custom multi-word titles, verbatim.
    local label=race==G.cap(species) and G.cases[species] and G.inflect(species,2)
    if label and label~=species then
        return 'Божество в облике '..label..'.'
    end
    return 'Божество в облике «'..race..'».'
end
-- DF can cache a translated heading before it joins the place names.
-- Limit the repair to one habitat sentence, leaving quoted names alone.
local ranges=G.labels('This creature can be found in ',{'Это существо можно встретить в '})
local habitats=G.labels('This creature lives in ',{'Это существо живет в ','Это существо живёт в '})
local conjunctions=G.labels(' and ',{' и '})
local function habitat(s)
    if s:sub(-1)~='.' then return end
    local sentence=s:sub(1,-2)
    local list=G.after_label(sentence,ranges) or G.after_label(sentence,habitats)
    if not list then
        list=s:match('^Мест[оа] обитания — (.+)%.$')
        if not list or not list:find(' and ',1,true) then return end
    end
    if list:find('[.!?«»"]') then return end
    local places,multiple=list,false
    for _,join in ipairs(conjunctions) do
        if places:find(join,1,true) then
            multiple=true
            places=places:gsub(',?'..G.literal(join),' и ')
        end
    end
    local caption=multiple and 'Места обитания — ' or 'Место обитания — '
    return caption..places..'.'
end
local offices={['барон']=true,['баронесса']=true,['граф']=true,['графиня']=true,
    ['герцог']=true,['герцогиня']=true,['король']=true,['королева']=true}
-- X580 and X581+582 introduce the date or source of a report. It is
-- independent of X501, the date when the event itself took place.
local first_news=G.labels('You first heard this ',{'В первый раз вы слышали этот ','Впервые вы услышали об этом '})
local last_news=G.labels('You last',{'В последний раз вы'})
local heard_this=G.labels(' heard this ',{' слышали этот ',' слышали об этом '})
local occurred=G.labels('This event occurred on the ',{'Дата события — '})
local years=G.labels(' in the year ',{' в ',' in '})
local from=G.labels(' from ',{' из '})
local on_day=G.labels('on the ',{'на '})
local function news_line(s)
    local line=G.after_label(s,first_news)
    if line then return line,true end
    local rest=G.after_label(s,last_news)
    if rest then return G.after_label(rest,heard_this) end
end
local function heard(s)
    local first='Впервые вы услышали об этом '
    local last='В последний раз вы слышали об этом '
    local line,initial=news_line(s)
    if not line then return end
    local start=initial and first or last
    local body,stop=line:match('^(.-)(%.?)$')
    -- D21813 translates "on the" in isolation. Drop it only before a date.
    local when=G.after_label(body,on_day)
    if when and when:match('^%d') then body=when end
    local day,who
    if body:match('^%d') then day,who=G.split_label(body,from) end
    if not who then
        local source=G.after_label(' '..body,from)
        if source then
            for _,label in ipairs(on_day) do
                who,day=source:match('^(.+) '..G.literal(label)..'(%d.+)$')
                if day then break end
            end
            who=who or source
        end
    end
    if who and G.news_source then
        local name,title=G.news_source(who)
        if name then body=(day and day..' ' or '')..'от '..name
        elseif title then
            if not day then
                local label=start==first and 'Источник первых сведений — ' or 'Источник последних сведений — '
                return label..who..stop
            end
            body=day..'. Источник — '..who
        end
    end
    return start..body..stop
end
-- The possessive and both prepositions can survive translation of the
-- central noun. Only replace a complete appointment to a known office.
local promotion=G.labels('the ascension',{'повышение','ascension','promotion'})
local function appointment(s)
    if not s:find("'s ",1,true) then return end
    local person,change,role,group=s:match("^(.+)'s (.-) to (.+) of ([^%.]+)$")
    if not person then return end
    for _,word in ipairs(promotion) do
        if word==change then
            local job=G.road_speaker and G.road_speaker(role)
            if not job or job:find('[a-z]') then return end
            local title=job:match('^носитель титула (.+)$')
            local new_role=title and 'Новый титул — '..title or 'Новая должность — '..job
            return person..'. '..new_role..' («'..group:gsub('^the ','')..'»)'
        end
    end
end
local function event(t)
    local s=G.clean(t)
    if known[s] then return known[s] end
    if G.rumor_sighting then
        local person,place,absent,title=G.rumor_sighting(s)
        if person then
            if title and not absent then return G.cap(person)..'. Место пребывания — '..title end
            return G.cap(person)..(absent and ' — не ' or ' — ')..place
        end
    end
    local detail=appointment(s) or habitat(s) or affiliation(s) or artifact(s) or G.quest_caption and G.quest_caption(s)
        or G.agreement_note and G.agreement_note(s)
        or G.incident_heading and G.incident_heading(s)
        or G.contact_heading and G.contact_heading(s)
        or G.contact_notice and G.contact_notice(s)
        or G.transfer_event and G.transfer_event(s)
        or G.rumor_location and G.rumor_location(s)
        or G.reunion_note and G.reunion_note(s)
    if detail then return detail end
    s=heard(s) or s
    s=s:gsub('^Agreement concluded on the (%d)','Договор заключён %1')
        :gsub('^Договор заключён на (%d)','Договор заключён %1')
        :gsub('^Договор заключён on the (%d)','Договор заключён %1')
    local stamp=G.after_label(s,occurred)
    if stamp then s='Это случилось '..stamp end
    if s:find('%d[a-z]') then
        for _,label in ipairs(years) do
            local ending=G.literal(label)..'(%d+)'
            s=s:gsub('(%d+)[a-z]+ of ([A-Za-z]+)'..ending,date)
            s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+)'..ending,date)
        end
    end
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+) of (%d+)',date)
    s=s:gsub('(%d+)[a-z]+ ([A-Za-z]+)',function(d,m) return d..' '..(months[m] or m) end)
    s=s:gsub('This is common knowledge where you are from%.','В родных краях об этом знают все.')
    s=s:gsub('Вы знакомы с his рождения%.','Вы знаете его с рождения.')
    s=s:gsub('Вы знакомы с her рождения%.','Вы знаете её с рождения.')
    s=s:gsub('^This site is the capital of (.-)%.$','Столица цивилизации «%1».')
    s=s:gsub('^This site is controlled by (.-)%.$','Под властью сообщества «%1».')
    s=s:gsub('^This site is a fortress of (.-)%.$','Крепость сообщества «%1».')
    s=s:gsub('^(.+) божество$',deity)
    s=s:gsub('^This is a (.-)%.$','Это %1.')
    s=s:gsub('^This is (.-)%.$','Это %1.')
    local role,site=s:match('^Это ([^,]+), (.+)%.$')
    if role and offices[role] then return G.cap(role)..' ('..site..').' end
    s=s:gsub('^(.+) замечен в (.+)$','%1. Место пребывания — %2')
    s=s:gsub('^Located in ','Место — '):gsub('^Formerly ','В прошлом — ')
    s=s:gsub('^Member of ','Участие в группе — '):gsub('^Ruler of ','Во главе государства — ')
    s=s:gsub('^Reputation:','Репутация'):gsub('^Possible comrade','Возможный соратник')
    return s
end
local collections={
    {'adventure_log_event','scroll_position_events'},
    {'histfig_entry','scroll_position_people'},
    {'entity_entry','scroll_position_entities'},
    {'site_entry','scroll_position_sites'},
    {'subregion_entry','scroll_position_subregions'},
    {'bestiary_entry','scroll_position_bestiary'},
    {'artifact_entry','scroll_position_artifacts'},
    {'agreement_entry','scroll_position_agreements'},
}
local catalogue={}
for _,v in pairs(G.d.species_intro or {}) do catalogue[v]=true end
-- Once both the verb and the item have been localised, an all-Cyrillic
-- heading can still need the genitive or the instrumental.
local function native_heading(s)
    return news_line(s) or G.after_label(s,occurred)
        or G.after_label(s,rumored) or G.after_label(s,tradition) or G.after_label(s,sighting)
        or s:find('Место встречи — ',1,true) or s:find('Вам дан приказ ',1,true)
        or s:find('слышали этот ',1,true) or s:find('услышали об этом ',1,true)
        or s:find('слышали об этом ',1,true)
        or s:find(' отсутствует в ',1,true) or s:find(' находится в ',1,true)
        or s:find('присутствие в ',1,true) or s:find('^Присутствие ') or s:find('^Отсутствие ')
        or s:find('^Смерть ') or s:find('^Похищение — ') or s:find('^Оккупация ') or s:find('^Разрушение ')
        or s:find('Нужно доложить о завершении задания.',1,true)
        or s:find(' соглашается ',1,true) or s:find(' поневоле служит ',1,true) or s:find(' просит',1,true)
        or s:find(' хочет, чтобы вы ',1,true) or s:find('Договор заключён на ',1,true)
        or G.contact_candidate and G.contact_candidate(s)
        or G.contact_heading and G.contact_heading(s,true)
        or s:find('Приказ: ',1,true) or s:find('Готово: ',1,true)
        or s:find('Во главе с ',1,true) or s:find('Проводник — ',1,true)
        or s:find('Спасти ',1,true) or s:find('Восстание ',1,true)
        or s:find(' вместе с ',1,true) or s:find('Приключение при участии ',1,true)
        or s:find('У вас есть ',1,true) or s:find('У вас нет ',1,true)
        or s:find(' владеет ',1,true) or s:find('овладени',1,true)
        or s:find(' передача ',1,true) or s:find(' отказ передать ',1,true)
        or s:find(' дал ',1,true) or s:find(' полученный ',1,true) or s:find(' нельзя дать ',1,true)
        or s:find(' получение ',1,true) or s:find(' владение ',1,true)
        or s:find('^Ваш[ае]? ') or s:find('по слухам,? находится в ')
end
local function native_entry(kind,rawbox)
    for part in (rawbox..'\n\n'):gmatch('(.-)\n\n') do
        local s=G.clean(part)
        if aliases[s] and aliases[s]~=s then return true end
        if kind=='bestiary_entry' then
            if G.after_label(s,ranges) or G.after_label(s,habitats) then return true end
        elseif native_heading(s) then return true end
    end
end
local function box(item,cap,setbox,kind)
    local b=item.main_text_box
    local data=b.text
    if not data or #data==0 then return end
    local source,items,changed={}, {}, false
    for _,v in ipairs(data) do
        if not v then return end
        source[#source+1]=v.value
    end
    local rawbox=table.concat(source,'\n')
    -- A save can retain an earlier description even after the RAW text
    -- changes. Only replace a complete, recognised first paragraph.
    if kind=='bestiary_entry' and G.d.species_intro then
        local first=rawbox:match('^(.-)\n\n') or rawbox
        local original=G.clean(first)
        local full=G.bestiary_wapiti(item,original) or G.d.species_intro[original] or original
        -- The index draws just three description rows. Keep the unabridged
        -- paragraph in the RAW and the unit's own description.
        local intro=(G.d.species_brief and G.d.species_brief[full]) or full
        -- Some original Russian cards contain an isolated two-word line
        -- even when the complete text fits on two rows. Rewrap only a
        -- recognized introduction, leaving custom entries intact.
        local middle=first:match('[^\n]\n([^\n]+)\n[^\n]')
        local uneven=middle and #middle<16 and catalogue[original]
            and table.concat(G.wrap(intro,cap),'\n')~=first
        if original~=intro or uneven then
            rawbox=intro..rawbox:sub(#first+1)
            changed=true
        end
    end
    -- Only civilisation entries have a stand-alone race adjective in the
    -- second field. Avoid changing the same words in names or prose.
    if kind=='entity_entry' then
        local first,race=rawbox:match('^([^\n]+)\n\n([^\n]+)')
        if nations[race] then
            local label=first=='Власть поселения' and 'Власти поселения' or first
            rawbox=label..'\n\n'..nations[race]..rawbox:sub(#first+#race+3)
            changed=true
        end
    end
    -- In the bestiary the original wrapping can leave a one-word line
    -- between the first and last lines of a short description.
    local reflow=kind=='bestiary_entry' and rawbox:match('[^\n]\n[^ \n]+\n[^\n]')
    if not changed and not reflow and kind~='artifact_entry' and not rawbox:find('[A-Za-z]') and not rawbox:find('Это один из ',1,true)
        and not (kind=='bestiary_entry' and rawbox:find('Это существо',1,true))
        and not ((kind=='bestiary_entry' or kind=='adventure_log_event' or kind=='agreement_entry' or kind=='histfig_entry') and native_entry(kind,rawbox))
        and not (kind=='histfig_entry' and rawbox:find('/',1,true))
        and not rawbox:find('Таинственное Логово',1,true) and not rawbox:find('Это [^,\n]+, ') and not rawbox:find(' божество',1,true) and not rawbox:find('Это общее знание',1,true) then return end
    for part in (rawbox..'\n\n'):gmatch('(.-)\n\n') do
        local raw=G.clean(part)
        local text=event(raw)
        if reflow and part:find('\n',1,true) and not raw:find('[A-Za-z]') then
            if table.concat(G.wrap(text,cap),'\n')~=part then changed=true end
        elseif text==raw and part:find('\n',1,true) then
            text=part:gsub('[^\n]+',event)
            raw=part
        end
        if text~=raw then changed=true end
        items[#items+1]=text
    end
    if changed then setbox(b,table.concat(items,'\n\n'),cap) end
end
local function handle(scr,setbox)
    for _,pair in ipairs(collections) do
        local entries=scr[pair[1]]
        local start=math.max(0,scr[pair[2]]-1)
        for i=start,math.min(#entries-1,start+23) do
            local item=entries[i]
            if item then
                if pair[1]=='adventure_log_event' then
                    local name=item.p_list_name
                    local title=item.p_list_box.text
                    if #title>0 then
                        local t={}
                        for _,w in ipairs(title) do t[#t+1]=w.value end
                        local full=G.clean(table.concat(t,' '))
                        if #full>0 then name=full end
                    end
                    if name:find('[A-Za-z]') or name:find('присутствии в ',1,true) or native_heading(name)
                        or name:find('^Воссоединение ')
                        or name:find('отсутствии у ',1,true) or name:find(' замечен в ',1,true) then
                        local v=event(name)
                        if v~=name then
                            item.p_list_name=v
                            if #title>0 or #v>49 then setbox(item.p_list_box,v,49) end
                        end
                    end
                end
                box(item,51,setbox,pair[1])
            end
        end
    end
end
return {log=handle,log_event=event}
end

