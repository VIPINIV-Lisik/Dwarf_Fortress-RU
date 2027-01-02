-- Supply lists use numerical category order for owned items and tab order
-- for available categories. Keep the native buttons, prices and row indices.
return function(G)
local organs={
    ['сердце']=3,['сердца']=4,['лёгкое']=3,['лёгкие']=4,['печень']=2,['желудок']=1,
    ['кишки']=4,['рубец']=1,['мозг']=1,['мозги']=4,['глаз']=1,['глаза']=4,
    ['селезёнка']=2,['почка']=2,['почки']=4,['мясо']=3,['жир']=1,['сало']=3,
}
local plurals={['сердце']='сердца',['лёгкое']='лёгкие',['желудок']='желудки',['рубец']='рубцы',
    ['мозг']='мозги',['глаз']='глаза',['селезёнка']='селезёнки',['почка']='почки'}
for _,v in pairs(plurals) do organs[v]=4 end
local cuts={meat='мясо',heart='сердце',hearts='сердца',lung='лёгкое',lungs='лёгкие',liver='печень',
    stomach='желудок',stomachs='желудки',intestines='кишки',guts='кишки',tripe='рубец',
    brain='мозг',brains='мозги',eye='глаз',eyes='глаза',spleen='селезёнка',spleens='селезёнки',
    kidney='почка',kidneys='почки',fat='жир',gizzard='желудок',gizzards='желудки',
    sweetbread='поджелудочная железа',sweetbreads='поджелудочные железы'}
local function meat(s,stacked)
    s=s:gsub('^prepared ','приготовленный '):gsub('^minced ','рубленый ')
    local animal,part=s:match('^(.+) ([^ ]+)$')
    local prep=animal and (animal:match('^приготовленный ') or animal:match('^рубленый ')) or ''
    if animal and cuts[part] then
        local who=G.gear_species(animal:sub(#prep+1))
        if not who then return end
        s=prep..who..' '..cuts[part]
    end
    prep=s:match('^(приготовленный) ') or s:match('^(рубленый) ')
    if prep then s=s:sub(#prep+2) end
    local source=s:match('^(.+) сладкое мясо$') or s:match('^(.+) поджелудочная железа$')
    local plural=s:match('^(.+) поджелудочные железы$')
    if source or plural then
        local g=(stacked or plural) and 4 or 2
        local label=g==4 and 'поджелудочные железы' or 'поджелудочная железа'
        local prefix=prep and G.agree(prep,g)..' ' or ''
        local who=source or plural
        return prefix..label..' '..G.item_genitive(G.gear_species(who) or who),g
    end
    local name,part=s:match('^(.+) ([^ ]+)$')
    -- Names of gems and products made from them end in the same word
    -- as a butcher's cut. Neither is an animal or a serving of meat.
    if part=='глаз' or part=='глаза' then
        -- A translated count («2 кошачьих глаза», «5 тигровых глаз»)
        -- has a genitive modifier, not a creature name.
        if name:find('^%d+ ') or name:find(' из ',1,true) or (G.natural_item and G.natural_item(s)) then return end
    end
    if stacked and plurals[part] then part=plurals[part] end
    local g=organs[part]
    if not g then return end
    local base=prep and G.agree(prep,g)..' '..part or part
    return base..' '..G.item_genitive(G.gear_species(name) or name),g
end
local staples={water='вода',milk='молоко',meat='мясо',fish='рыба',cheese='сыр',food='еда',yarn='пряжа',
    flour='мука',honey='мёд',salt='соль',bread='хлеб',butter='масло',fat='жир',tallow='топлёный жир',
    leather='кожа',wool='шерсть',silk='шёлк',ivory='слоновая кость',parchment='пергамент',
    ['sheet of paper']='лист бумаги',['sheets of paper']='листы бумаги',
    paper='бумага',ink='чернила',blood='кровь',snow='снег',ice='лёд',wax='воск',soap='мыло',
    powder='порошок',remains='останки',vermin='мелкая живность',animal='животное',slate='сланец',
    ['lump of coal']='кусок угля',['written contents']='текст',['unbound scroll']='свиток без крепления',
    ['tanned hide']='дублёная шкура',['fresh water']='пресная вода',
    ['sheet of parchment']='лист пергамента',['parchment sheet']='лист пергамента',
    ['sheet of papyrus']='лист папируса',['papyrus sheet']='лист папируса',
    ['paper sheet']='лист бумаги',['sheets of parchment']='листы пергамента',
    ['sheets of papyrus']='листы папируса',['raw fish']='неразделанная рыба',
    ['prepared fish']='разделанная рыба',['uncooked fish']='сырая рыба'}
local food_gender={['вода']=2,['молоко']=3,['мясо']=3,['рыба']=2,['сыр']=1,['еда']=2,['пряжа']=2,
    ['мука']=2,['мёд']=1,['соль']=2,['хлеб']=1,['масло']=3,['жир']=1,['топлёный жир']=1,
    ['кожа']=2,['шерсть']=2,['шёлк']=1,['слоновая кость']=2,['пергамент']=1,['лист бумаги']=1,
    ['листы бумаги']=4,['шкура']=2,['кость']=2,['кости']=4,['рог']=1,['рога']=4,['копыто']=3,
    ['копыта']=4,['зуб']=1,['зубы']=4,['панцирь']=1,['пергамент из кожи']=1,
    ['бумага']=2,['чернила']=4,['кровь']=2,['снег']=1,['лёд']=1,['воск']=1,['мыло']=3,
    ['порошок']=1,['останки']=4,['мелкая живность']=2,['животное']=3,['дублёная шкура']=2,
    ['сланец']=1,['кусок угля']=1,['текст']=1,['свиток без крепления']=1,
    ['пресная вода']=2,['лист пергамента']=1,['лист папируса']=1,['листы пергамента']=4,
    ['листы папируса']=4,['неразделанная рыба']=2,['разделанная рыба']=2,['сырая рыба']=2,
    ['череп']=1,['черепа']=4,['труп']=1,['трупы']=4,['перо']=3,['перья']=4}
G.gear_gender=food_gender
local products={milk='молоко',cheese='сыр',leather='кожа',wool='шерсть',silk='шёлк',
    hide='шкура',bone='кость',bones='кости',horn='рог',horns='рога',hoof='копыто',hooves='копыта',
    tooth='зуб',teeth='зубы',skin='шкура',shell='панцирь',parchment='пергамент из кожи',
    blood='кровь',skull='череп',skulls='черепа',corpse='труп',corpses='трупы',remains='останки',
    feather='перо',feathers='перья',tallow='топлёный жир',
    ['кожа']='кожа',['шерсть']='шерсть',['шёлк']='шёлк',['молоко']='молоко',['сыр']='сыр'}
local fish_gender={}
for _,name in pairs(G.d.gear_fish) do
    local head=name:match('^[^-]+') or name
    fish_gender[name]=(head:find('[ая]$') or head:find('форель$') or head=='сельдь' or head=='гуппи') and 2 or 1
end
for _,name in pairs(G.d.gear_fish_many) do fish_gender[name]=fish_gender[name] or 4 end
for name,g in pairs(fish_gender) do food_gender[name]=g end
local fish_state={raw='неразделанный',prepared='разделанный',uncooked='сырой',dried='сушёный'}
local native_fish_state={}
for _,state in pairs(fish_state) do
    for gender=1,4 do
        local word=G.agree(state,gender)
        native_fish_state[word]=state
        native_fish_state[(word:gsub('ё','е'))]=state
    end
end
local function catch(s,stacked)
    local prep,rest=s:match('^([^ ]+) (.+)$')
    local state=fish_state[prep] or native_fish_state[prep]
    local key=state and rest or s
    local one,many=G.d.gear_fish[key],G.d.gear_fish_many[key]
    local name=(stacked and many) or one or many or (state and fish_gender[key] and key)
    if not name then return end
    local g=(name==many and (not one or stacked)) and 4 or fish_gender[name]
    if state then name=G.agree(state,g)..' '..name end
    return name,g
end
local function marked_fish(s,portions)
    local raw,mark=s:match('^(.+), ([\11\12])$')
    local sex=mark and (mark=='\11' and 'самец' or 'самка')
    if not raw then raw,sex=s:match('^(.+) %((самец)%)$') end
    if not raw then raw,sex=s:match('^(.+) %((самка)%)$') end
    if not raw then return end
    local name,g=catch(raw,false)
    if not name and fish_gender[raw] then name,g=raw,fish_gender[raw] end
    -- Older saves can have another species from the noun dictionary.
    if not name and portions and mark and G.cases[raw] then name=raw end
    if name then return name..' ('..sex..')',g end
end
local function product(s,stacked)
    local name=staples[s] or products[s] or s
    if food_gender[name] then return name,food_gender[name] end
    if s:find('[\11\12)]$') then
        local label,g=marked_fish(s)
        if label then return label,g end
    end
    local fish,gender=catch(s,stacked)
    if fish then return fish,gender end
    local owner,part=s:match('^(.+) ([^ ]+)$')
    if part=='глаз' or part=='глаза' then
        local head=s:match('^(.-) из .+ глаза$')
        if head then
            local label,g=G.item_name(head)
            if label==head then return s,g end
        elseif G.natural_item then
            local gem,g=G.natural_item(s)
            if gem then return gem,g end
        end
    end
    if part=='fiber' or part=='fibre' then
        local fibre=G.fibre_source(owner)
        if fibre then return 'волокно '..fibre,3 end
    end
    local plant=s:match('^(.+) paper sheet$')
    if plant then return G.material_name(plant,'лист бумаги',1),1 end
    if part=='shell' then return G.item_tissue(s) end
    if products[part] then
        local animal=G.gear_species(owner)
        if animal then return products[part]..' '..G.item_genitive(animal),food_gender[products[part]] end
    end
    if cuts[part] or organs[part] then return meat(s,false) end
end
-- DF can localize the noun separately from either water qualifier.
local water_types={salt='солёная',stagnant='стоячая',dirty='грязная',clean='чистая',fresh='пресная',
    ['соль']='солёная',['застоявшаяся']='стоячая',['соленая']='солёная',
    ['солёная']='солёная',['стоячая']='стоячая',['грязная']='грязная',['чистая']='чистая',['пресная']='пресная'}
local function water(s)
    if s=='water' or s=='вода' or s=='some water' then return 'вода' end
    local raw=s:match('^(.+) water$') or s:match('^(.+) вода$')
    if not raw then return end
    raw=raw:gsub('^some ','')
    if water_types[raw] then return water_types[raw]..' вода' end
    local a,b=raw:match('^([^ ]+) ([^ ]+)$')
    if water_types[a]=='стоячая' and water_types[b]=='солёная' then return 'стоячая солёная вода' end
end
local function water_label(s,c)
    local raw,left,right,stack=G.gear_marks(s)
    local liquid=water(raw)
    if liquid then return left..G.gear_case(liquid,c or 1)..right..stack end
end
G.water_label=water_label
local function uncommon(s,kind,stacked)
    if kind=='WOOD' then
        local wood=s:match('^(.+) брёвна$') or s:match('^(.+) бревно$') or s:match('^(.+) logs?$')
        if wood then return G.supply_logs(G.gear_material(wood),stacked),stacked and 4 or 3 end
    elseif kind=='POWDER_MISC' and s:find('^краситель из ') then
        -- Reflow long dye names in the narrower owned-items column too.
        return s,1
    elseif kind=='EGG' then
        local bird=s:match('^(.+) eggs?$') or s:match('^(.+) яйцо$') or s:match('^(.+) яйца$')
        bird=G.gear_species(bird) or bird
        if bird and (stacked or s:find(' eggs$') or s:find(' яйца$')) then return 'яйца '..G.item_genitive(bird),4 end
        if bird then return 'яйцо '..G.item_genitive(bird),3 end
    elseif kind=='COIN' and G.coin_title then return G.coin_title(s,stacked)
    elseif kind=='LIQUID_MISC' then
        local known=water(s)
        if known then return known,2 end
        local fluid=G.encounters.substance(s)
        if fluid then return fluid,G.gender[fluid:match('^[^ ]+')] end
    elseif kind=='SHEET' then
        local source=s:match('^(.+) пергаментный лист бумаги$')
        if source then return 'пергамент из кожи '..G.item_genitive(source),1 end
        if s=='пергамент лист бумаги' then return 'пергамент',1 end
        local plant=s:match('^(.+) лист бумаги$')
        if plant then return G.material_name(plant,'лист бумаги',1),1 end
    elseif kind=='GEM' or kind=='SMALLGEM' then
        s=G.d.gear_solid[s] or s
        local cut,gem=s:match('^(.+ огранки) (.+)$')
        if not cut then cut,gem=s:match('^(огранки «.-») (.+)$') end
        if cut then return gem..' '..cut,G.gem_gender(gem) end
        local shape,stone=s:match('^(.-) (.+) кабошон$')
        if shape and stone then return shape..' кабошон из '..G.item_genitive(stone),1 end
        return s,G.gem_gender(s)
    elseif kind=='PANTS' then
        local mat=s:match('^(.+) кольчужный гамаши$')
        if mat then return G.material_name(mat,'кольчужные гамаши',4),4 end
    end
    local glass,body=s:match('^(%a+ glass) (.+)$')
    if glass then
        local plain,g=G.item_name(body)
        if plain then return G.supply_material(glass,plain,g,'',''),g end
    end
    local wood=s:match('^(.+) cups?$')
    if wood then return G.material_name(wood,'чашка',2),2 end
end
local function counted_pairs(s,resolve,subject,depth)
    local count,tail=G.gear_count(s)
    local unit,body=(tail or s:gsub('^a ','')):match('^(pairs?) of (.+)$')
    if not body then return end
    local base,left,right,stack=G.gear_marks(body)
    local form,g
    if G.gear_phrase then
        form,g=G.gear_phrase(base,2,subject,true,depth+1)
    else
        local name,gender=resolve(base)
        if name then form,g=G.gear_case(name,2),gender end
    end
    if not form or g~=4 then return end
    local word,gender='пара',2
    if count then
        word,gender=G.pair_unit(tonumber(count),1)
        word=count..' '..word
    elseif unit=='pairs' then word,gender='пары',4 end
    return word..' '..left..form..right..stack,gender
end
-- Each item inside a container has its own owner and case. A reference
-- to "it" later in the report still refers to the container.
local vessels={}
G.container_genitive={}
for _,name in ipairs(G.words('фляга бурдюк ведро бутылка чаша кружка кувшин кубок чашка рюкзак сумка мешок колчан сундук ящик коробка корзина бочка банка горшок сосуд бочонок амфора котёл чан футляр',' ')) do
    vessels[name]=true
    local many=G.item_plurals[name]
    if many then
        vessels[many]=true
        if G.gear_case(name,2)==many then G.container_genitive[many]=name end
    end
end
-- The same container can be the source in a «take out» report.
G.gear_containers=vessels
local function container_at(s,start)
    local a,b=s:find(' containing ',start,true)
    local c,d=s:find(' filled with ',start,true)
    local e,f=s:find(' with ',start,true)
    if e and (not a or e<a) and (not c or e<c) then return e,f,false end
    if c and (not a or c<a) then return c,d,true end
    return a,b,false
end
-- Keep contents with the last container, even when both levels are
-- lists. A fluid takes just one slot ("a flask of water and a pick").
local function list_head(s)
    local start=1
    while true do
        local a,b=container_at(s,start)
        if not a then return s end
        local fluid=false
        for _,join in ipairs({', ',' and ',' or ',' и ',' или ',' as well as ',' plus ',' nor ',' and/or '}) do
            local pos=s:find(join,b+1,true)
            if pos and water_label(s:sub(b+1,pos-1)) then fluid=true break end
        end
        if not fluid then return s:sub(1,a-1),s:sub(a) end
        start=b+1
    end
end
function G.item_series(s,resolve)
    -- A translated coin label contains a comma before the year. A mint
    -- name can also contain «и». Neither starts another item in the list.
    if s:find(' монет[аы]? %(') and not s:find('\7',1,true) then
        local issues,original={},resolve
        s=s:gsub('( монет[аы]? )(%([^()]+, %d+%))',function(unit,issue)
            issues[#issues+1]=issue
            return unit..'\7'..#issues..'\7'
        end)
        if #issues>0 then
            resolve=function(part)
                return original((part:gsub('\7(%d+)\7',function(k) return issues[tonumber(k)] end)))
            end
        end
    end
    -- In a list the comma before a sex glyph belongs to the catch.
    -- Restore both bytes before handing each complete item to its parser.
    if s:find(', [\11\12]') and not s:find('[\5\6]') then
        local original=resolve
        s=s:gsub(', \11','\5'):gsub(', \12','\6')
        resolve=function(part)
            return original((part:gsub('\5',', \11'):gsub('\6',', \12')))
        end
    end
    local head,tail=list_head(s)
    if not tail and not s:find('[xX]') then return G.gear_series(s,resolve) end
    -- Join references so that Latin wear marks survive the generic
    -- parser. Only insert a label once its full text has been checked.
    local labels={}
    local list,g=G.gear_series(head,function(part)
        labels[#labels+1]=part
        return tostring(#labels)
    end)
    if not list then return end
    if tail then labels[#labels]=labels[#labels]..tail end
    for i,part in ipairs(labels) do
        local label=resolve(part)
        if not label or G.gear_latin(label) then return end
        labels[i]=label
    end
    return list:gsub('%d+',function(n) return labels[tonumber(n)] end),g
end
local function contents(s,resolve,subject,depth,grade,c)
    local a,b=container_at(s,1)
    if not a then a,b=s:find(' of ',1,true) end
    if not a then return end
    local box,items=s:sub(1,a-1),s:sub(b+1)
    local name,g,canonical=G.counted_gear(box,c or 1)
    local titled
    if not name then
        name,g,canonical=G.titled_item(box,c or 1)
        titled=name~=nil
    end
    if not name and resolve then name,g=resolve(box) end
    if not name or not g then return end
    local plain=(canonical or name):gsub(' [^ ]+ работы$',''):gsub(' [^ ]+ качества$','')
    local base=G.gear_marks(plain)
    local head=base:match('^(.-) из ') or base
    head=head:match('^(.-) для ') or head
    if not vessels[head:match('([^ ]+)$')] then return end
    if grade then name=name..grade end
    if depth>0 then
        -- Avoid attaching a genitive to the grade («... работы воды»)
        -- or making a liquid look like part of the work's title.
        local separate=titled or name:find(' работы',1,true) or name:find(' качества',1,true)
        local fluid=water_label(items,separate and 1 or 2)
        if fluid then
            if separate then return name..' ('..fluid..')',g end
            return name..' '..fluid,g
        end
    end
    local counted=depth>0 and G.counted_gear(items,1)
    if counted then return name..' ('..counted..')',g end
    local case,prep=5,'с'
    if items:find('^both ') and items:find(' and ',1,true) then
        items=items:sub(6)
    elseif items:find('^neither ') then
        -- A container with neither item has no negative verb. Use
        -- «без» and keep any quoted titles out of the split.
        local masked,restore=G.protect_titles(items,true)
        local first,last=masked:match('^neither (.+) nor (.+)$')
        if not first then return end
        items=first..' and '..last
        if restore then items=restore(items) end
        case,prep=2,'без'
    end
    local inside=G.gear_phrase(items,case,subject,true,depth+1,prep)
    if not inside then return end
    return name..' '..inside,g
end
-- A quantified vessel changes as a whole in an oblique case. Once it
-- has become "2 фляги" the noun alone cannot recover the instrumental.
function G.container_form(s,c,subject,depth)
    if (depth or 0)>=5 then return end
    return contents(s,nil,subject,depth or 0,nil,c)
end
-- The shopping list and the action text can supply the finished Russian
-- label without its item type. Recover agreement from the exact head.
local native_head={['яйца']=4,['брёвна']=4,['рубцы']=4,['яд']=1,['инструмент']=1}
local native_products={['поташ']=1,['щёлок']=1,['уголь']=1,['краситель']=1,['мука']=2,
    ['настойка']=2,['пойло']=3,['пиво']=3,['вино']=3,['стекло']=3,['хрусталь']=1,
    ['опал']=1,['кварц']=1,['янтарь']=1,['нефрит']=1,['алмаз']=1,['талькохлорит']=1,['гранат']=1,
    ['нейзильбер']=1,['перламутр']=1,['кокс']=1,['пар']=1,['пепел']=1,['зола']=2,
    ['огонь']=1,['дым']=1,['пыль']=2,['рвотная масса']=2}
local function native_gender(s)
    local g=G.item_material_gender(s)
    if g then return g end
    local head=s:match('^(.-) из ') or s
    if s:find(' для «',1,true) and G.music_part then
        local part=G.music_part(head:match('^(.-) для «') or head)
        if part then return part.g end
    end
    if s:find('^поджелудочные железы ') then return 4 end
    local first=s:match('^([^ ]+) ')
    if native_head[first] then return native_head[first] end
    local last=head:match(' ([^ ]+)$')
    return native_products[head] or (G.cases[head] and native_products[last])
end
local stock_forms={bars='слитках',blocks='блоках',['слитках']='слитках',['блоках']='блоках'}
local stock_materials={metal='металл',coal='уголь',coke='кокс',potash='поташ',lye='щёлок',
    ash='зола',ashes='зола',['wood ash']='древесная зола',['wood ashes']='древесная зола',pearlash='очищенный поташ',
    ['pressed potash']='прессованный поташ',['refined coal']='очищенный уголь',
    ['plant oil']='растительное масло',oil='масло',['raw adamantine']='необработанный адамантин',
    ['crystal glass']='хрусталь',['clear glass']='прозрачное стекло',['green glass']='зелёное стекло'}
local function standalone_material(s)
    local glass=s:match('^raw (.+ glass)$')
    if glass and stock_materials[glass] and G.gem_name then return G.gem_name('rough '..glass) end
    local raw,units=s:match('^(.-) in ([^ ]+)$')
    if not raw then raw,units=s:match('^(.-) в ([^ ]+)$') end
    if units and not stock_forms[units] then return end
    local key=raw or s
    local name=G.d.gear_solid[key] or stock_materials[key] or G.terms.material[key]
    if not name and raw and G.item_material_gender(raw) then name=raw end
    if name then
        local g=native_gender(name) or G.gender[name] or G.gear_gender[name]
        if not g then
            local modifier=G.modifier[name:match('^[^ ]+')]
            if modifier then g=({m=1,f=2,n=3,p=4})[modifier[1]] end
        end
        if g then return name..(units and ' в '..stock_forms[units] or ''),g end
    end
end
local function label(s,decorated,kind,def,token,adjective,depth,subject)
    if not s or s=='' then return end
    local before,after='',''
    if decorated and decorated~=s then
        local pos=decorated:find(s,1,true)
        if not pos then return end
        before=decorated:sub(1,pos-1)
        after=decorated:sub(pos+#s)
    end
    local base,left,right,stack=G.gear_marks(s)
    s=base
    before=before..left
    if stack=='' then
        local counted,g=G.counted_gear(s,1)
        if counted then return before..counted..right..after,g end
    end
    if s:find('snow',1,true) or s:find('Snow',1,true) or s:find('снег',1,true)
        or s:find('Снег',1,true) or s:find('заснеж',1,true) or s:find('Заснеж',1,true)
        or s:find(' of ',1,true) or s:find('^пачка ') or s:find(' containing ',1,true) or s:find(' with ',1,true)
        or s:find('%)$') or s=='ice chunk' or s=='some ice' or s=='Ice' or s=='Лёд' then
        depth=depth or 0
        local function resolve(inner)
            return label(inner,nil,nil,nil,nil,nil,depth+1,subject)
        end
        local title,g
        local count,raw=G.stack_parts(s)
        if count then
            title,g=G.stack_item(raw,count)
            if title then title=title..' ['..count..']' end
        end
        if not title and depth<5 and s:find('pairs? of ') then title,g=counted_pairs(s,resolve,subject,depth) end
        if not title and depth<5 and G.gear_phrase then title,g=contents(s,resolve,subject,depth) end
        if not title then title,g=G.winter_gear(s,resolve,depth) end
        if title then return before..title..right..stack..after,g end
    end
    local crop=G.harvest_title and G.harvest_title(s..stack,kind,false)
    if crop then
        if right~='' and stack~='' and crop:sub(-#stack)==stack then
            return before..crop:sub(1,-#stack-1)..right..stack..after
        end
        return before..crop..right..after
    end
    if G.gem_name then
        local gem,gender=G.gem_name(s,kind)
        if gem then return before..gem..right..stack..after,gender end
    end
    local dir=s:match('^(large, serrated) ') or s:match('^([^ ]+) ')
    local size=G.gear_style[dir]
    -- «short sword» is itself a subtype. A species may also begin with
    -- "large". Do not consume the first word of either full name.
    if size and (not adjective or adjective=='') and (G.item_name(s) or product(s)) then size=nil end
    if (dir=='высокий' or dir=='tall') and s:find(' щит$') then size='высокий' end
    if size and kind=='GEM' then size='крупный' end
    if adjective and adjective~='' and s:sub(1,#adjective+1)==adjective..' ' then
        size=G.gear_style[adjective] or adjective
        s=s:sub(#adjective+2)
    elseif size then s=s:sub(#dir+2) end
    if token and G.palm_wood[token] then
        s=s:gsub('^пальмовый ',G.palm_wood[token]..' ')
    end
    local name,g
    if kind=='SKIN_TANNED' and (token=='CREATURE_MAT:ELK:LEATHER' or token=='CREATURE_MAT:MOOSE:LEATHER') then
        name,g='кожа лося',2
    elseif kind=='MEAT' then name,g=meat(s,stack~='')
    elseif def then
        name=G.instrument_name(s,def)
        if name then
            local part=G.music_part(def.name:match('^[^ ]+ (.+)$'))
            g=part and part.g or 1
        end
    end
    if not name then name,g=uncommon(s,kind,stack~='') end
    if kind=='COIN' and name and G.minted_label(name) then
        return before..name..right..stack..after,g
    end
    if not name then name,g=product(s,stack~='') end
    if not name then name,g=G.item_name(s) end
    if not name and not kind then name,g=G.item_component(s) end
    if not name and not kind then name,g=G.item_tissue(s) end
    if not name and s:find(' of ',1,true) then
        local object,material=s:match('^([a-z]+) of (.+)$')
        if object=='bar' or object=='bars' or object=='block' or object=='blocks'
            or ((object=='log' or object=='logs') and G.d.gear_wood[material]) then
            name,g=G.item_name(material..' '..object)
        end
    end
    -- In loose supplies «ash» is a residue. Wood, logs, branches and
    -- living trees have already been recognised by the item parser.
    if not name and not kind and stock_materials[s] then name,g=standalone_material(s) end
    if (not name or name:find('[a-zA-Z]')) and G.natural_item and s:find('[a-zA-Z]') then
        name,g=G.natural_item(s)
    end
    if not name and not kind then name,g=standalone_material(s) end
    if not name and kind=='POWDER_MISC' then name=G.d.item_dye[s] end
    if not name and not kind and not s:find('[a-zA-Z]') then
        g=native_gender(s)
        if g then name=s end
    end
    if not name and (depth or 0)<5 and s:find(' ',1,true) then
        local body,quality=G.gear_quality(s)
        if body~=s then
            name,g=label(body,nil,kind,def,token,adjective,(depth or 0)+1,subject)
            if name then name=name..quality end
        elseif dir=='rough' or dir=='coarse' then
            name,g=G.item_name(s:sub(#dir+2))
            if name then name=G.agree('грубый',g)..' '..name end
        end
    end
    if not name or name:find('[a-zA-Z]') then return end
    if token and G.supply_is_wapiti(token) then name=name:gsub(' лося$',' вапити') end
    if size then
        if not g then return end
        name=size:gsub('[^ ]+',function(w) return G.agree(w,g) end)..' '..name
    end
    return before..name..right..stack..after,g
end
local function owned(item,plain)
    local kind=df.item_type[item:getType()]
    local def,adjective
    if kind=='INSTRUMENT' or kind=='TOOL' then
        local defs=df.global.world.raws.itemdefs
        local all=kind=='INSTRUMENT' and defs.instruments or defs.tools
        local sub=item:getSubtype()
        if sub>=0 and sub<#all and all[sub].id:find('^ENT%d+ IN') then def=all[sub] end
    elseif G.styled_gear[kind] then
        local sub=item:getSubtype()
        if sub>=0 then
            local style=dfhack.items.getSubtypeDef(item:getType(),sub)
            adjective=style and style.adjective
        end
    end
    local raw=dfhack.items.getDescription(item,0)
    local token
    if raw:find('пальмовый ',1,true) or raw:find('лось ',1,true) or raw:find(' лося',1,true) then
        local info=dfhack.matinfo.decode(item:getMaterial(),item:getMaterialIndex())
        token=info and info:getToken()
    end
    return (label(raw,plain and raw or dfhack.items.getDescription(item,0,true),kind,def,token,adjective))
end
G.owned_supply=owned
G.supply_parts=function(s,subject,depth)
    local raw=s:gsub(' %[%d+%]$','')
    local kind
    if raw:find(' монет[аы]s?$') or raw:find(' монет[аы] %([^()]+, %d+%)$')
        or raw:find(' %d+ [^ ]+ coins?$') then kind='COIN'
    elseif raw:find(' eggs?$') or raw:find(' яйцо$') then kind='EGG'
    elseif raw:find('лист бумаги$') then kind='SHEET'
    elseif raw:find('огранки',1,true) or raw:find(' кабошон$') then
        kind=raw:find('^large ') and 'GEM' or 'SMALLGEM'
    elseif water(raw) then kind='LIQUID_MISC'
    elseif raw:find('^приготовленный ') or raw:find('^рубленый ') or raw:find(' поджелудочн')
        or raw:find('^prepared ') or raw:find('^minced ')
        or (cuts[raw:match(' ([^ ]+)$')] and not raw:find("cat's eyes?$"))
        or raw:find(' мясо$') then kind='MEAT' end
    return label(s,nil,kind,nil,nil,nil,depth,subject)
end
function G.supply_text(s)
    local list=G.item_series(s,function(part)
        return G.supply_parts((part:gsub('^an? ',''):gsub('^the ','')))
    end)
    if list then return list end
    return (G.supply_parts(s))
end
local function portions(n)
    return (n%100>=11 and n%100<=14) and 'порций' or n%10==1 and 'порция'
        or n%10>=2 and n%10<=4 and 'порции' or 'порций'
end
G.describe_supply=function(s,grade)
    grade=grade or ''
    -- The quality belongs to the head, before «с ...» introduces
    -- contents that may carry their own independent grade.
    if grade~='' and G.gear_phrase then
        local container,g=contents(s,G.supply_parts,nil,0,grade)
        if container then return 'Это '..container,g end
    end
    local count,what=G.stack_parts(s)
    what=what or s
    if count and G.gem_stack and G.counted_natural then
        local gems=G.gem_stack(what,count)
        if gems then return 'Здесь '..gems..grade end
    end
    local kind
    if water(what) then kind='LIQUID_MISC'
    elseif what:find(' eggs?$') or what:find(' яйцо$') then kind='EGG'
    elseif what:find('лист бумаги$') then kind='SHEET'
    elseif what:find('огранки',1,true) or what:find(' кабошон$') then kind=what:find('^large ') and 'GEM' or 'SMALLGEM'
    elseif what:find(' монет[аы]s?$') or what:find(' %d+ [^ ]+ coins?$') then kind='COIN'
    elseif what:find('^приготовленный ') or what:find('^рубленый ') or what:find(' мясо$')
        or what:find(' поджелудочн') or (count and meat(what)) then kind='MEAT' end
    if count and not kind then
        local natural=G.counted_natural and G.counted_natural(what,count)
        if natural then return 'Здесь '..natural..grade end
        -- DF puts the sex glyph after a comma even on a stack. These
        -- bytes are not whitespace or a line break in the game font.
        local fish=marked_fish(what,true)
        if fish then return G.cap(fish)..grade..'. Здесь '..count..' '..portions(tonumber(count)) end
        if G.cases[what] and what:find(' эль$') then
            return 'Здесь '..count..' '..portions(tonumber(count))..' '..G.gen(what)..grade
        end
    end
    local suffix=count and ' ['..count..']' or ''
    local normalized=count and not kind and G.stack_item(what,count)
    local title,g
    if normalized then title=normalized..suffix
    elseif kind then title,g=label(what..suffix,nil,kind) end
    if not title then title,g=G.supply_parts(what..suffix) end
    if not title then return end
    if not count then return 'Это '..title..grade,g end
    title=title:sub(1,#title-#suffix)
    local n=tonumber(count)
    if kind=='LIQUID_MISC' or kind=='MEAT' then
        local unit=portions(n)
        if kind=='LIQUID_MISC' then return 'Здесь '..count..' '..unit..' '..G.gear_case(title,2)..grade,g end
        return G.cap(title)..grade..'. Здесь '..count..' '..unit
    end
    -- The item sentence renderer retains the original full stop.
    local body,left,right,number=G.gear_marks(title)
    return left..G.cap(body)..right..number..grade..'. В стопке '..count..' шт'
end
local function fit(s,max)
    if #s<=max then return s end
    local pos,best
    for i=math.max(1,#s-max),math.min(#s,max+1) do
        if s:sub(i,i)==' ' then
            local score=math.abs(i-#s*0.57)
            if s:sub(i,i+3)==' из ' or s:sub(i,i+4)==' для ' then score=score-10 end
            if s:sub(i-2,i-1)=='из' or s:sub(i-3,i-1)=='для' then score=score+20 end
            if not best or score<best then pos,best=i,score end
        end
    end
    if pos then return s:sub(1,pos-1),s:sub(pos+1) end
    if #s<=2*max-1 then return s:sub(1,max-1)..'-',s:sub(max) end
    local lines=G.wrap(s,max)
    return lines[1],lines[2]:sub(1,max-3):gsub(' +$','')..'...'
end
G.fit_pack_name=fit
local function row(x,y,price,last,word,text,paint)
    if not word then return end
    local size=price-x
    if size<18 or not text(price,y,6):find('^%d') then return end
    local old=text(x,y,size):gsub(' +$','')
    if old=='' or old==word and #word<size then return end
    local line,extra=fit(word,size-1)
    if extra then
        local up=y==last
        local second=up and y-1 or y+1
        local more=up and line or extra
        if text(x,second,#more):find('[^ \t\r\n]') then return end
        local pen=dfhack.screen.readTile(x,y,false)
        if not pen then return end
        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,second,more,false)
        if up then line=extra end
    end
    paint(x,y,old,line)
end
-- The executable sometimes gives the gloss of a generated dwarf surname
-- the other suffix on the next frame. Leave the first (native) line, custom
-- names, nicknames and all character data alone.
local function translated_surname(n,sex,old,limit)
    if not n.has_name or n.type~=0 or n.nickname~='' or n.first_name=='' then return end
    if sex~=0 and sex~=1 then return end
    local first,stem=old:match('^"([^ "]+) ([^ "]+[ое]в)а?"$')
    if not stem or G.lower(first)~=G.lower(n.first_name) then return end
    if G.lower(stem):find('[^абвгдеёжзийклмнопрстуфхцчшщъыьэюя]') then return end
    local label='"'..first..' '..stem..(sex==0 and 'а' or '')..'"'
    if old~=label and #label<=limit then return label end
end
local function surname(a,w,h,text,paint)
    if not a or w<132 or h<43 or a.race<0 or a.caste<0 or a.entering_name then return end
    if text(2,10,3)~='Имя' or text(10,11,1)~='"' then return end
    if df.global.game.main_interface.name_creator.open then return end
    local race=df.global.world.raws.creatures.all[a.race]
    if not race or race.creature_id~='DWARF' or a.caste>=#race.caste then return end
    local old=text(10,11,42):gsub(' +$','')
    local label=translated_surname(a.name,race.caste[a.caste].sex,old,42)
    if not label then return end
    local native=G.trim(text(10,10,42))
    if G.lower(native)~=G.lower(dfhack.translation.translateName(a.name,false)) then return end
    paint(10,11,old,label)
end
-- The active sheet id can change before the old header disappears. The
-- original name above the gloss must still belong to the selected unit.
local function unit_gloss(v,w,h,text,paint)
    if w<113 or h<24 or not v.open or v.unit_overview_customizing or v.unit_overview_entering_nickname
        or v.unit_overview_entering_profession_nickname or df.global.game.main_interface.name_creator.open then return end
    local count=#v.viewing_unid
    local x=w-84
    if count==0 or v.viewing_unid[count-1]~=v.active_id or text(x,7,1)~='"' then return end
    local u=df.unit.find(v.active_id)
    if not u or u.race<0 then return end
    local race=df.global.world.raws.creatures.all[u.race]
    if not race or race.creature_id~='DWARF' then return end
    local old=text(x,7,53):gsub(' +$','')
    local label=translated_surname(u.name,u.sex,old,53)
    if not label then return end
    local title=G.trim(text(x,6,53))
    local native=title:match('^(.-), ') or title
    if G.lower(native)~=G.lower(dfhack.translation.translateName(u.name,false)) then return end
    paint(x,7,old,label)
end
local function draw(scr,w,h,text,paint)
    if not scr or not df.viewscreen_setupadventurest:is_instance(scr) then return end
    local index=scr.active_sheet_index
    if index<0 or index>=#scr.csheet then return end
    local a=scr.csheet[index]
    surname(a,w,h,text,paint)
    if not a or a.sub_mode~=10 or w<138 or h<44 or text(2,16,13)~='Ваши предметы' then return end
    local y=18-a.scroll_position_item
    local last=17+3*math.floor((h-25)/3)
    local cost=math.floor(w/2)-42
    for k=0,#a.s_item-1 do
        if y>last then break end
        local list=a.s_item[k]
        local n=#list
        if n>0 then
            if y>=17 and y+1<=h-8 then G.draw_supply_group(0,y,text,paint,true) end
            y=y+2
            if a.item_expander_on[k] then
                local first=math.max(0,math.ceil((17-y)/3))
                for i=first,n-1 do
                    local pos=y+1+i*3
                    if pos>last then break end
                    row(7,pos,cost,last,owned(list[i]),text,paint)
                end
                y=y+n*3
            end
        end
    end
    if G.trim(text(math.floor(w/2)-10,16,19))=='Доступные предметы' then
        G.draw_supplies(a,w,h,text,paint,row)
    end
end
return {pack_label=function(...) return (label(...)) end,pack_draw=draw,pack_fit=fit,unit_gloss=unit_gloss}
end
