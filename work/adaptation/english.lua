-- Older worlds can retain English species, occupations and procedural prose.
-- Match whole labels, never substrings of personal names or user quotations.
return function(G)
local roles,events,beasts,shapes,materials={},{},{},{},{}
local terms={people={},occupation={},career={},site={},material={},quality={},role={},feature={},motion={},shade={},titles={},
             lineage={},execution={},curse={},instrument={},origin={},
             epithet={},dedication={},inscription={},work={},plural={},parchment={},
             sentence={},wound={},mood={},dispute={},clause={},report={},bond={},duel={},
             construction={},journey={},abduction={},structure={},death={}}
local f=assert(io.open('df-ru/adaptation/legend_terms.tsv','rb'))
for row in f:lines() do
    local v=G.words(row:gsub('\r$',''),'\t')
    local kind,en,ru=v[1],v[2],v[3]
    if kind=='role' then
        local head,rest=en:match("^([a-z']+)(.*)$")
        local list=roles[head] or {}
        local forms={table.unpack(v,3)}
        terms.role[en]=forms
        -- Generated Russian worlds use the species itself as the lookup key.
        -- Not all biome adjectives exist in the general modifier dictionary.
        if en:match(' titan$') then G.cases[ru]=G.cases[ru] or forms end
        local function add(s) list[#list+1]={s,forms,en} end
        add(rest)
        local mixed={[' devil']=' дьявол',[' demon']=' демон',[' monster']=' чудовище',
            [' fiend']=' исчадие',[' roc']=' рух',[' hydra']=' гидра',[' dragon']=' дракон',[' zombie']=' зомби'}
        if mixed[rest] then add(mixed[rest]) end
        if en=="night's nightmare" then add(' ночной кошмар') end
        if en=='brute spouse of the night' then add(' spouse из nightа') end
        if en=='husband of the twilight horror' then add(' из сумеречного ужаса') end
        if rest:find(' of the ',1,true) then
            add((rest:gsub(' of the ',' of, ')))
            add((rest:gsub(' of the ',' of ')))
        end
        roles[head]=list
    elseif kind=='lineage' then
        local creature=en:match('^an? ([a-z]+) of {1}$')
        terms.lineage[creature]={table.unpack(v,3)}
    elseif kind:sub(1,5)=='title' then
        terms.titles[en]={kind:sub(6),ru}
    elseif kind=='job' then G.cases[en]=G.cases[en] or {table.unpack(v,2)}
    elseif kind=='event' then events[en]=ru
    elseif kind=='beast' then beasts[en]=ru
    elseif kind=='shape' then shapes[en]={ru,v[4]}
    elseif kind=='site' or kind=='structure' then terms[kind][en]={ru,v[4],v[5],v[6]}
    elseif kind=='shade' then terms.shade[en]={table.unpack(v,3)}
    elseif kind=='material' then materials[en]=v[4] terms.material[en]=ru
    elseif terms[kind] then terms[kind][en]=ru end
end
f:close()
for _,list in pairs(roles) do table.sort(list,function(a,b) return #a[1]>#b[1] end) end

local races={}
for _,race in ipairs({'дварф','эльф','гоблин','человек','горлак','кобольд'}) do
    for i=1,6 do
        local key=G.inflect(race,i)
        races[key]=races[key] or i
    end
end
local ending={['а']=2,['я']=2,['ы']=2,['у']=3,['ю']=3,['ом']=5,['ем']=5,['е']=6}
local function governed(prefix)
    if prefix:match('от руки$') or prefix:match('от выстрела$') or prefix:match('от натиска$') then return 2 end
    if prefix:match(' к$') or prefix:match('помогает$') or prefix:match('в дар$') then return 3 end
    if prefix:match('нападает.- на$') or prefix:match('убивает$') or prefix:match('встречает$')
        or prefix:match('похищает$') or prefix:match('сражает$') or prefix:match('пожирает$')
        or prefix:match('распинает$') or prefix:match('ставит$') or prefix:match('ставят$')
        or prefix:match('превращает в$') then return 4 end
    if prefix:match('сражается с$') or prefix:match('схватку с$') or prefix:match('стычку с$') then return 5 end
end
G.governed_case=governed
-- DF may decline just the first word of a species before inserting a
-- creator's name from an older world. Only match the leading descriptor
-- of a figure or a known death clause. Never rewrite a quoted nickname.
local russian='[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]*'
local function created(s,lead)
    if not s:find("'s",1,true) and not s:find(' of ',1,true) then return end
    local prefix,body=s:match('^(.-от руки )(.+)$')
    if not prefix then prefix,body=s:match('^(the )(.+)$') end
    if not prefix then prefix,body=s:match('^(an? )(.+)$') end
    if not prefix then
        -- A child in a family tree has a single linked caption. DF uses
        -- "the" between the name and the species before caption cleanup.
        prefix,body=s:match('^([^,«»":%.]+) the ([^,]+,)$')
        if prefix then prefix=prefix..', ' end
    end
    if not prefix then prefix,body=s:match('^([^,«»"]+, "[^"]+", %([^%)]+%) )(.+)$') end
    if not prefix then prefix,body=s:match('^([^,«»"]+, "[^"]+", )(.+)$') end
    if not prefix then prefix,body=s:match('^([^,«»":%.]+, )([^,]+,?)$') end
    if not prefix then prefix,body=s:match('^([^,«»":%.]+ — )(.+%. .+)$') end
    if not prefix then prefix,body='',s end
    local owner,tail,kind,rest=body:match("^([A-Z][^ ,%.!%?«»\"']+)'s("..russian..") ([a-z]+)(.*)$")
    if not owner then
        owner,tail,rest=body:match("^([A-Z][^ ,%.!%?«»\"']+)'s("..russian..") ночной кошмар(.*)$")
        if owner then kind='nightmare' end
    end
    if not owner then
        kind,tail,owner,rest=body:match('^([a-z]+)('..russian..') of ([A-Z][^ ,%.!%?«»"]+)(.*)$')
    end
    if not owner or not terms.lineage[kind] or (tail~='' and not ending[tail]) then return end
    if rest~='' and not rest:find('^[ ,%.!%?]') then return s end
    local who=G.generated_owner(owner)
    if not who then return s end
    local ix=governed(G.trim(prefix)) or governed(lead or '') or ending[tail] or 1
    -- Raised night creatures can have both an origin and an undead title.
    -- The latter is a second description of the same creature.
    local title,person,stop=rest:match('^ ([a-z ]+) ([А-ЯЁ][^«»"%.%,]+)([%.%,]?)$')
    if title and terms.role[title] then
        local origin=terms.lineage[kind][1]:gsub('{1}',function() return who end)
        return prefix..terms.role[title][ix]..' '..person..' ('..origin..')'..stop
    end
    local role,after=rest:match('^ ([a-z ]+)([%,%.].*)$')
    if not role then role,after=rest:match('^ ([a-z ]+)$'),'' end
    if role and terms.role[role] then rest=', '..terms.role[role][ix]..after end
    return prefix..terms.lineage[kind][ix]:gsub('{1}',function() return who end)..rest
end
function G.plural_creature(s)
    if terms.plural[s] then return terms.plural[s] end
    local word,owner=s:match('^([a-z]+) of ([A-Z][^ ,%.]+)$')
    local frame=word and terms.plural[word..' of {1}']
    if not owner then
        owner,word=s:match("^([A-Z][^ ,%.]+)'s ([a-z]+)$")
        frame=word and terms.plural["{1}'s "..word]
    end
    local who=frame and G.generated_owner(owner)
    if who then return (frame:gsub('{1}',function() return who end)) end
end
local mixed_spouses={
    ['тролль consort of, night']={'troll consort of the night',1},
    ['тролля consort of, night']={'troll consort of the night',2},
    ['троллю consort of, night']={'troll consort of the night',3},
    ['троллем consort of, night']={'troll consort of the night',5},
    ['полуночное чудовище bridegroom']={'midnight monster bridegroom',1},
    ['полуночного чудовища bridegroom']={'midnight monster bridegroom',2},
}
-- In some old worlds DF saved a bare English description instead of a
-- name. Resolve the entire owner against a known historical figure.
local function corpse(text)
    local key=text:match("^([A-Z][^ ,%.\"']+ [A-Z][a-z]+)'s corpse$")
    if not key then return end
    local name,sex=G.portrait_subject(key)
    if name and (sex==0 or sex==1) then return G.generated_person_case(name,sex==0,2) end
end
local function label(s,lead)
    if not s:find('[a-z]') then return s end
    if s:find("'s corpse",1,true) then
        local owner=corpse(s)
        if owner then return 'Тело '..owner end
    end
    local named=created(s,lead)
    if named then return named end
    if s:find(' consort ',1,true) or s:find(' bridegroom',1,true) then
        for prefix,item in pairs(mixed_spouses) do
            if s:sub(1,#prefix)==prefix and (#s==#prefix or s:sub(#prefix+1,#prefix+1):find('[ .,]')) then
                return terms.role[item[1]][governed(lead or '') or item[2]]..s:sub(#prefix+1)
            end
        end
    end
    local pos=1
    while pos<=#s do
        local start,stop,head,tail=s:find("([a-z][a-z']*)([абвгдеёжзийклмнопрстуфхцчшщъыьэюя]*)",pos)
        if not start then break end
        pos=stop+1
        local list=roles[head]
        if list and (tail=='' or ending[tail]) and (start==1 or s:sub(start-1,start-1):find('[ (,]')) then
            local left=s:sub(1,start-1)
            local _,quotes=left:gsub('"','')
            if not left:match('«[^»]*$') and quotes%2==0 then
                for _,entry in ipairs(list) do
                    local rem,forms,en=entry[1],entry[2],entry[3]
                    local last=stop+#rem
                    if s:sub(stop+1,last)==rem and (last==#s or s:sub(last+1,last+1):find('[ ,%.%!%?:%)]')) then
                        local race=left:match('([^ ,]+) $')
                        local race_case=race and races[race]
                        local ix=race_case or governed(start==1 and (lead or '') or G.trim(left)) or ending[tail] or 1
                        local term=forms[ix]
                        if race_case and en=='necromancer' then
                            left=left:sub(1,-2)..'-'
                        elseif race_case and (en=='light follower' or en=='shining shaman' or en=='servant below') then
                            left=left:sub(1,-2)..', '
                        elseif race_case and (en=='doomed hunter' or en=='dismal butcher' or en=='diseased ghoul'
                                or en=='sepulcher ghoul' or en=='ghoul' or en=='mummy' or en=='corrupted zombie') then
                            left=left:sub(1,#left-#race-1)
                            term=term..'-'..race
                        end
                        s=left..term..s:sub(last+1)
                        pos=#left+#term+1
                        break
                    end
                end
            end
        end
    end
    return s
end
local describe=G.bestiary(shapes,materials,beasts,terms)
local pronouns={He='Он',She='Она',It='Оно'}
local feminine={['поэт']='поэтесса',['артист']='артистка',['исполнитель']='исполнительница',
    ['танцор']='танцовщица',['охотник']='охотница',['учёный']='учёная',['гость']='гостья',
    ['посетитель']='посетительница',['житель']='жительница',['гражданин']='гражданка',
    ['предводитель']='предводительница',['управляющий']='управляющая',['наёмник']='наёмница',
    ['искатель приключений']='искательница приключений',['преступник']='преступница',
    ['трактирщик']='трактирщица',['прядильщик']='прядильщица',['травник']='травница',
    ['дояр']='доярка',['паломник']='паломница',['монах']='монахиня',['разведчик']='разведчица',
    ['пророк']='пророчица',['дрессировщик']='дрессировщица',['земледелец']='земледелица',
    ['разносчик']='разносчица',['торговец']='торговка',['рыбак']='рыбачка',['писатель']='писательница'}
feminine['крестьянин']='крестьянка'
feminine['портной']='портниха'
feminine['вор']='воровка'
feminine['мастер-вор']='искусная воровка'
G.feminine_job=feminine
local people,occupations={},{}
for en,ru in pairs(terms.people) do people[en]=ru people[ru]=ru end
for en,ru in pairs(terms.occupation) do occupations[en]=ru occupations[ru]=ru end
local captions=G.d.profession or {}
for _,ru in pairs(captions) do occupations[ru]=ru end
-- Captions use title case, and the game can already have translated
-- the profession while leaving its surrounding sentence in English.
-- Limit case folding to dictionary lookups, never the subject's name.
local function known_job(s)
    if not s then return end
    local key=G.lower(s)
    return occupations[key] or G.d.office[s] or G.d.office[key] or captions[key]
        or (G.report_role and G.report_role(key))
end
local function identity(s,g)
    if not s:find(' is ',1,true) then return end
    local subject,what=s:match('^(.-) is an? (.+)$')
    if not subject then subject,what=s:match('^(.-) is the (.+)$') end
    if not subject or not (pronouns[subject] or subject:match('^[А-ЯЁ]')) then return end
    local body=people[G.lower(what)] or known_job(what)
    if not body then
        local race,job=what:match('^([^ ]+) (.+)$')
        local person=race and people[G.lower(race)]
        if person then
            local term=known_job(job) or label(job)
            if subject=='She' or subject=='Она' or (not pronouns[subject] and g==2) then
                term=feminine[term] or term
            end
            if term and not term:find('[a-zA-Z]') then
                body=term=='некромант' and person..'-'..term or person..', '..term
            end
        elseif roles[what:match("^([a-z']+)")] or what:find("'s",1,true) then
            body=label(what)
        end
    end
    if not body or body:find('[a-zA-Z]') then return end
    if subject=='She' or subject=='Она' or (not pronouns[subject] and g==2) then
        body=feminine[body] or body
    end
    return (pronouns[subject] or subject)..' — '..body
end
local function prose(s)
    if events[s] then return events[s] end
    if not s:find('[a-z]') then return s end
    local old=s:match('^На плите начертано: "([^"]+)"%.$')
    if old then
        local new=G.old_inscription(old)
        if new then return 'На плите начертано: «'..new..'».' end
        return s
    end
    local from,changed=s:match('^(из .- в )([a-zA-Z][^«»"%.]+)%.$')
    if from then
        if terms.role[changed] then return from..terms.role[changed][4]..'.' end
        local creature=created(changed,'превращает в')
        if creature and not creature:find('[a-zA-Z]') then return from..creature..'.' end
    end
    local name,suffix=s:match('^([a-z ]+)( %(.%): %d+ .*)$')
    if name and terms.plural[name] then return terms.plural[name]..suffix end
    if name and terms.role[name] then return terms.role[name][1]..suffix end
    local remains=s:match("^This nameless being was (.+)'s corpse, animated by unknown forces%.$")
    if remains then
        local owner=corpse(remains.."'s corpse")
        if owner then return 'Это безымянное существо — тело '..owner..', оживлённое неведомыми силами.' end
    end
    s=s:gsub(', animated by unknown forces%.','. К жизни это существо вернули неведомые силы.')
    s=s:gsub('^This nameless being was ([^%.]+)%. К жизни это существо вернули неведомые силы%.$',
             'Прежде это безымянное существо звали %1. К жизни его вернули неведомые силы.')
    s=s:gsub('^([^%.]+) was ([^%.]+)%. К жизни это существо вернули неведомые силы%.$',
             '%1 — существо, которое прежде звали %2. К жизни его вернули неведомые силы.')
    s=s:gsub('^(во время события «[^«»]*набег на [^«»]+%. Нападающий — )([^«»]+)»',function(pre,attacker)
        return pre..label(attacker)..'»'
    end)
    s=s:gsub('во время события «Нападение ([^«»]+) на ',function(attacker)
        return 'во время события «Нападение '..label(attacker,'от руки')..' на '
    end)
    local intro=identity((s:gsub('%.$','')))
    if intro then return intro..(s:match('%.$') or '') end
    if s:find(' — ',1,true) or s:find('от руки ',1,true) or s:find('от натиска ',1,true)
        or s:find('от выстрела ',1,true) or s:find('стычку с ',1,true) or s:find('^пожирает ') then s=label(s) end
    return describe(s)
end
G.english_label=label
G.english_prose=prose
G.person_intro=identity
G.terms=terms
G.old_materials=materials
return {}
end
