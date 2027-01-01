-- Resolve the names of actors, workshop jobs and supplies that the vanilla
-- report formatter inserts between otherwise translatable text fragments.
return function(G)
local nouns,adjs,tails,terms,types={},{},{},{},{}
local gender={m=1,f=2,n=3,p=4}
local counts,animals,phrases={},{},{}
local function quantity(g,one,many,few,gen)
    local forms={one,few,gen,g}
    phrases[one],phrases[many]=forms,forms
end
-- With two to four, feminine labels use the catalogue plural. Masculine
-- and neuter labels take plural adjectives but a genitive singular noun.
-- Leave any complement following the noun ("с экстрактом") intact.
local function small_count(g,many,pair,gen)
    if g==2 then return many end
    if not pair:find(' ',1,true) then return pair end
    local words,group=G.words(pair,' '),G.words(gen,' ')
    for i,word in ipairs(words) do
        if not word:find('[ое]го$') or not group[i] or not group[i]:find('[ыи]х$') then break end
        words[i]=group[i]
    end
    return table.concat(words,' ')
end
local function countable(one,many,g,pair,gen)
    if one==many then return end
    local a,b=G.cases[one],G.cases[many]
    -- A workshop requests пика (weapon), never пик (mountain peak).
    pair,gen=pair or a and a[2],gen or b and G.gear_case(many,2)
    if not pair or not gen then return end
    if one:find(' ',1,true) or many:find(' ',1,true) then
        if one:find(' или ',1,true) or one:find(' и ',1,true) then return end
        return quantity(g,one,many,small_count(g,many,pair,gen),gen)
    end
    local t={one,pair,gen,g}
    counts[one],counts[many]=t,t
end
local function unpack_rows(path,fn,optional)
    local f,msg=io.open(path,'rb')
    if optional and not f then return false end
    assert(f,msg)
    for line in f:lines() do fn(G.words(line:gsub('\r$',''),'\t')) end
    f:close()
    return true
end
unpack_rows('df-ru/adaptation/names-en.tsv',function(x)
    if x[1] and x[2] then terms[x[1]]=x[2] end
end)
G.register_workshops(terms)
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
countable('комок','комки',1)
countable('кусок','куски',1)
countable('шкура','шкуры',2)
countable('лоскут','лоскуты',1)
countable('рыба','рыбы',2,'рыбы','рыб')
countable('паутина','паутины',2,'паутины','паутин')
unpack_rows('df-ru/agree.txt',function(x)
    if x[1]=='C' then
        animals[x[2]]=gender[x[5]]
    elseif x[1]=='N' then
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
local dependent={['комок']='воска',['кусок']='жира',['лоскут']='ткани'}
-- Labels without a full pair of catalogue entries.
quantity(1,'арбалетный болт','арбалетные болты','арбалетных болта','арбалетных болтов')
quantity(2,'стрела баллисты','стрелы баллисты','стрелы баллисты','стрел баллисты')
quantity(1,'учебный топор','учебные топоры','учебных топора','учебных топоров')
quantity(1,'учебный меч','учебные мечи','учебных меча','учебных мечей')
quantity(3,'учебное копьё','учебные копья','учебных копья','учебных копий')
local sets={'комплект','комплекта','комплектов',1}
local function count_index(amount)
    local last=tonumber(amount:sub(-2))
    local digit=last%10
    return (last>=11 and last<=14 or digit==0 or digit>=5) and 3 or digit==1 and 1 or 2
end
G.fort_count_form=count_index
-- DF can give a plural noun with any count, even 1 or 21. Keep the
-- contents of containers and the source of a material out of agreement.
local function counted(amount,val)
    local words=G.words(val,' ')
    local form=count_index(amount)
    -- One TOOL item is the whole set of rollers for one scroll.
    if val=='валики для свитка' then
        return amount..' '..sets[form]..' валиков для свитка',form==1 and 1 or 3
    end
    local leading={}
    for i,word in ipairs(words) do
        local fixed=i<#words and phrases[table.concat(words,' ',i)]
        local noun=fixed or counts[word]
        if noun then
            if not fixed and words[i+1] and not complements[words[i+1]]
               and dependent[noun[1]]~=words[i+1]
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
            return amount..' '..table.concat(words,' ',1,fixed and i or #words),form==1 and noun[4] or 3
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
    ['powder for casts']='с гипсом для повязок',
    ['powder suitable for cast application']='с гипсовым порошком для повязки',
    ['gypsum plaster powder']='с гипсовым порошком',['milk of lime']='с известковым молоком',
    powder='с порошком',clay='с глиной',oil='с маслом',dye='с красителем',
    flour='с мукой',sugar='с сахаром',salt='с солью',ash='с золой',ashes='с золой',potash='с поташом',
    ['plant oil']='с растительным маслом',syrup='с сиропом',seeds='с семенами',
}
-- Requests name a supply. Elsewhere "ash" can also refer to the tree.
local supplies={
    ash={'зола',2},flour={'мука',2},honey={'мёд',1},plaster={'гипс',1},
    ['plaster powder']={'гипсовый порошок',1},['gypsum plaster']={'гипс',1},
    ['gypsum plaster powder']={'гипсовый порошок',1},
    ['powder for casts']={'гипс для повязок',1},
    ['powder suitable for cast application']={'гипсовый порошок для повязки',1},
    ['squad equipment']={'снаряжение отряда',3},['squad ammunition']={'боеприпасы отряда',4},
    weapons={'оружие',3},webs={'паутина',2},
    ['crossbow bolt']={'арбалетный болт',1},['crossbow bolts']={'арбалетные болты',4},
    ['suture thread']={'нить для наложения швов',2},['suture threads']={'нити для наложения швов',4},
    ['thread for sutures']={'нить для наложения швов',2},['threads for sutures']={'нити для наложения швов',4},
    ['cloth for bandages']={'ткань для перевязок',2},
    ['piece of cloth for bandages']={'лоскут ткани для перевязок',1},
    ['pieces of cloth for bandages']={'лоскуты ткани для перевязок',4},
    oil={'масло',3},['plant oil']={'растительное масло',3},syrup={'сироп',1},
    sugar={'сахар',1},salt={'соль',2},rye={'рожь',2},wheat={'пшеница',2},
    ['longland grass']={'долгоземные травы',4},['quarry bush leaves']={'листья карьерного куста',4},
    ['any stone']={'любой камень',1},['any metal']={'любой металл',1},
    ['any rock']={'любой камень',1},['any wood']={'любая древесина',2},
    ['any cloth']={'любая ткань',2},['any leather']={'любая кожа',2},
    ['any bar']={'любой слиток',1},['any bars']={'любые слитки',4},
    ['any logs']={'любые брёвна',4},['any blocks']={'любые блоки',4},
    ['any thread']={'любая нить',2},['any gem']={'любой самоцвет',1},
    ['non-economic hard boulders']={'обычные твёрдые валуны',4},
    ['empty food storage item']={'пустая ёмкость для еды',2},
    ['empty food storage items']={'пустые ёмкости для еды',4},
    ['empty liquid storage items']={'пустые ёмкости для жидкостей',4},
    ['empty liquid storage item']={'пустая ёмкость для жидкостей',2},
    ['unrotten cookable solid items']={'свежие твёрдые продукты для готовки',4},
    ['unrotten cookable liquid items']={'свежие жидкости для готовки',4},
    ['unrotten brewable plants']={'свежие растения для варки напитков',4},
    ['unrotten brewable fruits']={'свежие плоды для варки напитков',4},
    ['unrotten plants']={'свежие растения',4},['unrotten fruit']={'свежие плоды',4},
    ['unrotten raw fish']={'свежая неразделанная рыба',2},['unrotten meat']={'свежее мясо',3},
    ['unrotten cookable item']={'свежий продукт для готовки',1},
    ['unrotten cookable items']={'свежие продукты для готовки',4},
    ['sand bag']={'мешок с песком',1},['sand bags']={'мешки с песком',4},
    ['wax glob item']={'комок воска',1},['wax glob items']={'комки воска',4},
    ['unrotten renderable fat glob item']={'свежий кусок жира для перетопки',1},
    ['unrotten renderable fat glob items']={'свежие куски жира для перетопки',4},
    ['metal metal bars']={'металлические слитки',4},
    ['milk of lime-containing item']={'ёмкость с известковым молоком',2},
    ['milk of lime-containing items']={'ёмкости с известковым молоком',4},
    -- Same supply labels as the workshop's [Требуется ...] popups.
    ['брёвна']={'брёвна',4},['окно']={'окно',3},['лист']={'лист',1},
    ['переплёт']={'переплёт',1},['валики для свитка']={'валики для свитка',4},
    ['выделанная шкура']={'выделанная шкура',2},
    ['свежая костяная часть тела']={'свежая кость',2},
    ['свежая пригодная для дубления часть тела']={'свежая шкура для дубления',2},
    ['свежее растение для изготовления бумаги']={'свежее растение для бумаги',3},
    ['unrotten bag-processable plant']={'свежее растение для переработки (в мешок)',3},
    ['unrotten bag-processable plants']={'свежие растения для переработки (в мешок)',4},
}
supplies['свежее пригодное для обработки в мешке растение']=supplies['unrotten bag-processable plant']
supplies['свежие пригодные для обработки в мешке растения']=supplies['unrotten bag-processable plants']
supplies['восковой glob предмет']=supplies['wax glob item']
supplies['свежий жировой пригодный для перетопки glob предмет']=supplies['unrotten renderable fat glob item']
supplies['металлические металлические слитки']=supplies['metal metal bars']
supplies['молочный of lime-containing предмет']=supplies['milk of lime-containing item']
supplies['гипсовая штукатурка']=supplies['plaster powder']
-- DF can translate the noun on each side of "of", "with" and
-- "-containing" separately. Reuse the same contents and unit forms.
local function localized_names(source)
    local names={}
    for key,value in pairs(source) do
        local label=supplies[key] and supplies[key][1] or terms[key]
        -- In the material glossary "ashes" is the plural of the tree.
        if label and key~='ashes' then
            names[label]=value
            names[label:gsub('ё','е')]=value
        end
    end
    return names
end
local fillings=localized_names(contents)
fillings['гипсовая штукатурка']=contents['plaster powder']
-- jobitems names vials «флаконы», while agree uses «склянки». Retain
-- either noun when the container and contents were translated separately.
local containers={['флакон']={'флакон',1},['флаконы']={'флаконы',4}}
for _,key in ipairs({'bag','bags','barrel','barrels','bucket','buckets','flask','flasks','jug','jugs','pot','pots','vial','vials'}) do
    local noun=nouns[key]
    if noun then
        containers[noun[1]]=noun
        containers[noun[1]:gsub('ё','е')]=noun
    end
end
local pressed={soap='мыла',ash='золы',potash='поташа',coal='угля',charcoal='древесного угля',coke='кокса'}
local flour={wheat='пшеницы',rye='ржи',barley='ячменя',oat='овса',
    ['cave wheat']='пещерной пшеницы',['longland grass']='долгоземных трав',
    ['whip vine']='хлыстовой лозы'}
local compounds={
    ['pig iron']=true,['nickel silver']=true,['sterling silver']=true,['rose gold']=true,
    ['black bronze']=true,['bismuth bronze']=true,['lay pewter']=true,['fine pewter']=true,
    ['trifle pewter']=true,['clear glass']=true,['green glass']=true,['crystal glass']=true,
    ['raw adamantine']=true,
}
-- The native dictionary sometimes translates just the unit in "bars of
-- iron". Keep the material attached to the unit before counting the stack.
local units_of={
    ['бревно']='log',['брёвна']='logs',['бревна']='logs',
    ['слиток']='bar',['слитки']='bars',['блок']='block',['блоки']='blocks',
}
-- The native formatter can translate the unit, material, or both. Only
-- a known unit disambiguates ash wood from pressed ash in a mixed label.
local bar_material={['зола']='ash'}
for key in pairs(pressed) do
    if terms[key] then bar_material[terms[key]]=key end
end
local function stack(s)
    local material,raw=s:match('^(.+) ([^ ]+)$')
    local unit=units_of[raw] or raw
    local kind=bar_material[material] or material
    if (unit=='bar' or unit=='bars') and pressed[kind]
       or (unit=='log' or unit=='logs') and kind=='ash'
       or units_of[raw] and (compounds[material] or terms[material] and G.cases[terms[material]]) then
        return unit,material
    end
end
local function resource(s)
    local shape,material=s:match('^(.-) of (.+)$')
    if not shape then shape,material=stack(s) end
    shape=units_of[shape] or shape
    local kind=bar_material[material] or material
    if pressed[kind] and (shape=='bar' or shape=='bars') then
        if shape=='bar' then return 'брусок '..pressed[kind],1 end
        return 'бруски '..pressed[kind],4
    end
    if kind=='ash' and (shape=='log' or shape=='logs') then material=kind end
    local grain=s:match('^(.+) flour$')
    if flour[grain] then return 'мука из '..flour[grain],2 end
    if not shape then
        local alloy,item=s:match('^([^ ]+ [^ ]+) (.+)$')
        if compounds[alloy] then shape,material=item,alloy end
    end
    -- In "logs of ash" the name is a tree, not container contents.
    local name=terms[material]
    if material and not name and not material:find('[a-zA-Z]') and (adjs[material] or G.cases[material]) then
        name=material
    end
    if shape=='logs' or shape=='log' then
        if not name then return end
        local noun=nouns[shape]
        return G.material_name(name,noun[1],noun[2]),noun[2]
    end
    -- Resolve alloys before their individual words ("pig iron" is one
    -- material). Only reinterpret an "of" construction for bars/blocks.
    if shape and nouns[shape] and name and
        (compounds[material] or shape:match('^bars?$') or shape:match('^blocks?$')) then
        local noun=nouns[shape]
        if material=='crystal glass' then return noun[1]..' из хрусталя',noun[2] end
        return G.material_name(name,noun[1],noun[2]),noun[2]
    end
    local fill,object=s:match('^(.+)%-bearing ([^ ]+)$')
    if not fill then fill,object=s:match('^(.+)%-containing ([^ ]+)$') end
    local inside=contents[fill] or fillings[fill]
    if inside then
        if object=='items' or object=='предметы' then return 'ёмкости '..inside,4 end
        if object=='item' or object=='предмет' then return 'ёмкость '..inside,2 end
    end
    if not shape then shape,material=s:match('^(.-) containing (.+)$') end
    if not shape then shape,material=s:match('^(.-) with (.+)$') end
    local noun=nouns[shape] or containers[shape]
    inside=contents[material] or fillings[material]
    if noun and inside then
        return noun[1]..' '..inside,noun[2]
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
local old_plant_names={}
local function natural_item(lower,amount,request,measure)
    local bag=lower:match('^(.+) in a bag$') or lower:match('^(.+) в мешке$')
    local label=bag or lower
    local ending=bag and ' в мешке' or ''
    -- Requests for ash concern the powder. A bare item can be the tree.
    if (request or bag) and (label=='ash' or label=='ashes') then
        local n=amount and ' ('..amount..' ед.)' or ''
        return 'зола'..ending..n,2
    end
    local value=terms[label] or old_plant_names[label] or label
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
G.natural_item=natural_item
function G.counted_natural(name,amount)
    if (natural[name] or old_plant_names[name]) and amount:match('^%d+$') then return (natural_item(name,amount)) end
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
-- The item type distinguishes a whole plant from its harvested parts.
local former_crops={
    ['PLANT/бамбарский арахис']='бамбарский земляной орех',
    ['PLANT/вигна']='коровий горох',
    ['PLANT/красная фасоль']='фасоль адзуки',
    ['PLANT/лук']='репчатый лук',
    ['PLANT/полба']='спельта',
    ['PLANT/слоновий амарант']='трёхцветный амарант',
    ['PLANT/слоновьи амаранты']='трёхцветные амаранты',
    ['PLANT/червистые усики']='червеобразные усики',
    ['PLANT/червистый усик']='червеобразный усик',
    ['PLANT_GROWTH/зонтик лука']='зонтик репчатого лука',
    ['PLANT_GROWTH/зонтики лука']='зонтики репчатого лука',
    ['PLANT_GROWTH/кешью-яблоки']='яблоки кешью',
    ['PLANT_GROWTH/кешью-яблоко']='яблоко кешью',
    ['PLANT_GROWTH/лист бамбарского арахиса']='лист бамбарского земляного ореха',
    ['PLANT_GROWTH/лист вигны']='лист коровьего гороха',
    ['PLANT_GROWTH/лист кокосовой пальмы']='пластинка листа кокосовой пальмы',
    ['PLANT_GROWTH/лист красной фасоли']='лист фасоли адзуки',
    ['PLANT_GROWTH/лист лука']='лист репчатого лука',
    ['PLANT_GROWTH/лист полбы']='лист спельты',
    ['PLANT_GROWTH/лист слоновьего амаранта']='лист трёхцветного амаранта',
    ['PLANT_GROWTH/лист финиковой пальмы']='пластинка листа финиковой пальмы',
    ['PLANT_GROWTH/листья бамбарского арахиса']='листья бамбарского земляного ореха',
    ['PLANT_GROWTH/листья вигны']='листья коровьего гороха',
    ['PLANT_GROWTH/листья кокосовой пальмы']='пластинки листа кокосовой пальмы',
    ['PLANT_GROWTH/листья красной фасоли']='листья фасоли адзуки',
    ['PLANT_GROWTH/листья лука']='листья репчатого лука',
    ['PLANT_GROWTH/листья полбы']='листья спельты',
    ['PLANT_GROWTH/листья слоновьего амаранта']='листья трёхцветного амаранта',
    ['PLANT_GROWTH/листья финиковой пальмы']='пластинки листа финиковой пальмы',
    ['PLANT_GROWTH/лук']='репчатый лук',
    ['PLANT_GROWTH/соцветие свёклы']='колосовидное соцветие свёклы',
    ['PLANT_GROWTH/соцветие слоновьего амаранта']='соцветие трёхцветного амаранта',
    ['PLANT_GROWTH/соцветия свёклы']='колосовидные соцветия свёклы',
    ['PLANT_GROWTH/соцветия слоновьего амаранта']='соцветия трёхцветного амаранта',
    ['PLANT_GROWTH/стручки бамбарского арахиса']='стручки бамбарского земляного ореха',
    ['PLANT_GROWTH/стручки вигны']='стручки коровьего гороха',
    ['PLANT_GROWTH/стручки красной фасоли']='стручки фасоли адзуки',
    ['PLANT_GROWTH/стручок бамбарского арахиса']='стручок бамбарского земляного ореха',
    ['PLANT_GROWTH/стручок вигны']='стручок коровьего гороха',
    ['PLANT_GROWTH/стручок красной фасоли']='стручок фасоли адзуки',
    ['PLANT_GROWTH/цветки бамбарского арахиса']='цветки бамбарского земляного ореха',
    ['PLANT_GROWTH/цветки вигны']='цветки коровьего гороха',
    ['PLANT_GROWTH/цветки красной фасоли']='цветки фасоли адзуки',
    ['PLANT_GROWTH/цветок бамбарского арахиса']='цветок бамбарского земляного ореха',
    ['PLANT_GROWTH/цветок вигны']='цветок коровьего гороха',
    ['PLANT_GROWTH/цветок красной фасоли']='цветок фасоли адзуки',
    ['SEEDS/бамбарский арахис']='бамбарский земляной орех',
    ['SEEDS/вигна']='коровий горох',
    ['SEEDS/зерно полбы']='зерно спельты',
    ['SEEDS/зерно слоновьего амаранта']='зерно трёхцветного амаранта',
    ['SEEDS/зёрна полбы']='зёрна спельты',
    ['SEEDS/зёрна слоновьего амаранта']='зёрна трёхцветного амаранта',
    ['SEEDS/красная фасоль']='фасоль адзуки',
    ['SEEDS/семена каперса']='семена каперсника',
    ['SEEDS/семена лука']='семена репчатого лука',
    ['SEEDS/семена ягоды восковницы']='семена восковницы',
    ['SEEDS/семя каперса']='семя каперсника',
    ['SEEDS/семя лука']='семя репчатого лука',
    ['SEEDS/семя ягоды восковницы']='семя восковницы',
}
-- Old inventory reports have no item type. Reuse whole Russian labels
-- whose new meaning is unambiguous. «Лук» can still be a weapon.
for typed,name in pairs(former_crops) do
    local old=typed:match('^[^/]+/(.+)$')
    if old~='лук' and not natural[old] then
        assert(not old_plant_names[old] or old_plant_names[old]==name,old)
        old_plant_names[old]=name
    end
end
function G.harvest_form(kind,raw,n,caption)
    if raw:find('[a-zA-Z]') then
        raw=terms[raw] or raw
    elseif kind then
        raw=former_crops[kind..'/'..raw] or raw
    end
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
-- Reports lack the reaction token available in the workshop. Require a
-- generated Russian name and a known part. Ordinary material + item pairs
-- such as "гранит blocks" and "стальной bar" are not instruments.
local function instrument_piece(name,part)
    local piece=G.order_part(part)
    if not piece then return end
    local known=G.recipe_component(name,piece)
    if known~=nil then return known and piece or nil end
    if not name or not name:match('^[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+$') then return end
    if G.cases[name] or G.modifier[name] or types[name] or adjs[name] then return end
    if not part:find('[a-z]') and part~='плектр' and part~='молоточки' then return end
    return piece
end
local function component_request(s,amount)
    local name,part=s:match('^([^ ]+) (.+)$')
    local piece=instrument_piece(name,part)
    if not piece then return end
    local tail=' для '..G.quoted_instrument(name)
    if not amount then return piece.n..tail,piece.g end
    local p=piece.base or piece
    local i=count_index(amount)
    if p.g==4 then -- bellows
        tail=' '..p.mg..tail
        return amount..' '..sets[i]..tail,i==1 and 1 or 3
    end
    local label=i==1 and p.n or i==2 and small_count(p.g,p.mp,p.gen,p.mg) or p.mg
    return amount..' '..label..tail,i==1 and p.g or 3
end
local function resolve(src,request)
    if not src or #src==0 then return src end
    local s=G.trim(src):gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if not request and not s:find('[a-zA-Z]') then return s end
    local amount=s:match('^(%d+) ')
    local base=s:gsub('^(%d+) ','')
    local lower=G.lower(base)
    local val,g
    if request then
        val,g=component_request(lower,amount)
        if val then return val,g end
    end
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
        -- A complete equipment label can have a multiword plural head
        -- followed by an already declined material. Count only the head.
        if amount and request and lower:find(' из ',1,true) then
            val,g=G.counted_gear(s,1)
            if val then return val,g==4 and 3 or g end
        end
        -- DF can already have translated the two halves independently.
        -- Leave unrelated names and phrases in their original case.
        if request and stack(lower) then val,g=resource(lower) end
        if not val then val,g=G.item_name(base) end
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
-- The manager receives either the complete English line or the already
-- translated prefix followed by an English item and material in parentheses.
function G.condition_item(raw)
    local s=G.lower(raw)
    local label,mat=s:match('^(.+) %(([^()]+)%)$')
    label=label or s
    local available=label:match('^available (.+)$')
    if available then label=available end
    local val=resolve(label,true)
    if mat then val=val..' ('..thing(mat)..')' end
    if val:find('[a-zA-Z]') or val==raw then return end
    if available then return val..' в наличии' end
    return val
end
local function resident(raw)
    local key=G.lower(raw):gsub('^the ',''):gsub('^an? ','')
    local tame=key:match('^(.-) %(tame%)$') or key:match('^(.-) %(приручено%)$')
        or key:match('^(.-) %(ручной%)$')
    if tame then
        local species=tame:gsub('^stray ',''):gsub('^ничей ',''):gsub('^ничья ','')
        local name=terms[species] or G.resident_term(species) or thing(species)
        local gender=animals[name] or G.juvenile_gender(name)
        if gender then
            return G.agree('ручной',gender)..' '..name..(species~=tame and ' без хозяина' or ''),gender
        end
        if not name:find('[a-zA-Z]') then
            return name..(species~=tame and ' (ручн., без хозяина)' or ' (ручн.)')
        end
    end
    local val=G.resident_term(key) or thing(raw)
    if val:find('[A-Za-z]') then
        return G.d.profession[key] or G.d.office[key] or val
    end
    return val,animals[val] or G.juvenile_gender(val)
end
-- Keep the grammatical gender alongside the species. With a tame animal
-- the displayed label may also include the owner status.
function G.report_animal(raw)
    local name,gender=resident(raw)
    if gender and gender~=4 then return name,gender end
end
function G.report_occupation(raw)
    local title=G.position_title(raw) or resident(raw)
    if G.report_role then title=G.report_role(title) or title end
    return title
end
local function actor(raw)
    local src=G.trim(raw)
    local first,last=src:match('^(.+), ([^,]+)$')
    if first and last then
        local title=G.report_occupation(last)
        if not title:find('[a-zA-Z]') then return G.uncap(title)..' '..G.cap(thing(first)) end
        return thing(first)..', '..title
    end
    return G.named_official(src) or resident(src)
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
    -- Older task captions did not distinguish a trigger from a switch.
    -- Keep these aliases in the job slot, including jobs with a status.
    ['Найти объект для подключения механизма']=G.d.fort_activity['seek target for mechanism'],
    ['Найти механизм у цели']=G.d.fort_activity['seek target mechanism'],
    ['Искать переключатель для механизма']=G.d.fort_activity['seek trigger for mechanism'],
    ['Искать механизм для переключателя']=G.d.fort_activity['seek mechanism for trigger'],
    ['Связать постройку с рычагом']=G.d.job['Link a building to trigger'],
    ['Связать постройку с нажимной плитой']=G.d.job['Link a building to pressure plate'],
    ['Потянуть рычаг']=G.d.job['Pull the lever'],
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
local inlays={
    ['finished goods']='готовые изделия',furniture='мебель',ammo='боеприпасы',
    ammunition='боеприпасы',['готовая продукция']='готовые изделия',
    ['готовые изделия']='готовые изделия',['мебель']='мебель',['боеприпасы']='боеприпасы',
}
local decoration={
    gems='самоцветами',['cut gems']='огранёнными самоцветами',['rough gems']='необработанными самоцветами',
    glass='стеклом',['cut glass']='гранёным стеклом',['polished stones']='полированными камнями',
    ['огранённые самоцветы']='огранёнными самоцветами',['гранёное стекло']='гранёным стеклом',
    ['полированные камни']='полированными камнями',['cut green glass']='гранёным зелёным стеклом',
    ['cut clear glass']='гранёным прозрачным стеклом',['cut crystal glass']='гранёным хрусталём',
}
local function craft(src)
    local lower=G.lower(src)
    local object,material=lower:match('^encrust (.+) with (.+)$')
    if not object then object,material=lower:match('^инкрустировать (.+) with (.+)$') end
    if inlays[object] then
        local with=decoration[material]
        if not with then
            local label=thing(material)
            local ins=G.inflect(label,5)
            if not ins:find('[a-zA-Z]') and ins~=label then with=ins end
        end
        if with then return 'Инкрустировать '..inlays[object]..' '..with end
    end
    local blocks=lower:match('^make four (.+ blocks)$') or lower:match('^make 4 (.+ blocks)$')
    if blocks then
        local label=resolve('4 '..blocks,true)
        if not label:find('[a-zA-Z]') then return 'Изготовить '..label end
    end
    local memorial=lower:match('^make (.+slab) %(engrave memorial%)$')
    if memorial then
        local slab=thing(memorial)
        if not slab:find('[a-zA-Z]') then return 'Изготовить '..G.inflect(slab,4)..' с памятной надписью' end
    end
end
-- These are DF's activity status suffixes. A parenthesis elsewhere can
-- denote a filter, a count, a tame animal or part of a customised name.
local duty_status={
    ['cannot individually drill']='нельзя тренироваться в одиночку',
    ['does not exist']='не существует',['improper barracks']='казарма не подходит',
    ['no activity']='нет занятия',['unreachable location']='место недоступно',
    ['invalid location']='неверно указано место',['no archery target']='нет мишени',
    ['improper building']='постройка не подходит',['activity cancelled']='занятие отменено',
    ['no barracks']='нет казармы',['cannot leave site']='не удаётся покинуть поселение',
    ['location no longer in zone']='место теперь за пределами зоны',
    ['no library']='нет библиотеки',['no item']='нет предмета',chained='на цепи',
    ['cannot follow order']='не может выполнить приказ',caged='в клетке',
    ['not in squad']='не состоит в отряде',['no patrol route']='нет маршрута патруля',
    ['no reachable valid target']='нет доступной цели',['no burrow']='нет участка',
    ['invalid order']='неверный приказ',['no temple']='нет храма',
    ['no reachable point on route']='все точки маршрута недоступны',
    ['not following order']='не выполняет приказ',
}
local meetings={
    ['attend parley']='Участвовать в переговорах',
    ['attend meeting']='Присутствовать на встрече',
    ['conduct meeting']='Провести встречу',
}
local translated_status,duty_names={},{}
for _,label in pairs(duty_status) do translated_status[label]=label end
for _,title in pairs(G.d.fort_activity) do duty_names[G.lower(title)]=title end
for _,title in pairs(G.d.job) do duty_names[G.lower(title)]=title end
for _,name in ipairs({'return treasure','read','individual combat drill','train','meditate'}) do
    if terms[name] then
        duty_names[name]=G.cap(terms[name])
        duty_names[terms[name]]=G.cap(terms[name])
    end
end
for key,title in pairs(meetings) do
    duty_names[key]=title
    duty_names[G.lower(title)]=title
end
local function status_text(raw)
    local key=G.lower(raw)
    return duty_status[key] or translated_status[key]
end
local function known_job(src,key)
    local k=G.cap(key)
    return aliases[src] or meetings[key] or aliases[k] or G.d.job[src] or G.d.job[k]
        or G.d.fort_activity[key]
end
local function duty(src)
    if src:sub(-1)~=')' then return end
    local task,suffix=src:match('^(.+) %(([^()]+)%)$')
    if not task then return end
    local label=status_text(suffix)
    if not label then return end
    local key=G.lower(task)
    local title=known_job(task,key) or duty_names[key]
    if title and not title:find('{',1,true) then return title,label end
end
local function job(src)
    if aliases[src] then return aliases[src] end
    src=src:gsub('^[Кк]летка ','Cage '):gsub('^[Цц]епь ','Chain '):gsub('^[Пп]латье ','Dress ')
    local key=G.lower(src)
    local activity=known_job(src,key)
    if activity then return activity end
    local task,status=duty(src)
    if task then return task..' ('..status..')' end
    local k=G.cap(key)
    local ore=key:match('^smelt (.+) ore$')
    if ore and terms[ore] then return 'Переплавить руду ('..terms[ore]..')' end
    if G.report_order then
        local x=G.report_order(src)
        if x then return x end
    end
    -- In the translated workshop caption the component precedes the
    -- instrument. Resolve it before the generic "make <material> <item>".
    local verb,name,part=k:match('^([A-Za-z]+) ([^ ]+) ([a-z][a-z %-]+)$')
    if not verb then
        part,name=k:match('^Изготовить: ([a-z][a-z %-]+) ([^ ]+)$')
        verb='Make'
    end
    if (verb=='Make' or verb=='Forge') and instrument_piece(name,part) then
        return G.music_job(verb..' '..name..' '..part)
    end
    -- On the announcement screen the native hook can translate just the
    -- verb. Keep exact catalogue forms above, then parse the English tail.
    if src:find('[A-Za-z]') then
        local order=src:gsub('^[Ии]зготовить: ','Make '):gsub('^[Кк]овать ','Forge ')
            :gsub('^[Вв]ыковать ','Forge '):gsub('^[Пп]остроить ','Construct ')
        if order~=src then return job(order) end
    end
    local order=craft(src)
    if order then return order end
    local site=k:match('^Construct (.+)$') or k:match('^Build (.+)$')
    if site then
        local building=G.report_structure(site)
        if building then return 'Построить '..G.inflect(building,4) end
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
local bulk={
    weapon='оружия',weapons='оружия',metal='металла',
    ['raw green glass']='сырого зелёного стекла',['raw clear glass']='сырого прозрачного стекла',
    ['raw crystal glass']='сырого хрусталя',
    fuel='топлива',coal='угля',charcoal='древесного угля',coke='кокса',
    ['refined coal']='очищенного угля',water='воды',milk='молока',lye='щёлока',
    oil='масла',sand='песка',clay='глины',dye='красителя',ash='золы',potash='поташа',
    flour='муки',thread='нити',cloth='ткани',yarn='пряжи',soap='мыла',leather='кожи',
    ['plant oil']='растительного масла',plaster='гипса',['gypsum plaster']='гипса',
    ['plaster powder']='гипсового порошка',['gypsum plaster powder']='гипсового порошка',
}
local localized_bulk=localized_names(bulk)
local units={'единица','единицы','единиц',2}
local pieces={'предмет','предмета','предметов',1}
local portions={'порция','порции','порций',2}
local pair_units={'пара','пары','пар',2}
local explicit_measure={
    furniture={pieces,'мебели'},armor={pieces,'доспехов'},footwear={pieces,'обуви'},
    handwear={pieces,'одежды для рук'},legwear={pieces,'одежды для ног'},
    meat={portions,'мяса'},cheese={portions,'сыра'},
    ['catapult parts']={sets,'деталей катапульты'},['ballista parts']={sets,'деталей баллисты'},
    ['bolt thrower parts']={sets,'деталей болтомёта'},
}
for _,name in ipairs({'fuel','coke','refined coal','charcoal','coal','yarn','cloth','metal','weapon','weapons',
                       'raw green glass','raw clear glass','raw crystal glass'}) do
    explicit_measure[name]={units,bulk[name]}
end
-- "Лист" shares its singular with a sheet of paper, but their genitive
-- plurals differ. Keep the English category until its quantity is known.
local harvest={
    leaf={'лист','листа','листьев'},fruit={'плод','плода','плодов'},seeds={'семя','семени','семян'},
    ['leaf or fruit']={'лист или плод','листа или плода','листьев или плодов'},
    ['leaves and fruit']={'предмет из категории «Листья и плоды»','предмета из категории «Листья и плоды»','листьев и плодов'},
}
harvest.leaves,harvest.fruits=harvest.leaf,harvest.fruit
harvest['leaves or fruit']=harvest['leaf or fruit']
-- Only complete labels with a known unit can stand in for an English
-- supply. Other entries may have a different sense (e.g. труба, лист).
local measured_labels={
    [harvest.seeds[1]]='seeds',
    [G.lower(harvest['leaves and fruit'][1])]='leaves and fruit',
    [G.lower(harvest['leaves and fruit'][2])]='leaves and fruit',
}
for name,noun in pairs(nouns) do
    if explicit_measure[name] or name=='seeds' or harvest[name] and name:find(' ',1,true)
       or name:match('^cut .+ glass gems?$') then
        measured_labels[noun[1]]=name
    end
end
-- DF can include the unit itself as part of the nominative label.
for name,entry in pairs(explicit_measure) do
    measured_labels[entry[1][1]..' '..entry[2]]=name
end
local function measured(src)
    local s=G.lower(src)
    local amount,rest=s:match('^(%d+) (.+)$')
    -- DF may supply a complete Russian catalogue label in either number.
    -- Resolve only the exact nominative pair, never a partial match.
    if amount and phrases[rest] then return counted(amount,rest) end
    if amount and measured_labels[rest] then
        rest=measured_labels[rest]
        if rest:match('^cut ') then return G.gem_request(rest,terms,amount) end
    end
    if not amount then
        rest=s:gsub('^a ','')
        if not rest:find('^pair of ') then return end
    end
    local product=harvest[rest]
    if product then
        local form=count_index(amount)
        return amount..' '..product[form],form==1 and rest~='seeds' and 1 or 3
    end
    local paired=amount and src:match('^%d+ [Пп]ара (.+)$')
    local pairs=rest:match('^pairs? of (.+)$')
    local unit=rest:match('^units? of (.+)$') or rest:match('^bars? of (fuel)$') or rest:match('^bars? of (топливо)$')
    local tail,nouns
    local measure=explicit_measure[rest]
    if measure then
        nouns,tail=measure[1],measure[2]
    elseif paired then
        nouns,tail=pair_units,paired
    elseif pairs then
        local item=thing(pairs)
        if not item:find('[a-zA-Z]') then
            tail=G.inflect(item,2):gsub('носок','носков')
            if not amount then return 'пара '..tail,2 end
            nouns=pair_units
        end
    elseif unit and (bulk[unit] or localized_bulk[unit]) then
        tail,nouns=bulk[unit] or localized_bulk[unit],units
    elseif rest:match(' cloth$') then
        local cloth=thing(rest)
        if cloth:match('^ткань ') or cloth=='ткань' then
            tail=cloth:gsub('^ткань','ткани')
            nouns=units
        elseif cloth:match(' ткань$') then
            local gen=G.inflect(cloth,2)
            if gen:match(' ткани$') then tail=gen nouns=units end
        end
    end
    if not tail then return end
    local i=count_index(amount)
    return amount..' '..nouns[i]..' '..tail,i==1 and (nouns[4] or 2) or 3
end
local function separator(list,pos)
    local i,j=list:find(', ',pos,true)
    for _,sep in ipairs({' и ',' или '}) do
        local a,b=list:find(sep,pos,true)
        if a and (not i or a<i) then i,j=a,b end
    end
    return i,j
end
-- The native hook can translate an entire reason before the cancellation
-- reaches us. Keep the aliases local to job reports and workshop objections.
local reasons,required={},{}
for key,text in pairs(G.d.reason) do
    if not key:find('{',1,true) then
        local label=G.uncap(text)
        reasons[G.lower(key)],reasons[G.lower(text)]=label,label
        local item=key:match('^Need (.+)$')
        if item then required[G.lower(item)]=label end
    end
end
local function alias(old,key)
    if G.d.reason[key] then reasons[G.lower(old)]=G.uncap(G.d.reason[key]) end
end
if not unpack_rows('df-ru/adaptation/reason-keys.tsv',function(x) alias(x[1],x[2]) end,true) then
    -- Older installs predate the generated aliases. Preserve their original
    -- cancellation spellings when updating only the display scripts.
    for old,key in pairs({
        ['Нет ребёнка']='No infant',['Ребёнок недоступен']='Infant inaccessible',
        ['Ищет ребёнка']='Seeking Infant',['Место сброса недоступно']='Drop-off inaccessible',
        ['Нет орудия для наказания']='No weapon for execution',
        ['Слишком грустный']='Too sad',['Слишком безумен']='Too insane',
        ['Некого']='No creature',['Нет партий']='No party',['Нет пола']='No floor space',
        ['Потерял кирку']='Lost pick',['Потерял топор']='Lost axe',
        ['На попечении']='In Custody',['Нет ответственных за торговлю']='Not responsible for trade',
        ['Получает пищу']='Getting food',['Получает воду']='Getting water',
        ['Песок закончился']='Sand vanished',['Глина закончилась']='Clay vanished',
        ['В колодце нет ведра']='No bucket at well',['Сдвинут']='Moved',
        ['Нет переключателя']='No trigger',['Нет рычага']='No trigger',
    }) do alias(old,key) end
end
local function need(src,location)
    if src:match('^%d+$') then return end
    local fixed=required[G.lower(src)]
    if fixed then return (location or '')..fixed end
    -- Translate a bill of materials atomically. If one ingredient is
    -- unknown, leave the original reason available to the fallback rules.
    -- A category can itself contain a conjunction ("leaves or fruit").
    local key=G.lower(src):gsub('^%d+ ','')
    local whole=nouns[key] or supplies[key]
    local list=whole and src or src:gsub(', and ',' и '):gsub(', or ',' или '):gsub(' and ',' и '):gsub(' or ',' или ')
    if not whole then
        list=list:gsub('([Ll]eaves) или fruit','%1 or fruit'):gsub('([Ll]eaf) или fruit','%1 or fruit')
            :gsub('([Ll]eaves) и fruit','%1 and fruit')
    end
    local pos,label,g=1,''
    repeat
        local i,j
        if not whole then
            i,j=separator(list,pos)
            -- In «2 листья или плоды и 1 слиток» only the second
            -- conjunction separates ingredients. Check the full label.
            if i and list:sub(i,j)~=', ' then
                local a,b=separator(list,j+1)
                local both=list:sub(pos,a and a-1 or -1):match('^%d+ (.+)$')
                if both and harvest[measured_labels[G.lower(both)]] then i,j=a,b end
            end
        end
        local part=list:sub(pos,i and i-1 or -1)
        local request,gender=measured(part)
        if not request then request,gender=resolve(part,true) end
        if request=='' or request:find('[a-zA-Z]') then return end
        if pos==1 then g=gender or guess(request:gsub(' %(%d+ шт%.%)$','')) end
        label=label..request
        if not i then break end
        local connector=list:sub(i,j)
        if connector~=' или ' then g=src:match('^%d+ ') and 3 or 4 end
        label=label..connector
        pos=j+1
    until pos>#list
    local word=({'нужен ','нужна ','нужно ','нужны '})[g] or 'нужно '
    return (location or '')..word..label
end
local function reason(src,strict)
    -- The hook can already have translated "Needs " as the noun used
    -- on the unit's Needs tab. Only a cancellation expects a verb here.
    src=src:gsub('^[Пп]отребности (.+)$','Needs %1'):gsub('^[Нн]ужно: (.+)$','Needs %1')
        :gsub('^[Нн]ужно на связанном складе: (.+)$','Needs %1 in linked stockpile')
        :gsub('^[Нн]ужно на связанных складах: (.+)$','Needs %1 in linked stockpiles')
        :gsub('^[Nn]eeds?: (.+)$','Needs %1')
    if src=='Ведро full of extraneous material' or src=='ведро full of extraneous material' then src='Bucket full of extraneous material' end
    local key=G.lower(src)
    if reasons[key] then return reasons[key] end
    local suffix=src:match('^%(([^()]+)%)$')
    if suffix then return status_text(suffix) end
    local cause=src:match('^[Ii]nterrupted by (.+)$') or src:match('^[Пп]омеха: (.+)$')
    if cause then
        -- A numbered creature is an individual, not a material and a
        -- quantity. Keep non-actor interruptions on the normal item path.
        local unit=cause:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
        if G.lower(unit):gsub(' %d+$','')=='snow goat' then
            unit='mountain goat'..(unit:match(' %d+$') or '')
        end
        local who=G.combat_fighter(unit) and G.combat_actor(unit,1)
        return 'помеха — '..(who or thing(cause))
    end
    local arg=src:match('^[Nn]eeds? (.+) in linked stockpiles$')
        or src:match('^[Nn]eeds? (.+) на связанных складах$')
    if arg then return need(arg,'на связанных складах ') end
    arg=src:match('^[Nn]eeds? (.+) in linked stockpile$')
        or src:match('^[Nn]eeds? (.+) in a linked stockpile$')
        or src:match('^[Nn]eeds? (.+) на связанном складе$')
    if arg then return need(arg,'на связанном складе ') end
    arg=src:match('^[Nn]eeds? (.+)$')
    if arg then return need(arg) end
    if strict then return end
    if not src:find('[a-zA-Z]') then return G.uncap(src) end
    return terms[key] or duty_status[key]
end
G.report_job=job
G.report_reason=reason
-- The menu already quotes instrument names. A report adds an outer
-- pair around the whole job, just like titles in the book of legends.
function G.quoted_job(title)
    return '«'..title:gsub('«([^«»]+)»','"%1"')..'»'
end
local personal_status={
    ['не состоит в отряде']='вы не состоите в отряде',
    ['не может выполнить приказ']='вы не можете выполнить приказ',
    ['не выполняет приказ']='вы не выполняете приказ',
    ['идёт за едой']='вы идёте за едой',
    ['идёт за водой']='вы идёте за водой',
    ['идёт попить']='вы идёте попить',
    ['идёт спать']='вы идёте спать',
    ['не отвечает за торговлю']='вы не отвечаете за торговлю',
    ['пользуется колодцем']='вы пользуетесь колодцем',
    ['ищет младенца']='вы ищете младенца',
    ['ищет артефакт']='вы ищете артефакт',
    ['уже ведёт существо']='вы уже ведёте существо',
    ['атакует постройку']='вы атакуете постройку',
    ['ловит мелкую живность ради пропитания']='вы ловите мелкую живность ради пропитания',
    ['отдыхает после ранения']='вы отдыхаете после ранения',
    ['занимается опасным существом']='вы занимаетесь опасным существом',
}
local function cancellation(s)
    local label,flag=duty(s)
    if label then return label..' ('..flag..')' end
    -- A translated report may already be split into two sentences. Keep
    -- its actor and job verbatim, and update only a known old reason.
    if s:find('отмен',1,true) then
        local head,why,stop=s:match('^(.- отменяет задание «.-»%. )(.+)([.!])$')
        if not head then head,why,stop=s:match('^(Вы отменяете задание «.-»%. )(.+)([.!])$') end
        if not head then head,why,stop=s:match('^(Задание «.-» отменено%. )(.+)([.!])$') end
        local cause=head and reason(why,true)
        if cause then
            if head:find('^Вы отменяете ') then cause=personal_status[cause] or cause end
            return head..G.cap(cause)..stop
        end
    end
    if s:sub(1,11)=='You cancel ' then s='You cancels '..s:sub(12) end
    local who,doit,why,ending=s:match('^(.-) cancels (.-): (.+)([.!])$')
    if not who then who,doit,why,ending=s:match('^(.-) отменяет задание «(.-)»: (.+)([.!])$') end
    if not who then who,doit,why,ending=s:match('^(Вы) отменяете задание «(.-)»: (.+)([.!])$') end
    if not who and s:find('%)[.!]$') then
        local worker,raw,stop=s:match('^(.+) cancels (.+)([.!])$')
        if worker then
            local task,status=duty(raw)
            if task then who,doit,why,ending=worker,task,status,stop end
        end
    end
    if who then
        -- DF may send "Изготовить: деревянный бочка: Потребности брёвна".
        -- Rejoin a split job only when the complete job exists in the order
        -- catalogue. Colons in ordinary cancellation reasons stay intact.
        local product,rest=why:match('^(.-): (.+)$')
        if product and G.report_order then
            local whole=doit..': '..product
            if G.report_order(whole) or (whole:match('^[Ии]зготовить: ') and product:find('[a-zA-Z]') and job(whole)) then
                doit,why=whole,rest
            end
        end
        local jobtitle,cause=job(doit) or doit,reason(why) or why
        -- With no reaction ID, require a matching part in the same report
        -- before identifying the object of "Assemble" as an instrument.
        local inst=G.lower(doit):match('^assemble ([^ ]+)$')
        if inst and cause:find(' для '..G.quoted_instrument(inst),1,true) then
            jobtitle=G.music_job(doit) or jobtitle
        end
        local player=who=='You' or who=='Вы'
        if player then cause=personal_status[cause] or cause end
        local action=player and 'Вы отменяете' or G.cap(actor(who))..' отменяет'
        local head=action..' задание '..G.quoted_job(jobtitle)..'. '
        -- The narrow journal has space for one line per entry. Use the
        -- short form only for combinations that would exceed its width.
        if #head+#cause+1>119 and why=='Wrong justice state' then
            cause='на этой стадии дела действие недоступно'
        end
        return head..G.cap(cause)..ending
    end
    local task,cause,e=s:match('^(.-) cancelled: (.+)([.!])$')
    if task and (job(task) or reason(cause)) then
        return 'Задание '..G.quoted_job(job(task) or task)..' отменено. '..G.cap(reason(cause) or cause)..e
    end
    local task,who=s:match('^(.+) has been completed by (.+)%.$')
    local title=task and job(task)
    if title then return G.cap(actor(who))..' завершает задание '..G.quoted_job(title)..'.' end
end
G.cancellation=cancellation
return {work_label=job,cancel_cause=reason,thing=thing}
end

