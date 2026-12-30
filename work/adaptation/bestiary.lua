-- Procedural descriptions already stored in an English save. Assemble only
-- recognised combinations. An unfamiliar shape, colour or clause is left intact.
return function(G)
-- The old Russian raws give elk and moose the same names. A journal
-- row points into the current world's combined caste index, independent
-- of both the sorted screen and the order in a different save.
local wapiti={
    ELK={'лось','вапити','A large hooved animal found roaming wild in temperate forests. The males have long antlers.'},
    GIANT_ELK={'гигантский лось','гигантский вапити','A huge monster in the form of an elk.',
        'Огромное чудовище в облике вапити.'},
    ELK_MAN={'человек-лось','человек-вапити','A person with the head of an elk.',
        'Человек с головой оленя вапити.'},
}
function G.bestiary_wapiti(item,source)
    local id=item.ck and item.ck.combined_caste_id
    if not id or id<0 or not item.list_name or not item.p_list_name then return end
    local creatures=df.global.world.raws.creatures
    local races,castes=creatures.list_creature,creatures.list_caste
    if not races or not castes or #races~=#castes or #races~=creatures.num_caste or id>=#races then return end
    local r,c=races[id],castes[id]
    if not r or r<0 or r>=#creatures.all or not c or c<0 then return end
    local raw=creatures.all[r]
    local row=raw and wapiti[raw.creature_id]
    if not row or raw.name[0]~=row[1] or c>=#raw.caste then return end
    local caste=raw.caste[c]
    if not caste or (caste.sex~=0 and caste.sex~=1) then return end
    local old,new=row[1],row[2]
    if raw.creature_id=='ELK_MAN' and caste.sex==0 then old,new='женщина-лось','женщина-вапити' end
    if caste.caste_name[0]~=old then return end
    local glyph=', '..string.char(12-caste.sex)
    if item.list_name~=G.cap(old)..glyph then return end
    local caption=G.cap(new)..glyph
    if item.p_list_name~=item.list_name and item.p_list_name~=caption then return end
    local current=G.clean(caste.description or '')
    local old_intro=G.d.species_intro[row[3]]
    if current~=row[3] and current~=old_intro and current~=row[4] then return end
    if source~=row[3] and source~=old_intro and source~=row[4] then return end
    if item.p_list_name~=caption then item.p_list_name=caption end
    return row[4]
end

local size={
    small={'Маленький','Маленькая','Маленькое'},
    great={'Огромный','Огромная','Огромное'},
    enormous={'Огромный','Огромная','Огромное'},
    huge={'Огромный','Огромная','Огромное'},
    gigantic={'Гигантский','Гигантская','Гигантское'},
    towering={'Исполинский','Исполинская','Исполинское'},
    large={'Крупный','Крупная','Крупное'},
}
local before={
    scaly={'чешуйчатый','чешуйчатая','чешуйчатое'},
    hairy={'мохнатый','мохнатая','мохнатое'},
    feathered={'пернатый','пернатая','пернатое'},
    eyeless={'безглазый','безглазая','безглазое'},
    ['one-eyed']={'одноглазый','одноглазая','одноглазое'},
    ['three-eyed']={'трёхглазый','трёхглазая','трёхглазое'},
}
local after={
    skinless='без кожи',beakless='без клюва',
    ['external ribs']='с выступающими наружу рёбрами',
    ['lidless eyes']='с глазами без век',
}
local texture={
    ['feathers are downy']='пуховые перья',
    ['feathers are fluffed-out']='перья распушены',
    ['feathers are long and broad']='перья длинные и широкие',
    ['feathers are long and narrow']='перья длинные и узкие',
    ['feathers are long and sparse']='перья длинные и редкие',
    ['feathers are patchy']='перья растут клочьями',
    ['hair is long and straight']='шерсть длинная и прямая',
    ['hair is long and wavy']='шерсть длинная и волнистая',
    ['hair is long and shaggy']='шерсть длинная и косматая',
    ['hair is patchy']='шерсть растёт клочьями',
    ['hair is short and even']='шерсть короткая и ровная',
    ['hair is unkempt']='шерсть спутана',
    ['hair is very curly']='шерсть вьётся мелкими кудрями',
    ['skin is leathery']='кожа толстая и жёсткая',
    ['skin is rough and cracked']='кожа грубая, вся в трещинах',
    ['skin is sleek and smooth']='кожа гладкая и блестящая',
    ['skin is warty']='кожа покрыта бородавками',
    ['skin is waxy']='кожа словно восковая',
    ['skin is wrinkled']='кожа морщинистая',
    ['exoskeleton is leathery']='панцирь напоминает грубую кожу',
    ['exoskeleton is rough and cracked']='панцирь шершавый, весь в трещинах',
    ['exoskeleton is sleek and smooth']='панцирь гладкий и блестящий',
    ['exoskeleton is warty']='панцирь покрыт бугорками',
    ['exoskeleton is waxy']='панцирь словно восковой',
    ['exoskeleton is wrinkled']='панцирь покрыт складками',
}
local scales={blocky='угловатые',jagged='зазубренные',large='крупные',
              ['oval-shaped']='овальные',round='круглые',small='мелкие'}
local pattern={['set far apart']='расположены далеко друг от друга',
               ['close-set']='плотно прилегают друг к другу',overlapping='заходят друг на друга'}
for en,ru in pairs(scales) do
    for how,placement in pairs(pattern) do
        texture['scales are '..en..' and '..how]='чешуйки '..ru..' и '..placement
    end
end
local index={masc=1,femn=2,neut=3}
local function body(s,shapes,materials)
    local text=s:match('^An? (.-)%.$')
    if not text then return end
    local degree,rest=text:match('^([^ ]+) (.+)$')
    local scale=size[degree]
    if scale then text=rest end
    local what,material=text:match('^(.-) composed of (.+)$')
    if what and not materials[material] then return end
    text=what or text
    local other,details=text:match('^(.-) with (.+)$')
    if other and not after[details] then return end
    text=other or text
    local twisted=text:match('^(.-) twisted into humanoid form$')
    text=twisted or text
    local word,tail=text:match('^([^ ]+) (.+)$')
    local trait=before[word]
    local extra=after[word]
    if not shapes[text] and (trait or extra) then text=tail else trait,extra=nil,nil end
    local shape=shapes[text]
    if not shape then return end
    local g=index[shape[2]]
    if not g then return end
    local terms={}
    if scale then terms[#terms+1]=scale[g] end
    if trait then terms[#terms+1]=trait[g] end
    terms[#terms+1]=shape[1]
    if material then terms[#terms+1]='из '..materials[material] end
    if extra then terms[#terms+1]=extra end
    if details then terms[#terms+1]=after[details] end
    if twisted then
        local ending=({'принявший','принявшая','принявшее'})[g]
        return G.cap(table.concat(terms,' '))..', '..ending..' человекоподобный облик.'
    end
    return G.cap(table.concat(terms,' '))..'.'
end
local function covering(s,shades)
    local eye=s:match('^Its eye glows (.+)%.$')
    local eyes=s:match('^Its eyes glow (.+)%.$')
    local color=shades[eye or eyes]
    if color then return (eye and 'Глаз светится ' or 'Глаза светятся ')..color[4]..'.' end
    local words=s:match('^Its (.+)%.$')
    if not words then return end
    for i=1,#words do
        if words:sub(i,i)==' ' then
            local tint=shades[words:sub(1,i-1)]
            local key=words:sub(i+1)
            local desc=texture[key]
            if tint and desc then
                if tint[1]:find('^цвета ') then
                    if key=='feathers are downy' then return G.cap(desc)..' '..tint[1]..'.' end
                    local noun,rest=desc:match('^([^ ]+) (.+)$')
                    if noun then return G.cap(noun)..' '..tint[1]..' '..rest..'.' end
                    return
                end
                local form=key:find('^exoskeleton ') and 1 or key:find(' is ',1,true) and 2 or 3
                return G.cap(tint[form])..' '..desc..'.'
            end
        end
    end
end
local function action(part,terms)
    if terms.motion[part] then return terms.motion[part] end
    local item=terms.feature[part:match('^has (.+)$')]
    if item then return 'У существа '..item end
end
local people={dwarven='дварф',human='человек',elven='эльф',goblin='гоблин'}
local targets={dwarf='дварфом',elf='эльфом',human='человеком',goblin='гоблином'}
local function origin(s,terms)
    local how,who,home,process,race,victim,town,year=s:match(
        '^This night creature was first created(.-) by the (.-) of (.-) after horrible experiments(.-) on the ([a-z]+) (.-) in (.-) in the year (%d+)%.$')
    if not who or not targets[race] then return end
    local accident=how==' accidentally' and process==' gone wrong'
    if not accident and (how~='' or process~='') then return end
    local role,person=who:match('^([a-z ]+) ([A-Z].+)$')
    if not role then return end
    local job
    for adjective,noun in pairs(people) do
        if role==adjective..'necromancer' then job=noun..'-'..terms.role.necromancer[1]
        elseif role==adjective..'dismal butcher' then job=terms.role['dismal butcher'][1]..'-'..noun end
    end
    if not job then return end
    local creator,sex=G.portrait_subject(person)
    local subject=G.portrait_subject(victim)
    local from,at=G.saved_site(home,2),G.saved_site(town,6)
    if not creator or not subject or not from or not at or (sex~=0 and sex~=1) then return end
    local pronoun=sex==0 and 'she' or 'he'
    local first=terms.origin['In the year {1}, {2} ('..pronoun..') of {3} conducted horrible experiments on {4} in {5}.']
    local last=terms.origin[accident and 'This night creature was first created accidentally after horrible experiments gone wrong.'
                         or 'This night creature was first created.']
    if not first or not last then return end
    local parts={year,job..' '..creator,from,targets[race]..' по имени '..subject,at}
    return first:gsub('{(%d)}',function(k) return parts[tonumber(k)] end)..' '..last
end
function G.bestiary(shapes,materials,beasts,terms)
    local function sentence(s)
        if beasts[s] then return beasts[s] end
        if s:find('^This .+ was first created') then
            return origin((s:gsub('^This ночное создание ','This night creature ')),terms)
        end
        if s:sub(1,1)=='A' then return body(s,shapes,materials) end
        if s:sub(1,4)=='Its ' then return covering(s,terms.shade) end
        local text=s:match('^It (.-)%.$')
        if text then
            local a,b=text:match('^(.-) and it (.+)$')
            local first=action(a or text,terms)
            local nextpart=b and action(b,terms)
            if first and (not b or nextpart) then
                return first..'.'..(nextpart and ' '..nextpart..'.' or '')
            end
        end
    end
    return function(s)
        return (s:gsub('([^%.%!%?]+[%.%!%?])',function(part)
            local space,text=part:match('^( *)(.*)$')
            local ru=sentence(text)
            if ru then return space..ru end
        end))
    end
end
end
