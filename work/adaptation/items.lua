-- Item cards sometimes mix a translated material, an untranslated clause
-- and a Russian noun in the nominative. Compose the visible description once.
return function(G)
local mat,noun,adj,creature={},{},{},{}
local genders={m=1,f=2,n=3,p=4}
local read=assert(io.open('df-ru/agree.txt','rb'))
for l in read:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if x[1]=='M' then mat[x[2]]=x end
    if x[1]=='N' then noun[x[2]]={x[4] and x[4]~='' and x[4] or x[2],genders[x[3]] or 1} end
    if x[1]=='A' then adj[x[2]]={x[3],x[4],x[5],x[6]} end
    if x[1]=='C' then creature[x[2]]=x[3] end
end
read:close()
-- A report can already contain the complete Russian storage label. The
-- last word of «бочка для жмыха» does not supply the gender of the barrel.
for _,name in ipairs({'gem bin','cloth bin','finished goods bin','pressed material barrel',
    'prepared food barrel','drone pipe'}) do
    for _,key in ipairs({name,name..'s'}) do
        local entry=noun[key]
        if entry then noun[entry[1]]=noun[entry[1]] or entry end
    end
end
-- Extra spellings belong only to item slots, never to proper names or
-- buildings with the same English name. Share the existing noun forms.
local plural_keys={die='dice',body='bodies',headscarf='headscarves',scarf='scarves',snowman='snowmen'}
for _,form in ipairs({
    {'necklace','ожерелье',3,'necklaces','ожерелья'}, {'bandage','бинт',1,'bandages','бинты'},
    {'satchel','сумка',2,'satchels','сумки'}, {'bottle','бутылка',2,'bottles','бутылки'},
    {'book','книга',2,'books','книги'}, {'staff','посох',1,'staves','посохи'},
    {'belt','пояс',1,'belts','пояса'}, {'torch','факел',1,'torches','факелы'},
    {'stone','камень',1,'stones','камни'}, {'rock','камень',1,'rocks','камни'},
    {'small rock','камешек',1,'small rocks','камешки'},
    {'egg','яйцо',3,'eggs','яйца'}, {'bone','кость',2,'bones','кости'},
    {'key','ключ',1,'keys','ключи'}, {'club','дубина',2,'clubs','дубины'},
    {'hat','шляпа',2,'hats','шляпы'}, {'codex','кодекс',1,'codices','кодексы'},
    {'bracer','наруч',1,'bracers','наручи'}, {'cord','шнур',1,'cords','шнуры'},
    {'longbow','длинный лук',1,'longbows','длинные луки'},
    {'shortbow','короткий лук',1,'shortbows','короткие луки'},
    {'totem','тотем',1,'totems','тотемы'}, {'toy','игрушка',2,'toys','игрушки'},
    {'instrument','инструмент',1,'instruments','инструменты'},
    {'artifact','артефакт',1,'artifacts','артефакты'},
    {'traction bench','вытяжной стол',1,'traction benches','вытяжные столы'},
    {'orthopedic cast','гипсовая повязка',2,'orthopedic casts','гипсовые повязки'},
    {'trap component','деталь ловушки',2,'trap components','детали ловушки'},
    {'ballista part','деталь баллисты',2,'ballista parts','детали баллисты'},
    {'catapult part','деталь катапульты',2,'catapult parts','детали катапульты'},
    {'arrowhead','наконечник стрелы',1,'arrowheads','наконечники стрел'},
    {'ballista arrow head','наконечник стрелы баллисты',1,'ballista arrow heads','наконечники стрел баллисты'},
    {'corpse','труп',1,'corpses','трупы'}, {'skull','череп',1,'skulls','черепа'},
    {'sheet','лист бумаги',1,'sheets','листы бумаги'},
    {'page','страница',2,'pages','страницы'}, {'quill','перо',3,'quills','перья'},
    {'candle','свеча',2,'candles','свечи'}, {'ladder','лестница',2,'ladders','лестницы'},
    {'plate','тарелка',2,'plates','тарелки'}, {'fork','вилка',2,'forks','вилки'},
    {'spoon','ложка',2,'spoons','ложки'}, {'feather','перо',3,'feathers','перья'},
    {'sling','праща',2,'slings','пращи'}, {'javelin','дротик',1,'javelins','дротики'},
    {'seed','семя',3,'seeds','семена'}, {'plant','растение',3,'plants','растения'},
    {'leaf','лист',1,'leaves','листья'}, {'drink','напиток',1,'drinks','напитки'},
    {'bedroll','спальный мешок',1,'bedrolls','спальные мешки'},
    {'rolling pin','скалка',2,'rolling pins','скалки'},
    {'scarf','шарф',1,'scarves','шарфы'},
    {'snowball','снежок',1,'snowballs','снежки'}, {'snowman','снеговик',1,'snowmen','снеговики'},
    {'twig','тонкая ветка',2,'twigs','тонкие ветки'}, {'branch','ветка',2,'branches','ветки'},
    {'handle','рукоять',2,'handles','рукояти'},
    {'string','струна',2,'strings','струны'},
    {'wedding ring','обручальное кольцо',3,'wedding rings','обручальные кольца'},
    {'sharp rock','острый камень',1,'sharp rocks','острые камни'},
    {'sharp stone','острый камень',1,'sharp stones','острые камни'},
    {'flint','кремень',1,'flints','кремни'}, {'sharp flint','острый кремень',1,'sharp flints','острые кремни'},
    {'stick','палка',2,'sticks','палки'}, {'sack','мешок',1,'sacks','мешки'},
    {'tinderbox','трутница',2,'tinderboxes','трутницы'}, {'ration','паёк',1,'rations','пайки'},
    {'spearhead','наконечник копья',1,'spearheads','наконечники копий'},
    {'spear head','наконечник копья',1,'spear heads','наконечники копий'},
    {'ingot','слиток',1,'ingots','слитки'}, {'charm','оберег',1,'charms','обереги'},
    {'carving','резная фигурка',2,'carvings','резные фигурки'},
    {'sheath','ножны',4,'sheaths','ножны'}, {'scabbard','ножны',4,'scabbards','ножны'},
    {'piece of cloth','лоскут ткани',1,'pieces of cloth','лоскуты ткани'},
    {'piece of leather','кусок кожи',1,'pieces of leather','куски кожи'},
    {'piece of wood','кусок дерева',1,'pieces of wood','куски дерева'},
}) do
    plural_keys[form[1]]=form[4]
    noun[form[1]]=noun[form[1]] or {form[2],form[3]}
    noun[form[4]]=noun[form[4]] or {form[5],4}
    noun[form[2]]=noun[form[2]] or noun[form[1]]
    noun[form[5]]=noun[form[5]] or noun[form[4]]
end
for key,entry in pairs({
    boot='сапог',boots='сапоги',pants='штаны',chest='сундук',chests='сундуки',
    pack='рюкзак',packs='рюкзаки',
    longsword='длинный меч',longswords='длинные мечи',shortsword='короткий меч',shortswords='короткие мечи',
    ['chain mail']='кольчуга',chainmail='кольчуга',mail='кольчуга',['body armor']='доспехи',
    ['crossbow bolt']='болт',['crossbow bolts']='болты',gem='самоцвет',gems='самоцветы',
    ['water skin']='бурдюк',['water skins']='бурдюки',helmet='шлем',helmets='шлемы',
    pickaxe='кирка',pickaxes='кирки',battleaxe='боевой топор',battleaxes='боевые топоры',
    warhammer='боевой молот',warhammers='боевые молоты',cudgel='дубина',cudgels='дубины',
    vambrace='наруч',vambraces='наручи',
    ['plaster cast']='гипсовая повязка',['plaster casts']='гипсовые повязки',
    ['ballista arrowhead']='наконечник стрелы баллисты',['ballista arrowheads']='наконечники стрел баллисты',
    ['dead body']='труп',['dead bodies']='трупы',
    cast='гипсовая повязка',casts='гипсовые повязки',
}) do noun[key]=noun[key] or noun[entry] end
for key,entry in pairs({tinder={'трут',1},firewood={'дрова',4},['bundle of firewood']={'вязанка дров',2},
    weapon={'оружие',3},weapons={'оружие',3},['оружие']={'оружие',3},
    ['bundle of sticks']={'вязанка палок',2},['bundle of branches']={'вязанка веток',2},
    ['frozen water']={'лёд',1},['rock salt']={'каменная соль',2},charcoal={'древесный уголь',1},
    ['sheathed sword']={'меч в ножнах',1}}) do
    noun[key]=entry
end
G.gear_style={small='малый',large='большой',long='длинный',short='короткий',tall='высокий',
    giant='гигантский',enormous='огромный',spiked='шипастый',['large, serrated']='большой зубчатый',
    menacing='грозный',['маленький']='малый',['большой']='большой',['длинный']='длинный',
    ['короткий']='короткий',['кольчужный']='кольчужный'}
-- A report can already contain an inflected adjective and a still
-- untranslated noun. Resolve the whole adjective before agreeing it.
local material_forms,solids,split_species={},{},{}
local material_genitives={['янтаря']=true,['коралла']=true,['рёбер сагуаро']=true}
for _,entry in pairs(mat) do
    if entry[4] and entry[4]~='' then material_genitives[entry[4]]=true end
    for i=6,9 do
        if entry[i] and entry[i]~='' and entry[6] then material_forms[entry[i]]=mat[entry[6]] or entry end
    end
end
for _,group in ipairs({G.d.gear_wood,G.d.gear_solid}) do
    for _,value in pairs(group) do solids[value]=true end
end
-- A standalone material can already be in Russian in an inventory row.
-- Do not infer the gender of an object made of it from the material.
local feminine_fibres={['крапива']=true,['конопля']=true,['пенька']=true}
function G.item_material_gender(s)
    local entry=mat[s]
    -- Older agreement tables assign one masculine default to all fibres.
    if feminine_fibres[s] then return 2 end
    if entry and entry[3]==s then return genders[entry[5]] end
end
local species_genitives={}
for animal,form in pairs(creature) do
    species_genitives[form]=true
    local front=animal:match('^(.+) [^ ]+$')
    local last=form:match(' ([^ ]+)$')
    if front and last then split_species[front..' '..last]=form end
end
-- The executable can attach an English plural ending after replacing the
-- noun. Pair only explicit singular and plural entries in the item lexicon.
-- Consumers must still check that the fragment denotes a common noun.
local plurals,singulars={},{}
for en,one in pairs(noun) do
    if one[2]~=4 and en:match('^[a-z %-]+$') then
        local many=noun[plural_keys[en]] or noun[en..'s'] or noun[en..'es'] or noun[(en:gsub('knife$','knives'))]
        if many and many[2]==4 and not (one[1]..many[1]):find('[a-zA-Z]') then
            local prior=plurals[one[1]]
            if prior==nil or prior==many[1] then plurals[one[1]]=many[1]
            else plurals[one[1]]=false end
            local back=singulars[many[1]]
            if back==nil or (back and back[1]==one[1] and back[2]==one[2]) then singulars[many[1]]=one
            else singulars[many[1]]=false end
        end
    end
end
G.item_plurals=plurals
-- A short menu may cut a Russian noun in the middle after its
-- material. Do not decline the material as the head in that case.
local partial_heads={}
for _,entry in pairs(noun) do
    local name=entry[1]
    for i=2,#name-1 do partial_heads[name:sub(1,i)]=true end
end
function G.clipped_item(s)
    if not s:find(' ',1,true) or noun[s] or G.cases[s] then return false end
    for i in s:gmatch('() ') do
        local prefix=s:sub(1,i-1)
        if mat[prefix] or material_forms[prefix] then
            local tail=s:sub(i+1)
            if partial_heads[tail] and not noun[tail] and not G.cases[tail] then return true end
        end
    end
    return false
end
local function gen(x)
    return creature[x] or (mat[x] and mat[x][4]) or G.inflect(x,2)
end
-- An explicit wood suffix distinguishes the timber from fruit or a
-- plant. "Petrified wood" is a mineral and has its own solid entry.
local timber={wood='древесина'}
for source,name in pairs(G.d.gear_wood) do
    if source:find(' wood$') then
        local label=name:find('^древесина ') and name or 'древесина '..gen(name)
        timber[source],timber[label]=label,label
    end
end
local fabrics={['шерстяной']='шерсти',['шерсть']='шерсти',['кожаный']='кожи',['кожа']='кожи',
    ['шёлковый']='шёлка',['шёлк']='шёлка',['костяной']='кости',['кость']='кости',['роговой']='рога',
    ['рог']='рога',['перламутровый']='перламутра',['раковина']='раковины',['бивень']='бивня',
    ['копыто']='копыта',['чешуя']='чешуи',['зуб']='зуба',['копытный']='копыта',['зубной']='зуба',
    ['чешуйчатый']='чешуи',['клыковый']='клыка',['бивневый']='бивня',['клык']='клыка'}
local fibers={['свинохвост']='свинохвоста',['лён']='льна',['рами']='рами',['джут']='джута',
    ['хлопок']='хлопка',['конопля']='конопли',['крапива']='крапивы',['кенаф']='кенафа',
    ['верёвочный тростник']='верёвочного тростника'}
local tissue_names={leather='кожи',hide='шкуры',wool='шерсти',yarn='шерсти',silk='шёлка',
    bone='кости',horn='рога',hoof='копыта',tooth='зуба',shell='панциря',scale='чешуи',
    ivory='бивня',tusk='бивня',pearl='жемчуга',['перламутр']='перламутра',['панцирь']='панциря'}
local generic={wood='древесина',wooden='древесина',stone='камень',golden='золото',
    woolen='шерсть',woollen='шерсть',silken='шёлк',flax='лён',linen='лён',paper='бумага',
    parchment='пергамент',papyrus='папирус',wax='воск'}
local of={['green glass']='зелёного стекла',['clear glass']='прозрачного стекла',
    ['crystal glass']='хрусталя',ivory='слоновой кости',pearl='жемчуга',
    shell='панциря',horn='рога',cloth='ткани',hide='шкуры',
    ['зелёное стекло']='зелёного стекла',['прозрачное стекло']='прозрачного стекла',
    ['хрусталь']='хрусталя',['слоновая кость']='слоновой кости',['жемчуг']='жемчуга'}
-- The original English species slots distinguish elk from moose. In
-- Russian only the head of the compound declines, never «вапити».
local wapiti={elk='вапити'}
local wapiti_groups={}
for _,row in ipairs({
    {'giant elk','гигантский лось',' вапити'},
    {'elk man','человек-лось','-вапити'},
    {'elk woman','женщина-лось','-вапити'},
    {'elk fawn','оленёнок лося',' вапити'},
    {'giant elk fawn','оленёнок лося',' гигантского вапити'},
    {'elk men','люди-лоси','-вапити',true},
    {'elk women','женщины-лоси','-вапити',true},
    {'elk fawns','оленята лося',' вапити',true},
    {'giant elk fawns','оленята лося',' гигантского вапити',true},
}) do
    local forms={}
    for i,word in ipairs(G.cases[row[2]] or {}) do
        forms[i]=word:match('^[^ %-]+')..row[3]
    end
    if #forms==6 then
        G.cases[forms[1]]=G.cases[forms[1]] or forms
        local labels=row[4] and wapiti_groups or wapiti
        labels[row[1]]=forms[1]
    end
end
G.wapiti_groups=wapiti_groups
function G.wapiti_actor(raw)
    local key=G.lower(raw)
    -- «Giant Elk» without an article may be a personal name.
    if raw:find(' [A-Z]') and (wapiti[key] or wapiti_groups[key]) then return raw,true end
    return wapiti[key:gsub('^the ',''):gsub('^an? ','')]
end
local function species(name)
    if not name then return end
    return wapiti[name] or G.d.stain_species[name] or (creature[name] and name)
end
G.gear_species=species
-- DF uses SHELL for both molluscs and animals with an armoured shell.
-- Match the species in the material slot, never a word in an artifact name.
local shells={shell=true,['панцирь']=true,['панцирный']=true,['панцирное']=true,
    ['панцирная']=true,['панцирные']=true}
local molluscs={['улитка']=true,['луноулитка']=true,['наутилус']=true,
    ['аммонит']=true,['мидия']=true,['устрица']=true}
local function animal_material(s)
    local raw,source=s:match('^([^ ]+) (.+)$')
    if fabrics[raw] and species_genitives[source] then return fabrics[raw]..' '..source end
    local c,what=s:match('^(.+) ([^ ]+)$')
    if shells[what] then
        local animal=species(c)
        if not animal then return end
        local last=animal:match('([^ %-]+)$')
        return (molluscs[last] and 'раковины ' or 'панциря ')..gen(animal)
    end
    local tissue=tissue_names[what] or fabrics[what]
    if tissue then
        local animal=species(c) or (G.cases[c] and c)
        if animal then
            if what=='ivory' and (animal=='кабан' or animal=='бородавочник') then tissue='клыка' end
            return tissue..' '..gen(animal)
        end
    end
    -- A partial replacement can split a compound species, e.g.
    -- «северный кожа оленя». Only join it after checking the full name.
    local front,kind,last=s:match('^(.+) ([^ ]+) ([^ ]+)$')
    if front and fabrics[kind] then
        local source=split_species[front..' '..last]
        if source then return fabrics[kind]..' '..source end
    end
end
-- Raw item components can use the order «овца кость». Reuse the
-- species resolver, then give the material itself the requested case.
local tissue_heads={
    ['кости']={'кость',2},['кожи']={'кожа',2},['шкуры']={'шкура',2},['шерсти']={'шерсть',2},
    ['шёлка']={'шёлк',1},['рога']={'рог',1},['копыта']={'копыто',3},['зуба']={'зуб',1},
    ['панциря']={'панцирь',1},['чешуи']={'чешуя',2},['бивня']={'бивень',1},['клыка']={'клык',1},
    ['перламутра']={'перламутр',1},['раковины']={'раковина',2},['жемчуга']={'жемчуг',1},
}
function G.item_tissue(s)
    if not s:find(' ',1,true) then return end
    local yarn=s:match('^(.+) yarn$') or s:match('^(.+) пряжа$')
    if yarn then
        if yarn=='wool' or yarn=='шерсть' then return 'шерстяная пряжа',2 end
        if yarn=='silk' or yarn=='шёлк' then return 'шёлковая пряжа',2 end
        local plant=G.fibre_source(yarn)
        if plant then return 'пряжа из волокон '..plant,2 end
        local fibre=animal_material(yarn) or species(yarn) and animal_material(yarn..' wool')
        if fibre and fibre:find('^шерсти ') then return 'пряжа из '..fibre,2 end
        return
    end
    local raw=animal_material(s)
    if not raw then return end
    local tissue,animal=raw:match('^([^ ]+) (.+)$')
    local form=tissue_heads[tissue]
    if form then return form[1]..' '..animal,form[2] end
end
local function material_key(s)
    return G.d.gear_wood[s] or G.d.gear_solid[s] or generic[s] or G.terms.material[s] or s
end
G.gear_material=material_key
function G.fibre_source(s) return fibers[material_key(s)] end
local function parse_material(s,g)
    if not s or s=='' then return '','' end
    if of[s] then return '','из '..of[s] end
    if s:find(' ',1,true) then
        s=s:gsub(' wool yarn$',' wool')
        local animal=animal_material(s)
        if animal then return '','из '..animal end
        local fabric=s:match('^(.+) cloth$') or s:match('^(.+) ткань$')
        local fibre=(fabric or s):match('^(.+) fiber$') or (fabric or s):match('^(.+) fibre$')
        if fibre and fibers[material_key(fibre)] then return '','из волокон '..fibers[material_key(fibre)] end
        if fabric then
            local source=animal_material(fabric)
            if source then return '','из '..source end
            local fibre=material_key(fabric)
            if fibers[fibre] then return '','из волокон '..fibers[fibre] end
            if fibre=='шёлк' or fibre=='шерсть' then return '', 'из '..fabrics[fibre] end
        end
    end
    s=material_key(s)
    if s=='flint' then s='кремень' end
    if s=='пергамент' or s=='бумага' or s=='воск' or s=='папирус' then return '','из '..gen(s) end
    if s=='стекло' then return G.agree('стеклянный',g),'' end
    -- Built-in jewelry materials can keep their English names both in
    -- matinfo and in the description of an item already in the pack.
    if s=='янтарь' or s=='amber' then return '','из янтаря' end
    if s=='коралл' or s=='coral' then return '','из коралла' end
    if s=='кожа' then return G.agree('кожаный',g),'' end
    if s=='шерсть' then return G.agree('шерстяной',g),'' end
    if s=='шёлк' then return G.agree('шёлковый',g),'' end
    if fibers[s] then return '','из волокон '..fibers[s] end
    local ivory=s:match('^(.-) слоновая кость$')
    if ivory then
        local tissue=ivory=='кабан' and 'клыка ' or 'бивня '
        return '','из '..tissue..gen(ivory)
    end
    local c,what=s:match('^(.-) ([^ ]+)$')
    if c and (what=='дерево' or what=='wood' or what=='древесина') then
        if c:find('[a-zA-Z]') then return end
        if what=='дерево' and (mat[s] or G.cases[s]) then return '','из '..gen(s) end
        if c:find('древесина ',1,true)==1 then return '','из '..gen(c) end
        return '','из древесины '..gen(c)
    end
    local m=mat[s] or material_forms[s]
    if m then
        local ad=m[5+g]
        if ad and #ad>0 then return ad,'' end
        if m[4] and #m[4]>0 then return '','из '..m[4] end
    end
    if adj[s] then return adj[s][g],'' end
    if s:sub(1,10)=='древесина ' then return '','из древесины '..s:sub(11) end
    if solids[s] then return '', 'из '..gen(s) end
end
local function harvest_word(s,n)
    if not G.natural_item or s=='ash' or (s=='ashes' and not n) then return end
    if s=='hide roots' then s='кожекорни' end
    return G.natural_item(s,n)
end
-- DF uses the same bundle prefix for different units. Only the unit
-- changes case and number. Keep the material in the genitive throughout.
local units={
    sticks={'вязанка','вязанки',2,'палок'},branches={'вязанка','вязанки',2,'веток'},
    firewood={'вязанка','вязанки',2,'дров'},straw={'пучок','пучки',1,'соломы'},
    yarn={'моток','мотки',1,'пряжи'},['пряжа']={'моток','мотки',1,'пряжи'},
}
units['палки'],units['ветки'],units['дрова'],units['солома']=units.sticks,units.branches,units.firewood,units.straw
local function bundle(s,number,resolve)
    local plural=s:match('^bundles of (.+)$') or s:match('^пучки (.+)$')
    local raw=plural or s:match('^bundle of (.+)$') or s:match('^пучок (.+)$')
    if not raw then return end
    local body,grade=G.gear_quality(raw)
    local base,left,right,stack=G.gear_marks(body)
    if stack~='' or base:find('^bundles? of ') or base:find('^пучок ') or base:find('^пучки ') then return end
    raw=base
    local unit=units[raw]
    local tail=unit and unit[4]
    if not unit then
        local name,g=resolve(raw)
        if not name then name,g=G.item_tissue(raw) end
        if not name then
            name=material_key(raw)
            if not fibers[name] and name~='шёлк' and name~='шерсть' then return end
        end
        if name:find('[a-zA-Z]') then return end
        local head=name:match('^(.-) из ') or name
        local word=head:match('([^ ]+)$')
        if word=='ткань' then unit={'отрез','отрезы',1}
        elseif word=='нить' or word=='пряжа' or name=='шёлк' or name:find('^шёлк ') then unit=units.yarn
        elseif name=='шерсть' or name:find('^шерсть ') or fibers[name] then unit=units.straw
        elseif word=='ветки' or name:find('^ветки ') then unit=units.branches
        elseif g==4 then unit={'связка','связки',2}
        else return end
        tail=G.gear_case(name,2)
        if tail==name and not fibers[name] then return end
    end
    local detail=' '..left..tail..right..grade
    if number=='many' or (not number and plural) then return unit[2]..detail,4 end
    return unit[1]..detail,unit[3]
end
-- In trap parts the game can place a raw style before or after a
-- material. Recognise it only with its own noun, never inside a species.
local trap_styles={
    ['лезвие топора']='giant',['лезвия топора']='giant',
    ['штопор']='enormous',['штопоры']='enormous',['шар']='spiked',['шары']='spiked',
    ['диск']='large, serrated',['диски']='large, serrated',['шип']='menacing',['шипы']='menacing',
}
local function styled_part(prefix,noun,g)
    local style=G.gear_style[trap_styles[noun]]
    if not style then return end
    local first=prefix:sub(1,#style+1)==style..' '
    local last=prefix:sub(-#style-1)==' '..style
    if not first and not last then return end
    local raw=first and prefix:sub(#style+2) or prefix:sub(1,-#style-2)
    local metal,tail=parse_material(raw,g)
    if not metal then return end
    local label=style:gsub('[^ ]+',function(w) return G.agree(w,g) end)
    if metal=='' then return label,tail end
    return first and label..' '..metal or metal..' '..label,tail
end
local function article(s,number)
    if s:find('^bundles? of ') or s:find('^пучок ') or s:find('^пучки ') then return bundle(s,number,article) end
    if s:find(' yarn$') or s:find(' пряжа$') then return G.item_tissue(s) end
    if timber[s] and not number then return timber[s],2 end
    -- Check an exact crop before interpreting its first word as a
    -- material or size: cotton plant, hide root, long yam flower.
    if not number and (s:find(' plants?$') or s:find(' flowers?$') or s=='hide root' or s=='hide roots') then
        local crop,g=harvest_word(s)
        if crop then return crop,g end
    end
    if s=='ash bar' or s=='ash bars' then
        if number=='many' or (not number and s=='ash bars') then return 'бруски золы',4 end
        return 'брусок золы',1
    end
    local branches=s:match('^branches of (.+)$') or s:match('^(.+) branches$')
    local tree=branches or s:match('^branch of (.+)$') or s:match('^(.+) branch$')
    if tree then
        local part=G.field_plant and G.field_plant('branch of '..tree,true)
        local source=part and part:match('^ветка (.+)$')
        if not source and timber[tree..' wood'] then source=timber[tree..' wood']:match('^древесина (.+)$') end
        if source then
            if number=='many' or (not number and branches) then return 'ветки '..source,4 end
            return 'ветка '..source,2
        end
    end
    local plant=s:match('^(.+) trees?$')
    if plant and G.field_plant then
        local key=number and plant..(number=='one' and ' tree' or ' trees') or s
        local label,gender=G.field_plant(key,false)
        if label and gender then return label,gender end
    end
    if plant and G.d.gear_wood[plant] then
        if G.natural_item then
            local label,gender=G.natural_item(s)
            if not label then label,gender=G.natural_item(plant) end
            if label and gender then return label,gender end
        end
        local wood=G.d.gear_wood[plant]
        local gender=G.gear_gender[wood] or G.gender[wood]
        if gender and not wood:find('^древесина ') then return wood,gender end
    end
    local prefix,name=''
    if noun[s] then name=noun[s] end
    for i=1,#s do
        if name then break end
        if s:sub(i,i)==' ' and noun[s:sub(i+1)] then
            prefix=s:sub(1,i-1)
            name=noun[s:sub(i+1)]
        end
    end
    if not name then return end
    if number=='one' and name[2]==4 then
        name=singulars[name[1]]
        if not name then return end
    elseif number=='many' and name[2]~=4 then
        local many=plurals[name[1]]
        if not many then return end
        name={many,4}
    end
    local g=name[2]
    -- Apple seeds are a crop even if apple is also a kind of timber.
    if prefix~='' and (name[1]=='семена' or name[1]=='семя' or name[1]=='лист' or name[1]=='листья') then
        if G.natural_item then
            if number then
                local head=({['семя']='seed',['семена']='seeds',['лист']='leaf',['листья']='leaves'})[name[1]]
                return G.natural_item(prefix..' '..head)
            end
            return G.natural_item(s)
        end
        return
    end
    if prefix~='' and (s:find(' eggs?$') or s:find(' яйцо$') or s:find(' яйца$')) then
        local animal=species(prefix)
        if animal then return name[1]..' '..gen(animal),g end
    end
    local side=prefix:match(' ([^ ]+)$') or prefix
    local initial,remaining=prefix:match('^([^ ]+) (.+)$')
    if initial=='left' or initial=='right' or initial=='левый' or initial=='правый' then
        side,prefix=initial,remaining..' '..initial
    end
    local body=name[1]
    if side=='левый' or side=='правый' or side=='left' or side=='right' then
        local direction=side=='left' and 'левый' or side=='right' and 'правый' or side
        body=G.agree(direction,g)..' '..body
        prefix=G.trim(prefix:sub(1,#prefix-#side))
    end
    local mod,tail=parse_material(prefix,g)
    if not mod then mod,tail=styled_part(prefix,name[1],g) end
    if not mod then
        -- Styles are placed between the material and noun in some saves.
        local mat,style=prefix:match('^(.+) ([^ ]+)$')
        local serrated=prefix:match('^(.-) ?large, serrated$')
        if serrated then mat,style=serrated,'large, serrated' end
        local form=G.gear_style[style]
        if form then
            mod,tail=parse_material(mat,g)
            body=form:gsub('[^ ]+',function(w) return G.agree(w,g) end)..' '..body
        end
    end
    if not mod then return end
    if mod~='' then body=mod..' '..body end
    if tail~='' then body=body..' '..tail end
    return body,g
end
-- Word counts are defined by the game dictionary. Keep unknown numbers
-- and incomplete phrases intact instead of guessing at the noun.
function G.gear_count(s)
    local amount,body=s:match('^(%d+) (.+)$')
    if amount then return amount,body end
    local i=1
    for _=1,4 do
        local space=s:find(' ',i,true)
        if not space then break end
        local key=s:sub(1,space-1)
        local n=G.d.num[key]
        if n and n:find('^%d+$') then amount,body=n,s:sub(space+1) end
        if not n and not key:find(' hundred$') then break end
        i=space+1
    end
    if amount and body~='' then return amount,body end
end
-- A labelled stack has its own count column. Choose singular only for
-- a single item. A bare [n] on an existing item label stays as supplied.
function G.stack_parts(s)
    local raw=s:match('^stack of (.+)$') or s:match('^пачка (.+)$')
    if raw then return G.gear_count(raw) end
end
-- The workshop dictionary distinguishes a fruit from its tree and
-- berries from their bushes. Keep its unit and the following genitive,
-- then inflect only the unit when the item appears inside a container.
local natural_plurals={}
for _,kind in ipairs({'natural_m','natural_f','natural_n'}) do
    for one,many in pairs(G.d[kind] or {}) do natural_plurals[one]=many end
end
local unit_plurals={
    ['растение']='растения',['дерево']='деревья',['куст']='кусты',['кочан']='кочаны',
    ['ягода']='ягоды',['плод']='плоды',['орех']='орехи',['зерно']='зёрна',['боб']='бобы',
    ['горошина']='горошины',['фасолина']='фасолины',['луковица']='луковицы',
    ['виноградина']='виноградины',['образец']='образцы',['кристалл']='кристаллы',
}
-- A possessive followed by a ring or bellows can be a translated
-- inventory item, even when no instrument definition is available.
local possessives={}
for _,owner in ipairs({'my','your','our','thy','self','his','her','their'}) do
    for gender=1,4 do
        for case=1,6 do possessives[G.possessive(owner,gender,case)]=true end
    end
end
-- The same part may arrive as "iron бал strings" or as a finished
-- label "железные струны для «бал»". Keep the instrument name opaque.
function G.item_component(s,number)
    if not G.music_part or not G.quoted_instrument or not s:find(' ',1,true) then return end
    local function form(part,material,tail)
        local root=part.base or part
        local many=number=='many' or (not number and part.g==4)
        local g=many and 4 or root.g
        local head=many and root.mp or root.n
        if material~='' then head=G.material_name(material,head,g) end
        if G.gear_latin(head) then return end
        if number and root.g==4 then
            return (many and 'комплекты ' or 'комплект ')..G.gear_case(head..tail,2),many and 4 or 1
        end
        return head..tail,g
    end
    local label,tail=s:match('^(.-)( для «[^»]+»)$')
    if label then
        local head,mat=label:match('^(.-)( из .+)$')
        head=head or label
        for i in (' '..head):gmatch('() ') do
            local key=head:sub(i)
            local part=G.music_part(key)
            if part and part.n==key then
                local prefix=G.trim(head:sub(1,i-1))
                if prefix=='' or parse_material(prefix,1) then return form(part,prefix,(mat or '')..tail) end
            end
        end
        return
    end
    -- In a free-text label there is no item definition. Do not treat
    -- a material, adjective or animal in the genitive as an instrument.
    for i in (' '..s):gmatch('() ') do
        local key,k=s:match('^([^ ]+) (.+)$',i)
        if key then
            key=G.uncap(key)
            local known=G.terms.instrument[key]
            -- In «2 железных кольца» the noun is also a music part, but
            -- the genitive plural adjective is not an instrument name.
            local plural=key:find('[ыи]х$') and key:sub(1,-2)..'е'
            local adjective=G.modifier[key] or plural and (G.modifier[plural] or singulars[plural..' '..k])
            local generated=not key:find('[%da-zA-Z"«»]') and not adjective and not possessives[key]
                and not G.cases[key] and not species_genitives[key] and not key:match('[ыиоае][йяе]$')
            local part=(known or generated) and (G.order_part or G.music_part)(k)
            if part and (k:find('[a-zA-Z]') or part.n==k) then
                local material=G.trim(s:sub(1,i-1))
                if material=='' or parse_material(material,1) then
                    return form(part,material,' для '..G.quoted_instrument(key))
                end
            end
        end
    end
end
-- A report can already contain the Russian menu label, e.g. «рюкзаки из
-- кожи лисы». Change only the item. Do not treat an arbitrary «из ...»
-- (a place, a container, a longer clause) as its material.
for _,form in pairs(of) do material_genitives[form]=true end
for _,form in pairs(fibers) do material_genitives['волокон '..form]=true end
local animal_genitives=setmetatable({},{__index=species_genitives})
for key in pairs(G.d.stain_species) do
    local name=species(key)
    if not creature[name] then animal_genitives[gen(name)]=true end
end
local function known_material(s)
    if material_genitives[s] then return true end
    local kind,source=s:match('^([^ ]+) (.+)$')
    if kind=='древесины' then return timber['древесина '..source] end
    return tissue_heads[kind] and animal_genitives[source]
end
local function numbered_item(s,number)
    -- In "13 Кирарлимул 30 золотой монетаs" the first number counts
    -- the coins. The second belongs to the mint and must stay in the name.
    if G.coin_title and (s:find(' %d+ .+ монет[аы]s?$') or s:find(' монет[аы] %([^()]+, %d+%)$')
        or s:find(' %d+ [^ ]+ coins?$')) then
        local title=G.coin_title(s)
        if title then
            local unit,issue=title:match('^(.- монет[аы])( %(.+%))$')
            if unit then
                local name,g=article(unit,number)
                if name then return name..issue,g end
            end
        end
    end
    local single,gender=harvest_word(s,'1')
    local one=single and single:match('^1 (.+)$')
    if not one then
        local name,g=article(s,number)
        if name and (g==4)==(number=='many') then return name,g end
        if name and natural_plurals[name] then return natural_plurals[name],4 end
        local head,material=s:match('^(.-) из (.+)$')
        if head and known_material(material) then
            name,g=article(head,number)
            if name and (g==4)==(number=='many') then return name..' из '..material,g end
        end
        return G.item_component(s,number)
    end
    local many=natural_plurals[one]
    if not many then
        local head,tail=one:match('^([^ ]+)(.*)$')
        if unit_plurals[head] then many=unit_plurals[head]..tail end
    end
    if not many or (one==many and G.gear_case(one,5)~=one) then return end
    if number=='many' then return many,4 end
    return one,gender,true
end
function G.stack_item(raw,amount)
    local base,left,right,stack=G.gear_marks(raw)
    if stack~='' then return end
    local body,quality=G.gear_quality(base)
    local name,g=numbered_item(body,tonumber(amount)==1 and 'one' or 'many')
    if name and not name:find('[a-zA-Z]') then return left..name..right..quality,g end
end
-- In direct cases 2-4 take a singular genitive noun. Adjectives are
-- plural, normally nominative for feminine nouns and genitive otherwise.
local function few_items(one,many,g)
    if one==many then return one end
    local words,plural=G.name_words(one),G.name_words(many)
    local gen=G.gear_case(one,2)
    if gen==one then return end
    local form=G.name_words(gen)
    local plural_gen
    local i=1
    while words[i+1] and plural[i+1] do
        if G.modifier[words[i]] and G.modifier[plural[i]] then
            form[i]=G.inflect(plural[i],g==2 and 1 or 2)
        else
            -- In 'двуручный меч' the dictionary declines the whole noun
            -- phrase. Require both plural forms to confirm the adjective.
            if not plural[i]:find('[ыи]е$') then break end
            plural_gen=plural_gen or G.name_words(G.gear_case(many,2))
            if plural_gen[i]~=plural[i]:sub(1,-2)..'х' then break end
            form[i]=g==2 and plural[i] or plural_gen[i]
        end
        i=i+1
    end
    return table.concat(form,' ')
end
function G.counted_gear(s,c)
    local amount,raw=G.gear_count(s)
    if not amount then return end
    local base,left,right,stack=G.gear_marks(raw)
    if stack~='' then return end
    local body,quality=G.gear_quality(base)
    local n=tonumber(amount:sub(-2))
    local last=n>=11 and n<=14 and 0 or n%10
    local one,g,harvest=numbered_item(body,'one')
    if not one then return end
    local label
    if last==1 then label=G.gear_case(one,c)
    else
        local many=numbered_item(body,'many')
        if not many then return end
        if c~=1 and c~=4 then label=G.gear_case(many,c)
        elseif last>=2 and last<=4 then
            if harvest then
                local two=harvest_word(body,'2')
                label=two and two:match('^2 (.+)$')
            else label=few_items(one,many,g) end
        else label=G.gear_case(many,2) end
        g=4
    end
    if label and not label:find('[a-zA-Z]') then
        -- Keep the uncounted head for container checks (2 ведра, 5 вёдер).
        return amount..' '..left..label..right..quality,g,one
    end
end
-- In a mixture the material belongs in the same list as the bark, leaves
-- and roots. Emerald dye is named for its colour, not for the mineral.
local ingredients={
    ['морковный краситель']='моркови',['арбузный краситель']='арбуза',
    ['виноградный краситель']='винограда',['клюквенный краситель']='клюквы',
    ['черничный краситель']='черники',['голубичный краситель']='голубики',
    ['ежевичный краситель']='ежевики',['малиновый краситель']='малины',
}
local function dye_text(s)
    local mix=s:match('^смесь (.+)') or s:match('^a mixture of (.+)')
    s=mix or s
    s=s:gsub(', and ',', '):gsub(' and ',', ')
    local all,materials={},{}
    local common=true
    for _,raw in ipairs(G.words(s,', ')) do
        local v=G.d.item_dye and G.d.item_dye[raw] or raw
        if not v:find('краситель',1,true) then return end
        local ingr=v:match('^краситель из (.+)$') or ingredients[v]
        all[#all+1]=v
        if ingr then materials[#materials+1]=ingr else common=false end
    end
    if common and #materials>1 then return 'Смешаны красители из '..G.list(materials) end
    if #all>1 then return 'Смешаны '..G.list(all) end
    if #all==1 then return 'Использован '..all[1] end
end
local wet={
    ['water']='На поверхности капли воды',['вода']='На поверхности капли воды',
    ['dirty water']='На поверхности капли грязной воды',['mud']='На поверхности грязь',
    ['snow']='Предмет припорошен снегом',['ice']='На поверхности наледь',['dust']='Предмет запылился',
    ['salt water']='На поверхности капли солёной воды',['stagnant water']='На поверхности капли стоячей воды',
    ['blood']='На поверхности кровь',['sweat']='На поверхности пот',['vomit']='На поверхности рвотные массы',
    ['tears']='На поверхности следы слёз',['slime']='На поверхности слизь',['magma']='На поверхности магма',
}
for native,en in pairs({['грязная вода']='dirty water',['солёная вода']='salt water',
                        ['стоячая вода']='stagnant water',['снег']='snow',['грязь']='mud',
                        ['лёд']='ice',['пыль']='dust',['магма']='magma'}) do
    wet[native]=wet[en]
end
local function deposit(s)
    if s=='ice' or s=='лёд' then return 'лёд' end
    local detail=G.winter_tile(s)
    if detail and not s:find('dusting of ',1,true) then return detail end
    return G.encounters.spatter_label(s) or G.encounters.substance(s,false,false)
end
-- A list can name several owners. Keep their names out of the generic
-- list renderer, which rejects Latin letters in translated labels.
local function surface_list(s,resolve)
    if not s:find("'s ",1,true) then return G.gear_series(s,resolve) or resolve(s) end
    local labels={}
    local list=G.gear_series(s,function(mark)
        local label=resolve(mark)
        if not label then return end
        labels[#labels+1]=label
        return tostring(#labels)
    end)
    if list then return (list:gsub('%d+',function(n) return labels[tonumber(n)] end)) end
    return resolve(s)
end
local function coated(s)
    if wet[s] then return wet[s] end
    local water=G.water_label and G.water_label(s,2)
    if water then return 'На поверхности капли '..water end
    local e=G.encounters
    if e then
        local label=surface_list(s,deposit)
        if label then return 'На поверхности '..label end
    end
    for _,q in ipairs({{'blood','кровь'},{'кровь','кровь'},{'pus','гной'},{'sweat','пот'},{'vomit','рвотные массы'},{'tears','слёзы'},{'ichor','сукровица'},{'spittle','слюна'},{'venom','яд'},{'slime','слизь'},{'goo','слизь'}}) do
        local kind=s:match('^(.-) '..q[1]..'$')
        if kind and not kind:find('[a-zA-Z]') then return 'На поверхности '..q[2]..' '..gen(kind) end
    end
    if not s:find('[A-Za-z]') then return 'На поверхности — '..s end
end
-- The executable can translate the quality before it assembles the rest
-- of a native item card ("This is a превосходного качества гранит дверь").
-- Recognise that slot only. Russian sentences and quoted names may use
-- these same adjectives in their ordinary sense.
local grade_prefix={
    ['хорошего качества']='well-crafted',
    ['замечательного качества']='finely-crafted',
    ['превосходного качества']='superior quality',
    ['необыкновенный']='exceptional',
    ['шедевральный']='masterful',
    ['необыкновенной работы']='exceptional',['exceptionally worked']='exceptional',
    ['шедеврального исполнения']='masterful',['masterfully worked']='masterful',
}
-- Titles are opaque, including full stops, conjunctions and words that
-- otherwise introduce the maker. Never change the bytes inside a title.
local function quoted(s,replace)
    if not s:find('[«"]') then return s end
    local parts,pos={},1
    while true do
        local a,_,open=s:find('([«"])',pos)
        if not a then break end
        local b=s:find(open=='«' and '»' or '"',a+1,true)
        if not b then break end
        parts[#parts+1]=s:sub(pos,a-1)
        local name=s:sub(a,b)
        parts[#parts+1]=replace(name,s:sub(1,a-1)) or name
        pos=b+1
    end
    parts[#parts+1]=s:sub(pos)
    return table.concat(parts)
end
local title_slot={named=true,entitled=true,titled=true,called=true,read=true,reads=true,
    ['читаете']=true,['читает']=true,['читают']=true,['читаю']=true,['читаем']=true}
function G.protect_titles(s,gear)
    if not s:find('[«"]') then return s end
    local names,tag={},'\3'
    while s:find(tag,1,true) do tag=tag..'\3' end
    local text=quoted(s,function(name,before)
        if gear then
            -- Angle marks around an item itself are a wear indicator.
            local word=G.lower(before:match('([^ ]+) +$') or '')
            if not title_slot[word] and not noun[word] then
                local head=G.gear_marks(word)
                if not noun[head] and not noun[(word:gsub('[»}%+%*%-=\15\240]+$',''))] then return end
            end
        end
        names[#names+1]=name
        return tag..#names..'\4'
    end)
    if #names==0 then return text end
    local function restore(value)
        if value then return (value:gsub(tag..'(%d+)\4',function(i) return names[tonumber(i)] end)) end
    end
    return text,restore
end
local function maker_name(name)
    if name=='an unknown artisan' or name=='неизвестным мастером' then return 'неизвестный мастер' end
    if name=='an unknown artist' or name=='неизвестным художником' then return 'неизвестный художник' end
    return name
end
local maker_links={' created by ',' woven by ',' создан ',' соткана '}
local mixed_links={' создана ',' создано ',' созданы '}
local function maker_parts(item)
    if not item:find(' создан',1,true) and not item:find(' by ',1,true)
        and not item:find(' соткана ',1,true) and not item:find(' неизвестным художником$') then return end
    local masked=quoted(item,function(name) return string.rep('#',#name) end)
    local a,b
    local function first(links)
        for _,marker in ipairs(links) do
            local start,last=masked:find(marker,1,true)
            if start and (not a or start<a) then a,b=start,last end
        end
    end
    first(maker_links)
    if masked:find('[a-zA-Z]') then first(mixed_links) end
    if not a then
        a=masked:find(' by an unknown artist$')
        if a then b=a+3 else a=masked:find(' неизвестным художником$') b=a end
    end
    if a and a>1 and b<#item and not masked:sub(1,a-1):find('[«»"]') then
        local product=item:sub(1,a-1):gsub(',$','')
        return product,maker_name(item:sub(b+1))
    end
end
local function quality_parts(item,translate)
    -- The maker may follow an ordinary item, not just a masterwork.
    -- Split off the name before handling the grade or any list inside.
    local product,maker=maker_parts(item)
    if maker and maker_parts(maker) then return item,'' end
    if maker then item=product end
    -- Fine, trifle and lay pewter are three distinct alloys. A grade
    -- can still precede the full material name ("fine fine pewter").
    if item=='fine pewter' or item:find('^fine pewter ') then return item,'',maker end
    if translate or maker and item:find('^шедевральный ') then
        item=item:gsub('^fine ','finely-crafted ')
        for prefix,key in pairs(grade_prefix) do
            if item:sub(1,#prefix+1)==prefix..' ' then
                item=key..item:sub(#prefix+1)
                break
            end
        end
    end
    for key,text in pairs(G.terms.quality) do
        if item:sub(1,#key+1)==key..' ' then
            item=item:sub(#key+2)
            return item,' '..text,maker
        end
    end
    return item,'',maker
end
function G.gear_quality(item)
    -- Already translated prose can use these adjectives literally. Native
    -- grade prefixes are interpreted only in the 'This is a ...' slot.
    if not item:find('^[a-z]') then return item,'' end
    local body,quality,maker=quality_parts(item,true)
    if maker then return item,'' end
    return body,quality
end
-- The native item name puts the contents first and the material in
-- parentheses, e.g. "грибница толстошлемника Bag (лама шерстяной)".
local function filled(s)
    local contents,container,material=s:match('^(.+) ([Bb]ag) %(([^()]+)%)$')
    if not contents then contents,container,material=s:match('^(.+) (бочка) %(([^()]+)%)$') end
    if not contents or contents:find('[a-zA-Z]') or not G.cases[G.uncap(contents)] then return end
    local kind=container=='бочка' and container or 'мешок'
    local label=article(material..' '..kind)
    if label then return label,G.uncap(contents),kind,material,contents end
end
-- DF names an individual mechanism in the plural. Keep grouped rows
-- plural and change only a single item's own label and description.
local function mechanism_name(raw)
    local material=raw:match('^(.+) механизмы$')
    if material then return article(material..' механизм') end
end
function G.mechanism_row(item,x,y,cap,text,paint)
    if not item or item:getType()~=df.item_type.TRAPPARTS or item:getStackSize()~=1 then return end
    local raw=dfhack.items.getDescription(item,0)
    local one=mechanism_name(raw)
    if not one then return end
    local old=text(x,y,cap):gsub(' +$','')
    local many=article(raw)
    -- Masterwork stars are graphical tiles. Leave both in place.
    if item:getQuality()==5 and old:sub(1,1)==' ' then
        x,cap=x+1,cap-2
        old=old:sub(2)
    end
    if old~=raw and old~=many then
        local full=dfhack.items.getDescription(item,0,true)
        local a,b=full:find(raw,1,true)
        if not a then return end
        local left,right=full:sub(1,a-1),full:sub(b+1)
        if old~=full and (not many or old~=left..many..right) then return end
        one=left..one..right
    end
    if #one<=cap then paint(x,y,old,one) end
end

local function matches_heading(value,shown)
    if value==shown then return true end
    return shown:sub(-3)=='...' and #shown>=12 and value:sub(1,#shown-3)==shown:sub(1,-4)
end
function G.filled_heading(item,x,y,cap,text,paint)
    local raw=dfhack.items.getDescription(item,0)
    local label,contents,kind,mat,topic=filled(raw)
    if not label then return end
    local old=text(x,y,cap):gsub(' +$','')
    local decorated=dfhack.items.getDescription(item,0,true)
    local a,b=decorated:find(raw,1,true)
    if not a then return end
    local left,right=decorated:sub(1,a-1),decorated:sub(b+1)
    local alt=G.cap(kind)..': '..topic..' ('..mat..')'
    -- Some stock labels were already expanded before DF clipped the
    -- title of the sheet. Accept only the same vessel and contents.
    local prefix=left..G.cap(label:gsub(' из волокон ',' из '))..': '
    if not matches_heading(decorated,old) and not matches_heading(left..alt..right,old)
        and not matches_heading(prefix..contents..right,old) and not matches_heading(prefix..topic..right,old) then return end
    local prep=contents:match('^с[кмлтп]') and ' со ' or ' с '
    local with=prep..G.inflect(contents,5)
    local title=label..with
    if #title+#left+#right>cap then title=kind..with end
    if #title+#left+#right>cap then title=label end
    if #title+#left+#right<=cap then paint(x,y,old,left..title..right) end
end
-- The native link can be shorter than the material name. Resolve the
-- actual container and leave the separate view button at x+41 intact.
function G.fort_storage(item,x,h,text,paint)
    if h<25 then return end
    local old=text(x,20,40):gsub(' +$','')
    if old:sub(1,3)~='In ' or text(x+41,20,8)~='Смотреть' then return end
    local box=dfhack.items.getContainer(item)
    if not box then return end
    local raw=dfhack.items.getDescription(box,0)
    local name=filled(raw) or article(raw)
    if not name or name:find('[a-zA-Z]') then return end
    local loc=G.inflect(name,6)
    local label=loc~=name and 'В '..loc or 'Место: '..name
    if #label<=40 then paint(x,20,old,label) end
end
-- Resource sheets use the same generated reaction names as workshops.
-- Match the reaction id and the existing label before changing its case.
local use_verb={make='Изготовить: ',assemble='Собирать ',forge='Ковать '}
function G.fort_uses(v,x,h,text,paint)
    if h<26 or x<0 or #v.item_use==0 or #v.item_use~=#v.item_use_reaction_index then return end
    local y
    for _,row in ipairs({19,23}) do
        if text(x,row,11)=='Применения:' then y=row+2 break end
    end
    if not y then return end
    local reactions=df.global.world.raws.reactions.reactions
    for i,n in ipairs(v.item_use_reaction_index) do
        if y+i>=h-3 then break end
        if n>=0 and n<#reactions then
            local r=reactions[n]
            local raw=v.item_use[i].value
            if r.code:match('^MAKE_ENT%d+ IN') and raw==G.cap(r.name) then
                local label=G.music_job(r.name)
                if label and #label<=54 then
                    local old=text(x,y+i,54):gsub(' +$','')
                    local verb,who,noun=r.name:match('^(%a+) ([^ ]+) (.+)$')
                    local part=G.music_part(noun)
                    local alt=part and use_verb[verb] and use_verb[verb]..part.n..' '..who
                    if old==raw or old==alt then paint(x,y+i,old,label) end
                end
            end
        end
    end
end
local colours={}
for source,name in pairs(G.d.item_tint or {}) do colours[source],colours[name]=name,name end
local function colour_sentence(s)
    local raw=s:match('^The thread is (.+)$') or s:match('^Нить (.+)$')
    local lead,short='Цвет нити — ','Нить '
    if not raw then
        raw=s:match('^The material is (.+)$') or s:match('^Этот материал %- (.+)$')
        lead,short='Цвет материала — ','Материал '
    end
    if not raw then
        raw=s:match('^The object is (.+)$') or s:match('^The item is (.+)$') or s:match('^Этот предмет %- (.+)$')
        lead,short='Цвет — ','Предмет '
    end
    if not raw then return end
    local colour,dye=raw:match('^(.-) with (.+)$')
    local name=colours[colour or raw]
    if not name and colour and not colour:find('[a-zA-Z]') then name=colour end
    if not name then return end
    local label=(name:find('^цвета ') and short or lead)..name
    if not dye then return label end
    local dyes=dye_text(dye)
    if dyes then return label..'. '..dyes end
end
local harvest={}
for _,name in pairs(G.d.harvest or {}) do harvest[name]=true end
-- A cabochon can also be made from an ordinary stone. Only accept
-- shapes known to the game and a complete, recognised material.
local cabochons={}
for key,shape in pairs(G.d.gem_shape or {}) do
    if not key:find(' cut$') then cabochons[shape]=true end
end
local function inlaid_gem(raw)
    local grade,body=raw:match('^([^ ]+ качества) (.+)$')
    if grade and not grade_prefix[grade] then return end
    body=body or raw
    local gem=G.gem_name(body)
    if not gem then
        local shape,mat=body:match('^([^ ]+) (.+) кабошоны$')
        if not cabochons[shape] or not solids[mat] then return end
        gem=G.agree(shape,4)..' кабошоны из '..G.gear_case(mat,2)
    end
    if not grade then return gem end
    local head,stone=gem:match('^(.-кабошоны)( из .+)$')
    if head then return head..' '..grade..stone end
    return gem..' '..grade
end
local function material_list(raw,c,after_iz)
    local function material(k)
        -- After «из» a translated material already has its genitive.
        -- On redraw «кожи лося» must not become the plural «кож лося».
        if after_iz and c==2 and known_material(k:match('^пряжи из (шерсти .+)$') or k) then return k end
        if k:find(' кабошоны$') then
            local gem=inlaid_gem(k)
            if gem then return G.gear_case(gem,c) end
        end
        local key=G.item_tissue(k) or G.gear_material(k)
        if not G.cases[key] and not mat[key] then
            key=(G.natural_item and G.natural_item(k)) or G.gem_name(k,'SMALLGEM') or key
        end
        if not key:find('[A-Za-z]') then
            local word=G.gear_case(key,c)
            if word~=key or G.item_material_gender(key)
                or c==1 and G.gear_case(key,2)~=key then return word end
        end
    end
    return G.gear_series(raw,material) or material(raw)
end
-- DF can join several improvements, and each can have its own list of
-- materials. Only split at a second recognised improvement.
local improvements={
    {'глазурован ','Предмет покрыт ',5},{'glazed with ','Предмет покрыт ',5},
    {'обвит полосами ','По краю идут полосы из ',2},{'encircled with bands of ','По краю идут полосы из ',2},
    {'украшен висящими кольцами ','Подвесные кольца из ',2},{'is adorned with hanging rings of ','Подвесные кольца из ',2},
    {'угрожает шипами из ','Выступающие шипы из ',2},{'menaces with spikes of ','Выступающие шипы из ',2},
    {'инкрустирован ','Инкрустация — ',1},{'усеян ','Заклёпки из ',2},{'украшен ','Украшения из ',2},
    {'decorated with ','Предмет украшен ',5},{'encrusted with ','Предмет украшен ',5},
    {'studded with ','Предмет украшен ',5},
}
local function improvement(s)
    local raw=s:match('^It is (.+)$') or s:match('^This object (.+)$')
        or s:match('^Этот предмет (.+)$') or s:match('^Это (.+)$')
    if not raw or raw:find('["«\1]') then return end
    local function match(part)
        for _,rule in ipairs(improvements) do
            if part:sub(1,#rule[1])==rule[1] then return rule end
        end
    end
    if not match(raw) then return end
    if raw:find(' and ',1,true) then
        for _,rule in ipairs(improvements) do raw=raw:gsub(',? and '..rule[1],'\1'..rule[1]) end
    end
    local result={}
    for part in raw:gmatch('[^\1]+') do
        local rule=match(part)
        local detail=rule and material_list(part:sub(#rule[1]+1),rule[3])
        if not detail then return end
        result[#result+1]=rule[2]..detail
    end
    return table.concat(result,'. ')
end
local function graded_label(part)
    local body,grade=quality_parts((part:gsub('^an? ',''):gsub('^the ','')),true)
    local label=G.gear_phrase(body,1)
    if label then return label..grade end
end
local function separate_makers(product,maker)
    -- Require another complete object AND a maker marker. A conjunction
    -- alone can be part of the name ("Urist and Domas").
    local parts={}
    while maker do
        local label=graded_label(product)
        if not label or #parts>=24 then return end
        local head,next_maker=maker_parts(maker)
        if not next_maker then
            parts[#parts+1]=label..' (создатель — '..maker..')'
            return G.list(parts)
        end
        local name,other=head:match('^(.+),? and an? (.+)$')
        if not name then name,other=head:match('^(.+), an? (.+)$') end
        if not name then return end
        parts[#parts+1]=label..' (создатель — '..maker_name((name:gsub(',$','')))..')'
        product,maker=other,next_maker
    end
end
local function listed_items(s)
    if not G.gear_phrase or not s:find('[a-zA-Z]') then return end
    local text,restore=G.protect_titles(s,true)
    if text:find('"') then return end
    -- In a list the grade qualifies the adjacent noun. A maker's name,
    -- including any conjunctions, is outside the list.
    local product,maker=maker_parts(text)
    local names
    if maker and maker_parts(maker) then names=separate_makers(product,maker)
    else
        names=G.item_series(product or text,graded_label)
        if names and maker then names=names..'. Создатель — '..maker end
    end
    if restore then return restore(names) end
    return names
end
function G.titled_item(item,c)
    if not item:find('[«"\3]') and not item:find(' %(') then return end
    local base,left,right,stack=G.gear_marks(item)
    local copy=base:match('^(.-) %(copy%)$') or base:match('^(.-) %(копия%)$')
    if copy then base=copy end
    local raw,title=base:match('^(.-) («[^»]+»)$')
    if not raw then raw,title=base:match('^(.-) ("[^"]+")$') end
    if not raw then raw,title=base:match('^(.-) (\3+%d+\4)$') end
    if not raw and copy then raw=base end
    if not raw then return end
    raw=raw:gsub(' named$',''):gsub(' entitled$',''):gsub(' titled$',''):gsub(' called$','')
    local body,grade=G.gear_quality(raw)
    local name,g,head=G.counted_gear(body,c)
    if not name then
        name,g=article(body)
        if not name and G.supply_parts then name,g=G.supply_parts(body) end
        head=name
        if name then name=G.gear_case(name,c) end
    end
    if copy then
        local text=head and G.gear_marks(head)
        local key=text and (text:match('^(.-) из ') or text):match('([^ ]+)$')
        if key~='книга' and key~='свиток' and key~='кодекс' then return end
    end
    if name then
        local suffix=(title and ' '..title or '')..(copy and ' (копия)' or '')
        return left..name..suffix..grade..right..stack,g,head
    end
end
local states={full={'полон','полна','полно','полны'},empty={'пуст','пуста','пусто','пусты'},
    ['too hot']={'слишком горяч','слишком горяча','слишком горячо','слишком горячи'},
    ['too cold']={'слишком холоден','слишком холодна','слишком холодно','слишком холодны'},
    ['too salty']={'слишком солёный','слишком солёная','слишком солёное','слишком солёные'}}
-- DF can translate a predicate separately, before the subject and its
-- gender are known. Both the inventory log and the card use these suffixes.
local native_states={[' уже полон']='already full',[' уже заполнено']='already full',[' пусто']='empty',
    [' уже достаточно горячо']='hot enough already',[' слишком холодно']='too cold',
    [' слишком солёное']='too salty',[' слишком горячо']='too hot'}
function G.gear_predicate(raw)
    local vessel,predicate=raw:match('^(It) is (.+)$')
    if not vessel then vessel,predicate=raw:match('^(They) are (.+)$') end
    if not vessel then vessel,predicate=raw:match('^(.+) is (.+)$') end
    if not vessel then vessel,predicate=raw:match('^(.+) are (.+)$') end
    if vessel then return vessel,predicate end
    for ending,key in pairs(native_states) do
        if raw:sub(-#ending)==ending then return raw:sub(1,-#ending-1),key end
    end
end
function G.gear_state(raw,g)
    if raw=='hot enough already' and g then
        return 'уже достаточно '..({'горяч','горяча','горячо','горячи'})[g]
    end
    local state=raw:match('^already (.+)$')
    local words=states[state or raw]
    if words and words[g] then return (state and 'уже ' or '')..words[g] end
end
local wearers={}
for key in pairs(G.d.stain_species) do wearers[species(key)]=true end
local function sized_for(s)
    local raw=s:match('^It is sized for (.+)$') or s:match('^They are sized for (.+)$')
        or s:match('^Размер рассчитан на (.+)$')
    if not raw then return end
    local key=raw:gsub('^an? ',''):gsub('^the ','')
    local person=wearers[key] and key or species(key)
    if not person and G.report_actor then
        -- Plural species use the actor lexicon. Do not decline an
        -- arbitrary mod name or accept an item as the wearer.
        local label=G.report_actor(key)
        local forms=G.cases[label]
        if forms and forms[4]==forms[2] and forms[4]~=forms[1] then person=label end
    end
    if person then
        local form=G.encounters and G.encounters.species_form(person,4) or G.inflect(person,4)
        return 'Размер рассчитан на '..form
    end
end
local function sized_relic(s)
    if not s:find('sized for ',1,true) and not s:find('Размер рассчитан на ',1,true) then return s end
    local text,restore=G.protect_titles(s)
    text=text:gsub('([^%.!?]+)%.',function(part)
        local result=sized_for(G.trim(part))
        if result then return (part:match('^%s*') or '')..result..'.' end
    end)
    if restore then return restore(text) end
    return text
end
local card_sentences={
    ['This object is showing some wear']='Заметны следы износа',
    ['This object is threadbare']='Вещь протёрлась',
    ['This object is in tatters']='Вещь изодрана в клочья',
    ['This object is heavily worn']='Этот предмет сильно изношен',
    ['This object is mangled']='Этот предмет искромсан',
    ['You have not read this book']='Вы ещё не читали эту книгу',
    ['There is writing in the book, but you cannot read']='В книге что-то написано, но вы не умеете читать',
    ['There is writing on this item which you have not read']='На предмете есть текст, который вы ещё не читали',
    ['На предмете есть текст, который вы еще не читали']='На предмете есть текст, который вы ещё не читали',
    ['There is writing on this item, but you cannot read']='На предмете есть текст, но вы не умеете читать',
}
local function sentence(s,ctx)
    if card_sentences[s] then return card_sentences[s] end
    local size=sized_for(s)
    if size then return size end
    local decor=improvement(s)
    if decor then return decor end
    local plural=s:match('^These are (.+)$')
    if plural then
        local list=listed_items(plural)
        if list then ctx.first,ctx.g=list,4 return 'Это '..list end
        local raw,quality,maker=quality_parts(plural,true)
        if maker then quality=quality..'. Создатель — '..maker end
        if raw:find(' механизмы',1,true) then
            local one=mechanism_name(raw)
            if one then return 'Это '..one..quality end
        end
        local gem=G.gem_name(raw,'SMALLGEM')
        if gem then return 'Это '..gem..quality end
        if quality~='' then
            local label=article(raw) or (G.supply_text and G.supply_text(raw))
            if label then ctx.first,ctx.g=label,4 return 'Это '..label..quality end
        end
    end
    local item=s:match('^This is an? (.+)$') or s:match('^This is the (.+)$')
        or s:match('^It is an? (.+)$') or s:match('^Это (.+)$')
    if item then
        if ctx.music then return 'Это '..ctx.music end
        local list=listed_items(item)
        if list then ctx.first,ctx.g=list,4 return 'Это '..list end
        local quality,maker
        item,quality,maker=quality_parts(item,not s:find('^Это '))
        local grade=quality
        local creator=maker and '. Создатель — '..maker or ''
        quality=quality..creator
        local gem=G.gem_name(item)
        if gem then return 'Это '..gem..quality end
        local container,contents,kind=filled(item)
        if container then
            ctx.first,ctx.g=container,noun[kind][2]
            return 'Это '..container..quality..'. Внутри — '..contents
        end
        local ru,g=article(item)
        if not ru then ru,g=G.titled_item(item,1) end
        if ru then
            ctx.first=ru ctx.g=g
            return 'Это '..ru..quality
        end
        if G.describe_supply then
            local supply,gender=G.describe_supply(item,grade)
            if supply then
                ctx.first,ctx.g=supply,gender
                return supply..creator
            end
        end
        -- Unknown mod names stay untouched. A complete Cyrillic phrase can
        -- already be correctly inflected even when absent from agree.txt.
        local bare=item:gsub('«[^»]+»',''):gsub('"[^"]+"','')
        if bare:find('[А-Яа-яЁёоп]') and not bare:find('[A-Za-z{}%[%]]')
            and not G.clipped_item(G.gear_marks(item)) then
            return 'Это '..item..quality
        end
    end
    local mass=s:match('^This is (.+)$') or s:match('^These are (.+)$')
    if mass then
        if harvest[mass] then return 'Это '..mass end
        local list=listed_items(mass)
        if list then return 'Это '..list end
        local name,g=article(mass)
        if name then ctx.first=name ctx.g=g return 'Это '..name end
        if mat[mass] and mat[mass][3] and mat[mass][3]~='' then return 'Это '..mat[mass][3] end
        local label,g
        if G.supply_parts then label,g=G.supply_parts(mass) end
        if not label and G.supply_text then label=G.supply_text(mass) end
        if label then
            ctx.first,ctx.g=label,g or (plural and 4 or nil)
            return 'Это '..label
        end
    end
    if ctx.first then
        local master=s:match('^It was created by (.+)$') or s:match('^They were created by (.+)$')
            or s:match('^It was woven by (.+)$') or s:match('^They were woven by (.+)$')
        if master then return 'Создатель — '..maker_name(master) end
        if s=='All craftsmanship is of the highest quality' or s=='All craftsdwarfship is of the highest quality'
            or s=='Все ремесленникство высшего качества' then return 'Работа безупречна' end
    end
    if ctx.first and ctx.g then
        local subject=({'Он','Она','Оно','Они'})[ctx.g]
        local pronoun,predicate=G.gear_predicate(s)
        if pronoun~='It' and pronoun~='They' then predicate=nil end
        local state=predicate and G.gear_state(predicate,ctx.g)
        if state then return subject..' '..state end
        local fills=predicate and predicate:match('^filled with (.+)$')
        local holds=s:match('^It contains (.+)$') or s:match('^They contain (.+)$')
        if G.gear_phrase and (fills or holds) then
            local label=G.gear_phrase(fills or holds,fills and 5 or 1)
            if label and fills then
                return subject..' '..({'наполнен','наполнена','наполнено','наполнены'})[ctx.g]..' '..label
            elseif label then return 'Внутри — '..label end
        end
    end
    local colour=colour_sentence(s)
    if colour then return colour end
    if ctx.music and G.music_phrase then
        local line=G.music_phrase(s)
        if line then return line end
    end
    local m=s:match('^Он сделан из (.+) ткань$') or s:match('^It is made from (.+) cloth$')
    if m then
        local _,t=parse_material(m,3)
        if t and t~='' then
            if ctx.first and ctx.first:find(t,1,true) then return '' end
            return 'Ткань '..t
        end
        if not m:find('[A-Za-z]') then return 'Ткань из '..gen(m) end
    end
    -- Spatters and uniform coatings are different marks on the same garment.
    local splash=s:match('^It is spattered with (.+)$') or s:match('^They are spattered with (.+)$')
        or s:match('^It is забрызганный with (.+)$') or s:match('^They are забрызганный with (.+)$')
        or s:match('^It is забрызганный с (.+)$') or s:match('^They are забрызганный с (.+)$')
    if splash and G.encounters then
        local function stain(raw) return G.encounters.substance(raw,true,false) end
        local label=surface_list(splash,stain)
        if label then return 'На поверхности брызги '..label end
    end
    local substance=s:match('^It is покрытый with (.+)$') or s:match('^It is covered with (.+)$')
        or s:match('^It is covered in (.+)$') or s:match('^It is coated with (.+)$')
        or s:match('^They are covered with (.+)$') or s:match('^They are covered in (.+)$')
        or s:match('^They are coated with (.+)$') or s:match('^They are покрытый with (.+)$')
        or s:match('^It is покрытый с (.+)$') or s:match('^They are покрытый с (.+)$') or s:match('^Он покрыт (.+)$')
    if substance then return coated(substance) end
    local handle=s:match('^The handle is made from (.+)$') or s:match('^Ручка сделана из (.+)$')
    local rollers=s:match('^The rollers are made from (.+)$') or s:match('^Валки сделаны из (.+)$')
    if handle or rollers then
        local detail=material_list(handle or rollers,2,not s:find('^The '))
        if detail then
            if rollers then return 'Стержни сделаны из '..detail end
            local head=ctx.first and G.gear_marks(ctx.first) or ''
            head=head:match('^[^"«]*'):gsub(' с .*$','')
            local grip=false
            for word in head:gmatch('[^ ]+') do
                if word=='кинжал' or word=='меч' or word=='нож' or word=='топор' or word=='молот' then grip=true end
            end
            return (grip and 'Рукоять' or 'Ручка')..' сделана из '..detail
        end
    end
    local body=s:match('^It is made of (.+)$') or s:match('^It is made from (.+)$')
        or s:match('^They are made of (.+)$') or s:match('^They are made from (.+)$')
        or s:match('^Он сделан из (.+)$')
    if body then
        local materials=material_list(body,2)
        if materials then return 'Сделано из '..materials end
    end
end
-- DF describes a statue twice, once in its item name and once as an
-- image. The second sentence can add a number absent from the first.
local image_counts={
    two='двух',three='трёх',four='четырёх',five='пяти',six='шести',seven='семи',
    eight='восьми',nine='девяти',ten='десяти',eleven='одиннадцати',twelve='двенадцати',
}
local figure_numbers={two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,eleven=11,twelve=12}
local subjects={
    ['забытый зверь']='забытого зверя',['забытые звери']='забытых зверей',
    ['бука']='буки',['буки']='бук',
}
-- Generated creatures use adjectives that never occur in the raw
-- creature list. Limit this fallback to known heads and endings.
local generated={
    ['демон']='демона',['дьявол']='дьявола',['титан']='титана',
    ['демоны']='демонов',['дьяволы']='дьяволов',['титаны']='титанов',
    ['чудища']='чудищ',['исчадия']='исчадий',['чудовища']='чудовищ',
    ['чудовище']='чудовища',
}
local function generated_subject(name)
    local stem,ending,head=name:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя%-]+)(..) ([^ ]+)$')
    local noun=generated[head]
    if not noun then return end
    local plural=head:match('[ыая]$')
    if plural and (ending=='ые' or ending=='ие') then
        return stem..(ending=='ые' and 'ых ' or 'их ')..noun
    elseif not plural and (ending=='ый' or ending=='ой' or ending=='ое') then
        return stem..'ого '..noun
    end
end
local function statue(s)
    local material,topic=s:match('^(.+) статуя of (.+)$')
    if not material or s:find('[«"]') then return end
    local body=article(material..' статуя')
    if not body then return end
    local name=topic:gsub('^an? ','')
    if name:find('[a-zA-Z]') or name=='' then return end
    local genitive=subjects[name] or creature[name] or G.creature_form(name,2) or G.inflect(name,2)
    if genitive==name and not creature[name] and not G.cases[name] then
        genitive=generated_subject(name)
        local animal=name:match('^(.-)%-оборотень$') or name:match('^(.-)%-оборотни$')
        if animal and (creature[animal] or G.cases[animal]) then
            genitive=gen(animal)..(name:match('оборотни$') and '-оборотней' or '-оборотня')
        end
    end
    return {base=body,material=material,topic=topic,name=name,genitive=genitive}
end

-- Image quality belongs to the design, independently of item quality.
-- The "n" of "an image" survives when DF translates just the article.
local designs={
    ['n']='',['']='',
    ['хорошего исполнения']='хорошо',
    ['замечательного исполнения']='искусно',
    ['превосходного исполнения']='превосходно',
    ['необыкновенного исполнения']='с исключительным мастерством',
    ['шедеврального исполнения']='мастерски',
}
-- Historical figures can be followed by a pose, a separate event
-- caption, or both. Preserve the wording of names and the two titles
-- of a named event. Unknown continuations are left to DF.
local function god_image(subject)
    local name,spheres,form=subject:match('^(.-), божество (.-), изображаемое как (.+)$')
    if not name then return end
    local icon,others=form:match('^(.-) and (.+)$')
    form=icon or form
    if form:find('[a-zA-Z]') then return end
    local words={}
    for _,word in ipairs(G.words(spheres:gsub(', and ',', '):gsub(' and ',', '):gsub(' и ',', '),', ')) do
        words[#words+1]=G.gen(word)
    end
    local gender,shape=form:match('^%((.)%.%) (.+)$')
    local body
    if shape=='человек' then body=gender=='м' and 'мужчины' or gender=='ж' and 'женщины' end
    if not body and shape and G.cases[shape] then
        body=G.gen(shape)..(gender=='м' and ' мужского пола' or gender=='ж' and ' женского пола' or '')
    end
    body=body or G.gen(form)
    return 'Божество '..G.list(words)..' '..name..' изображено в облике '..body,others
end

local small_groups={['дварфы']='дварфа',['эльфы']='эльфа',['гоблины']='гоблина',
    ['люди']='человека',['кобольды']='кобольда'}
local numerals={two='два',three='три',four='четыре',five='пять',six='шесть',seven='семь',
    eight='восемь',nine='девять',ten='десять',eleven='одиннадцать',twelve='двенадцать'}
local function statue_action(shared,clause,deity)
    clause=clause:gsub('^[Tt]he ','')
    local line,actor,object=shared.action(clause)
    if not line and deity then
        local who,be,name=clause:match('^(.+) ([a-z]+) преклоняются себя перед (.+)$')
        if name==deity and (be=='are' or be=='is') then
            actor,object=who,name
            line=shared.figures(who)..(be=='are' and ' падают' or ' падает')..' ниц перед божеством '..name
        end
    end
    if not line then return end
    local n,group=actor:match('^([a-z]+) (.+)$')
    if numerals[n] then
        local name=figure_numbers[n]<=4 and small_groups[group] or figure_numbers[n]>4 and G.cases[group] and G.gen(group)
        local original=shared.figures(actor)
        if name and line:sub(1,#original)==original then
            line=numerals[n]..' '..name..line:sub(#original+1)
        end
    end
    return line,actor,object
end

local function statue_scene(art,subject,tail)
    local shared=G.artwork
    if not shared or not subject:find(art.name,1,true) then return end
    local act,history=G.trim(tail):match('^(.-)(Работа относится к .+)%.$')
    local event=history and shared.event(history)
    if history and (not event or event:find('[A-Za-z]')) then return end
    act=G.trim(act or tail)
    local lines={}
    local merged=false
    local god,company=god_image(subject)
    if god then lines[1]=god end
    local actor,race,rest=subject:match('^(.+) the (.-) and (.+)$')
    if act~='' then
        if act:sub(-1)~='.' then return end
        for clause in act:gmatch('([^%.]+)%.') do
            clause=G.trim(clause)
            local line,agent,object=statue_action(shared,clause,god and art.name)
            local center,crowd=shared.surround(clause)
            if center then
                local others=crowd:gsub('^[Tt]he ','')
                local _,counted=shared.counted(others)
                local group=shared.figures(others)
                local circle=counted or (G.cases[group] and G.gen(group))
                if not circle then return end
                local endnote=' в окружении '..circle
                if #lines>0 and lines[#lines]:sub(1,#center+1)==center..' ' then
                    lines[#lines]=lines[#lines]..endnote
                else
                    local title=actor==center and race..' '..center or shared.figures(center)
                    lines[#lines+1]=G.cap(title)..endnote
                end
            elseif not line or line:find('[A-Za-z]') then return
            elseif actor and object==actor and agent and event and
                    history:find('the killing of the '..race..' '..actor..' by ',1,true)
                    and event:find(actor,1,true) and event:find(G.cap(shared.figures(agent)),1,true)
                    and line:find(' сражает ',1,true) and event:find(' убивает ',1,true) then
                -- The action is the same killing that is dated below.
                event=event:gsub(' убивает ',' сражает ',1)
                event=event:gsub(' в «([^«»]+)» %(([^%)]+)%)','. Место — «%1» (%2)',1)
                merged=true
            elseif actor and agent==actor and object and shared.figures(object)==shared.figures(rest) then
                lines[#lines+1]=G.cap(race)..' '..line
            else
                if not god and #lines==0 then lines[1]='На статуе — '..shared.figures(subject) end
                lines[#lines+1]=G.cap(line)
            end
        end
    end
    if company and not act:find(company,1,true) then
        lines[#lines+1]='Рядом — '..shared.figures(company)
    end
    if #lines==0 and not merged then lines[1]='На статуе — '..shared.figures(subject) end
    if event then lines[#lines+1]=event end
    local value=table.concat(lines,'. ')
    if value=='' or value:find('[A-Za-z]') then return end
    return value..'.'
end

local function statue_text(s)
    local item,design,subject,source,tail=s:match('^This is an? (.-статуя of .-)%.%s+Предмет это(.-) изображение of (.-) in ([^%.]+)%.%s*(.*)$')
    if not item then return end
    local style=designs[G.trim(design)]
    if not style then return end
    local material,artist=source:match('^(.-) by (.+)$')
    local quality,maker
    item,quality,maker=quality_parts(item,true)
    local art=statue(item)
    if not art or art.material~=(material or source) then return end
    local count,rest=subject:match('^([a-z]+) (.+)$')
    local quantity=image_counts[count]
    local result='Это '..art.base..quality
    if tail~='' or (quantity and rest or subject:gsub('^an? ',''))~=art.name then
        local scene=statue_scene(art,subject,tail)
        if not scene then return end
        result=result..'. '..scene
        if style~='' then result=result..' Изображение выполнено '..style..'.' end
    elseif art.genitive then
        local who=(quantity and quantity..' ' or '')..art.genitive
        if style=='' then result=result..' с изображением '..who..'.'
        else result=result..'. Изображение '..who..' выполнено '..style..'.' end
    else
        result=result..'. На статуе — '..art.name..'.'
        if quantity then result=result..' Число фигур — '..figure_numbers[count]..'.' end
        if style~='' then result=result..' Изображение выполнено '..style..'.' end
    end
    if maker and artist and maker~=artist then
        return result..' Создатель статуи — '..maker..'. Автор изображения — '..artist..'.'
    end
    if maker or artist then result=result..' Автор — '..(maker or artist)..'.' end
    return result
end

local function statue_caption(raw,shown,cap,decorated)
    local art=statue(raw)
    if not art then return end
    local a,b=(decorated or raw):find(raw,1,true)
    local left=a and decorated and decorated:sub(1,a-1) or ''
    local right=b and decorated and decorated:sub(b+1) or ''
    local function matches(value)
        return matches_heading(value,shown)
    end
    local translated=art.base..' of '..art.topic
    local function known(value)
        if matches(value) then left,right='','' return true end
        return matches(left..value..right)
    end
    if not known(raw) and not known(translated) then
        -- DF-RU can agree a plural adjective as singular when the noun
        -- itself does not change, e.g. гигантские кенгуру. Keep the
        -- number from the native description, never from that rendering.
        local word,tail=art.name:match('^([^ ]+) (.+)$')
        if not word or not adj[word] or adj[word][4]~=word then return end
        local recognized=false
        for i=1,3 do
            local alias=adj[word][i]..' '..tail
            if creature[alias] and known(art.base..' of '..alias) then recognized=true break end
        end
        if not recognized then return end
    end
    local suffix=art.genitive and ' '..art.genitive or ' — '..art.name
    local limit=cap-#left-#right
    local value=art.base..suffix
    if #value>limit then value='статуя'..suffix end
    if #value>limit then value=G.cap(art.name) end
    if #value>limit then value=value:sub(1,limit-3):gsub(' +$','')..'...' end
    return left..value..right
end

function G.statue_row(item,x,y,cap,text,paint)
    if not item or item:getType()~=df.item_type.STATUE then return end
    local old=text(x,y,cap):gsub(' +$','')
    -- DF renders the masterwork stars as graphics-only tiles. Keep
    -- their spaces intact instead of treating them as part of the name.
    if item.quality==5 and old:sub(1,1)==' ' then
        x,cap=x+1,cap-2
        old=old:sub(2)
    end
    if not old:find(' of ',1,true) and not old:find('...',1,true) then return end
    local raw=dfhack.items.getDescription(item,0)
    -- Material agreement can leave the original longer than the space
    -- before the buttons. Match the entire old string before clearing it.
    if #old>=cap-1 and old:sub(-3)~='...' then
        local full=text(x,y,cap+16)
        old=full:match('^(.-)  ') or full
    end
    local label=statue_caption(raw,old,cap,dfhack.items.getDescription(item,0,true))
    if label then paint(x,y,old,label) end
end

-- A whole, unlinked item paragraph can occur both in an item card
-- and in Legends. Never pass an English material to a plural stripper.
function G.item_inlay(s)
    local tissue=s:find(' копыто',1,true) or s:find(' шёлк',1,true)
    if not tissue and (not s:find('кабошоны',1,true) or not s:find('It is ',1,true)) then return end
    local intro,rest=s:match('^(This is an? [^%.]+)%. +(.+)$')
    if not intro or intro:find('["«]') then return end
    local out={sentence(intro,{})}
    if not out[1] then return end
    if rest:find('^Все ремесленникство высшего качества%. ') then
        out[#out+1]='Работа безупречна'
        rest=rest:gsub('^[^%.]+%. +','')
    end
    if tissue then
        -- Parse one improvement at a time. Moving «копыто» across
        -- "and" would also make it the material of the gemstone.
        while rest~='' do
            local clause,tail=rest:match('^([^%.]+)%. *(.*)$')
            local detail=clause and improvement(clause)
            if not detail then return end
            out[#out+1]=detail
            rest=tail
        end
        if #out>1 then return table.concat(out,'. ')..'.' end
        return
    end
    local detail,tail=rest:match('^It is ([^%.]+)%. *(.*)$')
    if not detail then return end
    local inlay,band=detail:match('^инкрустирован (.+) and обвит полосами (.+)$')
    if not inlay then
        inlay=detail:match('^инкрустирован (.+)$')
        band=detail:match('^обвит полосами (.+)$')
    end
    if not inlay and not band then return end
    if inlay then
        local gems=inlaid_gem(inlay)
        if not gems then return end
        out[#out+1]='Инкрустация — '..gems
    end
    if band then
        local rim=inlaid_gem(band)
        if not rim then return end
        out[#out+1]='По краю — '..rim
    end
    if tail~='' then
        local spikes=tail:match('^Этот предмет угрожает шипами из ([^%.]+)%.$')
        local material=spikes and material_list(spikes,2)
        if not material then return end
        out[#out+1]='Предмет усажен шипами из '..material
    end
    return table.concat(out,'. ')..'.'
end
local function description(s,kind,count)
    if kind and G.harvest_description then
        local text=G.harvest_description(s,kind,count)
        if text then return text end
    end
    if s:find('статуя of ',1,true) then
        local art=statue_text(s)
        if art then return art end
    end
    if G.coin_description and (s:find(' валюта ',1,true) or s:find(' currency of ',1,true)) then
        local money=G.coin_description(s)
        if money then return money end
    end
    local inlay=G.item_inlay(s)
    if inlay then return inlay end
    if G.relic_description and (s:find('ремесленникство',1,true) or s:find('Текстовая часть состоит',1,true)
        or s:find('На предмете написано ',1,true) or s:find('На плите начертано',1,true)
        or s:find('-переплётный кодекс',1,true) or s:find('пергаментный свиток',1,true)
        or s:find('Этот предмет ',1,true) and (s:find('кабошоны',1,true) or s:find('огранки',1,true))) then
        -- Relic prose has a specialised renderer. The ordinary heading
        -- can still name an artisan and the grade of the base item.
        local lead,tail=s:match('^(.-)%.%s+(Все ремесленникство высшего качества%..*)$')
        if lead and maker_parts(lead) then
            local head=sentence(lead,{})
            if head then return head..'. '..(G.relic_description(sized_relic(tail)) or tail) end
        end
        local text=G.relic_description(sized_relic(s))
        if text and text~=s then return text end
    end
    local out={}
    local ctx={music=G.music_title and G.music_title(s)}
    local found=false
    local text,restore=G.protect_titles(s)
    for raw,delim in (text..'\1'):gmatch('(.-)([%.%!%?\1]+)') do
        local part=G.clean(raw)
        if restore then part=restore(part) end
        if part~='' then
            local ru=sentence(part,ctx)
            if ru then found=true end
            if ru~='' then out[#out+1]=(ru or part)..delim:gsub('\1','') end
        end
    end
    if found then return table.concat(out,' ') end
end
local last={}
local function card(p)
    if not p.open or #p.viewing_itid==0 or p.description_width<10 or #p.description.text==0 then
        last={} return
    end
    local s=p.raw_description
    if not s or #s==0 or s:find('[',1,true) then return end
    local w,id=p.description_width,p.viewing_itid[0]
    if last.s~=s or last.w~=w or last.id~=id then
        local item=df and df.item and df.item.find(id)
        local kind=item and df.item_type[item:getType()]
        local plant=kind=='PLANT' or kind=='SEEDS' or kind=='PLANT_GROWTH'
        local res=description(s,kind,plant and item:getStackSize())
        last={s=s,w=w,id=id}
        if res and #res>0 then
            last.text=res
            last.lines=G.wrap(res,w-1)
            last.long=s:find('статуя of ',1,true) or
                ((s:find(' валюта ',1,true) or s:find(' currency of ',1,true))
                 and res:find('Валюта «',1,true) and (s:find(' стороне монеты ',1,true)
                    or s:find('On the front of the coin ',1,true) or s:find("On the coin's back ",1,true)))
        end
    end
    return last
end
local function matches(box,lines)
    if #box.text<#lines then return false end
    for i,word in ipairs(box.text) do
        if word.value~=(lines[i+1] or '') then return false end
    end
    return true
end
local function show(p,setbox)
    local c=card(p)
    if c and c.text and not matches(p.description,c.lines) then setbox(p.description,c.text,c.w-1) end
end
-- A material substitution can leave the beginning of the next sentence
-- beyond the right edge, even after the description itself was updated.
-- Leave the intervening cells and any neighbouring label untouched.
local function card_tail(c,x,native,text)
    if c.long or #c.lines<2 or not c.s:find('%. +It is ') or text(x+56,11,6)~='  It  ' then return end
    -- The complete native box has already been checked against c.s below.
    -- Its material name need not start at the translated column.
    if native and native[2] and native[2]:find('%. +It *$') then return true end
    return text(x,10,56):gsub(' +$','')==c.lines[1] and text(x,11,56):gsub(' +$','')==c.lines[2]
end
-- DF can reconstruct a sheet between the update tick and rendering. Cover
-- this frame only if the underlying box still contains the original text.
-- Coin and statue sheets have an eight-line window. Use the existing scroll offset
-- and never change which part of the description the player has selected.
function G.item_refresh(p,w,h,text,paint)
    if w<114 or h<24 or not p.open or #p.viewing_itid~=1 or p.description_width~=54 then return end
    local n=#p.description.text
    if n==0 then return end
    local c=card(p)
    if not c or not c.lines then return end
    local start=p.scroll_position_description
    if not c.long and (n>6 or #c.lines>6 or start~=0) then return end
    if start<0 or start>=n then return end
    local x=w-96
    if matches(p.description,c.lines) then
        if start==0 and card_tail(c,x,nil,text) then paint(x+58,11,'It','  ',x,10) end
        return
    end
    local native={}
    for _,word in ipairs(p.description.text) do native[#native+1]=word.value end
    if G.clean(table.concat(native,' '))~=G.clean(c.s) then return end
    local tail=start==0 and card_tail(c,x,native,text)
    -- The built-in substitution can widen a 54-column line by two cells.
    -- Leave frame borders, the description scrollbar and action rows alone.
    for i=1,math.min(8,math.max(n,#c.lines)-start) do
        local y=9+i
        -- A native material substitution can move this line two cells
        -- left on a narrow sheet. Clear only a confirmed overhang.
        local prefix='Он сделан из '
        local line=native[start+i]
        if line and line:sub(1,#prefix)==prefix and text(x-2,y,#prefix)==prefix then
            paint(x-2,y,'Он','  ')
        end
        local old=text(x,y,tail and i==2 and 60 or 56):gsub(' +$','')
        local updated=c.lines[start+i] or ' '
        if old~='' or updated~=' ' then paint(x,y,old,updated,x,10) end
    end
end
G.item_name=article
G.item_genitive=gen
G.material_name=function(s,body,g)
    local mod,tail=parse_material(s,g)
    if not mod then return body..' из '..G.gen(s) end
    return (mod~='' and mod..' ' or '')..body..(tail~='' and ' '..tail or '')
end
return {item_show=show,item_desc=description,item_name=article}
end

