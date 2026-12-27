-- Resolve the names of actors, workshop jobs and supplies that the vanilla
-- report formatter inserts between otherwise translatable text fragments.
return function(G)
local nouns,adjs,tails,terms,types={},{},{},{},{}
local gender={m=1,f=2,n=3,p=4}
local counts={}
local function countable(one,many,g,pair,gen)
    if one==many or (one..many):find(' ',1,true) then return end
    local a,b=G.cases[one],G.cases[many]
    pair,gen=pair or a and a[2],gen or b and b[2]
    if not pair or not gen then return end
    local t={one,pair,gen,g}
    counts[one],counts[many]=t,t
end
local function unpack_rows(path,fn)
    local f=assert(io.open(path,'rb'))
    for line in f:lines() do fn(G.words(line:gsub('\r$',''),'\t')) end
    f:close()
end
unpack_rows('df-ru/adaptation/names-en.tsv',function(x)
    if x[1] and x[2] then terms[x[1]]=x[2] end
end)
unpack_rows('df-ru/jobitems.txt',function(x)
    if x[1]=='N' then
        local g=gender[x[5]] or 1
        local value=x[6]=='1' and x[4] or x[3]
        nouns[x[2]]={value,x[6]=='1' and 4 or g}
        countable(x[3],x[4],g)
        types[x[3]]=g
        if x[4]~=x[3] then types[x[4]]=4 end
    elseif x[1]=='A' then adjs[x[2]]={x[3],x[4],x[5],x[6]}
    elseif x[1]=='P' then tails[x[2]]=x[3] end
end)
countable('брусок','бруски',1)
countable('ёмкость','ёмкости',2,'ёмкости','ёмкостей')
unpack_rows('df-ru/agree.txt',function(x)
    if x[1]=='N' then
        local noun=x[4] and x[4]~='' and x[4] or x[2]
        types[noun]=gender[x[3]] or types[noun]
        nouns[x[2]]={noun,types[noun] or 1}
    elseif x[1]=='M' then
        types[x[2]]=gender[x[5]] or types[x[2]]
        if x[6] and x[6]~='' then adjs[x[2]]={x[6],x[7],x[8],x[9]} end
    elseif x[1]=='A' then
        adjs[x[2]]={x[3],x[4],x[5],x[6]}
    end
end)
-- Weapons, tools and bins have pairs in agree.txt instead of jobitems.
-- Use only explicit plural entries with two known Russian paradigms.
for key,n in pairs(nouns) do
    if n[2]~=4 and key:match('^[a-z%- ]+$') then
        local p=nouns[key..'s'] or nouns[key..'es'] or key:match('y$') and nouns[key:sub(1,-2)..'ies']
        if p and p[2]==4 then countable(n[1],p[1],n[2]) end
    end
end
adjs.free=adjs['свободный']
adjs.available=adjs.free
local modifiers={}
for _,forms in pairs(adjs) do
    for _,word in ipairs(forms) do
        if word~='' then modifiers[word]=forms end
    end
end
local complements={['с']=true,['со']=true,['из']=true,['в']=true,['для']=true}
-- DF can give a plural noun with any count, even 1 or 21. Keep the
-- contents of containers and the source of a material out of agreement.
local function counted(amount,val)
    local words=G.words(val,' ')
    local last=tonumber(amount:sub(-2))
    local digit=last%10
    local form=(last>=11 and last<=14 or digit==0 or digit>=5) and 3 or digit==1 and 1 or 2
    local leading={}
    for i,word in ipairs(words) do
        local noun=counts[word]
        if noun then
            if words[i+1] and not complements[words[i+1]]
               and word~='брусок' and word~='бруски' then return end
            for j,adj in ipairs(leading) do
                local a=adj[form==1 and noun[4] or 4]
                if not a or a=='' then return end
                if form==3 or form==2 and noun[4]~=2 then
                    local plur=G.modifier[a]
                    if not plur or plur[1]~='p' then return end
                    a=plur[3]
                end
                words[j]=a
            end
            words[i]=noun[form]
            return amount..' '..table.concat(words,' '),form==1 and noun[4] or 3
        end
        if not modifiers[word] or i>3 then return end
        leading[i]=modifiers[word]
    end
end
local function guess(w)
    if types[w] or G.gender[w] then return types[w] or G.gender[w] end
    local h=w:match('^[^ ]+') or w
    -- A material entry like «стальной» carries the gender of сталь. In
    -- «стальной слиток» the adjective instead agrees with слиток.
    local mod=G.modifier[h]
    if mod then return gender[mod[1]] end
    if types[h] or G.gender[h] then return types[h] or G.gender[h] end
    if h:match('[ая]$') then return 2 end
    if h:match('[оеё]$') then return 3 end
    if h:match('[иы]$') then return 4 end
    return 1
end
local fiber_plants={
    ['pig tail']='свинохвост',['rope reed']='верёвочный тростник',flax='лён',
    cotton='хлопок',hemp='конопля',ramie='рами',jute='джут',kenaf='кенаф',nettle='крапива',
}
local textiles={cloth='ткань',yarn='пряжа',thread='нить',threads='нити'}
local function fiber(s)
    local src,kind=s:match('^(.+) ([^ ]+)$')
    if not src then return end
    local plant=fiber_plants[src]
    if plant and kind=='seeds' then return 'семена '..G.item_genitive(plant),4 end
    local head=textiles[kind]
    if not head then return end
    local g=kind=='threads' and 4 or 2
    if plant then return G.material_name(plant,head,g),g end
    if src=='plant fiber' or src=='plant fibre' then return head..' из растительных волокон',g end
    if src=='animal hair' then return head..' из шерсти животных',g end
    local animal,material=src:match('^(.+) ([^ ]+)$')
    local what=material=='wool' and 'шерсти' or material=='silk' and 'шёлка'
    if what and terms[animal] then
        local gen=G.item_genitive(terms[animal])
        if gen~=terms[animal] then return head..' из '..what..' '..gen,g end
    end
end
local contents={
    sand='с песком',lye='со щёлоком',milk='с молоком',water='с водой',honey='с мёдом',
    plaster='с гипсом',['plaster powder']='с гипсовым порошком',['gypsum plaster']='с гипсом',
    powder='с порошком',clay='с глиной',oil='с маслом',dye='с красителем',
    flour='с мукой',sugar='с сахаром',salt='с солью',ash='с золой',ashes='с золой',potash='с поташом',
    ['plant oil']='с растительным маслом',syrup='с сиропом',seeds='с семенами',
}
-- Requests name a supply. Elsewhere "ash" can also refer to the tree.
local supplies={
    ash={'зола',2},flour={'мука',2},honey={'мёд',1},plaster={'гипс',1},
    ['plaster powder']={'гипсовый порошок',1},['gypsum plaster']={'гипс',1},
    oil={'масло',3},['plant oil']={'растительное масло',3},syrup={'сироп',1},
    sugar={'сахар',1},salt={'соль',2},rye={'рожь',2},wheat={'пшеница',2},
    ['longland grass']={'долгоземные травы',4},['quarry bush leaves']={'листья карьерного куста',4},
    ['any stone']={'любой камень',1},['any metal']={'любой металл',1},
    ['unrotten cookable item']={'свежий продукт для готовки',1},
    ['unrotten cookable items']={'свежие продукты для готовки',4},
}
local pressed={soap='мыла',ash='золы',potash='поташа',coal='угля'}
local flour={wheat='пшеницы',rye='ржи',barley='ячменя',oat='овса',
    ['cave wheat']='пещерной пшеницы',['longland grass']='долгоземных трав',
    ['whip vine']='хлыстовой лозы'}
local compounds={
    ['pig iron']=true,['nickel silver']=true,['sterling silver']=true,['rose gold']=true,
    ['black bronze']=true,['bismuth bronze']=true,['lay pewter']=true,['fine pewter']=true,
    ['trifle pewter']=true,['clear glass']=true,['green glass']=true,['crystal glass']=true,
    ['raw adamantine']=true,
}
local function resource(s)
    local shape,material=s:match('^(.-) of (.+)$')
    local bar,kind=shape,material
    if not shape then kind,bar=s:match('^(.-) (bars?)$') end
    if pressed[kind] and (bar=='bar' or bar=='bars') then
        if bar=='bar' then return 'брусок '..pressed[kind],1 end
        return 'бруски '..pressed[kind],4
    end
    local grain=s:match('^(.+) flour$')
    if flour[grain] then return 'мука из '..flour[grain],2 end
    if not shape then
        local alloy,item=s:match('^([^ ]+ [^ ]+) (.+)$')
        if compounds[alloy] then shape,material=item,alloy end
    end
    -- In "logs of ash" the name is a tree, not container contents.
    if shape=='logs' or shape=='log' then
        if not terms[material] then return end
        local noun=nouns[shape]
        return G.material_name(terms[material],noun[1],noun[2]),noun[2]
    end
    -- Resolve alloys before their individual words ("pig iron" is one
    -- material). Only reinterpret an "of" construction for bars/blocks.
    if shape and nouns[shape] and terms[material] and
        (compounds[material] or shape:match('^bars?$') or shape:match('^blocks?$')) then
        local noun=nouns[shape]
        if material=='crystal glass' then return noun[1]..' из хрусталя',noun[2] end
        return G.material_name(terms[material],noun[1],noun[2]),noun[2]
    end
    local fill=s:match('^(.+)%-bearing items?$') or s:match('^(.+)%-containing items?$')
    if fill and contents[fill] then
        if s:sub(-1)=='s' then return 'ёмкости '..contents[fill],4 end
        return 'ёмкость '..contents[fill],2
    end
    if not shape then shape,material=s:match('^(.-) containing (.+)$') end
    if not shape then shape,material=s:match('^(.-) with (.+)$') end
    if shape and contents[material] and nouns[shape] then
        local noun=nouns[shape]
        return noun[1]..' '..contents[material],noun[2]
    end
    return fiber(s)
end
local function part(s)
    if nouns[s] then return nouns[s][1],nouns[s][2] end
    if terms[s] then return terms[s],guess(terms[s]) end
    if G.item_name then
        local item,g=G.item_name(s)
        if item then return item,g end
    end
    if not s:find('[a-zA-Z]') then return s,guess(s) end
end
local function attribute(s,v,g)
    if not v then return end
    local label=adjs[s] or adjs[terms[s]]
    local a=label and label[g] or nil
    if a and a~='' then
        if a:find(' для ',1,true) or a:find(' на ',1,true) then return v..' '..a end
        return a..' '..v
    end
    if tails[s] then return v..' '..tails[s] end
    if terms[s] then s=terms[s] end
    if not s:find('[a-zA-Z]') and G.item_name then
        local ru=G.item_name(s..' '..v)
        if ru then return ru end
    end
    if not s:find('[a-zA-Z]') and G.cases[s] then return v..' из '..G.inflect(s,2) end
end
local function build(src,step)
    if step>5 then return end
    local in_bag=src:match('^(.+) in a bag$')
    if in_bag then
        local x,g=build(in_bag,step+1)
        if x then return x..' в мешке',g end
    end
    local supply,kind=resource(src)
    if supply then return supply,kind end
    local found,g=part(src)
    if found then return found,g end
    for i=1,#src do
        if src:sub(i,i)==' ' then
            local prefix,rest=src:sub(1,i-1),src:sub(i+1)
            if adjs[prefix] or tails[prefix] or adjs[terms[prefix]] or terms[prefix] and G.cases[terms[prefix]] then
                local val,gender=build(rest,step+1)
                local text=attribute(prefix,val,gender)
                if text then return text,gender end
            end
        end
    end
end
-- Exact whole-item labels only. The same English input can stand for one
-- or several fruits; the number in the report chooses the Russian form.
local natural={}
for code,g in pairs(gender) do
    for one,many in pairs(G.d['natural_'..code] or {}) do
        local pair={one=one,many=many,g=g}
        natural[one],natural[many]=pair,pair
    end
end
local function few(pair)
    local many=pair.many
    if many:match('^образцы ') then return (many:gsub('^образцы ','образца ')) end
    if many:match('^кристаллы ') then return (many:gsub('^кристаллы ','кристалла ')) end
    local a,b=G.words(pair.one,' '),G.words(many,' ')
    local head=#a
    while head>1 and a[head]==b[head] do head=head-1 end
    local words=G.words(G.inflect(pair.one,2),' ')
    if head>1 then
        local prefix=pair.g==2 and b or G.words(G.inflect(many,2),' ')
        for i=1,head-1 do words[i]=prefix[i] end
    end
    return table.concat(words,' ')
end
-- Count the object named by the source: blueberry bushes and their
-- berries share a Russian material name, but have different units.
local natural_units={
    ['растение']={'растение','растения','растений',3},
    ['дерево']={'дерево','дерева','деревьев',3},
    ['куст']={'куст','куста','кустов',1},
    ['кочан']={'кочан','кочана','кочанов',1},
    ['ягода']={'ягода','ягоды','ягод',2},
    ['плод']={'плод','плода','плодов',1},
    ['орех']={'орех','ореха','орехов',1},
    ['зерно']={'зерно','зерна','зёрен',3},
    ['боб']={'боб','боба','бобов',1},
    ['горошина нута']={'горошина','горошины','горошин',2},
    ['фасолина']={'фасолина','фасолины','фасолин',2,true},
    ['луковица']={'луковица','луковицы','луковиц',2,true},
    ['виноградина']={'виноградина','виноградины','виноградин',2,true},
    ['горошина']={'горошина','горошины','горошин',2,true},
    ['порция']={'порция','порции','порций',2},
    ['семя']={'семя','семени','семян',3},
    ['клочок']={'клочок','клочка','клочков',1},
}
local unit_names=G.d.natural_unit or {}
local function natural_item(lower,amount,request,measure)
    local bag=lower:match('^(.+) in a bag$') or lower:match('^(.+) в мешке$')
    local label=bag or lower
    local ending=bag and ' в мешке' or ''
    -- Requests for ash concern the powder. A bare item can be the tree.
    if (request or bag) and (label=='ash' or label=='ashes') then
        local n=amount and ' ('..amount..' ед.)' or ''
        return 'зола'..ending..n,2
    end
    local value=terms[label] or label
    -- «Лук» also names a weapon. Keep its existing item/count parser
    -- unless the input explicitly identifies the vegetable.
    local unit=natural_units[measure or unit_names[label]]
    if value=='лук' and not unit and not (bag and label=='лук') then return end
    local pair=natural[value]
    if not pair then return end
    if not amount then
        return value..ending,value==pair.one and pair.g or 4
    end
    local n=tonumber(amount:sub(-2))
    local digit=n%10
    local single=digit==1 and n~=11
    local small=digit>=2 and digit<=4 and not (n>=12 and n<=14)
    if unit then
        local noun=unit[single and 1 or small and 2 or 3]
        if not unit[5] then noun=noun..' '..G.inflect(pair.one,2) end
        return amount..' '..noun..ending,single and unit[4] or 3
    end
    if single then
        local unit=pair.many:match('^образцы (.+)$')
        if unit then return amount..' образец '..unit..ending,1 end
        unit=pair.many:match('^кристаллы (.+)$')
        if unit then return amount..' кристалл '..unit..ending,1 end
        value=pair.one
    elseif pair.one==pair.many then
        if G.inflect(value,2)~=value then
            return value..ending..' ('..amount..' ед.)',pair.g
        end
    elseif small then
        pair.few=pair.few or few(pair)
        value=pair.few
    else
        value=G.inflect(pair.many,2)
    end
    return amount..' '..value..ending,single and pair.g or 3
end
-- Item sheets can contain the same count and plant name without
-- the English request prefix. Do not treat free text as a material.
function G.counted_natural(name,amount)
    if natural[name] and amount:match('^%d+$') then return (natural_item(name,amount)) end
end
-- Physical items have a known category. A plant, a seed and a fruit can
-- all be rendered with the same Russian word by the native executable.
local crop_names={}
for key,many in pairs(G.d.harvest or {}) do
    local kind=key:match('^([^/]+)/')
    local pair=natural[many]
    if pair then
        local list=crop_names[kind] or {}
        list[pair.one],list[many]=pair,pair
        crop_names[kind]=list
    end
end
local measures=G.d.harvest_unit or {}
local plural_units={
    ['дерево']='деревья',['куст']='кусты',['кочан']='кочаны',['плод']='плоды',
    ['орех']='орехи',['зерно']='зёрна',['боб']='бобы',['семя']='семена',['клочок']='клочки',
}
function G.harvest_form(kind,raw,n,caption)
    local pair=crop_names[kind] and crop_names[kind][raw]
    if not pair or not n or n<1 or n%1~=0 then return end
    local measure=measures[kind..'/'..pair.many]
    if n>1 and not caption then
        return (natural_item(raw,tostring(n),false,measure))
    end
    local unit=natural_units[measure]
    -- Preserve the simple name of a crop that has no separate fruit
    -- with the same name. The count still refers to individual plants.
    if unit and measure~='порция' and measure~='клочок' and
        (measure~='растение' or crop_names.SEEDS[raw] or crop_names.PLANT_GROWTH[raw]) then
        local name=n==1 and unit[1] or plural_units[measure] or unit[2]
        return unit[5] and name or name..' '..G.inflect(pair.one,2)
    end
    return n==1 and pair.one or pair.many
end
local function resolve(src,request)
    if not src or #src==0 then return src end
    local s=G.trim(src):gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if not request and not s:find('[a-zA-Z]') then return s end
    local amount=s:match('^(%d+) ')
    local base=s:gsub('^(%d+) ','')
    local lower=G.lower(base)
    local val,g
    if amount or not supplies[lower] then
        val,g=G.gem_request(lower,terms,amount)
        if val then return val,g end
    end
    if amount or request and not supplies[lower] then
        val,g=natural_item(lower,amount,request)
        if val then return val,g end
    end
    if request and supplies[lower] then val,g=supplies[lower][1],supplies[lower][2]
    elseif not base:find('[a-zA-Z]') then
        -- DF can already have translated the two halves independently.
        -- Leave unrelated names and phrases in their original case.
        val,g=G.item_name(base)
        -- A counted phrase can already be inflected ("2 ведра с водой",
        -- "5 блоков"). Preserve it unless we know a nominative item form.
        if not val and amount and request then
            local head=base:match('^[^ ]+')
            if not (G.modifier[head] or types[head] or G.gender[head]) then return s,3 end
        end
        if not val then val=base end
    else val,g=build(lower,1) end
    if not val then
        local stem,job=s:match('^(.+), (.+)$')
        if stem and not stem:find('[a-zA-Z]') and terms[G.lower(job)] then
            val=stem..', '..terms[G.lower(job)]
        end
    end
    if val then
        if amount and request then
            local label,agreement=counted(amount,val)
            if label then return label,agreement end
        end
        if amount then val=val..' ('..amount..' шт.)' end
        return val,g
    end
    return s
end
local function thing(src)
    return (resolve(src))
end
G.thing=thing
local function actor(raw)
    local src=G.trim(raw)
    local first,last=src:match('^(.+), ([^,]+)$')
    if first and last then
        local title=thing(last)
        if G.report_role then title=G.report_role(title) or title end
        if not title:find('[a-zA-Z]') then return G.uncap(title)..' '..G.cap(thing(first)) end
        return thing(first)..', '..title
    end
    return thing(src)
end
G.report_actor=actor
local aliases={
    ['гладкий пол']=G.d.job['Smooth floor'],['гладкая стена']=G.d.job['Smooth wall'],
    ['платье wound']=G.d.job['Dress wound'],['клетка small animal']=G.d.job['Cage small animal'],
    ['Make bed']='Изготовить кровать',['Make a bed']='Изготовить кровать',['Make ash']='Получить золу',
    ['Make potash']='Получить поташ',['Make soap']='Сварить мыло',['Make leather armor']='Сшить кожаные доспехи',
    ['Make rock crafts']='Сделать поделки из камня',['Make stone crafts']='Сделать поделки из камня',
    ['Prepare meal']='Приготовить еду',['Smooth stone']='Сгладить камень',
    ['Collect sand']='Набрать песок',['Collect clay']='Собрать глину',
}
local verbs={
    {'Make ','Изготовить '},{'Construct ','Построить '},{'Forge ','Выковать '},{'Smelt ','Переплавить '},
    {'Mill ','Размолоть '},{'Process ','Обработать '},{'Milk ','Подоить '},{'Shear ','Остричь '},
    {'Interrogate ','Допросить '},{'Release ','Отпустить '},{'Cage ','Посадить в клетку '},
    {'Slaughter ','Забить '},{'Geld ','Кастрировать '},{'Tame ','Приручить '},{'Chain ','Привязать '},
    {'Cut ','Огранить '},{'Polish ','Отполировать '},{'Mint ','Отчеканить '},{'Train ','Обучить '},
    {'Assemble ','Собрать '},{'Tint ','Подкрасить '},{'Mix ','Смешать '},{'Sew ','Сшить '},
    {'Build ','Построить '},{'Collect ','Собрать '},{'Catch ','Поймать '},{'Prepare ','Приготовить '},
    {'Store ','Убрать '},{'Weave ','Соткать '},{'Gather ','Собрать '},{'Destroy ','Снести '},
    {'Hunt ','Поймать '},{'Extract from ','Получить экстракт из ',2},{'Bait trap with ','Положить в ловушку '},
    {'Encrust ','Инкрустировать '},{'Stud with ','Отделать ',5},{'Decorate with ','Украсить ',5},
    {'Pen/pasture ','Перевести в загон '},{'Pit/pond ','Отправить в яму или пруд '},{'Handle ','Ухаживать за ',5},
}
local function job(src)
    if aliases[src] then return aliases[src] end
    src=src:gsub('^[Кк]летка ','Cage '):gsub('^[Цц]епь ','Chain '):gsub('^[Пп]латье ','Dress ')
    local k=G.cap(G.lower(src))
    if aliases[k] then return aliases[k] end
    if G.d.job[src] or G.d.job[k] then return G.d.job[src] or G.d.job[k] end
    local ore=G.lower(src):match('^smelt (.+) ore$')
    if ore and terms[ore] then return 'Переплавить руду ('..terms[ore]..')' end
    if G.report_order then
        local x=G.report_order(src)
        if x then return x end
    end
    if not src:find('[a-zA-Z]') then return src end
    for _,q in ipairs(verbs) do
        if k:sub(1,#q[1])==q[1] then
            local label=thing(src:sub(#q[1]+1))
            if label and not label:find('[a-zA-Z]') then return q[2]..G.inflect(label,q[3] or 4) end
        end
    end
    if terms[G.lower(src)] then return G.cap(terms[G.lower(src)]) end
end
local function need(src,linked)
    local request,g=resolve(src,true)
    if request:find('[a-zA-Z]') then return end
    g=g or guess(request:gsub(' %(%d+ шт%.%)$',''))
    local word=({'нужен ','нужна ','нужно ','нужны '})[g] or 'нужно '
    return (linked and 'на связанном складе ' or '')..word..request
end
local function reason(src)
    -- The hook can already have translated "Needs " as the noun used
    -- on the unit's Needs tab. Only a cancellation expects a verb here.
    src=src:gsub('^[Пп]отребности (.+)$','Needs %1')
    if src=='Ведро full of extraneous material' or src=='ведро full of extraneous material' then src='Bucket full of extraneous material' end
    local t=G.d.reason[src] or G.d.reason[G.cap(G.lower(src))]
    if t then return G.uncap(t) end
    local thing1=src:match('^[Ii]nterrupted by (.+)$')
    if thing1 then return 'помеха — '..thing(thing1) end
    local arg=src:match('^[Nn]eeds? (.+) in linked stockpile$')
    if arg then return need(arg,true) end
    arg=src:match('^[Nn]eeds? (.+)$')
    if arg then return need(arg) end
    if not src:find('[a-zA-Z]') then return G.uncap(src) end
    local k=terms[G.lower(src)]
    if k then return k end
end
G.report_job=job
G.report_reason=reason
local function cancellation(s)
    if s:sub(1,11)=='You cancel ' then s='You cancels '..s:sub(12) end
    local who,doit,why,ending=s:match('^(.-) cancels (.-): (.+)([.!])$')
    if not who then who,doit,why,ending=s:match('^(.-) отменяет задание «(.-)»: (.+)([.!])$') end
    if who then
        -- DF may send "Изготовить: деревянный бочка: Потребности брёвна".
        -- Rejoin a split job only when the complete job exists in the order
        -- catalogue. Colons in ordinary cancellation reasons stay intact.
        local product,rest=why:match('^(.-): (.+)$')
        if product and G.report_order then
            local whole=doit..': '..product
            if G.report_order(whole) then doit,why=whole,rest end
        end
        local jobtitle,cause=job(doit) or doit,reason(why) or why
        if who=='You' or who=='Вы' then return 'Вы отменяете задание «'..jobtitle..'». '..G.cap(cause)..ending end
        return G.cap(actor(who))..' отменяет задание «'..jobtitle..'». '..G.cap(cause)..ending
    end
    local task,cause,e=s:match('^(.-) cancelled: (.+)([.!])$')
    if task and (job(task) or reason(cause)) then
        return 'Задание «'..(job(task) or task)..'» отменено. '..G.cap(reason(cause) or cause)..e
    end
    local task,who=s:match('^(.+) has been completed by (.+)%.$')
    if task and job(task) then return G.cap(actor(who))..' завершает задание «'..job(task)..'».' end
end
G.cancellation=cancellation
return {work_label=job,cancel_cause=reason,thing=thing}
end

