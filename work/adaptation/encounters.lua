-- Adjacent actors, substances and personal descriptions in adventure mode.
-- All input is display text. A person's name is never used as a dictionary key.
return function(G)
local E={}
G.encounters=E
local roles={}
local function learn(src)
    for k,v in pairs(src) do
        if type(v)=='string' and not v:find('[{}%[%]]') then
            local word=G.lower(v)
            roles[G.lower(k)]=word
            roles[word]=word
        end
    end
end
learn(G.d.office)
learn(G.terms.occupation)
roles['королева-консорт']='супруга короля'
roles['король-консорт']='супруг королевы'
local special={
    ['супруга короля']={[2]='супруги короля',[3]='супруге короля',[4]='супругу короля',[5]='супругой короля'},
    ['супруг королевы']={[2]='супруга королевы',[3]='супругу королевы',[4]='супруга королевы',[5]='супругом королевы'},
}
local function role(s,names)
    names=names or roles
    local low=G.lower(s)
    if names[low] then return names[low] end
    -- In a known person's label DF puts the profession before a capitalised
    -- name. Require a word boundary. Never guess based on a partial title.
    local cut=#s
    while cut>1 do
        local first,last=s:sub(1,cut):match('^(.+)() ')
        if not first then break end
        local word=names[low:sub(1,#first)]
        local rest=s:sub(last+1)
        if word and G.cap(rest)~=G.uncap(rest) and rest==G.cap(rest) and not rest:find('[()«»]') then
            return word,rest
        end
        cut=#first
    end
end
local torso={['верх тела']='верхняя часть тела',['низ тела']='нижняя часть тела'}
local function body(s)
    local part=G.d.bp[s]
    if not part then return end
    if torso[part] then return torso[part],2 end
    return part,G.gender[part] or G.gender[s]
end
E.body=body
local traits={
    ['upturned-нос']='курнос', ['upturned-nose']='курнос', ['upturned-nosed']='курнос',
    ['tangled-зубы']='кривозуб', ['tangled-tooth']='кривозуб', ['tangled-toothed']='кривозуб',
    ['crooked-зубы']='кривозуб', ['crooked-toothed']='кривозуб',
    ['long-нос']='длиннонос', ['long-nosed']='длиннонос',
    ['long-борода']='длиннобород', ['long-bearded']='длиннобород',
    ['broad-нос']='широконос', ['broad-nosed']='широконос',
    ['wide-лоб']='широколоб', ['broad-лоб']='широколоб',
    ['long-волосы']='длинноволос', ['long-haired']='длинноволос',
}
local function describe(s)
    for cut in s:gmatch('() ') do
        local prefix=s:sub(1,cut-1)
        local root=traits[prefix]
        local adj,bp=prefix:match('^(.-)%-(.+)$')
        if root or (adj and G.d.app[adj] and G.d.bp[bp]) then
            local job,name=role(s:sub(cut+1))
            if job then
                if root then return job,name,root end
                local label,b=body(bp)
                if label and b then
                    return job,name,nil,G.render(G.d.app[adj],1,b)..' '..label
                end
            end
        end
    end
end
local function actor(s,c,names)
    local key=s:gsub('^[Tt]he ',''):gsub('^an? ','')
    local job,name=role(key,names)
    local root,extra
    if not job then job,name,root,extra=describe(key) end
    if not job then return end
    local forms=special[job]
    local value=(forms and forms[c]) or G.inflect(job,c)
    if root then
        local fem=G.gender[job]==2 or job:match('а$') and not job:find(' ',1,true)
        local endings=fem and {[1]='ая',[2]='ой',[3]='ой',[4]='ую',[5]='ой'} or {[1]='ый',[2]='ого',[3]='ому',[4]='ого',[5]='ым'}
        value=root..endings[c]..' '..value
    end
    if extra then value=value..' ('..extra..')' end
    if name then value=value..' ('..name..')' end
    return value
end
E.actor=actor
-- DF can decline the role first in "misses ..." before the report reaches
-- us. Keep the reverse forms local to that slot, never to proper names.
local datives
function E.missed(s,c)
    if not datives then
        datives={['королева-консорту']='супруга короля',['королю-консорту']='супруг королевы'}
        for _,job in pairs(roles) do
            local forms=special[job]
            local dat=forms and forms[3] or G.inflect(job,3)
            if not datives[dat] then datives[dat]=job end
        end
    end
    return actor(s,c,datives) or actor(s,c)
end
-- Unnamed visitors can have a profession for a header. Do not recase
-- nicknames, player names or any of the translated proper-name lines.
local function visitor_title(v,w,text,paint)
    if w<113 or #v.viewing_unid~=1 then return end
    local x=w-84
    local old=text(x,8,50):gsub(' +$','')
    local title=roles[G.lower(old)]
    if title and G.lower(old)==title and G.cap(title)~=old then
        local u=df.unit.find(v.active_id)
        if u and not u.name.has_name then paint(x,8,old,G.cap(title)) end
    end
end
E.visitor_title=visitor_title
local liquids={
    ['water']='вода',['вода']='вода',['воду']='вода',['mud']='грязь',['грязь']='грязь',
    ['silt']='ил',['ил']='ил',['vomit']='рвота',['рвота']='рвота',['pus']='гной',['гной']='гной',
    ['blood']='кровь',['кровь']='кровь',['snow']='снег',['снег']='снег',
    ['tears']='слёзы',['слёзы']='слёзы',['sweat']='пот',['пот']='пот',
    ['saliva']='слюна',['слюна']='слюна',['ichor']='сукровица',['сукровица']='сукровица',
    ['spittle']='слюна',['venom']='яд',['яд']='яд',['slime']='слизь',['goo']='слизь',['слизь']='слизь',
    ['dust']='пыль',['пыль']='пыль',['ice']='наледь',['лёд']='наледь',
    ['dirty water']='грязная вода',['salt water']='солёная вода',['stagnant water']='стоячая вода',
    ['грязная вода']='грязная вода',['солёная вода']='солёная вода',['стоячая вода']='стоячая вода',
}
local genitive={['сукровица']='сукровицы',['снег']='снега',['наледь']='наледи',
    ['стоячая вода']='стоячей воды'}
local source_case={
    ['детёныш чёрного ворона']='детёныша чёрного ворона',
    ['детёныш гигантского чёрного ворона']='детёныша гигантского чёрного ворона',
    ['огриха']='огрихи',['муравьеженщина-рабочая']='муравьеженщины-рабочей',
    ['молодой эгирокассис']='молодого эгирокассиса',
}
local species={
    human='человека',dwarf='дварфа',elf='эльфа',goblin='гоблина',kobold='кобольда',
    ['человек']='человека',['дворф']='дворфа',['дварф']='дварфа',['эльф']='эльфа',['гоблин']='гоблина',
    ['человеческая']='человека',['дворфийская']='дворфа',['эльфийская']='эльфа',
}
local function split_owner(s)
    local who,what=s:match("^(.+)'s (.+)$")
    if who and not who:find('[«»%[%]]') then return what,who end
    return s
end
local pigments={}
for original,name in pairs(G.d.item_dye or {}) do
    pigments[original]=name
    pigments[name]=name
end
local function substance(s,gen,short)
    local what,who=split_owner(s:gsub('^[Tt]he ',''):gsub('^an? ',''))
    local key=G.lower(what)
    local kind=liquids[key] or pigments[key]
    local of=key:match('^кровь (.+)$')
    if of and not of:find('[a-zA-Z]') then kind='кровь'
    elseif not kind then
        local race,noun=key:match('^(.+) ([^ ]+)$')
        if race and liquids[noun] then
            local raw=G.d.stain_species and G.d.stain_species[race] or race
            of=species[race] or source_case[raw] or (not raw:find('[a-zA-Z]') and G.inflect(raw,2))
            if of then kind=liquids[noun] end
        end
    end
    if not kind then return end
    local word=gen and (genitive[kind] or G.inflect(kind,2)) or kind
    if of and not (who and short) then word=word..' '..of end
    if who then word=word..' ('..who..')' end
    return word
end
E.substance=substance
local layers={
    ['брызги']='брызги',['слой']='слой',['капли']='капли',['пятна']='пятна',
    ['spattering']='брызги',['spatter']='брызги',['covering']='слой',
    ['coating']='слой',['smear']='мазок',['пятно']='пятно',['pool']='лужа',
    ['dusting']='налёт',['налёт']='налёт',['лужа']='лужа',
}
local function clipped(s,n)
    if #s<=n then return s end
    if s:sub(-1)==')' then return G.trim(s:sub(1,n-4))..'...)' end
    return G.trim(s:sub(1,n-3))..'...'
end
local function spatter(s,limit,hint)
    local prefix,raw=s:gsub('^[Aa] ',''):match('^(.-) of (.+)$')
    local layer=layers[prefix]
    if not layer then return end
    local detail=raw
    if raw:find('%.%.%.$') then
        local part=raw:sub(1,-4)
        if hint and hint:sub(1,#part)==part then detail=hint end
    end
    local what=substance(detail,true,true)
    if not what and raw:find('%.%.%.$') then
        local frag,owner=split_owner(raw)
        if owner and not frag:find('[a-zA-Z]') then what='('..owner..', '..frag..')' end
    end
    if what then return clipped(layer..' '..what,limit) end
end
E.spatter_label=spatter
-- DF truncates the text before painting it. Body part, owner's first name
-- and the visible material prefix must agree before completing the label.
local function spatter_hint(unit,index,s,where)
    if not s:find('%.%.%.$') then return end
    local spots=unit.body.spatters
    if index<0 or index>=#spots then return end
    local spot=spots[index]
    local plan=unit.body.body_plan
    if not plan or spot.body_part_id<0 or spot.body_part_id>=#plan.body_parts then return end
    local bp=plan.body_parts[spot.body_part_id]
    local site=G.lower(where)
    if not ((#bp.name_singular>0 and site==G.lower(bp.name_singular[0].value))
        or (#bp.name_plural>0 and site==G.lower(bp.name_plural[0].value))) then return end
    local base=spot.base
    local info=dfhack.matinfo.decode(base.mat_type,base.mat_index)
    if not info then return end
    local what=info:toString()
    if not info.figure then return what end
    local who=s:match("^.- of (.+)'s ")
    if not who or G.lower(who:match('^[^ ]+'))~=G.lower(info.figure.name.first_name) then return end
    return who.."'s "..what
end
E.spatter_hint=spatter_hint
local compass={
    {'Север','N','North','С'},{'Юг','S','South','Ю'},{'Восток','E','East','В'},{'Запад','W','West','З'},
    {'Северо-восток','NE','Northeast','СВ'},{'Северо-запад','NW','Northwest','СЗ'},
    {'Юго-восток','SE','Southeast','ЮВ'},{'Юго-запад','SW','Southwest','ЮЗ'},
}
local dirs={}
for _,d in ipairs(compass) do for _,v in ipairs(d) do dirs[v]=d end end
-- Combat status lines use both abbreviation keys and inflected compass
-- points. Keep those aliases out of the item and character dictionaries.
local bearing={}
for value,d in pairs(dirs) do
    local name=G.lower(d[1])
    bearing[G.lower(value)]=name
    bearing[name..'а']=name
end
function E.bearing(s) return bearing[G.lower(s)] end
local function direction(src,dst)
    if not src or not dst or src.z~=dst.z then return end
    local x=dst.x-src.x
    local y=dst.y-src.y
    return dirs[(y<0 and 'N' or y>0 and 'S' or '')..(x<0 and 'W' or x>0 and 'E' or '')]
end
local function fill_action(s,opt,n)
    if not opt or not df.adventure_item_interact_fill_with_materialst:is_instance(opt) then return end
    local item=opt.container
    local info=dfhack.matinfo.decode(opt.material,opt.matgloss)
    if not item or not info then return end
    local box=G.owned_supply(item,true) or s:match('^Fill (.+) with ')
    local what=substance(info:toString())
    if not box or not what then return end
    local fluid=G.inflect(what,5)
    local label='Наполнить '..G.inflect(box,4)..' '..fluid
    if #label>n then label='Наполнить '..G.inflect(box:gsub(' из .+$',''),4)..' '..fluid end
    return clipped(label,n)
end
local commands={
    {'Разговор — ','Поговорить с ',5},{'Talk to ','Поговорить с ',5},
    {'Осмотреть ','Осмотреть ',4},{'View ','Осмотреть ',4},{'Look at ','Осмотреть ',4},
    {'Атаковать ','Атаковать ',4},{'Attack ','Атаковать ',4},
    {'Бой ','Выбрать приём — ',1},{'Combat ','Выбрать приём — ',1},
    {'Выбрать приём — ','Выбрать приём — ',1},
}
local paths={['Путь сюда']='Идти сюда',['Путь сюда (нет карабкания/прыжка)']='Идти сюда без лазания и прыжков'}
local function near(s,n,opt)
    n=n or 54
    if s:find('^Fill ') then return fill_action(s,opt,n) end
    local main,dir=s:match('^(.+) %(([^()]+)%)$')
    local d=dirs[dir]
    if not d then
        main=s
        local cut,stub=s:match('^(.+) %(([^()]*)%.%.%.$')
        if cut then
            for _,candidate in ipairs(compass) do
                if candidate[1]:sub(1,#stub)==stub then
                    if d then d=nil break end
                    d=candidate
                end
            end
            if not d and opt and df.adventure_movement_attack_creaturest:is_instance(opt) then
                d=direction(opt.source,opt.dest)
            end
            if d then main=cut end
        end
    end
    local action=paths[main]
    local jump=main:match('^Прыгнуть на (.+)$') or main:match('^Jump to the (.+)$')
    if jump and dirs[jump] then action='Прыгнуть на '..G.lower(dirs[jump][1]) end
    local item=main:match('^Get (.+)$') or (main:find("'s ",1,true) and main:match('^Подобрать (.+)$'))
    local move=main:match('^Переход к (.+)$')
    if item and not item:find('[«»]') then
        item=item:gsub('^an? ',''):gsub('^[Tt]he ','')
        local name=substance(item) or G.supply_text(item) or item
        if not name:find('[a-zA-Z]') and not name:find("'s ",1,true) then
            action='Подобрать '..G.inflect(name,4)
        end
    elseif move and not move:find('[a-zA-Z]') then
        action='Перейти к '..G.inflect(move,3)
    else
        for _,cmd in ipairs(commands) do
            if main:sub(1,#cmd[1])==cmd[1] then
                local who=main:sub(#cmd[1]+1)
                local label=actor(who,cmd[3])
                if label then action=cmd[2]..label end
                break
            end
        end
    end
    if not action then return end
    local tail=d and ' ('..d[1]..')' or ''
    if #action+#tail>n and d then tail=' ('..d[4]..')' end
    if #action+#tail>n then
        action=action:gsub('^Выбрать приём — ','Приём — '):gsub('^Поговорить с ','Беседа с ')
    end
    return clipped(action,n-#tail)..tail
end
E.near_action=near

local owners={
    His=1,Her=2,Its=3,['Его']=1,['Её']=2,['Ее']=2,
}
local own={'Его','Её','Его'}
local poss={'У него','У неё','У него'}
local flow={
    dripping={'С ',' капает '},oozing={'Из ',' сочится '},gushing={'Из ',' хлещет '},
    leaking={'Из ',' вытекает '},spurting={'Из ',' бьёт струёй '},
}
local soft={}
for _,parts in ipairs({
    'сердце сердца печень печени желудок желудки кишка кишки почка почки',
    'селезёнка селезёнки лёгкое лёгкие мозг мозги глаз глаза язык языки',
    'горло трахея пищевод железа железы',
}) do
    -- In the game font the letter а is byte 0xa0 (a space in some locales).
    for part in parts:gmatch('[^ ]+') do soft[part]=true end
end
local broken={broken=true,['сломан']=true,['сломана']=true,['сломано']=true,['сломаны']=true}
local hurt={'повреждён','повреждена','повреждено','повреждены'}
-- Match whole sentences, then require a real anatomical subject. In older
-- saves the native translator sometimes translated only the possessive.
local function wound(s,compact)
    local pron,rest=s:match('^([^ ]+) (.+)$')
    local person=owners[pron]
    if not person then return end
    for i in rest:gmatch('() ') do
        local bp=rest:sub(1,i-1)
        local label,b=body(bp)
        if bp=='лёгкие' then label,b=bp,4 end
        if label and b and not liquids[label] then
            local tail=rest:sub(i+1):gsub('^is ',''):gsub('^are ','')
            local gen=G.inflect(label,2)
            if tail=='gone' or tail=='missing' or tail=='отсутствует' or tail=='отсутствуют' then
                return (compact and 'Нет ' or poss[person]..' нет ')..gen
            end
            local verb,what=tail:match('^([^ ]+) (.+)$')
            local how=flow[verb]
            if how then
                local fluid=substance(what,false,compact)
                if fluid then return how[1]..gen..how[2]..fluid end
            end
            local injury=G.d.injury[tail]
            if not injury and torso[bp] then
                -- A previously rendered predicate may already use the wrong
                -- number ("верх тела рассечены") or the old masculine form.
                for _,pattern in pairs(G.d.injury) do
                    if tail==G.render(pattern,person,4) or tail==G.render(pattern,person,1) then
                        injury=pattern break
                    end
                end
            end
            if broken[tail] and soft[label:match('([^ ]+)$')] and hurt[b] then
                return (compact and G.cap(label) or own[person]..' '..label)..' '..hurt[b]
            end
            if injury then
                local pred=G.render(injury,person,b)
                if torso[bp] and not compact then return poss[person]..' '..pred..' '..label end
                return (compact and G.cap(label) or own[person]..' '..label)..' '..pred
            end
        end
    end
end
local function wounds(s,compact)
    -- One coloured run often contains several independent wounds.
    return (s:gsub('([^%.!?]+)([%.!?]?)',function(chunk,mark)
        local leading,body=chunk:match('^( *)(.+)$')
        local fixed=body and wound(body,compact)
        if fixed then return leading..fixed..mark end
    end))
end
E.wound_text=wounds
local pronouns={He=1,She=2,It=3}
local subject={'Он','Она','Оно'}
local function thought(s)
    local p,verb,emotion,action,skill=G.clean(s):match('^([^ ]+) ([a-z]+) (.-) upon ([a-z]+) (.+)%.$')
    local g=pronouns[p]
    if not g or (action~='improving' and action~='mastering') then return end
    local past=verb=='felt' or verb=='was'
    if not past and verb~='feels' and verb~='is' then return end
    local name=skill:gsub('^his ',''):gsub('^her ',''):gsub('^its ','')
    local label=G.d.skill[name] or G.d.skill[G.lower(name)]
    if not label then return end
    local lead=subject[g]
    local focus,tail
    if emotion=='satisfied' then
        focus=G.render('{доволен|довольна|довольно}',g)
        tail=action=='improving' and 'ростом навыка' or 'овладением навыком'
        if past then lead=lead..' '..G.render('{был|была|было}',g) end
    else
        local feeling=verb=='feels' or verb=='felt'
        local map=feeling and G.d.emo_feels or G.d.emo_is
        if not map[emotion] then return end
        focus=G.render(map[emotion],g)..','
        if feeling then lead=lead..' '..(past and G.render('{чувствовал|чувствовала|чувствовало}',g) or 'чувствует')
        elseif past then lead=lead..' '..G.render('{был|была|было}',g) end
        tail=action=='improving' and 'повысив навык' or 'в совершенстве освоив навык'
    end
    tail=tail..' «'..label..'».'
    return lead..' '..focus..' '..tail,lead,focus,tail
end
E.skill_thought=thought
return E
end
