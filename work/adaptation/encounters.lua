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
torso['верхняя часть тела'],torso['нижняя часть тела']='верхняя часть тела','нижняя часть тела'
local limb_names={
    ['left forearm']='левое предплечье',['right forearm']='правое предплечье',
    ['left paw']='левая лапа',['right paw']='правая лапа',
    ['left front paw']='левая передняя лапа',['right front paw']='правая передняя лапа',
    ['left rear paw']='левая задняя лапа',['right rear paw']='правая задняя лапа',
    fist='кулак',['left fist']='левый кулак',['right fist']='правый кулак',
}
local function body(s)
    s=G.d.gear_limb[s] or limb_names[s] or s
    if s=='кулак' or s=='левый кулак' or s=='правый кулак' then return s,1 end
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
    local pronoun=G.personal(s,c)
    if pronoun then return pronoun end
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
    ['stagnant salt water']='стоячая солёная вода',['стоячая солёная вода']='стоячая солёная вода',
}
local genitive={['сукровица']='сукровицы',['снег']='снега',['наледь']='наледи',
    ['стоячая вода']='стоячей воды',['стоячая солёная вода']='стоячей солёной воды'}
local source_case={
    ['детёныш чёрного ворона']='детёныша чёрного ворона',
    ['детёныш гигантского чёрного ворона']='детёныша гигантского чёрного ворона',
    ['детёныши чёрного ворона']='детёнышей чёрного ворона',
    ['детёныши гигантского чёрного ворона']='детёнышей гигантского чёрного ворона',
    ['огриха']='огрихи',['муравьеженщина-рабочая']='муравьеженщины-рабочей',
    ['молодой эгирокассис']='молодого эгирокассиса',
}
local seen_case={['огриха']='огриху',['муравьеженщина-рабочая']='муравьеженщину-рабочую'}
function E.species_form(name,c)
    if c==4 and seen_case[name] then return seen_case[name] end
    if (c==2 or c==4) and source_case[name] then return source_case[name] end
    return G.creature_form(name,c)
end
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
    local kind=liquids[key] or pigments[key] or G.water_label and G.water_label(key)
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
    ['layer']='слой',['thin layer']='тонкий слой',['thick layer']='толстый слой',
    ['pile']='куча',['small pile']='кучка',
}
-- Ground descriptions carry no figure ID. Keep the more permissive
-- handling of named owners in the character sheet only.
local deposits={['тонкий слой']='тонкий слой',['толстый слой']='толстый слой',
    ['кучка']='кучка',['куча']='куча',['брызги']='брызги',['пятно']='пятно',['лужа']='лужа'}
local powders={ash='золы',['зола']='золы',['ясень']='золы',ice='льда',['лёд']='льда'}
function E.ground_layer(key)
    if not key:find(' ',1,true) or key:find("['«»%[%]]") then return end
    local prefix,raw=key:match('^(.-) of (.+)$')
    if prefix=='толстый layer' or prefix=='thick слой' then prefix='thick layer' end
    local label=prefix=='dusting' and 'тонкий слой' or layers[prefix]
    if not raw then
        prefix,raw=key:match('^([^ ]+ слой) (.+)$')
        if not raw then prefix,raw=key:match('^([^ ]+) (.+)$') end
        label=deposits[prefix]
    end
    if not label then return end
    local of=powders[raw] or liquids[raw] and substance(raw,true,true)
    if not of then
        local creature,liquid=raw:match('^(.+) ([^ ]+)$')
        if liquids[liquid]=='кровь' then
            local who=G.gear_species(creature)
            if who then of='крови '..E.species_form(who,2) end
        end
    end
    if of then return label..' '..of end
end
local function clipped(s,n)
    if not n or #s<=n then return s end
    if s:sub(-1)==')' then return G.trim(s:sub(1,n-4))..'...)' end
    return G.trim(s:sub(1,n-3))..'...'
end
local function spatter(s,limit,hint)
    local winter=G.winter_tile(s)
    if winter and not s:find('dusting of ',1,true) and not s:find('coating of ',1,true)
        and not s:find('covering of ',1,true) then return clipped(winter,limit) end
    local prefix,raw=s:gsub('^[Aa] ',''):match('^(.-) of (.+)$')
    local layer=layers[prefix]
    if not layer then return end
    local detail=raw
    if raw:find('%.%.%.$') then
        local part=raw:sub(1,-4)
        if hint and hint:sub(1,#part)==part then detail=hint end
    end
    -- The item card wraps the full text. Only the fixed-width sheet
    -- needs the shorter form with the owner's name alone.
    local what=substance(detail,true,limit~=nil)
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
for _,d in ipairs(compass) do
    for _,v in ipairs(d) do dirs[v],dirs[G.lower(v)]=d,d end
    dirs[G.lower(d[1])..'а']=d
end
-- Combat status lines use both abbreviation keys and inflected compass
-- points. Keep those aliases out of the item and character dictionaries.
function E.bearing(s)
    local key=G.lower(s)
    local d=dirs[key]
    if not d and key:find('е$') then
        local base=key:sub(1,-2)
        if dirs[base] and G.lower(dirs[base][1])==base then d=dirs[base] end
    end
    if d then return G.lower(d[1]) end
end
function E.track_code(s)
    local d=dirs[s]
    if d and (s==d[2] or s==d[4]) then return d[4] end
end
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
    {'Осмотреть ','Осмотреть ',4,true},{'View ','Осмотреть ',4,true},{'Look at ','Осмотреть ',4,true},
    {'Атаковать ','Атаковать ',4},{'Attack ','Атаковать ',4},
    {'Бой ','Выбрать приём — ',1},{'Combat ','Выбрать приём — ',1},
    {'Выбрать приём — ','Выбрать приём — ',1},
}
local paths={
    ['Make Campfire']='Развести костёр',['Развести костёр']='Развести костёр',
    ['Развести костер']='Развести костёр',['Go below hatch']='Спуститься через люк',
    ['Спуститься в люк']='Спуститься через люк',['Спуститься через люк']='Спуститься через люк',
    ['Climb down']='Спуститься',['Карабкаться вниз']='Спуститься',
}
-- The path and its movement restriction can be translated separately.
for _,label in ipairs({'Path to here','Путь сюда','Идти сюда'}) do
    paths[label]='Идти сюда'
    for _,suffix in ipairs({' (no climbing/jumping)',' (нет карабкания/прыжка)',' без лазания и прыжков'}) do
        paths[label..suffix]='Идти сюда без лазания и прыжков'
    end
end
-- The two pickup menus have different widths. Shorten only a complete
-- brilliant-cut suffix, preserving the stone, size, quality and count.
function E.fit_pickup(s,n)
    if not s or #s<=n or not s:find('^Подобрать ') or not s:find(' бриллиантовой огранки',1,true) then return s end
    local name,left,right,count=G.gear_marks(s:sub(#'Подобрать '+1))
    local stone,shape=name:match('^(.+) ([^ ]+) бриллиантовой огранки$')
    local cut=shape=='квадратной' and 'кв.' or shape=='круглой' and 'кругл.'
    if not cut or stone:find('["«»]') then return s end
    local function fit(body,verb)
        local base=(verb or 'Подобрать ')..left..body..' '..cut
        for _,suffix in ipairs({' бриллиантовой огранки',' брилл. огранки',' брилл. огр.',' брилл.',' бр.'}) do
            local label=base..suffix..right..count
            if #label<=n then return label end
        end
    end
    local short=stone:gsub('^крупн[^ ]+ ','кр. ')
    local brief=short:gsub('благородный огненный опал$','благор. огн. опал')
    return fit(stone) or fit(short) or fit(brief) or fit(short,'Взять ') or fit(brief,'Взять ') or s
end
local function near(s,n,opt)
    n=n or 54
    if s:find('^Fill ') and opt then
        local label=fill_action(s,opt,n)
        if label then return label end
    end
    local main,dir=s:match('^(.+) %(([^()]+)%)$')
    local d=dir and dirs[G.lower(dir)]
    -- In "Ice Track (NE) (W)" only the last group is the action's
    -- direction. Leave the first group attached to the rail label.
    if d and #dir<=2 and E.rail_end and E.rail_end(main) then d=nil end
    if not d then
        main=s
        local cut,stub=s:match('^(.+) %(([^()]*)%.%.%.$')
        if cut then
            stub=G.lower(stub)
            for _,candidate in ipairs(compass) do
                if G.lower(candidate[1]):sub(1,#stub)==stub or G.lower(candidate[3]):sub(1,#stub)==stub then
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
    local action=paths[main] or E.field_action and E.field_action(main,n-(d and #d[4]+3 or 0),d~=nil)
    local jump=main:match('^Прыгнуть на (.+)$') or main:match('^Jump to the (.+)$')
    local point=jump and E.bearing(jump)
    if point then action='Прыгнуть на '..point end
    local item=main:match('^Get (.+)$') or main:match('^Pick up (.+)$')
        or (main:find('[a-zA-Z]') and main:match('^Подобрать (.+)$'))
    local native_move=main:match('^Переход к (.+)$') or main:match('^Перейти к (.+)$')
    local move=native_move or main:match('^Move to (.+)$') or main:match('^Go to (.+)$')
        or main:match('^Идти на (.+)$')
    local tile=G.field_tile(move or main)
    if item and not item:find('[«»]') then
        item=item:gsub('^an? ',''):gsub('^[Tt]he ','')
        local joined=G.gear_series(item,function(v) return G.gear_phrase(v,4,'your') end)
        local name=G.winter_tile(item) or substance(item) or G.supply_text(item) or item
        if joined then
            action='Подобрать '..joined
        elseif not name:find('[a-zA-Z]') and not name:find("'s ",1,true) then
            action='Подобрать '..G.inflect(name,4)
        elseif G.gear_phrase then
            local label=G.gear_phrase(item,4,'your')
            if label then action='Подобрать '..label end
        end
    elseif move and (tile or native_move and not move:find('[a-zA-Z()«»%[%]]')) then
        -- A capitalised destination can be a saved name. A recognised
        -- tile takes priority. Do not decline an unknown title as gear.
        if not tile and G.cap(move)==move then
            local raw=G.uncap(move)
            if raw~=G.lower(move) then return end
            local item,gender=G.gear_phrase(raw,3,'your')
            if not gender or not item then return end
            action='Перейти к '..item
        else
            local inflect=E.tile_case or G.inflect
            action=E.sound_target and E.sound_target(tile) or 'Перейти к '..inflect(tile or move,3)
        end
    elseif tile then
        -- DF also has a different building labelled "Дерево-дом".
        action=tile=='дерево-дом' and 'Дерево-Дом' or G.cap(tile)
    elseif not action then
        local cmd,who
        for _,entry in ipairs(commands) do
            if main:sub(1,#entry[1])==entry[1] then
                cmd,who=entry,main:sub(#entry[1]+1)
                break
            end
        end
        local detail=cmd and cmd[4] and E.field_inspection and E.field_inspection(who)
        if detail then action=cmd[2]..detail end
        if not action and G.gear_command then action=G.gear_command(main) end
        if not action and cmd then
            local label=G.personal(who,cmd[3],cmd[3]==5) or actor(who,cmd[3])
            if label then
                local prefix=cmd[3]==5 and (label=='мной' or label=='всеми') and 'Поговорить со ' or cmd[2]
                action=prefix..label
            end
        end
    end
    if not action then return end
    local tail=d and ' ('..d[1]..')' or ''
    if #action+#tail>n and d then tail=' ('..d[4]..')' end
    if item then action=E.fit_pickup(action,n-#tail) end
    if item and #action+#tail>n and action:find('^Подобрать ') then
        local name,left,right,count=G.gear_marks(action:sub(#'Подобрать '+1))
        if right~='' or count~='' then
            local room=n-#tail-#left-#right-#count
            local cmd=room>=#'Подобрать '+6 and 'Подобрать ' or 'Взять '
            if room<#cmd+4 then return end
            return cmd..left..clipped(name,room-#cmd)..right..count..tail
        end
    end
    if #action+#tail>n and E.field_suffix then
        local name,marker=E.field_suffix(action,n-#tail)
        action,tail=name,marker..tail
    end
    if #action+#tail>n and n-#tail<4 then return end
    if #action+#tail>n then
        action=action:gsub('^Выбрать приём — ','Приём — '):gsub('^Поговорить с ','Беседа с ')
    end
    return clipped(action,n-#tail)..tail
end
E.near_action=near

local owners={
    His=1,Her=2,Its=3,['Его']=1,['Её']=2,['Ее']=2,
    Your=4,Their=5,My=6,Our=7,['Ваш']=4,['Ваша']=4,['Ваше']=4,['Ваши']=4,['Их']=5,
}
local own={'his','her','its','your','their','my','our'}
local poss={'У него','У неё','У него','У вас','У них','У меня','У нас'}
-- X11677-82 can be translated separately from both the limb and the fluid.
-- Match the older labels too, but only inside a recognised wound.
local flow={}
local function liquid_flow(prep,one,many,...)
    local form={prep,one,many}
    for _,key in ipairs({...}) do flow[key]=form end
end
liquid_flow('С ','капает','капают','dripping','капает','капающий')
liquid_flow('Из ','сочится','сочатся','oozing','сочится','выделение')
liquid_flow('По ','стекает','стекают','running with','running с','стекает','бежит с')
liquid_flow('Из ','брызжет','брызжут','spraying','брызжет','распыление')
liquid_flow('Из ','хлещет','хлещут','gushing','хлещет')
liquid_flow('Из ','бьёт фонтаном','бьют фонтаном','gouting','бьёт фонтаном','засохший')
liquid_flow('Из ','вытекает','вытекают','leaking')
liquid_flow('Из ','бьёт струёй','бьют струёй','spurting')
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
-- The native labels are often singular even when the subject is plural.
-- Reuse the same gendered predicates as the unmodified English sentence.
local native_injury={
    ['ушиблена']='bruised',['сгорел']='burned',['обморожен']='frost-bitten',
    ['расплавлен']='melted',['сварен']='boiled',['покрыт волдырями']='blistered',
    ['вспорот']='cut open',['разбит']='smashed open',['разломан']='broken open',['разорван']='torn open',
}
local hurt={'повреждён','повреждена','повреждено','повреждены'}
-- The health panel assembles predicates from adjective fragments.
-- Inflect the verb for the body part, independently of the owner's sex.
local states={
    frozen={'замёрз','замёрзла','замёрзло','замёрзли'},
    condensed={'сконденсировался','сконденсировалась','сконденсировалось','сконденсировались'},
    rotten={'сгнил','сгнила','сгнило','сгнили'},
    spilled={'выпал','выпала','выпало','выпали'},
}
states['заморожен']=states.frozen
states['сконденсировался']=states.condensed
states['смешан']=states.condensed
states['гнилой']=states.rotten
local swelling={
    swollen='опух',['slightly swollen']='слегка опух',['quite swollen']='заметно опух',
    ['very swollen']='сильно опух',['heavily swollen']='сильно распух',['completely swollen']='распух',
    ['слегка опух']='слегка опух',['раздут']='опух',['слегка распух']='заметно опух',
    ['очень распух']='сильно опух',['сильно распух']='сильно распух',['полностью распух']='распух',
}
for key,stem in pairs(swelling) do
    states[key]={stem,stem..'ла',stem..'ло',stem..'ли'}
    states[stem]=states[key]
end
local function condition(tail,person,compact,label,b,gen)
    if tail=='has a compound fracture' or tail=='have compound fractures' then
        if soft[label:match('([^ ]+)$')] then return end
        local noun=tail=='have compound fractures' and 'открытые переломы ' or 'открытый перелом '
        return (compact and G.cap(noun) or poss[person]..' '..noun)..gen
    end
    if tail=='fractured' then
        local noun=b==4 and 'трещины ' or 'трещина '
        local place=G.combat_limb and G.combat_limb(label,6) or G.inflect(label,6)
        local prep=(place:find('^в[нс]') or place:find('^втор')) and 'во ' or 'в '
        if label=='лоб' then place,prep='лбу','во ' end
        return (compact and G.cap(noun) or poss[person]..' '..noun)..prep..place
    end
    local forms=states[tail]
    if not forms then return end
    local all=tail=='completely swollen' or tail=='полностью распух'
    local pred=forms[b]
    if all then label=({'весь ','вся ','всё ','все '})[b]..label end
    if compact then return G.cap(label)..' '..pred end
    return poss[person]..' '..(all and label..' '..pred or pred..' '..label)
end
-- Match whole sentences, then require a real anatomical subject. In older
-- saves the native translator sometimes translated only the possessive.
local function wound(s,compact)
    local pron,rest=s:match('^([^ ]+) (.+)$')
    local person=owners[pron]
    if not person then return end
    for i in rest:gmatch('() ') do
        local raw=rest:sub(1,i-1)
        local bp=G.d.gear_limb[raw] or raw
        local label,b=body(bp)
        if bp=='лёгкие' then label,b=bp,4 end
        -- Combat also knows unsided limbs and smaller face parts. It
        -- calls body() first, so keep this fallback here, outside body().
        local from_combat=false
        if not label and G.combat_limb then
            label,b=G.combat_limb(bp)
            from_combat=label~=nil
        end
        if label and b and not liquids[label] then
            local tail=rest:sub(i+1):gsub('^is ',''):gsub('^are ',''):gsub('^являются ','')
            local gen=from_combat and G.combat_limb(bp,2) or G.inflect(label,2)
            if tail=='gone' or tail=='missing' or tail=='отсутствует' or tail=='отсутствуют' then
                return (compact and 'Нет ' or poss[person]..' нет ')..gen
            end
            local state=condition(tail,person,compact,label,b,gen)
            if state then return state end
            local verb,what=tail:match('^([^ ]+) (.+)$')
            if verb and not flow[verb] then verb,what=tail:match('^([^ ]+ [^ ]+) (.+)$') end
            local how=flow[verb]
            if how then
                local fluid=substance(what,false,compact)
                if fluid then
                    local part=gen
                    if how[1]=='По ' then part=from_combat and G.combat_limb(bp,3) or G.inflect(label,3) end
                    local action=fluid:find('^слёзы') and how[3] or how[2]
                    return how[1]..part..' '..action..' '..fluid
                end
            end
            local injury=G.d.injury[native_injury[tail] or tail]
            local lead=compact and G.cap(label) or G.cap(G.possessive(own[person],b,1))..' '..label
            local cover=tail:match('^covered in (.+)$') or tail:match('^covered with (.+)$')
                or tail:match('^покрытый with (.+)$')
            if cover then
                local function deposit(v)
                    local title=G.winter_tile(v)
                    if title then return G.inflect(title,5) end
                    local raw=liquids[G.lower(v):gsub('^the ','')]
                    if raw then return G.inflect(raw,5) end
                end
                local layer=G.gear_series(cover,deposit) or deposit(cover)
                if layer then return lead..' '..({'покрыт','покрыта','покрыто','покрыты'})[b]..' '..layer end
            end
            local gender=person<=3 and person or 3
            if not injury and torso[bp] then
                -- A previously rendered predicate may already use the wrong
                -- number ("верх тела рассечены") or the old masculine form.
                for _,pattern in pairs(G.d.injury) do
                    if tail==G.render(pattern,gender,4) or tail==G.render(pattern,gender,1) then
                        injury=pattern break
                    end
                end
            end
            if broken[tail] and soft[label:match('([^ ]+)$')] and hurt[b] then
                return lead..' '..hurt[b]
            end
            if injury then
                local pred=G.render(injury,gender,b)
                if (torso[bp] or from_combat) and not compact then return poss[person]..' '..pred..' '..label end
                return lead..' '..pred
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
