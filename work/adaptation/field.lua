-- Adventure reports, terrain labels and choice panels. Never change ids, selection or timing.
return function(G)
-- The world map has intermediate bearings beyond the eight adjacent tiles.
-- Do not use these for short movement-menu suffixes or single-cell jumps.
local distant={}
for _,row in ipairs({
    {'north-northwest','nnw','северо-северо-запад','ссз'},
    {'north-northeast','nne','северо-северо-восток','ссв'},
    {'west-southwest','wsw','западо-юго-запад','зюз'},
    {'west-northwest','wnw','западо-северо-запад','зсз'},
    {'east-northeast','ene','восток-северо-восток','всв'},
    {'east-southeast','ese','восток-юго-восток','вюв'},
    {'south-southwest','ssw','юго-юго-запад','ююз'},
    {'south-southeast','sse','юго-юго-восток','ююв'},
}) do
    for _,word in ipairs(row) do distant[word]=row[3] end
    distant[row[3]..'а'],distant[row[3]..'е']=row[3],row[3]
end
-- Only inflect a word after identifying its role in the complete sentence.
local function compass(raw,role)
    if not raw then return end
    local side=G.encounters.bearing(raw) or distant[G.lower(raw)]
    if not side then return end
    if role=='from' then return 'с '..side..'а' end
    if role=='at' then return 'на '..side..'е' end
    if role=='toward' then return 'к '..side..'у' end
    return 'на '..side
end

local winds={
    ['strong breeze']='свежий ветер',['gentle breeze']='лёгкий ветерок',
    ['heavy wind']='сильный ветер',['mighty wind']='мощный ветер',
    ['light breeze']='лёгкий ветерок',['strong wind']='сильный ветер',
    ['ветерок']='свежий ветер',['легкий ветерок']='лёгкий ветерок',
}
local function wind(text)
    local what,side=text:match('^(.+) blowing from the (.+)$')
    if not what then what,side=text:match('^(.+) дует с (.+)$') end
    local key=G.lower(what or text)
    local name=winds[key]
    if not name then
        for _,ru in pairs(winds) do if key==ru then name=ru break end end
    end
    if not name then return end
    if not side then return 'Дует '..name end
    local origin=compass(side,'from')
    if origin then return G.cap(origin)..' дует '..name end
end

local lights={
    sun='Солнце',moon='Луна',['full moon']='Полная луна',['new moon']='Луна в фазе новолуния',
}
for key,label in pairs(G.d.sky_phase) do lights[key]=G.cap(label) end
local phases={
    ['растущая луна']='waxing gibbous moon',['убывающая луна']='waning gibbous moon',
    ['солнце']='sun',['луна']='moon',['полная луна']='full moon',['новолунье']='new moon',['новолуние']='new moon',
    ['растущий серп луны']='waxing crescent moon',['убывающий серп луны']='waning crescent moon',
    ['растущий полумесяц']='waxing half moon',['убывающий полумесяц']='waning half moon',
    ['почти полная луна']='waxing gibbous moon',['луна после полнолуния']='waning gibbous moon',
}
for phase,english in pairs(phases) do
    local name=lights[english]
    lights[phase], lights[G.lower(name)]=name,name
end
local longest=0
for label in pairs(lights) do longest=math.max(longest,#label) end
-- DF can replace " is rising" as a unit, including its verb. Require an
-- exact subject before interpreting the remaining words as its position.
local function light_source(text)
    if not (text:find('moon',1,true) or text:find('sun',1,true) or text:find('^Солнце ')
            or text:find('лун',1,true) or text:find('месяц',1,true) or text:find('^Луна ')) then return end
    local phrase=text:gsub('^[Tt]he ',''):gsub('^[Aa] ','')
    local name,start
    for cut in phrase:gmatch('() ') do
        if cut>longest+1 then break end
        local known=lights[G.lower(phrase:sub(1,cut-1))]
        if known then name,start=known,cut+1 end
    end
    if name then return name,(phrase:sub(start):gsub('^is ','')) end
end
local skies={eastern='east',western='west',['восточный']='east',['западный']='west'}
local heights={['']='',high='высоко ',low='низко ',['высоко']='высоко ',['низко']='низко '}
local function position(raw,sun)
    if sun and raw=='в зените' then return raw end
    if raw=='directly above you' or raw=='прямо над вами' then
        return sun and 'в зените' or 'прямо над вами'
    end
    local state,where=raw:match('^(.-)to the (.+)$')
    if not where then state,where=raw:match('^(.-)in the (.+)$') end
    if not where then state,where=raw:match('^(.-)на (.+)$') end
    state=(state or raw):gsub(' $','')
    local motion
    if state=='rising' or state=='встает' or state=='встаёт' or state=='восходит' then motion='восходит'
    elseif state=='setting' or state=='садится' or state=='заходит' then
        motion=sun and 'садится' or 'заходит'
    end
    if not where then return motion end
    local sky=where:match('^(.-) sky$') or where:match('^(.-) небо$')
    local side=compass(sky and skies[sky] or where,'at')
    if not side then return end
    if motion then return motion..' '..side end
    if heights[state] then return heights[state]..side end
end

local weather={
    ['The sky is alive with vortices of purple light and dark, boiling clouds']=
        'В небе клубятся тёмные тучи и кружатся вихри пурпурного света',
    ['The area gives off a sickly light']='Всё вокруг излучает мертвенный свет',
    ['The stars are out']='На небе видны звёзды',
    ['Fog enshrouds the area']='Всё вокруг окутано туманом',
    ['There is a heavy blanket of fog enveloping everything']='Густой туман скрывает всё вокруг',
    ['The temperature is as it has been and always will be']='Температура здесь никогда не меняется',
    ['Being dead is cold and clammy']='Мёртвым холодно и сыро',
    ['It is burning']='Обжигающий жар',
    ['The temperature cannot be judged']='Невозможно определить температуру',
    ['It is hot']='Жарко',['It is cold']='Очень холодно',
    ['The sky is clear']='Небо ясное',['The sky above you is clear']='Над вами ясное небо',
    ['It is raining lightly']='Идёт мелкий дождь',
}
-- Complete location phrases only. A temperature attached to an object
-- or a reference to a named location does not describe the weather.
for original,ru in pairs({
    ['It is deathly cold']='смертельный мороз',['It is below freezing']='температура ниже нуля',
    ['It is freezing']='морозно',['It is cold']='холодно',['It is cool']='прохладно',
    ['It is warm']='тепло',['It is hot']='жарко',['It is scorching']='палящий жар',
    ['It is windy']='ветрено',['It is snowing']='идёт снег',['It is raining']='идёт дождь',
    ['It is raining heavily']='идёт сильный дождь',['It is snowing heavily']='идёт сильный снег',
    ['It is raining lightly']='идёт мелкий дождь',['It is snowing lightly']='идёт лёгкий снег',
    ['There is no wind']='безветренно',
    ['There is fog']='туман',['There is thick fog']='густой туман',
    ['There is a mist']='дымка',['There is a thin mist']='лёгкая дымка',
}) do
    weather[original..' here']='Здесь '..ru
    weather[original..' outside']='Снаружи '..ru
    -- The weather prefix can be translated before the intensity and location.
    local native=original:gsub('^It is raining','Идёт дождь'):gsub('^It is snowing','Идёт снег')
    if native~=original then
        weather[native..' here']=weather[original..' here']
        weather[native..' outside']=weather[original..' outside']
        if native:find('[a-z]') then weather[native]=G.cap(ru) end
    end
end
local daylight={dawn='рассветает',day='сейчас день',sunset='солнце садится',night='сейчас ночь'}
local falling={
    snow='идёт снег',rain='идёт дождь',hail='сыплется град',ash='сыплется пепел',blood='льётся кровь',
    ['снег']='идёт снег',['дождь']='идёт дождь',['град']='сыплется град',
    ['пепел']='сыплется пепел',['ясень']='сыплется пепел',['зола']='сыплется пепел',
    ['кровь']='льётся кровь',['осадки']='идёт дождь',
}
for _,row in ipairs({
    {'dust','пыль','сыплется'},{'soot','сажа','сыплется'},{'sand','песок','сыплется'},
    {'filth','нечистоты','сыплются'},{'slime','слизь','капает'},
    {'mud','грязь','льётся'},{'water','вода','льётся'},{'vomit','рвота','льётся'},
}) do
    local phrase=row[3]..' '..row[2]
    falling[row[1]],falling[row[2]]=phrase,phrase
end
local rain_forms={blood='Идёт кровавый дождь',mud='Идёт грязевой дождь',slime='Идёт дождь из слизи'}
local cloud_forms={dust='пыли',ash='пепла',blood='крови',smoke='дыма',mist='тумана',steam='пара',snow='снега',
    sand='песка',miasma='миазмов',vapor='пара'}
local matter={['пыль']='dust',['пепел']='ash',['зола']='ash',['кровь']='blood',['дым']='smoke',
    ['туман']='mist',['дымка']='mist',['пар']='steam',['снег']='snow',['грязь']='mud',['слизь']='slime',
    ['ясень']='ash',['песок']='sand',['миазмы']='miasma'}
local function precipitation(text)
    local rain=text:match('^It is raining (.+)$') or text:match('^Идёт дождь (.+)$')
    local snow=text:match('^It is snowing (.+)$') or text:match('^Идёт снег (.+)$')
    local cloud=text:match('^A cloud of (.+) has drifted nearby$')
        or text:match('^Облако из (.+) has drifted nearby$')
    if not (rain or snow or cloud) then return end
    local substance=G.lower(rain or snow or cloud)
    local key=matter[substance] or substance
    if rain then return rain_forms[key] end
    if snow and key=='ash' then return 'С неба сыплются хлопья пепла' end
    if cloud and cloud_forms[key] then return 'Поблизости появилось облако '..cloud_forms[key] end
end
local function sky(text,last)
    if weather[text] then return weather[text] end
    local unusual=precipitation(text)
    if unusual then return unusual end
    local time=text:match('^You cannot see the sky clearly from here, but the available sunlight indicates the (.+)$')
    if daylight[time] then return 'Отсюда плохо видно небо, но, судя по свету, '..daylight[time] end
    if last=='sky' or last=='неба' then
        local material=text:match('^(.+) is falling from the sky$') or text:match('^(.+) is falling с неба$')
            or text:match('^(.+) падает from the sky$') or text:match('^(.+) падает с неба$')
        local rain=material and falling[G.lower(material)]
        if rain then return 'С неба '..rain end
    end
    local name,raw=light_source(text)
    if not name then return end
    local sun=name=='Солнце'
    local light
    raw=raw:gsub('едва заметна за облаками$','hardly visible behind the clouds')
        :gsub('едва проглядывает сквозь облака$','hardly visible behind the clouds')
        :gsub('ярко светит сквозь облака$','bright behind the clouds')
        :gsub('бледно светит сквозь облака$','pale behind the clouds')
        :gsub('ярко светит из%-за облаков$','bright behind the clouds')
        :gsub('бледнеет за облаками$','pale behind the clouds')
        :gsub('за облаками$','behind the clouds')
    if raw:find('behind the clouds$') then
        -- DF appends visibility after the position. Read the longest ending
        -- first so a malformed position never disappears from the report.
        local visible=sun and 'видно' or name:find('^Серп ') and 'виден' or 'видна'
        for _,v in ipairs({{'hardly visible','едва '..visible..' за облаками'},
                {'bright','ярко светит сквозь облака'},{'pale','бледно светит сквозь облака'},
                {'','за облаками'}}) do
            local ending=v[1]=='' and 'behind the clouds' or v[1]..' behind the clouds'
            if raw==ending then return name..' '..v[2] end
            local start=raw:match('^(.+),? '..ending..'$')
            if start then
                raw=start:gsub(',$','')
                light=(v[1]=='' and ', ' or ' и ')..v[2]
                break
            end
        end
    end
    local pos=position(raw,sun)
    if pos then return name..' '..pos..(light or '') end
end

local function bare(s)
    local key=G.lower(s)
    return key:match('^an? (.+)$') or key:match('^the (.+)$') or key
end

-- Only tree/plant entries are admissible here. The general item parser
-- can also read "snow goat" as something made of snow, or an apple tree
-- as its fruit. Keep botanical names in their own, exact slots.
local trees={tree={'дерево',3},['дерево']={'дерево',3}}
local tree_groups={trees='деревья',['деревья']='деревья'}
local bare_trees={}
-- ABACA and BANANA lack a wood entry. SAGUARO yields "saguaro rib",
-- which is not the plant's name. All three have TREE in the plant raws.
local tree_names={['abaca tree']='abaca',['banana tree']='banana',saguaro='saguaro'}
for wood in pairs(G.d.gear_wood) do
    if not wood:find(' wood$') then
        tree_names[wood:find(' tree$') and wood or wood..' tree']=wood
    end
end
for raw,wood in pairs(tree_names) do
    local name,gender=G.natural_item(raw)
    if not name then name,gender=G.item_name(raw) end
    if name and gender and not name:find('[a-zA-Z]') then
        local tree={name,gender}
        trees[raw],trees[name],trees[name..' tree']=tree,tree,tree
        trees[raw:gsub(' tree$',' дерево')],trees[name..' дерево']=tree,tree
        local many=G.d.natural_m[name] or G.d.natural_f[name] or G.d.natural_n[name]
        if many then
            -- The harvest dictionary can use the same word for a
            -- single fruit and the entire crop. Here DF counts trees.
            if many==name then
                if name=='миндаль' then many='миндальные деревья'
                elseif name=='сагуаро' then many='кактусы сагуаро'
                else many='деревья '..G.inflect(name,2) end
            end
            tree_groups[raw..'s'],tree_groups[many]=many,many
        end
        if G.natural_item(wood)==name then bare_trees[wood]=tree end
    end
end
local shrubs={bushes={'кусты',4},['кусты']={'кусты',4}}
for key,unit in pairs(G.d.natural_unit) do
    if unit=='куст' and key:find(' bush$') then
        local name=G.natural_item(key)
        if name then
            local fruit=G.inflect(name,2)
            local one,many={'куст '..fruit,1},{'кусты '..fruit,4}
            local stem=key:match('^(.+) bush$')
            shrubs[key],shrubs[one[1]],shrubs[stem..' куст']=one,one,one
            shrubs[name..' bush'],shrubs[name..' куст']=one,one
            shrubs[key..'es'],shrubs[many[1]],shrubs[stem..' кусты']=many,many,many
        end
    end
end
-- Only plants with GRASS in the 53.18 raws are ground cover. "Dry",
-- "dead" or "dense" on an item or creature must not select a terrain pass.
local grasses,pressed,pressed_cases={},{},{}
local function grass_name(raw,name,g)
    if not name or not g then return end
    local plant={name,g}
    grasses[raw],grasses[name]=plant,plant
    local adj=G.agree('примятый',g)
    local label=adj..' '..name
    local trace={label,g}
    pressed['trampled '..raw],pressed['trampled '..name],pressed[label]=trace,trace,trace
    local dat=g==2 and 'примятой' or g==4 and 'примятым' or 'примятому'
    local loc=g==2 and 'примятой' or g==4 and 'примятых' or 'примятом'
    pressed_cases[label]={[3]=dat..' '..G.inflect(name,3),
        [4]=(g==2 and 'примятую' or adj)..' '..G.inflect(name,4),[6]=loc..' '..G.inflect(name,6)}
end
grass_name('grass','трава',2)
for _,raw in ipairs({
    'meadow-grass','hair grass','bentgrass','ryegrass','fescue grass','reedgrass','knotgrass','zoysia',
    "dog's tooth grass",'dallisgrass','carpetgrass','satintail','grama','dropseed grass','needle grass',
    'baby toes succulent','pebble plant','blue sedge','field sedge','purple moor grass','velvet grass',
    'meadowsweet','rush','marsh thistle','common reed','cattail','sawgrass','cottongrass','white mountain heather',
    'mountain avens','cloudberry','wormy tendril','staring eyeball','bubble bulb','downy grass','cave moss',
    'floor fungus','underlichen','arrow bamboo','golden bamboo','hedge bamboo',
}) do
    grass_name(raw,G.natural_item(raw))
    local many=raw=='floor fungus' and 'floor fungi' or raw=='rush' and 'rushes' or raw..'s'
    local label,g=G.natural_item(many)
    if g==4 then grass_name(many,label,g) end
end
local density,condition={},{}
for raw,adj in pairs({dense='густой',sparse='редкий',dead='мёртвый',dry='сухой'}) do
    local group=(raw=='dense' or raw=='sparse') and density or condition
    group[raw]=adj
    for g=1,4 do group[G.agree(adj,g)]=adj end
end
local function grass_cover(key)
    local exact=grasses[key] or pressed[key]
    if exact then return exact[1],exact[2] end
    local first,rest=key:match('^([^ ]+) (.+)$')
    local thick=density[first]
    if thick then
        key=rest
        first,rest=key:match('^([^ ]+) (.+)$')
    end
    local state=condition[first]
    local entry=grasses[state and rest or key]
    if not entry then return end
    local label,g=entry[1],entry[2]
    if state then label=G.agree(state,g)..' '..label end
    if thick then label=G.agree(thick,g)..' '..label end
    return label,g
end
-- Prefer whole plant names to fibre adjectives. Bare English materials,
-- harvests, counted items and containers are left to the item parser.
local standing_plants={}
for tag,plural in pairs(G.d.harvest) do
    if tag:find('^PLANT/') then standing_plants[plural]=true end
end
local function crop(key)
    if key:find(' plants?$') or key:find(' vines?$') or key:find(' bush$') or key:find(' bushes$') then
        return G.natural_item(key)
    end
    local many=G.d.natural_m[key] or G.d.natural_f[key] or G.d.natural_n[key]
    if standing_plants[key] or standing_plants[many] then return G.natural_item(key) end
end
local parts={branch={'ветка',2},trunk={'ствол',1},sapling={'саженец',1},root={'корень',1},
    branches={'ветви',4},leaves={'листья',4},roots={'корни',4}}
local stages,owners,native_parts={},{},{}
local tree_modifiers={young='молодой',dead='мёртвый',dry='сухой'}
for raw,adj in pairs(tree_modifiers) do
    stages[raw]=adj
    for gender=1,4 do stages[G.agree(adj,gender)]=adj end
end
for _,part in pairs(parts) do native_parts[part[1]]=part[2] end
for name,tree in pairs(trees) do
    if name==tree[1] then
        owners[G.inflect(name,2)]=true
        for _,adj in pairs(tree_modifiers) do
            owners[G.inflect(G.agree(adj,tree[2])..' '..name,2)]=true
        end
    end
end
local function tree_name(key,covered)
    local plant=trees[key] or covered and bare_trees[key]
    if plant then return plant[1],plant[2] end
    if tree_groups[key] then return tree_groups[key],4 end
    local first,rest=key:match('^([^ ]+) (.+)$')
    local adj=stages[first]
    if not adj then return end
    plant=trees[rest] or bare_trees[rest]
    if plant then return G.agree(adj,plant[2])..' '..plant[1],plant[2] end
    if tree_groups[rest] then return G.agree(adj,4)..' '..tree_groups[rest],4 end
end
function G.field_plant(key,covered)
    local name,gender=tree_name(key,covered)
    if name then return name,gender end
    if shrubs[key] then return shrubs[key][1],shrubs[key][2] end
    local head,genitive=key:match('^([^ ]+) (.+)$')
    if native_parts[head] and owners[genitive] then return key,native_parts[head] end
    if stages[head] and owners[genitive:match('^саженец (.+)$')] then
        return stages[head]..' '..genitive,1
    end
    name,gender=crop(key)
    if name then return name,gender end
    local part,owner=key:match('^([a-z]+) of (.+)$')
    if owner then owner=bare(owner) else owner,part=key:match('^(.+) ([^ ]+)$') end
    if part=='саженец' then part='sapling' end
    if parts[part] then
        local noun=parts[part][1]
        -- "Young birch sapling" describes the sapling. A "branch of
        -- a young birch" instead carries the adjective in the genitive.
        if part=='sapling' and stages[head] then
            noun=stages[head]..' '..noun
            owner=owner:match('^[^ ]+ (.+)$')
            if not owner then return end
        end
        name,gender=tree_name(owner,true)
        if not name then name,gender=tree_name(owner..' tree') end
        if name and gender~=4 then return noun..' '..G.inflect(name,2),parts[part][2] end
    end
    return grass_cover(key)
end
local terrain={
    bush='куст',bushes='кусты',shrub='кустарник',sapling='саженец',trunk='ствол',branch='ветка',
    grass='трава',['dry grass']='сухая трава',['trampled grass']='примятая трава',
    slope='склон',['steep slope']='крутой склон',ramp='пандус',mud='грязь',sand='песок',
    ground='земля',dirt='земля',earth='земля',soil='почва',clay='глина',water='вода',puddle='лужа',
    meadow='луг',pasture='пастбище',
    ['pool of water']='лужа воды',['puddle of water']='лужа воды',['murky water']='мутная вода',
    ['shallow water']='мелководье',['deep water']='глубокая вода',
    ['shallow вода']='мелководье',['поверхностный вода']='мелководье',['неглубокий вода']='мелководье',
    ['deep вода']='глубокая вода',
    ford='брод',river='река',stream='ручей',pond='пруд',lake='озеро',bridge='мост',
    ['wooden bridge']='деревянный мост',['stone bridge']='каменный мост',
    ['frozen pond']='замёрзший пруд',['frozen river']='замёрзшая река',['frozen lake']='замёрзшее озеро',
    ['icy water']='ледяная вода',['muddy water']='мутная вода',road='дорога',path='тропа',
    hive='улей',nest='гнездо',hatch='люк',door='дверь',lever='рычаг',trap='ловушка',campfire='костёр',
    ['cage trap']='ловушка-клетка',['weapon trap']='ловушка с оружием',
    ['stone-fall trap']='камнепад',['pressure plate']='нажимная плита',
    ['murky pool']='мутный пруд',['murky pool slope']='склон мутного пруда',['cavern floor']='пол пещеры',
    ashes='пепел',driftwood='плавник',waterfall='водопад',chasm='пропасть',['river source']='исток реки',
    ['glowing barrier']='светящаяся преграда',['glowing floor']='светящийся пол',
    ['lava flow']='поток лавы',['magma flow']='поток магмы',['semi-molten rock']='полурасплавленная порода',
    ['eerie glowing pit']='жуткая светящаяся яма',['underworld gate']='врата преисподней',['open space']='пустота',
    ['sea foam']='морская пена',['magma mist']='испарения магмы',['lava mist']='испарения лавы',
    ['ocean wave']='океанская волна',['ocean waves']='океанские волны',['item cloud']='облако предметов',
    web='паутина',miasma='миазмы',dragonfire='драконий огонь',slush='слякоть',
}
-- Airborne effects can obscure a target. Their location ("в дыму")
-- differs from both movement ("сквозь дым") and scent ("запах дыма").
local air_spots={}
local function air_label(raw,label,place)
    terrain[raw],air_spots[label]=label,place
end
air_label('smoke','дым','в дыму')
air_label('steam','пар','в облаке пара')
air_label('mist','дымка','в дымке')
air_label('thin mist','лёгкая дымка','в лёгкой дымке')
air_label('fog','туман','в тумане')
air_label('thick fog','густой туман','в густом тумане')
air_label('waterfall mist','брызги водопада','под брызгами водопада')
for raw,gen in pairs(cloud_forms) do
    air_label('cloud of '..raw,'облако '..gen,'в облаке '..gen)
    terrain['облако из '..raw]='облако '..gen
end
for name,key in pairs(matter) do
    if cloud_forms[key] then
        terrain['облако из '..name]='облако '..cloud_forms[key]
        terrain['cloud of '..name]='облако '..cloud_forms[key]
    end
end
-- Keep the direction printed on the map. In a climbing report the verb
-- already conveys it, so "ледяная лестница вниз" becomes "по ледяной лестнице".
local grades={}
for _,row in ipairs({
    {'upward','up','вверх','подъём'},{'downward','down','вниз','спуск'},
    {'up/down','both','вверх и вниз'},
}) do
    for _,kind in ipairs({{'',''},{'ice ','ледяная '},{'grassy ','травянистая '}}) do
        local label=kind[2]..'лестница '..row[3]
        terrain[kind[1]..row[1]..' stairway']=label
        grades[label]={row[2],G.inflect(kind[2]..'лестница',3)}
    end
    if row[4] then
        for _,kind in ipairs({
            {'','%s','склону'},{'grassy ','травянистый %s','травянистому склону'},
            {'glacial ','ледниковый %s','ледниковому склону'},
            {'dry grass ','%s по сухой траве','склону, покрытому сухой травой','сухая трава'},
            {'dead grass ','%s по мёртвой траве','склону, покрытому мёртвой травой','мёртвая трава'},
        }) do
            local label=kind[2]:format(row[4])
            terrain[kind[1]..row[1]..' slope']=label
            if kind[4] then terrain[kind[4]..', '..row[4]]=label end
            grades[label]={row[2],kind[3]}
        end
    end
end
-- Only species marked VERMIN_SOIL_COLONY use this discovery message.
local colonies={}
for _,row in ipairs({
    {'ant','муравьи'},{'termite','термиты'},{'honey bee','медоносные пчёлы'},{'bumblebee','шмели'},
}) do
    local form=G.inflect(row[2],2)
    for _,word in ipairs({row[1],row[1]..'s',row[2],form,G.gear_species(row[1])}) do
        colonies[word]=form
        terrain['colony of '..word]='колония '..form
        terrain['колония '..word]='колония '..form
    end
end
-- Winter and ordinary map tiles use the same set of nouns, including
-- partially translated grass names. Prefer the explicit summer labels.
for key,label in pairs(G.d.snow_tile) do
    if not terrain[key] then terrain[key]=G.without_snow(label) end
end
-- DF joins a finish, the material and a map noun. The inventory parser
-- supplies the material forms; do not extend it to arbitrary map labels.
local surfaces_by_name,materials,material_tails,finishes={},{},{},{}
for raw,gender in pairs({floor=1,['cavern floor']=1,wall=2,ramp=1,pillar=2,boulder=1,pebbles=4,stairway=2}) do
    local noun=terrain[raw]
    local entry={noun,gender}
    surfaces_by_name[raw],surfaces_by_name[noun]=entry,entry
end
surfaces_by_name['галька']=surfaces_by_name.pebbles
surfaces_by_name['подъём']={'подъём',1}
surfaces_by_name['спуск']={'спуск',1}
local function register_material(raw,native)
    materials[raw],materials[native]=raw,raw
    local form=G.trim(G.material_name(raw,'',1))
    if form:find('^из ') then material_tails[form]=raw
    else
        materials[form],materials[G.agree(form,2)],materials[G.agree(form,4)]=raw,raw,raw
    end
end
for _,group in ipairs({G.d.gear_solid,G.d.gear_wood}) do
    for raw,native in pairs(group) do register_material(raw,native) end
end
for _,raw in ipairs({'stone','wooden','glass','green glass','clear glass','crystal glass','ледяной'}) do
    register_material(raw,G.gear_material(raw))
end
materials.wood,materials.ice,materials['лёд']='wooden','ледяной','ледяной'
-- DF can print a condition before a finish, then the material. Keep the
-- two sets distinct so "wet damp" and "smooth rough-hewn" are not accepted.
local surface_states={}
for group,names in pairs({
    [finishes]={smooth='гладкий',['rough-hewn']='неотёсанный',detailed='украшенный',sculpted='резной',
        straight='ровный',shoddy='неказистый'},
    [surface_states]={muddy='грязный',damp='сырой',mossy='замшелый',wet='мокрый',exposed='открытый',warm='тёплый',
        unusable='непригодный'},
}) do
    for raw,adj in pairs(names) do
        group[raw],group[adj],group[G.agree(adj,2)],group[G.agree(adj,4)]=adj,adj,adj,adj
    end
end
local soil_labels,soil_spots={},{}
for raw,g in pairs({soil=2,ground=2,dirt=2,earth=2,clay=2,sand=1,field=3}) do
    local noun=terrain[raw]
    for state,adj in pairs({furrowed='вспаханный',wet='мокрый',damp='сырой',dry='сухой',warm='тёплый'}) do
        local label=G.agree(adj,g)..' '..noun
        local pair={label,g}
        soil_labels[state..' '..raw],soil_labels[label]=pair,pair
        soil_labels[adj..' '..noun],soil_labels[adj..' '..raw],soil_labels[state..' '..noun]=pair,pair,pair
        soil_spots[label]='на '..G.inflect(label,6)
    end
end
-- The grade follows the material in English but the entire stairway
-- label in Russian, including a tail such as "из дуба".
local stair_ways={upward=' вверх',downward=' вниз',['up/down']=' вверх и вниз'}
local slope_ways={upward='подъём',downward='спуск'}
-- Winter asks for the grammatical gender of the whole base label. Only
-- a frozen body of water can carry this additional covering of snow.
local winter_paths={
    ['мост']=1,['деревянный мост']=1,['каменный мост']=1,['тропа']=2,['луг']=1,['лес']=1,
    ['крутой склон']=1,['пастбище']=3,['замёрзшая река']=2,['замёрзшее озеро']=3,['замёрзший пруд']=1,
}
local function stair_tail(s)
    if s:sub(-1)=='з' then
        local both=s:match('^(.+) вверх и вниз$')
        if both then return both,' вверх и вниз','both' end
        local down=s:match('^(.+) вниз$')
        if down then return down,' вниз','down' end
    elseif s:sub(-1)=='х' then
        local up=s:match('^(.+) вверх$')
        if up then return up,' вверх','up' end
    end
    return s,''
end
function G.field_surface(key)
    local soil=soil_labels[key]
    if soil then return soil[1],soil[2] end
    local path=terrain[key] or key
    if winter_paths[path] then return path,winter_paths[path] end
    local direction
    key,direction=stair_tail(key)
    local core,tail=key:match('^(.+) (из .+)$')
    if tail and not material_tails[tail] then return end
    core=core or key
    local prefix,head=core:match('^(.+) ([^ ]+)$')
    if head=='floor' or head=='пещеры' then
        local cave=core:match('^(.+) cavern floor$') or core:match('^(.+) пол пещеры$')
        if cave then prefix,head=cave,'cavern floor' end
    elseif head=='stairway' or head=='slope' then
        local material,grade=prefix:match('^(.+) ([^ ]+)$')
        if head=='stairway' and stair_ways[grade] then
            if direction~='' then return end
            prefix,direction=material,stair_ways[grade]
        elseif head=='slope' and slope_ways[grade] then
            prefix,head=material,slope_ways[grade]
        end
    end
    if surfaces_by_name[core] then head,prefix=core,'' end
    local part=surfaces_by_name[head]
    if not part then return end
    local noun,gender=part[1],part[2]
    if direction~='' and noun~='лестница' then return end
    local first,rest=prefix:match('^([^ ]+) (.+)$')
    local state=surface_states[first or prefix]
    if state=='непригодный' and noun~='лестница' and noun~='пандус' and noun~='подъём' and noun~='спуск' then return end
    if state then
        prefix=rest or ''
        first,rest=prefix:match('^([^ ]+) (.+)$')
    end
    local adj=finishes[first or prefix]
    if adj then prefix=rest or '' end
    if tail and prefix~='' then return end
    local material=material_tails[tail] or materials[prefix]
    if not material and prefix~='' then return end
    if material and not (material=='stone' and noun=='камешки') then noun=G.material_name(material,noun,gender) end
    if adj then noun=G.agree(adj,gender)..' '..noun end
    if state then noun=G.agree(state,gender)..' '..noun end
    return noun..direction,gender
end
-- DF appends a depth to liquid names in the map tooltip. Keep that
-- measurement separate from stack counts, which belong to inventory.
local liquids={}
for _,row in ipairs({
    {'water','вода','воде','воду','в воде'},
    {'salt water','солёная вода','солёной воде','солёную воду','в солёной воде'},
    {'stagnant water','стоячая вода','стоячей воде','стоячую воду','в стоячей воде'},
    {'stagnant salt water','стоячая солёная вода','стоячей солёной воде','стоячую солёную воду','в стоячей солёной воде'},
    {'magma','магма','магме','магму'},{'lava','лава','лаве','лаву'},
}) do
    terrain[row[1]]=row[2]
    liquids[row[2]]=row
end
-- World travel uses biome labels, including abbreviated forest names.
-- These forms are local to the map. A bare "forest" in the name of a
-- creature or a work of art must keep its original context.
local regions={}
local function region(key,label,dat,acc,kind,spot)
    terrain[key]=label
    regions[label]={[3]=dat or G.inflect(label,3),[4]=acc or G.inflect(label,4),[6]=spot,kind=kind or 'land'}
end
for _,row in ipairs({
    {'mountain','гора'},{'mountains','горы'},{'hills','холмы'},{'hill','холм'},
    {'glacier','ледник'},{'tundra','тундра'},{'forest','лес'},{'desert','пустыня'},
    {'woodland','редколесье','редколесью'},{'heavily forested','густой лес'},
    {'taiga','тайга','тайге','тайгу'},{'grassland','луга'},{'savanna','саванна','саванне','саванну'},
    {'wetland','болотистая местность','болотистой местности','болотистую местность'},
    {'mangrove swamp','мангровое болото'},
    {'badlands','бесплодные земли','бесплодным землям'},{'sand desert','песчаная пустыня'},
    {'rocky wasteland','каменистая пустошь','каменистой пустоши','каменистую пустошь'},
    {'temperate broadleaf forest','широколиственный лес умеренного пояса','широколиственному лесу умеренного пояса'},
    {'temperate coniferous forest','хвойный лес умеренного пояса','хвойному лесу умеренного пояса'},
    {'tropical coniferous forest','тропический хвойный лес','тропическому хвойному лесу'},
    {'tropical dry broadleaf forest','сухой тропический лиственный лес','сухому тропическому лиственному лесу'},
    {'tropical moist broadleaf forest','влажный тропический лиственный лес','влажному тропическому лиственному лесу'},
    {'temperate grassland','луга умеренного пояса'},{'tropical grassland','тропические луга','тропическим лугам'},
    {'temperate savanna','саванна умеренного пояса','саванне умеренного пояса','саванну умеренного пояса'},
    {'tropical savanna','тропическая саванна','тропической саванне','тропическую саванну'},
    {'temperate shrubland','кустарники умеренного пояса','кустарникам умеренного пояса'},
    {'tropical shrubland','тропические кустарники','тропическим кустарникам'},
    {'subterranean water','подземные воды','подземным водам','подземные воды','water'},
    {'murky pool','мутный пруд','мутному пруду','мутный пруд','water','в мутном пруду'},
    {'water pool','водоём','водоёму','водоём','water','в водоёме'},
    {'stagnant pool','стоячий водоём','стоячему водоёму','стоячий водоём','water','в стоячем водоёме'},
    {'underground river','подземная река','подземной реке','подземную реку','river','в подземной реке'},
    {'underground pool','подземное озеро','подземному озеру','подземное озеро','water','в подземном озере'},
    {'aquifer (light)','слабый аквифер','слабому аквиферу','слабый аквифер','barrier'},
    {'aquifer (heavy)','мощный аквифер','мощному аквиферу','мощный аквифер','barrier'},
    {'subterranean magma','подземная магма','подземной магме','подземную магму','barrier'},
    {'subterranean chasm','подземная пропасть','подземной пропасти','подземную пропасть','barrier'},
    {'magma pool','озеро магмы','озеру магмы','озеро магмы','barrier'},
    {'lava pool','озеро лавы','озеру лавы','озеро лавы','barrier'},
    {'magma pipe','магмовый канал','магмовому каналу','магмовый канал','barrier'},
    {'magma sea','море магмы','морю магмы','море магмы','barrier'},
    {'great magma sea','большое море магмы','большому морю магмы','большое море магмы','barrier'},
    {'pit','яма','яме','яму','barrier'},
    {'bottomless pit','бездонная яма','бездонной яме','бездонную яму','barrier'},
    {'deep pit','глубокая яма','глубокой яме','глубокую яму','barrier'},
    {'downward passage','проход вниз','проходу вниз','проход вниз'},
    {'cave entrance','вход в пещеру','входу в пещеру','вход в пещеру'},
    {'underworld portal','врата в подземный мир','вратам в подземный мир','врата в подземный мир','barrier'},
    {'underworld','подземный мир','подземному миру','подземный мир','barrier'},
    {'sea','море','морю','море','sea'},{'ocean','океан','океану','океан','sea'},
    {'arctic ocean','полярный океан','полярному океану','полярный океан','sea'},
    {'temperate ocean','океан умеренного пояса','океану умеренного пояса','океан умеренного пояса','sea'},
    {'tropical ocean','тропический океан','тропическому океану','тропический океан','sea'},
}) do region(table.unpack(row)) end
terrain['temperate conifer forest']=terrain['temperate coniferous forest']
terrain['tropical dry brdlf forest']=terrain['tropical dry broadleaf forest']
terrain['tropical moist brdlf forst']=terrain['tropical moist broadleaf forest']
terrain.brook=terrain.stream
terrain['магмовое озеро']=terrain['magma pool']
terrain['бассейн магмы']=terrain['magma pool']
for _,row in ipairs({
    {'river','река',2,'river','в ','реке'},{'pool','пруд',1,'water','в ','пруду'},
    {'lake','озеро',3,'water','в ','озере'},{'swamp','болото',3,'land','на ','болоте'},
    {'marsh','топь',2,'land','в ','топи'},
}) do
    local key,noun,gender,kind,prep,here=table.unpack(row)
    region(key,noun,nil,nil,kind,prep..here)
    for salinity,stem in pairs({freshwater='пресн',saltwater='солён',brackish='солоноват'}) do
        if salinity~='brackish' or kind~='land' then
            local en=salinity..' '..key
            local label=G.agree(stem..'ый',gender)..' '..noun
            local dat=stem..(gender==2 and 'ой ' or 'ому ')..G.inflect(noun,3)
            local acc=gender==2 and stem..'ую '..G.inflect(noun,4) or label
            local zone=' умеренного пояса'
            local place=stem..(gender==2 and 'ой ' or 'ом ')..here
            region(en,label,dat,acc,kind,prep..place)
            region('temperate '..en,label..zone,dat..zone,acc..zone,kind,prep..place..zone)
            region('tropical '..en,G.agree('тропический',gender)..' '..label,
                (gender==2 and 'тропической ' or 'тропическому ')..dat,
                (gender==2 and 'тропическую ' or G.agree('тропический',gender)..' ')..acc,
                kind,prep..(gender==2 and 'тропической ' or 'тропическом ')..place)
        end
    end
end
-- L38179 and L26713 can arrive translated independently of their
-- material. Only use minerals and uncut gemstones from the world raws.
local finds={}
do
    local function formation(raw,name,en,ru,dat,acc)
        local tail=' '..G.inflect(name,2)
        local label=ru..tail
        region(raw..' '..en,label,dat..tail,acc..tail,'mineral')
        terrain[name..' '..en],terrain[name..' '..ru],terrain[raw..' '..ru]=label,label,label
    end
    region('cluster','друза','друзе','друзу','mineral')
    local minerals={}
    for _,raw in ipairs({
        'alabaster','alunite','anhydrite','bauxite','bismuthinite','bituminous coal','borax','brimstone',
        'calcite','cassiterite','chromite','cinnabar','cobaltite','cryolite','galena','garnierite','graphite',
        'gypsum','hematite','horn silver','hornblende','ilmenite','jet','kaolinite','kimberlite','lignite',
        'limonite','magnetite','malachite','marcasite','mica','microcline','native aluminum','native copper',
        'native gold','native platinum','native silver','olivine','orpiment','orthoclase','periclase',
        'petrified wood','pitchblende','puddingstone','pyrolusite','raw adamantine','realgar','rutile',
        'saltpeter','satinspar','selenite','serpentine','slade','sphalerite','stibnite','sylvite','talc','tetrahedrite',
    }) do minerals[raw]=true end
    local function register_find(raw,name)
        local acc=G.inflect(name,4)
        finds[raw],finds[name]=acc,acc
    end
    for raw,name in pairs(G.d.gear_solid) do
        local gem=G.d.gem_pair and G.d.gem_pair[name]
        if gem then
            formation(raw,name,'cluster','друза','друзе','друзу')
            finds[gem]=gem
        end
        if gem or minerals[raw] then
            formation(raw,name,'deposit','залежи','залежам','залежи')
            register_find(raw,name)
        end
    end
    -- Additional layer and soil names are valid finds, but do not
    -- become gem clusters, metal goods, or new inventory materials.
    for _,raw in ipairs({
        'andesite','basalt','black sand','calcareous ooze','chalk','chert','clay','clay loam','claystone',
        'conglomerate','dacite','diorite','dolomite','fire clay','gabbro','gneiss','granite','limestone',
        'loam','loamy sand','marble','mudstone','obsidian','peat','pelagic clay','phyllite','quartzite',
        'red sand','rhyolite','rock salt','sand','sandstone','sandy clay','sandy clay loam','sandy loam',
        'schist','shale','siliceous ooze','silt','silt loam','siltstone','silty clay','silty clay loam',
        'slate','white sand','yellow sand',
    }) do
        local name=G.d.gear_solid[raw]
        if name then register_find(raw,name) end
    end
end
-- The travel map reuses the same label after "discovered", "look at"
-- and "move to". Keep site names separate from ground one can walk on.
local function site(key,label,dat,acc)
    region(key,label,dat,acc or label,'site')
end
for _,row in ipairs({
    {'ruined house','развалины дома','развалинам дома'},{'ruined houses','развалины домов','развалинам домов'},
    {'house','дом'},{'houses','дома'},
    {'underground farms','подземные фермы','подземным фермам'},
    {'underground stair','подземная лестница','подземной лестнице','подземную лестницу'},
    {'underground fortress','подземная крепость','подземной крепости','подземную крепость'},
    {'empty market','пустой рынок'},
    {'ruined hillock','разрушенный пригорок','разрушенному пригорку'},
    {'ruined hillocks','разрушенные пригорки','разрушенным пригоркам'},
    {'abandoned hillock','заброшенный пригорок','заброшенному пригорку'},
    {'abandoned hillocks','заброшенные пригорки','заброшенным пригоркам'},
    {'abandoned house','заброшенный дом','заброшенному дому'},
    {'abandoned houses','заброшенные дома','заброшенным домам'},
    {'barrow','курган','кургану'},{'warehouse','склад','складу'},
    {'fortress entrance','вход в крепость'},{'trenches','рвы'},
    {'market square','рыночная площадь','рыночной площади','рыночную площадь'},
    {'shop','мастерская','мастерской','мастерскую'},{'yard','двор','двору'},
    {'cottage plot','коттеджный участок','коттеджному участку'},{'dormitory','общежитие','общежитию'},
    {'mythical lair','мифическое логово'},{'mythical dungeon','мифическое подземелье'},
    {'mythical palace','мифический дворец'},{'vault','убежище'},{'ancient vault','древнее убежище'},
    {'counting house','счётный двор','счётному двору'},{'guildhall','зал гильдии'},
    {'tower','башня','башне','башню'},
    {'sewer access','спуск в канализацию'},{'castle mound','холм-крепость','холму-крепости'},
    {'civic mound','общественный холм','общественному холму'},{'drinking mound','питейный холм','питейному холму'},
    {'shaping tree','дерево изменений'},{'market tree','торговое дерево','торговому дереву'},
    {'tower tree','башенное дерево','башенному дереву'},{'counting tree','счётное дерево','счётному дереву'},
    {'guild tree','дерево гильдии'},{'tavern tree','питейное дерево','питейному дереву'},
    {'library tree','дерево-библиотека','дереву-библиотеке'},
    {'home tree','дерево-дом','дереву-дому'},{'tree house','дом на дереве','дому на дереве'},
    {'lair','логово'},{'cavern','пещера','пещере','пещеру'},{'cave','пещера','пещере','пещеру'},
    {'mountain halls','горный город'},{'hillocks','пригорки','пригоркам'},
    {'mysterious lair','таинственное логово'},{'monument','монумент','монументу'},
    {'camp','лагерь'},{'important location','важное место','важному месту'},{'pits','ямы'},
    {'forest retreat','лесное убежище','лесному убежищу'},{'hamlet','селение','селению'},
    {'labyrinth','лабиринт'},{'monastery','монастырь'},{'castle','замок'},
    {'mysterious palace','мистический дворец','мистическому дворцу'},
    {'mysterious dungeon','мистическое подземелье','мистическому подземелью'},
    {'temple','храм'},{'temple complex','храмовый комплекс','храмовому комплексу'},
    {'shrine','святилище'},{'fortress','крепость'},{'capital','столица','столице','столицу'},
    {'village','деревня','деревне','деревню'},{'town','городок'},{'city','город'},
    {'outpost','аванпост','аванпосту'},{'metropolis','метрополия','метрополии','метрополию'},
    {'library','библиотека','библиотеке','библиотеку'},{'tomb','гробница','гробнице','гробницу'},
    {'tavern','таверна','таверне','таверну'},{'market','рынок'},{'well','колодец'},
    {'ruins','руины'},{'volcano','вулкан'},{'hospital','госпиталь','госпиталю'},{'keep','крепость'},
    {'mead hall','медовый зал','медовому залу'},{'dark tower','тёмная башня','тёмной башне','тёмную башню'},
    {'underworld spire','шпиль преисподней'},{'sewers','канализация','канализации','канализацию'},
    {'dungeon','подземелье'},{'catacombs','катакомбы','катакомбам'},
    {'unknown underground area','неизвестная подземная область','неизвестной подземной области','неизвестную подземную область'},
    {'unknown structure','неизвестная постройка','неизвестной постройке','неизвестную постройку'},
}) do site(row[1],row[2],row[3],row[4]) end
-- Fixed sign types only. Do not treat quoted player names or signs of
-- a creature's passage as the name of a shop.
local old_signs={
    ['cloth shop']='знак "одёжная лавка"',['woven clothing shop']='знак "лавка вязаной одежды"',
    ['leather goods shop']='знак лавки кожаных изделий',["carpenter's shop"]='знак "мастерская плотника"',
    ["bone carver's shop"]='знак "лавка костореза"',tavern='указатель таверны',
}
local function sign(key,title)
    local tail=title and ' «'..G.cap(title)..'»' or ' таверны'
    local label='вывеска'..tail
    region(key..' sign',label,'вывеске'..tail,'вывеску'..tail,'sign')
    local old=old_signs[key] or (key:find(' imports$') and 'знак '..title or 'знак "'..title..'"')
    terrain[old]=label
end
sign('tavern')
-- X6594-6621, X13326-13430 and the shop signs name the same places.
-- Only the map drops "store" from the import shops.
for key,name in pairs(G.d.trade_site or {}) do
    site(key,name,G.adventure_site_form(name,3),G.adventure_site_form(name,4))
    local short=key:match('^(.+ imports) store$')
    if short then terrain[short]=name end
    if short or key:find(' shop$') and key~='abandoned shop' then
        sign(short or key,name)
    end
end
for key,title in pairs({['general imports']='импортные товары',
    ['food imports']='импортная еда',['clothing imports']='импортная одежда'}) do
    local label=terrain[key..' sign']
    terrain['знак '..title]=label
    terrain['вывеска «'..title..'»']=label
end
-- Earlier native fragments can also appear in reports kept in a save.
for old,key in pairs({
    ['брошенный дом']='abandoned house',['брошенные дома']='abandoned houses',
    ['брошенная мастерская']='abandoned shop',['импортные вещи']='general imports',
    ['импортная еда']='food imports',['импортная одежда']='clothing imports',
    ['фруктовый рынок']='fruit and vegetable market',['рынок переработанных продуктов']='processed goods market',
    ['счетный холм']='counting house',['счетный двор']='counting house',['счетное дерево']='counting tree',
    ['одёжная лавка']='cloth shop',['шерстяная лавка']='woven clothing shop',
    ['темная башня']='dark tower',['шпиль подземного мира']='underworld spire',['темница']='dungeon',
    ['святыня']='shrine',['деревушка']='hamlet',['счетная палата']='counting house',
}) do terrain[old]=terrain[key] end

local function depth(s)
    if not s then return nil,'' end
    local noun,mark=s:match('^(.+)( %[[1-7]/7%])$')
    return noun or s,mark or ''
end
-- A minecart track has a set of connected sides, not an animal's trail
-- or a single compass bearing. Only accept the orderings used by DF.
local connections={}
for _,code in ipairs({'N','S','E','W','NS','NE','NW','SE','SW','EW','NSE','NSW','NEW','SEW','NSEW'}) do
    local link=code:gsub('.',{N='С',S='Ю',E='В',W='З'})
    connections[G.lower(code)],connections[G.lower(link)]=link,link
end
local function rail(key)
    local stem,code=key:match('^(.+) %(([^()]+)%)$')
    local link=connections[code]
    if not link then return end
    if stem=='track/ramp' or stem=='путь/пандус' then return 'путь/пандус ('..link..')' end
    stem=stem:gsub(' upward track$',' track вверх'):gsub(' downward track$',' track вниз')
    local path,grade=stem:match('^(.+) (вверх)$')
    if not path then path,grade=stem:match('^(.+) (вниз)$') end
    path=path or stem
    local material
    if path~='track' and path~='путь' then
        local raw=path:match('^(.+) track$') or path:match('^(.+) путь$')
        material=materials[raw] or material_tails[path:match('^путь (из .+)$')]
        if not material then return end
    end
    local name=material and G.material_name(material,'путь',1) or 'путь'
    return name..(grade and ' '..grade or '')..' ('..link..')'
end
function G.encounters.rail_end(main)
    if main:sub(-1)==')' then return false end
    local stem=' '..G.lower(main):gsub(' вверх$',''):gsub(' вниз$','')
    return stem:find(' track$') or stem:find(' путь$') or stem:find(' track/ramp$')
        or stem:find(' путь/пандус$') or material_tails[stem:match(' путь (из .+)$')]
end
-- On narrow menus prefer the two-way grade and the compass to a
-- partially printed material. Measure in the game's single-byte font.
local function short_grade(stem,marker,room)
    if not room or #stem+#marker<=room then return stem,marker end
    local lower=' '..G.lower(stem)..' '
    local noun=lower:match(' (лестниц[аеу]) ') or lower:match(' (пут[ьи]) ')
        or lower:match(' (подъёму?) ') or lower:match(' (спуску?) ')
    if not noun then return end
    if marker==' вверх и вниз' then marker=' вверх/вниз' end
    local limit=room-#marker
    if #stem<=limit then return stem,marker end
    local brief=stem:gsub('^Перейти к ','К '):gsub('^Осмотреть ','Осм. ')
    if #brief<=limit then return brief,marker end
    local prefix=brief:match('^К ') or brief:match('^Осм%. ') or ''
    local warning=lower:match(' (непригодн[^ ]* )')
    local clear=brief:gsub('[Зз]аснеженн[^ ]* ','',1)
    if #clear<=limit then return G.cap(clear),marker end
    local core=(warning or '')..noun
    if warning and #prefix+#core>limit then core='неприг. '..noun end
    if #prefix+#core<=limit then return G.cap(prefix..core),marker end
    -- If the command won't fit, use a nominative heading. A dangling
    -- "Лестнице" would no longer have its preposition.
    if noun:find('^лестниц') then
        local short=prefix..(warning and 'неприг. ' or '')..'лест.'
        if #short<=limit then return G.cap(short),marker end
        noun='лестница'
    elseif noun=='пути' then noun='путь' end
    core=(warning and 'неприг. ' or '')..noun
    if #core<=limit then return G.cap(core),marker end
    if warning then return 'Неприг.',marker end
    return G.cap(noun),marker
end
function G.encounters.field_suffix(action,room)
    local trace,flags=action:match('^([^/]+)(/.+)$')
    if trace and trace:find('^Перейти к следам: ') then
        trace=trace:gsub('^Перейти к ','К ')
    elseif trace and not trace:find('^Следы: ') and not trace:find('^Осмотреть следы: ') then
        trace=nil
    end
    if trace then
        if room and #action>room then flags=flags:gsub('/ваши или ваших спутников$','/свои') end
        return trace,flags
    end
    local name,sides=action:match('^(.+)( %([СЮВЗ]+%))$')
    if not (name and G.lower(name):find('пут[ьи]')) then name,sides=action,'' end
    local stem,vertical=stair_tail(name)
    if vertical~='' or name:find('подъём',1,true) or name:find('спуск',1,true) then
        local brief,marker=short_grade(stem,vertical..sides,room)
        if brief then return brief,marker end
    end
    if sides~='' then return name,sides end
    return depth(action)
end
-- These parenthesised labels are different from both a compass suffix
-- and the branches of a minecart track. Do not infer the current state
-- of a floor or stair from a remembered one.
local impressions,impression_forms={},{}
local function impression(key,label,dat,acc)
    impressions[key],impressions[G.lower(label)]=label,label
    impression_forms[label]={[3]=dat,[4]=acc}
end
for _,row in ipairs({
    {'open air','открытое пространство','открытому пространству','открытое пространство',3},
    {'upward stair','лестница вверх','лестнице вверх','лестницу вверх',2},
    {'downward stair','лестница вниз','лестнице вниз','лестницу вниз',2},
    {'updown stair','сквозная лестница','сквозной лестнице','сквозную лестницу',2},
    {'structure','постройка','постройке','постройку',2},{'wall','стена','стене','стену',2},
    {'downward ramp','спуск','спуску','спуск',1},{'upward ramp','подъём','подъёму','подъём',1},
    {'floor','пол','полу','пол',1},{'creature','существо','существу','существо',3},
    {'object','предмет','предмету','предмет',1},
}) do
    local adjective=G.agree('знакомый',row[5])
    local label=row[2]..' ('..adjective..')'
    local dat=row[5]==2 and 'знакомой ' or 'знакомому '
    local acc=row[5]==2 and 'знакомую ' or adjective..' '
    impression(row[1]..' (remembered)',label,dat..row[3],acc..row[4])
end
impressions['структура (знакомая)']=impressions['structure (remembered)']
impression('blood of the living (sensed)','кровь живого существа (чутьё)',
    'крови живого существа (чутьё)','кровь живого существа (чутьё)')
impressions['кровь существа (знакомая)']=impressions['blood of the living (sensed)']
-- Keep short labels on the map. A full sentence instead describes
-- what is audible, and its verb agrees with that sound.
local sound_clues,heard_labels={},{}
for _,row in ipairs({
    {'light combat','лёгкая схватка','звуки схватки',4},
    {'loud vocalization','громкий голос','громкий голос',1},
    {'quiet movement','тихое движение','тихий шорох',1},
    {'heavy combat','жаркий бой','шум ожесточённого боя',1},
    {'quiet grinding','тихий скрежет','тихий скрежет',1},
    {'storytelling','повествование','рассказ',1},
    {'quiet vocalization','тихий звук голоса','тихий голос',1},
    {'loud grinding','громкий скрежет','громкий скрежет',1},
    {'loud movement','шумное движение','громкий топот',1},
    {'musical voice','музыкальный голос','мелодичный голос',1},
    {'dancing','танец','топот танцующих',1},
    {'preaching','проповедь','проповедь',2},
    {'poem recitation','чтение стихов','чтение стихов',3},
    {'singing','пение','пение',3},
    {'music','музыка','музыка',2},
}) do
    heard_labels[row[2]..' (услышано)']=row[3]
    heard_labels[row[2]..' (услышано недавно)']=row[3]..' (недавно)'
    for _,key in ipairs({row[1],row[2]}) do
        sound_clues[key]=row
        for _,marker in ipairs({' (heard',' (услышано'}) do
            impressions[key..marker..')']=row[2]..' (услышано)'
            impressions[key..marker..' recently)']=row[2]..' (услышано недавно)'
            impressions[key..marker..' недавно)']=row[2]..' (услышано недавно)'
        end
    end
end
function G.encounters.sound_target(label)
    if heard_labels[label] then return 'Идти на звук — '..heard_labels[label] end
end
local spoor_caption
local native={}
for _,name in pairs(terrain) do native[G.lower(name)]=name end
function G.field_tile(s)
    if not s or s=='' then return nil end
    if s:find('^Track/Spoor') or s:find('^Следы: ') then return spoor_caption(s) end
    if s=='A Fire' or s=='a fire' then return 'огонь' end
    if G.named_shrine and (s:find('[Ss]hrine ') or s:find('[Сс]вятил') or s:find('[Сс]вятыня ')) then
        local shrine=G.named_shrine(s)
        if shrine then return shrine end
    end
    -- Old Tree House and The Home Tree only differed in the capital Д.
    if s=='Дерево-дом' then return terrain['tree house'] end
    local key=bare(s)
    if key:find('^an? ') or key:find('^the ') then return nil end
    if key:sub(-1)==')' then return terrain[key] or impressions[key] or rail(key) end
    if key:find('[',1,true) then
        local substance,mark=depth(key)
        local name=terrain[substance] or native[substance]
        if mark~='' and liquids[name] then return name..mark end
        return nil
    end
    return native[key] or terrain[key] or G.field_plant(key) or G.field_surface(key) or G.winter_tile(key,true)
        or (G.encounters.ground_layer(key))
end
-- The current case table has no entries for slopes, shrubs or pressed grass.
-- Limit the extra forms to labels used by movement and inspection.
local dative={
    ['морская пена']='морской пене',['лёгкая дымка']='лёгкой дымке',['миазмы']='миазмам',
    ['склон']='склону',['крутой склон']='крутому склону',['заснеженный склон']='заснеженному склону',
    ['кустарник']='кустарнику',['заснеженный кустарник']='заснеженному кустарнику',
    ['ступени']='ступеням',['заснеженные ступени']='заснеженным ступеням',['костёр']='костру',
    ['склон мутного пруда']='склону мутного пруда',['пастбище']='пастбищу',
    ['исток реки']='истоку реки',['водопад']='водопаду',['светящийся пол']='светящемуся полу',
    ['светящаяся преграда']='светящейся преграде',['полурасплавленная порода']='полурасплавленной породе',
    ['жуткая светящаяся яма']='жуткой светящейся яме',
}
local accusative={
    ['морская пена']='морскую пену',['лёгкая дымка']='лёгкую дымку',
    ['брод']='брод',['светящаяся преграда']='светящуюся преграду',
    ['полурасплавленная порода']='полурасплавленную породу',['жуткая светящаяся яма']='жуткую светящуюся яму',
}
local function tile_case(label,c)
    if label and label:find('^святилище ') then return G.adventure_site_form(label,c) end
    if c==3 and (label=='следы' or label:find('^следы: ')) then return (label:gsub('^следы','следам')) end
    if impression_forms[label] and impression_forms[label][c] then return impression_forms[label][c] end
    if regions[label] and regions[label][c] then return regions[label][c] end
    local name,mark=depth(label)
    if liquids[name] and (c==3 or c==4) then return liquids[name][c]..mark end
    local colony=label:match('^колония (.+)$')
    if colonies[colony] then
        if c==3 then return 'колонии '..colony end
        if c==4 then return 'колонию '..colony end
    end
    if c==3 and dative[label] then return dative[label] end
    if c==3 and label:find('^путь/пандус %(') then return (label:gsub('^путь/пандус','пути/пандусу')) end
    local base=G.without_snow(label)
    if c==3 and base~=label and dative[base] then
        return G.inflect(label:match('^[^ ]+'),3)..' '..dative[base]
    end
    local pressed_form=pressed_cases[base]
    if pressed_form and pressed_form[c] then
        if base==label then return pressed_form[c] end
        return G.inflect(label:match('^[^ ]+'),c)..' '..pressed_form[c]
    end
    if c==4 and accusative[label] then return accusative[label] end
    return G.inflect(label,c)
end
G.encounters.tile_case=tile_case
local on_foot={
    ['слякоть']=true,
    ['мелководье']=true,['вода']=true,['снег']=true,['свежий снег']=true,['глубокий снег']=true,
    ['грязь']=true,['трава']=true,['примятая трава']=true,['сухая трава']=true,['лужа']=true,
    ['лужа воды']=true,['лёд']=true,['песок']=true,['земля']=true,['склон']=true,
    ['поле']=true,['луг']=true,['пастбище']=true,['глина']=true,['почва']=true,['крутой склон']=true,
    ['камни']=true,['камешки']=true,
    ['глубокая вода']=true,['ледяная вода']=true,['мутная вода']=true,
    ['замёрзший пруд']=true,['замёрзшая река']=true,['замёрзшее озеро']=true,
    ['дорога']=true,['тропа']=true,['мост']=true,['каменный мост']=true,['деревянный мост']=true,
}
local function is_tree(label)
    local name,gender=tree_name(G.without_snow(label))
    return name and gender~=4
end
local rises={['склон']=true,['крутой склон']=true,['ступени']=true,['лестница']=true,['пандус']=true}
local function climb_route(label,way)
    if G.without_snow(label):find('^непригодн') then return end
    local grade=grades[label]
    if grade then
        if not way or grade[1]==way or grade[1]=='both' then return grade[2] end
        return
    end
    local stair,_,allowed=stair_tail(label)
    if allowed then
        if not way or allowed==way or allowed=='both' then return tile_case(stair,3) end
        return
    end
    local head=(label:match('^(.-) из ') or label):match('([^ ]+)$')
    if head=='подъём' or head=='спуск' then
        if way and way~=(head=='подъём' and 'up' or 'down') then return end
        return (tile_case(label,3):gsub(head..'у','склону',1))
    end
    if rises[G.without_snow(label)] or label=='склон мутного пруда' or head=='пандус' or head=='лестница' then
        return tile_case(label,3)
    end
end
-- A climbing handhold is distinct from a grapple or an inventory item.
-- Both the action menu and the report need the very same support.
local function support_kind(label)
    if not label then return end
    if is_tree(label) then return 'tree' end
    local base=G.without_snow(label)
    if base=='ствол' or base=='ветка' or base:find('^ствол ') or base:find('^ветка ') then return 'branch' end
    local head=(base:match('^(.-) из ') or base):match('([^ ]+)$')
    if head=='стена' or head=='колонна' then return 'wall' end
end
local function grip_event(s)
    local failed=s:match('^You fail to grab (.+)$') or s:match('^Не получилось ухватиться за (.+)$')
    local release=s:match('^You release your hold on (.+)$')
    local hang=s:match('^You hang from (.+)$')
    local raw=failed or release or hang or s:match('^You grab (.+)$')
    if not raw then return end
    local label=G.field_tile(raw)
    local support=support_kind(label)
    if not support then return end
    if hang then return 'Вы висите на '..tile_case(label,6) end
    if release then
        if support=='wall' then return 'Вы отцепляетесь от '..tile_case(label,2) end
        return 'Вы отпускаете '..tile_case(label,4)
    end
    return (failed and 'Вам не удаётся ухватиться за ' or 'Вы хватаетесь за ')..tile_case(label,4)
end
-- Combat sees "You grab ..." first in the journal. Both handlers strip
-- terminal punctuation before dispatching and restore it afterwards.
G.encounters.terrain_grip=grip_event
-- DF keeps the shortcut and compass suffix outside this command.
local field_commands={
    ['Climb to ']='climb',['Взобраться на ']='climb',['Hang from ']='hang',['Повиснуть на ']='hang',
    ['Fell ']='fell',['Срубить ']='fell',['Hold ']='hold',['Ухватиться за ']='hold',['Держать ']='hold',
    ['Release hold on ']='release',['Отпустить ']='release',
    ['Climb down ']='down',['Карабкаться вниз ']='down',
}
-- Map options are made from a verb, the nearby object, and the compass
-- suffix handled by near_action. Only interpret verbs for their actual
-- targets. For example, "Pick" also means harvesting a plant.
local use_verbs={}
local function interaction(aliases,object,action)
    for _,word in ipairs(aliases) do use_verbs[word]={object,action} end
end
interaction({'Bash down','Сбить','Выбить'},'дверь','Выбить ')
interaction({'Break in','Вломиться в','Выломать'},'люк','Выломать ')
interaction({'Topple','Опрокинуть'},'статуя','Опрокинуть ')
interaction({'Lower','Опустить'},'ведро','Опустить ')
interaction({'Raise','Поднять'},'ведро','Поднять ')
interaction({'Guide','Толкать','Провести'},'вагонетка','Провести ')
interaction({'Push','Толкнуть'},'вагонетка','Толкнуть ')
interaction({'Pull','Потянуть','Дёрнуть'},'рычаг','Дёрнуть ')
interaction({'Pick','Сорвать','Вскрыть'},'замок','Вскрыть ')
local function use_object(s)
    local verb,what=s:match('^([^ ]+) (.+)$')
    if verb=='Bash' or verb=='Break' or verb=='Вломиться' then
        verb,what=s:match('^([^ ]+ [^ ]+) (.+)$')
    end
    local entry=use_verbs[verb]
    if not entry or what:find('[«»"%[%]]') then return end
    local target=bare(what)
    if entry[1]=='рычаг' then
        if target=='lever' or target=='рычаг' then return 'Дёрнуть рычаг' end
        return
    elseif entry[1]=='замок' then
        if target=='lock' or target=='замок' then return 'Вскрыть замок' end
        return
    elseif entry[1]=='люк' then
        target=target:gsub('hatch$','hatch cover')
    elseif entry[1]=='ведро' and (target=='well bucket' or target=='ведро колодца') then
        return entry[2]..'ведро колодца'
    end
    local item,g=G.gear_phrase(target,1,'your')
    if not item or not g then return end
    local head=item:match('^(.-) из ') or item
    if head:match('([^ ]+)$')==entry[1] then
        return entry[2]..G.gear_case(item,4)
    end
end
-- L25151-54 combines Ride + the cart + a push-off direction. A separate
-- compass suffix, when present, is the location of the cart itself.
local function ride_cart(s,room,has_suffix)
    local rest=s:match('^Ride (.+)$') or s:match('^Оседлать (.+)$') or s:match('^Сесть в (.+)$')
    if not rest then return end
    local what,side,kick=rest
    for _,marker in ipairs{', push off toward',', толкнуть вперёд',', поехать на'} do
        local pos=rest:find(marker,1,true)
        if pos then
            what=rest:sub(1,pos-1)
            local target=G.trim(rest:sub(pos+#marker))
            kick=target=='' and has_suffix
            side=G.encounters.bearing(bare(target):gsub('^на ',''))
            if not side and not kick then return end
            break
        end
    end
    if what:find('[«»"%[%]]') or what:find(', ',1,true) then return end
    local item,g=G.gear_phrase(what:gsub('^[Tt]he ',''),1,'your')
    if not item or not g then return end
    local plain=G.gear_marks(item)
    local base=plain:match('^(.-) из ') or plain
    if base:match('([^ ]+)$')~='вагонетка' then return end
    local board='Сесть в '..G.gear_case(item,4)
    if not side then return board..(kick and ' и оттолкнуться' or '') end
    local label=board..' и поехать на '..side
    if room and #label>room then return 'Ехать на '..side..' — '..item end
    return label
end
function G.encounters.field_action(s,room,has_suffix)
    local object=use_object(s) or ride_cart(s,room,has_suffix)
    if object then return object end
    -- Dismount points to the destination tile. Mount and Stop leading
    -- point to an animal. Only decline a known species, never a pet's name.
    if s=='Dismount to' or s=='Спешиться —' or s=='Сойти с' then return 'Спешиться' end
    local dest=s:match('^Dismount to (.+)$') or s:match('^Спешиться — (.+)$') or s:match('^Сойти с (.+)$')
    if dest then
        local side=G.encounters.bearing(bare(dest))
        if side then return 'Спешиться ('..G.cap(side)..')' end
        local tile=G.field_tile(dest)
        if tile then return 'Спешиться — '..tile end
        return
    end
    local mount=s:match('^Mount (.+)$') or s:match('^Сесть верхом на (.+)$') or s:match('^Сесть верхом (.+)$')
    local lead=s:match('^Lead (.+)$') or s:match('^Вести (.+)$')
    local pet=s:match('^Claim (.+)$') or s:match('^Запрос (.+)$') or s:match('^Взять (.+)$')
    if pet then
        pet=pet:match('^(.+) as pet$') or pet:match('^(.+) питомцем$') or pet:match('^(.+) в питомцы$')
    end
    local beast=mount or lead or pet or s:match('^Stop leading (.+)$')
        or s:match('^Перестать вести (.+)$') or s:match('^Хватит вести (.+)$')
    if beast then
        local key=beast:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
        local species=G.gear_species(key)
        local label=species and G.encounters.species_form(species,4)
        if not label then return end
        if pet then return 'Взять '..label..' в питомцы' end
        if lead then return 'Вести '..label end
        return (mount and 'Сесть верхом на ' or 'Перестать вести ')..label
    end
    for prefix,kind in pairs(field_commands) do
        if s:sub(1,#prefix)==prefix then
            local label=G.field_tile(s:sub(#prefix+1))
            if not label then return end
            local support=support_kind(label)
            local tree=support=='tree'
            if kind=='fell' and tree then return 'Срубить '..tile_case(label,4) end
            if kind=='climb' and (support or climb_route(label)) then return 'Взобраться на '..tile_case(label,4) end
            if kind=='hold' and support then return 'Ухватиться за '..tile_case(label,4) end
            if kind=='hang' and support then return 'Повиснуть на '..tile_case(label,6) end
            if kind=='release' and support=='wall' then return 'Отцепиться от '..tile_case(label,2) end
            if kind=='release' and support then return 'Отпустить '..tile_case(label,4) end
            local route=kind=='down' and climb_route(label,'down')
            if route then return 'Спуститься по '..route end
            if kind=='down' and tree then return 'Спуститься с '..tile_case(label,2) end
            return
        end
    end
end
local function is_floor(name)
    if not name then return end
    local base=name:match('^(.-) из ') or name
    return base=='пол' or base:find(' пол$') or base=='пол пещеры' or base:find(' пол пещеры$')
end
local function footing(raw)
    local tile=G.field_tile(raw)
    local substance=liquids[depth(tile)]
    if substance and substance[5] then return tile_case(tile,3) end
    local base=G.without_snow(tile)
    if regions[base] and regions[base].kind=='land' then return tile_case(tile,3) end
    if base and (on_foot[base] or soil_spots[base] or is_floor(base) or grass_cover(base) or climb_route(tile)) then
        return tile_case(tile,3)
    end
end
local wading_surfaces={
    ['мелководье']=true,['глубокая вода']=true,['ледяная вода']=true,['мутная вода']=true,
    ['грязь']=true,['лужа']=true,['лужа воды']=true,['слякоть']=true,
    ['снег']=true,['свежий снег']=true,['глубокий снег']=true,
}
local function wading_ground(raw)
    local tile=G.field_tile(raw)
    local liquid=liquids[depth(tile)]
    if liquid and liquid[5] or wading_surfaces[tile] then return tile_case(tile,3) end
end
local function walking(raw,dir,through,wading)
    local ground,point=raw:match('^(.+) to the (.+)$')
    local way=compass(dir or point,'to')
    if (dir or point) and not way or dir and point then return end
    ground=ground or raw
    local resolve=wading and wading_ground or footing
    local surface=resolve(ground) or G.gear_series(ground,resolve)
    if surface then
        local verb=wading and surface~='мелководью' and 'Вы бредёте ' or 'Вы идёте '
        return verb..(way and way..' ' or '')..'по '..surface
    end
    if wading then return end
    local tile=G.field_tile(ground)
    if through and (air_spots[tile] or tile=='паутина') then
        local verb=tile=='паутина' and 'Вы пробираетесь ' or 'Вы идёте '
        return verb..(way and way..' ' or '')..'сквозь '..tile_case(tile,4)
    end
    local base=G.without_snow(tile)
    if not way and base then
        local _,gender=tree_name(base)
        if gender==4 then return 'Вы идёте между '..tile_case(tile,5) end
        if base=='кусты' or base=='кустарник' or base:find('^кусты ') or base:find(' кусты$')
            or base:find(' лозы$') or base=='каперсники' then
            return 'Вы пробираетесь сквозь '..tile
        end
    end
end
local standing={
    ['болотистая местность']='в болотистой местности',['мангровое болото']='на мангровом болоте',
    ['гора']='на горе',['горы']='в горах',['холм']='на холме',['холмы']='на холмах',
    ['ледник']='на леднике',['пещера']='в пещере',['тундра']='в тундре',['тайга']='в тайге',
    ['луга']='на лугах',['луга умеренного пояса']='на лугах умеренного пояса',['тропические луга']='на тропических лугах',
    ['пустыня']='в пустыне',['песчаная пустыня']='в песчаной пустыне',['бесплодные земли']='на бесплодных землях',
    ['каменистая пустошь']='на каменистой пустоши',['саванна']='в саванне',
    ['саванна умеренного пояса']='в саванне умеренного пояса',['тропическая саванна']='в тропической саванне',
    ['кустарники умеренного пояса']='среди кустарников умеренного пояса',
    ['тропические кустарники']='среди тропических кустарников',
    ['редколесье']='в редколесье',['густой лес']='в густом лесу',
    ['хвойный лес умеренного пояса']='в хвойном лесу умеренного пояса',
    ['широколиственный лес умеренного пояса']='в широколиственном лесу умеренного пояса',
    ['тропический хвойный лес']='в тропическом хвойном лесу',
    ['сухой тропический лиственный лес']='в сухом тропическом лиственном лесу',
    ['влажный тропический лиственный лес']='во влажном тропическом лиственном лесу',
    ['слякоть']='в слякоти',
    ['мелководье']='на мелководье',['вода']='в воде',['глубокая вода']='в глубокой воде',
    ['снег']='в снегу',['лёд']='на льду',['грязь']='в грязи',['лужа']='в луже',['трава']='в траве',
    ['склон']='на склоне',['мост']='на мосту',['земля']='на земле',
    ['склон мутного пруда']='на склоне мутного пруда',
    ['светящийся пол']='на светящемся полу',
    ['поле']='в поле',['заснеженное поле']='в заснеженном поле',['луг']='на лугу',['лес']='в лесу',
    ['свежий снег']='в свежевыпавшем снегу',['глубокий снег']='в глубоком снегу',['сугроб']='в сугробе',
    ['ручей']='в ручье',['брод']='на броду',['лужа воды']='в луже воды',
    ['ледяная вода']='в ледяной воде',['мутная вода']='в мутной воде',
    ['крутой склон']='на крутом склоне',['заснеженный склон']='на заснеженном склоне',
    ['ступени']='на ступенях',['заснеженные ступени']='на заснеженных ступенях',
    ['деревянный мост']='на деревянном мосту',['каменный мост']='на каменном мосту',
    ['замёрзший пруд']='на замёрзшем пруду',
}
for _,name in ipairs({'песок','почва','глина','камни','камешки','дорога','тропа','пастбище','лестница',
        'замёрзшее озеро','замёрзшая река'}) do
    standing[name]='на '..G.inflect(name,6)
end
local function location(label,before_noun)
    if not label then return end
    local name,mark=depth(label)
    local spot=standing[name] or soil_spots[name] or air_spots[name] or liquids[name] and liquids[name][5]
        or regions[name] and regions[name][6]
    if spot then return spot..mark end
    local base=G.without_snow(name)
    if base~=name then
        local plain=standing[base] or soil_spots[base]
        if plain then
            local prep,noun=plain:match('^([^ ]+) (.+)$')
            return prep..' '..G.inflect(name:match('^[^ ]+'),6)..' '..noun
        end
    end
    if grass_cover(base) then
        local here=tile_case(name,6)
        if name:find(' мох$') then return 'на '..here:gsub(' мхе$',' мху') end
        return 'в '..here
    end
    if is_floor(name) then
        local here=(' '..G.inflect(name,6)..' '):gsub(' поле ',' полу ',1)
        return 'на'..here:sub(1,-2)
    end
    if climb_route(name) then
        local stair,way=stair_tail(name)
        local here='на '..tile_case(stair,6)
        if way~='' then return here..', ведущей'..way..(before_noun and ',' or '') end
        return here
    end
end
local waterways={['ручей']=true}
for name,region in pairs(regions) do
    if region.kind=='river' or region.kind=='water' then waterways[name]=true end
end
local function blocked_route(raw)
    local tile=G.field_tile(raw)
    local area=regions[tile]
    if area and (area.kind=='sign' or area.kind=='mineral') then return end
    if area and area.kind=='sea' then return 'Вы не можете пересечь '..tile_case(tile,4) end
    if waterways[tile] then return 'Вы не можете переправиться через '..tile_case(tile,4) end
    if area or tile=='вода' or tile=='лёд' or tile=='снег' or tile=='грязь' or tile=='пропасть' then
        return 'Вы не можете пройти через '..tile_case(tile,4)
    end
end
local function crossing(s)
    local entry=s:match('^You enter (.+)$') or s:match('^Вы входите в (.+)$')
    local site=entry or s:match('^You leave (.+)$') or s:match('^You exit (.+)$')
        or s:match('^Вы покидаете (.+)$') or s:match('^Вы выходите из (.+)$')
    if site and G.route_site then
        -- Use the map's label for an unnamed site. A name after a site type
        -- must be passed through in its original case.
        local key=site:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
        local label=key==G.uncap(key) and terrain[key]
        local dest=label and G.route_site(label,not entry) or G.route_site(site,not entry)
        if not dest then return end
        if not entry then return 'Вы покидаете '..dest end
        return (dest:find('^на ') and 'Вы приходите ' or 'Вы входите ')..dest
    end
    local place=s:match('^You are standing in (.+)$') or s:match('^You are standing on (.+)$')
    if place then
        local spot=location(G.field_tile(place))
        if spot then return 'Вы стоите '..spot end
        return
    end
    local blocked=s:match('^You cannot travel through the (.+)$') or s:match('^Вы не можете путешествовать сквозь (.+)$')
        or s:match('^Вы не можете пройти через (.+)$')
    if blocked then return blocked_route(blocked) end
    local route=s:match('^Traveling through (.+)$') or s:match('^Путь через (.+)$')
    if route then
        local tile=G.field_tile(route)
        local area=regions[tile]
        if heard_labels[tile] or area and (area.kind=='sign' or area.kind=='mineral') then return end
        if tile then return 'Путь через '..tile_case(tile,4) end
        return
    end
    local ford=s:match('^You ford (.+)$')
    local side,wade=s:match('^You wade ([^ ]+) through (.+)$')
    wade=wade or s:match('^You wade through (.+)$') or s:match('^You are wading through (.+)$')
    if ford or wade then
        local tile=G.field_tile(ford or wade)
        if not side and (tile=='ручей' or regions[tile] and regions[tile].kind=='river') then
            return 'Вы переходите '..tile_case(tile,4)..' вброд'
        end
        if wade then return walking(wade,side,true,true) end
        if tile=='мелководье' then return 'Вы идёте по мелководью' end
        return
    end
    local swim=s:match('^You swim across (.+)$')
    local object=swim or s:match('^You cross (.+)$')
    if object then
        local tile=G.field_tile(object)
        if not tile then return end
        if swim and waterways[tile] then return 'Вы переплываете '..tile_case(tile,4) end
        if swim then return end
        if tile=='мост' or tile:find(' мост$') then return 'Вы переходите по '..tile_case(tile,3) end
        if tile=='ручей' then return 'Вы переходите через ручей' end
        if waterways[tile] then return 'Вы переправляетесь через '..tile_case(tile,4) end
        return
    end
    local dir,ground=s:match('^You walk ([^ ]+) through (.+)$')
    ground=ground or s:match('^You walk through (.+)$') or s:match('^You are walking through (.+)$')
    if ground then return walking(ground,dir,true) end
    ground=s:match('^You walk across (.+)$') or s:match('^You walk on (.+)$')
    if ground then return walking(ground) end
    local verb,way,raw=s:match('^You ([a-z]+) ([a-z]+) (.+)$')
    if verb~='climb' and verb~='walk' and verb~='go' then return end
    if way~='up' and way~='down' and not (verb=='climb' and way=='to') then return end
    local label=G.field_tile(raw)
    if not label then return end
    local route=climb_route(label,way)
    if route then
        return (way=='down' and 'Вы спускаетесь по ' or 'Вы поднимаетесь по ')..route
    end
    local base=G.without_snow(label)
    if verb=='climb' and (base=='ствол' or base:find('^ствол ')) then
        return (way=='down' and 'Вы спускаетесь по ' or 'Вы забираетесь по ')..tile_case(label,3)
    end
    if verb=='climb' and is_tree(label) then
        if way=='down' then return 'Вы спускаетесь с '..tile_case(label,2) end
        return 'Вы забираетесь на '..tile_case(label,4)
    end
end

-- The stain glossary supplies the singular creature names. A plural
-- candidate is usable only if the existing name table and the animate
-- Russian declension both recognise it. Never guess a plural from an
-- arbitrary report word (for example a person's surname).
local groups={}
do
    local exceptions={cyclops='cyclopes',merperson='merpeople',antman='antmen',
        ['giant walrus']='giant walruss'}
    local function group_key(key)
        if exceptions[key] then return exceptions[key] end
        if key:find('muskox$') then return key..'en' end
        if key:find(' man$') or key:find('woman$') then return key:sub(1,-4)..'men' end
        if key:find('wolf$') or key:find('dwarf$') or key:find('elf$') or key:find('calf$') then
            return key:sub(1,-2)..'ves'
        end
        if key:find('goose$') and not key:find('mongoose$') then return key:sub(1,-6)..'geese' end
        if key:find('louse$') then return key:sub(1,-6)..'lice' end
        if key:find('mouse$') then return key:sub(1,-6)..'mice' end
        if key:find('[^aeiou]y$') then return key:sub(1,-2)..'ies' end
        if key:find('[cs]h$') or key:find('[sxz]$') or key:find('dingo$') then return key..'es' end
        return key..'s'
    end
    for raw in pairs(G.d.stain_species) do
        local key=group_key(raw)
        local name=G.thing(key)
        local forms=G.cases[name]
        if forms and forms[2]==forms[4] and forms[1]~=forms[2]
            and not G.gear_species(name) and not G.gear_species(key) then
            groups[key],groups[name]=name,name
        end
    end
    for _,key in ipairs({'raven hatchlings','giant raven hatchlings'}) do
        local label=G.thing(key)
        if label:find('^детёныши ') then groups[key],groups[label]=label,label end
    end
    groups['snow goats']=groups['mountain goats']
    for key,label in pairs(G.wapiti_groups) do groups[key],groups[label]=label,label end
end
-- A report can name a single numbered fighter or a species in the
-- plural. Keep the same strict check available to other event handlers.
function G.encounters.group_name(raw)
    if not raw then return end
    local key=G.lower(raw)
    return groups[key:match('^the (.+)$') or key]
end
local function animal(raw,c)
    local key=bare(raw)
    if key=='snow goat' then key='mountain goat' end
    local name=G.gear_species(key)
    if name then return G.encounters.species_form(name,c) end
    local group=groups[key] and G.encounters.group_name(raw)
    if group then return G.encounters.species_form(group,c) end
end
local singular={'is','was','попадает','может','барахтается'}
local everyone={'is','was','попадают','могут','барахтаются'}
local field_voices={
    i={'am','was','попадаю','могу','барахтаюсь'},you={'are','were','попадаете','можете','барахтаетесь'},
    we={'are','were','попадаем','можем','барахтаемся'},they={'are','were','попадают','могут','барахтаются'},
    everyone=everyone,everybody=everyone,he=singular,she=singular,it=singular,
}
for en,ru in pairs({i='я',we='мы',you='вы',they='они',he='он',she='она',it='оно'}) do
    field_voices[ru]=field_voices[en]
end
local function field_subject(who,be)
    local voice=field_voices[G.lower(who)]
    if voice then
        if be and be~=voice[1] and be~=voice[2] then return end
        return G.cap(G.personal(who,1)),voice
    end
    local _,personal=G.wapiti_actor(who)
    if personal then return who,singular end
    local group=groups[bare(who)]
    if group then
        if G.lower(who):find('^an? ') or be and be~='are' and be~='were' then return end
        return G.cap(group),field_voices.they
    end
    if be and be~='is' and be~='was' then return end
    local subject,number=who:match('^(.+)( %d+)$')
    subject=subject or who
    if G.personal(subject,1) then return end
    if number and groups[bare(subject)] then return end
    local actor=animal(subject,1) or G.encounters.actor(subject,1)
    if actor then return G.cap(actor)..(number or ''),singular end
end
-- Limit the override of the generic substance template to environmental
-- clouds. Bursts of steam, lava mist and flames have their own messages.
local function in_cloud(s)
    if not s:find(' caught in a cloud of ',1,true) then return end
    local who,be,raw=s:match('^(.+) ([a-z]+) caught in a cloud of (.+)$')
    if not who then return end
    local key=G.lower(raw)
    local cloud=cloud_forms[matter[key] or key]
    if not cloud then return end
    local actor,voice=field_subject(who,be)
    if actor then return actor..' '..voice[3]..' в облако '..cloud end
end
-- Recognise the entire action before generic report slots can read a
-- pike as a weapon or a snow goat as an object made of snow.
local function flounder(s,last)
    if last~='water' and last~='lava' and last~='magma' then return end
    local who,ending=s:match('^(.+) flounder(s?) in the [a-z]+$')
    if not who then return end
    local actor,voice=field_subject(who)
    if not actor then
        -- Creature raws list separate bear species, not the generic noun.
        local key=bare(who)
        local number=key:match('^bear( %d+)$')
        if key=='bear' or number then actor,voice='Медведь'..(number or ''),singular
        elseif key=='bears' and not G.lower(who):find('^an? ') then actor,voice='Медведи',field_voices.they
        elseif key==G.lower(who) and not who:find('[%d«»%[%]{}():,.!?"*]') then
            -- A personal name such as Pike Hammer is not an item description.
            for part in who:gmatch('[^ ]+') do
                if G.uncap(part)==part then return end
            end
            actor,voice=who,singular
        end
    end
    if not voice or (ending=='s')~=(voice[1]=='is') then return end
    return actor..' '..voice[5]..' в '..liquids[terrain[last]][3]
end
local function located(s)
    local what,side=s:match('^(.+) to the (.+)$')
    if not what then what,side=s:match('^(.+) in the (.+)$') end
    if not what then what,side=s:match('^(.+) на (.+)$') end
    local place=compass(side,'at')
    if place then return what,place,side end
    return s
end
local noises={
    noise='шум',grinding='скрежет',['помол']='скрежет',['скрежет']='скрежет',
    scream='крик',footsteps='шаги',howl='вой',growl='рычание',growling='рычание',roar='рёв',rustling='шорох',
    ['шум']='шум',['крик']='крик',['шаги']='шаги',['вой']='вой',['рычание']='рычание',['рёв']='рёв',['шорох']='шорох',
}
local fittings={['дверь']=true,['двери']=true,['люк']=true,['люки']=true,
    ['шлюз']=true,['шлюзы']=true,['решётка']=true,['решётки']=true}
local motion_verbs={
    open='открыва',opens='открыва',['открывается']='открыва',['открываются']='открыва',
    close='закрыва',closes='закрыва',['закрывается']='закрыва',['закрываются']='закрыва',
}
local function opening(key,heard)
    local noun,verb=key:match('^(.+) ([^ ]+)$')
    local stem=motion_verbs[verb]
    if not stem or noun:find('[«»%[%]*"]') then return end
    if noun=='hatch' then noun='hatch cover' elseif noun=='hatches' then noun='hatch covers' end
    local item,g=G.item_name(noun)
    if not item or not g then return end
    local head=item:match('^(.-) из ') or item
    if not fittings[head:match('([^ ]+)$')] then return end
    if not heard and ((verb=='open' or verb=='close') and g~=4 or (verb=='opens' or verb=='closes') and g==4) then
        return
    end
    local action=stem..(g==4 and 'ются' or 'ется')
    if heard then return action..' '..item end
    return G.cap(item)..' '..action
end
local audible={' слышен ',' слышна ',' слышно ',' слышны '}
local function sound_place(raw)
    local what,dir=raw:match('^(.+) from the (.+)$')
    if not what then what,dir=raw:match('^(.+) с (.+)$') end
    if dir then
        local origin=compass(dir,'from')
        if origin then return what,nil,origin,dir end
        return raw
    end
    local source,place=located(raw)
    return source,place
end
local function sound_name(key,acc)
    local clue=sound_clues[key]
    local name=clue and clue[3] or noises[key]
    if not name then return end
    local gender=clue and clue[4] or name=='шаги' and 4 or name=='рычание' and 3 or 1
    if acc and gender==2 then name=G.inflect(name,4) end
    return name,gender
end
local function separate_sound(part)
    local noun,place,origin=sound_place(part)
    if not (place or origin) then return end
    local name=sound_name(bare(noun),true)
    if name then return name..' '..(place or origin) end
end
local function sound(raw)
    local source,place,origin,dir=sound_place(raw)
    local key=bare(source)
    local distance=key:match('^distant (.+)$') or key:match('^вдали (.+)$')
    local near=key:match('^nearby (.+)$') or key:match('^(.+) nearby$') or key:match('^поблизости (.+)$')
    local detail=distance or near or key
    local direct=not (origin or distance or near)
    local name,gender=sound_name(detail,direct)
    if not name and (raw:find(' and ',1,true) or raw:find(' и ',1,true)) then
        -- A single final direction qualifies the whole group. If an
        -- earlier noun has its own bearing, every part must supply one.
        if (distance or near) and origin then return end
        name,gender=G.gear_series(detail,function(word) return sound_name(bare(word),direct) end)
        if not name then
            local separate=G.gear_series(raw,separate_sound)
            if separate then return 'Вы слышите '..separate end
            return
        end
    end
    if not name and not origin then
        local event=opening(detail,true)
        if event then
            local at=distance and 'вдали ' or near and 'поблизости ' or ''
            return 'Вы слышите, как '..at..(place and place..' ' or '')..event
        end
    end
    if not name then return end
    if origin then
        if place then return end
        if near then return 'Поблизости, '..compass(dir,'toward')..' от вас,'..audible[gender]..name end
        if distance then
            name=G.agree('далёкий',gender)..' '..name
        end
        return G.cap(origin)..(gender==4 and ' доносятся ' or ' доносится ')..name
    end
    local at=place and ' '..place or ''
    if distance or near then
        return (distance and 'Вдалеке' or 'Поблизости')..at..audible[gender]..name
    end
    return 'Вы слышите '..name..at
end

local scents={
    brimstone='серы',['freshly-baked goods']='свежей выпечки',soot='сажи',filth='нечистот',
    soil='земли',vomit='рвоты',smoke='дыма',['cooked flesh']='приготовленного мяса',
    ['bug innards']='внутренностей насекомого',
    ['сера']='серы',['свежая выпечка']='свежей выпечки',['сажа']='сажи',['нечистоты']='нечистот',
    ['почва']='земли',['рвота']='рвоты',['дым']='дыма',['приготовленное мясо']='приготовленного мяса',
    ['внутренности жука']='внутренностей насекомого',
}
local function scent(raw) return scents[G.lower(raw)] end

-- The surface on which a trace is visible is not necessarily the place
-- where the adventurer is standing ("на снегу" versus "в снегу").
local surfaces={
    snow='на снегу',['снег']='на снегу',['fresh snow']='на свежем снегу',['свежий снег']='на свежем снегу',
    dust='в пыли',['пыль']='в пыли',
}
local visibility={
    fresh={'свежий','свежие'},faint={'едва заметный','едва заметные'},
    deep={'глубокий','глубокие'},shallow={'неглубокий','неглубокие'},
    light={'слабый','слабые'},vague={'нечёткий','нечёткие'},old={'старый','старые'},
    unintelligible={'неразборчивый','неразборчивые'},
}
local trace_words={
    ['след']='track',['следы']='tracks',['отпечаток']='imprint',['отпечатки']='imprints',
}
local trace_quality={
    ['неразборчивый']='unintelligible',['неразборчивые']='unintelligible',
    ['свежий']='fresh',['свежие']='fresh',['слабый']='faint',['свет']='light',
    ['поверхностный']='shallow',['неопределённый']='vague',['глубокий']='deep',['глубокие']='deep',
    ['неглубокий']='shallow',['неглубокие']='shallow',['нечёткий']='vague',['нечёткие']='vague',
    ['лёгкий']='light',['лёгкие']='light',
}
local traces={
    track='след',tracks='следы',print='отпечаток',imprint='отпечаток',
    footprint='след ноги',footprints='следы ног',prints='отпечатки',imprints='отпечатки',
}
local print_case={}
local function print_name(original,name)
    if not name then return end
    local form=G.inflect(name,2)
    print_case[original],print_case[name]=form,form
end
for part,name in pairs({paw='лапа',hoof='копыто',foot='ступня',hand='кисть',footwear='обувь'}) do
    print_name(part,name)
end
for _,item in ipairs({'boot','shoe'}) do print_name(item,G.item_name(item)) end
for side,ru in pairs({['left ']='левый ',['right ']='правый '}) do
    for _,part in ipairs({'paw','hoof','foot','hand','front paw','rear paw','front hoof','rear hoof','boot','shoe'}) do
        local key=side..part
        local name=(part=='boot' or part=='shoe') and G.item_name(key) or G.encounters.body(key)
        if name then
            print_name(key,name)
            local noun=name:match('^[^ ]+ (.+)$')
            local form=print_case[key]
            print_case[ru..part],print_case[ru..noun],print_case[side..noun]=form,form,form
        end
    end
end
local function trace_owner(source)
    local plural=source:match("^(.+s)'$")
    if plural and groups[plural] then return animal(plural,2) end
    return animal(source:match("^(.+)'s$") or source,2)
end
local function track(raw,overlay)
    local key=bare(raw):gsub('^едва заметный ','faint '):gsub('^едва заметные ','faint ')
    if key=='broken vegetation' or key=='сломанные растения' then return 'сломанные растения' end
    local detail,by=key:match('^(.-) of (.+)$')
    local suffix=''
    if by then
        local creature=animal(by,2)
        if not creature then return end
        key,suffix=detail,' '..creature
    end
    local word=key:match('([^ ]+)$')
    local kind=trace_words[word] or word
    local label=traces[kind]
    if not label then return end
    local quality,rest=key:match('^([^ ]+) (.+)$')
    local forms=visibility[trace_quality[quality] or quality]
    if forms then
        label=forms[kind:sub(-1)=='s' and 2 or 1]..' '..label
        key=rest
    end
    if key==word then return label..suffix end
    local source=key:sub(1,-#word-2)
    -- In the track view the native suffix " print" becomes " след".
    -- After a limb or piece of footwear this means an impression.
    local imprint=overlay and word=='след' and label:gsub('след$','отпечаток') or label
    if print_case[source] then return imprint..' '..print_case[source]..suffix end
    if by then return end -- Do not accept two different owners.
    local owner=source=='animal' and 'животного' or trace_owner(source)
    if owner then return label..' '..owner end
    -- Either side can have several words (e.g. "snow goat left rear hoof").
    for cut in source:gmatch('() ') do
        local limb=print_case[source:sub(cut+1)]
        if limb then
            owner=trace_owner(source:sub(1,cut-1))
            if owner then return imprint..' '..limb..' '..owner end
        end
    end
end
-- Parse slash-delimited information only inside DF's track heading.
-- The direction in "/NW" belongs to the trace, not to the player's
-- action, which can independently carry a trailing "(SE)".
spoor_caption=function(s)
    if s=='Track/Spoor' then return 'следы' end
    local raw=s:match('^Track/Spoor: (.+)$') or s:match('^Следы: (.+)$')
    if not raw then return end
    local own=raw:match("^(.+)/yours or companion's$") or raw:match('^(.+)/ваши или ваших спутников$')
    local detail=own or raw
    local flags=own and '/ваши или ваших спутников' or ''
    if detail:find('/',1,true) then
        local body,dir=detail:match('^([^/]+)/([^/]+)$')
        local code=dir and G.encounters.track_code(dir)
        if not code then return end
        detail,flags=body,'/'..code..flags
    end
    local key=G.lower(detail)
    local unknown=key=='unintelligible' or key=='неразборчивый' or key=='неразборчивые'
    local title=unknown and 'неразборчивые' or track(detail,true) or animal(detail,1)
    if title then return 'следы: '..title..flags end
end
local function inspected(subject)
    local tile=G.field_tile(subject)
    if heard_labels[tile] then return end
    return animal(subject,4) or tile and tile_case(tile,4)
end
function G.encounters.field_inspection(subject)
    if subject:sub(-1)==')' then
        local sound=heard_labels[impressions[G.lower(subject)]]
        if sound then return 'место — '..sound end
    end
    return inspected(subject)
end
local extras={
    [' and another small creature']=' и ещё одно мелкое существо',
    [' and some other small creatures']=' и ещё несколько мелких существ',
}
local function found_site(raw)
    local name,kind=raw:match('^"([^"]+)", (.+)$')
    if not name then name,kind=raw:match('^«([^«»]+)», (.+)$') end
    -- In the game font bytes 128..159 are Cyrillic capital letters.
    if not name or name:find('[%z\1-\31\127"«»%[%]]') or name:find('^ ') or name:find(' $') then return end
    local label=G.field_tile(kind)
    if not regions[label] or regions[label].kind~='site' then return end
    -- Preserve the name verbatim unless it matches a known site in this
    -- world. A word like "Arrow" is not a request for an item translation.
    if name:find('[a-zA-Z]') and G.saved_site then
        local known=G.saved_site(name,1)
        if known then name=known:match('«([^«»]+)»$') or name end
    end
    return 'Вы обнаружили '..tile_case(label,4)..' «'..name..'»'
end
local function search(s)
    local struck=s:match('^You have struck (.+)$') or s:match('^Вы нашли (.+)$')
    if struck then
        local ore=struck:match('^(.+)! +Praise the miners$') or struck:match('^(.+)! +Слава шахтёрам$')
        local raw=G.lower(ore or struck)
        local acc=finds[raw]
        if not acc and raw:find('^[a-z][a-z %-]+s$') then acc=finds[G.natural_item(raw)] end
        if acc then return 'Вы нашли '..acc..(ore and '! Слава шахтёрам' or '') end
    end
    local nest=s:match("^You've found a colony of (.+)$") or s:match('^Вы нашли колонию (.+)$')
    if nest then
        local extra=''
        for original,translated in pairs(extras) do
            local ending=nest:sub(-#original)==original and original or translated
            if nest:sub(-#ending)==ending then
                nest,extra=nest:sub(1,-#ending-1),translated
                break
            end
        end
        local genitive=colonies[G.lower(nest)]
        if genitive then return 'Вы нашли колонию '..genitive..extra end
        return
    end
    local raw=s:match("^You've located an? (.+)$") or s:match('^You have discovered an? (.+)$')
    if raw and (raw:find('^an? ') or raw:find('^the ')) then return end
    raw=raw or s:match('^Вы обнаружили (.+)$') or s:match('^You have located (.+)$')
    if not raw then return end
    if raw:find('^["«]') then return found_site(raw) end
    local what=raw:match('^(.+) right under you$') or raw:match('^(.+) прямо под вами$')
    local where
    if what then
        where='прямо под собой'
    else
        local side
        what,side=raw:match('^(.+) above and (.+)$')
        if not what then what,side=raw:match('^(.+) сверху и (.+)$') end
        local level=what and 'выше' or 'ниже'
        if not what then what,side=raw:match('^(.+) below and (.+)$') end
        if not what then what,side=raw:match('^(.+) снизу и (.+)$') end
        if side then
            local bearing=compass(side:gsub('^to the ',''):gsub('^к ',''),'toward')
            if not bearing then return end
            where=level..' и '..bearing..' от вас'
        else
            what,where=located(raw)
        end
    end
    local noun=inspected(what)
    if noun then return 'Вы обнаружили '..noun..(where and ' '..where or '') end
end
local function visible(raw)
    return track(raw) or inspected(raw)
end
local function sight_phrase(raw,lead,inspect)
    local what,where,side=located(raw)
    local detail,ground=what:match('^(.+) [io]n (.+)$')
    -- "вход в крепость" and "дом на дереве" are complete map labels.
    if not detail and not native[what] then
        detail,ground=what:match('^(.+) на (.+)$')
        if not detail then detail,ground=what:match('^(.+) в (.+)$') end
        if detail and native[bare(what)] then detail,ground=nil,nil end
    end
    local at=ground and (surfaces[bare(ground)] or location(G.field_tile(ground),lead and not where))
    if ground and not at then return end
    local subject=detail or what
    -- A list without a common ending must give every sight a location.
    -- Do not move an ambiguous bearing from one subject to another.
    if not lead then
        if not (where or at) then return end
        local label=track(subject) or inspect==4 and inspected(subject)
        if not label then return end
        if at and where then return label..' '..at..' '..compass(side,'toward')..' от вас' end
        return label..' '..(where or at)
    end
    -- A shared surface or bearing belongs to the whole list. Only claim a
    -- list of recognised tracks or sights. Items retain their inventory pass.
    local label=track(subject) or G.gear_series(subject,track)
    if not label and inspect then
        if inspect==1 then label=G.field_tile(subject) or animal(subject,1)
        else label=inspected(subject) or G.gear_series(subject,visible) end
        if label and where and not at then return lead..' '..label..' '..where end
    end
    if not label then return end
    if where and at then return G.cap(where)..' '..G.uncap(lead)..' '..label..' '..at end
    local place=where or at
    return lead..(place and ' '..place or '')..' '..label
end
local function sight(raw,lead,inspect)
    if raw:find(' nor ',1,true) then return end
    local shared=sight_phrase(raw,lead,inspect)
    if shared or inspect==1 then return shared end
    if not (raw:find(' to the ',1,true) or raw:find(' [io]n ') or raw:find(' на ',1,true) or raw:find(' в ',1,true)) then
        return
    end
    local group=G.gear_series(raw,function(part) return sight_phrase(part,nil,inspect) end)
    if group then return lead..' '..group end
end

local camp={
    ["You haven't been able to act for a while"]='Вы уже некоторое время не можете действовать',
    ['You set up camp']='Вы разбиваете лагерь',['You rest until dawn']='Вы отдыхаете до рассвета',
    ['You sleep until dawn']='Вы спите до рассвета',['You wait until dawn']='Вы ждёте до рассвета',
    ['You cannot see in the dark']='В темноте вам ничего не видно',
    ['You can barely see in the darkness']='В темноте вы едва различаете предметы',
    ['It is noon']='Полдень',['Night is falling']='Наступает ночь',['Dawn is breaking']='Рассветает',
    ['The cackling fades away']='Хихиканье затихает',
    ['You are surrounded by incessant cackling']='Со всех сторон доносится непрерывное хихиканье',
    ['You are still surrounded by cackling']='Со всех сторон по-прежнему доносится хихиканье',
}
local activities={
    ['build a fire']='развести костёр',['fell trees']='рубить деревья',travel='отправиться в путь',
    compose='сочинять',write='писать',['сочинять']='сочинять',['писать']='писать',
    sleep='заснуть',rest='отдохнуть',wait='подождать',
    ['разжигать огонь']='развести костёр',['развести костёр']='развести костёр',['рубить деревья']='рубить деревья',
    ['путешествие']='отправиться в путь',['спать']='заснуть',['отдых']='отдохнуть',['ждать']='подождать',
}
-- The native dictionary sometimes translates only the restriction, leaving
-- the infinitive in English. Accept the same closed set of verbs in either slot.
local limits={}
for _,row in ipairs({
    {'until you leave this site','пока не покинете это место','Чтобы %s, покиньте это место'},
    {'until you are on a stable surface','пока не окажетесь на устойчивой поверхности',
        'Чтобы %s, встаньте на твёрдую поверхность'},
    {"until you've stopped the bleeding",'пока не остановите кровотечение','Чтобы %s, остановите кровотечение'},
    {'until you stop riding this vehicle','пока вы едете на вагонетке','Чтобы %s, сойдите с вагонетки'},
    {'until you stop riding this projectile','пока вы летите на снаряде','В полёте на снаряде нельзя %s'},
    {'because you are swimming','потому что вы плывёте','На плаву нельзя %s'},
    {'because you are drowning','потому что вы тонете','Вы тонете и не можете %s'},
    {"because you can't breathe",'потому что вы не можете дышать','Вы задыхаетесь и не можете %s'},
    {'because you are dying of thirst','так как вы умираете от жажды','Вы умираете от жажды и не можете %s'},
    {'because you are starving to death','так как вы умираете от голода','Вы умираете от голода и не можете %s'},
    {"because you are carrying someone else's goods. Purchase them or put some distance between yourself and the site",
        'потому что вы несёте чужие товары. Купите их или отойдите на некоторое расстояние от этого места',
        'У вас чужие товары. Чтобы %s, купите их или отойдите подальше от этого места'},
}) do limits[row[1]],limits[row[2]]=row[3],row[3] end
limits['потому что вы несёте чужие товары. Купите их или отойдите подальше отсюда']=
    limits['потому что вы несёте чужие товары. Купите их или отойдите на некоторое расстояние от этого места']
limits['потому что у вас чужие товары. Купите их или отойдите подальше от этого места']=
    limits['потому что вы несёте чужие товары. Купите их или отойдите подальше отсюда']
local denied={
    terrain={' cannot hold the terrain','ухватиться за опору'},
    ['поверхность']={' не может удержаться за поверхность','ухватиться за опору'},
    ['опору']={' не может ухватиться за опору','ухватиться за опору'},
    jump={' cannot jump','прыгать'},['прыгать']={' не может прыгать','прыгать'},
    speak={' cannot speak','говорить'},['говорить']={' не может говорить','говорить'},
}
local function denied_action(s,rule)
    if s:sub(-#rule[1])~=rule[1] then return end
    local who=s:sub(1,-#rule[1]-1)
    if who=='Everyone' or who=='Everybody' then return 'Никто не может '..rule[2] end
    local actor,voice=field_subject(who)
    if actor then return actor..' не '..voice[4]..' '..rule[2] end
end
local function obstacle(s)
    local raw=s:match('^You must move away from the water before you can (.+)$')
        or s:match('^Вам нужно отойти от воды, прежде чем вы сможете (.+)$')
        or s:match('^Отойдите от воды, чтобы (.+)$')
    if activities[raw] then return 'Чтобы '..activities[raw]..', отойдите от воды' end
    raw=s:match('^You must come down from the mountains before you can (.+)$')
        or s:match('^Вам нужно спуститься с горы, прежде чем вы сможете (.+)$')
        or s:match('^Вам нужно спуститься с гор, прежде чем вы сможете (.+)$')
        or s:match('^Спуститесь с гор, чтобы (.+)$')
    if activities[raw] then return 'Чтобы '..activities[raw]..', спуститесь с гор' end
    raw=s:match('^You feel too watched to (.+)$')
        or s:match('^Вы чувствуете себя слишком упорно смотрящим на (.+)$')
        or s:match('^Под чужими взглядами вы не можете (.+)$')
    if activities[raw] then return 'Под чужими взглядами вы не можете '..activities[raw] end
    raw=s:match("^You don't feel safe enough to (.+)$")
        or s:match('^Вы не чувствуете себя в достаточной безопасности для (.+)$')
        or s:match('^Здесь слишком опасно, чтобы (.+)$')
    if activities[raw] then return 'Здесь слишком опасно, чтобы '..activities[raw] end
    raw=s:match('^You cannot (.+)$') or s:match("^You can't (.+)$") or s:match('^Вы не можете (.+)$')
    if not raw then return end
    for cut in raw:gmatch('() ') do
        -- New native suffixes supply the comma before «пока», older
        -- reports put a single space between the verb and the restriction.
        local verb=activities[raw:sub(1,cut-1):gsub(',$','')]
        local limit=verb and limits[raw:sub(cut+1):gsub('%.  ','. ')]
        if limit then return limit:format(verb) end
    end
end

local moves={go='идёте',walk='идёте',move='движетесь',['are walking']='идёте',['are moving']='движетесь'}
-- Free-standing distances belong to the route description. Leave the
-- fixed-width "Nearest site" card and its abbreviations to finder.lua.
local trip_lengths={
    ["a day's travel"]='День пути',["a half day's travel"]='Полдня пути',
    ["1/2 day's travel"]='Полдня пути',["nearly a day's travel"]='Почти день пути',
    ["more than a day's travel"]='Больше дня пути',['a short walk']='Пара шагов',
    ['a short trip']='Недалеко',['в паре шагов']='Пара шагов',['рукой подать']='Недалеко',
    ['день пути']='День пути',['полдня пути']='Полдня пути',
    ['почти день пути']='Почти день пути',['больше дня пути']='Больше дня пути',
}
local trip_heads={}
for label in pairs(trip_lengths) do
    local first=label:match('^[^ ]+')
    trip_heads[first],trip_heads[G.cap(first)]=true,true
end
local function trip_distance(s)
    local raw,side=s:match('^(.+) ([^ ]+)$')
    local way=compass(side,'to')
    if not way then return end
    local key=G.lower(raw):gsub(' to the$',''):gsub(' на$','')
    local label=trip_lengths[key]
    if label and s:find('[a-zA-Z]') then return label..' '..way end
    local days=key:match("^([1-9]%d?%d?%d?) days' travel$") or key:match('^([1-9]%d?%d?%d?) дней пути$')
    if not days then return end
    local n=tonumber(days)
    local unit=n%100>=11 and n%100<=14 and 'дней' or n%10==1 and 'день'
        or n%10>=2 and n%10<=4 and 'дня' or 'дней'
    return days..' '..unit..' пути '..way
end
local function sign_direction(s)
    return compass(s:match('^The signs lead to the (.+)$') or s:match('^The signs lead на (.+)$')
        or s:match('^The signs lead (.+)$') or s:match('^Следы ведут на (.+)$'),'to')
end
-- The heading locates the evidence. A following direction belongs to
-- the trail itself. Only consume a complete, known piece of evidence.
local evidence={
    ['No tracks']='следов нет',
    ['The vegetation is broken']='растения сломаны',
    ['The vegetation is bent']='растения пригнуты к земле',
    ['The vegetation is heavily damaged']='растительность сильно повреждена',
    ['The vegetation has been slightly perturbed']='растительность слегка примята',
    ['There is an unintelligible mess']='невозможно разобрать следы',
}
local native_evidence={}
for en,ru in pairs(evidence) do
    local prefix=en=='There is an unintelligible mess' and 'Здесь ' or ''
    native_evidence[G.cap(prefix..ru)]=ru
end
local function track_section(s)
    local header,raw=s:match('^([^:]+): (.+)$')
    if not header then return end
    local place
    if header=='At your location' or header=='Там, где вы находитесь' or header=='Здесь' then
        place='Здесь'
    else
        local side=compass(header:match('^To the (.+)$') or header:match('^На (.+)$'),'at')
        if not side then return end
        place=G.cap(side)
    end
    local text=evidence[raw] or native_evidence[raw]
    if text then return place..' '..text end
    local route=sign_direction(raw)
    if route then return place..' следы ведут '..route end
    local _,other=located(raw)
    if not other and not raw:find(' nor ',1,true) then return sight_phrase(raw,place) end
end
local function journey(s,first,last)
    if first=='To' or first=='At' or first=='На' or first=='Здесь:' or first=='Там,' then
        local section=track_section(s)
        if section then return section end
    end
    if denied[last] then
        local value=denied_action(s,denied[last])
        if value then return value end
    end
    if last=='here' or last=='здесь' then
        local here=s:match('^(.+) is here$') or s:match('^(.+) здесь$')
        if here then return sight(here,'Здесь',1) end
    end
    if s=='At your location' then return 'Здесь' end
    if s=='No tracks' then return 'Следов нет' end
    if s=='Freshest track' then return 'Самый свежий след' end
    if first=='Track/Spoor:' or first=='Следы:' or s=='Track/Spoor' then
        local label=spoor_caption(s)
        if label then return G.cap(label) end
        return
    end
    local heading=compass(s:match('^To the (.+)$'),'at')
    if heading then return G.cap(heading) end
    if trip_heads[first] or first and first:find('^[1-9]') then
        local distance=trip_distance(s)
        if distance then return distance end
    end
    if first=='The' or first=='A' or first=='An' then
        local signs=sign_direction(s)
        if signs then return 'Следы ведут '..signs end
        if last and motion_verbs[G.lower(last)] then return opening(bare(s)) end
        return
    end
    if first=='Traveling' or first=='Путь' then return crossing(s) end
    if first=='Не' then return grip_event(s) end
    if first=='Вам' or first=='Под' or first=='Здесь' then return obstacle(s) end
    if first=="You've" then return search(s) end
    if first~='You' and first~='Вы' then return end
    local heard=s:match('^You hear (.+)$') or s:match('^Вы слышите, как (.+)$') or s:match('^Вы слышите (.+)$')
    if heard then return sound(heard) end
    local smell=s:match('^You smell (.+)$') or s:match('^Вы чувствуете запах (.+)$')
    if smell then
        local name=scent(smell) or G.gear_series(smell,scent)
        if name then return 'Вы чувствуете запах '..name end
        return
    end
    local seen=s:match('^You see (.+)$') or s:match('^Вы видите (.+)$')
    if seen then return sight(seen,'Вы видите',4) end
    local found=s:match('^You find (.+)$')
    if found then return sight(found,'Вы находите') end
    local action,point=s:match('^You (.-) to the ([^ ]+)$')
    if not point then action,point=s:match('^You (.+) ([^ ]+)$') end
    local target=moves[action] and compass(point,'to')
    if target then return 'Вы '..moves[action]..' '..target end
    return search(s) or crossing(s) or obstacle(s) or grip_event(s)
end

local hours={}
for i,v in ipairs({'one','two','three','four','five','six','seven','eight','nine','ten',
    'eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen',
    'twenty','twenty-one','twenty-two','twenty-three','twenty-four'}) do
    hours[v]=i
    if i>20 then hours[v:gsub('%-',' ')]=i end
end
local units={hour=true,hours=true,['час']=true,['часа']=true,['часов']=true,['часs']=true}
local function duration(s)
    if s=='Вы дождётесь рассвета без сна' then return s end
    -- The sleep panel passes the raw button text, including a translated
    -- "You " followed by the English verb. It bypasses the journal pass.
    s=s:gsub('^Вы will ','You will ')
    local wait=s:match('^You will wait, staying awake (.+)$') or s:match('^Вы будете бодрствовать (.+)$')
        or s:match('^Вы проведёте (.+) без сна$') or s:match('^Вы проведёте без сна (.+)$')
    local time=wait or s:match('^You will sleep as necessary (.+)$')
        or s:match('^Вы отдохнёте и при необходимости поспите (.+)$')
        or s:match('^Вы отдохнёте и при желании поспите (.+)$')
        or s:match('^Вы отдохнёте (.+) и поспите, если понадобится$')
    if not time then return end
    if time=='until dawn' or time=='до рассвета' then
        return wait and 'Вы дождётесь рассвета без сна' or 'Вы отдохнёте до рассвета и поспите, если понадобится'
    end
    local v,unit=time:gsub('^for ',''):match('^(.+) ([^ ]+)$')
    if not units[unit] then return end
    if v=='an' and (unit=='hour' or unit=='час') then v='one' end
    local n=hours[v] or v:match('^%d%d?$') and tonumber(v)
    if not n or n<1 or n>24 then return end
    local phrase=tostring(n)..((n==1 or n==21) and ' час' or (n<=4 or n>=22) and ' часа' or ' часов')
    return wait and 'Вы проведёте '..phrase..' без сна' or 'Вы отдохнёте '..phrase..' и поспите, если понадобится'
end
local function sleep_phrase(s)
    local phrase=duration((s:gsub('%.$','')))
    if phrase then return phrase..'.' end
end

-- A report can contain only Cyrillic after DF has translated its fragments.
-- Limit the shared preview pass to known beginnings, then validate the
-- entire line in field_event. Index by first word to keep other reports cheap.
local native_starts={}
local function native_start(prefix)
    local key=prefix:match('^[^ ]+')
    local starts=native_starts[key] or {}
    starts[#starts+1]=prefix
    native_starts[key]=starts
end
for phase in pairs(lights) do
    if not phase:find('[a-z]') then native_start(G.cap(phase)..' ') end
end
for material in pairs(falling) do
    if not material:find('[a-z]') then native_start(G.cap(material)..' падает с неба') end
end
for _,prefix in ipairs({
    'Идёт дождь ','Идёт снег ','Вы обнаружили ','Вы нашли колонию ',
    'Вам нужно отойти от воды, прежде чем вы сможете ','Вам нужно спуститься с горы, прежде чем вы сможете ',
    'Вам нужно спуститься с гор, прежде чем вы сможете ',
    'Отойдите от воды, чтобы ','Спуститесь с гор, чтобы ',
    'Здесь слишком опасно, чтобы ','Под чужими взглядами вы не можете ',
}) do native_start(prefix) end
-- L24819 can be the last fragment converted into Russian. Limit this
-- path to evidence and deposits, leaving "Волк здесь." alone.
local function native_find(s)
    local stop=s:find(' здесь[.!]?$')
    if not stop then return end
    return s:find(' отпечаток ',1,true) or s:find(' отпечатки ',1,true)
        or s:find(' след ',1,true) or s:find(' следы ',1,true)
        or G.encounters.ground_layer(G.lower(s:sub(1,stop-1)))
end
function G.field_native_lead(s)
    -- The complete prefix "Вы видите" is also used for inventory. Check
    -- for a real change, so already inflected observations stay untouched.
    if s:find('^Вы видите ') or s:find('^Вы нашли ') or s:find('^Следы: ') or s:find('^%d+ дней пути на ')
        or s:find('^Вы входите в ') or s:find('^Вы покидаете ') or s:find('^Вы выходите из ')
        or s:find(' не может ',1,true) or s:find('^Не получилось ухватиться за ')
        or s:find('^Вы чувствуете себя слишком упорно смотрящим на ')
        or s:find('^Вы не чувствуете себя в достаточной безопасности для ')
        or (s:find('^На ') or s:find('^Здесь: ') or s:find('^Там, где вы находитесь: ')) and s:find(': ',1,true)
        or native_find(s) then
        local corrected=G.field_event(s)
        return corrected~=nil and corrected~=s
    end
    local starts=native_starts[s:match('^([^ ]+) ')]
    if starts then
        for _,prefix in ipairs(starts) do
            if s:sub(1,#prefix)==prefix then return true end
        end
    end
    return false
end

function G.field_event(text)
    if not text or text=='' then return nil end
    local mark=text:match('[.!]$') or ''
    local s=text:sub(1,#text-#mark):gsub('^Вы ([a-z])','You %1')
    local air=s:match('^There is a (.+)$') or s:match('^Здесь находится (.+)$')
    -- This callback also sees combat and dialogue. Check a single last
    -- word before trying the patterns with a variable-length subject.
    local first,last=s:match('^([^ ]+) '),s:match('^.+ ([^ ]+)$')
    local ru=camp[s] or air and wind(air) or sky(s,last) or in_cloud(s) or flounder(s,last) or journey(s,first,last)
        or (first=='Вы' or s:find('^You will ')) and duration(s)
    if ru then return ru..mark end
    return nil
end
local gait={
    ['Фантастический']='Исключительная',['Хороший']='Хорошая',['Великолепный']='Великолепная',
    ['Наилучший возможный']='Наилучшая',['Средне']='Средняя',['Плохой']='Плохая',
    ['Ужасный']='Очень плохая',['Отвратительный']='Крайне низкая',['Худший из возможных']='Наихудшая',
    ['Великий']='Отличная',['Нормальный']='Обычная',['Прекрасный']='Прекрасная',
}
local function movement(x,h,text,paint)
    local y=h-48
    if y<0 then return end
    local title=text(x,y,34):gsub(' +$','')
    local name=title:match('^Как (.-) будете двигаться%?$') or title:match('^Как (.-) будет двигаться%?$')
    if name and (name=='you' or name=='Вы' or name=='вы') then
        paint(x,y,title,'Как вы будете двигаться?')
    end
    if text(x,h-22,10)~='Скрытность' then return end
    local old=text(x,h-20,44):gsub(' +$','')
    if gait[old] then paint(x,h-20,old,gait[old]) end
    local light=text(x+54,h-19,28):gsub(' +$','')
    if light=='Очистить' or light=='Clear' then paint(x+54,h-19,light,'Ясная погода') end
end
local craft_lines={
    ['Мясник']='Разделать тушу',
    ['Butcher']='Разделать тушу',
    ['Нет туши.']='Поблизости нет туши.',
    ['Изготовить острый камень']='Заострить камень',
    ['Изготовление поделок из кости с помощью острого оружия или инструмента.']='Для резьбы по кости нужно острое оружие или инструмент.',
    ['Нужно: Камешек [расходуется], Камешек [сохранится]']='Один камешек для заготовки, второй для обработки. Второй останется у вас.',
    ['Нужно: Тупой камешек [расходуется], Камешек [сохранится]']='Нужны тупой камешек и второй для обработки. Второй останется у вас.',
    ['Нужно: Ветка [расходуется], Острый предмет [сохранится]']='Нужны ветка и острый предмет. Вы потратите только ветку.',
    ['Нужно: Растительная ветка [расходуется], Острый предмет [сохранится]']='Нужны ветка и острый предмет. Вы потратите только ветку.',
    ['Нужно: Топорище [расходуется], Острый камешек [расходуется]']='На изготовление уйдут топорище и острый камешек.',
    ['Нужно: Свежая костяная часть тела [расходуется], Острый предмет [сохранится]']='Нужны свежая кость и острый предмет. Вы потратите только кость.',
}
local function create(c,x,h,text,paint)
    if c.mode~=0 or c.scroll_position<0 then return end
    for y=h-8,math.max(1,h-8-3*(#c.reaction_list-1)),-3 do
        if text(x+1,y,2):match('^[a-zA-Z] $') then
            local line=text(x+3,y,85):gsub(' +$','')
            if craft_lines[line] then paint(x+3,y,line,craft_lines[line]) end
            local desc=text(x+4,y+1,84):gsub(' +$','')
            if craft_lines[desc] then paint(x+4,y+1,desc,craft_lines[desc]) end
        end
    end
end
local targets={creature='существо',unit='существо',item='предмет',location='место',tile='клетку',
    ['существо']='существо',['предмет']='предмет',['место']='место',['клетка']='клетку',['клетку']='клетку'}
local function target(s)
    local entity,i,n,more=s:match('([^ ]+) %((%d+) of (%d+)(.-)%)%.?$')
    if not entity then entity,i,n,more=s:match('([^ ]+) %((%d+) из (%d+)(.-)%)%.?$') end
    if not (entity and targets[entity]) then return end
    -- In interaction_disturbance, DISTURBER_ONLY selects the creature
    -- that disturbed the caster. Keep the range and the target count.
    local only='только тот, кто вас потревожил'
    local source=more:find('disturber only',1,true) or more:find('только источник помехи',1,true)
        or more:find(only,1,true)
    if source then
        more=more:gsub(',? *disturber only',''):gsub(',? *только источник помехи',''):gsub(',? *'..only,'')
    end
    if more:find('adjacent',1,true) or more:find('смежн',1,true) or more:find('соседн',1,true) then
        more=source and ', на соседней клетке' or ', только на соседней клетке'
    elseif more:find('own tile',1,true) or more:find('сво',1,true) then
        more=source and ', на своей клетке' or ', только на своей клетке'
    elseif more~='' then
        more=more:gsub('range ','дальность '):gsub('граница ','дальность '):gsub('this location','в этом месте')
    end
    if more:find('[A-Za-z]') then return end
    if source and targets[entity]=='существо' then
        local info=i..' из '..n..more
        local label='Цель — '..only..' (существо '..info..').'
        if #label>76 then return 'Цель ('..info..') — '..only..'.' end
        return label
    end
    if source then more=more..', '..only end
    return 'Выберите '..targets[entity]..' ('..i..' из '..n..more..').'
end
-- The same prompt belongs to both ability selection and projectile aiming.
-- Carry the displayed key and its original emphasis over to the Russian text.
local function key_hint(x,y,width,ctl,pos,key,prefix,suffix,paint)
    if not key or #key==0 or #key>=18 or #prefix+#key+#suffix>width then return end
    local screen=dfhack.screen
    local ink=screen and screen.readTile and screen.readTile(x+pos-1,y,false)
    paint(x,y,ctl,prefix..key..suffix)
    if ink and screen.paintString then
        screen.paintString({fg=ink.fg,bg=ink.bg,bold=ink.bold},x+#prefix,y,key,false)
    end
end
local function target_prompt(x,y,width,text,paint)
    local ctl=text(x,y,width):gsub(' +$','')
    local pos,key=ctl:match('^Click a target or move the cursor and press ()(.-)%.$')
    key_hint(x,y,width,ctl,pos,key,'Щёлкните по цели или наведите курсор и нажмите ','.',paint)
end
local function aim_prompt(p,x,h,text,paint)
    if not p.show_no_prepped_ammo_warning then return target_prompt(x,h-8,66,text,paint) end
    target_prompt(x,h-11,66,text,paint)
    local warning=text(x,h-9,88):gsub(' +$','')
    if warning:find('^Предупреждение: перед выстрелом оружие будет заряжено ')
        or warning=='Сначала нужно зарядить оружие. Это займёт время.'
        or warning=='Delay warning: Ammo will be loaded/nocked before firing.' then
        paint(x,h-9,warning,'Выстрел задержится. Нужно зарядить оружие или наложить стрелу.')
    end
    local ctl=text(x,h-8,80):gsub(' +$','')
    -- Either fragment can be localised independently of the actual binding.
    local prefix,suffix='Подготовьтесь заранее клавишей ',' или через инвентарь.'
    local pos=ctl:match('^Вы can prepare in advance with ()') or ctl:match('^You can prepare in advance with ()')
        or ctl:match('^Зарядить заранее можно клавишей ()')
        or ctl:match('^Вы можете заранее приготовиться с помощью ()') or ctl:match('^'..prefix..'()')
    if not pos then return end
    local rest=ctl:sub(pos)
    local key=rest:match('^(.-) or from the inventory menu%.$') or rest:match('^(.-) или из меню инвентаря%.$')
        or rest:match('^(.-) или через инвентарь%.$')
    if key and ctl~=prefix..key..suffix then key_hint(x,h-8,66,ctl,pos,key,prefix,suffix,paint) end
end
local function ability(x,h,text,paint)
    local prompt=text(x,h-9,77):gsub(' +$','')
    local ru=target(prompt)
    if ru and #ru<=76 then paint(x,h-9,prompt,ru) end
    target_prompt(x,h-8,77,text,paint)
end
local stage_names={[0]='Рассказать историю',[1]='Прочесть стихи',[2]='Сыграть музыку',
    [3]='Станцевать',[20]='Произнести проповедь',[30]='Сочинить стихи'}
local stage_titles={
    [1]='О ком или о чём рассказать?',[2]='О каком месте рассказать?',
    [3]='О ком рассказать?',[4]='Выберите тему рассказа.',[5]='О каком крае рассказать?',
    [6]='Выберите событие для рассказа.',
    [7]='Какие стихи прочесть?',[8]='Что сыграть?',[10]='Что станцевать?',
    [11]='О чём будет проповедь?',[12]='Кому посвятить проповедь?',
    [13]='Выберите тему проповеди.',[14]='Какую ценность поддержать?',
    [15]='Против какой ценности выступить?',
}
local function same_story(s,actual)
    if not actual or #actual<24 then return false end
    local original,shown=G.lower(s),G.lower(actual)
    if original==shown then return true end
    -- DF can interpret an actor's name as a common noun and reorder
    -- "Человек Луки" as "Луки человека". Allow that one change only.
    -- A neighbouring page may share the same date and region but have a
    -- different event or count in the middle.
    for pos,word in original:gmatch('()([^ ]+)') do
        if original:sub(pos,pos+#word)~=shown:sub(pos,pos+#word) then
            local name,tail=s:sub(pos+#word+1):match('^([^ ]+)( .+)$')
            if not name or G.uncap(name)==name then return false end
            local actor=G.gear_species(word)
            if not actor then return false end
            local noun=G.encounters.species_form(actor,2)
            return shown:sub(pos)==G.lower(name..' '..noun..tail)
        end
    end
    return false
end
local function perform(p,x,h,text,paint,edge)
    local title=stage_titles[p.mode]
    if (p.mode~=0 and not title) or p.entering_filter or p.filter_str~='' or h<52 then return end
    local offset=p.scroll_position_choice
    if offset<0 or offset>=#p.choice then return end
    local y0
    -- The space below the header is rounded to a whole number of rows.
    for y=math.max(h-54,1),h-12 do
        if text(x+83,y,1)=='Г' and text(x+83,y,6)=='Готово' then y0=y+3 break end
    end
    if not y0 then return end
    -- DF clamps its last page at draw time, leaving the raw offset
    -- unchanged. The 67-row window shows one more shortcut than 66.
    local page=math.floor((h-9-y0)/3)
    if page<1 then return end
    offset=math.min(offset,math.max(0,#p.choice-page))
    local old='Что вы хотите сделать?'
    if title and (not edge or x+1+#title<=edge) and text(x+1,y0-3,#old)==old then
        paint(x+1,y0-3,old,title)
    end
    -- Names are centred using the original byte count. Some long labels
    -- cover their shortcut. Borrow its colour from an intact neighbour.
    local screen=dfhack.screen
    local keypen
    local lines={}
    -- Perform may report 87 cells for an event. The shortcut and its
    -- space take two of them, as in story.lua's caption limit.
    local width=p.mode==6 and not edge and math.min(p.para_tex_width or 0,85) or 0
    for i=0,math.min(25,page-1,#p.choice-1-offset) do
        local y=y0+3*i
        if y>=h-7 then break end
        local key=string.char(97+i)
        local entry=p.choice[i+offset]
        local s=entry.print_name
        local story=p.mode==6 and entry.type==12 and not edge
        if s and #s>1 and (#s<=78 or story and #s<=width) then
            local left=x-9
            local line=text(left,y,97)
            local shown=s
            local pos=line:find(s,1,true)
            -- The tutorial can hide the right end of a topic. Only
            -- reposition the exact visible prefix up to the panel edge.
            if edge and not pos and (p.mode==1 or p.mode==11) then
                local visible=line:sub(1,edge+2-left)
                local start=visible:find(s:sub(1,8),1,true)
                local prefix=start and visible:sub(start)
                if prefix and #prefix>=8 and #prefix<#s and prefix==s:sub(1,#prefix) then
                    pos=start
                    shown=prefix
                end
            end
            -- Restore only a complete title with the active shortcut.
            if not pos and story and #s>=24 then
                local actual=line:sub(10,11+math.max(80,width)):match('^'..key..' *(.-) *$')
                if same_story(s,actual) then
                    shown=actual
                    pos=line:find(actual,1,true)
                end
            end
            if pos then
                local st=left+pos-1
                local has_key=text(x,y,1)==key
                if st>x and has_key then keypen=screen.readTile(x,y,false) end
                local ru=p.mode==0 and stage_names[entry.type] or s
                if (p.mode==14 and entry.type==27) or (p.mode==15 and entry.type==28) then
                    ru=G.value_caption(s)
                end
                if (st<=x or has_key) and (st~=x+2 or ru~=shown) and (not edge or x+2+#ru<=edge) then
                    lines[#lines+1]={y=y,from=st,name=ru,orig=shown,pen=screen.readTile(st,y,false),key=key}
                end
            end
        end
    end
    for _,row in ipairs(lines) do
        if row.pen and (row.from>x or keypen) then
            local pen={fg=row.pen.fg,bg=row.pen.bg,bold=row.pen.bold}
            local left=math.min(row.from,x+1)
            local len=math.max(row.from+#row.orig,x+2+#row.name)-left
            screen.paintString(pen,left,row.y,string.rep(' ',len),false)
            screen.paintString(pen,x+2,row.y,row.name,false)
            if row.from<=x then
                screen.paintString({fg=keypen.fg,bg=keypen.bg,bold=keypen.bold},x,row.y,row.key,false)
            end
        end
    end
end
-- The native action bar draws a turn counter over the middle of "ammo".
-- Leave both digit cells intact, including their original colour.
local function reload_bar(text,paint)
    local old=text(1,11,14)
    if not old:match('^Загрузить a[m%d][m%d]o$') then return end
    paint(1,11,old:sub(1,11),'Зарядка')
    for i=12,14 do
        local ch=old:sub(i,i)
        if ch=='m' or ch=='o' then paint(i,11,ch,' ') end
    end
end
-- The first OptionList repaint can still contain the previous Look panel.
-- Limit the replacement to a complete description in its right-hand list.
local function look_people(scr,w,h,text,paint)
    if w<110 or h<36 or not scr or not G.conversation_descriptor then return end
    if not (dfhack and dfhack.gui and dfhack.gui.matchFocusString) then return end
    if not (dfhack.gui.matchFocusString('dungeonmode/Look',scr)
        or dfhack.gui.matchFocusString('dungeonmode/OptionList',scr)) then return end
    -- The centre of the hint moves with the length of the assigned key.
    -- Older versions translated the whole hint or its two halves.
    local help=text(math.floor(w/2)-40,h-8,80)
    if not help:find('Наведите курсор для осмотра%. Нажмите .+ для действия%.')
        and not help:find('Для осмотра наведите курсор%. Нажмите .+ для взаимодействия%.')
        and not help:find('Наведите курсор и нажмите .+, чтобы взаимодействовать%.')
        and not help:find('Наведите курсор и нажмите .+ для взаимодействия%.') then return end
    local x=w-96
    for y=4,h-10 do
        -- A door's material row is indented by one cell. The native
        -- ground and track labels can still follow it in the same list.
        if text(x,y,2)=='  ' then break end
        local row=text(x,y,96):gsub(' +$','')
        if row:find('^An? ') or row:find('^The ') then
            local label=G.conversation_descriptor(row,1)
            if label and #label<=94 then paint(x,y,row,G.cap(label)) end
        elseif row:find('^Следы: ') and #row<=57 then
            local label=G.field_event(row)
            if label and label~=row and #label<=57 then paint(x,y,row,label) end
        end
    end
end
-- The first Chosen quest is a plain popup with a separate portrait.
-- Leave the underlying report, save, links and button coordinates intact.
local chosen={}
do
    local function label(key,old)
        return G.literal(G.clean(G.caption(key,old)))
    end
    local pattern='^'..label('"Greetings.  I am ','«Приветствую вас. Моё имя —')..' (.-)'
        ..label(', and I have chosen you','. Мой выбор пал на вас')..' '
        ..label(' as my instrument of ','— вам суждено стать орудием')..' (.-)%. '
        ..label('The remnants of creation, ','Реликвии времён сотворения мира,')..' (.-)'
        ..label(', belong with my followers, ',', должны быть у моих последователей,')..' (.-)%. '
        ..label('Seek out ','Разыщите')..' (.-) '
        ..label(' and fulfill your destiny."','и исполните своё предназначение».')..'$'
    function chosen.message(value)
        local deity,sphere,relic,group,target=G.clean(value):match(pattern)
        if not deity then return end
        local who,where=target:match('^(.+) in (.+)$')
        if not who then who,where=target:match('^(.+) в (.+)$') end
        if not who or group=='' or sphere=='' or relic=='' or deity=='' then return end
        local gen=G.inflect(sphere,2)
        local choice=gen~=sphere and 'Я избираю вас орудием '..gen
            or 'Моя стихия — '..sphere..'. Вы станете моим орудием'
        return '«Приветствую вас. Я '..deity..'. '..choice..'. Наследие сотворения мира — '
            ..relic..' — принадлежит моей общине «'..group..'». Исполните своё предназначение. '
            ..'Разыщите моего представителя по имени '..who..'. Место встречи — '..where..'».'
    end
    function chosen.popup(status,w,h,text,paint)
        local queue=status and status.popups
        if not queue or #queue==0 then return end
        local popup,box=queue[0],status.mega_text
        if not popup or not box or #box.link~=0 or box.current_width~=50 then return end
        local message=chosen.message(popup.text)
        if not message then return end
        local before=G.wrap(popup.text,50)
        local after=G.wrap(message,50)
        if #before~=box.max_y+1 or #after>#before then return end
        local x=math.floor(w/2)-25+(popup.portrait_hfid>=0 and 6 or 0)
        local mid=math.floor((h-#before)/2)
        for y=mid-2,mid+1 do
            if text(x,y,#before[1])==before[1] then
                for i,row in ipairs(before) do
                    if G.trim(text(x,y+i-1,50))~=row then return end
                end
                for i,row in ipairs(before) do
                    paint(x,y+i-1,row,after[i] or ' ')
                end
                return
            end
        end
    end
    local function community(name)
        if not G.group_form(name) then return end
        local dative=G.inflect(name,3)
        if dative~=name then return dative end
    end
    local request=G.caption('requested that you','просит, чтобы вы')
    local offer=G.caption('offer your services to','предложили свои услуги')
    function chosen.sidebar(panel,w,text,paint)
        if not panel or #panel.agreement_entry==0 then return end
        local x=w-29
        if text(x,11,#request)~=request or text(x,12,#offer)~=offer then return end
        local group=G.trim(text(x,13,27))
        local to=community(group)
        if to and #to<=27 then paint(x,13,group,to) end
    end
end
local function draw(mi,scr,w,h,text,paint)
    if mi.view_sheets.open or w<110 or h<36 then return end
    local a=mi.adventure
    local x=math.floor(w/2)-44
    if text(0,0,2)=='W'..string.char(176) and text(w-2,0,2)==string.char(176)..'E' then
        paint(0,0,'W','З')
        paint(w-1,0,'E','В')
    end
    if mi.help.open then
        -- The projectile guide leaves the entire instruction line visible
        -- beneath it. The exact prompt match refuses a partially covered row.
        if a.aim_projectile and a.aim_projectile.open and not a.aim_projectile.aiming_carefully
            and not a.option_list.open and h>=55 then
            return aim_prompt(a.aim_projectile,x+10,h,text,paint)
        end
        if a.perform.open and mi.help.context==62 then
            local _,edge=G.popup_limit(w,h,text,'perform')
            if edge then perform(a.perform,x-1,h,text,paint,edge) end
            return
        end
        local kind=a.movement_options.open and 'movement' or a.sleep.open and 'sleep'
        local bottom=kind and G.popup_limit(w,h,text,kind)
        if not bottom or h-13<=bottom then return end
        if kind=='movement' then G.popup_text(mi.help,w,h,text,paint) end
    end
    if not mi.help.open then
        chosen.popup(df.global.world.status,w,h,text,paint)
        chosen.sidebar(a.journal_outliner,w,text,paint)
        look_people(scr,w,h,text,paint)
        local log=a.announcements
        if not log.open then reload_bar(text,paint) end
        G.inventory_feedback(df.global.world.status.adv_announcement,log.open and log.adv_announcement,w,h,text,paint)
    end
    if a.assume_identity.open and G.identity_draw then G.identity_draw(a.assume_identity,w,h,text,paint) return end
    if a.barter.open and G.barter_draw then G.barter_draw(a.barter,w,h,text,paint) return end
    if a.aim_projectile and a.aim_projectile.open and G.projectile_draw then
        if not a.option_list.open and not a.aim_projectile.aiming_carefully then
            return aim_prompt(a.aim_projectile,x+10,h,text,paint)
        end
        return G.projectile_draw(a,scr,w,h,text,paint)
    end
    if a.conversation.open and G.dialogue_draw then G.dialogue_draw(a.conversation,w,h,text,paint) end
    if a.sleep.open then
        local prompt=text(x,h-13,82):gsub(' +$','')
        local phrase=sleep_phrase(prompt)
        if phrase then paint(x,h-13,prompt,phrase) end
    elseif a.movement_options.open then movement(x,h,text,paint)
    elseif a.create.open then create(a.create,x-5,h,text,paint)
    elseif a.abilities.open and a.abilities.targeting then ability(x,h,text,paint)
    elseif a.perform.open then perform(a.perform,x-1,h,text,paint) end
end
return {adventure_view=draw,look_people=look_people,rest_time=sleep_phrase,ability_target=target,reload_bar=reload_bar,
    chosen_message=chosen.message,chosen_popup=chosen.popup}
end
