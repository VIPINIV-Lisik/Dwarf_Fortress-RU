-- The native formatter can leave fragments between two clickable names.
-- Only change words in a matching event. Keep every link and its position.
return function(G)
local function bare(s)
    return (s:gsub('[.,]$',''):gsub('^«(.*)»$','%1'))
end
local function quote(p,last)
    p.new='«'..bare(p.new)..'»'..(last or '')
end
local function shape(p,...)
    if #p~=select('#',...) then return false end
    for i=1,#p do
        local k=select(i,...)
        if k==-1 then
            if p[i].link>=0 then return false end
        elseif k=='artifact' then
            if p[i].kind~=2 and p[i].kind~=3 then return false end
        elseif k~=p[i].kind then return false end
    end
    return true
end
local function ends_in_site(p)
    local v=p[#p-1]
    if v.link<0 and v.new=='in' and p[#p].kind==1 then v.new='в поселении' end
end

local function formation(p)
    if not shape(p,-1,6,-1,7,-1,1) then return end
    if p[3].new=='purchased' and p[5].new=='in' then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='приобрело здание'
        quote(p[4])
        p[5].new='в поселении'
        quote(p[6],'.')
        return
    end
    if (p[3].new=='образуется в' or p[3].new=='образуются в') and (p[5].new=='in' or p[5].new=='е in') then
        -- A prepositional ending may have been written outside the link.
        if p[5].new=='е in' and not p[4].new:find('—$') then p[4].new=p[4].new..'е' end
        p[5].new='в поселении'
    end
end
local numbers={['some hundred']='около сотни', ['dozens of']='десятки', ['a few']='несколько',several='несколько'}
local beings={["night's fists"]='кулаков ночи',["night's warriors"]='воинов ночи',
              ['демоны ночи']='демонов ночи'}
local function arrivals(p)
    if not shape(p,-1,4,-1,6,-1,1) or p[3].new~='joined with' or p[5].new~='at' then return end
    local y,group=p[1].new:match('^In (%d+), (.+) from$')
    if not group then return end
    for spec,count in pairs(numbers) do
        if group:sub(1,#spec+1)==spec..' ' then
            local label=group:sub(#spec+2)
            local kind=beings[label]
            local n=label:match('^eyes of (.+)$')
            local who=n and G.generated_owner(n)
            if who then kind='очей '..who end
            local army=(G.plural_creature(label) or label):match('^солдаты ([А-ЯЁ][а-нр-яёоп]+)$')
            if army then kind='солдат '..army end
            if not kind and label:find('^люди%-') then
                local gen=G.inflect(label,2)
                if gen~=label then kind=gen end
            end
            if not kind then return end
            p[1].new='В '..y..' году '..count..' '..kind..' из края'
            quote(p[2])
            p[3].new='присоединились к сообществу'
            quote(p[4])
            p[5].new='в поселении'
            quote(p[6],'.')
            return
        end
    end
end
-- Some releases translated just the verb between the two links. In this
-- event the first community always wins and appoints the new leader.
local defeated={defeated=true,['побеждён']=true,['побеждает']=true,['побеждают']=true}
local placed={['and placed']=true,['и установлен']=true,['и ставит']=true,['и ставят']=true}
local government={['The new government was called']=true,['Новое правительство было названо']=true,
    ['Новое правительство получает имя']=true}
local outcomes={['and pillaged']='и разграбило поселение',['and took over']='и захватило поселение',
                ['and destroyed']='и разрушило поселение',at='в поселении',
                ['и грабит']='и разграбило поселение',['и грабят']='и разграбило поселение',
                ['и взял на себя']='и захватило поселение',['и захватывает']='и захватило поселение',
                ['и разрушен']='и разрушило поселение',['и разрушает']='и разрушило поселение'}
local function scouts_tail(p)
    return p and p.link<0 and (p.new:match('^as scouts ?%.$') or p.new==G.terms.clause['as scouts.'])
end
local function mercenaries(p,i)
    if not p[i] then return end
    if #p==i+2 and p[i].link<0 and p[i].new=='The defenders hired' and p[i+1].kind==6
        and scouts_tail(p[i+2]) then
        p[i].new='Защитники наняли отряд'
        quote(p[i+1])
        p[i+2].new=G.terms.clause['as scouts.']
    elseif #p==i+1 and p[i].link<0 and p[i].new=='The defenders hired' and p[i+1].kind==6 then
        p[i].new='Защитники наняли отряд'
        quote(p[i+1],'.')
    elseif p[i].kind==6 and p[i+1] and p[i+1].link<0 then
        local tail=p[i+1].new
        -- The first hire is described after the company link. A final
        -- "as scouts" belongs to the second company, hired by the defenders.
        local second=#p==i+3 and scouts_tail(p[i+3])
        if #p==i+1 and tail=='were hired by the attackers.' then
            p[i+1].new='наняли нападающие.'
        elseif #p==i+1 and (tail=='were hired as scouts by the attackers.'
            or tail=='нанимаются к нападающим в качестве разведчиков.') then
            p[i+1].new='нападающие наняли для разведки.'
        elseif (#p==i+2 or second) and p[i+2].kind==6 and (tail=='were hired by the attackers. The defenders hired'
            or tail=='were hired as scouts by the attackers. The defenders hired') then
            p[i+1].new=tail:find('as scouts',1,true) and 'нападающие наняли для разведки. Защитники наняли отряд'
                or 'наняли нападающие. Защитники наняли отряд'
            quote(p[i+2],second and '' or '.')
            if second then p[i+3].new=G.terms.clause['as scouts.'] end
        else return end
        p[i].new='Отряд «'..bare(p[i].new)..'»'
    end
end
local function conflict(p)
    if #p<6 or p[1].link>=0 or p[2].kind~=6 or p[3].link>=0 or p[4].kind~=6 or p[5].link>=0 then return end
    local unknown=p[3].new=='attacked неизвестная цивилизация of' and p[5].new=='at'
    local attack=p[3].new=='attacked' or unknown
    if not attack and not defeated[p[3].new] then return end
    local i=(p[5].new=='of' or p[5].new=='из') and 7 or 5
    if i==7 and (not p[8] or p[6].kind~=6 or p[7].link>=0) then return end
    local region=p[i].new=='in' and p[i+1].kind==4
    local what=region and 'в краю' or outcomes[p[i].new]
    if not what or (not region and p[i+1].kind~=1) then return end
    if attack then
        if (p[i].new~='at' and not region) or not p[i+3] or p[i+2].kind~=0 or p[i+3].link>=0 then return end
        if p[i+3].new=='led the attack.' then
            p[i+3].new='командует нападающими.'
            mercenaries(p,i+4)
        elseif p[i+3].new=='led the attack. The defenders hired' and #p==i+4 and p[i+4].kind==6 then
            p[i+3].new='командует нападающими. Защитники наняли отряд'
            quote(p[i+4],'.')
        elseif p[i+3].new=='led the attack, and the defenders were led by' and p[i+4] and p[i+4].kind==0 then
            p[i+3].new='командует нападающими, а защитниками командует'
            mercenaries(p,i+5)
        else return end
    elseif #p==i+3 and p[i+2].link<0 and p[i+3].kind==6 and
        government[p[i+2].new] then
        p[i+2].new='Новое правительство получает имя'
        quote(p[i+3],'.')
    elseif #p~=i+1 then return end
    p[1].new=p[1].new..' сообщество'
    quote(p[2])
    p[3].new=unknown and 'напало на неизвестную цивилизацию из сообщества'
        or attack and 'напало на сообщество' or 'одержало победу над сообществом'
    quote(p[4])
    if i==7 then p[5].new='из сообщества' quote(p[6]) end
    p[i].new=what
    quote(p[i+1],'.')
end
-- An older chronicle may retain the entire English clause between two
-- links. Only a dated event can use these forms. A title in a quotation
-- or a link to a person instead of a community must remain unchanged.
local function dated(p,stamp)
    if not p[1] or p[1].link>=0 then return false end
    local s=stamp or p[1].new
    return s:match('^В %d+ году$') or s:match(' %d+ года$') or s=='В незапамятные времена'
end
-- The native formatter may leave a fully Cyrillic, undeclined battle
-- title. An attack and a defence have different tails. Keep that tail
-- in the verb slot so battles.apply can still match the side by event ID.
local function site_battle(p)
    if not dated(p,G.trim(p[1].new)) then return end
    local team=shape(p,-1,0,-1,6,-1,1) and p[3].new=='был нанят как часть'
    if not team and not shape(p,-1,0,-1,1) then return end
    local verb=team and p[5] or p[3]
    local phrase=G.trim(verb.new)
    local rest=phrase:match(team and '^бороться в (.+)$' or '^сражается в (.+)$')
    local hired=not rest and not team and phrase:match('^был нанят бороться в (.+)$')
    rest=rest or hired
    if not rest then return end
    local attack=rest:match('^(.+), нападение на$')
    local title=attack or rest:match('^(.+) в защиту$')
    if not title or title:find('[a-zA-Z«»]') then return end
    if team then
        p[3].new='по найму в составе отряда'
        quote(p[4])
    end
    verb.new=(hired and 'по найму ' or '')..'участвует в сражении «'..title..'», '..(attack and 'нападая на' or 'защищая')
    p[#p].new='поселение «'..bare(G.trim(p[#p].new))..'».'
    return true
end
local function split_date(s)
    local day,tail=s:match('^(In [^,]+,) (.+)$')
    if not day then return end
    local stamp=G.legend_when(day)
    if stamp~=day then return stamp,tail end
end
-- These two domains normally belong to the native formatter. Reuse its
-- vocabulary for mixed clauses without loading it on unrelated screens.
local supplement
local function lookup(domain,key)
    if G.d[domain] then return G.d[domain][key] end
    if not supplement then
        supplement={discovery={},craftspeople={}}
        local f=io.open('df-ru/phrases.txt','rb')
        if not f then return end
        for line in f:lines() do
            local kind,name,text=line:match('^D\t([^\t]+)\t([^\t]+)\t([^\t\r]+)\r?$')
            local entries=supplement[kind]
            if entries and not entries[name] then entries[name]=text end
        end
        f:close()
    end
    return supplement[domain][key]
end
local function discovery(s)
    local first=s:match('^was the very first to discover (.+)%.$')
        or s:match('^совершает открытие, опередив всех современников%. Тема открытия — (.+)%.$')
    local topic=first or s:match('^independently discovered (.+)%.$')
    if not topic then return end
    local result=lookup('discovery',topic) or (topic:find('^notion of ') and lookup('discovery','the '..topic))
    if result then return (first and 'впервые в истории ' or 'независимо от других ')..result..'.' end
end
local regional={
    ['settled in']='поселяется в краю',['began wandering']='начинает странствовать по краю',
    ['fled into']='бежит в край',['fled to']='бежит в край',
    ['began hunting great beasts in']='начинает охоту на великих зверей в краю',
    ['made a journey to']='отправляется в путешествие в край',
    ['returned to']='возвращается в край',
}
local building_names={['катакомбы']='катакомбы',['счетный двор']='счётный двор'}
for _,forms in pairs(G.terms.structure) do building_names[forms[1]]=forms[1] end
local site_names={['Тёмный ямы']='тёмные ямы',['Dark Ямы']='тёмные ямы',['Dark Крепость']='тёмная крепость'}
for _,forms in pairs(G.terms.site) do site_names[forms[1]]=forms[1] end
local function places(p,journal)
    if shape(p,-1,0,-1,1,-1) and p[5].new=='in order to be with the master.' then
        local stamp=p[1].new:match('^(.-) сообщество$')
        if stamp and dated(p,stamp) and G.trim(p[3].raw or '')=='перебирается в «study» в' and p[2].new:find('^«.+»$') then
            -- The first link is a figure. The only place is the fourth
            -- fragment, already in the prepositional case.
            p[1].new=stamp
            p[2].new=bare(p[2].new)
            p[3].new='переезжает, чтобы учиться в'
            p[4].new=p[4].new:gsub('щой ','щей ')
            p[5].new='рядом с наставником.'
        elseif dated(p) and p[3].new=='переезжает учиться в' then
            p[4].new=bare(p[4].new)..','
            p[5].new='чтобы быть рядом с наставником.'
        end
        return
    end
    if shape(p,1,-1) then
        local site=site_names[p[2].new:match('^was an? (.+)%.$')]
        if site then
            quote(p[1])
            p[2].new='— '..site..'.'
        end
        return
    end
    if shape(p,7,-1,1) then
        local name=building_names[p[2].new:match('^was (.+) in$')]
        if name then
            quote(p[1])
            p[2].new='— '..name..' в поселении'
            quote(p[3],'.')
        end
        return
    end
    if not dated(p) then return end
    if shape(p,-1,0,-1) then
        if p[3].new=='began wandering the wilds.' then p[3].new='начинает скитаться по глуши.'
        elseif p[3].new=='died of old age.' then p[3].new='умирает от старости.'
        else p[3].new=discovery(p[3].new) or p[3].new end
    elseif shape(p,-1,0,-1,5) and p[3].new=='returned to' and p[4].new=='Преисподняя.' then
        p[3].new='возвращается в'
        p[4].new='Преисподнюю.'
    elseif shape(p,-1,0,-1,1,-1) and p[3].new=='отправляется в'
        and p[5].new=='after being exiled following a criminal conviction.' then
        p[3].new='отправляется в поселение'
        quote(p[4])
        p[5].new='после изгнания по приговору суда.'
    elseif shape(p,-1,0,-1,1) and p[3].new=='made a journey to' then
        local place=journal and journal:linked_site(p[4],true)
        p[3].new='отправляется в '..(place or 'поселение')
        if not place then quote(p[4],'.') end
    elseif (shape(p,-1,0,-1,1) or shape(p,-1,0,-1,4)) and
        (p[3].new=='and others made a journey to' or p[3].new=='and others returned to') then
        local verb=p[3].new=='and others returned to' and 'возвращаются' or 'отправляются'
        local place=p[4].kind==1 and journal and journal:linked_site(p[4],true)
        p[3].new='и другие '..verb..' в '..(place or (p[4].kind==4 and 'край' or 'поселение'))
        if not place then quote(p[4],'.') end
    elseif shape(p,-1,0,-1,4) and regional[p[3].new] then
        p[3].new=regional[p[3].new]
        quote(p[4],'.')
    elseif shape(p,-1,0,-1,4) or (shape(p,-1,0,-1,5) and p[4].new=='глубины мира.') then
        local below=p[4].kind==5
        if below and p[3].new=='began wandering' then
            p[3].new='начинает странствовать по'
            p[4].new='глубинам мира.'
            return
        elseif below and p[3].new=='made a journey to' then
            p[3].new='совершает путешествие в'
            return
        end
        local hired=p[3].new:match('^был нанят бороться в (.+) in$')
        local battle=hired or p[3].new:match('^сражается в (.+) in$')
        if not below and battle and not battle:find('[a-zA-Z«»]') then
            p[3].new=(hired and 'по найму ' or '')..'участвует в сражении «'..battle..'» в краю'
            quote(p[4],'.')
            return
        end
        local animals=p[3].new:match('^tamed the (.+) of$')
        if not animals or not G.cases[animals] then return end
        p[3].new='приручает '..G.inflect(animals,4)..(below and ' в' or ' из края')
        if below then p[4].new='глубинах мира.' else quote(p[4],'.') end
    elseif shape(p,-1,0,-1,6,-1,4) and p[3].new=='был нанят как часть' then
        local battle=p[5].new:match('^бороться в (.+) in$')
        if not battle or battle:find('[a-zA-Z«»]') then return end
        p[3].new='по найму в составе отряда'
        quote(p[4])
        p[5].new='участвует в сражении «'..battle..'» в краю'
        quote(p[6],'.')
    elseif not journal and shape(p,-1,0,-1,1,-1) and p[3].raw=='moved to study in' and
        ((p[3].new=='переезжает учиться в' and p[5].new=='чтобы быть рядом с наставником.') or
        (p[3].new=='переезжает в' and p[5].new=='чтобы заняться наукой.')) then
        -- A live journal uses the unextended verb to look up this journey.
        p[3].new=p[3].new..' поселение'
        quote(p[4],',')
    elseif shape(p,-1,0,-1,1) and p[3].new=='decided to become a thief, operating out of' then
        p[3].new='решает стать вором и действовать из местности'
        quote(p[4],'.')
    elseif shape(p,-1,0,-1,1) and p[3].new=='created' then
        p[3].new='создаёт поселение'
        quote(p[4],'.')
    elseif shape(p,-1,6,-1,1) and p[3].new=='constructed' then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='возводит поселение'
        quote(p[4],'.')
    elseif shape(p,-1,6,-1,6,-1,5,-1,1) and p[3].new=='of' and p[5].new=='breached'
        and p[6].new=='Преисподняя' and p[7].new=='at' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из цивилизации'
        quote(p[4])
        p[5].new='пробивает проход в'
        p[6].new='Преисподнюю'
        p[7].new='в поселении'
        quote(p[8],'.')
    elseif shape(p,-1,6,-1,6,-1,1) and p[3].new=='of' then
        if p[5].new=='constructed' then p[5].new='возводит поселение'
        elseif p[5].new=='launched an expedition to reclaim' then
            p[5].new='снаряжает поход, чтобы вернуть поселение'
        else return end
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из цивилизации'
        quote(p[4])
        quote(p[6],'.')
    elseif shape(p,-1,0,-1,1,-1,6) and p[3].new=='constructed' and p[5].new=='for' then
        p[3].new='возводит поселение'
        quote(p[4])
        p[5].new='для сообщества'
        quote(p[6],'.')
    end
end
-- Prefer the actual historical name and sex when the journal has them.
-- In older captures the visible gloss can include an already inflected
-- Russian surname. Only decline its known nominative endings.
local function displayed_person(text,index)
    local shown=bare(G.trim(text))
    local species,given=shown:match('^([а-нр-яёоп][а-нр-яёоп %-]+) ([А-ЯЁ].+)$')
    if species and G.cases[species] then
        return G.inflect(species,index)..' по имени '..given
    end
    local race=species and species:match('^([^ ]+)%-некромант$')
    local title=race and G.cases[race] and G.necromancer(G.inflect(race,index))
    if title then return title..' по имени '..given end
    return G.gloss_case(shown,index)
end
G.displayed_person=displayed_person
local function person_case(word,index,journal)
    if word.kind~=0 then return end
    local native=journal and journal:linked_person(word,index)
    return native or displayed_person(word.new,index)
end
local tutoring={
    ['became the master of']={4,'берёт в ученики','становится наставником. Обучение начинает'},
    ['began an apprenticeship under']={2,'начинает учиться у','начинает учиться. Наставник —'},
    ['ceased being the apprentice of']={2,'перестаёт учиться у','завершает обучение. Прежний наставник —'},
    ['ceased being the master of']={4,'перестаёт обучать','прекращает наставничество. Бывший ученик —'},
}
local function apprentices(p,journal)
    if not dated(p) then return end
    if p[3] and p[3].new=='was denied an apprenticeship under' then
        local response='отказывает, предпочитая работать в одиночку.'
        if shape(p,-1,0,-1,0,-1,4,-1) and p[5].new=='in' and p[7].new=='as the latter prefers to work alone.' then
            p[5].new='в краю'
            quote(p[6])
            p[7].new=response
        elseif shape(p,-1,0,-1,0,-1) and p[5].new=='in the wilds as the latter prefers to work alone.' then
            p[5].new='в глуши '..response
        else return end
        p[3].new='просится в ученики, но'
        return
    end
    if p[3] and p[3].new=='получает отказ в ученичестве. Отказывает' then
        if shape(p,-1,0,-1,0,-1,1,-1) and p[7].new=='Причина отказа — желание работать в одиночку.' then
            p[7].new='отказывает, предпочитая работать в одиночку.'
        elseif shape(p,-1,0,-1,0,-1,1,-1,0,-1) and p[7].new=='Причиной становится ревность. Ревнует' then
            p[7].new='отказывает, поскольку'
            p[8].new=bare(p[8].new)
            p[9].new='ревнует.'
        else return end
        p[3].new='просится в ученики, но'
        quote(p[6])
        return
    end
    if not shape(p,-1,0,-1,0) then return end
    local action=tutoring[p[3].new]
    if not action then return end
    -- Preserve the direction of the original link before declining the
    -- second name. The journal can then resolve either side of the event.
    p[3].tutoring=p[3].new=='began an apprenticeship under' and 'student' or p[3].new
    local name=person_case(p[4],action[1],journal)
    if not name then p[3].new=action[3] return end
    p[3].new=action[2]
    p[4].new=name..'.'
end
local killings={
    ['struck down']={'сражает','сражает противника. Погибает'},
    ['murdered']={'убивает','совершает убийство. Жертва —'},
    ['shot and killed']={'застреливает','убивает выстрелом. Жертва —'},
    crucified={'распинает','совершает казнь на кресте. Жертва —'},
    devoured={'пожирает','пожирает свою жертву. Погибает'},
    drowned={'топит','топит свою жертву. Погибает'},
    buried={'хоронит заживо','хоронит свою жертву заживо. Погибает','alive in'},
    fed={'отдаёт','отдаёт свою жертву на растерзание зверям. Погибает','to beasts in','на растерзание зверям '},
}
local forms={
    ['жена']='жену',['супруга']='супругу',['невеста']='невесту',['подруга']='подругу',
    ['спутница']='спутницу',['муж']='мужа',['супруг']='супруга',['жених']='жениха',
    ['друг']='друга',['спутник']='спутника',['суженый']='суженого',['суженая']='суженую',
}
local limbs={['левая кисть']='левой руке',['правая кисть']='правой руке',
    ['левая ступня']='левой ноге',['правая ступня']='правой ноге',
    ['левая лапа']='левой лапе',['правая лапа']='правой лапе'}
local sides={['левый']='левой',['правый']='правой'}
local positions={['передний']='передней',['задний']='задней'}
local function toe(body)
    -- The ordinal counts toes. Left/right and front/hind identify the leg.
    local digit,side,position=body:match('^([^ ]+) ([^ ]+) ([^ ]+) палец ноги$')
    if not positions[position] then return body end
    if sides[side] then return digit..' палец '..sides[side]..' '..positions[position]..' ноги' end
    return body
end
local function injury(p)
    local body,cause=(p[3].raw or ''):match('^(.+) was (.+ by)$')
    local verb=G.terms.wound[cause]
    if not verb then return end
    local digit,place=body:match('^(.-), (.+)$')
    local limb=limbs[place]
    if place and not limb then
        local order,side=place:match('^([^ ]+) (.+)$')
        if limbs[side] and (order=='первая' or order=='вторая') then
            limb=G.inflect(order,6)..' '..limbs[side]
        end
    end
    if limb and (digit:find(' палец$') or digit:find(' палец ноги$')) then
        body=digit:gsub(' палец ноги$',' палец')..' на '..limb
    end
    local target=person_case(p[2],3)
    if not target then
        local title,person=p[2].new:match('^([а-нр-яёоп ]+) ([А-ЯЁ].+ %(.+%))$')
        if title then
            for _,role in ipairs({'sepulcher ghoul','dismal butcher','diseased ghoul','crypt stalker'}) do
                local label=G.terms.role[role]
                if label and label[1]==title then target=label[3]..' по имени '..person break end
            end
        end
    end
    local part=G.inflect(toe(body),4)
    -- In the English passive template the injured figure is the first
    -- link. The actor of the Russian active verb is the second link.
    p[3].wound_verb=verb
    if target then
        p[2].new=target
        p[3].new=verb..' '..part
    else
        p[3].new='получает травму. '..G.cap(part)..' '..verb
    end
end
local function casualties(p,journal)
    if not dated(p) or not p[2] or p[2].kind~=0 then return end
    -- In an earlier pass the verb was translated in the active voice
    -- while the English passive frame and the victim-first order survived.
    if (shape(p,-1,0,-1,0,-1,1,-1,2) or shape(p,-1,0,-1,0,-1,4,-1,2))
       and p[3].new=='was сражает by' and p[5].new=='в' and p[7].new=='Орудие убийства —' then
        p[3].new='погибает в бою. Убийца —'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Это происходит в'
        return
    elseif (shape(p,-1,0,-1,0,-1,1) or shape(p,-1,0,-1,0,-1,4))
       and p[5].new=='в' and (p[3].new=='was убивает выстрелом by' or p[3].new=='was убивает by') then
        p[3].new=p[3].new=='was убивает by' and 'становится жертвой убийства. Убийца —' or 'погибает от выстрела. Стреляет'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Это происходит в'
        return
    elseif (shape(p,-1,0,-1,0,-1,2,-1,1) or shape(p,-1,0,-1,0,-1,2,-1,4))
       and p[3].new=='убивает' and p[5].new=='with' and p[7].new=='в' then
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Орудие убийства —'
        quote(p[6],'.')
        p[7].new='Это происходит в'
        return
    elseif shape(p,-1,0,-1,0) and p[3].new=='сражается с andом subdued' then
        p[3].new='одерживает верх в схватке. Противник —'
        return
    end
    if shape(p,-1,0,-1,1) and p[3].new=='was crucified in' then
        local victim=person_case(p[2],4,journal)
        if not victim then return end
        p[2].new=victim
        local place=journal and journal:linked_site(p[4])
        p[3].new='распинают в '..(place or 'поселении')
        if not place then quote(p[4],'.') end
        return
    end
    if (shape(p,-1,0,-1,0,-1,2,-1,1) or shape(p,-1,0,-1,0,-1,2,-1,4))
        and p[3].new=='was shot and killed by' and p[5].new=='with' and p[7].new=='in' then
        p[3].new='погибает от выстрела. Стреляет'
        local shooter=bare(p[4].new)
        local race,title,who=shooter:match('^([^ ]+) ([^ ]+ преследователь) ([А-ЯЁ].+)$')
        if G.cases[race] and (title=='сгубленный преследователь' or title=='озлобленный преследователь') then
            shooter=title..' '..who..' ('..race..')'
        end
        p[4].new=shooter..'.'
        p[5].new='Оружие —'
        quote(p[6],'.')
        p[7].new=p[8].kind==4 and 'Место гибели — край' or 'Место гибели — поселение'
        quote(p[8],'.')
        return
    end
    if shape(p,-1,0,-1,0) then
        if p[3].new:find('^получает травму%. ') then
            injury(p)
        elseif p[3].new:find(' свою цель%. Цель —$') and
                (p[3].raw=='ambushed' or p[3].raw=='surprised' or p[3].raw=='cornered') then
            local action=p[3].new:match('^(.+) свою цель%. Цель —$')
            local target=person_case(p[4],4,journal)
            if not target then
                local label,who=bare(p[4].new):match('^([а-нр-яёоп ]+) ([А-ЯЁ].+)$')
                local race=label and label:match('^([^ ]+) угрюмый охотник$')
                if G.cases[race] then
                    target=G.inflect('угрюмый охотник',4)..' по имени '..who..' ('..race..')'
                elseif label and label:find(' ночи$') then
                    for _,role in pairs(G.terms.role) do
                        if role[1]==label then target=role[4]..' по имени '..who break end
                    end
                end
            end
            if target then
                p[3].new=action
                p[4].new=target..'.'
            elseif p[3].raw=='ambushed' then
                p[3].new='нападает из засады. Цель —'
            elseif p[4].new:find('^[А-ЯЁ]') then
                p[3].new=action..' противника по имени'
            end
        elseif p[3].new=='struck down' or p[3].new=='shot and killed' then
            local target=person_case(p[4],4,journal)
            p[3].new=killings[p[3].new][target and 1 or 2]
            if target then p[4].new=target..'.' end
        elseif p[3].new=='was struck down by' then
            p[3].new='погибает в бою. Убийца —'
        elseif p[3].new=='was shot and killed by' then
            p[3].new='погибает от выстрела. Стреляет'
        elseif p[3].new=='was imprisoned by' then
            p[3].new='попадает в плен. Захватчик —'
        elseif p[3].new=='imprisoned' then
            local target=person_case(p[4],4,journal)
            p[3].new=target and 'берёт в плен' or 'захватывает пленника. В плен попадает'
            if target then p[4].new=target..'.' end
        end
        return
    end
    if shape(p,-1,0,-1,0,-1) and p[3].new=='changed' then
        local from,to,tail=p[5].new:match('^from an? (.+) into an? ([^ ]+) (.+)%.$')
        if not G.cases[from] or not forms[to] or tail:find('[a-zA-Z]') then return end
        local target=person_case(p[4],4,journal)
        if target then
            p[3].new='превращает'
            p[4].new=target
            p[5].new='из '..G.inflect(from,2)..' в '..forms[to]..' '..tail..'.'
        else
            p[3].new='меняет облик существа по имени'
            p[4].new=bare(p[4].new)..'.'
            p[5].new='Прежний облик — '..from..'. Новый облик — '..to..' '..tail..'.'
        end
        return
    end
    if shape(p,-1,0,-1,0,-1,1) and p[3].new=='abducted' and p[5].new=='from' then
        local target=person_case(p[4],4,journal)
        p[3].new=target and 'похищает' or 'совершает похищение. Жертва —'
        p[4].new=target or bare(p[4].new)..'.'
        p[5].new=target and 'из поселения' or 'Место похищения — поселение'
        quote(p[6],'.')
        return
    end
    local armed=shape(p,-1,0,-1,0,-1,2,-1,1) or shape(p,-1,0,-1,0,-1,2,-1,4)
    if armed and p[3].new=='struck down' and p[5].new=='with' and p[7].new=='in' then
        local target=person_case(p[4],4,journal)
        p[3].new=killings[p[3].new][target and 1 or 2]
        p[4].new=(target or bare(p[4].new))..'.'
        p[5].new='Орудие убийства —'
        quote(p[6],'.')
        p[7].new=p[8].kind==4 and 'Это происходит в краю' or 'Это происходит в поселении'
        quote(p[8],'.')
        return
    end
    if shape(p,-1,0,-1,0,-1,1) and p[3].new=='was топит by' and p[5].new=='в' then
        local victim=person_case(p[2],4,journal)
        if victim then
            p[2].new=victim
            p[3].new=killings.drowned[1]
        end
        return
    end
    local shot=p[3] and p[3].new=='shot and лишает жизни'
    local action=p[3] and killings[shot and 'shot and killed' or p[3].new]
    if action and (shape(p,-1,0,-1,0,-1,1) or shape(p,-1,0,-1,0,-1,4))
        and p[5].new==(action[3] or 'in') then
        local target=person_case(p[4],4,journal)
        if shot and not target then
            local race,name=p[4].new:match('^([^ ]+)а ([А-ЯЁ].+)$')
            if race and G.cases[race] and G.inflect(race,4)==race..'а' then
                target=race..'а по имени '..name
            end
        end
        p[3].new=action[target and 1 or 2]
        p[4].new=target or bare(p[4].new)..'.'
        if target then p[5].new=(action[4] or '')..(p[6].kind==4 and 'в краю' or 'в поселении')
        else p[5].new=p[6].kind==4 and 'Место гибели — край' or 'Место гибели — поселение' end
        quote(p[6],'.')
        return
    end
    if shape(p,-1,0,-1,6,-1,6,-1,1)
        and (p[3].new=='routed' or p[3].new=='проложил' or p[3].new=='разбивает')
        and (p[5].new=='of' or p[5].new=='из') and outcomes[p[7].new]=='и разрушило поселение' then
        p[3].new='разбивает силы общины'
        quote(p[4])
        p[5].new='из цивилизации'
        quote(p[6])
        p[7].new='и разрушает поселение'
        quote(p[8],'.')
        return
    end
    if shape(p,-1,0,-1,6,-1,1) and (p[3].new=='routed' or p[3].new=='проложил' or p[3].new=='разбивает')
        and (p[5].new=='of неизвестная цивилизация and destroyed' or p[5].new=='of неизвестная цивилизация и разрушен'
            or p[5].new=='of неизвестная цивилизация и разрушает') then
        p[3].new='разбивает силы общины'
        quote(p[4])
        p[5].new='из неизвестной цивилизации и разрушает поселение'
        quote(p[6],'.')
        return
    end
    -- In the passive form the victim is the first historical figure.
    -- Keep attacker and weapon on their own links, even for an unnamed foe.
    local lead='погибает в бою. Убийца —'
    local place='Место гибели — край'
    if shape(p,-1,0,-1,0,-1,4) and p[3].new=='was shot and killed by' and p[5].new=='in' then
        p[3].new='погибает от выстрела. Стреляет'
        p[4].new=bare(p[4].new)..'.'
        p[5].new=place
    elseif shape(p,-1,0,-1,4) then
        local species=p[3].new:match('^was struck down by an? (.+) in$')
        if not species then return end
        species=G.english_label(species)
        if species:find('[a-zA-Z]') then return end
        p[3].new=lead..' '..species..'. '..place
    elseif (shape(p,-1,0,-1,0,-1,4) or shape(p,-1,0,-1,0,-1,2,-1,4))
        and p[3].new=='was struck down by' and p[#p-1].new=='in' then
        if #p==8 then
            if p[5].new~='with' then return end
            p[5].new='Орудие убийства —'
            quote(p[6],'.')
            place='Это происходит в краю'
        end
        p[3].new=lead
        p[4].new=bare(p[4].new)..'.'
        p[#p-1].new=place
    else return end
    quote(p[#p],'.')
end
local motives={
    ['that war might rage forever']=' ради вечной войны',
    ['to sow the seeds of chaos therein']=', чтобы посеять хаос',
    ['in order to make nightmares reality']=', чтобы воплотить кошмары в жизнь',
    ['that more might be murdered']=', чтобы жертв убийств стало больше',
    ['that more might die']=', чтобы умножить число жертв',
    ['on a whim']='',
    ['that great fortresses might be raised and tested in siege']=', чтобы возводить великие крепости и испытывать их осадой',
    ['to provide opportunities for acts of valor to be performed']=', чтобы герои могли совершать подвиги',
    ['after pondering the ineffable subtleties of смерть']=' после долгих размышлений о тайне смерти',
    ['after pondering the ineffable subtleties of болезни']=' после долгих размышлений о природе болезней',
    ['after pondering the ineffable subtleties of ревность']=' после долгих размышлений о природе ревности',
}
local fears={
    ['unable to face any possible judgment and the afterlife']='не в силах принять мысль о загробной жизни и возможном суде',
    ['having ambitions for which death was only a small obstacle']='считает смерть лишь мелкой помехой своим честолюбивым планам',
    ['being too proud to give in to death']='из гордости не желает мириться со смертью',
    ['being too vain to give in to death']='из тщеславия не желает мириться со смертью',
    ['due to panic about what happens after death']='в ужасе думает о том, что ждёт после смерти',
    ['due to fear of death']='боится смерти',
}
local function rituals(p,journal)
    if (shape(p,-1,0,-1,0,-1,4) or shape(p,-1,0,-1,0,-1,1))
        and p[3].new=='was animated by' and p[5].new=='in' then
        local stamp,what=split_date(p[1].new)
        local target=person_case(p[2],2,journal)
        if what~='the body of' or not target then return end
        p[1].new=stamp..' тело'
        p[2].new=target
        p[3].new='оживляет'
        p[5].new=p[6].kind==4 and 'в краю' or 'в поселении'
        quote(p[6],'.')
        return
    end
    if not dated(p) then return end
    if shape(p,-1,0,-1) then
        local who,whose,why=p[3].new:match('^became obsessed with (%a+) own mortality and sought to extend (%a+) life by any means (.+)%.$')
        if fears[why] and who==whose and (who=='his' or who=='her' or who=='its') then
            p[3].new=fears[why]..'. Желание любой ценой продлить жизнь становится навязчивым.'
        end
    elseif shape(p,-1,0,-1,3) and (p[3].new=='learned тайны жизни и смерти from'
        or p[3].new=='learned the secrets of life and death from') then
        p[3].new='постигает тайны жизни и смерти из текста на артефакте'
        quote(p[4],'.')
    elseif shape(p,-1,0,-1,0,-1) and p[3].new=='changed' then
        local race,kind=p[5].new:match('^from an? (.+) into an? (.+)%.$')
        local form,target=G.legend_creature_forms(kind)
        if not form or not G.cases[race] then return end
        local name=p[4].new
        if name:sub(1,#form+1)==form..' ' then name=name:sub(#form+2) end
        -- Some of these people were later raised from the dead. Keep
        -- the later title without repeating the event's resulting form.
        local raw=p[4].raw or ''
        local prefix='the '..kind..' '
        if raw:sub(1,#prefix)==prefix then
            local second,person=raw:sub(#prefix+1):match('^([a-z ]+) ([А-ЯЁ].+)$')
            local title=second and G.terms.role[second]
            if title then name=person..' ('..title[1]..')' end
        end
        if not name:match('^[А-ЯЁ]') or name:find('[a-zA-Z]') then return end
        p[3].new='превращает '..G.inflect(race,4)..' по имени'
        p[4].new=name
        p[5].new='в '..target..'.'
    elseif (shape(p,-1,0,-1,0,-1,4) or shape(p,-1,0,-1,0,-1,1)) and p[3].new=='was brought back from the dead by' then
        local form=p[5].new:match('^as an? (.+) in$')
        local known=form and G.terms.role[form]
        local title,person
        if known and p[2].raw then
            local raw=p[2].raw:gsub('^the ','')
            local start,stop=raw:find(' '..form..' ',1,true)
            if start then
                title=G.terms.role[raw:sub(1,start-1)]
                person=raw:sub(stop+1):match('^([А-ЯЁ][^«»"%.]+)$')
            end
        end
        if known then form=known[1] end
        if not form or form:find('[a-zA-Z]') then return end
        -- The site account can include both the old race and the new
        -- title on the same link. Do not retain the title twice.
        local base,rest=p[2].new:match('^([^ ]+) ночи (.+)$')
        local race,name=p[2].new:match('^([а-нр-яёоп%-]+) (.+)$')
        if (base=='воин' or base=='демон') and rest:sub(1,#form+1)==form..' '
            and rest:sub(#form+2):find('^[А-ЯЁ]') then
            p[2].new=G.inflect(base,4)..' ночи по имени '..rest:sub(#form+2)
        elseif title and person then
            p[2].new=title[4]..' по имени '..person
        elseif race and G.cases[race] then
            if name:sub(1,#form+1)==form..' ' then name=name:sub(#form+2) end
            if name==G.uncap(name) then return end
            p[2].new=G.inflect(race,4)..' по имени '..name
        else
            local target=person_case(p[2],4,journal)
            if not target then p[1].new=p[1].new..' существо по имени' else p[2].new=target end
        end
        p[3].new='возвращает из мира мёртвых'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Новый облик — '..form..'. Это происходит в '..(p[6].kind==4 and 'краю' or 'поселении')
        quote(p[6],'.')
    elseif shape(p,-1,0,-1,0,-1,1,-1,'artifact') and p[3].new=='aided' and p[7].new=='using' then
        local goal=p[5].new:match('^in becoming a permanent part of the living world (.-)%. The ritual took place in$')
        local species,name=p[4].new:match('^(.-) ([А-ЯЁ].+)$')
        if not motives[goal] then return end
        local recipient
        if p[4].new:match('^[А-ЯЁ]') then
            recipient,name='существу',p[4].new
        elseif name then recipient=G.inflect(species,3)
        else return end
        if recipient==species then
            local adj,noun=species:match('^([^ ]+) ([^ ]+)$')
            if not adj or not (adj:find('ый$') or adj:find('ое$') or adj:find('ой$')) or not G.cases[noun] then return end
            recipient=adj:sub(1,-3)..'ому '..G.inflect(noun,3)
        end
        p[3].new=goal=='on a whim' and 'по прихоти помогает' or 'помогает'
        p[4].new=recipient..' по имени '..name
        p[5].new='навсегда обосноваться в мире живых'..motives[goal]..'. Обряд проходит в поселении'
        quote(p[6],'.')
        p[7].new='В нём используют'
        quote(p[8],'.')
    end
end
-- A list of figures has a separate conjunction before the last link.
-- The native formatter can put an extra comma on the preceding link.
local function figures(p,first,last)
    if last-first<2 then return false end
    for i=first,last do
        if i==last-1 then
            if p[i].link>=0 or p[i].new~='и' then return false end
        elseif p[i].kind~=0 then return false end
    end
    for i=first,last-2 do p[i].new=bare(p[i].new)..(i==last-2 and '' or ',') end
    p[last].new=bare(p[last].new)..'.'
    return true
end
local supports={['кешью']='дереву кешью',['гинкго']='дереву гинкго',
                ['авокадо']='дереву авокадо',['сагуаро']='кактусу сагуаро'}
local function memorial_action(raw)
    if raw=='were horribly mutilated by' or raw=='was horribly mutilated by' then return 'зверски уродуют' end
    if raw=='were added to a grotesque pillar by' then return 'вмуровывают в чудовищную колонну' end
    if raw=='were added to a grisly mound by' then return 'складывают в страшную груду' end
    if raw=='were added to a gruesome sculpture by' then return 'используют для создания жуткой скульптуры' end
    local tree,rope=raw:match('^were hung from an? (.+) on (.+) верёвкаs by$')
    local multiple=tree~=nil
    if not multiple then tree,rope=raw:match('^was hung from an? (.+) on an? (.+) верёвка by$') end
    if supports[tree] and G.cases[rope] then
        return 'подвешивают к '..supports[tree]..(multiple and ' на верёвках из ' or ' на верёвке из ')..G.inflect(rope,2)
    end
    if tree and G.cases[tree] then
        local animal,fiber=rope:match('^(.+) ([^ ]+)$')
        local material=({['кожаный']='кожи',['шёлковый']='шёлка'})[fiber]
        if material and G.cases[animal] then
            return 'подвешивают к '..G.inflect(tree,3)..(multiple and ' на верёвках из ' or ' на верёвке из ')..
                material..' '..G.inflect(animal,2)
        end
    end
    if tree and G.cases[tree] and G.cases[rope] then
        return 'подвешивают на '..G.inflect(tree,6)..(multiple and ' на верёвках из ' or ' на верёвке из ')..G.inflect(rope,2)
    end
    local material,weapon=raw:match('^were impaled on (.+) ([^ ]+) by$')
    if not weapon then material,weapon=raw:match('^was impaled on an? (.+) ([^ ]+) by$') end
    local gender=({['пики']=4,['копья']=4,['пику']=2,['пика']=2,['копьё']=3})[weapon]
    if gender and not material:find('[a-zA-Z]') then
        if weapon=='пика' then weapon='пику' end
        local label=G.material_name(material,weapon,gender)
        if gender==2 then label=label:gsub('ая пику$','ую пику') end
        return 'насаживают на '..label
    end
end
local function groups_of_figures(p,journal)
    local n=#p
    if n<6 or p[1].link>=0 then return end
    if shape(p,-1,6,-1,0,-1,1) and dated(p) then
        if p[5].new=='и others — в' then
            if p[3].new=='добавляет в жуткий столб тела:' then
                local name=person_case(p[4],2,journal)
                if not name then return end
                p[1].new=p[1].new..' члены сообщества'
                quote(p[2])
                p[3].new='вмуровывают в жуткую колонну тело'
                p[4].new=name
                p[5].new='и тела других погибших в'
                return
            end
            local verb,pikes=p[3].new:match('^(насажива[ею]т) на (.+) тела:$')
            local main=verb or p[3].new:match('^(зверски уроду[ею]т) тела:$')
            local name=main and person_case(p[4],2,journal)
            if not name then return end
            p[3].new=main..' тела'
            p[4].new=name
            p[5].new='и других погибших'..(pikes and ' на '..pikes or '')..' в'
        elseif p[3].new:find('^вмуровыва[ею]т тела$') and p[5].new=='и othersа в жуткую скульптуру в' then
            p[5].new='и других погибших в жуткую скульптуру в'
        end
        return
    end
    if n>=11 and dated(p) and p[2].kind==0 and p[3].link<0 and p[3].new=='toppled the government of'
        and p[4].kind==0 and p[5].link<0 and p[5].new=='of' and p[6].kind==6 and p[7].link<0
        and p[7].new=='and assumed control in' and p[8].kind==1 and p[9].link<0 and p[9].new=='The support of'
        and p[n].link<0 and p[n].new=='was crucial to the coup.'
        and (n==11 and p[10].kind==0 or figures(p,10,n-1)) then
        p[3].new='свергает правительство, которое возглавляет'
        p[5].new='из сообщества'
        quote(p[6],',')
        p[7].new='и захватывает власть в поселении'
        quote(p[8],'.')
        if n==11 then
            p[9].new='Решающую роль в перевороте играет'
            p[10].new=bare(p[10].new)..'.'
            p[n].new=''
        else
            p[9].new='Переворот поддерживают'
            p[n].new='Их помощь решает исход переворота.'
        end
        return
    end
    if p[n-3].link>=0 or p[n-2].kind~=6 or p[n-1].link>=0 or p[n-1].new~='in' or p[n].kind~=1 then return end
    local day,what=split_date(p[1].new)
    if what~='the bodies of' and what~='the body of' then return end
    local many=what=='the bodies of'
    local raw=p[n-3].new
    if many and n>=10 and raw=='by' and p[n-4].kind==7 and p[n-5].link<0
        and p[n-5].new=='were flayed and the skin stretched over' and figures(p,2,n-6) then
        p[1].new=day..' с погибших снимают кожу. Среди них —'
        p[n-5].new='Кожу натягивают на здание'
        quote(p[n-4],'.')
        p[n-3].new='Это делают члены сообщества'
        quote(p[n-2])
        p[n-1].new='в поселении'
        quote(p[n],'.')
        return
    end
    if n==6 and many then
        raw=raw:match('^and others (.+)$')
        if not raw then return end
    end
    local act=memorial_action(raw)
    if not act then return end
    if n==6 and p[2].kind==0 then
        local name=person_case(p[2],2,journal)
        if name then
            p[1].new=day..' тело'
            p[2].new=name
            p[3].new=(many and 'и тела других погибших ' or '')..act..' члены сообщества'
        else
            p[1].new=day..(many and ' тела погибших ' or ' тело погибшего существа ')..act..
                (many and '. Среди погибших —' or '. Имя погибшего существа —')
            p[2].new=bare(p[2].new)..'.'
            p[3].new='Это делают члены сообщества'
        end
    elseif many and figures(p,2,n-4) then
        p[1].new=day..' тела погибших '..act..'. Среди погибших —'
        p[n-3].new='Это делают члены сообщества'
    else return end
    quote(p[n-2])
    p[n-1].new='в поселении'
    quote(p[n],'.')
end
local function previous_journey(p)
    if shape(p,-1,0,-1,1,-1) then
        if p[5].new=='in order to pursue scholarship.' and G.trim(p[3].raw)=='перебирается в «study» в' then
            local stamp=p[1].new:match('^(.+) сообщество$')
            if not stamp or not dated(p,stamp) then return end
            p[1].new=stamp
            p[2].new=bare(p[2].new)
            p[3].new='поселяется в'
            p[4].new=bare(p[4].new)..','
            p[5].new='чтобы заняться наукой.'
            return true
        elseif dated(p) and p[3].new=='посещает' and p[5].new=='on a pilgrimage.' then
            p[3].new='во время паломничества посещает поселение'
            quote(p[4],'.')
            p[5].new=''
            return true
        end
    elseif shape(p,-1,'artifact',-1,7,-1,1,-1,0) and dated(p)
        and p[3].new=='остаётся на хранении в местности' and p[5].new=='in' and p[7].new=='by' then
        p[3].new='остаётся на хранении в здании'
        p[5].new='в поселении'
        quote(p[6],'.')
        p[7].new='На хранение передаёт'
        return true
    end
end
local function disguise(p)
    if not dated(p) then return end
    if shape(p,-1,0,-1,0,-1,1) and p[5].new=='ради сведений в' then
        local alias,org=p[3].new:match('^под именем «([^«»"]+) of ([^«»"]+)» заводит мнимую дружбу с$')
        if alias and not (alias..org):find('[a-zA-Z]') then
            p[3].new='под именем «'..alias..' из сообщества "'..org..'"» заводит мнимую дружбу с'
        end
        return
    elseif shape(p,-1,0,-1,6,-1) and p[3].new=='убеждает' then
        local who,alias,org=p[5].new:match('^будто (он[ао]?) — «([^«»"]+) of ([^«»"]+)»%.$')
        if not alias or (alias..org):find('[a-zA-Z]') then return end
        local group=bare(p[4].new)
        if group=='Яркие Пауков' and org=='Яркие Пауки' then group=org end
        p[3].new='убеждает членов сообщества'
        p[4].new='«'..group..'»,'
        p[5].new='будто '..who..' — «'..alias..' из сообщества "'..org..'"».'
        return
    end
    if shape(p,-1,0,-1,0,-1,1) and p[3].new:find('false friendship with$',1) then
        local mask=p[3].new:match('^(под личиной «[^«»]+»), основывает сообщество «false friendship with$')
        local goal='Место основания — «order to extract information» в'
        local second=p[5].new:match('^(под личиной «[^«»]+»), »%. '..goal..'$')
        if not mask or not (second or p[5].new==goal) then return end
        local who=bare(p[4].new):gsub('»$','')
        local target=displayed_person(who,3)
        p[3].new=mask..', втирается в доверие к'..(target and '' or ' персонажу по имени')
        p[4].new=(target or who)..','
        p[5].new=(second and 'тоже '..second..', ' or '')..'чтобы выведать тайны в'
        return
    end
    if shape(p,-1,0,-1) then
        local name=p[3].new:match('^assumed the identity "([^"]+)"%.$')
        if name then p[3].new='начинает действовать под именем «'..name..'».' end
        return
    end
    if not shape(p,-1,0,-1,6,-1) or p[3].new~='fooled' then return end
    local who,alias,home=p[5].new:match('^into believing ([a-z]+) was "the ([^"]-) of ([^"]+)"%.$')
    if not home or (who~='he' and who~='she' and who~='it') then return end
    local race,description=alias:match('^(.-) the (.+)$')
    local job,name=(description or alias):match('^(.-) ([А-ЯЁ].+)$')
    if not job or ((race or '')..job):find('[a-zA-Z]') then return end
    job=G.uncap(job)
    if job=='наёмники' then job='наёмник' end
    if job=='охотник на монстров' then job='истребитель чудовищ' end
    local creature,role=race and G.inflect(race,4),G.inflect(job,4)
    if (race and race==creature) or role==job then return end
    p[3].new='обманывает членов сообщества'
    quote(p[4],who=='it' and ',' or '.')
    local intro=who=='it' and 'выдавая себя за ' or 'Они принимают '..(who=='he' and 'его' or 'её')..' за '
    p[5].new=intro..(creature or role)..' по имени '..name..
        (creature and ', '..role or '')..' из сообщества «'..home..'».'
end
-- A figure that no longer has a page can still have an indexed -1
-- reference. A complete birth record can even lack both parents' pages.
-- Keep both names and the original target IDs.
local function figure_slot(v)
    return v.link>=0 and (v.kind==0 or (v.kind==-1 and v.id and v.id>=0))
end
local function family(p)
    if (#p~=4 and (#p~=5 or p[5].link>=0)) or p[1].link>=0 or p[3].link>=0 or p[3].new~='и'
        or not figure_slot(p[2]) or not figure_slot(p[4]) then return end
    local name,race,year,who,birth=p[1].new:match('^(.-) was an? (.+) born in (%d+)%. (%a+) was the (.-) of$')
    if not name then
        name,race,year,who,birth=p[1].new:match('^(.-) — ([^,]+), родом из (%d+)а%. (%a+) was the (.-) of$')
    end
    if who~='He' and who~='She' then return end
    local intro=G.figure_intro(name,race,year)
    if not intro then return end
    local female=who=='She'
    if birth~=(female and 'daughter' or 'son') and birth~=(female and 'дочь' or 'сын') then
        if not birth:match(female and '^[а-нр-яёоп]+ дочь$' or '^[а-нр-яёоп]+ сын$') then return end
        intro=intro..(female and 'Она ' or 'Он ')..birth..' в семье. '
    end
    p[1].new=intro..(female and 'Её' or 'Его')..' родители —'
end
local interests={
    ['music after a performance']='общей любви к музыке',
    ['poetry after a performance']='общей любви к поэзии',
    ['engineering after a scholarly lecture']='общему увлечению инженерным делом',
    ['philosophy after a scholarly lecture']='общему увлечению философией',
    ['natural history after a scholarly lecture']='общему увлечению естествознанием',
    ['geography after a scholarly lecture']='общему увлечению географией',
    ['mathematics after a scholarly lecture']='общему увлечению математикой',
    ['astronomy after a scholarly lecture']='общему увлечению астрономией',
    ['medicine after a scholarly lecture']='общему увлечению медициной',
}
local function relationships(p,journal)
    if not dated(p) then return end
    if shape(p,-1,0,-1,0,-1,1) and p[3].new=='и' then
        local event=p[5].new:match('^became friends due to a shared interest in (.+) in$')
        if not interests[event] then return end
        p[1].new=p[1].new..' благодаря '..interests[event]
        local occasion=event:find('performance$') and 'выступления' or 'научной лекции'
        p[5].new='становятся друзьями после '..occasion..' в поселении'
        quote(p[6],'.')
        return
    end
    if (#p~=4 and #p~=5) or p[3].link>=0 then return end
    if (p[2].kind~=0 and p[4].kind~=0) or not figure_slot(p[2]) or not figure_slot(p[4]) then return end
    if #p==4 and p[3].new=='became infatuated with' then
        local name=p[4].kind==0 and person_case(p[4],4,journal) or displayed_person(p[4].new,4)
        if not name then p[3].new='влюбляется. Предмет любви —' return end
        p[3].new=name:find('^[ВФвф][бвгджзйклмнпрстфхцчшщ]') and 'влюбляется во' or 'влюбляется в'
        p[4].new=name..'.'
    elseif #p==5 and p[3].new=='и' and p[5].link<0 then
        local event=G.terms.bond['{1} and {2} '..p[5].new]
        local ending=event and event:match('^{1} и {2} (.+)$')
        if ending then p[5].new=ending end
    elseif #p==5 and p[4].kind==0 and p[5].link<0 then
        local reason,verb,index
        if p[3].new=='held a deep hatred of' then
            verb,index='испытывает глубокую ненависть к',3
            if p[5].new=='due to persecution.' then reason='из-за преследований.'
            elseif p[5].new=='due to religious persecution.' then reason='из-за религиозных гонений.' end
        elseif p[3].new=='taught' and p[5].new=='тайны жизни и смерти.' then
            verb,index,reason='открывает',3,p[5].new
        elseif p[3].new=='formed a grudge against' and p[5].new=="over the latter's romantic relationship." then
            verb,index,reason='таит обиду на',4,'из-за любовной связи.'
        end
        if not reason then return end
        local target=person_case(p[4],index,journal)
        p[3].new=verb..(target and '' or (index==3 and ' существу по имени' or ' существо по имени'))
        if target then p[4].new=target end
        p[5].new=reason
    elseif #p==4 and (p[3].new=='married' or p[3].new=='divorced') then
        local marriage=p[3].new=='married'
        local spouse=journal and p[4].kind==0 and journal:linked_person(p[4],5)
        if spouse then
            p[3].new=marriage and 'вступает в брак с' or 'разводится с'
            p[4].new=spouse..'.'
        else
            p[1].new=p[1].new..(marriage and ' вступают в брак' or ' разводятся')
            p[3].new='и'
        end
    end
end
local function support(p)
    local n=#p
    if p[n].new~='in war if the latter did likewise.' then return end
    local stamp,tail=split_date(p[1].new)
    local promise='поклялись поддержать сообщество'
    if shape(p,-1,6,-1) and tail=='several groups swore to support' then
        p[1].new=stamp..' несколько сообществ '..promise
    elseif shape(p,-1,6,-1,6,-1) and p[3].new=='swore to support' then
        if tail=='several groups, including' then
            p[1].new=stamp..' несколько сообществ, в том числе'
            quote(p[2],',')
        elseif dated(p) then
            p[1].new=p[1].new..' сообщество'
            quote(p[2])
            promise='поклялось поддержать сообщество'
        else return end
        p[3].new=promise
    elseif shape(p,-1,6,-1,6,-1,6,-1) and dated(p) and p[3].new=='и' and p[5].new=='swore to support' then
        p[1].new=p[1].new..' сообщества'
        quote(p[2])
        quote(p[4])
        p[5].new=promise
    else return end
    quote(p[n-1])
    p[n].new='в войне при условии взаимной поддержки.'
end
local offences={
    embezzlement='растрату',theft='кражу',bribery='взяточничество',
    treason='измену',espionage='шпионаж',
    ['attempted theft']='попытку кражи',['attempted kidnapping']='попытку похищения',
}
local sentence_length={
    one='один год',two='два года',three='три года',four='четыре года',five='пять лет',
    six='шесть лет',seven='семь лет',eight='восемь лет',nine='девять лет',ten='десять лет',
}
local function courts(p)
    if shape(p,-1,6,-1,0,-1) and p[1].new:find(' суд в$')
       and p[3].new=='осуждает due to ongoing surveillance as the plot unfolded,'
       and p[5].new:find('^за .+ и отправляет в тюрьму на срок в %d+ лет%.$') then
        p[3].new='по итогам постоянного наблюдения за заговорщиками осуждает'
        return
    end
    if dated(p) and shape(p,-1,0,-1,6,-1,0,0,-1) and p[3].new=='was recognized and arrested by'
        and p[5].new=='Despite the interrogation by' and p[8].new=='отказался давать показания и был отпущен.' then
        p[3].new='попадает под арест после опознания властями сообщества'
        quote(p[4],'.')
        p[5].new='Хотя допрос ведёт'
        p[8].new='отказывается давать показания и выходит на свободу.'
        return
    end
    -- An interrogation can follow in the same paragraph. Only detach
    -- that suffix from the matching view if the accused is repeated.
    if #p>=6 and p[3].new:find('^was convicted of ') then
        local k=p[5].kind==0 and 5 or 6
        if not p[k+1] or p[k].kind~=0 or p[k].id~=p[2].id or p[k+1].link>=0 then return end
        local silent=#p==k+1 and p[k+1].new=='на допросе ничего не выдаёт.'
        local named=(#p==k+2 or (#p==k+3 and p[k+3].link<0 and p[k+3].new==''))
            and p[k+2].kind==0 and p[k+1].new=='на допросе называет сообщника. Это'
        if not silent and not named then return end
        p={table.unpack(p,1,k-1)}
    end
    if not (shape(p,-1,0,-1,6) or shape(p,-1,0,-1,6,-1)) then return end
    local stamp,lead=split_date(p[1].new)
    local confession=lead=='after being recognized and arrested,' and
        p[3].new=='confessed and was convicted of embezzlement by'
    if not confession and not dated(p) and not p[1].new:find(' года благодаря постоянному наблюдению за ходом заговора$') then return end
    local offence=confession and 'растрату' or offences[p[3].new:match('^was convicted of (.+) by$')]
    if not offence then return end
    if #p==5 and p[5].new=='и sentenced to death.' and not confession then
        p[3].new='предстаёт перед судом сообщества'
        p[5].new='Приговор за '..offence..' — смертная казнь.'
    elseif #p==5 then
        local years=sentence_length[p[5].new:match('^и imprisoned for a term of ([a-z]+) years?%.$')]
        if not years then return end
        if confession then
            p[1].new=stamp..' после опознания и ареста'
            p[3].new='признаётся в растрате и предстаёт перед судом сообщества'
            p[5].new='Суд назначает '..years..' заключения.'
        else
            p[3].new='предстаёт перед судом сообщества'
            p[5].new='Приговор за '..offence..' — '..years..' заключения.'
        end
    elseif not confession then
        p[3].new='получает обвинительный приговор за '..offence..'. Его выносит суд сообщества'
    else return end
    quote(p[4],'.')
end
local function relations(p)
    support(p)
    if not dated(p) then return end
    if shape(p,-1,0,-1,6) then
        if p[3].new=='became an enemy of' then p[3].new='становится врагом сообщества'
        elseif p[3].new=='became a member of' then p[3].new='вступает в сообщество'
        elseif p[3].new=='was imprisoned by' then p[3].new='попадает в плен к сообществу'
        elseif p[3].new=='escaped from the prisons of' then p[3].new='сбегает из тюрьмы сообщества'
        elseif p[3].new=='escaped from the slavery of' then p[3].new='бежит из рабства в сообществе'
        elseif p[3].new=='left' then p[3].new='покидает сообщество'
        elseif p[3].new=='began embezzling funds as the связной of' then
            p[3].new='начинает присваивать деньги, занимая должность связного в сообществе'
        else return end
        quote(p[4],'.')
    elseif shape(p,-1,6,-1,6) then
        if p[3].new=='accepted an offer of peace from' then
            p[3].new='принимает предложение мира от сообщества'
        elseif p[3].new=='rejected an offer of peace from' then
            p[3].new='отклоняет предложение мира от сообщества'
        else return end
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        quote(p[4],'.')
    end
end
local function known_office(raw)
    if not raw or raw:find('[«»".]') then return end
    local name=G.legend_office(raw)
    if name and not name:find('[a-zA-Z]') then return name end
end
-- The meeting following a plot repeats the instigator and the target.
-- Leave the repetition linked, including a go-between if one is named.
local feelings={
    ["'s недостаток страха к"]={'не боится',2},
    ["'s недоверие к"]={'не доверяет',3},
    ["'s ненависть к"]={'ненавидит',4},
}
local function reservations(p,i)
    local n=#p
    local reaction,lead,subject,poss,target,tail=table.unpack(p,i-3,i+2)
    local form=feelings[poss.new]
    if not form or not target or subject.kind~=0 or target.kind~=0 or reaction.kind~=0
        or subject.id~=reaction.id or lead.link>=0 then return end
    if tail and (i+2~=n or tail.link>=0 or tail.new~='и усилия окружающих союзников, чтобы остановить заговор.') then return end
    local who=person_case(target,form[2])
    if not who then return end
    local start=lead.new
        :gsub('^слишком боялся, чтобы не подчиниться, несмотря на$','из страха не решается ослушаться. При этом')
        :gsub(', несмотря на не боясь в тот момент and$',', хотя в этот момент не испытывает страха.')
        :gsub(', несмотря на уважая закон and$',', хотя уважает закон.')
        :gsub(', несмотря на$',', хотя')
    if start==lead.new then return end
    lead.new=start
    poss.new=form[1]
    target.new=who..(tail and ',' or '.')
    if tail then tail.new='а союзники пытаются помешать заговору.' end
end
local function meeting(p,first)
    if not p[first+2] or p[first].kind~=0 or p[first+1].link>=0 or p[first+2].kind~=0 then return end
    local link=p[first+1]
    if link.new=='встретился' then link.new='проводит встречу. Собеседник —' end
    for i=first+3,#p do
        if p[i].link<0 then
            p[i].new=p[i].new:gsub('^отверг закон и охотно согласился','пренебрегает законом и охотно соглашается')
                :gsub('^поддался тщеславию','поддаётся тщеславию')
                :gsub('^принято в восхищении властью%.$','соглашается под впечатлением от чужого могущества.')
                :gsub('несмотря на будучи незатронутым комментариями and усилия окружающих союзников, чтобы остановить заговор%.$',
                    'хотя лесть не производит впечатления, а союзники пытаются помешать заговору.')
                :gsub('несмотря на не боясь and усилия окружающих союзников, чтобы остановить заговор%.$',
                    'хотя не испытывает страха, а союзники пытаются помешать заговору.')
                :gsub('несмотря на уважая закон and усилия окружающих союзников, чтобы остановить заговор%.$',
                    'хотя уважает закон, а союзники пытаются помешать заговору.')
                :gsub('несмотря на усилия окружающих союзников, чтобы остановить заговор%.','несмотря на попытки союзников помешать заговору.')
                :gsub('несмотря на не боясь в тот момент%.','несмотря на отсутствие страха в тот момент.')
            if feelings[p[i].new] then reservations(p,i) end
        end
    end
end
local function instigator(p,i)
    if not p[i+1] or p[i].link>=0 or p[i].new~='under the influence of' or p[i+1].kind~=0 then return end
    local via=p[i+2] and p[i+2].link<0 and p[i+2].new=='via'
    if via and (not p[i+3] or p[i+3].kind~=0) then return end
    p[i].new='К этому подстрекает'
    p[i+1].new=bare(p[i+1].new)..'.'
    if via then
        p[i+2].new='Посредник —'
        p[i+3].new=bare(p[i+3].new)..'.'
    end
    meeting(p,i+(via and 4 or 2))
    return true
end
local function assignment(p,journal)
    if not dated(p) or #p<6 or p[2].kind~=0 or p[3].link>=0 then return end
    local action=p[3].new
    if (action=='коррумпирован товарищ по оружию' or action=='склоняет к сговору товарищ по оружию')
        and shape(p,-1,0,-1,0,-1,1,0,-1,0,-1,0,-1,0,-1)
        and (p[5].new=='для того, чтобы найти исполнителей своих коварных планов в'
            or p[5].new=='чтобы найти исполнителей своих замыслов в') and p[8].new=='встретился'
        and p[10].new=='В ход идут угрозы.' and p[12].new=='выполнил из страха перед'
        and p[14].new=='несмотря на не боясь в тот момент and уважая закон and усилия окружающих союзников, чтобы остановить заговор.'
        and p[2].id==p[7].id and p[7].id==p[13].id and p[4].id==p[9].id and p[9].id==p[11].id then
        local friend=person_case(p[4],4,journal)
        local leader=person_case(p[13],5,journal)
        if not friend or not leader then return end
        p[3].new='вовлекает в заговор товарища по оружию'
        p[4].new=friend..','
        p[5].new='чтобы найти исполнителей своих замыслов в поселении'
        quote(p[6],'.')
        meeting(p,7)
        p[12].new='подчиняется из страха перед'
        p[13].new=leader..','
        p[14].new='хотя в этот момент не испытывает страха и уважает закон, а союзники пытаются помешать заговору.'
    elseif (action=='plotted to assassinate' or action=='plotted to abduct') and p[4].kind==0 then
        if (shape(p,-1,0,-1,0,-1,0,-1) or shape(p,-1,0,-1,0,-1,0,-1,0))
            and p[5].new=='approached by' and p[7].new=='to handle the matter directly or through another party'..
                (#p==8 and ' via' or '.') then
            p[5].new='С таким предложением обращается'
            p[6].new=bare(p[6].new)..'.'
            p[7].new='Дело можно выполнить лично или поручить другому.'..(#p==8 and ' Предложение передаёт' or '')
        elseif not instigator(p,5) then return end
        p[3].new=action=='plotted to assassinate' and 'замышляет убийство. Цель —' or 'замышляет похищение. Цель —'
        p[4].new=bare(p[4].new)..'.'
    elseif action=='plotted to infiltrate' and shape(p,-1,0,-1,6,-1,0)
        and p[5].new=='in order to prepare a coup under the influence of' then
        p[3].new='замышляет проникнуть в ряды сообщества'
        quote(p[4],',')
        p[5].new='чтобы подготовить переворот. К этому подстрекает'
    elseif action=='promised' and shape(p,-1,0,-1,0,-1,6,-1,0) and p[5].new=='a position in'
        and instigator(p,7) then
        local who=person_case(p[4],3,journal)
        p[3].new=who and 'обещает' or 'даёт обещание. Его получает'
        p[4].new=who or bare(p[4].new)..'.'
        p[5].new=who and 'должность в сообществе' or 'Обещана должность в сообществе'
        quote(p[6],'.')
    end
end
local function false_charges(p,journal)
    if not dated(p) or #p<6 or p[2].kind~=0 or p[3].link>=0 then return end
    local action=p[3].new
    if (action=='attempted to frame' or action=='plotted to frame') and p[4].kind==0 and p[5].link<0
        and p[5].new=='for treason by fooling' and p[6].kind==0 then
        local tries=action=='attempted to frame'
        if tries then
            if not shape(p,-1,0,-1,0,-1,0,-1,6,-1) or p[7].new~='и' or
                p[9].new~='сфабрикованными доказательствами, но из этого ничего не вышло.' then return end
            p[5].new='Поддельным уликам не верят ни'
            p[6].new=bare(p[6].new)..','
            p[7].new='ни сообщество'
            quote(p[8],'.')
            p[9].new=''
        else
            if #p~=6 and not instigator(p,7) then return end
            local witness=person_case(p[6],4,journal)
            p[5].new=witness and 'Для этого нужно обмануть' or 'Обману должен поверить свидетель по имени'
            p[6].new=(witness or bare(p[6].new))..'.'
        end
        local victim=person_case(p[4],4,journal)
        p[3].new=(tries and 'пытается' or 'замышляет')..(victim and ' ложно обвинить в измене' or ' сфабриковать обвинение в измене. Цель —')
        p[4].new=(victim or bare(p[4].new))..'.'
    elseif action=='was wrongfully convicted of treason by' then
        if (shape(p,-1,0,-1,6,-1,0,-1,0,-1) or shape(p,-1,0,-1,6,-1,0,-1,0,-1,0,-1))
            and p[5].new=='after' and p[7].new=='fooled' then
            local ordered=#p==11
            if ordered then
                if p[9].new~='with fabricated evidence at the behest of' or p[11].new~='и sentenced to death.' then return end
                p[10].new=bare(p[10].new)..'.'
                p[11].new=''
            elseif p[9].new~='with fabricated evidence and sentenced to death.' then return end
            p[5].new='До этого поддельные улики предъявляет'
            p[6].new=bare(p[6].new)..'.'
            local witness=person_case(p[8],4,journal)
            p[7].new=witness and 'Поддельные улики вводят в заблуждение' or 'Уликам верит'
            p[8].new=(witness or bare(p[8].new))..'.'
            p[9].new=ordered and 'Поручение даёт' or ''
        elseif shape(p,-1,0,-1,6,-1,0,-1) and p[5].new=='and the corrupt' and p[7].new=='и sentenced to death.' then
            local corrupt=person_case(p[6],2,journal)
            p[5].new=corrupt and 'Это происходит из-за продажности' or 'В деле замешан продажный чиновник по имени'
            p[6].new=(corrupt or bare(p[6].new))..'.'
            p[7].new=''
        else return end
        p[3].new='получает смертный приговор по ложному обвинению в измене. Приговор выносит суд сообщества'
        quote(p[4],'.')
    end
end
local function administration(p,journal)
    local n=#p
    if shape(p,-1,6,-1,6,-1,0) and dated(p) and p[5].new=='under the leadership of'
        and (p[3].new=='began operating at the direction of' or p[3].new=='fully incorporated into') then
        local who=person_case(p[6],2,journal)
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new=p[3].new=='fully incorporated into' and 'полностью входит в состав сообщества'
            or 'начинает действовать по указанию сообщества'
        quote(p[4],who and '' or '.')
        p[5].new=who and 'под руководством' or 'Во главе стоит'
        if who then p[6].new=who..'.' end
        return
    end
    -- Some accounts end at the site. Others give the name of the
    -- replacement government on a final entity link.
    local site=p[n].kind==6 and n-2 or n
    if (shape(p,-1,6,-1,6,-1,0,-1,1,-1,6) or shape(p,-1,6,-1,6,-1,0,-1,1) or
        ((shape(p,-1,6,-1,6,-1,6,-1,0,-1,1,-1,6) or shape(p,-1,6,-1,6,-1,6,-1,0,-1,1))
            and (p[5].new=='of' or p[5].new=='из'))) and dated(p)
        and defeated[p[3].new] and placed[p[site-3].new]
        and (p[site-1].new=='in charge of' or p[site-1].new=='во главе')
        and (site==n or government[p[n-1].new]) then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new=site==8 and 'побеждает сообщество' or 'побеждает группу'
        quote(p[4])
        if site==10 then
            p[5].new='из сообщества'
            quote(p[6])
        end
        local who=person_case(p[site-2],4,journal)
        p[site-3].new=who and 'и назначает' or 'и меняет власть. По решению победителей'
        if who then p[site-2].new=who end
        p[site-1].new=who and 'главой поселения' or 'возглавляет поселение'
        quote(p[site],'.')
        if site<n then
            p[n-1].new='Новое правительство получает название'
            quote(p[n],'.')
        end
        return
    end
    if dated(p) and shape(p,-1,0,-1,0,-1) and p[3].new=='recognized' and
        p[5].new=='as a capable and connected lieutenant with more autonomy to act on plots in the web of intrigue.' then
        local who=person_case(p[4],2,journal)
        p[3].new='признаёт способности и обширные связи'..(who and '' or ' помощника по имени')
        p[4].new=(who or bare(p[4].new))..'.'
        p[5].new='Теперь у помощника больше свободы в ведении интриг.'
        return
    end
    if dated(p) and (shape(p,-1,0,-1,0,0,-1,0,-1,0,-1) or shape(p,-1,0,-1,0,0,-1,0,-1,6,0,-1)
        or (shape(p,-1,0,-1,0,0,-1,0,-1,6,-1) and p[10].new=='План сработал.'))
        -- Intrigue may already have inflected the other participant and
        -- rewritten the following meeting. The transfer has its own key.
        and p[3].raw=='began passing a portion of corruptly-obtained funds to' then
        local who=person_case(p[4],3,journal)
        p[3].new='начинает передавать часть незаконно полученных денег'..(who and '' or '. Получатель —')
        if who then p[4].new=who..'.' end
        meeting(p,5)
        return
    end
    if shape(p,-1,6,-1) then
        if dated(p) then
            local office=known_office(p[3].new:match('^created the position of (.+) as a matter of course%.$'))
            if not office then return end
            p[1].new=p[1].new..' сообщество'
            quote(p[2])
            p[3].new='в обычном порядке учреждает должность «'..office..'».'
            return
        end
        local stamp,lead=split_date(p[1].new)
        if lead~='members of' then return end
        local role=known_office(p[3].new:match('^collaborated to create the position of (.+)%.$'))
        if not role then return end
        p[1].new=stamp..' члены сообщества'
        quote(p[2])
        p[3].new='общими усилиями учреждают должность «'..role..'».'
        return
    end
    if #p<4 or not dated(p) or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=6 then return end
    local bribe=p[3].new:match('^began accepting bribes in exchange for leniency as the (.+) of$')
    local title=bribe or p[3].new:match('^began embezzling funds as the (.+) of$')
    local office=known_office(title)
    if not office or (#p>4 and not instigator(p,5)) then return end
    p[3].new=(bribe and 'начинает за взятки смягчать наказания' or 'начинает присваивать казённые деньги')..
        ', занимая должность «'..office..'» в сообществе'
    quote(p[4],'.')
end
local function leadership(p)
    if not dated(p) then return end
    if shape(p,-1,0,-1,6) then
        local former=known_office(p[3].new:match('^ceased to be the (.+) of$'))
        if former then
            p[3].new='оставляет должность «'..former..'» в сообществе'
            quote(p[4],'.')
            return
        end
        local title=p[3].new:match('^became the (.+) of$') or p[3].new:match('^became an? (.+) of$')
        if title=='master' then
            p[3].new='возглавляет сообщество'
        else
            local word=known_office(title)
            if not word then return end
            p[3].new=G.offices.accession(word)..' в сообществе'
        end
        quote(p[4],'.')
    elseif shape(p,-1,0,-1,6,-1) and p[3].new=='of' then
        local ending=p[5].new
        local raw=ending:match('^created the position of (.+) as a matter of course%.$')
        local why='в обычном порядке учреждает должность'
        if not raw then
            raw=ending:match('^created the position of (.+), pushed by a wave of popular support%.$')
            why='при широкой народной поддержке учреждает должность'
        end
        if not raw then
            raw=ending:match('^created the position of (.+) through force of argument%.$')
            why='силой убеждения добивается введения должности'
        end
        if not raw then
            raw=ending:match('^compelled the creation of the position of (.+) with threats of violence%.$')
            why='угрозами расправы добивается введения должности'
        end
        local title=known_office(raw)
        if not title then return end
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new=why..' «'..title..'».'
    end
end
-- The native dictionary may translate individual words of an honour.
-- Match both the rank and the skill before replacing either of them.
local honours={
    crossbow={
        reason='за умелую стрельбу из арбалета.',
        titles={
            ['Арбалет носитель']='арбалетчик',['Crossbow Bearer']='арбалетчик',
            ['Арбалет Мастер']='мастер арбалета',['Crossbow Master']='мастер арбалета',
        },
    },
    sword={
        reason='за умелое владение мечом.',
        titles={['Клинок Искусный']='искусный мечник',['Sword Adept']='искусный мечник'},
    },
}
local function appointments(p)
    local n=#p
    if dated(p) and shape(p,-1,0,-1,6) and p[3].new=='получает должность «Владыка» в beastsе of' then
        p[3].new='получает должность «'..G.legend_office('master of beasts')..'» в сообществе'
        quote(p[4],'.')
        return
    elseif dated(p) and shape(p,-1,0,-1,6,-1) and p[3].new=='на посту «Владыка» в beastsе of' then
        p[3].new='на посту повелителя зверей в сообществе'
        quote(p[4])
        return
    end
    local partial=n==7 and p[3].new=='получает должность «баронесса» в' and p[4].new:match('^(.+) Коалиция,е$')
    if dated(p) and shape(p,-1,0,-1,6,-1,0,-1) and (partial or p[3].new=='became the baroness of')
        and p[5].new=='appointed by' and p[7].new=='in fulfillment of a promise.' then
        if partial then
            if not partial:find('ой$') then return end
            p[4].new=partial:sub(1,-3)..'ая Коалиция'
        end
        p[3].new='становится баронессой сообщества'
        quote(p[4],'.')
        p[5].new='Её назначает'
        p[6].new=bare(p[6].new)..','
        p[7].new='сдержав своё обещание.'
        return
    end
    if n>=4 and p[n].kind==6 and p[n-1].link<0 and p[n-2].kind==0 and
        p[n-1].new=='получает должность «капитан» в guardе of' then
        p[n-1].new='получает должность «'..G.terms.occupation['captain of the guard']..'» в сообществе'
        quote(p[n],'.')
    end
    if shape(p,-1,0,-1,6,-1) then
        local title=p[3].new:match('^received the title of (.+) in$')
        local n=p[5].new:match('^after participating in (%d+) battles%.$')
        local skill=honours[p[5].new:match('^after attaining sufficient skill with the ([a-z]+)%.$')]
        if dated(p) and skill and skill.titles[title] then
            p[3].new='получает звание «'..skill.titles[title]..'» в сообществе'
            p[5].new=skill.reason
        elseif dated(p) and (title=='Солдат' or title=='Soldier')
            and p[5].new=='after attaining sufficient skill with a weapon or technique and serving in combat.' then
            p[3].new='получает звание «солдат» в сообществе'
            p[5].new='за боевой опыт и ратное мастерство.'
        elseif dated(p) and (title=='Молоток Искусный' or title=='Hammer Adept')
            and p[5].new=='after attaining sufficient skill with the hammer.' then
            p[3].new='получает звание «мастер боевого молота» в сообществе'
            p[5].new='за умение владеть боевым молотом.'
        elseif title=='Sergeant' and n then
            p[3].new='получает звание сержанта в ордене'
            p[5].new='после участия в '..n..' сражениях.'
        elseif title=='Spear Adept' and p[5].new=='after attaining sufficient skill with the spear.' then
            p[3].new='получает звание знатока копья в ордене'
            p[5].new='за высокий уровень владения копьём.'
        elseif p[3].new=='of' and p[5].new:find('^силой убеждения добивается введения должности') then
            p[3].new='из сообщества'
        else return end
        quote(p[4])
    elseif shape(p,-1,6,-1,0,-1) and p[3].new=='and sentenced to death»'
       and p[2].new:find('^«[^«»]+$') and p[5].new:find('^осуждают за ') then
        p[2].new=p[2].new..'»'
        p[3].new='судьи приговаривают к смерти'
        p[5].new=p[5].new:gsub('^осуждают ','')
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' then
        local lead,word=p[5].new:match('^символом ([a-z]+)а ([a-z ]+)%.$')
        local post=lead and G.legend_office(lead..' '..word)
        if not post or post:find('[a-zA-Z]') then return end
        quote(p[4])
        p[5].new='знаком должности «'..post..'».'
    end
end
local function groups(p)
    if dated(p) and shape(p,-1,0,-1,6) and p[3].new=='was enslaved by' then
        p[3].new='попадает в рабство к цивилизации'
        quote(p[4],'.')
    elseif dated(p) and shape(p,-1,6,-1) and p[3].new=='formed.' then
        p[1].new=p[1].new..' возникает сообщество'
        quote(p[2],'.')
        p[3].new=''
    elseif dated(p) and shape(p,-1,6,-1) and p[3].new=='dissolved after taking heavy losses in battle.' then
        p[1].new=p[1].new..' отряд'
        quote(p[2])
        p[3].new='распадается после тяжёлых потерь в бою.'
    elseif shape(p,-1,6,-1,6,-1,0) and p[5].new:match('^а? ?under the leadership of$') then
        if p[3].new=='полностью входит в' then
            local many=G.plural_group(p[2].new) or p[2].new:match('^[^ ]+[ыи]е ')
            p[3].new=many and 'полностью входят в состав объединения' or 'полностью входит в состав объединения'
            quote(p[4],'.')
        elseif p[3].new:find('действовать по указке',1,true) then
            p[4].new=p[4].new..(p[5].new:sub(1,1)=='а' and 'а.' or '.')
        else return end
        p[5].new='Руководитель —'
    elseif shape(p,-1,0,-1,6,-1,6,-1,1) and p[3].new=='preached to'
        and p[5].new=='urging love be shown to' and p[7].new=='at' then
        p[3].new='обращается с проповедью к общине'
        quote(p[4])
        p[5].new='и призывает проявить любовь к общине'
        quote(p[6],'.')
        p[7].new='Проповедь звучит в поселении'
    elseif shape(p,-1,6,-1,1,-1) and (p[3].new=='declared' or p[3].new=='объявил' or p[3].new=='объявляет')
        and (p[5].new=='to be a holy city.' or p[5].new=='быть священным городом.' or p[5].new=='священным городом.') then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='объявляет поселение'
        p[5].new='священным городом.'
    elseif shape(p,6,-1,0) then
        local world=p[2].new:match('^— человеческий наёмник группа from (.+) посвященный поклонению$')
        if world then
            p[2].new='— отряд наёмников из числа людей. Их родной мир — «'..world..'». Они почитают божество по имени'
        end
    elseif shape(p,6,-1,6) then
        local lead,world=p[2].new:match('^— (.+) from (.+) связано с$')
        local kind=({['гоблинский разносторонний наёмник компания']='отряд гоблинов-наёмников разного профиля',
                      ['существо наёмник группа']='группа наёмников'})[lead]
        if kind then
            p[2].new='— '..kind..' из мира «'..world..'». Группа связана с сообществом'
            quote(p[3],'.')
        end
    end
end

-- The first community sent the traders. The second received them at a
-- settlement. A subsequent report still refers to the traders, not the
-- settlement or the hosts. Capture only a complete known continuation.
local merchant_reports={}
for _,row in ipairs({
    {'The trade was highly profitable','Эта торговля принесла огромную выгоду','Торговля принесла большую прибыль'},
    {'They were greatly offended by the locals','Они были очень оскорблены поведением местных жителей','Местные жители сильно их оскорбили'},
    {'They reported irregularities with their goods','Они доложили о перебоях с поставками товаров','Они сообщили о проблемах с товаром'},
    {'They reported a seizure of goods','Они доложили о краже товаров','Они сообщили, что у них изъяли товары'},
    {'and suffered great hardships','и испытал большие трудности','и терпят большие лишения'},
    {'and were never heard from again','и никогда не слышал от вновь','и бесследно пропадают'},
}) do
    for _,text in ipairs(row) do merchant_reports[text]=row[3] end
end
local function merchants(p)
    if not shape(p,-1,6,-1,6,-1,1) and not shape(p,-1,6,-1,6,-1,1,-1) then return end
    local head,verb,at=G.trim(p[1].new),G.trim(p[3].new),G.trim(p[5].new)
    if at~='at' and at~='в' then return end
    local stamp,caravan
    if verb=='visited' or verb=='посетили' or verb=='посещают' then
        stamp=head:match('^(.+) merchants from$') or head:match('^(.+) купцы из$') or head:match('^(.+) торговцы из$')
    elseif #p==6 and (verb=='delivered tribute to' or verb=='дань доставлена' or verb=='доставляет дань') then
        stamp=head:match('^(.+) a caravan from$') or head:match('^(.+) караван из$')
        caravan=true
    end
    if not stamp then return end
    stamp=G.legend_when and G.legend_when(stamp) or stamp
    if not dated(p,stamp) then return end
    local report
    if p[7] then
        report=merchant_reports[G.trim(p[7].new):gsub('^%. *',''):gsub('%.$','')]
        if not report then return end
    end
    local stop=report and report:find('^и ') and '' or '.'
    if at=='at' then
        p[1].new=stamp..(caravan and ' караван из сообщества' or ' торговцы из сообщества')
        quote(p[2])
        p[3].new=caravan and 'доставляет дань общине' or 'посещают общину'
        quote(p[4])
        p[5].new='в поселении'
        quote(p[6],stop)
    else
        -- The full native template has already declined all three names.
        p[1].new=stamp..(caravan and ' караван из' or ' торговцы из')
        p[3].new=caravan and 'доставляет дань' or 'посещают'
        p[6].new=p[6].new:gsub('%.$','')..stop
    end
    if report then p[7].new=report..'.' end
    return true
end
local function trade(p)
    if shape(p,-1,0,-1,7,-1,1) and dated(p) and p[3].new=='проигрывается в заведении'
        and p[4].new:find('^«[^«»]+$') and p[5].new=='and went into debt» в' then
        p[3].new='проигрывается и влезает в долги в заведении'
        p[4].new=p[4].new..'»'
        p[5].new='в'
        return
    end
    if dated(p) and shape(p,-1,6,-1,6,-1,6,-1,1,-1)
        and (p[3].new=='secured tribute from' or p[3].new=='охраняемая дань от' or p[3].new=='добивается выплаты дани от')
        and (p[5].new=='of' or p[5].new=='из')
        and (p[7].new=='to be delivered from' or p[7].new=='чтобы быть доставленным из' or p[7].new=='которую должны доставлять из') then
        local season=p[9].new:match('^every ([^ .]+)%.$') or p[9].new:match('^каждые ([^ .]+)%.$')
        local when=({Spring='каждую весну',Summer='каждое лето',Autumn='каждую осень',Winter='каждую зиму',
            ['Весна']='каждую весну',['Лето']='каждое лето',['Осень']='каждую осень',['Зима']='каждую зиму'})[season]
        if not when then return end
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='обязало общину'
        quote(p[4])
        p[5].new='из государства'
        quote(p[6])
        p[7].new='платить дань. Её доставляют из поселения'
        quote(p[8])
        p[9].new=when..'.'
        return
    elseif dated(p) and shape(p,-1,0,-1) then
        local quality=G.terms.quality[p[3].new:match('^purchased (.+) equipment%.$')]
        if quality then p[3].new='покупает снаряжение '..quality..'.' end
        return
    elseif dated(p) and shape(p,-1,6,-1,0,-1) and p[5].new=='received.' then
        local quality=G.terms.quality[p[3].new:match('^purchased (.+) equipment, which$')]
        if not quality then return end
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='покупает снаряжение '..quality..'. Его получает'
        p[4].new=bare(p[4].new)..'.'
        p[5].new=''
        return
    end
    if #p<5 or p[2].kind~=0 or p[3].link>=0 or p[3].new~='of' or p[4].kind~=6 or p[5].link>=0 then return end
    if not p[5].new:find('торгуя на пути из',1,true) then return end
    p[3].new='из сообщества'
    quote(p[4])
    if p[8] and p[6].kind==1 and p[7].new=='в' and p[8].kind==1 then
        p[5].new=p[5].new:gsub(', торгуя на пути из$',', торгуя на пути из поселения')
        p[7].new='в поселение'
    end
    local q=p[#p]
    if q.link<0 then q.new=q.new:gsub('Товар — железо weapons%.','Товар — железное оружие.') end
end

local function expulsion(s)
    local start,what,place,stop=s:match('^(.-)Изгнание (.-) in (.-)([»%.]*)$')
    if not what or what=='' or place=='' then return end
    local opening=start:match('^«') or ''
    local n=G.trim(start:sub(#opening+1))
    local ordinal=n:match('^(%d+)th$') or n:match('^(%d+)st$') or n:match('^(%d+)nd$') or n:match('^(%d+)rd$')
    if ordinal then n=ordinal..'-е'
    elseif n=='Третий' then n='Третье'
    elseif n~='' and n:match('[ыо]й$') then n=n:sub(1,-3)..'ое'
    elseif n~='' then return end
    local head=n=='' and 'Изгнание' or n..' изгнание'
    return opening..head..' общины "'..what..'" в поселении '..place..stop
end
local victims={
    ['A thousand or more people']='не менее тысячи жителей',
    ['Five hundred or more people']='не менее пятисот жителей',
    ['A hundred or more people']='не менее ста жителей',
    ['Dozens of people']='десятки жителей',['Several people']='нескольких жителей',
    ['Hundreds of people']='сотни жителей',['Thousands of people']='тысячи жителей',
}
local temples={
    ['some sacred sites were desecrated.']='Часть святынь оскверняют.',
    ['several sacred sites were desecrated.']='Несколько святынь оскверняют.',
}
local companions={
    ['dozens of others']='десятки других жителей',['many others']='многие другие жители',
    ['a hundred or more others']='ещё как минимум сто жителей',['some others']='ещё несколько жителей',
    ['several others']='ещё несколько жителей',['hundreds of others']='сотни других жителей',
    ['a thousand or more others']='ещё как минимум тысяча жителей',
    ['five hundred or more others']='ещё как минимум пятьсот жителей',
}
local function persecution(p)
    if #p>=8 and p[2].kind==0 and p[3].new=='of' and p[4].kind==6
       and (p[5].new=='persecuted' or p[5].new=='устраивает гонения на')
       and p[6].kind==6 and (p[7].new=='in' or p[7].new=='в') and p[8].kind==1 then
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='устраивает гонения на общину'
        quote(p[6])
        if p[7].new=='in' then p[7].new='в поселении' end
    end
    local first
    for i,a in ipairs(p) do
        if a.kind==11 and a.new:find('Изгнание ',1,true) then a.new=expulsion(a.new) or a.new end
        if a.kind==11 then
            a.new=a.new:gsub('Тролль Rampage in ([^»]+)','набег тролля на поселение %1')
            a.new=a.new:gsub('«Кража of ([^«»]+) at ([^«»]+)»','«Кража артефакта %1 в поселении %2»')
        end
        if a.link<0 and (a.new=='устраивает гонения на' or a.new=='устраивает гонения на общину') then first=i+4 end
    end
    if not first or not p[first] then return end
    local last=p[#p]
    if last.link>=0 then return end
    local shrine
    if #p>=first+2 and p[#p-1].kind==7 and (last.new=='was destroyed along with several smaller sacred sites.'
           or last.new=='разрушают вместе с несколькими меньшими святынями.') then
        shrine=p[#p-1]
        last=p[#p-2]
    end
    if last.link>=0 then return end
    local s=last.new
    local extra=''
    for en,ru in pairs(temples) do
        local suffix=' and '..en
        if s:sub(-#suffix)==suffix then
            extra=' '..ru
            s=s:sub(1,-#suffix-1)..'.'
            break
        end
    end
    if shrine then s=s:gsub(' and$','.') end
    local group=s:match('^(.+) were expelled%.$')
    local others=s:match('^was expelled with (.+)%.$')
    if p[first].kind==0 and others and companions[others] then
        p[first-1].new=p[first-1].new..' Среди изгнанников —'
        last.new='и '..companions[others]..'.'..extra
    elseif p[first].kind==0 and p[first].new:find("'s$") and s=='property was confiscated.' then
        p[first].new=p[first].new:sub(1,-3)..'.'
        p[first-1].new=p[first-1].new..' Имущество конфискуют. Владелец —'
        last.new=G.trim(extra)
    elseif group and victims[group] then
        last.new='Изгоняют '..victims[group]..'.'..extra
    elseif s=='Most property was confiscated.' then last.new='Большую часть имущества конфискуют.'..extra
    elseif p[first].kind==0 and (s=='were expelled.' or s=='was expelled.' or group=='и others' or group=='и some others') then
        p[first-1].new=p[first-1].new..' Среди изгнанников —'
        p[first].new=G.uncap(p[first].new)
        local suffix=group=='и others' and 'и другие жители.' or group=='и some others' and 'и ещё несколько жителей.'
        if suffix then last.new=suffix..extra
        else
            local pos=shrine and #p-3 or #p-1
            p[pos].new=p[pos].new..'.'
            last.new=G.trim(extra)
        end
    else return end
    if shrine then
        quote(shrine)
        p[#p].new='разрушают вместе с несколькими меньшими святынями.'
    end
end

local seasons={spring='весны',summer='лета',autumn='осени',winter='зимы'}
local periods={early='начале',mid='середине',late='конце'}
local function story(p)
    if not shape(p,-1,6,-1,1,-1) or not p[5].new:find('^в рамках события ') then return end
    local start,region,phase,season,year=p[3].new:match('^(рассказыва[ею]т историю .+) в (.+) году в ([a-z]+)е? ([a-z]+) of (%d+) in$')
    if not start or not periods[phase] or not seasons[season] or region:find('[a-zA-Z«»]') then return end
    p[3].new=start..' в краю «'..region..'» в '..periods[phase]..' '..seasons[season]..' '..year..
        '-го года. Рассказ звучит в поселении'
end
local function partial_contest(p)
    if not p[5] or p[2].kind~=6 or p[4].kind~=1 or not dated(p) then return end
    local raw=G.trim(p[5].raw or p[5].new)
    if shape(p,-1,6,-1,1,-1) and p[3].new:find('^устраива[ею]т состязание %(gladiatory%) в$') then
        local title=raw:match('^в рамках события («[^«»]+»)%.$')
        if not title then return end
        p[3].new=p[3].new:gsub('состязание %(gladiatory%)','гладиаторские бои')
        p[5].new='на празднике '..title..'.'
        return true
    end
    local winner=shape(p,-1,6,-1,1,-1,0)
    local both=shape(p,-1,6,-1,1,-1,0,-1,0) and p[7].new=='Победу одерживает'
    if not winner and not both then return end
    local race,count=raw:match('^в рамках события («[^«»]+»)%. There were (%d+) competitors including$')
    if race and both and p[3].new:find('^устраива[ею]т состязание по метанию %(короткий меч%) в$') then
        p[3].new=p[3].new:gsub('%(короткий меч%)','короткого меча')
        p[5].new='на празднике '..race..'. Число участников — '..count..'. Среди них —'
        return true
    end
    if race and both and p[3].new:find('^устраива[ею]т забег в$') then
        p[5].new='на празднике '..race..'. Число участников — '..count..'. Среди них —'
        return true
    end
    local work=p[3].new:match('^held a competition involving ([^«»]+) in$')
    local title,number,tail=raw:match('^as part of ([^%.«»]+)%. Число участников — (%d+)%. (.+)$')
    if not title or not work or (title..work):find('[a-zA-Z]') then return end
    if tail~=(both and 'Среди них —' or 'Победу одерживает') then return end
    p[3].new='устраивает состязание по исполнению произведения «'..work..'» в поселении'
    quote(p[4])
    p[5].new='на празднике «'..title..'». Число участников — '..number..'. '..tail
    return true
end
local function defeat_tale(p)
    if not dated(p) or not p[5] or p[2].kind~=6 or p[4].kind~=1 then return end
    if shape(p,-1,6,-1,1,-1) then
        local side,group,enemy,ruler,site,season,year=p[3].new:match(
            '^held the story of the defeat of (.-) of (.-) by (.-) and lordship of the (.-) over at (.-) in (the [a-z ]+) of (%d+) in$')
        local event=p[5].new:match('^as part of ([^%.«»]+)%.$')
        if not (event and season and G.d.when[season]) or (side..group..enemy..ruler..site..event):find('[a-zA-Z«»]') then return end
        p[3].new='на празднике «'..event..'» в поселении'
        quote(p[4])
        p[5].new='рассказывает о том, как '..G.uncap(G.d.when[season])..' '..year..' года община «'..side..
            '» из государства «'..group..'» терпит поражение от сообщества «'..enemy..'», а '..ruler..
            ' получает власть над поселением «'..site..'».'
    elseif p[3].new=='held a ceremony in' then
        local fallen=shape(p,-1,6,-1,1,-1,6,-1,1,-1,6,-1) and p[7].new=='and destruction of' and p[9].new=='by'
        local ruler=shape(p,-1,6,-1,1,-1,6,-1,6,-1,0,-1,1,-1) and p[7].new=='by'
            and p[9].new=='and lordship of' and p[11].new=='over at'
        if not (fallen or ruler) then return end
        local title=p[5].new:match('^as part of ([^%.«»]+)%. The event featured a telling of the story of the defeat of$')
        local season,year,show=p[#p].new:match('^in (the [a-z ]+) of (%d+), (.+)%.$')
        local program=show and G.festival_program(show)
        if not (title and program and G.d.when[season]) or (title..program):find('[a-zA-Z]') then return end
        p[3].new='проводит обряд в поселении'
        quote(p[4])
        p[5].new='на празднике «'..title..'». Звучит рассказ о том, как '..G.uncap(G.d.when[season])..' '..year..' года сообщество'
        quote(p[6])
        if fallen then
            p[7].new='терпит поражение, а поселение'
            quote(p[8])
            p[9].new='разрушают войска сообщества'
            quote(p[10],'.')
        else
            p[7].new='терпит поражение от сообщества'
            quote(p[8],',')
            p[9].new='а'
            p[11].new='получает власть над поселением'
            quote(p[12],'.')
        end
        p[#p].new='Также в программе — '..program..'.'
    else return end
    p[1].new=p[1].new..' сообщество'
    quote(p[2])
    return true
end
local function retelling(p)
    if not dated(p) then return end
    if shape(p,-1,6,-1,1,-1) then
        local victim,killer,site,region,season,year=p[3].new:match(
            '^held the story of the killing of (.-) by (.-) in (.-) in (.-) in (the [a-z ]+) of (%d+) in$')
        local event=p[5].new:match('^as part of ([^%.«»]+)%.$')
        if not (event and season and G.d.when[season]) then return end
        victim=G.english_label((victim:gsub('^the ','')))
        killer=G.english_label((killer:gsub('^the ','')))
        if (victim..killer..event..site..region):find('[a-zA-Z]') then return end
        p[3].new='на празднике «'..event..'» в поселении'
        quote(p[4])
        p[5].new='рассказывает об убийстве. Жертва — '..victim..', убийца — '..killer..
            '. Убийство произошло в поселении «'..site..'» в краю «'..region..'» '..G.uncap(G.d.when[season])..' '..year..' года.'
    elseif shape(p,-1,6,-1,1,-1,0,-1,0,-1,1,-1,4,-1) and p[3].new=='held a ceremony in'
        and p[7].new=='by' and p[9].new=='in' and p[11].new=='in' then
        local event=p[5].new:match('^as part of ([^%.«»]+)%. The event featured a telling of the story of the killing of$')
        local season,year,show=p[13].new:match('^in (the [a-z ]+) of (%d+), (.+)%.$')
        local program=show and G.festival_program(show)
        if not (event and program and G.d.when[season]) or (event..program):find('[a-zA-Z]') then return end
        p[3].new='проводит обряд в поселении'
        quote(p[4])
        p[5].new='на празднике «'..event..'». Звучит рассказ об убийстве. Жертва —'
        p[6].new=p[6].new..','
        p[7].new='убийца —'
        p[8].new=p[8].new..'.'
        p[9].new='Убийство произошло в поселении'
        quote(p[10])
        p[11].new='в краю'
        quote(p[12])
        p[13].new=G.uncap(G.d.when[season])..' '..year..' года. Также в программе — '..program..'.'
    else return end
    p[1].new=p[1].new..' сообщество'
    quote(p[2])
    return true
end
-- The deity stays in its own link. Translate the two halves of the
-- programme together so the last conjunction falls on the right side.
local function linked_program(p,s)
    if #p~=6 and (#p~=7 or p[7].link>=0) then return end
    local prefix,head=s:match('^(.-)The event featured (.-)images of$')
    if not prefix then return end
    local before=''
    if head~='' then
        local list=head:match('^(.-), $') or head:match('^(.-) and $')
        local rendered=list and G.festival_program(list,true)
        if not rendered or rendered:find('[a-zA-Z]') then return end
        before=rendered..(#p==6 and ' и ' or ', ')
    end
    if #p==7 then
        local tail=p[7].new:match('^(.+)%.$')
        if not tail then return end
        local last=tail:match('^и (.+)$') or tail:match('^and (.+)$')
        local after=G.festival_program(last or tail)
        if not after or after:find('[a-zA-Z]') then return end
        p[6].new=bare(p[6].new)..(last and '' or ',')
        p[7].new=(last and 'и ' or '')..after..'.'
    else
        p[6].new=bare(p[6].new)..'.'
    end
    p[5].new=prefix..'В программе — '..before..'изображения божества по имени'
end
local function festival(p)
    if retelling(p) or defeat_tale(p) then return end
    if partial_contest(p) then return end
    if dated(p) and shape(p,-1,6,-1,1,-1) and p[3].new=='held a gladiatory competition in' then
        local title=p[5].new:match('^as part of ([^%.«»]+)%.$')
        if not title then return end
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='устраивает гладиаторские бои в поселении'
        quote(p[4])
        p[5].new='на празднике «'..title..'».'
        return
    end
    if dated(p) and shape(p,-1,6,-1,1,-1,0,-1,6,-1) and p[3].new=='held a ceremony in'
        and (p[7].new=='to the position of законодатель of' or p[7].new=='to the position of law-giver of') then
        local title,gifts=p[5].new:match('^as part of ([^%.«»]+)%. The event featured (.-), a telling of the story of the ascension of$')
        local year,show=p[9].new:match('^in (%d+), (.+)%.$')
        local first=gifts and G.festival_program(gifts)
        local last=show and G.festival_program(show)
        if not first or not last or (first..last):find('[a-zA-Z]') then return end
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='проводит обряд в поселении'
        quote(p[4])
        p[5].new='на празднике «'..title..'». В программе — '..first..', рассказ о том, как в '..year..' году'
        p[7].new='становится законодателем сообщества'
        quote(p[8],',')
        p[9].new=last..'.'
        return
    end
    if #p>=4 and p[2].kind==6 and p[3].link<0 and p[4].kind==1 then
        local lead,word,part,place=p[3].new:match('^(устраива[ею]т состязание по метанию) %(([a-z]+) ([a-z ]+)%)( в.*)$')
        if not lead then
            lead,word,part,place=p[3].new:match('^(устраива[ею]т состязание по метанию) ([a-zа-нр-яёоп]+) ([a-z ]+)( в.*)$')
        end
        local component=part and G.music_part(part)
        if lead and component and component.gen then
            -- A stringed keyboard instrument has a case around its strings.
            local gen=part=='case' and 'корпуса' or component.gen
            p[3].new=lead..' '..gen..' инструмента '..G.quoted_instrument(word)..place
        end
        return story(p)
    end
    if #p<6 or p[2].kind~=1 or p[4].kind~=6 or p[5].link>=0 or p[6].kind~=0 then return end
    local s=p[5].new
    -- An earlier formatter can close the work's title on the next linked
    -- name, or include one final feature of the procession in the quotes.
    local function close_title(text)
        return (text:gsub('(исполнение «[^«»]+), ([a-z ]+)», изображения божества по имени$',function(title,item)
            if G.d.feat[item] then return title..'», '..G.d.feat[item]..', изображения божества по имени' end
        end))
    end
    if s:find('изображения божества по имени$') then
        p[5].new=close_title(s)
        return
    end
    if not s:find('images of$',1) then return end
    local work,feature=s:match('^(.-«[^«»]+), ([a-z ]+) and images of$')
    if #p==6 and p[6].new:sub(-2)=='».' and feature and G.d.feat[feature] then
        work=work:gsub(' и декламация «',', декламация «'):gsub(' и исполнение «',', исполнение «')
        p[5].new=work..'», '..G.d.feat[feature]..' и изображения божества по имени'
        p[6].new=p[6].new:sub(1,-3)..'.'
    elseif #p==7 and p[6].new:match('»,?$') and s:find('«[^«»]+, images of$') then
        p[5].new=close_title(s:gsub(', images of$','», изображения божества по имени'))
        p[6].new=p[6].new:gsub('»(,?)$','%1')
    elseif #p==6 and s:find('The event featured banners, criers in front, candles, costumes and images of$') then
        p[5].new=s:gsub('The event featured .+$','Впереди идут глашатаи. Участники в праздничных костюмах несут знамёна, свечи и изображения божества по имени')
    elseif #p==6 and s:find('The event featured incense burning, an order of precedence, banners and images of$',1) then
        p[5].new=s:gsub('The event featured .+$','Участники идут по старшинству, воскуряют благовония, несут знамёна и изображения божества по имени')
    elseif #p==7 and s:find('The event featured the sacrifice of предметs, storytelling, candles, images of$',1)
         and p[7].new=='banners, costumes and incense burning.' then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, рассказывают истории и зажигают свечи. В обряде используют изображения божества по имени')
        p[7].new='знамёна и костюмы. Воскуряют благовония.'
    elseif #p==7 and s:find('The event featured the sacrifice of предметs, images of$')
         and p[7].new=='candles, incense burning and banners.' then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, несут изображения божества по имени')
        p[7].new='зажигают свечи, воскуряют благовония и поднимают знамёна.'
    elseif #p==6 and s:find('The event featured the sacrifice of предметs, storytelling, banners, candles and images of$') then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, рассказывают истории, зажигают свечи и несут знамёна и изображения божества по имени')
    else linked_program(p,s) end
end

local construction={
    ['had a dungeon constructed within']='приказывает устроить темницу в здании',
    ['had the fortifications improved of']='приказывает укрепить сооружение',
    ['had a gated courtyard added to']='приказывает пристроить двор с воротами к зданию',
    ['had a feast hall added to']='приказывает пристроить пиршественный зал к зданию',
    purchased='покупает здание',profaned='оскверняет святыню',disturbed='нарушает покой погребённых в усыпальнице',
}
-- A previous owner is not necessarily the seller, a relative or the
-- deceased. The same ending occurs after a purchase and an inheritance.
local function previous_owner(p,journal)
    local n=#p
    if (n~=6 and n~=8) or p[n-1].new~='Прежний владелец —' then return end
    local house=shape(p,-1,0,-1,1,-1,0) and
        (p[3].new:match('^(покупает дом) в') or p[3].new:match('^(наследует дом) в'))
    if not house and not (shape(p,-1,0,-1,7,-1,1,-1,0) and
        (p[3].new=='покупает здание' or p[3].new=='наследует здание')) then return end
    local name=person_case(p[n],3,journal)
    if not name then return end
    p[n-1].new=house and 'Прежде дом принадлежал' or 'Прежде здание принадлежало'
    p[n].new=name..'.'
    local lead,place=p[n-3],p[n-2]
    local where=journal and journal.located and journal:located(place,false)
    if where then lead.new=house and house..' '..where or where
    elseif lead.new:find('в поселении$') then quote(place,'.') end
end
local function buildings(p)
    if shape(p,7,-1,1) and (p[2].new=='was канализация in' or p[2].new=='is канализация in') then
        quote(p[1])
        p[2].new=p[2].new:sub(1,3)=='was' and '— бывшая канализация в поселении' or '— канализация в поселении'
    elseif shape(p,-1,0,-1,7,-1,1) then
        local s=p[3].new
        if construction[s] and p[5].new=='in' then
            p[3].new=construction[s]
            quote(p[4])
            ends_in_site(p)
        elseif s=='had a dungeon возводит «within' and p[5].new=='в' then
            p[3].new='приказывает построить темницу в здании'
            p[4].new='«'..p[4].new
        end
    elseif shape(p,-1,0,-1,7,-1,1,-1,0) and (p[3].new=='purchased' or p[3].new=='inherited')
           and p[5].new=='in' and p[7].new=='formerly owned by' then
        p[3].new=G.terms.clause[p[3].new]
        quote(p[4])
        p[5].new='в поселении'
        p[6].new=p[6].new..'.'
        p[7].new='Прежний владелец —'
    elseif shape(p,-1,6,-1,6,-1,7,-1,1) and p[3].new=='of' and p[5].new=='rebuilt' and p[7].new=='in' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='восстанавливает здание'
        quote(p[6])
        ends_in_site(p)
    end
end

-- On a figure's own page the thief link sometimes omits the species
-- that the event title retains. Both names and the site must agree.
local raiders={
    ['Белый Медведь']='белый медведь',
    ['Чёрный Медведь']='чёрный медведь',
    ['Гризли']='гризли',['Эттин']='эттин',
    ['Гигантский Гризли']='гигантский гризли',
    ['Гигантский Чёрный Медведь']='гигантский чёрный медведь',
}
local function raid_number(order)
    if order=='' then return '' end
    local word=G.uncap(order)
    local value=G.inflect(word,2)
    -- Higher ordinals in the event catalogue have no general case row.
    if value==word and G.d.ordf[order] then value=word:gsub('ый$','ого') end
    return value..' '
end
local function raider_species(who,actor)
    if actor=='' or #who<=#actor+1 then return end
    local species=who:sub(1,-#actor-2)
    local zombie=species:match('^(.+)%-зомби$')
    if G.cases[zombie or species] and who==species..' '..actor then return species end
end
local function raid(p)
    local moving=shape(p,-1,1,-1,0,-1,1)
    if not (moving or shape(p,-1,1,-1,0,-1)) or p[3].new~='by' then return end
    local stamp,tail=split_date(p[1].new)
    local what=tail and tail:match('^(.+) was stolen from$')
    local episode=p[5].new:match(moving and '^during The (.+) and brought to$' or '^during The (.+)%.$')
    if not what or not episode then return end
    what=what:gsub('^an? ','')
    local actor=bare(p[4].new)
    local order,who,town=episode:match('^(.-)Rampage of the (.+) in (.+)$')
    local species
    if who then
        species=raider_species(who,actor)
        if not species then return end
    else
        local title
        title,town=episode:match('^(.+) Буйство in (.+)$')
        if not title then return end
        order,species='',raiders[title]
        if not species then
            order,title=title:match('^([^ ]+) (.+)$')
            species=raiders[title]
            if not species then return end
        end
    end
    if town~=bare(p[2].new) then return end
    order=G.trim(order)
    if order~='' and not G.d.ordf[order] then return end
    local ordinal=raid_number(order)
    local named=actor:sub(1,#species+1)==species..' '
    if not named and not actor:find('^[А-ЯЁ]') then return end
    local food,mark=what:match('^сырой (.+)(, [\11\12])$')
    local gender=food and G.gear_gender[food]
    local gem=what:match('^large (.+)$')
    local egg=what:match('^(.+) egg$')
    local item=gender and G.agree('сырой',gender)..' '..food..mark
        or egg and G.cases[egg] and 'яйцо '..G.inflect(egg,2)
        or gem and G.cases[gem] and G.agree('большой',G.gem_gender(gem))..' '..gem
        or what:match('^крупный самоцвет из [а-нр-яёоп]+ стекла$')
        or what=='крупный самоцвет из хрусталя' and what
        or G.item_name(what) or G.stock_meat(what) or what:match('^(.+, [\11\12])$')
        or G.cases[what] and what
    if not item or item:find('[a-zA-Z]') then return end
    p[1].stolen={stamp=stamp,item=item,attack=order}
    p[1].new=stamp..' во время '..ordinal..'набега на поселение'
    quote(p[2])
    p[3].new=named and 'кражу совершает' or 'кражу совершает '..species
    p[4].new=actor..'.'
    p[5].new='Добыча — '..item..'.'
    if moving then
        p[5].new=p[5].new..' Её уносят в местность'
        quote(p[6],'.')
    end
end
-- An episode label may repeat the item and site without separate links.
-- Consume the repeated text only when it agrees with the linked objects.
local function artifact_theft(p)
    local local_theft=shape(p,-1,'artifact',-1,7,-1,1,-1,0,-1)
    local building=(local_theft or shape(p,-1,'artifact',-1,7,-1,1,-1,0,-1,1)) and p[5].new=='in'
    if not building and not shape(p,-1,'artifact',-1,1,-1,0,-1,1) then return end
    local site=building and 6 or 4
    if p[site+1].new~='by' then return end
    local episode=p[site+3].new:match(local_theft and '^during The (.+)%.$' or '^during The (.+) and brought to$')
    if not episode then return end
    local order,object,town=episode:match('^(.-)Кража(.-) at (.+)$')
    local number,attack,actor
    if order then
        if object~='' and object~=' of '..bare(p[2].raw or '') and object~=' of '..bare(p[2].new) then return end
        number=order=='' and '' or G.d.ordf[G.trim(order)]
        if not number then return end
    else
        local who
        attack,who,town=episode:match('^(.-)Rampage of the (.+) in (.+)$')
        local thief=bare(p[site+2].new)
        if who then
            if who~=thief and not raider_species(who,thief) then return end
            actor=who
        else
            local species
            attack,species,town=episode:match('^(.-) ([^ ]+) Буйство in (.+)$')
            if not species or G.lower(species)~=thief:match('^([^ ]+) ') then return end
        end
        attack=G.trim(attack)
        if attack~='' and not G.d.ordf[attack] then return end
    end
    if town~=bare(p[site].new) then return end
    p[1].stolen={stamp=p[1].new,theft=number,attack=attack}
    p[1].new=p[1].new..' артефакт'
    quote(p[2])
    local during
    if attack then
        local ordinal=raid_number(attack)
        during='во время '..ordinal..'набега на поселение'
    end
    if building then
        p[3].new='похищают из здания'
        quote(p[4])
        p[5].new=during or 'в поселении'
    elseif during then
        p[3].new='похищают '..during
    else p[3].new='похищают из поселения' end
    quote(p[site],'.')
    p[site+1].new='Похититель —'
    p[site+2].new=(actor or bare(p[site+2].new))..'.'
    local info=number and number~='' and 'Это '..G.uncap(number)..' кража в этом поселении.' or ''
    p[site+3].new=info
    if not local_theft then
        p[site+3].new=(info~='' and info..' ' or '')..'Добычу уносят в местность'
        quote(p[site+4],'.')
    end
end
-- The event renderer still reads the species from these links. Keep an
-- unresolved species and name intact instead of inserting "по имени".
local function ownership_case(ref,index,journal)
    local name=journal and journal:linked_person(ref,index)
    if name then return name end
    if ref.new:find('^[А-ЯЁ]') then return displayed_person(ref.new,index) end
    local role,who=ref.new:match('^([а-нр-яёоп%-]+) ([А-ЯЁ].+)$')
    if role and G.cases[role] then
        local inflected=displayed_person(who,index)
        if inflected then return G.inflect(role,index)..' '..inflected end
    end
end
-- The item, settlement, victor and opponent keep their link positions.
-- Recovering an item is not the same as taking it, and winning a fight
-- alone says nothing about the fate of the opponent.
local function spoils(p,journal)
    if (#p~=6 and #p~=8) or (p[2].kind~=2 and p[2].kind~=3) then return end
    if shape(p,-1,'artifact',-1,1,-1,0) and dated(p)
        and (p[3].new=='was confiscated from' and p[5].new=='by'
          or p[3].new=='конфискуют в поселении' and p[5].new=='Конфискацию проводит') then
        quote(p[2])
        p[3].new='в поселении'
        quote(p[4])
        p[5].new='конфискует'
        p[6].new=bare(p[6].new)..'.'
        return true
    end
    if not shape(p,-1,'artifact',-1,1,-1,0,-1,0) then return end
    local action,actor,reason=p[3].new,p[5].new,p[7].new
    local recovered,murder,object,instrumental
    if actor=='by' and (action=='was recovered from' or action=='was looted from')
        and (reason=='after defeating' or reason=='after murdering') then
        recovered=action=='was recovered from'
        murder=reason=='after murdering'
    elseif action=='забирают в качестве добычи из поселения' and actor=='Грабитель —'
        and (reason=='Перед этим грабитель убивает' or reason=='Перед этим грабитель совершает убийство. Жертва —') then
        murder=true
        if reason=='Перед этим грабитель убивает' then object=bare(p[8].new) end
    elseif action=='возвращают из поселения' and actor=='Артефакт возвращает'
        and reason=='Этому предшествует убийство от руки того же персонажа. Жертва —' then
        recovered,murder=true,true
    elseif action=='вывозят как добычу из поселения' and actor=='Добычу забирает' and reason=='после победы над' then
        instrumental=true
    elseif action=='возвращают из поселения' and actor=='Его возвращает'
        and reason=='В предшествующей схватке терпит поражение' then
        recovered=true
    else return end
    local stamp=p[1].new:gsub(' артефакт$','')
    if not dated(p,stamp) then return end
    p[3].loot=recovered and 'was recovered from' or 'was looted from'
    p[7].loot=murder and 'after murdering' or 'after defeating'
    p[6].caption,p[8].caption=p[6].new,p[8].new
    local who=journal and journal:linked_person(p[6],1) or bare(p[6].new)
    if not instrumental and not object then
        object=ownership_case(p[8],4,journal) or displayed_person(p[8].new,4)
    end
    quote(p[2])
    p[3].new='из поселения'
    quote(p[4])
    p[5].new=recovered and 'возвращает' or murder and 'забирает как добычу' or 'забирает как трофей'
    if instrumental then
        p[6].new=who
    elseif object then
        p[6].new=who..','
        p[7].new=murder and 'убив' or 'победив'
    elseif murder then
        -- With only a given name, the figure's sex and accusative can
        -- both be unknown. The victim is the subject of the second verb.
        p[6].new=who..','
        p[7].new='от чьей руки перед этим погибает'
    elseif p[8].new:find('^[А-ЯЁ]') then
        p[6].new=who
        p[7].new='после победы над противником по имени'
    else
        p[6].new=who
        p[7].new='после схватки, в которой терпит поражение'
    end
    p[8].new=(object or bare(p[8].new))..'.'
    return true
end
local function artifacts(p,journal)
    if dated(p) and p[3] and p[3].new=='was stolen from' then return artifact_theft(p)
    elseif dated(p) and shape(p,-1,2,-1,0,-1,0) and p[3].new=='received its name from'
        and p[5].new=='after defeating' then
        p[6].caption=p[6].new
        local foe=person_case(p[6],4,journal)
        p[1].new=p[1].new..' артефакт получает имя'
        quote(p[2],'.')
        p[3].new='Так его называет'
        p[4].new=bare(p[4].new)..(foe and ',' or '.')
        p[5].new=foe and 'победив' or 'Побеждённый противник —'
        p[6].new=(foe or bare(p[6].new))..'.'
    elseif dated(p) and shape(p,-1,'artifact',-1,0,-1) and p[3].new=='was claimed by' and p[5].new=='from afar.' then
        p[1].new=p[1].new..' на артефакт'
        quote(p[2])
        p[3].new='заявляет права'
        p[4].new=bare(p[4].new)..','
        p[5].new='находясь далеко от него.'
    elseif dated(p) and (shape(p,-1,'artifact',-1,1,-1,0,-1) or
        (shape(p,-1,'artifact',-1,7,-1,1,-1,0,-1) and p[5].new=='in'))
        and (p[3].new=='was looted from' or p[3].new=='was confiscated from')
        and p[#p-2].new=='by' then
        local site=#p-3
        local confiscated=p[3].new=='was confiscated from'
        local order,place=p[#p].new:match('^during The (.-)Завоевание of (.+)%.$')
        local action='завоевании'
        if not place then
            order,place=p[#p].new:match('^during The (.-)Разрушение of (.+)%.$')
            action='разрушении'
        end
        if place~=bare(p[site].new) then return end
        order=G.trim(order)
        if order~='' and not G.d.ordf[order] then return end
        local ordinal=order=='' and '' or G.inflect(G.uncap(order),6)..' '
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        if site==6 then
            p[3].new='из здания'
            quote(p[4])
        end
        p[site-1].new='при '..ordinal..action..' поселения'
        quote(p[site])
        p[site+1].new=confiscated and 'конфискует' or 'забирает'
        if confiscated then p[site+2].new=bare(p[site+2].new)..'.' end
        p[#p].new=confiscated and '' or 'в качестве трофея.'
    elseif dated(p) and shape(p,-1,'artifact',-1,0,-1,4) and p[3].new=='was recovered by' and p[5].new=='in' then
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='возвращает'
        p[5].new='в краю'
        quote(p[6],'.')
    elseif dated(p) and shape(p,-1,'artifact',-1,0,-1,0) and p[3].new=='was looted by'
        and p[5].new=='after defeating' then
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='забирает как трофей'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Побеждённый противник —'
    elseif shape(p,-1,0,-1,'artifact',-1,7,-1,1) and p[3].new=='viewed' and p[5].new=='in' and p[7].new=='in' then
        p[3].new='осматривает артефакт'
        quote(p[4])
        p[5].new='в здании'
        quote(p[6])
        ends_in_site(p)
    elseif shape(p,-1,'artifact',-1,6,-1,0) and p[3].new=='was offered to' and p[5].new=='by' then
        quote(p[2])
        p[3].new='в дар сообществу'
        quote(p[4])
        p[5].new='предлагает'
    elseif (shape(p,-1,'artifact',-1,0,-1,0) or
            shape(p,-1,'artifact',-1,0,-1,6,-1,0) and p[5].new=='of')
        and p[3].new=='was offered to' and p[#p-1].new=='by' then
        local target=ownership_case(p[4],3,journal)
        quote(p[2])
        p[3].new=target and 'в дар' or 'предлагают в дар. Адресат —'
        p[4].new=target or bare(p[4].new)
        if #p==8 then
            p[5].new='из сообщества'
            quote(p[6])
        end
        if not target then p[#p-2].new=p[#p-2].new..'.' end
        p[#p-1].new=target and 'предлагает' or 'Дар предлагает'
        p[#p].new=(journal and journal:linked_person(p[#p],1) or bare(p[#p].new))..'.'
    elseif shape(p,-1,'artifact',-1,6) then
        local role=p[3].new:match('^was made a symbol of the (.+) by$')
        if role then
            p[3].new='становится знаком должности «'..G.legend_office(role)..'» в сообществе'
            quote(p[2])
            quote(p[4],'.')
        end
    elseif shape(p,-1,'artifact',-1,0,-1,7,-1,1) and p[3].new=='was recovered by' and p[5].new=='from' and p[7].new=='in' then
        quote(p[2])
        p[3].new='возвращает'
        p[5].new='из здания'
        quote(p[6])
        ends_in_site(p)
    end
end

local sanctity={
    ['as the item was a favorite possession']='Это любимая вещь того, в чью честь назван предмет.',
    ['by preserving a part of the body']='Для этого сохраняют часть останков.',
}
sanctity['поскольку это была любимая вещь']=sanctity['as the item was a favorite possession']
sanctity['благодаря сохранению части тела']=sanctity['by preserving a part of the body']
local function praise(p)
    if (shape(p,-1,0,-1,4,-1,0) or (shape(p,-1,0,-1,4,-1,0,-1,0) and p[7].new=='after praying to'))
        and p[3].new=='Место написания —' and p[5].new=='in order to glorify' then
        local stamp=p[1].new:match('^(.+) появляется сочинение «.+»%. Автор —$')
        if not stamp or not dated(p,stamp) then return end
        p[3].new='Место написания — край'
        quote(p[4],'.')
        p[5].new='Цель — прославить божество по имени'
        p[6].new=bare(p[6].new)..'.'
        if p[7] then p[7].new='Этому предшествовала молитва божеству по имени' end
        return
    end
    if not (shape(p,-1,0,-1,1,-1,0) or shape(p,-1,0,-1,1,-1,0,-1,0)) or not dated(p)
        or not p[3].new:find('^пишет сочинение «.+» в$') then return end
    local split=p[5].new=='е in order to glorify'
    if not split and p[5].new~='in order to glorify' then return end
    if #p==8 then
        if p[7].new=='after praying to' then p[7].new='Этому предшествовала молитва божеству по имени'
        elseif p[7].new=='after dreaming of' then p[7].new='Этому предшествовал сон о божестве по имени'
        else return end
        p[6].new=bare(p[6].new)..'.'
    end
    local site=bare(p[4].new)
    if split and site:find('^[^ ]+[ое]м [^ ]+[бвгджзклмнпрстфхцчшщ]$') then
        p[4].new=site..'е,'
    elseif split then
        p[3].new=p[3].new..' поселении'
        quote(p[4],',')
    else p[4].new=site..',' end
    p[5].new='чтобы прославить божество по имени'
end
local function dedicated(p)
    local i
    if shape(p,-1,'artifact',-1,0,-1,0,-1,1)
        and (p[3].new=='получает имя от' or p[3].new=='получил своё имя от' or p[3].new=='received its name from') then i=5
    elseif shape(p,-1,'artifact',-1,1,-1,0,-1,0,-1)
        and (p[3].new=='received its name in' or p[3].new=='получил своё имя в' or p[3].new=='получает имя в')
        and (p[5].new=='from' or p[5].new=='от' or p[5].new=='из') then i=7
    else return end
    if p[i].new~='in order to sanctify' and p[i].new~='чтобы освещать' and p[i].new~='чтобы почтить память' then return end
    local why=sanctity[p[i+2].new:gsub(' в$',''):gsub(' in$',''):gsub('%.$','')]
    if not why then return end
    quote(p[2])
    if i==7 then
        p[3].new='получает своё имя в поселении'
        p[4].new=p[4].new..'.'
        p[5].new='Имя даёт'
    else p[3].new='получает имя от' end
    p[i-1].new=bare(p[i-1].new)..'.'
    p[i].new='Так чтят память о персонаже'
    quote(p[i+1],'.')
    p[i+2].new=why..(i==5 and ' Это происходит в' or '')
end
-- The family, the deceased and the heir need not be the same person.
-- Leave names in the nominative when their case cannot be established.
local function after_death(p,i,journal)
    -- Without a live event "человека по имени" can keep a name intact.
    -- The journal still needs the original species to recognise the actor.
    p[i].caption=p[i].new
    local name
    if journal then name=ownership_case(p[i],2,journal) else name=person_case(p[i],2) end
    if not name then p[i-2].new=bare(p[i-2].new)..',' end
    p[i-1].new=name and 'после смерти' or 'после того как умирает'
    p[i].new=(name or bare(p[i].new))..(i==#p and '.' or name and '' or ',')
end
-- Earlier histories split the death, the inheritance and the item's name
-- into separate sentences. Death identifies a person, not a previous owner.
local function heirloom(p,journal)
    if #p~=8 or not dated(p,G.trim(p[1].new)) then return end
    local actor_first=shape(p,-1,0,-1,0,-1,'artifact',-1,1) and G.trim(p[7].new)=='в'
    if not actor_first and not shape(p,-1,'artifact',-1,1,-1,0,-1,0) then return end
    local clause=G.trim(p[actor_first and 3 or 7].new)
    local verb=G.trim(p[5].new)
    local family
    if actor_first and verb=='получает' or not actor_first and verb=='by' and G.trim(p[3].new)=='was acquired in' then
        family=clause:match('^as an heirloom of the (.+) family after the death of$')
    elseif actor_first and verb=='Речь идёт об артефакте' then
        family=clause:match('^наследует семейную реликвию рода «([^«»]+)»%. Умирает$')
    elseif not actor_first and verb=='Владельцем становится' and G.trim(p[3].new)=='обретает нового владельца в поселении' then
        family=clause:match('^Семейная реликвия рода «([^«»]+)» переходит по наследству%. Прежний владелец умирает%. Это$')
    end
    if not family then return end
    -- Old translations can have empty word slots after the period inside
    -- a link. Keep the slots in the box but trim only this matched event.
    for _,part in ipairs(p) do part.new=G.trim(part.new) end
    if actor_first then
        after_death(p,4,journal)
        p[5].new='наследует реликвию рода «'..family..'» — артефакт'
        quote(p[6])
    else
        quote(p[2],',')
        p[3].new='реликвию рода «'..family..'», в поселении'
        quote(p[4])
        p[5].new='наследует'
        p[6].new=bare(p[6].new)
        after_death(p,8,journal)
    end
    p[3].heirloom=true
    return true
end
-- Asserting a right to an item does not record a transfer of possession.
-- Older Russian pages also used "присваивает" for the same claim.
local function claim(p)
    if #p~=4 or p[3].link>=0 then return end
    local verb=p[3].new
    if (verb=='присваивает' or verb=='присваивают') and (p[2].kind==0 or p[2].kind==6)
        and (p[4].kind==2 or p[4].kind==3) and dated(p) then
        p[3].new=verb=='присваивают' and 'заявляют права на' or 'заявляет права на'
    elseif (p[2].kind==2 or p[2].kind==3) and (p[4].kind==0 or p[4].kind==6) and dated(p)
        and (verb=='was claimed by' or p[4].kind==0 and verb=='объявляет своей собственностью'
          or p[4].kind==6 and verb=='объявляет своей собственностью сообщество') then
        p[1].new=p[1].new..' на артефакт'
        quote(p[2])
        p[3].new=p[4].kind==6 and 'заявляет права сообщество' or 'заявляет права'
        if p[4].kind==6 then quote(p[4],'.') end
    else return end
    return true
end
local function receipt(p)
    if (#p~=6 and #p~=8) or (p[2].kind~=2 and p[2].kind~=3) or not dated(p) then return end
    local region=shape(p,-1,'artifact',-1,4,-1,0)
    local symbol=shape(p,-1,'artifact',-1,1,-1,0,-1,6)
    if not region and not symbol and not shape(p,-1,'artifact',-1,1,-1,0) then return end
    if p[3].new=='was acquired in' and p[5].new=='by' then
        if symbol and p[7].new~='as a symbol of authority within' and p[7].new~='как символ власти в пределах'
            and p[7].new~='как знак власти в сообществе' then return end
    elseif p[3].new==(region and 'обретает нового владельца в краю' or 'обретает нового владельца в поселении')
        and p[5].new=='Владельцем становится' then
        if symbol and p[7].new~='Предмет служит знаком власти в сообществе' then return end
    else return end
    p[3].receipt=p[1].new
    p[1].new=p[1].new..' артефакт'
    quote(p[2])
    p[3].new=region and 'в краю' or 'в поселении'
    quote(p[4])
    p[5].new='получает'
    p[6].new=bare(p[6].new)..(symbol and '' or '.')
    if symbol then
        p[7].new='как знак власти в сообществе'
        quote(p[8],'.')
    end
    return true
end
local copying={
    ['made a copy of the original']='made a copy of the original',
    ['made a copy of, original']='made a copy of the original',
    ['сделана копия оригинала']='made a copy of the original',
    ['снимает копию с оригинала']='made a copy of the original',
    ['acquired a copy of']='acquired a copy of',
    ['приобрел копию']='acquired a copy of',
    ['приобретает копию произведения']='acquired a copy of',
}
local function owners(p,journal)
    if heirloom(p,journal) or claim(p) or receipt(p) then return end
    if shape(p,-1,6,-1,3,-1,7,-1,1,-1,6,-1,7,-1,1)
        and (p[5].new=='from' or p[5].new=='из') and (p[7].new=='in' or p[7].new=='в')
        and (p[9].new=='of' or p[9].new=='сообщества')
        and (p[11].new=='keeping it within' or p[11].new=='держа это в пределах' or p[11].new=='Копия хранится в')
        and (p[13].new=='in' or p[13].new=='в') then
        local action=copying[p[3].new]
        if not action then return end
        p[1].new=p[1].new..' сообщество'
        p[3].new=G.terms.clause[action]
        p[5].new='из здания'
        p[7].new='в поселении'
        p[9].new='сообщества'
        p[11].new=G.terms.clause['keeping it within']
        p[13].new='в поселении'
        for i=2,14,2 do quote(p[i],(i==10 or i==14) and '.' or '') end
    elseif shape(p,-1,0,-1,'artifact',-1,7,-1,1,-1) and p[3].new=='вывозит' and p[5].new=='из'
        and p[7].new=='in' and p[9].new:find('^как добычу%.') then
        quote(p[4])
        p[5].new='из здания'
        quote(p[6])
        p[7].new='в поселении'
        quote(p[8])
    elseif shape(p,-1,'artifact',-1,6) and p[3].new:find('^was made a symbol of an? .+ by$') then
        local role,place=p[3].new:match('^was made a symbol of an? (.-), (.+) by$')
        if role and role:find('[a-zA-Z]') then role=G.legend_office(role) end
        if not role or (role..place):find('[a-zA-Z]') then return end
        quote(p[2])
        p[3].new='становится знаком должности «'..role..'» в поселении «'..place..'». Такое решение принимает сообщество'
        quote(p[4],'.')
    elseif shape(p,-1,'artifact',-1,6,-1,1) and p[3].new=='was destroyed by' and p[5].new=='in' then
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='уничтожен членами сообщества'
        quote(p[4])
        p[5].new='в поселении'
        quote(p[6],'.')
    elseif shape(p,-1,'artifact',-1,1) and p[3].new=='was lost in дом in' then
        quote(p[2])
        p[3].new='теряется в доме в поселении'
    end
end
local function carving_material(raw)
    if not raw then return end
    local animal=raw:match('^(.+) копыто$')
    if animal and G.cases[animal] then return 'копыта '..G.item_genitive(animal) end
    animal=raw:match('^(.+) слоновая кость$')
    if animal and G.cases[animal] then
        local tusk=(animal=='кабан' or animal=='бородавочник') and 'клыка ' or 'бивня '
        return tusk..G.item_genitive(animal)
    end
    local creature,part=raw:match('^(.+) ([^ ]+)$')
    if creature and G.cases[creature] then
        if part=='кость' then return 'кости '..G.item_genitive(creature) end
        if part=='рог' then return 'рога '..G.item_genitive(creature) end
        if part=='зуб' then return 'зуба '..G.item_genitive(creature) end
        if part=='панцирь' then return 'панциря '..G.item_genitive(creature) end
    end
    if G.cases[raw] then return G.gen(raw) end
end
-- The old formatter prepended a singular adjective even when the shape
-- already contained the same adjective in the correct gender or number.
local motifs={
    ['two ромбы']='два ромба',
    ['two толстый полумесяцы']='два толстых полумесяца',
    ['длинный шестигранный шестигранная призма']='длинная шестигранная призма',
    ['длинный четырёхгранный четырёхгранные призмы']='длинные четырёхгранные призмы',
    ['квадратной бриллиантовой огранки самоцвет']='самоцвет квадратной бриллиантовой огранки',
}
local depicted_groups={
    ['дварф']='дварфы',['эльф']='эльфы',['человек']='люди',
    ['гоблин']='гоблины',['человек-кабан']='люди-кабаны',
}
local function companions(race,group)
    return (depicted_groups[race]==group and 'и другие ' or 'и ')..group..'.'
end
local function image_date(raw)
    local year=raw:match('^в (%d+) году$')
    if year then return 'в '..year..'-м году' end
    local season,number=raw:match('^(.+) (%d+) года$')
    if season then
        for _,name in pairs(G.d.whenl) do
            if name==season then return season..' '..number..'-го года' end
        end
    end
end
-- The native formatter can translate the whole scene but leave the
-- original apposition and a bare year. Match its linked participants
-- before changing the description. Keep each name inside its own link.
local function depicted_event(p,journal)
    for _,word in ipairs(p) do
        if word.link>=0 and (not word.id or word.id<0) then return end
    end
    if shape(p,-1,1,-1,6,-1,6,-1) and G.trim(p[1].new):find('%. Сюжет — основание поселения$')
        and p[3].new=='Его основывает община' and p[5].new=='из сообщества' then
        p[7].new=p[7].new:gsub('^в (%d+) году%.$','в %1-м году.')
        return
    end
    if not p[1].new:find('%. На нём$') or p[2].kind~=0 or p[4].kind~=0 or p[2].id~=p[4].id then return end
    local name,race=G.trim(p[2].new):match('^([А-ЯЁ][^,«»%.]+), ([^ ]+)$')
    local group,tail=G.trim(p[3].new):match('^и ([^%.]+)%.(.*)$')
    if not depicted_groups[race] or not group then return end
    group=group:gsub('^другие ','')
    if not G.cases[group] then return end
    local subject=race..' '..name
    local crowd='окружают '..group..'. '
    local topic='Работа посвящена тому, как '
    if shape(p,-1,0,-1,0,0,-1,0,-1,6) then
        if p[2].id~=p[5].id or p[2].id~=p[7].id or G.trim(p[7].new)~=subject
            or G.trim(p[4].new)~=name..'.' or G.trim(p[5].new)~=name
            or tail~=' '..G.cap(group)..' отвергают' or not p[8].new:find('^оставляет должность «') then return end
        local lead='выглядит удручённо. '..topic
        local date=image_date(G.trim(p[6].new):match('^выглядит удручённо%. Работа посвящена тому, как (.+)$') or '')
        local who=person_case(p[4],4,journal)
        if not date or not who then return end
        p[4].new=who..'.'
        p[6].new=lead..date
        p[8].new=p[8].new:gsub('^оставляет должность ','лишается должности ')
    elseif tail~='' then return
    elseif shape(p,-1,0,-1,0,-1,6,-1) then
        if G.trim(p[5].new)~=crowd..'Изображено похищение, которое совершает сообщество' then return end
        local year,place,who=G.trim(p[7].new):match('^в (%d+) году в поселении («[^»]+»)%. Жертва — (.+)%.$')
        if who~=subject then return end
        p[7].new='в '..year..'-м году в поселении '..place..'. Жертва — '..who..'.'
    elseif p[2].id~=p[6].id or G.trim(p[6].new)~=subject then return
    elseif shape(p,-1,0,-1,0,-1,0,-1,6,-1) then
        if G.trim(p[5].new)~=crowd..'На изображении показано, как' or G.trim(p[7].new)~='вступает в сообщество'
            or not p[9].new:match('^в %d+ году%.$') then return end
        p[9].new=p[9].new:gsub('^в (%d+) году%.$','в %1-м году.')
    elseif shape(p,-1,0,-1,0,-1,0,-1,6) then
        local line=G.trim(p[5].new)
        local office=p[7].new
        if line:sub(1,#crowd+#topic)~=crowd..topic or not (office:find('^получает должность «')
            or office:find('^по итогам выборов занимает должность «') or office:find('^вступает в должность «')) then return end
        local date=image_date(line:sub(#crowd+#topic+1))
        if not date then return end
        -- Long epithets may be left in the nominative even when the
        -- shorter names in this template are already in the accusative.
        if G.trim(p[4].new)==name then crowd='в окружении '..G.inflect(group,2)..'. ' end
        p[5].new=crowd..topic..date
    else return end
    p[2].new=subject
    p[3].new=companions(race,group)..tail
end
local function carving(p,journal)
    if p[1].link>=0 or not p[1].new:find('^На предмете ') then return end
    local head='На предмете — изображение из '
    if #p==1 then
        local quality,subject,raw=p[1].new:match('^На предмете (.-)изображение of (.+) in (.+)%.$')
        if quality=='умело выполненное ' then head='На предмете — умело выполненное изображение из '
        elseif quality~='' then return end
        subject=subject:gsub('^an? ','')
        local material=carving_material(raw)
        if not material then return end
        subject=motifs[subject] or (G.cases[subject] and subject)
        if not subject then return end
        p[1].new=head..material..'. На нём '..subject..'.'
    elseif shape(p,-1,0,-1) and p[1].new=='На предмете изображение of' then
        local name,race=p[2].new:match('^([А-ЯЁ].+), ([^ ]+)$')
        local material=carving_material(p[3].new:match('^in (.+)%.$'))
        if not material or not G.cases[race] then return end
        p[1].new=head..material..'. На нём'
        p[2].new=race..' '..name..'.'
        p[3].new=''
    elseif #p==3 and p[2].link>=0 and p[2].kind==-1 and p[3].link<0
        and p[1].new=='На предмете изображение of' and p[2].new:find(' пергаментный свиток$') then
        local title,animal=p[2].new:match('^(.+), (.+) пергаментный свиток$')
        local material=carving_material(p[3].new:match('^in (.+)%.$'))
        if not title or not material or not G.cases[animal] then return end
        -- Early scroll captions can contain the transliteration of the
        -- full title. The original book page supplies the English spelling.
        if title=='Доубтс Абоут Те Коурсе Оф Дисеасе' then
            title=G.codex_title(p[2].id) or G.booktitle('Doubts About the Course of Disease')
        end
        if title:find('[a-zA-Z]') then return end
        p[1].new=head..material..'. На нём'
        p[2].new='свиток «'..title:gsub('[«»]','"')..'» из пергамента '..G.gen(animal)..'.'
        p[3].new=''
    elseif #p==3 and p[2].link>=0 and p[2].kind==-1 and p[3].link<0
        and (p[1].new=='На предмете умело выполненное изображение of' or p[1].new=='На предмете изображение of')
        and (p[2].new:find(' — кодекс с переплётом из ',1,true) or G.cases[p[2].new]) then
        local material=carving_material(p[3].new:match('^in (.+)%.$'))
        if not material then return end
        if p[1].new:find('умело',1,true) then head='На предмете — умело выполненное изображение из ' end
        p[1].new=head..material..'. На нём'
        p[2].new=bare(p[2].new)..'.'
        p[3].new=''
    elseif shape(p,-1,1,-1,6,-1,6,-1) and p[3].new=='by' and p[5].new=='of' then
        local group,raw,workers=p[1].new:match('^На предмете изображение of (.+) in ([^%.]+)%. The (.+) are трудятся%. Работа относится к the foundation of$')
        local item=carving_material(raw)
        if item and group==workers and G.cases[group] then
            p[1].new=head..item..'. На нём трудятся '..group..'. Работа относится к the foundation of'
        end
    elseif shape(p,-1,0,-1,0,0,-1,0,-1,6,-1) and p[1].new=='На предмете изображение of'
        and p[2].id==p[4].id and p[4].id==p[5].id and p[5].id==p[7].id
        and p[6].new=='выглядит удручённо. Работа относится к the removal of' then
        local name,race=p[2].new:match('^(.+), ([^ ]+)$')
        local others,raw,crowd=p[3].new:match('^и (.+) in (.+)%. The (.+) are отвергают$')
        local material=carving_material(raw)
        local job=known_office(p[8].new:match('^from the position of (.+) of$'))
        if not material or not job or not G.cases[others] or others~=crowd or name~=p[5].new
            or not p[10].new:find(' %d+ года%.$') then return end
        local who=person_case(p[4],4,journal)
        p[1].new=head..material..'. На нём'
        p[2].new=race..' '..name
        p[3].new=companions(race,others)..' '..G.cap(others)..' отвергают'..(who and '' or ' персонажа по имени')
        if who then p[4].new=who..'.' end
        p[6].new='выглядит удручённо. Изображено, как'
        p[8].new='лишается должности «'..job..'» в сообществе'
        quote(p[9])
        p[10].new=p[10].new:gsub(' (%d+) года%.$',' %1-го года.')
    elseif shape(p,-1,0,-1,0,-1,0,-1,6,-1) and p[1].new=='На предмете изображение of'
        and p[2].id==p[4].id and p[4].id==p[6].id then
        local name,race=p[2].new:match('^(.+), ([^ ]+)$')
        local others,raw=p[3].new:match('^и (.+) in (.+)%.$')
        local material=carving_material(raw)
        local job=known_office(p[7].new:match('^to the position of (.+) of$'))
        local year=p[9].new:match('^in (%d+)%.$')
        local crowd,reason=p[5].new:match('^is окружены the (.+)%. Работа относится к the ([a-z]+) of$')
        local season=p[9].new:find('^в [а-нр-яёоп ]+ %d+ года%.$')
        if not material or not job or not (year or season) or not G.cases[others] or name~=p[4].new or crowd~=others then return end
        local verb
        if reason=='appointment' then verb='получает должность «'..job..'»'
        elseif reason=='election' and G.cases[job] then verb='побеждает на выборах '..G.gen(job)
        elseif reason=='ascension' then verb='получает титул «'..job..'»'
        else return end
        p[1].new=head..material..'. На нём'
        p[2].new=race..' '..name
        p[3].new=companions(race,others)
        p[5].new='в окружении '..G.inflect(others,2)..'. Изображено, как'
        p[7].new=verb..' в сообществе'
        quote(p[8])
        if year then p[9].new='в '..year..'-м году.'
        else p[9].new=p[9].new:gsub(' (%d+) года%.$',' %1-го года.') end
    end
end
local function engraving(p,journal)
    carving(p,journal)
    for i,word in ipairs(p) do
        if word.link<0 then
            local s=word.new
            local b,c,d,e,f,tail=table.unpack(p,i+1,i+6)
            if s:find('Работа относится к the foundation of$') and tail and b.kind==1 and c.new=='by' and f.kind==6
                and d.kind==6 and e.new=='of' then
                word.new=s:gsub('Работа относится к the foundation of$','Сюжет — основание поселения')
                quote(b,'.')
                c.new='Его основывает община'
                quote(d)
                e.new='из сообщества'
                quote(f)
                tail.new=tail.new:gsub('^in (%d+)%.','в %1-м году.')
            elseif s:find('Работа относится к the acceptance of$') and e and b.kind==0 and c.new=='as a member of' and d.kind==6 then
                word.new=s:gsub('Работа относится к the acceptance of$','На изображении показано, как')
                c.new='вступает в сообщество'
                quote(d)
                e.new=e.new:gsub('^in (%d+)%.','в %1-м году.')
            elseif s:find('Работа относится к by$') and c and b.kind==6 and c.link<0 then
                local year,victim,site=c.new:match('^in (%d+) в течение The Похищение of the (.-) at (.-)%.$')
                if year and not (victim..site):find('[a-zA-Z]') then
                    word.new=s:gsub('Работа относится к by$','Изображено похищение, которое совершает сообщество')
                    quote(b)
                    c.new='в '..year..'-м году в поселении «'..site..'». Жертва — '..victim..'.'
                end
            end
        end
    end
end

-- The same animal and people names also occur as personal names. Only
-- infer the divine aspect inside the group's introductory paragraph.
local faith={
    ['бог']={'бога','его'},['богиня']={'богиню','её'},['божество']={'божество','его'},
}
local function weapon_training(line)
    if not line then return end
    local arms={}
    for token in line:gsub(', and the ',', the '):gsub(' and the ',', the '):gmatch('[^,]+') do
        local weapon=G.trim(token):gsub('^the ','')
        local form=G.inflect(weapon,5)
        if form==weapon or form:find('[a-zA-Z]') then return end
        arms[#arms+1]=form
    end
    if #arms==0 then return end
    local list=#arms==1 and arms[1] or table.concat(arms,', ',1,#arms-1)..' и '..arms[#arms]
    return 'Наёмники совершенствуют навыки владения '..list..'.'
end
local function order(p,s)
    local race,kind,tail=s:match('^— ([^ ]+) (.-) from (.+)$')
    local people=race and G.d.peoples[race]
    if not people then return end
    local society
    if kind=='наёмник порядок' or kind=='разносторонний наёмник порядок' then
        society='орден наёмников'
    elseif kind=='наёмник компания' or kind=='разносторонний наёмник компания' then society='отряд наёмников'
    else return end
    if kind:find('^разносторонний') then society=society..' широкого профиля' end
    local function origin(home)
        return '— '..society..' из числа '..people..' в мире «'..home..'».'
    end
    if #p==2 then
        local world,arms=tail:match('^(.+) посвященный мастерству the (.+)%.$')
        if arms then
            local training=weapon_training(arms)
            if not training then return end
            p[2].new=origin(world)..' '..training
        elseif tail:find('%.$') and not tail:find('[a-zA-Z]') then p[2].new=origin(bare(tail))
        else return end
    elseif #p==3 or #p==4 then
        local worship=p[3].kind==0 and tail:match('^(.+) посвященный поклонению$')
        local ally=p[3].kind==6 and tail:match('^(.+) связано с$')
        if not (worship or ally) then return end
        if #p==4 then
            if p[4].link>=0 then return end
            local training=weapon_training(p[4].new:match('^и посвященный мастерству the (.+)%.$'))
            if not training then return end
            p[4].new=training
        end
        if worship then
            p[2].new=origin(worship)..' Наёмники поклоняются божеству по имени'
            p[3].new=bare(p[3].new)..'.'
        else
            local group=society:find('^отряд') and 'Отряд' or 'Орден'
            p[2].new=origin(ally)..' '..group..' связан с общиной'
            quote(p[3],'.')
        end
    else return end
    return true
end
local guilds={
    ['чеканщик']='чеканщиков',['шахтёр']='шахтёров',['ремесленник']='ремесленников',
    ['инкрустатор']='инкрустаторов',['каменотёс']='каменотёсов',['камнерез']='камнерезов',
    ['мастер по дереву']='мастеров по дереву',['резчик по дереву']='резчиков по дереву',
    ['металлург']='металлургов',['фермер']='фермеров',
}
local trades={smith='кузнец',armorsmith='бронник',craftsdwarf='ремесленник',craftsdwarves='ремесленник',
    craftsmen='ремесленник',tailor='портной'}
function G.guild_members(craft)
    local key=G.lower(craft)
    local base=key:gsub('s$','')
    local role=G.d.profession[key] or trades[key] or G.d.profession[base] or trades[base] or base
    return guilds[role] or lookup('craftspeople',role)
end
local function affiliation(p)
    if not p[1] or p[1].kind~=6 or not p[2] or p[2].link>=0 then return end
    local s=p[2].new:gsub('^was an? ','— ')
    if s:find(' наёмник ',1,true) and order(p,s) then return end
    if shape(p,6,-1,0,-1) then
        local race,world=s:match('^— ([^ ]+) религия (.+) сплочены поклонением$')
        local people=race and G.d.peoples[race]
        local animal,form,things=p[4].new:match('^an? (.-) ([^ ]+) of (.+)%.$')
        local god=faith[form]
        local followers=G.d.peoples[animal]
        if people and god and (followers or G.cases[animal]) then
            local spheres=G.spheres(things,false)
            if spheres=='' or spheres:find('[a-zA-Z]') then return end
            local many=spheres:find(', ',1,true) or spheres:find(' и ',1,true)
            p[2].new='— религиозная община '..people..' в мире «'..world..'». Здесь почитают '..god[1]..
                (followers and ' '..followers or '')..' по имени'
            p[3].new=p[3].new:gsub(',$','')
            if followers then p[3].new=p[3].new..'.' end
            p[4].new=(followers and '' or 'в облике '..G.inflect(animal,2)..'. ')..
                (many and 'Сферы ' or 'Сфера ')..god[2]..' влияния — '..spheres..'.'
            return
        end
    end
    if #p==2 then
        local nation,kind,home=s:match('^— ([^ ]+) ([^ ]+) (.+)%.$')
        if kind=='группа' then kind='сообщество' end
        if G.d.peoples[nation] and (kind=='цивилизация' or kind=='банда' or kind=='сообщество')
            and not home:find('[a-zA-Z]') then
            p[2].new='— '..kind..' '..G.d.peoples[nation]..' в мире «'..home:gsub('^из ','')..'».'
            return
        end
        local race,world=s:match('^— ([^ ]+) сборище оборванцев (.+)%.$')
        if race and G.d.peoples[race] then
            p[2].new='— община '..G.d.peoples[race]..'-изгоев в мире «'..world..'».'
            return
        end
        local kind,home=s:match('^— (.+) из (.+)%.$')
        if kind=='труппа' or kind=='торговая компания' then
            p[2].new='— '..kind..' в мире «'..home..'».'
            return
        end
    end
    local craft,guild=s:match('^— (.+) гильдия from (.+)%.$')
    local members=#p==2 and craft and G.guild_members(craft)
    if members then
        p[2].new='— гильдия '..members..' в мире «'..guild..'».'
        return
    end
    if #p<3 then return end
    local race,world=s:match('^— ([^ ]+) наёмник порядок from (.+) посвященный поклонению$')
    if race and G.d.peoples[race] and shape(p,6,-1,0,-1) then
        local arms=p[4].new:match('^и известен их использование в the (.+)%.$')
        if arms then
            p[2].new='— орден наёмников из числа '..G.d.peoples[race]..' в мире «'..world..'». Члены ордена поклоняются божеству по имени'
            p[3].new=bare(p[3].new)..'.'
            p[4].new='Их излюбленное оружие — '..arms:gsub(' and the ',' и ')..'.'
        end
    end
end
local dated_events={['началась.']='начинается война',['закончилась.']='завершается война',
                    ['произошло.']='происходит событие'}
local function age_of_powers(p)
    if not p[1] or p[1].link>=0 then return end
    if shape(p,-1,11,-1) and dated(p) then
        local verb=dated_events[p[3].new]
        if not verb or p[2].new:find('[a-zA-Z]') then return end
        p[1].new=p[1].new..' '..verb
        quote(p[2],'.')
        p[3].new=''
        return
    elseif #p==1 then
        local age,tail=p[1].new:match('^(The Age of [A-Z][a-z]+) was a time when ([^%.]+%.)$')
        if age and not tail:find('[a-zA-Z]') then
            local title=G.epoch(age)
            if title:find('^Эпоха ') then p[1].new=title..' — время, когда '..tail end
        end
        return
    end
    local name=p[1].new:match('^The (Эпоха [^%.]+) was a time when the$')
    if not name or name:find('[a-zA-Z]') then return end
    local prefix=G.epoch(name)..' — время, когда в мире '
    if shape(p,-1,0,-1) and p[3].new=='были единственной великой силой в мире.' then
        p[1].new=prefix..'оставалась лишь одна великая сила —'
    elseif shape(p,-1,0,-1,0,-1) and p[3].new=='and the' and p[5].new=='были единственными великими силами во всём мире.' then
        p[1].new=prefix..'оставались лишь две великие силы —'
        p[3].new='и'
    else return end
    p[#p-1].new=bare(p[#p-1].new)..'.'
    p[#p].new=''
end
local function mythology(p)
    if shape(p,-1,0,-1,0) and dated(p) then
        if p[3].new=='received the worship of' then
            p[1].new=p[1].new..' у божества по имени'
            p[3].new='появляется новый почитатель. Это'
        elseif p[3].new=='began worshipping' then
            p[3].new='начинает поклоняться божеству по имени'
        end
        return
    end
    if not shape(p,-1,0,-1) then return end
    local force,region=p[1].new:match('^(.+) was a force which was said to permeate (.+)%.$')
    if force or p[1].new:find('в своём роде%.') or p[1].new:find(' — зомби%. Неведомые силы оживили тело ')
        or (p[1].new:find('Год рождения — %d+%.') and p[1].new:find('родители неизвестны%.')) then
        local topics=p[3].new:match('^was associated with (.+)%.$')
        local spheres=topics and G.spheres(topics,true)
        if spheres and spheres~='' and not spheres:find('[a-zA-Z]') then
            if force then p[1].new=force..' — сила, которая, по преданию, пронизывала '..region..'.' end
            p[1].new=p[1].new..' Имя'
            quote(p[2])
            p[3].new='связывали '..spheres..'.'
        end
        return
    end
    if p[1].new:find(' — божество из мифов .+%. Имя$') then
        local creature,rest=p[3].new:match('^was most often depicted as an? ([^%.]+) and» (связывали .+%.)$')
        if G.cases[creature] and p[2].new:find('^«[^«»]+$') and not rest:find('[a-zA-Z]') then
            p[1].new=p[1].new:gsub(' Имя$',' Божество по имени')
            p[2].new=p[2].new:sub(2)
            p[3].new='чаще всего изображали в облике '..G.inflect(creature,2)..'. Этот образ '..rest
        end
        return
    end
    if p[1].new:find(' — божество из мифов .+%.$') then
        local form,sex,race,rest=p[3].new:match('^чаще всего предстаёт на изображениях в облике ([a-z]+)а ([a-z]+) ([^%.]+)%. (Этот образ связывали .+%.)$')
        local aspect,topic,gender=p[3].new:match('^чаще всего предстаёт в облике (.+) and was associated with (.+) ([^ ]+ пола)%.$')
        if (form=='rotting' or form=='skeletal') and G.cases[race] and (sex=='male' or sex=='female') and not rest:find('[a-zA-Z]') then
            local body=form=='skeletal' and 'скелета ' or 'разлагающегося тела '
            p[3].new='чаще всего изображали в виде '..body..G.inflect(race,2)..
                (sex=='male' and ' мужского пола. ' or ' женского пола. ')..rest
        elseif aspect and (gender=='мужского пола' or gender=='женского пола') then
            local spheres=G.spheres(topic,true)
            if not spheres or spheres=='' or (aspect..spheres):find('[a-zA-Z]') then return end
            p[3].new='чаще всего изображали в облике '..aspect..' '..gender..'. Этот образ связывали '..spheres..'.'
        else return end
        p[1].new=p[1].new..' Божество по имени'
        return
    end
    local name,group=p[1].new:match('^(.+) was a deity that occurs in the myths of (.+)%.$')
    if not name or group:find('[a-zA-Z]') then return end
    local aspect,topics=p[3].new:match('^was most often depicted as an? (.+) and was associated with (.+)%.$')
    if not aspect then return end
    local form='в облике '
    if aspect:find('^rotting ') then form='в виде разлагающегося тела ' aspect=aspect:sub(9)
    elseif aspect:find('^skeletal ') then form='в виде скелета ' aspect=aspect:sub(10) end
    local sex,race=aspect:match('^([a-z]+) (.+)$')
    if sex and sex~='male' and sex~='female' then return end
    race=race or aspect
    if not G.cases[race] then return end
    local spheres=G.spheres(topics,true)
    if spheres=='' or spheres:find('[a-zA-Z]') then return end
    local gender=sex=='male' and ' мужского пола' or sex=='female' and ' женского пола' or ''
    name=name:gsub('^(.-) — (.+)$','%1 по прозвищу «%2»')
    p[1].new=name..' — божество из мифов сообщества «'..group..'». Божество по имени'
    p[3].new='чаще всего изображали '..form..G.inflect(race,2)..gender..'. Этот образ связывали '..spheres..'.'
end
local function scouts(p)
    if #p<6 or p[2].kind~=6 or p[3].link>=0 then return end
    local tail=G.trim(p[#p].new)
    if p[#p].link<0 and p[#p-1].kind==6 and p[#p-2].kind==0 and G.trim(p[#p-2].new):find('%.$')
        and (p[3].new:find('^напада[ею]т на') or p[3].new=='напало на сообщество') then
        local who=tail=='нанимаются к нападающим в качестве разведчиков.' and 'нападающие'
            or tail=='нанимаются к защитникам в качестве разведчиков.' and 'защитники'
        if who then
            p[#p-1].new='Отряд «'..bare(G.trim(p[#p-1].new))..'»'
            p[#p].new=who..' наняли для разведки.'
            return
        end
    end
    if not p[3].new:find('^напада[ею]т на') then return end
    for i=5,#p do
        local word=p[i]
        if word.link<0 and p[i-1].kind==6 then
            local lead=p[i-2]
            local side,tail=word.new:match('^were hired as scouts by the ([a-z]+)%.(.*)$')
            local who=side=='attackers' and 'нападающие' or side=='defenders' and 'защитники'
            if who and lead.new:sub(-1)=='.' then
                quote(p[i-1])
                word.new='— отряд, который '..who..' нанимают '..G.terms.clause['as scouts.']..tail
            elseif word.new:match('^as scouts ?%.$') and lead.new:find('нанимают$') then
                word.new=G.terms.clause['as scouts.']
            end
        end
    end
end

-- The encounter can be embedded in the history of the site or the
-- community. Check the two repeated figure ids before declining either.
local function blackmail(p,journal)
    if not dated(p,G.trim(p[1].new)) or p[2].kind~=0 or p[4].kind~=0 or p[3].link>=0 then return end
    for i=9,#p-2 do
        local a,b,c,d=p[i-1],p[i],p[i+1],p[i+2]
        if a.kind==0 and a.id==p[4].id and c.kind==0 and c.id==p[2].id and b.link<0 and d.link<0
            and G.trim(b.new)=='отнёсся с уважением' and (G.trim(d.new)=='и согласился.' or G.trim(d.new)=='и соглашается.') then
            local leader=person_case(c,3,journal)
            if leader then
                b.new='относится с уважением к'
                c.new=leader
                d.new='и соглашается.'
            end
            if G.trim(p[3].new)=='вовлекает в заговор дружественный спортсмен' then
                local friend=person_case(p[4],4,journal)
                if friend then
                    p[3].new='вовлекает в заговор товарища по спорту,'
                    p[4].new=friend..','
                end
            end
            return
        end
    end
end

-- In the biography's list of related figures the label describes the
-- linked person. The page owner and the spelling of a name cannot tell
-- us the sex of that figure. Keep the native label if its id is unknown.
local related_labels={
    ['любовник']={'возлюбленный','возлюбленная'},
    ['бывший супруг/супруга']={'бывший супруг','бывшая супруга'},
    ['умерший супруг/супруга']={'умерший супруг','умершая супруга'},
    ['бывший ученик']={'бывший ученик','бывшая ученица'},
    ['бывший наставник']={'бывший наставник','бывшая наставница'},
    ['ученичество']={'ученик','ученица'},
    ['хозяин']={'наставник','наставница'},
}
local function related_figure(who,detail,journal)
    if not journal or not journal.id or not journal.linked_person or who.id==journal.id
        or not who.id or who.id<0 or not who.new:find(', *$') then return end
    local label,tail=G.trim(detail.new):match('^([^,]+)(.*)$')
    local forms=related_labels[label]
    if not forms then return end
    if tail~='' and not tail:match('^, род%. %d+$') and not tail:match('^, ум%. %d+$')
        and not tail:match('^, род%. %d+ ум%. %d+$') then return end
    if label=='хозяин' and not (journal.is_mentor and journal:is_mentor(who.id)) then return end
    local _,female=journal:linked_person(who,1)
    if female==nil then return end
    detail.new=forms[female and 2 or 1]..tail
    return true
end
-- The native dictionary sometimes translates every fragment separately.
-- Revisit only the dated link layouts whose pieces still need joining.
local function translated_event(p)
    if #p<5 or p[1].link>=0 or p[3].link>=0 or not dated(p,G.trim(p[1].new)) then return false end
    local verb=G.trim(p[3].new)
    if p[2].kind==6 then
        if #p==14 and copying[verb] then return true end
        if #p==9 and (verb=='охраняемая дань от' or verb=='добивается выплаты дани от') then return true end
        if #p==5 and (verb=='объявил' or verb=='объявляет') then return true end
        if defeated[verb] then
            if verb=='побеждён' then return true end
            for i=5,#p,2 do
                local s=G.trim(p[i].new)
                if s=='и установлен' or s=='и взял на себя' or s=='и разрушен' or s=='Новое правительство было названо' then return true end
            end
        end
    elseif p[2].kind==0 and #p==8 then
        return verb=='проложил' or verb=='разбивает' or verb=='как символ власти в пределах' or verb=='как знак власти в сообществе'
    elseif (p[2].kind==2 or p[2].kind==3) and (#p==8 or #p==9) then
        local reason=G.trim(p[#p==8 and 5 or 7].new)
        return reason=='чтобы освещать' or reason=='чтобы почтить память'
    end
    return false
end
function G.annals(parts,journal)
    if shape(parts,-1,4,-1,6,-1,1) and parts[3].new=='присоединяются к'
        and parts[1].new:find(' представителей народа «',1,true) then
        parts[4].new=G.group_dative(parts[4].new)
    end
    if shape(parts,-1,0,-1,0,-1,1) and parts[5].new:find('выведать друг у друга тайны в$') then
        local site=journal and journal:linked_site(parts[6],false) or 'поселении'
        parts[5].new=parts[5].new..' '..site
    end
    if (#parts==6 or #parts==7) and parts[2].kind==6 and merchants(parts) then return end
    -- This native variant is already entirely in Russian. It can appear
    -- before the historical event index is ready to identify the giver.
    if #parts==8 and parts[3].new=='преподносит' and parts[5].new=='в дар' and parts[7].new=='из'
        and shape(parts,-1,0,-1,'artifact',-1,0,-1,6) then parts[3].new='предлагает' end
    if #parts>=7 and #parts<=9 and parts[1].link<0 and parts[1].new:find('^На предмете — изображение из ') then
        depicted_event(parts,journal)
    end
    if #parts==2 and parts[1].kind==0 and parts[2].link<0 and related_figure(parts[1],parts[2],journal) then return end
    if #parts==3 and parts[2].kind==11 and dated_events[parts[3].new] then
        if parts[2].new:find('[a-zA-Z]') then persecution(parts) end
        return age_of_powers(parts)
    end
    if #parts>=11 and parts[3].new:find('^вовлекает в заговор ') then blackmail(parts,journal) end
    if (#parts==4 or #parts==6) and parts[#parts].kind==1 and site_battle(parts) then return end
    -- "Became the master of" also denotes an office in an organisation.
    -- Its link is type 6. An apprentice is a historical figure (type 0).
    if shape(parts,-1,0,-1,6) and parts[3].new=='становится наставником' then
        parts[3].new='становится главой'
        return
    end
    local needed=#parts>=6 and parts[2].kind==0 and parts[3].link<0
        and (parts[3].new:find('коррумпир',1,true) or parts[3].new:find('склоняет к сговору',1,true)
            or parts[3].new:find('пытается склонить к сговору',1,true))
        or #parts==8 and (parts[3].new=='подчинялся' or parts[3].new=='подчиняет себе')
            and shape(parts,-1,0,-1,0,-1,6,-1,1)
        or G.old_plot_reply(parts)
    if not needed then
        for _,a in ipairs(parts) do
            if a.new:find('[a-zA-Z]') then needed=true break end
        end
    end
    if not needed and not translated_event(parts) then
        if #parts==2 and parts[1].kind==6 then affiliation(parts) end
        if #parts>=6 and parts[2].kind==6 and parts[#parts-1].kind==6 and parts[#parts].link<0 then scouts(parts) end
        if #parts==4 and claim(parts) then return end
        if (#parts==6 or #parts==8) and (heirloom(parts,journal) or receipt(parts) or spoils(parts,journal)) then return end
        previous_owner(parts,journal)
        return G.career(parts,journal)
    end
    -- Moving punctuation onto the preceding link can leave an empty
    -- non-link slot. Omit it only from the matching view, never from the box.
    local p={}
    for _,a in ipairs(parts) do
        -- Native substitutions can leave unused word slots at the end
        -- of a figure link, even after the possessive apostrophe.
        if a.link<0 or a.kind==0 and a.new:find(' $') then a.new=G.trim(a.new) end
        if a.link>=0 or a.new~='' then p[#p+1]=a end
    end
    if #p==0 then return end
    if shape(p,0,-1) then
        local year=p[2].new:match('^d%. (%d+)$')
        if year then p[2].new='ум. '..year return end
        local birth=p[2].new:match('^b%. (%d+)$')
        if birth then p[2].new='род. '..birth return end
        local number=p[2].new:match('^(.+) kills?$')
        local dates,count
        if number then dates,count=number:match('^(.+), ([^ ]+)$') end
        if dates and (dates:match('^род%. %d+ ум%. %d+$') or dates:match('^род%. %d+$') or dates:match('^ум%. %d+$')) then
            local n=G.d.num[count] or count:match('^%d+$')
            if n and p[1].new:sub(-1)==',' then
                p[2].new=dates:gsub(' ум%. ', ', ум. ')..'. Убийств — '..n
                return
            end
        end
        local total=number and (G.d.num[number] or number:match('^%d+$'))
        if total and p[1].new:sub(-1)==',' then
            p[1].new=bare(p[1].new)..'.'
            p[2].new='Убийств — '..total
            return
        end
        local born,died=p[2].new:match('^b%. (%d+) d%. (%d+)$')
        if born then
            p[2].new='род. '..born..', ум. '..died
            p[1].new=p[1].new:gsub('^зомби ([^ ,]+),$',function(animal)
                if G.cases[animal] and not animal:find('-',1,true) then return animal..'-зомби,' end
            end)
            return
        end
    end
    if shape(p,-1,0,-1) and (p[3].new=='возвращается в unknown lands.' or p[3].new=='returned to unknown lands.') then
        p[3].new=G.terms.clause['returned to unknown lands.']
        return
    end
    if shape(p,-1,0,-1) and p[1].new=='Предмет это шедеврального исполнения изображение of' then
        local material=p[3].new:match('^in (.+)%.$')
        if material and not material:find('[a-zA-Z]') then
            p[1].new='На предмете — искусно выполненное изображение. На нём'
            p[2].new=bare(p[2].new)..'.'
            p[3].new='Изображение вырезано из '..G.gen(material)..'.'
        end
    end
    if previous_journey(p) or spoils(p,journal) then return end
    age_of_powers(p)
    mythology(p)
    affiliation(p)
    appointments(p)
    arrivals(p)
    conflict(p)
    scouts(p)
    if shape(p,-1,'artifact',-1,0) and p[3].new=='was made a family heirloom by' then
        quote(p[2])
        p[3].new=G.terms.clause['was made a family heirloom by']
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' and p[5].new=='символом самого возвышенного cloutа.' then
        quote(p[4])
        p[5].new='знаком должности «'..G.legend_office('most exalted clout')..'».'
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' and p[5].new=='символом absoluteа hedge.' then
        quote(p[4])
        p[5].new='знаком должности «'..G.legend_office('absolute hedge')..'».'
    elseif shape(p,-1,'artifact',-1,0) and p[3].new=='was created by' then
        -- A type 3 link can be an inscribed slab. The maker of the
        -- physical object need not have written the text on it.
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='создаёт'
    elseif shape(p,-1,0,-1,6) and (p[3].new=='laid a series of oppressive edicts upon'
            or p[3].new=='lifted numerous oppressive laws from') then
        p[3].new=G.terms.clause[p[3].new]
        quote(p[4],'.')
    end
    G.career(p,journal)
    G.long_history(p,journal,shape,quote,bare)
    if shape(p,-1,0,-1,6,-1,1) and p[3].new:find('^пожирает [a-z]') then
        local prey=p[3].new:match('^пожирает ([a-z ]+) из общины$')
        local forms=G.terms.role[prey]
        if forms then p[3].new='пожирает '..forms[4]..' из общины' end
    end
    if (#p==6 or #p==8) and p[2].kind==0 and p[#p].kind==1 and p[#p].new:find('Товар — .+%.$') then
        p[#p].new=G.trade_goods(p[#p].new)
    end
    raid(p)
    places(p,journal)
    apprentices(p,journal)
    casualties(p,journal)
    -- Both the native-name path and the printed gloss can leave the
    -- victim's given name and surname indeclinable. Mark the case on
    -- the species instead. Do this after both injury handlers have run.
    if p[3] and p[3].wound_verb and p[3].new:find('^'..p[3].wound_verb..' ') then
        local name,race=p[2].new:match('^(.+) %(([^()]+)%)$')
        if race then
            local noun=G.inflect(race,3)
            local base=G.personal_case(name,false,3)
            if noun~=race and base==name then p[2].new=noun..' по имени '..name end
        end
    end
    rituals(p,journal)
    groups_of_figures(p,journal)
    disguise(p)
    family(p)
    relationships(p,journal)
    courts(p)
    relations(p)
    assignment(p,journal)
    false_charges(p,journal)
    administration(p,journal)
    leadership(p)
    formation(p)
    groups(p)
    trade(p)
    persecution(p)
    festival(p)
    buildings(p)
    previous_owner(p,journal)
    artifacts(p,journal)
    praise(p)
    dedicated(p)
    owners(p,journal)
    engraving(p,journal)
end
end
