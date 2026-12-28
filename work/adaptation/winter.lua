-- Coordinate only complete, recognised noun phrases. The names of people,
-- works of art and modded objects can contain the very same conjunctions.
return function(G)
local joins={['and']=' и ',['и']=' и ',['or']=' или ',['или']=' или ',
    ['nor']=', ни ',['as well as']=', а также ',['а также']=', а также ',
    ['and/or']=' или ',['plus']=' и '}
local starts={both='и ',either='либо ',neither='ни '}
local finishes={both=', и ',either=', либо ',neither=', ни '}
function G.gear_series(s,resolve)
    -- In a fish stack a comma introduces a sex glyph, not a second item.
    if not s or #s>640 or not s:find(' ',1,true) or s:find('["\1\2\11\12]') then return end
    local first=s:match('^([a-z]+) ')
    local lead=starts[first]
    if lead then s=s:sub(#first+2) end
    -- Preserve the comma inside a trap component's subtype.
    local str=s:gsub('large, serrated','large\2serrated')
    local found=false
    for key in pairs(joins) do
        if str:find(' '..key..' ',1,true) then
            str=str:gsub(',? '..key..' ',' \1'..key..'\1 ')
        end
    end
    if not str:find('\1',1,true) and not str:find(', ',1,true) then return end
    str=str:gsub(', ',' \1,\1 ')
    local out,n={},0
    local function add(part)
        part=G.trim(part:gsub('\2',', '))
        if part=='' or n>=24 then return end
        local label=resolve(part)
        if not label or label:find('[A-Za-z]') then return end
        n=n+1
        out[#out+1]=label
        return true
    end
    local pos=1
    for word,key,nextpos in str:gmatch('([^\1]*)\1([^\1]+)\1()') do
        local join=key==',' and ', ' or joins[key]
        if not join or not add(word) then return end
        if key~=',' then
            found=true
            if lead then
                if key~=({both='and',either='or',neither='nor'})[first] then return end
                join=finishes[first]
            end
        end
        out[#out+1]=join
        pos=nextpos
    end
    if lead and not found or n==0 or not add(str:sub(pos)) then return end
    return (lead or '')..table.concat(out),4
end

local snow={snow={'снег',1},['снег']={'снег',1},['some snow']={'снег',1},
    ice={'лёд',1},['лёд']={'лёд',1},['лед']={'лёд',1},['some ice']={'лёд',1},
    snowball={'снежок',1},snowballs={'снежки',4},['snow ball']={'снежок',1},
    snowman={'снеговик',1},snowmen={'снеговики',4},snowdrift={'сугроб',1},
    ['snow layer']={'слой снега',1},['snow слой']={'слой снега',1},
    ['снег слой']={'слой снега',1},['слой снег']={'слой снега',1},
    ['ice chunk']={'кусок льда',1},['snow pile']={'куча снега',2},
    ['тонкий слой снег']={'тонкий слой снега',1},['куча снег']={'куча снега',2},
    ['кучка снег']={'кучка снега',2},['fresh snow']={'свежий снег',1},
    ['deep snow']={'глубокий снег',1},['piles of snow']={'кучи снега',4},
    ['pieces of ice']={'куски льда',4}}
G.ground_destination={['from the ground']='с земли',['off the ground']='с земли',
    ['on the ground']='на землю',['onto the ground']='на землю',
    ['in the snow']='в снег',['into the snow']='в снег',['on the snow']='на снег',
    ['onto the snow']='на снег',['off the snow']='со снега',['off the ice']='со льда',
    ['on the ice']='на лёд',['onto the ice']='на лёд',['into the snowdrift']='в сугроб'}
G.ground_location={['in the snow']='в снегу',['on the snow']='на снегу',
    ['on the ground']='на земле',['on the ice']='на льду'}
local measures={handful={'горсть',2},pile={'куча',2},['small pile']={'кучка',2},
    ['large pile']={'большая куча',2},lump={'комок',1},piece={'кусок',1},
    chunk={'кусок',1},ball={'ком',1},dusting={'тонкий слой',1},coating={'слой',1},
    covering={'слой',1},layer={'слой',1},['thin layer']={'тонкий слой',1},
    ['thick layer']={'толстый слой',1}}
local snow_prefix={['заснеженный']=true,['заснеженная']=true,['заснеженное']=true,['заснеженные']=true}
function G.without_snow(label)
    if not label then return end
    local first,rest=label:match('^([^ ]+) (.+)$')
    return snow_prefix[first] and rest or label
end
local ground={['снег']=true,['лёд']=true,['свежий снег']=true,['глубокий снег']=true,
    ['сугроб']=true,['слой снега']=true,['куча снега']=true,['кучи снега']=true}
for name in pairs(ground) do
    if not snow[name] then snow[name]={name,name=='куча снега' and 2 or name=='кучи снега' and 4 or 1} end
end
function G.winter_tile(s,terrain_only)
    local key=G.lower(s):gsub('^an? ',''):gsub('^the ','')
    local entry=snow[key]
    if entry and (not terrain_only or ground[entry[1]]) then return entry[1],entry[2] end
    local amount,sub=key:match('^(.-) of (.+)$')
    local form=measures[amount]
    if form and snow[sub] and (not terrain_only or amount:find('pile$') or amount:find('layer$')) then
        local material=snow[sub][1]
        if material=='лёд' and amount=='lump' then return 'кусок льда',1 end
        if material=='снег' or material=='лёд' or material:find(' снег$') then
            return form[1]..' '..G.inflect(material,2),form[2]
        end
    end
    local base=key:match('^snow%-covered (.+)$') or key:match('^snow covered (.+)$')
        or key:match('^под снегом — (.+)$') or G.without_snow(key)
    if base==key then return end
    if base then
        local tile=G.d.snow_tile[base]
        if tile then
            local mod=G.modifier[tile:match('^[^ ]+')]
            return tile,mod and ({m=1,f=2,n=3,p=4})[mod[1]]
        end
        if G.field_plant then
            local plant,gender=G.field_plant(base,true)
            if plant then return G.agree('заснеженный',gender)..' '..plant,gender end
        end
        if G.field_surface then
            local cell,gender=G.field_surface(base)
            if cell then return G.agree('заснеженный',gender)..' '..cell,gender end
        end
        return nil,nil,base
    end
end

local slots={['right hand']='в правой руке',['left hand']='в левой руке',
    ['both hands']='в обеих руках',['right foot']='на правой ноге',['left foot']='на левой ноге',
    ['upper body']='на туловище',['lower body']='на поясе',head='на голове',
    worn='надето',held='в руке',wielded='в руке',back='за спиной'}
local vessels={['фляга']=true,['бурдюк']=true,['ведро']=true,['бутылка']=true,
    ['чаша']=true,['кружка']=true,['кувшин']=true,['кубок']=true,['чашка']=true,
    ['рюкзак']=true,['сумка']=true,['мешок']=true,['колчан']=true,['сундук']=true,
    ['коробка']=true,['корзина']=true,['бочка']=true,['банка']=true}
local sets={pair={'пара',2},pairs={'пары',4},bundle={'связка',2}}
local function instrumental(name)
    return (name:find('^сн') or name:find('^льд') or name:find('^ст') or name:find('^щ')) and ' со '..name or ' с '..name
end
-- Called after stripping counts, before splitting material and subtype.
-- Every nested name is shorter and comes from a known wrapper.
function G.winter_gear(s,resolve,depth)
    if depth>5 or #s>512 then return end
    local title,g,base=G.winter_tile(s)
    if title then return title,g end
    if base then
        local inner,gender=resolve(base)
        if inner and gender then return G.agree('заснеженный',gender)..' '..inner,gender end
        return
    end
    if not s:find(' ',1,true) then return end
    local raw=s:gsub('^[Aa]n? ',''):gsub('^[Tt]he ','')
    local body,slot=raw:match('^(.+) %(([^()]+)%)$')
    if slots[slot] then
        local inner,gender=resolve(body)
        if inner then return inner..' ('..slots[slot]..')',gender end
    end
    local n,stack=raw:match('^stack of (%d+) (.+)$')
    if n then
        local name,gender=resolve(stack)
        if name then return name..' ['..n..']',gender end
    end
    local box,content=raw:match('^(.-) containing (.+)$')
    if not box then box,content=raw:match('^(.-) filled with (.+)$') end
    if not box then box,content=raw:match('^(.-) of (.+)$') end
    local set=sets[box]
    if set and not G.item_name(raw) then
        local name,gender=resolve(content)
        if name and gender==4 then
            local gen=G.inflect(name,2):gsub('носок$','носков'):gsub('носок из ','носков из ')
            if gen~=name then return set[1]..' '..gen,set[2] end
        end
    elseif box and not content:find(' containing ',1,true) then
        local name,gender=resolve(box)
        local vessel=name and (name:match('^(.-) из ') or name):match('([^ ]+)$')
        if vessels[vessel] then
            local function inside(v)
                local label=resolve((v:gsub('^an? ',''):gsub('^the ','')))
                if label then return G.inflect(label,5) end
            end
            local detail=G.gear_series(content,inside) or inside(content)
            if detail then return name..instrumental(detail),gender end
        end
    end
    local item,handle=raw:match('^(.+) with an? (.+) handle$')
    if item then
        local name,gender=resolve(item)
        local h=G.item_name(handle..' handle')
        if name and h then return name..instrumental(G.inflect(h,5)),gender end
    end
end
end
