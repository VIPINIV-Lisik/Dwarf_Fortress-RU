-- Combat reports consist of a main action, possessions and zero or more
-- descriptions of its effects. Work only on a copy of the displayed text.
return function(G)
local extra_cases={
    ['лоб']={'лоб','лба','лбу','лоб','лбом','лбе'},
    ['лицо']={'лицо','лица','лицу','лицо','лицом','лице'},
    ['огриха']={'огриха','огрихи','огрихе','огриху','огрихой','огрихе'},
    ['муравьеженщина-рабочая']={'муравьеженщина-рабочая','муравьеженщины-рабочей','муравьеженщине-рабочей',
        'муравьеженщину-рабочую','муравьеженщиной-рабочей','муравьеженщине-рабочей'},
    ['жвалы']={'жвалы','жвал','жвалам','жвалы','жвалами','жвалах'},
    ['позвоночник']={'позвоночник','позвоночника','позвоночнику','позвоночник','позвоночником','позвоночнике'},
    ['нежить']={'нежить','нежити','нежити','нежить','нежитью','нежити'},
    ['ночная тварь']={'ночная тварь','ночной твари','ночной твари','ночную тварь','ночной тварью','ночной твари'},
    ['забытое чудовище']={'забытое чудовище','забытого чудовища','забытому чудовищу',
        'забытое чудовище','забытым чудовищем','забытом чудовище'},
}
local function inflect(str,i)
    local word=G.inflect(str,i or 1)
    if word==str and extra_cases[str] then return extra_cases[str][i or 1] end
    return word
end
-- The item dictionary interprets "dwarf Urist" as an item made of
-- dwarf material. Split only a complete creature name and a recognised
-- profession or a capitalised personal name in an actor slot.
-- Generated creatures and curses are not necessarily in CREATURE raws.
-- Reuse the profession parser so a race and a name can surround the role.
local combat_roles={}
for key,label in pairs({
    fighter='боец',warrior='воин',vampire='вампир',necromancer='некромант',
    ghost='привидение',zombie='мертвец',undead='нежить',ghoul='вурдалак',skeleton='скелет',
    angel='ангел',demon='демон',devil='дьявол',titan='титан',monster='монстр',
    werebeast='оборотень',werewolf='волк-оборотень',['night creature']='ночная тварь',
    ['forgotten beast']='забытое чудовище',
}) do combat_roles[key],combat_roles[label]=label,label end
for source,label in pairs(G.d.profession) do
    combat_roles[source]=G.lower(label)
    combat_roles[G.lower(label)]=G.lower(label)
end
-- Prefer the shared role and its case forms. Older dictionaries do not
-- decline these ranks, including in the target picker.
local rank_forms={
    ['монстр']={'монстра','монстру','монстром','монстре'},
    ['некромант']={'некроманта','некроманту','некромантом','некроманте'},
    ['вурдалак']={'вурдалака','вурдалаку','вурдалаком','вурдалаке'},
    ['оборотень']={'оборотня','оборотню','оборотнем','оборотне'},
    ['волк-оборотень']={'волка-оборотня','волку-оборотню','волком-оборотнем','волке-оборотне'},
    ['солдат']={'солдата','солдату','солдатом','солдате'},
    ['борец']={'борца','борцу','борцом','борце'},
    ['элитный борец']={'элитного борца','элитному борцу','элитным борцом','элитном борце'},
    ['секироносец']={'секироносца','секироносцу','секироносцем','секироносце'},
    ['хлыстобоец']={'хлыстобойца','хлыстобойцу','хлыстобойцем','хлыстобойце'},
    ['новобранец']={'новобранца','новобранцу','новобранцем','новобранце'},
    ['духовой стрелок']={'духового стрелка','духовому стрелку','духовым стрелком','духовом стрелке'},
    ['истребитель чудовищ']={'истребителя чудовищ','истребителю чудовищ','истребителем чудовищ','истребителе чудовищ'},
    ['осадный инженер']={'осадного инженера','осадному инженеру','осадным инженером','осадном инженере'},
    ['оператор осадных орудий']={'оператора осадных орудий','оператору осадных орудий',
        'оператором осадных орудий','операторе осадных орудий'},
}
local rank_case={[2]=1,[3]=2,[4]=1,[5]=3,[6]=4}
local function rank(src,c)
    -- The log may already have put the personal name in parentheses.
    -- Keep it separate from the profession and the material parser.
    if src:sub(-1)==')' then
        local title,name=src:match('^(.-) %(([^()]+)%)$')
        if title and name==G.cap(name) and name~=G.uncap(name) then
            src=title..' '..name
        end
    end
    local role=G.encounters.actor(src,c)
    if not role then
        local key=G.lower(src):gsub('^the ',''):gsub('^an? ','')
        if G.d.profession[key] then role=inflect(G.uncap(G.report_actor(key)),c)
        else role=G.encounters.actor(src,c,combat_roles) end
    end
    if not role or not rank_case[c] then return role end
    local title,tag=role:match('^(.-)( %b())$')
    local special=extra_cases[title or role]
    if special then return special[c]..(tag or '') end
    local forms=rank_forms[title or role]
    return forms and forms[rank_case[c]]..(tag or '') or role
end
-- A training mark is a property of the animal, never its personal
-- name. DF can append it after the identifier ("dog 1 (Tame)").
local animal_words={
    war='боевой',hunting='охотничий',agitated='взволнованный',fierce='яростный',
    stray='бродячий',tame='ручной',trained='дрессированный',
    ['ничей']='бродячий',['ничья']='бродячий',['ничьё']='бродячий',
}
local animal_heads={['детёныш']=1,['щенок']=1,['телёнок']=1,['птенец']=1,['малёк']=1,['оленёнок']=1,
    ['котёнок']=1,['козлёнок']=1,['поросёнок']=1,['орлёнок']=1,['жеребёнок']=1,['зайчонок']=1,
    ['лебедёнок']=1,['личинка']=2,['данаида-монарх']=2,['вапити']=1,['чернопёрая']=2,['парящие']=4}
local function creature_name(raw)
    if raw=='вапити' or raw=='чернопёрая рифовая акула' then return raw end
    return G.gear_species(raw)
end
local function animal_name(name,c)
    -- In a hatchling's label the species is already genitive.
    if name:find('^детёныш ') and not G.cases[name] then
        local head=({'детёныш','детёныша','детёнышу','детёныша','детёнышем','детёныше'})[c]
        return head..name:sub(#'детёныш'+1)
    end
    return inflect(name,c)
end
for _,word in ipairs({'боевой','охотничий','взволнованный','яростный','бродячий','ручной','дрессированный'}) do
    for g=1,3 do animal_words[G.agree(word,g)]=word end
end
animal_words['охотничья']='охотничий'
animal_words['охотничье']='охотничий'
local function animal_adjective(adj,g,c)
    -- The two training/state adjectives are absent from older modifiers.
    if adj=='взволнованный' or adj=='дрессированный' then
        local endings=({{'ый','ого','ому','ого','ым','ом'},{'ая','ой','ой','ую','ой','ой'},
            {'ое','ого','ому','ое','ым','ом'},{'ые','ых','ым','ых','ыми','ых'}})[g]
        return adj:sub(1,-3)..endings[c]
    end
    local word=adj=='охотничий' and ({'охотничий','охотничья','охотничье','охотничьи'})[g] or G.agree(adj,g)
    return inflect(word,(g==1 or g==4) and c==4 and 2 or c)
end
local function trained_animal(key,c)
    local tame=key:match('^(.+) %(tame%)$') or key:match('^(.+) %(приручено%)$') or key:match('^(.+) %(ручной%)$')
    local base,num=(tame or key):match('^(.+)( %d+)$')
    base=base or tame or key
    local prefix,species=base:match('^([^ ]+) (.+)$')
    local adj=animal_words[prefix]
    if not adj then
        if not tame then return end
        species=base
    end
    local name=creature_name(species)
    if not name then return end
    local _,g=G.report_animal(name)
    if not g then
        local head=name:match('^[^ ]+')
        local modifier=G.modifier[head]
        g=animal_heads[head] or modifier and ({m=1,f=2,n=3,p=4})[modifier[1]]
            or head:find('^человек%-') and 1 or head:find('^женщина%-') and 2
    end
    if not g then return end
    if adj=='боевой' and species=='dog' then name,g='пёс',1 end
    local stray=tame and adj=='бродячий'
    if tame and (stray or not adj) then adj='ручной' end
    local title=animal_adjective(adj,g,c)..' '..animal_name(name,c)..(num or '')
    if stray then return title..' без хозяина' end
    if tame and adj~='ручной' then return animal_adjective('ручной',g,c)..' '..title end
    return title
end
local function combatant(src,c)
    local key=src:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if not key:find(' ',1,true) then return end
    local low=G.lower(key)
    if G.gear_species(low) then return end
    local pet=trained_animal(low,c)
    if pet then return pet end
    local spirit=key:match('^[Gg]hostly (.+)$') or key:match('^[Gg]host of (.+)$')
        or key:match('^[Пп]ризрак (.+)$') or key:match('^[Пп]ризрачный (.+)$')
    if spirit then
        local species=G.gear_species(G.lower(spirit):gsub('^the ',''))
        local owner=species and inflect(species,2) or rank(spirit,2)
        if owner then return inflect('призрак',c)..' '..owner end
    end
    local prefix,name
    for pos in key:gmatch('() ') do
        local species=G.gear_species(low:sub(1,pos-1))
        if species then prefix,name=species,key:sub(pos+1) end
    end
    if not prefix then return end
    local number,rest=name:match('^(%d+) (.+)$')
    if number then name=rest end
    if G.lower(name)=='(tame)' then return inflect(G.report_actor(key),c) end
    local role=rank(name,c)
    local job=G.d.profession[G.lower(name)]
    local title=inflect(prefix,c)
    if role then
        if job=='ребёнок' or job=='младенец' then title=role..'-'..title
        else title=title..'-'..role end
    else
        -- With no article, number, parentheses or recognised role,
        -- «Elk Stone» can be the whole personal name.
        if src==key and prefix:find('вапити$') and key:match('^[A-Z][A-Za-z %-]+$')
            and not key:find(' [a-z]') then return src end
        name=name:match('^%(([^()]+)%)$') or name
        if G.cap(name)~=name or G.uncap(name)==name or name:find('[()«»,:!?]') then return end
        title=title..(number and ' '..number or '')..' ('..name..')'
        return title
    end
    return title..(number and ' '..number or '')
end
-- Only an exact species group is plural. In particular a trailing
-- number is an arena identifier, not the size of a group.
local function group_name(src)
    if G.encounters.group_name then return G.encounters.group_name(src) end
end
local function actor(src,c,prep,known)
    local pronoun=G.personal(src,c,prep)
    if pronoun then return pronoun end
    -- Check the complete subject before stripping arena numbers. Do not
    -- infer an unidentified bystander from a personal name or a fragment.
    if not known and (not c or c==1) and G.conversation_descriptor then
        local label=G.conversation_descriptor(src,1)
        if label then return label end
    end
    local base,num=src:match('^(.-)( %d+)$')
    local wapiti,personal=G.wapiti_actor(base or src)
    if personal then return src end
    if wapiti then return animal_name(wapiti,c or 1)..(num or '') end
    local group=group_name(src)
    if group then return G.encounters.species_form(group,c or 1) end
    -- An arena number identifies a fighter. A generic item lookup can
    -- otherwise interpret "goblin 2" as an object made of goblin material.
    local role=rank(base or src,c or 1) or combatant(base or src,c or 1)
    if role then return role..(num or '') end
    local s=G.report_actor(base or src)
    if s=='Вы' or s=='You' then return ({'вы','вас','вам','вас','вами','вас'})[c or 1] end
    if s=='пика' or s=='лось' or not G.cases[G.uncap(s)] then
        -- In an actor slot "pike" is a fish. The weapon slot still
        -- uses the item dictionary, including for a thrown pike.
        local species=creature_name(G.lower(base or src):gsub('^the ',''):gsub('^an? ',''))
        if species then return animal_name(species,c or 1)..(num or '') end
    end
    if known and not G.cases[G.uncap(s)] then return end
    if num then
        local common=G.lower(s)
        return inflect(G.cases[common] and common or G.uncap(s),c)..num
    end
    if G.cases[G.uncap(s)] then return inflect(G.uncap(s),c) end
    return inflect(s,c)
end
G.combat_actor=actor
local function known_fighter(target)
    local base=target:gsub(' %d+$','')
    return G.personal(base,1) or group_name(target) or creature_name(G.lower(base):gsub('^the ',''):gsub('^an? ',''))
        or rank(base,1) or combatant(base,1)
end
G.combat_fighter=known_fighter
-- Use the pronounced beginning of this slot. A global replacement
-- would also affect names, descriptions and quoted text.
function G.combat_with(label)
    local s=G.uncap(label)
    local long=s:find('^[сзшж][бвгджзйклмнпрстфхцчшщ]') or s:find('^щ') or s:find('^втор')
        or s:find('^вс[её]') or s:find('^льв') or s:find('^лб') or s:find('^рта') or s=='мной'
    return (long and 'со ' or 'с ')..label
end
local function voice(who,one,player,many)
    local pro=G.personal(who,1)
    if pro=='вы' then return player end
    if pro=='они' or group_name(who) then return many end
    if who:find('[Ff]loating guts') or who:find('[Пп]арящие потроха') then
        local label=who:gsub(' %b()$','')
        if label:find('[Ff]loating guts ?%d*$') or label:find('[Пп]арящие потроха ?%d*$') then return many end
    end
    return one
end
-- The menu and the log must also agree for a single numbered creature
-- whose Russian name is grammatically plural.
function G.combat_plural(who)
    return voice(who,false,false,true)
end
local function foe(s,c,short,prep)
    local name=actor(s,c,prep)
    -- A second pass over an already declined name must keep its title.
    if short and name~=s then
        local title,person=name:match('^(.-) %(([^()]+)%)$')
        if person and (c~=3 or #name>32) then return person..(title:match(' %d+$') or '') end
    end
    return name
end
-- Parse possessives only in a limb or item slot, never inside a name.
local possessors={your='you',his='he',her='she',its='it',their='they',my='i',our='we'}
local function named_gear(raw)
    if not raw:find("'s ",1,true) then return end
    local core=G.combat_marks((raw:gsub('^[Tt]he ',''):gsub('^an? ','')))
    return G.item_name(core)
end
local function owned(s)
    local pro,obj=s:match('^([A-Za-z]+) (.+)$')
    if pro and possessors[pro:lower()] then return pro:lower(),obj end
    if s:find("'s ",1,true) and not named_gear(s) then
        -- "cat's eye" can be anatomy or the material in a complete
        -- "cat's eye spear", with or without a separate possessor.
        local first,rest=s:match("^(.-)'s (.+)$")
        if rest and named_gear(rest) then return first,rest end
        local name,item=s:match("^(.+)'s (.+)$")
        if name then return name,item end
    end
    return nil,(s:gsub('^[Tt]he ',''))
end
local function same(who,owner)
    if not who or not owner then return false end
    local pro=G.personal(who,1)
    if pro then return pro==G.personal(possessors[owner] or owner,1) end
    return G.lower(who):gsub('^the ','')==G.lower(owner):gsub('^the ','')
end
local function implicit_owner(who,owner)
    if not who or not owner then return false end
    return same(who,owner) or not G.personal(who,1)
        and (owner=='his' or owner=='her' or owner=='its' or owner=='their')
end
local normalized={
    ['верх тела']='верхняя часть тела',['низ тела']='нижняя часть тела',
    ['жир']='жировая ткань',
    ['левая кисть руки']='левая кисть',['правая кисть руки']='правая кисть',
    ['шею']='шея',['голову']='голова',['левое истинное реброs']='левые истинные рёбра',
    ['правое истинное реброs']='правые истинные рёбра',['левое ложное реброs']='левые ложные рёбра',
    ['правое ложное реброs']='правые ложные рёбра',
    ['левое свободное реброs']='левые свободные рёбра',['правое свободное реброs']='правые свободные рёбра',
    ['it']='эту часть тела',['the part']='эту часть тела',
    muscle='мышца',fat='жировая ткань',skin='кожа',bone='кость',cartilage='хрящ',tendon='сухожилие',
    ligament='связка',artery='артерия',['major artery']='крупная артерия',nerve='нерв',nerves='нервы',
    ['nervous tissue']='нервная ткань',['motor nerve']='двигательный нерв',['sensory nerve']='чувствительный нерв',
    ['left forearm']='левое предплечье',['right forearm']='правое предплечье',
    fist='кулак',['left fist']='левый кулак',['right fist']='правый кулак',
    ['flat of the blade']='плоская сторона клинка',pommel='навершие',handle='рукоять',blade='клинок',
}
-- In the force clause DF may decline just the adjectives. Reconstruct
-- only known anatomical phrases before applying the case to the whole part.
for _,side in ipairs({'лев','прав'}) do
    for _,limb in ipairs({'кисть','ступня','лодыжка','нога','лапа','передняя нога',
        'задняя нога','передняя лапа','задняя лапа'}) do
        local word=side..'ая '..limb
        normalized[side..'ую '..limb:gsub('няя ','нюю ')]=word
    end
end
-- Unpaired locations such as "wrist" can occur without a side. Derive
-- the noun and gender only when left and right agree on the entire stem.
local unsided,body_gender={},{}
local function add_limb(key,word,gender)
    unsided[key],unsided[word],body_gender[word]=word,word,gender
end
local sides={['левый']={'правый',1},['левая']={'правая',2},['левое']={'правое',3},['левые']={'правые',4}}
for source,label in pairs(G.d.gear_limb) do
    local key=source:match('^left (.+)$')
    if key and not G.d.gear_limb[key] then
        local side,word=label:match('^([^ ]+) (.+)$')
        local right=sides[side]
        if right and G.d.gear_limb['right '..key]==right[1]..' '..word then add_limb(key,word,right[2]) end
    end
end
add_limb('lower claw','коготь нижнего щупальца',1)
add_limb('lower claws','когти нижних щупалец',4)
add_limb('lower foreleg','нижняя часть передней ноги',2)
add_limb('lower forelegs','нижние части передних ног',4)
add_limb('middle claw','коготь среднего щупальца',1)
add_limb('middle claws','когти средних щупалец',4)
add_limb('tentacle club','булава щупальца',2)
add_limb('tentacle clubs','булавы щупалец',4)
add_limb('upper claw','коготь верхнего щупальца',1)
add_limb('upper claws','когти верхних щупалец',4)
add_limb('upper foreleg','верхняя часть передней ноги',2)
add_limb('upper forelegs','верхние части передних ног',4)
add_limb('forearm','предплечье',3)
add_limb('paw','лапа',2)
add_limb('toe','палец ноги',1)
add_limb('shin','голень',2)
add_limb('left shin','левая голень',2)
add_limb('right shin','правая голень',2)
add_limb('forehead','лоб',1)
add_limb('face','лицо',3)
add_limb('fists','кулаки',4)
add_limb('left fists','левые кулаки',4)
add_limb('right fists','правые кулаки',4)
add_limb('talon','коготь',1)
add_limb('talons','когти',4)
add_limb('left talon','левый коготь',1)
add_limb('right talon','правый коготь',1)
add_limb('left talons','левые когти',4)
add_limb('right talons','правые когти',4)
add_limb('temple','висок',1)
add_limb('left temple','левый висок',1)
add_limb('right temple','правый висок',1)
add_limb('inner ear','внутреннее ухо',3)
add_limb('outer ear','внешнее ухо',3)
add_limb('jaw','челюсть',2)
add_limb('lower jaw','нижняя челюсть',2)
add_limb('upper jaw','верхняя челюсть',2)
add_limb('upper teeth','верхние зубы',4)
add_limb('lower teeth','нижние зубы',4)
add_limb('front teeth','передние зубы',4)
add_limb('back teeth','коренные зубы',4)
function G.combat_limb(key,c)
    local name,gender=G.encounters.body(key)
    name=name or unsided[key]
    if not name then return end
    local label=normalized[name] or name
    local form=c and inflect(label,c) or label
    -- In a hit location a fist is inanimate.
    if c==4 and (label=='кулак' or label=='кулаки' or label:find(' кулаки$')) then form=label end
    return form,gender or body_gender[label] or G.gender[label]
end
-- These two item types have "large" in the raw name. Armour sizes, on
-- the other hand, must survive inside any quality and wear marks.
local large_name={dagger=true,daggers=true,pot=true,pots=true}
-- Keep this entry point shared by the attack and wrestling menus.
-- The item grammar handles compound trap names and their marks.
function G.combat_gear(raw,c)
    return G.gear_phrase(raw,c)
end
function G.combat_item(key,c)
    local size,gear=key:match('^([a-z]+) (.+)$')
    if size=='small' or size=='large' and not large_name[gear:match('[^ ]+$')] then
        local title=G.gear_phrase(gear,c)
        if title then return title..(size=='small' and ' малого размера' or ' большого размера') end
    end
    return G.gear_phrase(key,c)
end
local function part(s,index)
    local p=G.trim(s):gsub('^[Tt]he ',''):gsub('^an? ','')
    local core,pre,post,stack=G.combat_marks(p)
    if core~=p then return pre..part(core,index)..post..stack end
    local first,second=p:match('^(.-), (.+)$')
    if first and G.combat_limb(second) then
        local name=(G.combat_limb(first) or first):gsub(' палец ноги$',' палец')
        return part(name,index)..' '..part(second,2)
    end
    local owner,object=p:match("^(.-)'s (.+)$")
    if owner and not named_gear(p) then return part(object,index)..' '..part(owner,2) end
    local body=G.combat_limb(p,index)
    if body then return body end
    local raw=G.d.gear_limb[p] or p
    raw=normalized[raw] or raw
    local item=G.combat_item(raw,index or 1)
    if item then return item end
    if raw:find('[A-Za-z]') then raw=G.supply_text(raw) or G.thing(raw) end
    local noun=G.item_name(raw) or raw
    return inflect(noun,index)
end
local limbs={['кисть']='рукой',['ступня']='ногой',['левая кисть']='левой рукой',['правая кисть']='правой рукой',
    ['левая ступня']='левой ногой',['правая ступня']='правой ногой',
    ['кисти']='руками',['ступни']='ногами',['левые кисти']='левыми руками',['правые кисти']='правыми руками',
    ['левые ступни']='левыми ногами',['правые ступни']='правыми ногами'}
G.combat_instrument=limbs
local both={['both hands']='обеими руками',['both arms']='обеими руками',['both fists']='обоими кулаками',
    ['both feet']='обеими ногами'}
local arm_owner={['его']='his',['её']='her',['их']='their',
    ['ваш']='your',['ваша']='your',['ваше']='your',['ваши']='your'}
local function weapon_owner(s)
    local owner,raw=owned(s)
    if not owner then
        local det,site=raw:match('^([^ ]+) (.+)$')
        local pro=det and arm_owner[G.uncap(det)]
        if pro and (G.combat_limb(site) or select(2,G.combat_gear(site,1))) then return pro,site end
    end
    return owner,raw
end
-- Only split a localized "with" in a recognised tool slot, not inside
-- the name of a target, a direction or an injury description.
local function with_tool(s)
    local action,tool=s:match('^(.-) with (.+)$')
    if action then return action,tool end
    action,tool=s:match('^(.+) со? (.+)$')
    if tool then
        local owner,item=weapon_owner(tool)
        if owner or both[item] or G.combat_limb(item) or select(2,G.combat_gear(item,5)) then
            return action,tool
        end
    end
end
local function weapon(s,who,target,short)
    if not s then return '' end
    -- Parse the striking surface before looking for an owner. In "the
    -- pommel of the dwarf's sword" the dwarf owns the sword.
    local object=G.trim(s):gsub('^[Tt]he ','')
    local face,base=object:match('^(flat of the blade) of (.+)$')
    if not face then face,base=object:match('^(.-) of (.+)$') end
    local surface=G.combat_face[face]
    local c=surface and surface~='плашмя' and 2 or 5
    local prefix=surface and surface..' ' or ''
    local owner,raw=weapon_owner(surface and base or s)
    if not surface and both[raw] and (not owner or implicit_owner(who,owner)) then return both[raw] end
    local limb,gender=G.combat_limb(raw)
    raw=limb or G.d.gear_limb[raw] or raw
    local label=c==5 and limbs[raw] or part(raw,c)
    if not owner or implicit_owner(who,owner) then return prefix..label end
    if not possessors[owner] then return prefix..label..' '..foe(owner,2,short) end
    gender=gender or G.gender[raw] or (limbs[raw] and 2)
    if not gender and G.gear_phrase then
        local _,g=G.combat_gear(raw,c)
        gender=g
    end
    local pron=G.possessive(owner,gender or 1,c)
    local theirs=same(target,owner)
    return prefix..pron..(theirs and ' же ' or ' ')..label,theirs
end
local tissue_gender={['связка']=2,['сухожилие']=3,['нервы']=4,['артерия']=2,['крупная артерия']=2,
    ['нерв']=1,['двигательный нерв']=1,['чувствительный нерв']=1,
    ['жировая ткань']=2,['нервная ткань']=2,['рана']=2}
local function owned_part(owner,body,c,short,label)
    label=label or part(body,c)
    if not possessors[owner] then return label..' '..foe(owner,2,short) end
    local limb,kind=G.combat_limb(body)
    if not limb and not normalized[body] and not tissue_gender[body] then
        local item=G.combat_gear(owner..' '..body,c)
        if item then return item end
    end
    local key=G.d.gear_limb[body] or normalized[body] or body
    local gender=kind or G.gender[key] or tissue_gender[key] or G.gender[part(body)] or 1
    return G.possessive(owner,gender,c)..' '..label
end
local function item_label(raw,c,subject,short)
    local owner,item=weapon_owner(raw)
    if not owner or implicit_owner(subject,owner) then return part(item,c) end
    return owned_part(owner,item,c,short)
end
-- DF can reuse a singular predicate for a whole stack. Use the noun's
-- number, not the final digit, which can also be a creature identifier.
local function item_verb(raw,one,many)
    local _,item=weapon_owner(raw)
    local _,gender=G.combat_gear(item,1)
    return gender==4 and many or one
end
local intent={
    ['try to']='try',['tries to']='try',['attempt to']='try',['attempts to']='try',
    ['пытается to']='try',['пытаетесь to']='try',['пытается']='try',['пытаетесь']='try',
    ['struggle to']='try',['struggles to']='try',
    ['struggle in vain to']='vain',['struggles in vain to']='vain',
    ['fail to']='fail',['fails to']='fail',['is unable to']='cannot',['are unable to']='cannot',
    cannot='cannot',["can't"]='cannot',
}
local function effort(subject)
    for pos in subject:gmatch('() ') do
        local mode=intent[subject:sub(pos+1)]
        if mode then return subject:sub(1,pos-1),mode end
    end
    return subject
end
local function move_start(who,mode,short)
    if mode=='fail' then return foe(who,3,short)..' не удаётся ' end
    local prefix=foe(who,1,short)..' '
    if mode=='cannot' then return prefix..voice(who,'не может','не можете','не могут')..' ' end
    if mode=='try' or mode=='vain' then
        return prefix..(mode=='vain' and 'безуспешно ' or '')..voice(who,'пытается','пытаетесь','пытаются')..' '
    end
    return prefix
end
-- The location belongs to the wound, not to the item. Restrict bare
-- "remove" and "pull" to wound reports so inventory actions keep priority.
local stuck_adj={'застрявший','застрявшую','застрявшее','застрявшие'}
local function embedded_site(body)
    if G.combat_limb(body) then return true end
    local digit,parent=body:match('^(.-), (.+)$')
    local finger=digit and G.combat_limb(digit)
    local limb=parent and G.combat_limb(parent)
    return finger and limb and finger:find('палец') and (limb:find('кисть$') or limb:find('ступня$'))
end
-- A location takes the second prepositional form in "во рту" and
-- "в левом глазу". Inflect only the limb, never the owner's name.
local locative={['глазе']='глазу',['носе']='носу',['рте']='рту',['лбе']='лбу'}
local function embedded_place(owner,body,short)
    local label=part(body,6):gsub('[^ ]+$',locative)
    if owner then label=owned_part(owner,body,6,short,label) end
    local long=label:find('^втор') or label:find('^лбу') or label:find('^рт[уа]')
    return (long and 'во ' or 'в ')..label
end
local function extraction(s,short)
    if not (s:find(' pull',1,true) or s:find(' remove',1,true)
        or s:find(' извлечь ',1,true) or s:find(' тянет',1,true)) then return end
    local who,action,rest=s:match('^(.+) (pulls?) (.+)$')
    if not who then who,action,rest=s:match('^(.+) (removes?) (.+)$') end
    if not who then who,action,rest=s:match('^(.+) (извлечь) (.+)$') end
    if not who then who,action,rest=s:match('^(.+) (тянет[е]?) (.+)$') end
    if not who then return end
    local pull=action:find('^pull') or action:find('^тянет')
    local mode
    if action=='извлечь' then who=who:gsub(' try$',' try to'):gsub(' tries$',' tries to') end
    who,mode=effort(who)
    local prefix=move_start(who,mode,short)
    local tug=pull and (rest:match('^on the embedded (.+)$') or rest:match('^за застрявший (.+)$'))
    local obj,place
    if tug then
        obj,place=tug:match('^(.-) in (.+)$')
        obj=obj or tug
    else
        obj,place=rest:match('^(.-) out of (.+)$')
        if not obj then obj,place=rest:match('^(.-) from (.+)$') end
        if not obj then obj,place=rest:match('^(.-) из (раны)$') end
        obj=obj or rest
    end
    local embedded=obj:match('^the embedded (.+)$') or obj:match('^embedded (.+)$')
    local item=embedded or obj
    local where=''
    if place then
        local owner,body=owned(place)
        if body=='wound' or body=='раны' then body='рана'
        elseif not (tug or embedded or mode) or not embedded_site(body) then return end
        if implicit_owner(who,owner) then owner=nil end
        if tug then where=' '..embedded_place(owner,body,short)
        else where=' из '..(owner and owned_part(owner,body,2,short) or part(body,2)) end
    elseif not tug and (pull or not mode) then return end
    local _,key=owned(item)
    local _,gender=G.combat_gear(key,4)
    if not gender then return end
    local label=item_label(item,4,who,short)
    if tug then
        local verb=mode and 'тянуть' or voice(who,'тянет','тянете','тянут')
        return prefix..verb..' за '..stuck_adj[gender]..where..' '..label
    end
    local verb=mode and 'извлечь' or voice(who,'извлекает','извлекаете','извлекают')
    if pull then verb=mode and 'вытащить' or voice(who,'вытаскивает','вытаскиваете','вытаскивают') end
    return prefix..verb..' '..(embedded and stuck_adj[gender]..' ' or '')..label..where
end
local function personal_name(label)
    if label:find('^[Tt]he ') then return false end
    for word in label:gmatch('[^ ]+') do
        if word~=G.cap(word) or word==G.uncap(word) then return false end
    end
    return true
end
local function status_fighter(who)
    local pro=G.personal(who,1)
    return pro~='я' and pro~='мы' and (known_fighter(who) or personal_name(who))
end
-- Possession reports (31570-31577) are also emitted during a tug on
-- embedded equipment. Only an actual item can occupy this slot.
local possession_verbs={
    gain={'завладевает','завладеваете','завладевают'},
    maintain={'удерживает','удерживаете','удерживают'},
    lose={'теряет','теряете','теряют'},
}
local function native_possession(s)
    return s:find(' завладевает предметом ',1,true) or s:find(' удерживает предмет ',1,true)
        or s:find('^Теперь у вас в руках ') or s:find('^У вас в руках по%-прежнему ')
        or s:find('^Вы теряете предмет — ') or s:find('^You теряете предмет — ')
end
local function native_embedded(s)
    return s:find(' по-прежнему застревает ',1,true) or s:find(' вырван из вашей руки ',1,true)
end
local function possession(s,short)
    if not s:find(' possession of ',1,true) and not native_possession(s) then return end
    local who,verb,item=s:match('^(.-) ([a-z]+) possession of (.+)$')
    if who then
        verb=verb:gsub('s$','')
        if verb=='lost' then
            who=who:match('^(.-) has$') or who:match('^(.-) have$') or who:match("^(.-)'ve$")
            verb='lose'
        end
    else
        who,item=s:match('^(.-) завладевает предметом (.+)$')
        verb='gain'
        if not who then item=s:match('^Теперь у вас в руках (.+)$') end
        if not item then
            verb='maintain'
            who,item=s:match('^(.-) удерживает предмет (.+)$')
            if not who then item=s:match('^У вас в руках по%-прежнему (.+)$') end
        end
        if not item then
            verb='lose'
            item=s:match('^Вы теряете предмет — (.+)$') or s:match('^You теряете предмет — (.+)$')
        end
        if item and not who then who='you' end
    end
    local forms=possession_verbs[verb]
    if not forms or not who or not status_fighter(who) then return end
    local owner,object=owned(item)
    local case=verb=='gain' and 5 or 4
    local _,gender=G.combat_gear(object,case)
    if not gender then return end
    if who=='you' and s:find(' в руках ',1,true) and item==part(object,1) then return s end
    local label=item_label(item,case,nil,short)
    if owner and same(who,owner) then label=G.possessive('self',gender,case)..' '..part(object,case) end
    return foe(who,1,short)..' '..voice(who,table.unpack(forms))..' '..label
end
local function embedded_item(s,short)
    if not s:find(' stuck in ',1,true) and not s:find(' torn from ',1,true) and not native_embedded(s) then return end
    local item,place=s:match('^(.-) remains? stuck in (.+)$')
    if not item then item,place=s:match('^(.-) по%-прежнему застревает в (.+)$') end
    if not item then
        item,place=s:match('^(.-) по%-прежнему застревает у вас в (.+)$')
        if item then place='your '..place end
    end
    local stuck=item~=nil
    if not item then item,place=s:match('^(.-) is torn from (.+)$') end
    if not item then item,place=s:match('^(.-) are torn from (.+)$') end
    if not item then
        item,place=s:match('^(.-) вырван из вашей руки (.+)$')
        if item then place='your '..place end
    end
    if not item then return end
    local by,object=owned(item)
    local _,gender=G.combat_gear(object,1)
    if not gender and not by and not object:find('^[xX]') then
        item=G.uncap(object)
        _,gender=G.combat_gear(item,1)
    end
    if not gender or (by and not possessors[by] and not status_fighter(by)) then return end
    local owner,body=owned(place)
    if owner and not possessors[owner] and not status_fighter(owner) then return end
    if body=='wound' or body=='рана' or body=='ране' then body='рана'
    elseif not embedded_site(body) then return end
    if stuck then
        local verb=gender==4 and 'торчат' or 'торчит'
        return item_label(item,1,nil,short)..' по-прежнему '..verb..' '..embedded_place(owner,body,short)
    end
    local where=owner and owned_part(owner,body,2,short) or part(body,2)
    return item_label(item,4,nil,short)..' вырывают из '..where
end
local function equipment_event(s,short)
    local who=s:match("^(.+)'s attack is interrupted$")
    if not who then who=s:match("^(.+)'s не удаётся завершить атаку$") end
    if not who then
        local pro=s:match('^([^ ]+) attack is interrupted$') or s:match('^([^ ]+) не удаётся завершить атаку$')
        who=pro and possessors[arm_owner[G.uncap(pro)] or pro:lower()]
    end
    if who then return foe(who,3,short)..' не удаётся завершить атаку' end
    local stuck=s:match('^(.+) has lodged firmly in the wound$') or s:match('^(.+) have lodged firmly in the wound$')
        or s:match('^The (.+) крепко застревает в ране$')
    if not stuck then
        local label=s:match('^(.+) крепко застревает в ране$')
        if label then
            local _,item=weapon_owner(label)
            if G.combat_gear(item,1) then stuck=label end
        end
    end
    if stuck then
        return item_label(stuck,1,nil,short)..' крепко '..item_verb(stuck,'застревает','застревают')..' в ране'
    end
    local broken=s:match('^(.+) breaks?$') or s:match('^(.+) ломается$')
    if broken then
        local _,item=weapon_owner(broken)
        if not G.personal(item,1) and G.gear_phrase((item:gsub('^an? ','')),1) then
            return item_label(broken,1,nil,short)..' '..item_verb(broken,'ломается','ломаются')
        end
    end
    local result=possession(s,short) or embedded_item(s,short)
    if result then return result end
    local actor,arrow=s:match('^(.+) pulls? out and drops? the (.+)$')
    if not actor then actor,arrow=s:match('^(.+) pulls? out and роняет the (.+)$') end
    if actor and G.combat_gear(arrow,4) then
        return foe(actor,1,short)..' '..voice(actor,'вытаскивает и роняет',
            'вытаскиваете и роняете','вытаскивают и роняют')..' '..item_label(arrow,4,actor,short)
    end
    local lodged=extraction(s,short)
    if lodged then return lodged end
    local fighter,label=s:match('^(.+) loses? hold of (.+)$')
    if not fighter then fighter,label=s:match('^(.+) теряет захват (.+)$') end
    if not fighter then fighter,label=s:match('^(.+) теряете захват (.+)$') end
    if fighter then
        return foe(fighter,1,short)..' '..voice(fighter,'выпускает','выпускаете','выпускают')
            ..' из рук '..item_label(label,4,fighter,short)
    end
end
local events={}
local evasions={
    ['slips away']='ускользает',
    ['jumps away']='отпрыгивает',['scrambles away']='отскакивает в сторону',
    ['rolls away']='откатывается в сторону',['dodges']='уклоняется',['dodges away']='уклоняется',
    ['jumps aside']='отпрыгивает в сторону',['leaps away']='отскакивает в сторону',['moves away']='отходит в сторону',
}
-- DF can localize the predicate first and leave the auxiliary in English.
-- Match the whole predicate, never just the last word of the report.
local function event(forms,one,player,many,c,named_many,group)
    local entry={one,player or one,many or one,case=c,group=group}
    -- "They" can have a complete sentence of its own. A single named
    -- unit like floating guts still needs its name and number in %s.
    if c and many and not many:find('%s',1,true) then
        entry.they=many
        entry[3]=named_many or one
    end
    for _,form in ipairs(forms) do
        events[form]=entry
        local plural=form:gsub('^has ','have '):gsub('^is ','are ')
        if form~=plural then events[plural]=entry end
    end
    return entry
end
local function symptom(forms,result,named)
    event(forms,'У %s '..result,nil,nil,2).named=named
end
-- Phrases like "looks better" can also describe objects. The general
-- dialogue handler owns first-person replies.
local function fighter_event(...)
    local entry=event(...)
    entry.fighter=true
end
event({'has moved out of range'},'теперь вне досягаемости')
do
    -- Stun, dizziness and loss of consciousness have distinct status icons.
    -- Match the displayed species or role, never infer sex from a name.
    local forms={'оглушён','оглушена','оглушено','оглушены'}
    local pronouns={['он']=1,['она']=2,['оно']=3,['они']=4,['вы']=4,['мы']=4}
    local function stun(again)
        return function(who)
            local label=actor(who)
            local g=pronouns[label] or G.combat_plural(who) and 4
            local noun=label:gsub(' %b()$',''):gsub(' %d+$','')
            if not g and G.lower(noun)==noun then
                local _,species=G.report_animal(noun)
                local first=noun:match('^[^ ]+')
                local adj=G.modifier[first]
                g=species or G.gender[noun] or adj and ({m=1,f=2,n=3,p=4})[adj[1]]
                if not g and G.conversation_descriptor and G.conversation_descriptor(who,1) then
                    if first:find('ая$') then g=2 elseif first:find('[иыо]й$') then g=1 end
                end
            end
            if g then return label..' '..again..forms[g] end
            return actor(who,4)..' '..again..'оглушило'
        end
    end
    event({'has been stunned','is stunned','has оглушены'},stun(''))
    event({'has been stunned again','is stunned again','has снова оглушены'},stun('снова '))
end
symptom({'is no longer stunned'},'прошло оглушение','приходит в себя после оглушения')
event({'is stunned by divine power','is ошеломлен божественной силой','is ошеломлён божественной силой'},
    'Божественная сила оглушает %s',nil,nil,4)
event({'has calmed down'},'успокаивается','успокаиваетесь','успокаиваются')
event({'is aware of his surroundings again','is aware of her surroundings again',
    'is aware of your surroundings again','is aware of their surroundings again'},
    'снова понимает, что происходит вокруг','снова понимаете, что происходит вокруг',
    'снова понимают, что происходит вокруг')
event({'is aware of its surroundings again'},'снова реагирует на происходящее вокруг',
    'снова реагируете на происходящее вокруг','снова реагируют на происходящее вокруг')
event({'has sprung from ambush'},'нападает из засады','нападаете из засады','нападают из засады')
event({'was spotted sneaking around','were spotted sneaking around','has been spotted sneaking around',
    'пытается пробраться незаметно. Тревога','пытаетесь пробраться незаметно. Тревога',
    'пытаются пробраться незаметно. Тревога'},'%s заметили при попытке прокрасться',nil,nil,4).named=
    'пытается прокрасться и попадается на глаза'
event({'has become enraged','has впадаете в ярость'},'впадает в ярость','впадаете в ярость','впадают в ярость')
event({'is enraged'},'в ярости')
event({'is no longer enraged'},'%s больше не в ярости','Ярость отступает',nil,1)
event({'has been knocked unconscious','is knocked unconscious','has без сознания',
    'passes out','pass out','теряет out','теряете out'},'теряет сознание','теряете сознание','теряют сознание')
event({'is unconscious'},'без сознания')
event({'regain consciousness','regains consciousness','has regained consciousness'},
    'приходит в сознание','приходите в сознание','приходят в сознание')
event({'passes out from exhaustion','pass out from exhaustion','теряет out from exhaustion','теряете out from exhaustion'},
    'теряет сознание от изнеможения','теряете сознание от изнеможения','теряют сознание от изнеможения')
event({'gives in to pain','give in to pain'},'не выдерживает боли','не выдерживаете боли','не выдерживают боли')
event({'collapse and fall to the ground from over-exertion','collapses and falls to the ground from over-exertion'},
    'падает на землю от перенапряжения','падаете на землю от перенапряжения','падают на землю от перенапряжения')
event({'is having trouble breathing','is с трудом дышит'},'тяжело дышит','тяжело дышите','тяжело дышат')
event({'is having more trouble breathing','is дышит всё тяжелее'},'дышит всё тяжелее','дышите всё тяжелее','дышат всё тяжелее')
event({'looks sick','looks тошнит','feel sick','feel тошнит'},
    '%s испытывает приступ тошноты','Вас тошнит','%s испытывают приступ тошноты',1)
event({'looks even more sick','looks тошнит ещё сильнее','feel even more sick','feel тошнит ещё сильнее'},
    '%s испытывает ещё более сильную тошноту','Вас тошнит ещё сильнее','%s испытывают ещё более сильную тошноту',1)
event({'is nauseated'},'%s тошнит',nil,nil,4)
event({'is knocked over'},'падает с ног','падаете с ног','падают с ног')
event({'is knocked over and tumbles backward','are knocked over and tumble backward'},
    'падает и кувырком откатывается назад','падаете и кувырком откатываетесь назад','падают и кувырком откатываются назад')
event({'is knocked over and tumbles forward','are knocked over and tumble forward'},
    'падает и кувырком катится вперёд','падаете и кувырком катитесь вперёд','падают и кувырком катятся вперёд')
event({'tangle together and tumble forward'},'сцепляется и падает вперёд',
    'сцепляетесь и падаете вперёд','сцепились и упали вперёд')
event({'tangle together and fall over'},
    'сцепляется и падает','сцепляетесь и падаете','сцепились и упали')
event({'is propelled away by the force of the blow','is отлетает в сторону от силы удара'},
    'От удара %s отлетает в сторону','От удара %s отлетаете в сторону','От удара %s отлетают в сторону',1)
event({'is propelled away'},'отлетает в сторону','отлетаете в сторону','отлетают в сторону')
event({'is propelled backward'},'отлетает назад','отлетаете назад','отлетают назад')
event({'отскакивает backward','отскакиваете backward','bounces backward','bounce backward'},
    'отскакивает назад','отскакиваете назад','отскакивают назад')
event({'latches on firmly','latch on firmly'},
    'мёртвой хваткой вцепляется в цель','мёртвой хваткой вцепляетесь в цель','мёртвой хваткой вцепляются в цель')
symptom({'is partially paralyzed'},'частичный паралич','страдает от частичного паралича')
symptom({'is completely paralyzed'},'полный паралич','страдает от полного паралича')
-- Recovery from paralysis alone says nothing about other injuries.
event({'has fully overcome the paralysis','is no longer paralyzed'},
    'У %s полностью прошёл паралич','Паралич полностью прошёл',nil,2).named='полностью оправляется от паралича'
symptom({'has partially overcome the paralysis'},'частично прошёл паралич','частично оправляется от паралича')
event({'has entered a martial trance'},'впадает в боевой транс','впадаете в боевой транс','впадают в боевой транс')
event({'is in a martial trance'},'в боевом трансе')
event({'has left the martial trance'},'выходит из боевого транса','выходите из боевого транса','выходят из боевого транса')
event({'breathes fire','breathe fire','breathes огонь','breathe огонь'},
    'изрыгает пламя','изрыгаете пламя','изрыгают пламя')
event({'breathes dragonfire','breathe dragonfire','breathes драконье пламя','breathe драконье пламя',
    'breathes драконьего','breathe драконьего','breathes драконий огонь','breathe драконий огонь'},
    'изрыгает драконье пламя','изрыгаете драконье пламя','изрыгают драконье пламя')
event({'hurls a ball of fire','hurl a ball of fire','hurls a ball of огонь','hurl a ball of огонь'},
    'бросает огненный шар','бросаете огненный шар','бросают огненный шар')
event({'is struck by a ball of flames','was struck by a ball of flames','were struck by a ball of flames',
    'has been struck by a ball of flames','is поражён огненным шаром','was поражён огненным шаром',
    'were поражён огненным шаром','поражён огненным шаром','has been поражён огненным шаром'},
    'Огненный шар попадает в %s',nil,nil,4).prep=true
event({'shoots out thick strands of webbing','shoot out thick strands of webbing'},
    'выпускает толстые нити паутины','выпускаете толстые нити паутины','выпускают толстые нити паутины')
event({'is caught up in the web','was caught up in the web','were caught up in the web'},
    'запутывается в паутине','запутываетесь в паутине','запутываются в паутине')
event({'has become entangled in a hidden web','запутывается в незаметной паутине'},
    'запутывается в незаметной паутине','запутываетесь в незаметной паутине','запутываются в незаметной паутине')
event({'is tangled in a web'},'запутывается в паутине','запутались в паутине','запутались в паутине')
event({'is partially webbed'},'Паутина частично опутывает %s','Вы частично опутаны паутиной','Они частично опутаны паутиной',4)
event({'is webbed'},'в паутине')
event({'is partially free of the web'},'частично выпутывается из паутины',
    'частично выпутываетесь из паутины','частично выпутываются из паутины')
event({'is completely free of the web'},'полностью выпутывается из паутины',
    'выпутались из паутины','полностью выпутываются из паутины')
event({'is feeling sluggish'},'%s двигается всё медленнее','Ваши движения замедляются','%s двигаются всё медленнее',1)
event({'is numb'},'теряет чувствительность','теряете чувствительность','теряют чувствительность')
event({'has был сражён','has been struck down'},'погибает в бою','погибаете в бою','погибают в бою')
event({'has истёк кровью','has bled to death'},'умирает от потери крови','умираете от потери крови','умирают от потери крови')
event({'has задохнулся','has suffocated'},'задыхается и умирает','задыхаетесь и умираете','задыхаются и умирают')
event({'has задохнулась'},'погибает от удушья','погибаете от удушья','погибают от удушья')
event({'has растаял','has melted'},'плавится','плавитесь','плавятся')
event({'has застрелен','has been shot and killed'},'погибает от выстрела','погибаете от выстрела','погибают от выстрела')
event({'has сгорел'},'сгорает','сгораете','сгорают')
event({'has burned to death','has сгорел заживо'},'сгорает заживо','сгораете заживо','сгорают заживо')
event({'has drowned','has утонул'},'тонет','тонете','тонут')
-- Match the actor separately from the cause. The executable often
-- localizes only the words after the auxiliary, in masculine singular.
local function outcome(raw,native,...)
    fighter_event({'has '..raw,'has '..native},...)
end
local function fatal(raw,native,reason)
    outcome(raw,native,'погибает '..reason,'погибаете '..reason,'погибают '..reason)
end
outcome('solidified','окаменел','затвердевает','затвердеваете','затвердевают')
fatal('died in the heat','погиб от жара','от жара')
outcome('condensed','сконденсировался','конденсируется','конденсируетесь','конденсируются')
outcome('been encased in ice','вмёрз в лёд','%s сковывает лёд',nil,nil,4)
outcome('frozen to death','замёрз насмерть','замерзает насмерть','замерзаете насмерть','замерзают насмерть')
outcome('been encased in cooling lava','погребён застывшей лавой','%s погребает застывающая лава',nil,nil,4)
outcome('been encased in cooling magma','погребён в застывшей магме','%s погребает застывающая магма',nil,nil,4)
outcome('starved to death','умер от голода','умирает от голода','умираете от голода','умирают от голода')
outcome('died of thirst','умер от жажды','умирает от жажды','умираете от жажды','умирают от жажды')
outcome('been scared to death','был напуган до смерти','умирает от страха','умираете от страха','умирают от страха')
outcome('died in the dark','умер во тьме','умирает во тьме','умираете во тьме','умирают во тьме')
outcome('boiled','сварился','закипает','закипаете','закипают')
local function burned(raw,native,where)
    outcome('burned up in '..raw,'сгорел в '..native,'сгорает в '..where,'сгораете в '..where,'сгорают в '..where)
end
burned('dragon fire','огне дракона','драконьем пламени')
burned('magma','магме','магме')
burned('a magma mist','тумане магмы','облаке раскалённых капель магмы')
outcome('succumbed to infection','умер от заражения','умирает от заражения','умираете от заражения','умирают от заражения')
outcome('been hacked to pieces','порублен на куски','%s рубят на куски',nil,nil,4)
outcome('been crushed by a drawbridge','раздавлен мостом','%s насмерть придавливает подъёмный мост',nil,nil,4)
outcome('been scalded to death','был ошпарен насмерть','%s ошпаривает насмерть',nil,nil,4)
outcome('been crushed under the collapsing ceiling','раздавлен обрушившимся потолком',
    '%s насмерть придавливает обрушившийся потолок',nil,nil,4)
fatal('been killed by falling rocks','убит камнепадом','при камнепаде')
outcome('been killed by a vehicle','был сбит вагонеткой','%s насмерть сбивает вагонетка',nil,nil,4)
outcome('been killed by a flying object','был убит летящим предметом','%s убивает летящий предмет',nil,nil,4)
fatal('been killed by a trap','убит ловушкой','в ловушке')
fatal('died after colliding with an obstacle','умер от столкновения с препятствием','при столкновении с препятствием')
outcome('been impaled on spikes','был насажен на колья',
    'погибает, напоровшись на колья','погибаете, напоровшись на колья','погибают, напоровшись на колья')
outcome('been drained of blood','был обескровлен','У %s выпили всю кровь',nil,nil,2)
outcome('been slaughtered','был забит','%s забивают',nil,nil,4)
outcome('been executed','был казнён','%s казнят',nil,nil,4)
outcome('been beheaded','обезглавлен','%s обезглавливают',nil,nil,4)
outcome('been executed by being left out in the air','казнён через оставление на воздухе',
    '%s казнят, оставив на воздухе',nil,nil,4)
outcome('been executed by drowning','казнён через утопление','%s казнят через утопление',nil,nil,4)
outcome('been crucified','был распят','%s распинают',nil,nil,4)
outcome('been buried alive','погребён заживо','%s хоронят заживо',nil,nil,4)
outcome('been burned alive','сожжён заживо','%s сжигают заживо',nil,nil,4)
outcome('been fed to beasts','скормлен животным','%s отдают на растерзание зверям',nil,nil,4)
outcome('vanished','пропал без вести','пропадает без вести','пропадаете без вести','пропадают без вести')
outcome('collapsed','задавлен','%s раздавило',nil,nil,4)
outcome('leapt from a great height','прыгнул с большой высоты',
    'прыгает с большой высоты','прыгаете с большой высоты','прыгают с большой высоты')
outcome('been put to rest','обрёл покой','обретает покой','обретаете покой','обретают покой')
-- Some finds already have complete fortress templates. Match them for
-- a single victim and use the appropriate possessive for "you"/"they".
local function found_body(raw,native,one,many,cause)
    outcome('been found '..raw,'был найден '..native,cause or 'Найдено '..one..' тело — %s',
        'Найдено ваше '..one..' тело','Найдены их '..many..' тела',1,nil,'Найдены '..many..' тела %s')
end
found_body('condensed','сконденсированным','сконденсировавшееся','сконденсировавшиеся')
found_body('solidified','окаменевшим','окаменевшее','окаменевшие')
found_body('boiled','сваренным','сваренное','сваренные')
found_body('melted','расплавленным','расплавленное','расплавленные')
found_body('dead, completely drained of blood','полностью обескровленным','обескровленное','обескровленные')
found_body('dead, frozen','замороженным','замёрзшее','замёрзшие','Найдена жертва холода — %s')
found_body('dead, badly crushed','раздробленным','раздавленное','раздавленные')
found_body('dead, badly burned','обгоревшим','обгоревшее','обгоревшие')
outcome('been found dead','был найден мёртвым','Найдено тело — %s','Найдено ваше тело',
    'Найдены их тела',1,nil,'Найдены тела %s')
outcome('been found dead, contorted in fear','был найден мёртвым с лицом искажённым ужасом',
    'Найдено тело — %s. Лицо искажено ужасом','Найдено ваше тело. Лицо искажено ужасом',
    'Найдены их тела. Лица искажены ужасом',1,nil,'Найдены тела %s. Лица искажены ужасом')
outcome('been found dead, drowned','был найден утонувшим','Найдена жертва утопления — %s',
    'Найдено ваше тело. Вы утонули','Найдены их тела. Они утонули',1,nil,'Найдены тела %s. Они утонули')
outcome('been found dead, dehydrated','был найден обезвоженным','Найдена жертва жажды — %s',
    'Найдено ваше тело. Вы умерли от жажды','Найдены их тела. Они умерли от жажды',1,nil,
    'Найдены тела %s. Они умерли от жажды')
fighter_event({'has been found, starved to death','has been found, умер от голода',
    'has been found dead, starved to death','has been found dead, умер от голода'},
    'Найдена жертва голода — %s','Найдено ваше тело. Вы умерли от голода','Найдены их тела. Они умерли от голода',1,nil,
    'Найдены тела %s. Они умерли от голода')
-- In the executable these fragments are all in the player's voice,
-- even when they follow "The goblin is". Limit them to fighters.
local native_heat={}
local function temperature(raw,native,one,player,many)
    local forms={'is '..raw}
    if native then
        forms[2],forms[3]='is '..native,native
        native_heat[native]=player
        -- Old captures and current captions can both follow a third-person
        -- subject. Only register a complete, known temperature predicate.
        if player~=native then
            forms[4],forms[5]='is '..player,player
            native_heat[player]=player
        end
    end
    fighter_event(forms,one,player,many)
end
temperature('freezing','замораживаетесь','замерзает','замерзаете','замерзают')
temperature('being frozen solid','вмерзаете','промерзает насквозь','промерзаете насквозь','промерзают насквозь')
temperature('blistering','покрываетесь пузырями','покрывается волдырями','покрываетесь волдырями','покрываются волдырями')
temperature('being incinerated','сгораете','сгорает дотла','сгораете дотла','сгорают дотла')
temperature('burning alive','сгораете заживо','сгорает заживо','сгораете заживо','сгорают заживо')
temperature('burning to death','сгораете насмерть','погибает в огне','погибаете в огне','погибают в огне')
temperature('freezing to death','замерзаете на смерть','замерзает насмерть','замерзаете насмерть','замерзают насмерть')
temperature('on fire','в огне','в огне','в огне','в огне')
temperature('melting',nil,'тает','таете','тают')
symptom({'feel less pain','looks less pained','look less pained'},'боль утихает')
symptom({'has less swelling','has видит, что отёк спадает'},'спадает отёк')
symptom({'has fewer wounds','has понемногу залечивает раны'},'становится меньше ран')
symptom({'has fewer damaged tissues','has понемногу восстанавливает повреждённые ткани'},
    'восстанавливаются повреждённые ткани')
symptom({'recovers from nerve damage','recover from nerve damage',
    'recover после повреждения нервов','recovers после повреждения нервов'},'восстанавливаются повреждённые нервы')
symptom({'is less feverish','is уже меньше страдает от жара'},'спадает жар')
symptom({'is less dizzy','is меньше страдает от головокружения'},'головокружение ослабевает')
symptom({'is less nauseated','is меньше страдает от тошноты'},'тошнота ослабевает')
symptom({'is no longer infected','is теперь без признаков инфекции'},'больше нет признаков инфекции')
event({'is less sluggish','is снова двигается свободнее','is no longer sluggish',
    'no longer feel sluggish','no longer feels sluggish'},
    'снова двигается свободнее','снова двигаетесь свободнее','снова двигаются свободнее')
-- Reduced symptoms are separate events from complete recovery.
symptom({'is no longer numb'},'восстанавливается чувствительность')
symptom({'is no longer dizzy'},'прошло головокружение')
symptom({'is no longer nauseated'},'прошла тошнота')
symptom({'is no longer feverish'},'прошёл жар')
symptom({'is no longer in pain'},'прошла боль')
symptom({'is exhausted'},'не осталось сил')
event({'is recovering from exhaustion'},'понемногу восстанавливает силы',
    'понемногу восстанавливаете силы','понемногу восстанавливают силы')
fighter_event({'feel better','feels better'},'чувствует себя лучше','чувствуете себя лучше','чувствуют себя лучше')
fighter_event({'look better','looks better'},'выглядит лучше','выглядите лучше','выглядят лучше')
for _,v in ipairs({'Okay','okay','Хорошо'}) do
    fighter_event({'feel '..v,'feels '..v},'чувствует себя нормально','чувствуете себя нормально','чувствуют себя нормально')
    fighter_event({'looks '..v,'look '..v},'%s, похоже, в порядке',nil,nil,1)
end
fighter_event({'vomit','vomits'},'%s страдает от рвоты','Вас рвёт','Их рвёт',1,'%s страдают от рвоты')
fighter_event({'retch','retches'},'%s испытывает рвотные позывы','У вас рвотные позывы','У них рвотные позывы',1,
    '%s испытывают рвотные позывы')
event({'cough up blood','coughs up blood','cough кровью','coughs кровью'},
    'кашляет кровью','кашляете кровью','кашляют кровью')
event({'vomit blood','vomits blood','vomit кровь','vomits кровь'},'%s рвёт кровью',nil,nil,4)
-- The verb and its complement come from separate dictionary entries.
-- Reuse the complete English event to agree the predicate with the actor.
do
    local function mixed(key,forms)
        local entry={}
        for field,value in pairs(events[key]) do entry[field]=value end
        entry.fighter=true
        for _,form in ipairs(forms) do events[form]=entry end
    end
    mixed('feel less pain',{'чувствуете, что боль утихает','явно меньше страдает от боли'})
    mixed('recover from nerve damage',{
        'восстанавливаетесь from nerve damage','восстанавливается from nerve damage',
        'восстанавливаетесь после повреждения нервов','восстанавливается после повреждения нервов'})
    mixed('cough up blood',{'кашляете up blood','кашляет up blood','кашляете кровью','кашляет кровью'})
    mixed('vomit blood',{'рвота blood','рвота кровь'})
    mixed('feel sick',{'чувствуете sick','выглядит sick','чувствуете тошнит','выглядит тошнит'})
    mixed('feel even more sick',{'чувствуете even more sick','выглядит even more sick',
        'чувствуете тошнит ещё сильнее','выглядит тошнит ещё сильнее'})
    -- Standalone combat fragments can arrive with a translated auxiliary
    -- or none. Preserve a whole non-combat sentence with the same ending.
    mixed('has become enraged',{'впадаете в ярость','имеет впадаете в ярость'})
    mixed('was spotted sneaking around',{'был spotted sneaking around','были spotted sneaking around',
        'имеет been spotted sneaking around'})
    mixed('is struck by a ball of flames',{'был поражён огненным шаром','были поражён огненным шаром',
        'являются поражён огненным шаром','был struck by a ball of flames','были struck by a ball of flames'})
    mixed('is caught up in the web',{'был caught up in the web','были caught up in the web',
        'являются caught up in the web','is caught up в web','are caught up в web'})
    mixed('has been knocked unconscious',{'имеет без сознания'})
    mixed('has been stunned',{'оглушены','имеет оглушены','на время теряет ориентацию'})
    mixed('has been stunned again',{'снова оглушены','имеет снова оглушены','снова теряет ориентацию'})
    mixed('is knocked over',{'is сбит с ног','are сбит с ног','сбит с ног','являются сбит с ног'})
    mixed('bounces backward',{'bounces назад','bounce назад','отскакивает назад','отскакиваете назад'})
    mixed('is having trouble breathing',{'с трудом дышит','являются с трудом дышит'})
    mixed('is having more trouble breathing',{'дышит всё тяжелее','являются дышит всё тяжелее'})
    mixed('latch on firmly',{'крепко вцепляется','крепко вцепляетесь'})
    mixed('has moved out of range',{'теперь вне досягаемости'})
    mixed('tangle together and fall over',{'сцепляетесь и падаете навзничь','сцепились и упали навзничь'})
end
-- 53.18 may repeat the species after a possessive ("Troll 1's troll
-- blood"). Keep the fighter's name and number exactly once.
local fluid_gender={['слёзы']=4,['пыль']=2,['наледь']=2,['слизь']=2}
local function fluid(raw)
    local owner,value=owned(raw)
    if not owner then
        local det,noun=value:match('^([^ ]+) (.+)$')
        local pro=det and arm_owner[G.uncap(det)]
        if pro then owner,value=pro,noun end
    end
    if owner then
        local species,noun=value:match('^(.+) ([^ ]+)$')
        if species and known_fighter(species) then value=noun end
    end
    local label=G.encounters.substance(value,false,false)
    if not label and value:find('^[Яя]д [^A-Za-z]+$') then label=G.uncap(value) end
    if not label then return end
    local plural=label:find('^слёзы')~=nil
    if owner then
        if possessors[owner] then
            local kind=label:match('^([^ ]+)')
            local g=G.gender[kind] or fluid_gender[kind] or (kind:match('[ая]$') and 2 or 1)
            label=G.possessive(owner,g,1)..' '..label
        else
            label=label..' '..actor(owner,2)
        end
    end
    return label,plural
end
local contact_actions={
    {' is injected into ',' are injected into ','попадает в','попадают в',4,'in',' проникает в '},
    {' is sucked out of ',' are sucked out of ','высасывается из','высасываются из',2,'out'},
    {' flows over ',' flow over ','стекает по','стекают по',3},
    {' splatters over ',' splatter over ','забрызгивает','забрызгивают',4},
    {' pours over ',' pour over ','льётся на','льются на',4},
    {' crumbles over ',' crumble over ','осыпается на','осыпаются на',4},
}
for _,v in ipairs(contact_actions) do v[7]=v[7] or ' '..v[3]..' ' end
local function contact(s)
    for _,action in ipairs(contact_actions) do
        local first,last=s:find(action[1],1,true)
        if not first then first,last=s:find(action[2],1,true) end
        if not first then first,last=s:find(action[7],1,true) end
        if first then
            local substance,many=fluid(s:sub(1,first-1))
            if not substance then return end
            local owner,site=owned(s:sub(last+1))
            local c,route=action[5],action[6]
            if route=='out' then
                if site~='wound' and site~='раны' then return end
                site='рана'
            elseif route=='in' and owner and (site=='кровяной' or site:find(' кровяной$')
                or site=='blood' or site:find(' blood$') or site=='кровь') then
                site='кровь'
            elseif not G.combat_limb(site) and not select(2,G.gear_phrase(site,c)) then return end
            local where=owner and owned_part(owner,site,c) or part(site,c)
            return substance..' '..action[many and 4 or 3]..' '..where
        end
    end
end
local spray_forms={
    smoke='дыма',mist='тумана',ash='пепла',steam='пара',vapor='пара',miasma='миазмов',
    sand='песка',flames='пламени',fire='огня',dragonfire='драконьего пламени',
    ['дым']='дыма',['туман']='тумана',['пепел']='пепла',['зола']='пепла',['пар']='пара',
    ['дымка']='дымки',['песок']='песка',['миазмы']='миазмов',['огонь']='огня',['пламя']='пламени',
}
local function spray(raw)
    return spray_forms[G.lower(raw)] or G.encounters.substance(raw,true,false)
end
local hazards={
    dragonfire='под струю драконьего пламени',['a lava mist']='в облако раскалённых капель лавы',
    ['a pool of lava']='в лужу лавы',['a pool of magma']='в лужу магмы',['a pool of water']='в лужу воды',
    ['the fire']='в огонь',['the flames']='в пламя',
}
-- X16840 used to supply only an adjective. Map both readings here,
-- independently of the capitalised map label for the same effect.
for _,name in ipairs({'драконьего','драконий огонь','драконье пламя'}) do
    hazards[name],spray_forms[name]=hazards.dragonfire,spray_forms.dragonfire
end
for mixed,raw in pairs({
    ['a pool of лава']='a pool of lava',['a pool of магма']='a pool of magma',
    ['a pool of вода']='a pool of water',['a испарения лавы']='a lava mist',
    ['огонь']='the fire',['the огонь']='the fire',['пламя']='the flames',['the пламя']='the flames',
}) do hazards[mixed]=hazards[raw] end
-- Creature events use the same destination after both "fall" and
-- "vomit". Only the latter takes an accusative subject in Russian.
local function sickness(ending,where)
    if where~='' then
        fighter_event({'vomit'..ending,'vomits'..ending},'%s рвёт'..where,nil,nil,4)
    end
    local web=ending..' and bits of it get stuck in the web'
    fighter_event({'vomit'..web,'vomits'..web},'%s рвёт'..where..', и часть брызг остаётся на паутине',nil,nil,4)
end
sickness('','')
for _,places in ipairs({
    {'в океанскую волну','ocean wave'},{'в морскую пену','sea foam','морская пена'},
    {hazards['the fire'],'fire','огонь'},{hazards['the flames'],'flames','пламя'},
    {hazards['a lava mist'],'lava mist','испарения лавы'},
    {'в драконье пламя','dragonfire','драконьего','драконий огонь','драконье пламя'},
}) do
    local where=places[1]
    for i=2,#places do
        local ending=' into the '..places[i]
        fighter_event({'fall'..ending,'falls'..ending},'падает '..where,'падаете '..where,'падают '..where)
        sickness(ending,' '..where)
    end
end
local function cloud(s)
    local who,be,source=s:match('^(.+) ([^ ]+) caught in (.+)$')
    if not who then who,be,source=s:match('^(.+) ([^ ]+) caught в (.+)$') end
    if who and (be=='is' or be=='are' or be=='was' or be=='were'
        or be=='являются' or be=='был' or be=='были') then
        local name=actor(who)..' '
        local hit=name..voice(who,'попадает','попадаете','попадают')
        if hazards[source] then return hit..' '..hazards[source] end
        if source=='a cloud of flames' or source=='a cloud of пламя' then
            return name..voice(who,'оказывается','оказываетесь','оказываются')..' в облаке пламени'
        end
        local kind,raw=source:match('^a ([a-z]+) of (.+)$')
        if kind=='cloud' and G.field_event then
            local weather=G.field_event(s)
            if weather then return weather end
        end
        local substance=raw and spray(raw)
        if not substance then return end
        if kind=='cloud' then return hit..' в облако '..substance end
        if kind=='burst' then return hit..' под струю '..substance end
    end
    local target,raw=s:match('^(.+) breathes? a cloud of (.+)$')
    local substance=raw and spray(raw)
    if substance then return actor(target)..' '..voice(target,'выдыхает','выдыхаете','выдыхают')..' облако '..substance end
end
-- DF can replace every word before the journal checks for Latin text.
local native_move
do
    local verbs={
        ['бросаетесь']='charge',['бросается']='charge',['прыгаете']='leap',['прыгает']='leap',
        ['сталкиваетесь']='collide',['сталкивается']='collide',collide='collide',collides='collide',
        ['промахиваетесь']='miss',['промахивается']='miss',
        ['наносит']='strike',['наносите']='strike',
    }
    -- Jumping onto terrain is a travel command. A combat leap, charge
    -- or collision needs two identifiable fighters.
    function native_move(s)
        for pos,verb in s:gmatch('() ([^ ]+)%f[ ]') do
            local kind=verbs[verb]
            if kind then
                local rest=s:sub(pos+#verb+2)
                local target
                if kind=='collide' then target=rest:match('^со? (.+)$') or rest:match('^with (.+)$')
                elseif kind=='miss' then target=rest:match('^мимо (.+)$')
                elseif kind=='strike' then target=rest:match('^удар по (.+)$')
                else target=rest:match('^на (.+)$') end
                local who=s:sub(1,pos-1)
                local name=target and (with_tool(target) or target)
                if name and status_fighter(who) and (known_fighter(name)
                    or name:find(' ',1,true) and personal_name(name)) then return who,kind,target end
            end
        end
    end
end
local native_endings={}
-- The game can translate the participle before it knows whether the
-- injury concerns a tendon, a ligament, or several nerves.
local native_injuries={'рассечено ударом','отсечены','ушиблена','растянуто','растянута','разорвана'}
local function native_injury(s)
    for _,term in ipairs(native_injuries) do
        if s:find(' '..term,1,true) then return true end
    end
end
function G.combat_status_preview(s)
    if not s:find('[!.]$') then return end
    if s:find('^Вы начинаете накладывать на тетиву ') or s:find('^Вы заканчиваете накладывать на тетиву ')
        or s:find('^Вы прекращаете накладывать на тетиву ') or s:find('^Вы прекращаете заряжать ')
        or s:find('^Вы начинаете бросок ') or s:find('^Не получилось ухватиться за ') then return true end
    if native_possession(s) or native_embedded(s) or native_injury(s) then return true end
    if s:find(' не удаётся завершить атаку[!.]$') or s:find(' крепко застревает в ране[!.]$')
        or s:find(' ломается[!.]$') or s:find(' теряете захват ',1,true) then return true end
    if s:find(' сминается[!.]$') or s:find(' раскалывается с кровавым хрустом[!.]$') then return true end
    if s:find(' сбит с ног',1,true) or s:find(' застигнут врасплох яростью ',1,true) then return true end
    if s:find(' но ',1,true) and (s:find(' атакует ',1,true) or s:find(' атакуете ',1,true)) then return true end
    if s:find(' на ',1,true) or s:find(' мимо ',1,true) or s:find(' сталкива',1,true) or s:find(' удар по ',1,true) then
        local lead=s:match('^(.-),? но .+$') or s:sub(1,-2)
        if native_move(lead) then return true end
    end
    local forms=native_endings[s:match(' ([^ ]+)[!.]$')]
    if not forms then return end
    for _,ending in ipairs(forms) do
        if #s>#ending+1 and s:sub(-#ending-1,-2)==ending
            and status_fighter(s:sub(1,-#ending-2)) then return true end
    end
end
-- In a ghost attack the afflicted creature and the attacker are
-- separate slots. Some game builds localize the predicate alone.
local sudden={}
local function inflicts(forms,one,player,many,c)
    for _,v in ipairs(forms) do sudden[' '..v..' ']={one,player,many,c} end
end
inflicts({'sucks the wind out of','suck the wind out of','выбивает почву из-под ног','сбивает дыхание у'},
    'сбивает %s дыхание','сбиваете %s дыхание','сбивают %s дыхание',3)
inflicts({'raises a high fever in','raise a high fever in','вызывает жар в','вызывает сильный жар у'},
    'вызывает у %s сильный жар','вызываете у %s сильный жар','вызывают у %s сильный жар',2)
inflicts({'causes a spell of dizziness in','cause a spell of dizziness in','вызывает заклинание головокружения','вызывает приступ головокружения у'},
    'вызывает у %s приступ головокружения','вызываете у %s приступ головокружения','вызывают у %s приступ головокружения',2)
inflicts({'paralyzes','paralyze','парализует'},'парализует %s','парализуете %s','парализуют %s',4)
inflicts({'inflicts excruciating pain upon','inflict excruciating pain upon','причиняет мучительную боль','причиняет невыносимую боль'},
    'причиняет %s невыносимую боль','причиняете %s невыносимую боль','причиняют %s невыносимую боль',3)
inflicts({'stuns','stun','оглушает'},'оглушает %s','оглушаете %s','оглушают %s',4)
inflicts({'batters','batter'},'с силой бьёт %s','с силой бьёте %s','с силой бьют %s',4)
fighter_event({'convulse and retch','convulses and retches','судороги и рвотные позывы'},'У %s судороги и рвотные позывы',nil,nil,2)
local function affected(raw,c)
    local ghost=raw:gsub('^[Tt]he ',''):gsub('^an? ','')
    local name=ghost:match('^[Gg]hostly (.+)$') or ghost:match('^[Gg]host of (.+)$')
    if name and (known_fighter(name) or personal_name(name)) then
        return inflect('призрак',c)..' '..actor(name,2)
    end
    if c==1 and raw:match('^[Пп]ризрак [^A-Za-z]+$') then return raw end
    local pro=G.personal(raw,1)
    if pro=='я' or pro=='мы' then return end
    if known_fighter(raw) or personal_name(raw) or ghost:match('^[Gg]host ?%d*$') then
        return actor(raw,c,c==2)
    end
end
-- In "has been ... by ..." the first actor is the victim. Keep the
-- established fortress notices for the two complete exclamation templates.
local function assailant(s,punct)
    if not s:find(' by ',1,true) then return end
    local victim,form,source=s:match('^(.-) has (.-) by (.+)$')
    local alert=victim and punct=='!'
    if not victim then victim,form,source=s:match('^(.-) have (.-) by (.+)$') end
    local drained=form=='been drained of blood'
    local murder=form=='been murdered'
    if not (drained or murder or form=='been scared to death' or form=='был напуган до смерти') then return end
    local agent=affected(source,1)
    if not agent then return end
    if alert and (murder or (drained and not G.personal(source,1) and not G.personal(victim,1))) then
        local name=affected(victim,1)
        if not name then return end
        if murder then return 'Убийство! Жертва — '..name..', убийца — '..agent..'.' end
        return 'Жертва — '..name..'. Всю кровь у неё '..voice(source,'выпивает','выпиваете','выпивают')..' '..agent..'!'
    end
    local target=affected(victim,drained and 2 or 4)
    if not target then return end
    local verb
    if drained then verb=voice(source,'выпивает','выпиваете','выпивают')..' у '..target..' всю кровь'
    elseif murder then verb=voice(source,'убивает','убиваете','убивают')..' '..target
    else verb=voice(source,'пугает','пугаете','пугают')..' '..target..' до смерти' end
    return G.cap(agent)..' '..verb..punct
end
local function sudden_effect(s)
    if not s:find('[A-Za-z]') then return end
    local subject,object=s:match('^(.+) makes? (.+) convulse and retch$')
    if not subject then subject,object=s:match('^(.+) makes? (.+) судороги и рвотные позывы$') end
    if not subject then subject,object=s:match('^(.+) makes? (.+) конвульсии и рвоту$') end
    if subject then
        local cause,target=affected(subject,1),affected(object,2)
        if cause and target then
            return cause..' '..voice(subject,'вызывает','вызываете','вызывают')..' у '..target..' судороги и рвотные позывы'
        end
    end
    for term,entry in pairs(sudden) do
        local i,j=s:find(term,1,true)
        if i then
            local who=s:sub(1,i-1)
            local cause,target=affected(who,1),affected(s:sub(j+1),entry[4])
            if cause and target then return cause..' '..voice(who,entry[1],entry[2],entry[3]):format(target) end
        end
    end
end
local function status(s)
    -- Adventure can emit the same unnamed speaker first in dialogue,
    -- then in STAND_UP with only the verb already translated.
    local rising=s:match('^(.+) встаёт$') or s:match('^(.+) stands up$')
    if rising and G.conversation_descriptor then
        local who=G.conversation_descriptor(rising,1)
        if who then return who..' встаёт' end
    end
    if s=='The webs make it impossible to stand' then return 'Паутина не даёт вам встать' end
    if s=='Many are stunned by divine power' or s=='Многие stunned by divine power'
        or s=='Many are ошеломлен божественной силой' or s=='Many are ошеломлён божественной силой' then
        return 'Божественная сила оглушает многих'
    end
    local spill=contact(s) or sudden_effect(s)
    if spill then return spill end
    if s:find(' caught in ',1,true) or s:find(' caught в ',1,true) or s:find(' a cloud of ',1,true) then
        local result=cloud(s)
        if result then return result end
    end
    local lead,assault=s:match('^(.+) surprised by the ferocity of (.+)$')
    if not lead then lead,assault=s:match('^(.+) застигнут врасплох яростью (.+)$') end
    local charge=assault and (assault:match('^(.+) onslaught$') or assault:match('^(.+) натиска$'))
    local victim=lead and (lead:match('^(.+) is$') or lead:match('^(.+) are$')
        or lead:match('^(.+) являются$') or status_fighter(lead) and lead)
    if victim and charge then
        local assailant=charge:match("^(.+)'s$")
        local owner=arm_owner[G.uncap(charge)] or charge:lower()
        local start
        if assailant then start='Яростный натиск '..actor(assailant,2)
        elseif possessors[owner] then start=G.possessive(owner,1,1)..' яростный натиск' end
        if start then return start..' застаёт '..actor(victim,4)..' врасплох' end
    end
    -- Knockdown, tumble and direction are three separate game strings.
    -- Keep a plain fall distinct from a forward or backward tumble.
    if s:find(' сбит с ног ',1,true) or s:find(' knocked over ',1,true) then
        local who,ending=s:match('^(.-) сбит с ног (.+)$')
        if not who then who,ending=s:match('^(.-) knocked over (.+)$') end
        if who then
            who=who:gsub(' is$',''):gsub(' are$',''):gsub(' являются$','')
            local motion,dir=ending:match('^(.+) ([^ ]+)$')
            if dir=='назад' then dir='backward' elseif dir=='вперёд' then dir='forward' end
            if (dir=='backward' or dir=='forward') and (motion=='and tumble' or motion=='and tumbles'
                or motion=='и падаете кувырком' or motion=='и падает кувырком') and status_fighter(who) then
                s=who..' is knocked over and tumbles '..dir
            end
        end
    end
    for pos in s:gmatch('() ') do
        local entry=events[s:sub(pos+1)]
        if entry then
            local who=s:sub(1,pos-1)
            if entry.fighter and not status_fighter(who) then return end
            if type(entry[1])=='function' then return entry[1](who) end
            if entry.they and G.personal(who,1)=='они' then return entry.they end
            if entry.group and group_name(who) then return entry.group:format(actor(who,2)) end
            local text=voice(who,entry[1],entry[2],entry[3])
            if entry.case then
                local description=entry.named and G.conversation_descriptor and G.conversation_descriptor(who,1)
                if description then return G.cap(description)..' '..entry.named end
                local label=actor(who,entry.case,entry.prep or entry.case==2)
                -- A bare name in a saved report does not supply gender or a
                -- declension. Keep it as subject and leave known actors alone.
                if entry.named and (label:match('^[А-ЯЁа-нр-яёоп][А-ЯЁа-нр-яёоп %-]*$')
                    or label:match('^[A-Z][A-Za-z%-]+ [A-Z][A-Za-z%-]+$'))
                    and not G.personal(who,1) and not G.combat_plural(who)
                    and label==actor(who,1) and not actor(who,entry.case,false,true) then
                    return G.cap(label)..' '..entry.named
                end
                -- A translated arena label after a dash is already a
                -- complete name, e.g. "Найдено тело — Гоблин 2".
                if entry.case==1 and who:find(' %d+$') and text:find(' — %s',1,true)
                    and G.uncap(who)==label then label=who end
                return text:format(label)
            end
            return actor(who)..' '..text
        end
    end
end
local function known_site(site)
    if G.combat_limb(site) or G.d.gear_limb[site] or normalized[site] then return true end
    local digit,parent=site:match('^(.-), (.+)$')
    return digit and G.combat_limb(digit) and G.combat_limb(parent)
end
local effects={
    severing='перерезая',shattering='дробя',breaking='ломая',cutting='рассекая',
    ['tearing apart']='разрывая в клочья',piercing='пронзая',puncturing='пробивая',
    chipping='откалывая кусочек',['отколов кусочек']='откалывая кусочек',
    ['breaking away']='отрывая',['отрывая']='отрывая',
    ['ушибая']='ушибая',['bruising']='ушибая',['разрывая на части']='разрывая в клочья',
    ['разрывая']='надрывая',['tearing']='надрывая',['разбивая']='дробя',['ломая']='ломая',
    ['fracturing']='ломая',['повреждая']='повреждая',['разрывая на куски']='разрывая на куски',
    ['вскрывая']='рассекая',['прокусывая']='прокусывая',['рассекая']='рассекая',
    ['вдавливая']='вдавливая',['пронзая']='пронзая',['пробивая']='пробивая',['denting']='сминая',
    ['сминая']='сминая',['оставив вмятину']='сминая',
    ['перерезая']='перерезая',['перебивая']='перебивая',['оставляя вмятину в']='оставляя вмятину в',
}
local impact_end={
    ['but it glances away']='но отскакивает',
    ['but the attack glances away']='но удар приходится вскользь',
    ['but the attack passes right through']='но удар проходит насквозь',
    ['but it passes right through']='но проходит насквозь',
    ['but there is no force']='но удар слишком слаб',
    ['lightly tapping the target']='едва касаясь цели',
    ['the severed part sails off in an arc']='отсечённая часть отлетает по дуге',
    ['it is mostly cut away from the rest of the torso']='эта часть тела почти отделяется от туловища',
    ['раненая часть тела collapses']='повреждённая часть тела разрушается',
    ['разрывая it']='надрывая ткань',['tearing it']='надрывая ткань',
    ['повреждая it']='повреждая эту часть тела',['chipping it']='повреждая эту часть тела',
}
-- The executable substitutes these complete endings before assembling
-- a report. A projectile going through its target is not a miss.
for native,key in pairs({
    ['но атака отскакивает']='but the attack glances away',
    ['но атака проходит мимо']='but the attack passes right through',
    ['но проходит мимо']='but it passes right through',
    ['но силы было недостаточно']='but there is no force',
    ['слегка задев цель']='lightly tapping the target',
}) do impact_end[native]=impact_end[key] end
local damage={
    collapses='разрушается',['is crushed']='сминается',['is torn apart']='разрывается на части',
    ['is cloven asunder']='раскалывается надвое',['is ripped to shreds']='разрывается в клочья',
    ['is ripped into loose shreds']='разлетается на клочки',['splits in gore']='раскалывается в брызгах крови',
    ['explodes into gore']='разлетается кровавыми брызгами',
    ['collapses into a lump of gore']='превращается в кровавую кашу',
    ['is smashed into the body, an unrecognizable mass']='вдавливается внутрь, превращаясь в бесформенное месиво',
}
local damage_site={['the injured part']='повреждённая часть тела',['раненая часть тела']='повреждённая часть тела',
    ['the part']='эта часть тела',['эта часть тела']='эта часть тела',
    ['the main part']='основная часть тела',['main part']='основная часть тела'}
-- Some damage clauses also appear as separate reports. An auxiliary
-- or a Russian verb supplied by the executable may still be singular.
local damage_forms={}
for key,text in pairs(damage) do
    local form={text,(text:gsub('ается','аются',1))}
    damage_forms[key],damage_forms[text]=form,form
    if key:find('^is ') then damage_forms['are '..key:sub(4)]=form end
end
damage_forms['проваливается']=damage_forms.collapses
local smashed=damage_forms['is smashed into the body, an unrecognizable mass']
damage_forms['вминается в тело, превращаясь в бесформенное месиво']=smashed
damage_forms['раскалывается с кровавым хрустом']=damage_forms['splits in gore']
-- The native dictionary stores the final exclamation mark separately
-- from the body site. Keep older spellings and reject ambiguous labels.
do
    local aliases={}
    for key in pairs(damage) do
        for _,label in ipairs(G.labels(' '..key..'!')) do
            local word=G.trim(label):gsub('!$','')
            local prior=aliases[word]
            if prior==nil then aliases[word]=damage_forms[key]
            elseif prior~=damage_forms[key] then aliases[word]=false end
        end
    end
    for word,form in pairs(aliases) do
        if form and word~='' and not damage_forms[word] then damage_forms[word]=form end
    end
end
-- Armour is dented or crushed out of shape. A crushed body part is an
-- injury, even if the native translator used the same verb for both.
damage_forms['is crushed'].injury={'раздавлен','раздавлена','раздавлено','раздавлены'}
local function standalone_damage(s)
    if s=='The severed part sails off in an arc' then return impact_end[G.uncap(s)] end
    if s=='It is a gelding strike' or s=='It is a gelding blow' then return 'Это кастрирующий удар' end
    if s=='The geldables have been torn away' then return 'Половые органы оторваны' end
    for pos in s:gmatch('() ') do
        local predicate=s:sub(pos+1)
        local form=damage_forms[predicate]
        if form then
            local raw=s:sub(1,pos-1)
            -- A complete hit can end with this same damage clause.
            -- The preceding sentence is not an item or a plural subject.
            if raw:find(', и ',1,true) then return end
            local generic=damage_site[G.uncap(raw)]
            if generic then return generic..' '..(form.injury and form.injury[2] or form[1]) end
            local owner,object=owned(raw)
            local limb,gender=G.combat_limb(object)
            if not limb and normalized[object] then limb,gender=G.combat_limb(normalized[object]) end
            local tissue=tissue_gender[normalized[object] or object]
            gender=gender or tissue
            if not limb and not tissue and not normalized[object] then
                -- A bridge or floor can also collapse in fortress mode.
                if form==damage_forms.collapses then return end
                local name
                name,gender=G.combat_gear(object,1)
                if not name or not gender then return end
            end
            local label=owner and owned_part(owner,object,1) or part(object)
            if form.injury and (limb or tissue) and gender then return label..' '..form.injury[gender] end
            return label..' '..form[gender==4 and 2 or 1]
        end
    end
end
local quantity={
    [' a piece of ']='кусок',[' half of ']='половину',[' most of ']='большую часть',[' the rest of ']='остаток',
    [' кусок ']='кусок',[' половину ']='половину',[' большую часть ']='большую часть',[' остаток ']='остаток',
}
local function armor_path(label)
    local hole=label:match('^a hole in (.+)$')
    if hole then return 'через отверстие в '..item_label(hole,6) end
    return 'сквозь '..item_label(label,4)
end
-- Parse "most of the muscle" as a genitive before the usual "the"
-- separator. The executable can translate the quantity independently.
local function portion(s,native)
    for token,amount in pairs(quantity) do
        local first,last=s:find(token,1,true)
        local verb=first and effects[s:sub(1,first-1)]
        if verb then
            local raw=s:sub(last+1)
            if native then
                -- "мышцы" can be the finished genitive or a new plural.
                -- Only a known singular in the nominative needs repair.
                local name,gender=G.combat_limb(raw)
                if not name or not gender or gender==4 then return end
            end
            local tissue,armor=raw:match('^(.-) through (.+)$')
            if not tissue then tissue,armor=raw:match('^(.-) сквозь (.+)$') end
            local label=part(tissue or raw,2)
            if verb=='откалывая кусочек' or (verb=='отрывая' and amount=='кусок'
                    and (label=='кости' or label=='черепа' or label=='зуба')) then verb='откалывая' end
            return verb..' '..amount..' '..label..(armor and ' '..armor_path(armor) or '')
        end
    end
end
-- The native adjective may have been translated before the plural organ
-- name was appended. Do not send this pair to the material/item parser.
local condition_plural={
    reeking='смердящие',['смердящий']='смердящие',stinking='вонючие',['вонючий']='вонючие',
    filthy='грязные',foul='грязные',['грязный']='грязные',rotten='гнилые',['гнилой']='гнилые',
    rancid='протухшие',['протухший']='протухшие',fetid='зловонные',['зловонный']='зловонные',
    decomposing='разлагающиеся',['разлагающийся']='разлагающиеся',
}
local function effect(s)
    if impact_end[s] then return impact_end[s] end
    for source,label in pairs(damage_site) do
        if s:sub(1,#source+1)==source..' ' then
            local ending=damage_forms[s:sub(#source+2)]
            if ending and ending.injury then return label..' '..ending.injury[2] end
            if ending and (s:find('[A-Za-z]') or ending==damage_forms['splits in gore'] or ending==smashed) then
                return label..' '..ending[1]
            end
        end
    end
    local deflector=s:match('^but it is deflected by (.+)$') or s:match('^but the attack is deflected by (.+)$')
        or s:match('^но удар отражает (.+)$')
    if deflector then
        return 'но удар '..item_verb(deflector,'принимает','принимают')..' на себя '..item_label(deflector,1)
    end
    local path=s:match('^passing through (.+)$')
    if path then return 'пролетая '..armor_path(path) end
    local organs=s:match('^расплёскивая (.+)$') or s:match('^spilling (.+)$')
    if organs then
        local owner,body=owned(organs)
        local adj,noun=body:match('^(.-) ([^ ]+)$')
        local mod=condition_plural[adj]
        local label=mod and (noun=='guts' or noun=='кишки') and mod..' кишки' or part(body,4)
        if owner and not possessors[owner] then label=label..' '..actor(owner,2) end
        return 'выпуская наружу '..label
    end
    local joint=s:match('^the (.-) collapses$')
    if joint then return part(joint)..' не выдерживает' end
    local bone,tissue=s:match('^защемляя (.-) through the (.+)$')
    if not bone then bone,tissue=s:match('^jamming the (.-) through the (.+)$') end
    if bone then return 'вдавливая '..part(bone,4)..' в '..part(tissue,4) end
    local piece=portion(s)
    if piece then return piece end
    local verb,obj=s:match('^(.-) the (.+)$')
    if not effects[verb] then
        local action,tissue=s:match('^(.-) an? (.+)$')
        if effects[action] and tissue_gender[normalized[tissue] or tissue] then verb,obj=action,tissue end
    end
    if not effects[verb] then verb,obj=s:match('^(.-) (it)$') end
    if verb and effects[verb] then
        local v,protection=obj:match('^(.-) through (.+)$')
        local ins=verb=='оставляя вмятину в' and 6 or effects[verb]=='откалывая кусочек' and 2 or 4
        local value=part(v or obj,ins)
        local result=effects[verb]..' '..value
        if protection then result=result..' '..armor_path(protection) end
        return result
    end
    return s
end
-- A comma can also separate a digit from its parent hand. Only a known
-- damage clause ends the site. Include rendered forms for a second pass.
local clause={['но']=true,['и']=true,['защемляя']=true,['расплёскивая']=true,['раздробив']=true,['слегка']=true,
    but=true,lightly=true,passing=true,jamming=true,spilling=true}
for source,result in pairs(effects) do
    clause[source:match('^[^ ]+')]=true
    clause[result:match('^[^ ]+')]=true
end
local outcomes={' и отсечённая ',' and раненая ',' and эта часть тела ',' и раненая ',' и часть тела ',
    ' and the injured part ',' and the severed part ',' and the part ',' and the main part ',' and it is mostly cut away '}
local function outcome_pos(s)
    local first=s:find(' and the .- collapses$') or #s+1
    for _,marker in ipairs(outcomes) do
        local pos=s:find(marker,1,true)
        if pos and pos<first then first=pos end
    end
    return first
end
local function tail(s)
    if not s or s=='' then return '' end
    local whole=s:sub(1,2)==', ' and impact_end[s:sub(3)]
    if whole then return ', '..whole end
    -- The overlay can see the finished enumeration again. A Russian list
    -- already has its final conjunction. Do not join the clauses a second time.
    if s:find('^, ') and not s:find('[a-zA-Z]') and not s:find('^, но удар отражает ') then
        if not s:find(' и ',1,true) and not s:find(', ',3,true) then
            local amount=portion(s:sub(3),true)
            if amount then return ', '..amount end
        end
        return (s:gsub('^, (раздробив [^,]+) и %1$',', дважды %1'))
    end
    -- The final clause is a separate sentence within the report. It may
    -- itself contain a comma that does not separate two injuries.
    local last=outcome_pos(s)
    if last<=#s then
        local ending=s:sub(last):gsub('^ and ',''):gsub('^ и ','')
        return tail(s:sub(1,last-1))..', и '..effect(ending)
    end
    local function separate(sep,word)
        return (clause[word] and '\1' or sep)..word
    end
    local t=s:gsub('^, ',''):gsub('( and )([^ ,]+)',separate):gsub('(, )([^ ,]+)',separate)
        :gsub(' и расплёскивая ','\1расплёскивая ')
    -- One impact can damage the same kind of tissue several times.
    -- Count the complete effect, including its body site and armour.
    local results,counts={},{}
    for v in (t..'\1'):gmatch('(.-)\1') do
        if v~='' then
            local piece=effect(v)
            if not counts[piece] then results[#results+1]=piece end
            counts[piece]=(counts[piece] or 0)+1
        end
    end
    -- Coordinate matching wounds from the same blow. Keep any armour
    -- qualifier at the end and never move it to another tissue.
    if #results==3 and results[2]:find('^дробя ') then
        local a=results[1]:match('^разрывая в клочья (.+)$')
        local b=results[3]:match('^разрывая в клочья (.+)$')
        if a and b and counts[results[1]]==1 and counts[results[2]]==1 and counts[results[3]]==1
            and not a:find(' сквозь ',1,true) and not results[2]:find(' сквозь ',1,true) then
            return ', '..results[2]..', а также разрывая '..a..' и '..b
        end
    end
    local parts,group,doing={},{},nil
    local function flush()
        if #group>0 then parts[#parts+1]=doing..' '..G.list(group) end
        group,doing={},nil
    end
    for _,p in ipairs(results) do
        local count=counts[p]
        if count>1 then
            local times=count==2 and 'дважды' or count==3 and 'трижды'
            p=p:gsub('^разрывая в клочья ','разрывая ')
            p=times and times..' '..p or p..' ('..count..')'
        end
        local verb,what=p:match('^([^ ]+) (.+)$')
        if verb=='разрывая' and what:find('^в клочья ') then
            verb='разрывая в клочья'
            what=what:sub(#'в клочья '+1)
        end
        if doing and doing~=verb then flush() end
        if verb and (effects[verb] or verb=='надрывая' or verb=='дробя' or verb=='разрывая в клочья') then
            doing=verb
            group[#group+1]=what
        else
            parts[#parts+1]=p
        end
    end
    flush()
    return ', '..G.list(parts)
end
local function split(s)
    local first=outcome_pos(s)
    for pos,word in s:gmatch('(), ([^ ,]+) ') do
        if pos>=first then break end
        if clause[word] then first=pos break end
    end
    return s:sub(1,first-1),s:sub(first)
end
-- DF can put the direction after either the body part or the instrument.
-- Leave names, quality marks and the entire damage clause intact.
local directions={[' from behind']='сзади ',[' сзади']='сзади ',[' from the side']='сбоку ',[' сбоку']='сбоку '}
local function strike_part(body)
    -- In a hit location "chest" means anatomy. In the equipment slot
    -- it can still be a container.
    return body=='chest' and 'грудь' or body
end
local function location(site)
    local label=part(site,4)
    local extended=label:find('^втор') or label:find('^внутр') or label:find('^внеш')
    return (extended and ' во ' or ' в ')..label
end
-- DF can decline the location itself. Reverse only actual accusatives
-- from the body dictionary, keeping this lookup out of ordinary reports.
local site_cases
local function native_site(label)
    if known_site(label) then return label end
    if not site_cases then
        site_cases={}
        for _,raw in pairs(G.d.gear_limb) do
            local slot=G.combat_limb(raw,4)
            if slot then site_cases[slot]=raw end
        end
        for raw in pairs(body_gender) do site_cases[G.combat_limb(raw,4)]=raw end
    end
    return site_cases[label]
end
-- The native battle log can put its generic instrumental ending after
-- the comma in "левой кисть,ом но удар отражает Your ...". Restrict
-- recovery to the hand, hit location and armour slots of that report.
local function native_deflection(s,short)
    if not s:find(' но удар отражает ',1,true) then return end
    local hit,armor=s:match('^(.-) но удар отражает (.+)$')
    if not hit then return end
    local who,person,place,side,arm=hit:match('^(.-) бьёт (.-) в (.-) ([^ ]+) ([^ ]+)$')
    if not who then who,person,place,side,arm=hit:match('^(.-) бьёте (.-) в (.-) ([^ ]+) ([^ ]+)$') end
    if not who or (side~='левой' and side~='правой') then return end
    if arm~='кисть,ом' and arm~='кистью,' and arm~='рукой,' then return end
    local site=native_site(place)
    local _,item=owned(armor)
    if not site or not G.combat_gear(item,1) then return end
    return foe(who,1,short)..' '..voice(who,'бьёт','бьёте','бьют')..' '..foe(person,4,short)
        ..' '..side..' рукой'..location(site)..', '..effect('но удар отражает '..armor)
end
local function strike_site(rest)
    local loc,extra=split(rest)
    local body,tool=with_tool(loc)
    body=body or loc
    for ending,dir in pairs(directions) do
        if body:sub(-#ending)==ending then
            return strike_part(body:sub(1,-#ending-1)),tool,dir,extra
        elseif tool and tool:sub(-#ending)==ending then
            return strike_part(body),tool:sub(1,-#ending-1),dir,extra
        end
    end
    return strike_part(body),tool,'',extra
end
-- A bite may have both a damage list and a final action. Split the
-- latter before interpreting the last tissue or instrument in the list.
local latch={['latch on firmly']=true,['latches on firmly']=true,
    ['крепко вцепляется']=true,['крепко вцепляетесь']=true}
local function hit_parts(rest,biter)
    local hold
    if biter then
        local head,ending=rest:match('^(.+) and (.+)$')
        if not head then head,ending=rest:match('^(.+) и (.+)$') end
        if ending then
            local who,move=ending:match('^(.+) (latch.- on firmly)$')
            if not who then who,move=ending:match('^(.+) (крепко [^ ]+)$') end
            if latch[ending] or (latch[move] and same(biter,who)) then
                rest=head:gsub(',$','')
                hold=voice(biter,'не отпускает','не отпускаете','не отпускают')
            end
        end
    end
    local site,tool,dir,extra=strike_site(rest)
    local last=tail(extra)
    if biter and last==', но удар приходится вскользь' then last=', но зубы соскальзывают' end
    if hold then last=last..(last=='' and ' и ' or ', и ')..hold end
    return site,tool,dir,last
end
-- Keys in the creature and item raws are paired (e.g. "lash:lashes").
-- The game may also provide a localized verb with an English target.
-- Keep the voice and the case required by the verb together.
local blows={}
local function blow(base,third,one,player,many,style)
    local info={one,player,many,style}
    blows[base],blows[third]=info,info
    blows[one],blows[player],blows[many]=info,info,info
end
blow('punch','punches','бьёт','бьёте','бьют','fist')
blow('strike','strikes','бьёт','бьёте','бьют')
blows.slap,blows.slaps,blows.hit,blows.hits=blows.strike,blows.strike,blows.strike,blows.strike
blows['шлёпает'],blows['шлёпаете'],blows['ударяете']=blows.strike,blows.strike,blows.strike
blow('bash','bashes','бьёт','бьёте','бьют')
blow('kick','kicks','пинает','пинаете','пинают','kick')
blow('bite','bites','кусает','кусаете','кусают','bite')
blow('snatch at','snatches at','цапает','цапаете','цапают','snatch')
blow('snatch','snatches','хватает','хватаете','хватают','grab')
blows.grabs=blows.snatch
blow('push','pushes','толкает','толкаете','толкают')
blow('gore','gores','бодает','бодаете','бодают')
blow('pierce','pierces','пронзает','пронзаете','пронзают')
blow('sting','stings','жалит','жалите','жалят')
blow('peck','pecks','клюёт','клюёте','клюют')
blow('pummel','pummels','колотит','колотите','колотят')
blow('lash','lashes','хлещет','хлещете','хлещут')
blows.whip,blows.whips=blows.lash,blows.lash
blow('stab','stabs','колет','колете','колют')
blow('stab at','stabs at','тычет','тычете','тычут')
blow('stick','sticks','втыкает','втыкаете','втыкают','stick')
blow('scratch','scratches','царапает','царапаете','царапают','cut')
blow('slice','slices','режет','режете','режут','cut')
blows.slash,blows.slashes=blows.slice,blows.slice
blow('hack','hacks','рубит','рубите','рубят','cut')
blow('drill','drills','сверлит','сверлите','сверлят','cut')
blow('saw','saws','пилит','пилите','пилят','cut')
blow('claw','claws','полосует','полосуете','полосуют','cut')
blows['впивается в']={'впивается в','впиваетесь в','впиваются в'}
blows['лупит']={'лупит','лупите','лупят'}
blows['ударяет']={'ударяет','ударяете','ударяют'}
blows['колотите']=blows.strike
local function blow_action(action)
    for pos,word in action:gmatch('() ([^ ]+)%f[ ]') do
        local who=action:sub(1,pos-1)
        local object=action:sub(pos+#word+2)
        local next_word,rest=object:match('^([^ ]+) (.+)$')
        local pair=next_word and word..' '..next_word
        if blows[pair] then word,object=pair,rest end
        local form=blows[word]
        if form then
            local claws=word=='claw' or word=='claws'
            if form==blows.claw and next_word=='когтями' then object,claws=rest,true end
            return who,form,object,claws
        end
    end
end
local strike_defense
local function strike(s,short,player)
    local action,rest=s:match('^(.-) in the (.+)$')
    if not action then action,rest=s:match('^(.-) by the (.+)$') end
    local native=not action
    if native then
        -- A completed Russian sentence has the instrument before the
        -- location. Do not treat it as part of the target on redisplay.
        if not G.gear_latin(player and s:sub(5) or s) then return end
        action,rest=s:match('^(.-) во? (.+)$')
    end
    if not action then return end
    local who,form,person,claws=blow_action(action)
    if not who or player and who~='You' then return end
    -- A surviving Latin name can also bring a finished report back.
    -- In our output the direction already precedes the verb. Reading
    -- "Вы сзади" as a person's name would change the verb to singular.
    if native and (who:find(' сзади$') or who:find(' сбоку$')) then return end
    local verb=voice(who,form[1],form[2],form[3])
    local style=form[4]
    -- A defended punch is an attempt. Do not feed the defender's
    -- response to the list of injuries or include it in a weapon name.
    local response
    if form==blows.strike or form==blows.punch then
        local aim,reply=rest:match('^(.-), but (.+)$')
        if aim and not aim:find(', ',1,true) then
            response=strike_defense(reply,short)
            if response then
                rest=aim
                verb=voice(who,'пытается','пытаетесь','пытаются')..' ударить'
            end
        end
    end
    local body,tool,back,last=hit_parts(rest,style=='bite' and who)
    if response then last=', но '..response end
    body=native_site(body)
    if not body then return end
    local first=foe(who,1,short)..(back~='' and ' '..G.trim(back) or '')
    local item,theirs=weapon(tool,who,person,short)
    local instrument=tool and ' '..item or style=='fist' and ' кулаком' or claws and ' когтями' or ''
    local dest=foe(person,4,short)
    local hacked=form==blows.hack and G.combat_limb(body)
    if style=='stick' then
        if not tool then return end
        return first..' '..verb..' '..foe(person,3,short)..location(body)..' '..item_label(tool,4,who,short)..last
    elseif hacked and (hacked==G.combat_limb('upper body') or hacked==G.combat_limb('lower body')) then
        return first..' '..voice(who,'наносит','наносите','наносят')..' '..foe(person,3,short)
            ..' рубящий удар'..instrument..location(body)..last
    elseif style=='cut' then
        return first..' '..verb..' '..foe(person,3,short)..' '..part(body,4)..instrument..last
    elseif style=='grab' or style=='bite' and not player then
        return first..instrument..' '..verb..' '..dest..' за '..part(body,4)..last
    elseif style=='kick' and tool then
        verb=voice(who,'бьёт','бьёте','бьют')
    end
    local place=(style=='bite' or style=='snatch') and ' за '..part(body,4) or location(body)
    return first..' '..verb..' '..dest..(theirs and place..instrument or instrument..place)..last
end
-- The dictionary translates the opening of a report. A T template may
-- supply a different opening and separator for the version with a wound.
-- Select the mechanic by source key, including on a fully localised HUD.
local details,force_head
do
local forces={bends='сгибает',twists='выкручивает',pulls='тянет'}
local force_heads={}
local function force_rule(kind,legacy)
    local stem='The force '..kind..' '
    local function register(lead,join)
        if not lead or lead=='' then return end
        local initial=lead:sub(1,1)
        local index=force_heads[initial] or {}
        force_heads[initial]=index
        local entry=index[lead] or {kind=kind}
        index[lead]=entry
        -- Never assign a shared translation to an arbitrary action.
        if entry.kind~=kind then entry.kind=false end
        if join then entry.join=join else entry.simple=true end
    end
    local key=stem..'the '
    for _,lead in ipairs(G.labels(key,{stem,'От удара '..legacy..' ','Сила удара '..forces[kind]..' '})) do
        register(lead)
    end
    local plain=G.quotes[key..'{Q}!']
    if plain then register(plain:match('^([^{}]+){Q[^{}]*}[!.]$')) end
    local wound=G.quotes[key..'{Q}, {W@wound*}!']
    if wound then register(wound:match('^([^{}]+){Q[^{}]*}([^{}]+){W}[!.]$')) end
end
force_rule('bends','сгибается')
force_rule('twists','скручивается')
force_rule('pulls','отрывается')
function force_head(s)
    local index=force_heads[s:sub(1,1)]
    if not index then return end
    local size,match=0,nil
    for lead,rule in pairs(index) do
        if #lead>size and #s>#lead and s:sub(1,#lead)==lead then size,match=#lead,rule end
    end
    if match and match.kind then return match,size end
end
function G.force_preview(s)
    return force_head(s)~=nil
end
local away_from=G.labels(' away from ',{' прочь от '})
local out_of=G.labels(' out of ',{' из '})
local pulled_from=G.labels(' from ')
local away_words=G.labels(' away',{' прочь',' в сторону'})
local function pull_origin(s,link)
    -- «из» also introduces a material, e.g. «меч из железа».
    if link~=' из ' then return true end
    local _,site=owned(s)
    return site=='раны' or site=='wound' or site=='grasp' or known_site(site) or known_fighter(s)
end
local function force_effect(kind,obj)
    local action=forces[kind]
    local place,why=split(obj)
    local origin,direction
    if kind=='pulls' then
        local what,where=G.split_label(place,away_from)
        if not what then what,where=G.split_label(place,out_of,pull_origin) end
        if not what then what,where=G.split_label(place,pulled_from,pull_origin) end
        origin=where
        place=what or place
        for _,away in ipairs(away_words) do
            if #place>#away and place:sub(-#away)==away then
                place,direction=place:sub(1,-#away-1),' в сторону'
                break
            end
        end
    end
    local owner,body=owned(place)
    local label=owner and owned_part(owner,body,4) or part(body,4)
    if origin then
        local other,site=owned(origin)
        local _,kind=G.gear_phrase(body,1)
        local gear=kind and not known_site(body)
        if gear and (site=='wound' or site=='раны') then
            action='вырывает'
            direction=' из '..(other and owned_part(other,'рана',2) or 'раны')
        elseif gear and (site=='grasp' or known_fighter(origin)) then
            local fighter=origin
            if site=='grasp' then fighter=possessors[other] or other end
            action='выбивает'
            direction=(fighter and ' у '..actor(fighter,2,true) or '')..' из рук'
        else
            if site=='тела' then site='тело' end
            local limb=known_site(site)
            action=gear and limb and 'выбивает' or 'оттягивает'
            local target=limb and (other and owned_part(other,site,2) or part(site,2)) or actor(origin,2,true)
            if gear and limb then
                -- A held weapon leaves the hand. Keep «кисть» for the injury itself.
                if (G.combat_limb(site) or ''):find('кисть$') then target=target:gsub('кисти','руки',1) end
                direction=' из '..target
            else direction=' от '..target end
        end
    end
    -- A bare pull records traction, not detachment or a dislocation.
    -- Keep explicit directions and disarming reports separate.
    if kind=='pulls' and not origin and not direction then
        local _,gear=G.gear_phrase(body,1)
        if not gear or known_site(body) then return 'Удар резко оттягивает '..label..tail(why) end
    end
    return 'Сила удара '..action..' '..label..(direction or '')..tail(why)
end
function details(s)
    local blocked=native_deflection(s)
    if blocked then return blocked end
    local rule,n=force_head(s)
    if rule then
        local obj=s:sub(n+1)
        if rule.join then
            local a,b=obj:find(rule.join,1,true)
            if a and a>1 and b<#obj then
                obj=obj:sub(1,a-1)..', '..obj:sub(b+1)
            elseif not rule.simple then return end
        end
        return force_effect(rule.kind,obj)
    end
    return strike(s)
end
end
local evasion={['отпрыгивает']='отпрыгивает',['уклоняется']='уклоняется',['отскакивает']='отскакивает',
    dodges='уклоняется',['jumps away']='отпрыгивает',['jumps aside']='отпрыгивает в сторону',
    ['scrambles away']='отскакивает',['moves away']='отходит в сторону'}
local evade_many={dodge='уклоняются',['dodge away']='уклоняются',['jump away']='отпрыгивают',['jump aside']='отпрыгивают в сторону',
    ['slip away']='ускользают',
    ['leap away']='отскакивают в сторону',
    ['scramble away']='отскакивают',['move away']='отходят в сторону',['roll away']='откатываются в сторону'}
local evade_self={dodge='уклоняетесь',['dodge away']='уклоняетесь',['jump away']='отпрыгиваете',['jump aside']='отпрыгиваете в сторону',
    ['slip away']='ускользаете',
    ['leap away']='отскакиваете в сторону',
    ['scramble away']='отскакиваете',['move away']='отходите в сторону',['roll away']='откатываетесь в сторону',
    ['отпрыгиваете']='отпрыгиваете',['уклоняетесь']='уклоняетесь',['отскакиваете']='отскакиваете'}
-- DF uses the singular verb even for a unit whose Russian name is
-- plural. Keep all forms together and reject trailing verbs of prose.
for form,one in pairs(evasions) do
    local base=form:gsub('^(%a+)s','%1')
    evade_many[form],evade_self[form]=evade_many[base],evade_self[base]
    fighter_event({form,base},one,evade_self[base],evade_many[base])
end
-- Executable fragments 13234-13241 localize the movement and direction
-- independently. Interpret them only in the evasion slot of a fight.
local step_forms={
    ['прыгаете']='jump',['прыгает']='jumps',['прыгают']='jump',
    ['перекатываетесь']='roll',['перекатывается']='rolls',['перекатываются']='roll',
    ['карабкаетесь']='scramble',['карабкается']='scrambles',['карабкаются']='scramble',
}
local function evasion_key(move)
    if move=='dodge out of the way' then return 'dodge' end
    if move=='dodges out of the way' then return 'dodges' end
    local step,side=move:match('^([^ ]+) (.+)$')
    if not step then return move end
    if side=='прочь' then side='away' end
    if side=='в сторону' then side='aside' end
    return (step_forms[step] or step)..' '..side
end
for verb,step in pairs(step_forms) do
    for direction,side in pairs({['прочь']='away',['в сторону']='aside'}) do
        local entry=events[step..' '..side]
        if entry then
            events[verb..' '..direction]=entry
            events[step..' '..direction]=entry
            events[verb..' '..side]=entry
        end
    end
end
-- Build the preview index after the last event has been registered,
-- including evasions and "convulse and retch".
for form in pairs(events) do
    if not form:find('[a-zA-Z]') and form~='в огне' then
        -- Several inflected verbs can end in the same word («кровью»).
        local last=form:match('[^ ]+$')
        local forms=native_endings[last] or {}
        forms[#forms+1]=' '..form
        native_endings[last]=forms
    end
end
-- A report can mention three different people: the one acting, the one
-- holding, and the one whose limb is held. Only the last two own a limb.
local grip_kind={
    grip={'захват','захвата'},['joint lock']={'болевой захват','болевого захвата'},
    ['choke hold']={'удушающий захват','удушающего захвата'},
}
local grip_change={
    lose='lose',loses='lose',['теряет']='lose',['теряете']='lose',
    release='release',releases='release',['отпускаете']='release',['отпускает']='release',
    adjust='adjust',adjusts='adjust',['меняете']='adjust',['меняет']='adjust',
    loosen='loosen',loosens='loosen',['ослабляете']='loosen',['ослабляет']='loosen',
    ['break']='break',breaks='break',['разрывает']='break',['разрываете']='break',
    ['struggle against']='try',['struggles against']='try',
    ['struggle in vain against']='vain',['struggles in vain against']='vain',
    ['struggles безуспешно пытаясь вырваться']='vain',['struggle безуспешно пытаясь вырваться']='vain',
}
local function grip_owner(grip,owner,short)
    if possessors[owner] then return G.possessive(owner,1,2)..' '..grip[2] end
    return grip[2]..' '..foe(owner,2,short)
end
-- Losing a grip on a person is different from dropping an item. When
-- a hand is given, keep it attached to the holder, not the held limb.
local function lose_grip(who,body,hand,short)
    if not body then return foe(who,1,short)..' '..voice(who,'теряет','теряете','теряют')..' хватку' end
    local owner,site=owned(body)
    local tool=hand and ' '..weapon(hand,who,nil,short) or ''
    local goal
    if owner and known_site(site) then
        goal=foe(possessors[owner] or owner,4,short)..tool..' за '..part(site,4)
    elseif known_fighter(body) then
        goal=foe(body,4,short)..tool
    elseif G.gear_phrase(site,4) and not hand then
        return foe(who,1,short)..' '..voice(who,'выпускает','выпускаете','выпускают')
            ..' из рук '..item_label(body,4,who,short)
    end
    if goal then return foe(who,3,short)..' не удаётся удержать '..goal end
end
local function release_target(who,rest,short,grip,item)
    if not rest then return end
    local owner,site=owned(rest)
    if owner and known_site(site) then
        if grip then
            return foe(who,1,short)..' '..voice(who,'снимает','снимаете','снимают')..' захват '
                ..G.combat_with(owned_part(owner,site,2,short))
        end
        return foe(who,1,short)..' '..voice(who,'отпускает','отпускаете','отпускают')
            ..' '..owned_part(owner,site,4,short)
    end
    if item and not G.personal(site,1) and G.gear_phrase(site,4) then
        return foe(who,1,short)..' '..voice(who,'выпускает','выпускаете','выпускают')
            ..' из рук '..item_label(rest,4,who,short)
    end
end
local function let_go(s,short)
    local who,rest=s:match('^(.-) lets? go of (.+)$')
    local item=who~=nil
    if not who then who,rest=s:match('^(.-) releases? (.+)$') end
    local losing=not who
    if not who then who,rest=s:match('^(.-) loses? (.+)$') end
    if not who then return end
    local head,object=rest:match('^(.-) on (.+)$')
    local by,term=owned(head or rest)
    if term=='grip' then
        if by and not implicit_owner(who,by) then return end
        if losing then return lose_grip(who,object,nil,short) end
        rest=object
    elseif losing or head or rest:find(' from ',1,true) then return end
    return release_target(who,rest,short,object,item)
end
-- A short grip report names the holder or the limb used to hold.
-- There is no affected limb or third participant to infer here.
local holder_pronoun={['вы']='your',['он']='his',['она']='her',['оно']='its',['они']='their'}
local function named_hold(who,mode,holder,kind,action,short)
    if mode=='lose' or mode=='release' or mode=='adjust' or mode=='loosen' then return end
    local by,arm=owned(holder)
    if by then
        if not known_site(arm) then return end
        holder=possessors[by] or by
    end
    if same(who,holder) or not status_fighter(who) or not status_fighter(holder) then return end
    local owner=holder_pronoun[G.personal(holder,1)]
    local prefix=move_start(who,mode,short)
    if kind=='grip' and not by and not owner and action:find(' unable to break$') then
        local label=foe(holder,1,short)
        if G.personal(who,1)=='вы' then
            -- The established two-sentence player report ends in a period.
            return 'Вам не удаётся вырваться. Вас '..voice(holder,'держит','держите','держат')..' '..label,'.'
        end
        return prefix..'вырваться. Захват '..voice(holder,'удерживает','удерживаете','удерживают')..' '..label
    end
    local verb=mode=='break' and voice(who,'вырывается','вырываетесь','вырываются') or 'вырваться'
    return prefix..verb..' из '..grip_owner(grip_kind[kind],owner or holder,short)
        ..(by and ' ('..part(arm)..')' or '')
end
local function holding(s,short)
    local released=let_go(s,short)
    if released then return released end
    if not (s:find(' grip',1,true) or s:find(' joint lock',1,true) or s:find(' choke hold',1,true)
        or s:find(' хватк',1,true) or s:find(' захват ',1,true)) then return end
    local action,kind,limbs=s:match('^(.-) the ([a-z ]+) of (.+)$')
    if not action then action,kind=s:match('^(.-) the ([a-z ]+)$') end
    if not action then
        action,limbs=s:match('^(.-) из хватки (.+)$')
        if not action then action,limbs=s:match('^(.-) хватку (.+)$') end
        kind='grip'
    end
    if not action then action,limbs=s:match('^(.-) болевой захват (.+)$') kind='joint lock' end
    if not action then action,limbs=s:match('^(.-) удушающий захват (.+)$') kind='choke hold' end
    local grip=grip_kind[kind]
    if not action or not grip then return end
    local who,mode
    for pos in action:gmatch('() ') do
        mode=grip_change[action:sub(pos+1)]
        if mode then who=action:sub(1,pos-1) break end
    end
    if not who then return end
    if mode=='break' then
        local person,how=effort(who)
        who,mode=person,how or mode
    end
    local subject=move_start(who,mode,short)
    if not limbs then
        if mode=='break' then return subject..voice(who,'вырывается','вырываетесь','вырываются')..' из '..grip[2] end
        if mode=='try' or mode=='vain' or mode=='cannot' or mode=='fail' then
            if G.personal(who,1)=='вы' and action:find(' are unable to break$') then
                return 'Вам не удаётся вырваться из '..grip[2]
            end
            return subject..'вырваться из '..grip[2]
        end
        return
    end
    local hand,body=limbs:match('^(.-) on (.+)$')
    if not hand then hand,body=limbs:match('^(.-) from (.+)$') end
    if not hand then return named_hold(who,mode,limbs,kind,action,short) end
    local owner,arm=owned(hand)
    local target,site=owned(body)
    if not owner or not target then return end
    if mode=='lose' then return lose_grip(who,body,hand,short) end
    if mode=='release' or mode=='adjust' or mode=='loosen' then
        local tool=weapon(hand,who,nil,short)
        local held=owned_part(target,site,2,short)
        if mode=='release' then
            if kind=='grip' and not possessors[target] and not G.personal(who,1) and same(who,owner) then
                return subject..'отпускает '..owned_part(target,site,4,short)..' (захват '..tool..')'
            end
            return subject..voice(who,'снимает','снимаете','снимают')..' '..grip[1]..' '..tool..' '..G.combat_with(held)
        end
        local move=mode=='adjust' and voice(who,'меняет','меняете','меняют')
            or voice(who,'ослабляет','ослабляете','ослабляют')
        return subject..move..' '..grip[1]..' '..held..' '..tool
    end
    local captive=implicit_owner(who,target)
    if mode=='break' then
        local label=grip_owner(grip,owner,short)
        local held=captive and part(site,4) or owned_part(target,site,4,short)
        local verb=not possessors[owner] and not G.personal(who,1) and 'освобождает'
            or voice(who,'высвобождает','высвобождаете','высвобождают')
        return subject..verb..' '
            ..held..' из '..label..' ('..part(arm)..')'
    end
    local holder=possessors[owner] or owner
    local victim=captive and who or possessors[target] or target
    local detail=G.cap(foe(holder,1,short))..' '..weapon(arm)..' '..voice(holder,'держит','держите','держат')
    local person=foe(victim,4,short)
    local attempt=captive and 'вырваться' or 'освободить '..person
    if not captive or kind~='grip' then attempt=attempt..' из '..grip[2] end
    return subject..attempt..'. '..detail..' '..person..' за '..part(site,4)
end
-- The subject can be the injured person, a limb or several wounds.
-- With a location choose the verb by the number of the body part.
local blood={}
local function blood_state(person,one,many,forms)
    local state={person,one,many}
    for _,v in ipairs(forms) do blood[v]=state end
end
blood_state('кровотечение','кровоточит %s','кровоточат %s',{'is bleeding','are bleeding'})
blood_state('сильное кровотечение','сильно кровоточит %s','сильно кровоточат %s',
    {'is bleeding heavily','are bleeding heavily','is bleeding badly','are bleeding badly'})
blood_state('начинается кровотечение','начинает кровоточить %s','начинают кровоточить %s',
    {'starts bleeding','start bleeding','begins bleeding','begin bleeding','begins to bleed','begin to bleed',
        'starts to bleed','start to bleed'})
blood_state('началось кровотечение','теперь кровоточит %s','теперь кровоточат %s',
    {'has started bleeding','have started bleeding','has begun to bleed','have begun to bleed',
        'has started to bleed','have started to bleed','has begun bleeding','have begun bleeding'})
blood_state('кровотечение ослабевает','%s кровоточит слабее','%s кровоточат слабее',
    {'has less bleeding','have less bleeding','has уже меньше истекает кровью','have уже меньше истекает кровью'})
blood_state('прекращается кровотечение','%s перестаёт кровоточить','%s перестают кровоточить',
    {'stops bleeding','stop bleeding'})
blood_state('прекратилось кровотечение','%s больше не кровоточит','%s больше не кровоточат',
    {'is no longer bleeding','are no longer bleeding','has stopped bleeding','have stopped bleeding'})
local blood_result={['bleeding has stopped']='прекратилось кровотечение',['bleeding stops']='прекращается кровотечение'}
-- Prefer the first possessive in "the goblin's hand's thumb". The
-- second one describes a location, not a second injured creature.
local function wound_owner(s)
    local prefix,body=s:match('^([^ ]+) (.+)$')
    if prefix then
        local key=prefix:lower()
        local owner=possessors[key] and key or arm_owner[G.uncap(prefix)]
        if owner then return owner,body end
    end
    local holder,site=s:match("^(.-)'s (.+)$")
    if holder and not G.combat_limb((holder:gsub('^[Tt]he ',''))) then return holder,site end
    return nil,s
end
local function injured(who)
    if not who then return end
    local raw=possessors[who] or who
    local name,title=raw:match('^(.-), (.+)$')
    if known_fighter(raw) or personal_name(raw) or name and personal_name(name) and rank(title,1) then
        return actor(raw,2,true)
    end
end
local paired_sites={
    ['both hands']='обе кисти',['both wrists']='оба запястья',['both arms']='обе руки',
    ['both feet']='обе ступни',['both legs']='обе ноги',['both eyes']='оба глаза',
}
-- Use these aliases only inside a wound or a recovery message. In a
-- different slot "chest" is a container and "spine" can be a weapon.
local tissue_aliases={
    rib='ребро',ribs='рёбра',spine='позвоночник',['spinal cord']='спинной мозг',
    vein='вена',veins='вены',arteries='артерии',['major arteries']='крупные артерии',
    muscles='мышцы',bones='кости',ligaments='связки',tendons='сухожилия',
    ['nerve tissue']='нервная ткань',toes='пальцы ног',wound='рана',wounds='раны',
}
for _,key in ipairs({'muscle','fat','skin','bone','cartilage','tendon','ligament','artery',
    'major artery','nerve','nerves','nervous tissue','motor nerve','sensory nerve','жир'}) do
    tissue_aliases[key]=normalized[key]
end
local wound_gender={['ребро']=3,['вена']=2}
for _,key in ipairs({'ribs','veins','arteries','major arteries','muscles','bones','ligaments','tendons','nerves','toes','wounds'}) do
    wound_gender[tissue_aliases[key]]=4
end
for _,label in pairs(tissue_aliases) do
    wound_gender[label]=wound_gender[label] or tissue_gender[label] or G.gender[label] or 1
end
local function wound_site(raw,c)
    local key=G.uncap((raw:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')))
    local tissue=tissue_aliases[key] or wound_gender[key] and key
    if tissue then
        local g=wound_gender[tissue]
        return inflect(tissue,c),g==4,g,true
    end
    if paired_sites[key] and not c then return paired_sites[key],true,4 end
    local parent,digit=key:match("^(.-)'s (.+)$")
    if not parent then digit,parent=key:match('^(.-), (.+)$') end
    if parent then
        local label,g=G.combat_limb(digit)
        local site=G.combat_limb(parent)
        if label and site and (label:find('пал') or site:find('голова$')) then
            return part(digit..', '..parent,c),g==4,g
        end
        return
    end
    local label,g=G.combat_limb(strike_part(key),c)
    if not label and normalized[key] then label,g=G.combat_limb(normalized[key],c) end
    if label then return label,g==4,g end
end
-- A finger can be followed by its hand. Only the last comma starts
-- the tissue name. Already painted rows have a dash instead.
function G.combat_wound_heading(s)
    local site,material=s:match('^(.+) — (.+)$')
    if not site then site,material=s:match('^(.+), (.+)$') end
    if not site then return end
    return wound_site(site),tissue_aliases[G.uncap(material)] or material,material
end
local tissues={
    broken='перелом',['сломан']='перелом',['сломано']='перелом',['сломаны']='перелом',
    ['ушиблен']='ушиб',['ушиблено']='ушиб',['ушиблены']='ушиб',['разорваны']='разрыв',
    ['ушиблена']='ушиб',['разорвана']='разрыв',['разорвано']='разрыв',['разорван']='разрыв',
    ['надорвана']='надрыв',['сломана']='перелом',['перебита']='разрыв',
    ['bruised']='ушиб',['torn']='разрыв',['severed']='рассечение',['fractured']='трещина',
    ['opened by the attack']='разрыв',['раздроблена']='раздробление',
    strained='растяжение',sprained='растяжение',['растянуто']='растяжение',['растянута']='растяжение',
    ['отсечены']='рассечение',['рассечено ударом']='разрыв',
}
local function injury_name(name)
    local owner,body=wound_owner(name)
    local label,many,g,tissue=wound_site(body,2)
    if not label then return end
    if possessors[owner] then label=G.possessive(owner,g or 1,2)..' '..label
    elseif owner then
        local source=injured(owner)
        if not source then return end
        label=label..' '..source
    end
    return label,many,tissue
end
local function injury_detail(name)
    local body,where=name:match('^(.-) in (.+)$')
    if not body then body,where=name:match('^(.-) в (.+)$') end
    body=body or name
    local key=G.uncap(body)
    local label,many,tissue=injury_name(body)
    if key=='many nerves' or key=='множество нервов' then label,tissue='множества нервов',true end
    if not label then return end
    if where then
        local place=injury_name(where)
        if not place then return end
        label=label..' в области '..place
    end
    return label,many,tissue
end
local function injury_group(name,what)
    local label,many,tissue=injury_detail(name)
    if not label then
        name=name:gsub(',? и ',' and '):gsub(', and ',' and ')
        if not name:find(' and ',1,true) then return end
        local group={}
        for _,raw in ipairs(G.words(name,' and ')) do
            local item,_,soft=injury_detail(raw)
            if not item then return end
            group[#group+1]=item
            tissue=tissue or soft
        end
        if #group<2 then return end
        label,many=G.list(group),true
    end
    if what=='рассечение' and not tissue then what='отсечение'
    elseif many and what=='перелом' then what='переломы'
    elseif many and what=='трещина' then what='трещины' end
    return what..' '..label
end
-- When only the participle is translated "has"/"have" survives without
-- "been". In the artery message the entire predicate can be replaced.
local injury_markers={[' has been ']='',[' have been ']='',[' имеет been ']=''}
for _,term in ipairs(native_injuries) do
    for _,prefix in ipairs({' ',' has ',' have ',' имеет '}) do
        injury_markers[prefix..term]=term
    end
end
local function diagnosis(s)
    local cut,rest
    for marker,prefix in pairs(injury_markers) do
        local first,last=s:find(marker,1,true)
        if first and (not cut or first<cut) then cut,rest=first,prefix..s:sub(last+1) end
    end
    if not cut then return end
    -- Consume a known diagnosis before looking for a separator. Commas
    -- and conjunctions inside the next limb or personal name stay intact.
    local term=rest:match('^opened by the attack') or rest:match('^рассечено ударом') or rest:match('^[^, ]+')
    local what=tissues[term]
    if not what then return end
    local next_one=rest:sub(#term+1)
    if next_one=='' then return s:sub(1,cut-1),what end
    local after=next_one:match('^, (.+)$')
    if after then after=after:gsub('^and ',''):gsub('^и ','')
    else after=next_one:match('^ and (.+)$') or next_one:match('^ и (.+)$') end
    if after and after~='' then return s:sub(1,cut-1),what,after end
end
local function hurt(s)
    local lost,where=s:match('^(.-) is ripped away and remains in (.+)$')
    if not lost then lost,where=s:match('^(.-) отрывается и остаётся в (.+)$') end
    if lost then
        local owner,site=owned(lost)
        local holder,slot=owned(where)
        if not holder or not known_site(site) then return end
        local place
        if slot=='mouth' or slot=='рот' then place=' во рту'
        elseif slot=='grip' or slot=='хватку' or slot=='хватке' then place=' в руках'
        else return end
        local label=owner and owned_part(owner,site,1) or part(site)
        return label..' отрывается и остаётся у '..foe(possessors[holder] or holder,2,false,true)..place
    end
    if not s:find(' been ',1,true) and not native_injury(s) then return end
    local lines={}
    while s do
        local name,what,next_one=diagnosis(s)
        if not name then return end
        local result=injury_group(name,what)
        if not result then return end
        lines[#lines+1]=result
        s=next_one
    end
    return G.list(lines)
end
local function wound_sites(s,who)
    local sites,plural={},false
    local pronoun
    -- In a list the pronoun may repeat. Never silently assign a
    -- second creature's injury to the first creature.
    local function add(raw)
        local holder,site=wound_owner(raw)
        if holder and (not who or not implicit_owner(who,holder)) then return end
        if possessors[holder] then
            if pronoun and pronoun~=holder then return end
            pronoun=holder
        end
        local name,many=wound_site(site)
        if not name then return end
        sites[#sites+1]=name
        plural=plural or many
        return true
    end
    for _,group in ipairs(G.words(s:gsub(',? и ',' and '):gsub(', and ',' and '),' and ')) do
        if not add(group) then
            if not group:find(', ',1,true) then return end
            for _,word in ipairs(G.words(group,', ')) do if not add(word) then return end end
        end
    end
    return G.list(sites),plural or #sites>1
end
-- The restored limb can be listed separately, followed by "and more",
-- or represented by a count. Keep the owner outside the list.
local function regrowth(s)
    if not s:find(' regrow',1,true) and not s:find(' отраст',1,true) and not s:find('ткань вырастает',1,true) then return end
    local owner,body=wound_owner(s)
    local name=injured(owner)
    if owner and not name then return end
    local start=name and 'У '..name..' ' or ''
    local raw=G.uncap((body:gsub('^[Tt]he ','')))
    local function restored(result) return start..'восстанавливаются '..result end
    local function grows(label,many)
        return start..(many and 'заново отрастают ' or 'заново отрастает ')..label
    end
    local organs='репродуктивные органы'
    if raw=='tissues regrow' or raw=='ткань вырастает' then return restored('ткани') end
    if raw=='geldables regrow' or raw=='причандалы отрастают' then return restored(organs) end
    if raw=='body parts regrow' or raw=='части тела отрастают заново' then
        return grows('утраченные части тела',true)
    end
    local count=raw:match('^(%d+) body parts regrow$') or raw:match('^(%d+) части тела отрастают заново$')
    if count then
        local n=tonumber(count)
        local last,teen=n%10,n%100>=11 and n%100<=14
        local one=not teen and last==1
        local unit=one and 'часть' or not teen and last>=2 and last<=4 and 'части' or 'частей'
        return grows(count..' '..unit..' тела',not one)
    end
    local site=raw:match('^(.+) tissues regrow$') or raw:match('^(.+) ткань вырастает$')
    if site then
        site=site:gsub("'s$",'')
        local label=wound_site(site,2)
        if label then return restored('ткани '..label) end
        return
    end
    local limb=raw:match('^(.+) and more regrow$') or raw:match('^(.+) и другие части тела отрастают заново$')
    local extra=limb and ' и другие части тела'
    if not limb then
        limb=raw:match('^(.+) and geldables regrow$') or raw:match('^(.+) и утраченные органы отрастают заново$')
        if limb=='tissues' or limb=='ткани' then return restored('ткани и '..organs) end
        if limb then extra=' и '..organs end
    end
    limb=limb or raw:match('^(.+) regrows?$') or raw:match('^(.+) отрастает заново$')
    if not limb then return end
    local label,many=wound_sites(limb,possessors[owner] or owner)
    if label then return grows(label..(extra or ''),many or extra) end
end
local function bleeding(s)
    if not s:find(' bleed',1,true) and not s:find(' истекает кровью',1,true) then return end
    local owner,result=wound_owner(s)
    if owner and blood_result[result] then
        local holder=injured(owner)
        if holder then return 'У '..holder..' '..blood_result[result] end
        return
    end
    local head,from=s:match('^(.- bleed.-) from (.+)$')
    head=head or s
    for pos in head:gmatch('() ') do
        local state=blood[head:sub(pos+1)]
        if state then
            local subject=head:sub(1,pos-1)
            local who,body=wound_owner(subject)
            if from then
                if who then return end
                who,body=subject,from
            end
            local label,plural=wound_sites(body,possessors[who] or who)
            if not who and not label then who=subject end
            local holder=injured(who)
            if who and not holder then return end
            local start=holder and 'У '..holder..' ' or ''
            if label then return start..state[plural and 3 or 2]:format(label) end
            if not from and who==subject then return start..state[1] end
            return
        end
    end
end
-- When no holding hand is named, the game can give the owner directly:
-- "break his grip", "break free of his grip", or just "break free".
local function escape(s,short,reply)
    if reply then
        local captive=s:match('^(.-) struggles? in vain$')
        if captive then return move_start(captive,'vain',short)..'вырваться' end
        -- A translated answer may still follow an English "but".
        local who=s:match('^(.+) вырывается$') or s:match('^(.+) вырываетесь$') or s:match('^(.+) вырываются$')
        if who and known_fighter(who) then
            return move_start(who,nil,short)..voice(who,'вырывается','вырываетесь','вырываются')
        end
        local subject=s:match('^(.+) вырваться$')
        if subject then
            local name,mode=effort(subject)
            local vain=name:match('^(.+) безуспешно$')
            if mode and known_fighter(vain or name) then
                return move_start(vain or name,vain and 'vain' or mode,short)..'вырваться'
            end
        end
    end
    if not s:find(' break',1,true) and not s:find(' broken free',1,true) then return end
    local head,held=s:match('^(.- free) from (.+)$')
    if not head then head,held=s:match('^(.- free) of (.+)$') end
    head=head or s
    local freed=head:match('^(.+) have broken free$') or head:match('^(.+) has broken free$')
    local subject=freed or head:match('^(.+) breaks? free$')
    local body
    if not subject then
        subject,held=s:match('^(.-) breaks? (.+)$')
        if not subject or not (held:find(' grip',1,true) or held:find(' lock',1,true)
            or held:find(' choke hold',1,true)) then return end
        local grasp,site=held:match('^(.-) on (.+)$')
        if grasp then held,body=grasp,site end
    end
    local tail=''
    if held then
        local holder,kind=owned(held)
        if not holder or not grip_kind[kind] then return end
        tail=' из '..grip_owner(grip_kind[kind],holder,short)
    end
    if freed then return foe(freed,3,short)..' удалось вырваться'..tail end
    local who,mode=effort(subject)
    local prefix=move_start(who,mode,short)
    if body then
        local target,site=owned(body)
        if not target or not known_site(site) then return end
        local limb=implicit_owner(who,target) and part(site,4) or owned_part(target,site,4,short)
        local move=mode and 'высвободить' or voice(who,'высвобождает','высвобождаете','высвобождают')
        return prefix..move..' '..limb..tail
    end
    return prefix..(mode and 'вырваться' or voice(who,'вырывается','вырываетесь','вырываются'))..tail
end
local function avoid_grab(s,short)
    for pos in s:gmatch('() ') do
        local who,move=s:sub(1,pos-1),evasion_key(s:sub(pos+1))
        local verb=voice(who,evasion[move] or evasions[move],evade_self[move],evade_many[move])
        if verb then return foe(who,1,short)..' '..verb end
    end
end
local function grab(s,short)
    if G.encounters.terrain_grip and (s:find('^You grab ') or s:find('^You fail to grab ')) then
        local support=G.encounters.terrain_grip(s)
        if support then return support end
    end
    local subject,held=s:match('^(.-) grabs? (.+)$')
    if not subject then subject,held=s:match('^(.-) хватает (.+)$') end
    if not subject then subject,held=s:match('^(.-) хватаете (.+)$') end
    if not subject or held:find(' на землю за ',1,true) or subject:find(', пока ',1,true) then return end
    local who,mode=effort(subject)
    -- On a second pass the instrument may precede the Russian verb.
    -- It is not part of the name of the player.
    if who:find('^You ') or who:find('^Вы ') then return end
    local grip,response=held:match('^(.-),? but (.+)$')
    if not grip and held:find('[A-Za-z]') then grip,response=held:match('^(.-),? но (.+)$') end
    local result
    if response then
        result=escape(response,short,true) or holding(response,short)
        if not result then
            result=avoid_grab(response,short)
            if not result then return end
            mode=mode or 'try'
        end
        result=result:gsub('^Вам ','вам ')
    end
    local what=grip or held
    local first,pulled=what:match('^(.-) and pulls? (.+) to the ground$')
    if first then what=first end
    local target,rest=what:match('^(.+) by the (.+)$')
    if not target then target,rest=what:match('^(.+) around the (.+)$') end
    local native=not target and (what:find('[A-Za-z]') or what:find(' с ',1,true))
    if native then
        target,rest=what:match('^(.+) у (.+)$')
        if not target then target,rest=what:match('^(.+) за (.+)$') end
    end
    local site,arm,back,extra=strike_site(rest or what)
    if target and native then
        site=native_site(site)
        if not site then return end
    end
    local tool=arm and weapon(arm,who,nil,short)..' ' or ''
    local start=move_start(who,mode,short)..back
    local ending=tail(extra)..(result and ', но '..result or '')
    if pulled then
        local verb=mode and 'повалить' or voice(who,'валит','валите','валят')
        ending=ending..' и '..verb..' '..foe(pulled,4,short)..' на землю'
    end
    local move=mode and 'схватить' or voice(who,'хватает','хватаете','хватают')
    local lead=start..tool..move..' '
    if not target then
        local owner,label=owned(site)
        if not owner then
            local item=known_fighter(site) and foe(site,4,short) or G.gear_phrase(site,4)
            if item then return lead..item..ending end
            return
        end
        if not known_site(label) and G.gear_phrase(label,4) then
            return lead..owned_part(owner,label,4,short)..ending
        end
        target,site=possessors[owner] or owner,label
    elseif not mode and G.personal(who,1)=='вы' then
        return start..move..' '..foe(target,4,short)..' '..tool..'за '..part(site,4)..ending
    end
    return lead..foe(target,4,short)..' за '..part(site,4)..ending
end
local wrestling={
    wrestle='wrestle',wrestles='wrestle',['break']='break',breaks='break',
    push='push',pushes='push',['толкает']='push',['толкаете']='push',
    take='down',takes='down',['хватает']='down',['хватаете']='down',
    throw='throw',throws='throw',['бросает']='throw',['бросаете']='throw',
    shake='shake',shakes='shake',['трясёт']='shake',['трясёте']='shake',
    catch='catch',catches='catch',['ловит']='catch',['ловите']='catch',
    lock='lock',locks='lock',bend='bend',bends='bend',['сгибает']='bend',['сгибаете']='bend',
    ['проводит']='joint',['проводите']='joint',
    gouge='gouge',gouges='gouge',['выдавливает']='gouge',['выдавливаете']='gouge',
    pinch='pinch',pinches='pinch',['щиплет']='pinch',['щиплете']='pinch',
    place='choke',places='choke',['накладывает']='choke',['накладываете']='choke',
    strangle='strangle',strangles='strangle',['душитеs']='strangle',['душит']='strangle',['душите']='strangle',
}
local wrestling_verbs={
    wrestle={'борется','боретесь','борются','вступить в борьбу'},
    ['break']={'ломает','ломаете','ломают','сломать'},
    push={'толкает','толкаете','толкают','толкнуть'},
    away={'отталкивает','отталкиваете','отталкивают','оттолкнуть'},
    topple={'сбивает','сбиваете','сбивают','сбить'},
    down={'валит','валите','валят','повалить'},
    throw={'бросает','бросаете','бросают','бросить'},
    shake={'трясёт','трясёте','трясут','встряхнуть'},
    catch={'перехватывает','перехватываете','перехватывают','перехватить'},
    choke={'берёт','берёте','берут','взять'},
    pinch={'щиплет','щиплете','щиплют','ущипнуть'},
    lock={'заламывает','заламываете','заламывают','заломить'},
    bend={'выворачивает','выворачиваете','выворачивают','вывернуть'},
    gouge={'выдавливает','выдавливаете','выдавливают','выдавить'},
    strangle={'сдавливает','сдавливаете','сдавливают','сдавить'},
}
local function wrestling_verb(who,move,mode)
    local v=wrestling_verbs[move]
    return mode and v[4] or voice(who,v[1],v[2],v[3])
end
-- "push" is also an interaction with doors, levers and other objects.
-- Restrict the combat form to a person or a held item pushed aside.
local function push(who,mode,rest,short)
    local raw,tool,back,extra=strike_site(rest)
    local away=raw:match('^(.-) away$') or raw:match('^(.-) прочь$')
    local down=raw:match('^(.-) down$') or raw:match('^(.-) to the ground$')
    local target=away or down or raw
    local goal
    if known_fighter(target) then goal=foe(target,4,short)
    elseif away then
        local owner,item=owned(target)
        if owner and G.gear_phrase(item,4) then goal=owned_part(owner,item,4,short) end
    end
    if not goal then return end
    local start=move_start(who,mode,short)..back
    local how=tool and weapon(tool,who,target,short)
    if down then
        return start..(how or 'толчком')..' '..wrestling_verb(who,'topple',mode)
            ..' '..goal..' с ног'..tail(extra)
    end
    local verb=wrestling_verb(who,away and 'away' or 'push',mode)
    return start..verb..' '..goal..(how and ' '..how or '')..tail(extra)
end
local function grapple(s,short)
    local who,move,rest
    for pos,verb in s:gmatch('() ([^ ]+)%f[ ]') do
        if wrestling[verb] then
            who,move,rest=s:sub(1,pos-1),wrestling[verb],s:sub(pos+#verb+2)
            break
        end
    end
    if not who then return end
    local mode
    who,mode=effort(who)
    -- Never turn an unrecognized grip into a broken limb or weapon.
    if move=='break' and grip_kind[rest:match('^the ([a-z ]+) of ')] then return end
    if move=='push' then return push(who,mode,rest,short) end
    if move=='wrestle' then
        local target=rest:gsub('^with ','')
        if not known_fighter(target) then return end
        return move_start(who,mode,short)..wrestling_verb(who,move,mode)..' '..G.combat_with(foe(target,5,short,true))
    end
    if move=='down' or move=='throw' or move=='shake' then
        local person=move=='down' and rest:match('^(.-) down$') or move=='throw' and rest:match('^(.-) to the ground$')
        if person and known_fighter(person) then
            return move_start(who,mode,short)..wrestling_verb(who,move,mode)..' '..foe(person,4,short)..' на землю'
        end
        local target,hold
        if move=='down' then
            target,hold=rest:match('^(.+) down by the (.+)$')
            if not target then target,hold=rest:match('^(.+) на землю за (.+)$') end
        elseif move=='shake' then
            target,hold=rest:match('^(.+) around by the (.+)$')
            if not target then target,hold=rest:match('^(.+) из стороны в сторону за (.+)$') end
        else
            target,hold=rest:match('^(.+) by the (.+)$')
        end
        if not target then return end
        local site,tool,back,extra=strike_site(hold)
        local how=tool and ' '..weapon(tool,who,nil,short) or ''
        local verb=wrestling_verb(who,move,mode)
        if move=='shake' and not mode and extra~='' then
            -- Omit only the repeated owner of the injured tissue. The
            -- wound can also be on a different limb from the grip.
            local lead,owner,tissue=extra:match("^(, .- the )([^,]+)'s (.+)$")
            if owner and known_site(owner) and part(owner,1)==part(site,1) then
                return move_start(who,mode,short)..back..voice(who,'хватает','хватаете','хватают')
                    ..' '..foe(target,4,short)..how..' за '..part(site,4)..' и '..verb..tail(lead..tissue)
            end
        end
        return move_start(who,mode,short)..back..verb..' '..foe(target,4,short)..(move=='down' and ' на землю' or '')
            ..', схватив'..how..' за '..part(site,4)..tail(extra)
    end
    if move=='choke' then
        rest=rest:match('^a choke ?hold on (.+)$') or rest:match('^удушающий захват на (.+)$')
        if not rest then return end
    elseif move=='joint' then
        move,rest='lock',rest:match('^болевой приём (.+)$')
        if not rest then return end
    end
    local body,tool,back,extra=strike_site(rest)
    local owner,site=owned(body)
    if move=='gouge' and not owner then owner,site=body:match('^(.-) in the (.+)$') end
    if not owner then return end
    -- "Lock his door" and "lock their chest" are inventory actions.
    -- A joint lock requires a known body part, even with a possessor.
    if move=='lock' and not known_site(site) then return end
    local target=possessors[owner] or owner
    local start=move_start(who,mode,short)..back
    local arm=tool and weapon(tool,who,nil,short)..' ' or ''
    local joint=extra:match('^ and the (.+) collapses$')
    local last=joint and '. '..G.cap(part(joint))..' не выдерживает' or tail(extra)
    local verb=wrestling_verb(who,move,mode)
    if move=='break' and not known_site(site) and not G.gear_phrase(site,4) then return end
    if move=='catch' or move=='break' and not known_site(site) then
        return start..arm..verb..' '..owned_part(owner,site,4,short)..last
    elseif move=='choke' then
        return start..verb..' '..foe(target,4,short)
            ..' в удушающий захват, сжимая '..part(site,4)..(tool and ' '..G.trim(arm) or '')..last
    elseif move=='pinch' then
        return start..arm..verb..' '..foe(target,4,short)..' за '..part(site,4)..last
    end
    return start..arm..verb..' '..foe(target,3,short)..' '..part(site,4)..last
end
local attack_line
-- Releasing one hold and taking another may share an actor. A different
-- actor in the second clause must keep their name, even in a short log.
local function transfer(s,short)
    local who,old,action=s:match('^(.-) lets? (.-) drop away as (.+)$')
    if not who then who,old,action=s:match('^(.-) позволяет (.-) соскользнуть, пока (.+)$') end
    if not who then who,old,action=s:match('^(.-) позволяете (.-) соскользнуть, пока (.+)$') end
    if not who then return end
    local first=release_target(who,old,short,false,true)
    if not first then return end
    -- COMBAT_LET_ITEM_DROP may end with the attack verb alone. Do not
    -- infer a target from the owner of the previously held object.
    local next_action=grab(action,short) or grapple(action,short)
    local other
    if next_action then
        for pos,verb in action:gmatch('() ([^ ]+)%f[ ]') do
            if wrestling[verb] or verb=='grab' or verb=='grabs' then
                other=effort(action:sub(1,pos-1))
                break
            end
        end
    else
        other=action:match('^(.+) attacks?$') or action:match('^(.+) атакует$')
            or action:match('^(.+) атакуете$') or action:match('^(.+) атакуют$')
        if other then
            next_action=foe(other,1,short)..' '..voice(other,'атакует','атакуете','атакуют')
        else next_action,other=attack_line(action,short,true) end
    end
    if not next_action then return end
    if other then
        local pro=G.personal(other,1)
        local implicit=not G.personal(who,1) and (pro=='он' or pro=='она' or pro=='оно')
        local again=foe(other,1,short)..' '
        if (implicit or same(who,other)) and next_action:sub(1,#again)==again then
            return first..' и '..next_action:sub(#again+1)
        end
    end
    return first..', пока '..next_action
end
local function thrown(item,c)
    local owner,object=owned(item)
    if owner then return owned_part(owner,object,c) end
    local name=G.coin_title and G.coin_title(object,false)
    return name and inflect(name,c) or part(object,c)
end
-- DF can put the motion before the owner or between owner and item.
-- Rejoin the possessive before looking up the item, including its count.
local motions={
    flying='flying',spinning='spinning',['летящий']='flying',['летящая']='flying',
    ['летящее']='flying',['летящие']='flying',['вращаясь']='spinning',['вращаясь,']='spinning',
}
local function moving_item(raw)
    local s=raw:gsub('^[Tt]he ','')
    local first,item=s:match('^([^ ]+) (.+)$')
    if not first then return end
    local kind=motions[G.lower(first)]
    if kind then return kind,item end
    local owner,word,object
    if possessors[first:lower()] then
        owner=first
        word,object=item:match('^([^ ]+) (.+)$')
    else
        -- A later apostrophe can belong to a material ("cat's eye").
        owner,word,object=s:match("^(.-'s) ([^ ]+) (.+)$")
    end
    if word and motions[G.lower(word)] then return motions[G.lower(word)],owner..' '..object end
end
-- Both a unit and a thrown object can strike an obstacle. A body part
-- or piece of armour can also be the subject of the impact report.
local function moving_subject(raw)
    local motion,object=moving_item(raw)
    local subject=object or raw
    local prefix=motion=='spinning' and 'Вращаясь, ' or ''
    if known_fighter(subject) then return prefix..foe(subject,1),subject end
    local _,item=owned(subject)
    local label,gender=G.combat_limb(item)
    if not label then label,gender=G.combat_gear(item,1) end
    if label then return prefix..thrown(subject,1),gender==4 and 'they' or 'it' end
    if personal_name(subject) then return prefix..subject,subject end
end
local liquid_surface={water='воды',lava='лавы',magma='магмы',['вода']='воды',['лава']='лавы',['магма']='магмы'}
local function collision(s)
    local raw,dest=s:match('^(.-) slams? into (.+)$')
    if raw then
        local name,who=moving_subject(raw)
        if not name then return end
        local verb=voice(who,'врезается','врезаетесь','врезаются')
        if dest=='an obstacle' then return name..' с размаху '..verb..' в препятствие' end
        local ending=dest:match('^an obstacle and (.+)$')
        if ending then
            local second
            if ending:find('^blows? apart$') or ending:find('^breaks? apart$')
                or ending=='бьёт apart' or ending=='бьёте apart' then
                second=voice(who,'разлетается','разлетаетесь','разлетаются')..' на части'
            elseif ending:find('^shatters?$') then
                second=voice(who,'разбивается','разбиваетесь','разбиваются')..' вдребезги'
            end
            if second then return name..' '..verb..' в препятствие и '..second end
            return
        end
        local target=G.combat_actor(dest,4,true,true)
        if target then return name..' '..verb..' в '..target end
        return
    end
    local source,liquid=s:match('^(.-) skips? across the (.+)$')
    if not source then source,liquid=s:match('^(.-) пропустить across the (.+)$') end
    if source and liquid_surface[liquid] then
        local name,who=moving_subject(source)
        if name then
            return name..' '..voice(who,'отскакивает','отскакиваете','отскакивают')..' от поверхности '..liquid_surface[liquid]
        end
        return
    end
    local sliding=s:match('^(.-) skids? along the ground$') or s:match('^(.-) волочется по земле$')
    local impact=s:match('^(.-) takes? the full force of the impact$')
        or s:match('^(.-) принимает всю силу удара$') or s:match('^(.-) принимают всю силу удара$')
    if not sliding and not impact then return end
    local name,who=moving_subject(sliding or impact)
    if not name then return end
    if sliding then return name..' '..voice(who,'скользит','скользите','скользят')..' по земле' end
    return name..' '..voice(who,'принимает','принимаете','принимают')..' на себя весь удар'
end
-- DF can send another unit flying. The possessor of "flight path" is
-- what flies past, while the subject jumps clear.
local function flight_path(s,short)
    if not s:find(' flight path$') then return end
    local who,owner=s:match('^(.-) jumps? out of (.+) flight path$')
    if not who then who,owner=s:match('^(.-) прыгаете out of (.+) flight path$') end
    if not who then who,owner=s:match('^(.-) прыгает out of (.+) flight path$') end
    if not who then return end
    local source=possessors[owner:lower()] or owner:match("^(.+)'s$") or owner:match("^(.+s)'$")
    if not source then return end
    local start=foe(who,1,short)..' '..voice(who,'отпрыгивает','отпрыгиваете','отпрыгивают')
        ..(short and '. ' or ' в сторону. ')
    if G.personal(source,1) then
        return start..G.cap(foe(source,1,short))..' '..voice(source,'пролетает','пролетаете','пролетают')..' мимо'
    end
    local actor=G.combat_actor(source,1,false,true)
    if actor then return start..'Мимо пролетает '..foe(source,1,short) end
    local _,item=owned(source)
    if G.combat_gear(item,1) then
        return start..'Мимо '..item_verb(source,'пролетает','пролетают')..' '..item_label(source,1,nil,short)
    end
    if personal_name(source) then return start..'Мимо пролетает '..source end
end
local in_flight={
    flying={[2]={'летящего','летящей','летящего','летящих'},
            [4]={'летящий','летящую','летящее','летящие'}},
    spinning={[2]={'вращающегося','вращающейся','вращающегося','вращающихся'},
              [4]={'вращающийся','вращающуюся','вращающееся','вращающиеся'}},
}
local function missile_label(kind,item,c)
    local owner,object=owned(item)
    local _,gender=G.combat_gear(object,c)
    gender=gender or G.gender[thrown(object,1)]
    local adj=in_flight[kind][c][gender]
    if adj and possessors[owner] then
        return G.possessive(owner,gender,c)..' '..adj..' '..thrown(object,c)
    end
    return (adj and adj..' ' or '')..thrown(item,c)
end
local function projectile(s)
    local action,source=s:match('^(.-) from (.+)$')
    if not action then action,source=s:match('^(.-) от (.+)$') end
    local motion,item
    if source then motion,item=moving_item(source) end
    if item then
        for pos in action:gmatch('() ') do
            local who,move=action:sub(1,pos-1),evasion_key(action:sub(pos+1))
            local evade=voice(who,evasions[move],evade_self[move],evade_many[move])
            if evade then
                if motion=='spinning' then
                    return foe(who,1)..' '..evade..' от '..missile_label(motion,item,2)
                end
                local label=thrown(item,2)
                if move:find('^dodge') then return foe(who,1)..' '..evade..' от '..label end
                return foe(who,1)..' '..evade..', уклоняясь от '..label
            end
        end
    end
    local charged=s:match('^The (.+) уже готово к выстрелу$') or s:match('^The (.+) is already prepared to shoot$')
    if charged then
        local title=part(charged)
        if title:find('арбалет$') or title:find('лук$') then return title..' уже заряжен' end
        return 'Оружие уже заряжено — '..title
    end
    local kind,rest=moving_item(s)
    if not kind then return end
    local prefix=kind=='spinning' and 'Вращаясь, ' or ''
    local object,victim=rest:match('^(.-) misses (.+)$')
    if not object then object,victim=rest:match('^(.-) miss (.+)$') end
    if not object then object,victim=rest:match('^(.-) промахивается мимо (.+)$') end
    if not object then object,victim=rest:match('^(.-) промахиваетесь мимо (.+)$') end
    local function past(item,who,far)
        return prefix..thrown(item,1)..' '..item_verb(item,'пролетает','пролетают')..(far and ' далеко мимо ' or ' мимо ')..who
    end
    if object then
        local target,n=victim:gsub(' badly$','')
        return past(object,foe(target,2,false,true),n>0)
    end
    local item,target=rest:match('^(.-) промахивается по (.+)$')
    if item then
        local who=G.encounters.missed(target,2) or G.combat_actor(target,2,true,true)
        if who then return past(item,who) end
        local action=kind=='spinning' and 'Бросок с вращением' or 'Выстрел'
        return action..' по '..target..' — промах ('..thrown(item,1)..')'
    end
    local site
    item,target,site=rest:match('^(.-) бьёт (.-) в (.+)$')
    if not item then item,target,site=rest:match('^(.-) бьёт (.-) in the (.+)$') end
    if not item then item,target,site=rest:match('^(.-) strikes? (.-) in the (.+)$') end
    if not item then item,target,site=rest:match('^(.-) hits? (.-) in the (.+)$') end
    if item then
        local where,extra=split(site)
        return prefix..thrown(item,1)..' '..item_verb(item,'попадает','попадают')..' '
            ..foe(target,3)..location(strike_part(where))..tail(extra)
    end
end
local ranged_verbs={
    begin='begin',begins='begin',['начинаете']='begin',['начинает']='begin',
    finish='finish',finishes='finish',['заканчиваете']='finish',
    cease='cease',ceases='cease',['прекращаете']='cease',prepare='aim',prepares='aim',['готовитесь']='aim',
    shoot='shoot',shoots='shoot',
}
-- "You shoot X" and "You shoot X at Y" also have generic templates.
-- Resolve the entire noun before selecting a weapon or ammunition rule.
local ammunition={['стрела']=true,['стрелы']=true,['болт']=true,['болты']=true,['дротик']=true,['дротики']=true}
local launcher={['лук']=true,['арбалет']=true,['духовая трубка']=true}
local function weapon_noun(raw)
    local _,obj=owned(raw)
    local core=G.combat_marks((obj:gsub('^an? ','')))
    local label=G.gear_phrase(core,1)
    if not label then return end
    local head=label:match('^(.-) из ') or label
    if head:find('духовая трубка$') then return 'духовая трубка' end
    return head:match('[^ ]+$')
end
-- An artefact name can fill either slot if the other one is known.
-- "loading X into Y" alone also describes ordinary cargo.
local function weapon_title(raw)
    local _,obj=owned(raw)
    local name=G.combat_marks(obj)
    if not name:find(' ',1,true) or G.item_name(name) then return false end
    return personal_name((name:gsub(' of the ',' '):gsub(' of ',' ')))
end
local function ranged_pair(ammo,bow)
    local missile=ammunition[weapon_noun(ammo)]
    if not bow then return missile end
    local tool=launcher[weapon_noun(bow)]
    return missile and (tool or weapon_title(bow)) or tool and weapon_title(ammo)
end
local function ready_weapon(s)
    local ammo,bow=s:match('^(.-) nocked in (.+)$')
    if not ammo then ammo,bow=s:match('^(.-) заряжена в (.+)$') end
    if not ammo then ammo,bow=s:match('^(.-) на тетиве (.+)$') end
    if ammo then return ammo,bow,true end
    ammo,bow=s:match('^(.-) in (.+)$')
    if not ammo then ammo,bow=s:match('^(.-) в (.+)$') end
    return ammo,bow
end
local function ranged(s,short)
    if not (s:find(' shoot',1,true) or s:find(' throw ',1,true) or s:find(' loading ',1,true)
        or s:find(' nocking ',1,true) or s:find(' заряжать ',1,true) or s:find(' накладывать на тетиву ',1,true)
        or s:find(' выстрелить ',1,true) or s:find(' бросок ',1,true)) then return end
    local who,stage,rest
    for pos,v in s:gmatch('() ([^ ]+)%f[ ]') do
        if ranged_verbs[v] then
            who,stage,rest=s:sub(1,pos-1),ranged_verbs[v],s:sub(pos+#v+2)
            break
        end
    end
    if not who then return end
    local function gear(value,c) return item_label(value,c,who,short) end
    local function verb(one,player,many)
        return foe(who,1,short)..' '..voice(who,one,player,many)
    end
    if stage=='shoot' then
        local glob=rest:match('^a glob of (.+)$')
        if glob then
            local substance=spray(glob)
            if substance then return verb('выплёвывает','выплёвываете','выплёвывают')..' сгусток '..substance end
            return
        end
        -- A translated "from" can also introduce a material («стрела из
        -- дуба»). Only split at a launcher, keeping the whole item name.
        local function with_weapon(s)
            local label,bow=s:match('^(.-) from (.+)$')
            if not label then label,bow=s:match('^(.-) with (.+)$') end
            if label then return label,bow end
            for pos,pre in s:gmatch('() ([^ ]+)%f[ ]') do
                if pre=='из' or pre=='с' then
                    bow=s:sub(pos+#pre+2)
                    if launcher[weapon_noun(bow)] then return s:sub(1,pos-1),bow end
                end
            end
        end
        local ammo,target=rest:match('^(.-) at (.+)$')
        if not ammo then
            local item,enemy=rest:match('^(.-) у (.+)$')
            if enemy and known_fighter(with_weapon(enemy) or enemy) then ammo,target=item,enemy end
        end
        local shot=ammo or rest
        local object,bow=with_weapon(shot)
        if not bow and target then
            local dest
            dest,bow=with_weapon(target)
            if dest then target=dest end
        end
        ammo=object or shot
        if not ranged_pair(ammo,bow) then return end
        local label=gear(ammo,4)
        local start=verb('выпускает','выпускаете','выпускают')..' '..label
        local goal=target and ' в '..foe(target,4,short,true) or ''
        if not bow then return start..goal end
        local tool=gear(bow,2)
        if tool:find(' из ',1,true) or label:find(' из ',1,true) then return start..goal..' ('..gear(bow,1)..')' end
        return start..' из '..tool..goal
    end
    if stage=='aim' then
        local shot=rest:match('^to shoot (.+)$') or rest:match('^выстрелить из (.+)$')
        if not shot then return end
        local target,loaded=shot:match('^(.-) with (.+)$')
        if not target then
            local enemy,tool=shot:match('^(.-) с (.+)$')
            if enemy and known_fighter(enemy) then target,loaded=enemy,tool end
        end
        loaded=loaded or shot:gsub('^with ',''):gsub('^с ','')
        local ammo,bow,nocked=ready_weapon(loaded)
        local start=target and verb('целится','целитесь','целятся')..' в '..foe(target,4,short,true)
            or verb('готовится','готовитесь','готовятся')..' к выстрелу'
        if not ammo then
            if launcher[weapon_noun(loaded)] then return start..' из '..gear(loaded,2) end
            return
        end
        if not ranged_pair(ammo,bow) then return end
        if nocked then
            if short then return start..' ('..gear(bow,1)..', '..gear(ammo,1)..')' end
            return start..'. На тетиве '..gear(bow,2)..' — '..gear(ammo,1)
        end
        return start..' из '..gear(bow,2)..' ('..gear(ammo,1)..')'
    end
    local throwing=rest:match('^to throw (.+)$') or rest:match('^бросок (.+)$')
    if stage=='begin' and throwing then
        local item,enemy=throwing:match('^(.-) at (.+)$')
        if not item then
            local object,foe_label=throwing:match('^(.-) у (.+)$')
            if foe_label and known_fighter(foe_label) then item,enemy=object,foe_label end
        end
        local owner,source=owned(item or throwing)
        local target=enemy and ' в '..foe(enemy,4,short,true) or ''
        local c=short and 1 or 4
        local label=owner and not implicit_owner(who,owner) and owned_part(owner,source,c,short) or thrown(source,c)
        if short then return 'Готовите бросок'..target..' — '..label end
        return verb('готовится','готовитесь','готовятся')..' метнуть '..label..target
    end
    local action,what=rest:match('^([^ ]+) (.+)$')
    if action=='накладывать' and what:find('^на тетиву ') then
        action,what='nocking',what:sub(#'на тетиву '+1)
    end
    if action~='nocking' and action~='loading' and action~='заряжать' then return end
    local weapon,target=what:match('^(.-) with intentions? of shooting (.+)$')
    if not weapon then weapon,target=what:match('^(.-) with the intention of shooting (.+)$') end
    if not weapon then weapon,target=what:match('^(.-) с намерением выстрелить в (.+)$') end
    local text,ready=(weapon or what):gsub(' and prepares? to shoot$','')
    if ready==0 then text,ready=text:gsub(' и готовитесь к выстрелу$','') end
    local ammo,bow=text:match('^(.-) into (.+)$')
    if not ammo then ammo,bow=text:match('^(.-) in (.+)$') end
    if not ammo then ammo,bow=text:match('^(.-) в (.+)$') end
    if ammo then
        if not ranged_pair(ammo,bow) then return end
    else
        local head=weapon_noun(text)
        if action=='nocking' or action=='заряжать' and (head=='стрела' or head=='стрелы') then
            ammo=text
        elseif launcher[head] then bow=text
        else return end
    end
    local noun=action=='заряжать' and ammo and weapon_noun(ammo)
    local nock=action=='nocking' or noun=='стрела' or noun=='стрелы'
    local begin,finish,complement
    if nock then
        begin=verb('накладывает','накладываете','накладывают')
        finish=verb('заканчивает накладывать','наложили','заканчивают накладывать')
        complement=gear(ammo,4)..' на тетиву'..(bow and ' '..gear(bow,2) or '')
    else
        begin=verb('заряжает','заряжаете','заряжают')
        finish=verb('заканчивает заряжать','зарядили','заканчивают заряжать')
        complement=gear(bow,4)..(ammo and ' '..gear(ammo,5) or '')
    end
    local start=stage=='begin' and begin or finish
    if stage=='cease' then
        start=verb('перестаёт','перестаёте','перестают')..(nock and ' накладывать' or ' заряжать')
    end
    local extra=''
    if target then
        extra=(short and ' для выстрела в ' or ', чтобы выстрелить в ')..foe(target,4,short,true)
    elseif ready>0 then
        extra=' и '..voice(who,'готовится к выстрелу','готовы стрелять','готовятся к выстрелу')
    end
    return start..' '..complement..extra
end
local defenses={
    block={'блокирует','блокируете','блокируют'},
    parry={'парирует','парируете','парируют'},
    dodge={'уклоняется','уклоняетесь','уклоняются'},
    bat={'отбивает','отбиваете','отбивают'},
}
local degree={['just barely']='едва ',narrowly='едва ',deftly='ловко ',easily='с лёгкостью ',
    silently='бесшумно ',['бесшумно']='бесшумно ',
    effortlessly='без труда ',['без усилий']='без труда ',['едва']='едва ',['ловко']='ловко ',['легко']='легко ',
    ['еле-еле']='едва ',['с лёгкостью']='с лёгкостью '}
local function manner(subject)
    for pos in subject:gmatch('() ') do
        local adverb=degree[subject:sub(pos+1)]
        if adverb then return subject:sub(1,pos-1),adverb end
    end
    return subject,''
end
local function missile(s,c,bat)
    local kind,item=moving_item(s)
    if not kind then return end
    if bat and kind=='flying' then return thrown(item,c)..' на лету' end
    return missile_label(kind,item,c)
end
-- DF uses "shot" for a blocked kick too. Keep the attacker in a melee
-- report, but use the projectile as the object of the defender's action.
local function opposed(s,short)
    local action,result=s:match('^(.-),? but the shot is (.+)$')
    if not action then action,result=s:match('^(.-), но выстрел (.+)$') end
    if not action then return end
    local who,target=action:match('^(.+) strikes? at (.+)$')
    if not who then who,target=action:match('^(.+) наносит удар по (.+)$') end
    if not who then who,target=action:match('^(.+) наносите удар по (.+)$') end
    if not who then return end
    local block,tool=with_tool(result)
    local by,item=result:match('^(.-) by (.+)$')
    local how,verdict=(block or by or result):match('^(.+) ([^ ]+)$')
    if how and not degree[how] then return end
    verdict=verdict or block or by or result
    local kind=({blocked='block',parried='parry',deflected='bat',['парирован']='parry',
        ['отражён']=by and 'parry' or 'block'})[verdict]
    if not kind then return end
    local defend=foe(target,1,short)..' '..(degree[how] or '')..voice(target,table.unpack(defenses[kind]))
    local used=(tool or item) and ' '..weapon(tool or item,target,nil,short) or ''
    local shot=missile(who,4)
    if shot then return defend..' '..shot..used end
    local attack=voice(who,'атакует','атакуете','атакуют')
    if G.personal(target,1)=='вы' then attack=attack..' вас' end
    return foe(who,1,short)..' '..attack..', но '..defend..' удар'..used
end
local attacks={
    attack={'атакует','атакуете','атакуют'},
    strike={'пытается ударить','пытаетесь ударить','пытаются ударить'},
    charge={'бросается на','бросаетесь на','бросаются на'},
    leap={'прыгает на','прыгаете на','прыгают на'},
    collide={'сталкивается','сталкиваетесь','сталкиваются'},
    miss={'не попадает в','промахиваетесь по','не попадают в'},
    wide={'сильно промахивается по','сильно промахиваетесь по','сильно промахиваются по'},
}
function attack_line(s,short,has_reply)
    local who,move,rest=s:match('^(.-) ([a-z]+) at (.+)$')
    if move then move=(move=='miss' or move=='misses') and 'miss' or move:gsub('s$','') end
    if not who then who,rest=s:match('^(.-) collides? with (.+)$') move='collide' end
    if not who then who,rest=s:match('^(.-) attacks? (.+)$') move='attack' end
    if not who and has_reply then who,rest=s:match('^(.-) атакует (.+)$') end
    if not who and has_reply then who,rest=s:match('^(.-) атакуете (.+)$') end
    if not who then who,rest=s:match('^(.-) misses (.+)$') move='miss' end
    if not who then who,rest=s:match('^(.-) miss (.+)$') end
    if not who then who,move,rest=native_move(s) end
    if not who or not attacks[move] or rest:find('^is ') or rest:find('^with ') then return end
    local wide=move=='miss' and rest:match('^(.+) badly$')
    if wide then move,rest='wide',wide end
    local target,tool=with_tool(rest)
    target=target or rest
    local c=move=='collide' and 5 or (move=='wide' or move=='miss' and G.personal(who,1)=='вы') and 3 or 4
    local prep=move~='attack' and move~='strike'
    local start=foe(who,1,short)..' '..voice(who,table.unpack(attacks[move]))
    local item=tool and ' '..weapon(tool,who,target,short) or ''
    local goal=foe(target,c,short,prep)
    if move=='collide' then goal=G.combat_with(goal) end
    return start..' '..goal..item,who,target,move=='attack' and not tool and start
end
local defense_verb={block='block',blocks='block',parry='parry',parries='parry',dodge='dodge',dodges='dodge',
    ['блокирует']='block',['блокируете']='block',['блокируют']='block',
    ['парирует']='parry',['парируете']='parry',['парируют']='parry',
    ['отбивает']='bat',['отбиваете']='bat',['отбивают']='bat',
    bat='bat',bats='bat'}
local function exchange(s,short)
    local lead,reply=s:match('^(.-),? but (.+)$')
    if not lead then lead,reply=s:match('^(.-),? но (.+)$') end
    if not lead and s:find(' and ',1,true) then return end
    local line,who,target,plain=attack_line(lead or s,short,reply)
    if not line or not reply then return line end
    local response,tool=with_tool(reply)
    response=response or reply
    local by_player=G.personal(who,1)=='вы'
    for pos in response:gmatch('() ') do
        local move=evasion_key(response:sub(pos+1))
        local kind=defense_verb[move]
        local other,how=manner(response:sub(1,pos-1))
        local pro=G.personal(other,1)
        local substitute=plain and not by_player and not G.personal(target,1)
            and (pro=='он' or pro=='она' or pro=='оно')
        local defender=substitute and target or other
        local result
        if kind=='block' or kind=='parry' then
            result=voice(defender,table.unpack(defenses[kind]))..' удар'
            if tool then result=result..' '..weapon(tool,other,nil,short) end
        elseif not tool then
            result=voice(defender,by_player and evasion[move] or evasions[move],evade_self[move],evade_many[move])
        end
        if result then
            if not (pro or same(other,target) or known_fighter(other) or personal_name(other)) then return end
            -- A third fighter can intervene. Replace only a pronoun
            -- referring to the original target, never an explicit name.
            if substitute then
                return plain..', но '..foe(target,1,short)..' '..how..result
            end
            return line..', но '..foe(other,1,short)..' '..how..result
        end
    end
end
local function guard(s,short)
    local lead,reply=s:match('^(.-),? but (.+)$')
    if not lead then lead,reply=s:match('^(.-),? но (.+)$') end
    local action,tool=with_tool(reply or s)
    local head=action or reply or s
    for pos,v in head:gmatch('() ([^ ]+)%f[ ]') do
        local move=defense_verb[v]
        if move then
            local who,how=manner(head:sub(1,pos-1))
            local source=head:sub(pos+#v+2)
            -- The actor can already be "You" after normalization, and x/X
            -- on the item are wear marks, not an untranslated sentence.
            if not v:find('^[a-z]') and not tool and not source:find(' в воздухе$')
                and not source:find('[a-wyzA-WYZ][a-zA-Z]') then return end
            local dodge=move=='dodge'
            if move=='bat' then
                source=source:match('^(.+) out of the air$') or source:match('^(.+) в воздухе$')
                if not source then return end
            end
            local label=missile(source,dodge and 2 or 4,move=='bat')
            if not label then
                local owner=source:match('^(.+) attack$') or source:match('^(.+) blow$')
                if not owner or move=='bat' then return end
                label=dodge and 'удара' or 'удар'
                local enemy=owner:match("^(.+)'s$")
                if enemy then label=label..' '..foe(enemy,2,short)
                elseif possessors[owner:lower()] then
                    label=G.possessive(owner:lower(),1,dodge and 2 or 4)..' '..label
                elseif owner~='the' then return end
            end
            local verb=voice(who,table.unpack(defenses[move]))
            local item=tool and ' '..weapon(tool,who,nil,short) or ''
            local result=foe(who,1,short)..' '..how..verb..(dodge and ' от ' or ' ')..label..item
            if not lead then return result end
            local attack=attack_line(lead,short,true)
            if attack then return attack..', но '..result end
            return
        end
    end
end
function strike_defense(reply,short)
    local who=reply:match('^([^ ]+) ')
    if not who or not G.personal(who,1) then return end
    return guard(reply,short) or avoid_grab(reply,short)
end
local function adventure(input,short)
    local s,stop=G.clean(input):gsub('^Вы ','You '):match('^You (.+)([%.!])$')
    if not s then return end
    if native_heat[s] then return 'Вы '..native_heat[s]..stop end
    local raw='You '..s
    local move=transfer(raw,short) or flight_path(raw,short) or ranged(raw,short) or grab(raw,short)
    if not move then
        local ending
        move,ending=holding(raw,short)
        stop=ending or stop
    end
    move=move or escape(raw,short)
        or grapple(raw,short) or guard(raw,short)
        or opposed(raw,short) or native_deflection(raw,short) or equipment_event(raw,short) or exchange(raw,short)
    if move then return G.cap(move)..stop end
    local miss=s:match('^промахиваетесь по (.+)$')
    if miss then
        local label=G.encounters.missed(miss,3)
        if label then return 'Вы промахиваетесь по '..label..stop end
    end
    local hit=strike(raw,short,true)
    if hit then return G.cap(hit)..stop end
end
-- Both the adventure feed and the general report parser see quotes.
-- Leave speech and titles intact, but keep «-iron spear-» as a weapon.
local function prose(s)
    local force,n=force_head(s)
    if s:find(': ',n or 1,true) or s:find(' about ',1,true) then return true end
    if s:find('«',1,true) or s:find('"',1,true) then
        local outside=s:gsub('«[^»]*»',''):gsub('"[^"]*"','')
        return outside:find(' called ',1,true) or outside:find(' calls? ') or outside:find(' reads? ')
            or outside:find(' says? ') or (not outside:find('[A-Za-z]') and not force)
    end
end
-- Recognise the adverb only between a complete subject and a combat
-- action. A defender's reply has its own modifier in guard/exchange.
local function action_text(s,short,render)
    -- The same prefix is used for a failed climb, a held weapon and
    -- a wrestling target. Let grab() check the terrain before the fighter.
    s=s:gsub('^Не получилось ухватиться за ','You fail to grab ')
    if prose(s) then return end
    -- Split this ending before the generic "by the" location. Deity
    -- names can themselves contain words from the object dictionary.
    if s:find(' divine intervention ',1,true) or s:find(' божественное вмешательство ',1,true) then
        local lead,name,stop=s:match('^(.-) badly, blocked by the divine intervention of mighty (.+)([.!])$')
        if not lead then
            lead,name,stop=s:match('^(.-) *, но удар останавливает божественное вмешательство великого божества по имени (.+)([.!])$')
        end
        if lead then
            local miss=lead:find(' misses ',1,true) or lead:find(' miss ',1,true)
            local line=action_text(lead..(miss and ' badly' or '')..stop,short,render)
            if not line then return end
            local action=line:sub(1,-2)
            if short then return action..'. Вмешивается '..name..stop end
            if miss then return action..' из-за вмешательства могущественного божества '..name..stop end
            return action..', но могущественное божество '..name..' останавливает удар'..stop
        end
    end
    if s:find(' silently ',1,true) or s:find(' бесшумно ',1,true) then
        local who,action=s:match('^(.-) silently (.+)$')
        if not who then who,action=s:match('^(.-) бесшумно (.+)$') end
        if who and (known_fighter(who) or personal_name(who)) then
            local line=render(who..' '..action,short)
            if not line then return end
            local start=G.cap(foe(who,1,short))..' '
            if line:sub(1,#start)==start then return start..'бесшумно '..line:sub(#start+1) end
            return 'Бесшумно '..G.uncap(line)
        end
    end
    return render(s,short)
end
function G.adventure_strike(s,short)
    return action_text(s,short,adventure)
end
local function report(s)
    if s:find('^You ') or s:find('^Вы ') then
        local result=adventure(s,false)
        if result then return result end
    end
    local t,punct=G.clean(s):match('^(.+)([%.!])$')
    if not t then return end
    local cause=assailant(t,punct)
    if cause then return cause end
    local ru=transfer(t) or flight_path(t) or collision(t) or projectile(t) or ranged(t) or opposed(t) or guard(t) or grab(t) or holding(t) or escape(t)
        or bleeding(t) or regrowth(t) or details(t) or hurt(t) or standalone_damage(t)
        or grapple(t) or equipment_event(t) or exchange(t) or status(t)
    if ru then
        local line=G.clean(ru)
        -- A leading x is a wear marker. X denotes a different condition.
        return (line:find('^x.-x ') and line or G.cap(line))..punct
    end
end
local function combat(s)
    return action_text(s,false,report)
end
G.combat=combat
return {combat_text=combat}
end

