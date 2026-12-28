-- The executable assembles raw words (including their original order)
-- separately from a cut item's group name and quality decorations.
return function(G)
local stones={}
local function register(one,many,g)
    local pair={one=one,many=many,g=g}
    stones[one],stones[many]=pair,pair
end
for one,many in pairs(G.d.gem_pair or {}) do
    local g=G.d.natural_f[one] and 2 or G.d.natural_n[one] and 3 or 1
    register(one,many,g)
end
register('кварц','кварцы',1)
register('самоцвет','самоцветы',1)
local glass={['зелёное стекло']='зелёного стекла',['прозрачное стекло']='прозрачного стекла',
    ['хрусталь']='хрусталя',['стекло']='стекла'}
local prefixes={}
for en,word in pairs({rough='неогранённый',cut='огранённый',large='крупный'}) do
    prefixes[en]=en
    for g=1,4 do prefixes[G.agree(word,g)]=en end
end
for g=1,4 do
    prefixes[G.agree('грубый',g)]='rough'
    prefixes[G.agree('необработанный',g)]='rough'
    prefixes[G.agree('большой',g)]='large'
    prefixes[G.agree('гранёный',g)]='cut'
end
local function split(s)
    local head,tail=s:match('^([^ ]+) (.+)$')
    if prefixes[head] then return prefixes[head],tail end
    return nil,s
end
local function adjective(mode,name)
    if mode=='large' then return 'крупный' end
    if mode=='rough' then
        if glass[name] or name=='самоцвет' then return 'необработанный' end
        return 'неогранённый'
    end
    return name=='стекло' and 'гранёный' or 'огранённый'
end
local function glass_gender(name) return name=='хрусталь' and 1 or 3 end

local function slot(amount)
    local n=tonumber(amount:sub(-2))
    if n>=11 and n<=14 then return 3 end
    n=n%10
    return n==1 and 1 or n>=2 and n<=4 and 2 or 3
end
local function unit(amount,one,few,many)
    return amount..' '..({one,few,many})[slot(amount)]
end

-- Use only whole, known materials. In particular "rough" can still mean
-- the texture of a wall and "cut gems" can still be a workshop action.
function G.gem_request(s,terms,amount)
    local mode,rest=split(s)
    local name=terms[rest] or rest
    if not mode and name~='кварц' and name~='кварцы' then return end
    local pair=stones[name]
    if not pair then
        local material=rest:match('^(.+) gems?$') or rest:match('^(.+) самоцветы?$')
        if material then
            material=terms[material] or material
            if glass[material] then
                local noun=rest:match('s$') or rest:match('ы$')
                local label=(noun and 'самоцветы' or 'самоцвет')
                local result,g=G.gem_request(mode..' '..label,terms,amount)
                return result..' из '..glass[material],g
            end
        end
        if not glass[name] or mode=='large' then return end
        local g=glass_gender(name)
        local text=G.agree(adjective(mode,name),g)..' '..name
        if amount and mode=='rough' then
            local stock=unit(amount,'заготовка','заготовки','заготовок')
            return stock..' из '..glass[name],slot(amount)==1 and 2 or 3
        end
        if amount then text=text..' ('..amount..' ед.)' end
        return text,g
    end
    local g=name==pair.many and 4 or pair.g
    local agr=g
    if amount then
        local n=slot(amount)
        local counted=G.counted_natural(pair.one,amount)
        if counted then
            name=counted:sub(#amount+2)
        else
            -- Generic «кварц» and «самоцвет» are regular, masculine nouns.
            name=n==1 and pair.one or G.inflect(n==2 and pair.one or pair.many,2)
        end
        local unitName=pair.many:match('^образцы ') or pair.many:match('^кристаллы ')
        local single=unitName and 1 or pair.g
        g=n==1 and single or 3
        agr=n==1 and single or n==2 and single==2 and 4 or 5
    end
    if mode then
        local word=adjective(mode,pair.one)
        local adj=agr==5 and word:sub(1,-3)..'ых' or G.agree(word,agr)
        name=adj..' '..name
    end
    return (amount and amount..' ' or '')..name,g
end

local cuts,cabs={},{}
for en,ru in pairs(G.d.gem_shape or {}) do
    if en:find(' cut$') then cuts[ru]=true else cabs[ru]=true end
end
local function shape_of(s)
    local cut,base=s:match('^(огранки «.-») (.+)$')
    if not cut then cut,base=s:match('^(.- огранки) (.+)$') end
    if cut and cuts[cut] then return cut,base end
    local english,stone=s:match('^(.- cut) (.+)$')
    if english and G.d.gem_shape[english] then return G.d.gem_shape[english],stone end
    return nil,s
end
local gem_terms={gem='самоцвет',gems='самоцветы',['green glass']='зелёное стекло',
    ['clear glass']='прозрачное стекло',['crystal glass']='хрусталь'}
local function material(s)
    if not s:find('[a-zA-Z]') then return s end
    return gem_terms[s] or G.d.gear_solid[s] or G.terms.material[s] or (G.natural_item and G.natural_item(s)) or s
end
local function choose(cap,...)
    for i=1,select('#',...) do
        local s=select(i,...)
        if s and (not cap or #s<=cap) then return s end
    end
end
-- Names for native item cards, owned goods and stocks. A cut's plural
-- uses the IS_GEM plural, while a cabochon is made of the singular stone.
function G.gem_name(s,kind,cap)
    if kind and kind~='ROUGH' and kind~='SMALLGEM' and kind~='GEM' then return end
    local mode,rest=split(s)
    if mode=='large' then rest=rest:gsub('^cut ','') end
    local cut,base=shape_of(rest)
    local large=mode=='large'
    local cab,source,noun=base:match('^([^ ]+) (.+) (кабошоны?)$')
    if not cab then
        cab,source,noun=base:match('^([^ ]+) (.+) (cabochons?)$')
        if cab then
            cab=G.d.gem_shape[cab]
            source=material(source)
            noun=noun=='cabochon' and 'кабошон' or 'кабошоны'
        end
    end
    if cab and cabs[cab] then
        local rock=stones[source]
        if not rock and not glass[source] then return end
        local tail=' из '..(glass[source] or G.inflect(rock.one,2))
        local g=noun=='кабошон' and 1 or 4
        local style=G.agree(cab,g)
        local size=large and G.agree('крупный',g)..' ' or ''
        local body=noun..tail
        local full=style..' '..body
        local compact=style..' '..G.material_name(source,noun,g)
        local label=choose(cap,size..full,not glass[source] and size..compact,full,body,style..' '..noun)
        return label,g
    end
    if cut then
        local prefix,name=split(base)
        if prefix=='cut' and glass[name] then base=name end
    end
    if not mode and not cut and not kind then return end
    base=material(base)
    local plural=base:match('^(.+) gems$') or base:match('^(.+) самоцветы$')
    local material=plural or base:match('^(.+) gem$') or base:match('^(.+) самоцвет$')
    local stone=stones[base]
    local g,shortGlass
    if material and glass[material] then
        local noun=plural and 'самоцветы' or 'самоцвет'
        base=noun..' из '..glass[material]
        shortGlass=noun..', '..material
        g=plural and 4 or 1
    elseif glass[base] then
        g=glass_gender(base)
    elseif stone then
        g=base==stone.many and 4 or stone.g
        -- A loose cut gem with no recorded shape is just its plural name.
        if not cut and not mode and kind=='SMALLGEM' and g==4 and G.d.gem_pair[stone.one] then
            mode='cut'
        end
    else return end
    local word=mode and adjective(mode,stone and stone.one or base)
    local size=word and G.agree(word,g)..' ' or ''
    local text=size..base
    if cut then
        local short=cut:match('^огранки («.-»)$')
        return choose(cap,text..' '..cut,short and text..' '..short,base..' '..cut,
            short and base..' '..short,text,base,shortGlass),g
    end
    if mode=='rough' and stone then
        return choose(cap,text,base..' без огранки',base),g
    end
    return choose(cap,text,base,shortGlass),g
end

function G.gem_stack(s,amount)
    local mode,rest=split(s)
    if mode then return (G.gem_request(s,{},amount)) end
    local loose=stones[s]
    if loose and s==loose.many and G.d.gem_pair[loose.one] then
        return (G.gem_request('cut '..s,{},amount))
    end
    local shape,base=shape_of(rest)
    if shape then
        local name=G.counted_natural(base,amount)
        if name and stones[base] then return name..' '..shape end
        local prefix,material=split(base)
        if prefix=='cut' and glass[material] then
            local label=unit(amount,'самоцвет','самоцвета','самоцветов')
            return label..' из '..glass[material]..' '..shape
        end
    end
    local cab,source=base:match('^([^ ]+) (.+) кабошоны?$')
    if cab and cabs[cab] and (glass[source] or stones[source]) then
        local tail=glass[source] or G.inflect(stones[source].one,2)
        local word=cab:sub(1,-3)..'ых'
        return unit(amount,cab..' кабошон',word..' кабошона',word..' кабошонов')..' из '..tail
    end
end

local kinds={ROUGH=true,SMALLGEM=true,GEM=true}
local function same(shown,value)
    if shown==value then return true end
    return #shown>=12 and shown:sub(-3)=='...' and value:sub(1,#shown-3)==shown:sub(1,-4)
end
local function gem_row(item,x,y,cap,text,paint)
    if not item then return end
    local kind=df.item_type[item:getType()]
    if not kinds[kind] then return end
    local raw=dfhack.items.getDescription(item,0)
    local stack=raw:match('( %[%d+%])$') or ''
    local src=raw:sub(1,#raw-#stack)
    local full,g=G.gem_name(src,kind)
    if not full then return end
    local old=text(x,y,cap+12):gsub(' +$','')
    local deco=dfhack.items.getDescription(item,0,true)
    local a,b=deco:find(raw,1,true)
    if not a then return end
    local left,right=deco:sub(1,a-1),deco:sub(b+1)
    -- Masterwork stars are graphic tiles. Keep both tiles at their
    -- native coordinates when they surround the full title.
    if left=='\15' and right=='\15' and old:sub(1,1)==' ' then
        x,cap=x+1,cap-2
        old=old:sub(2)
        left,right='',''
        if old:sub(-3)~='...' then cap=math.min(cap,#old) end
    end
    old=old:match('^(.-)  ') or old
    if old=='' then return end
    if old:sub(1,1)=='(' and left:sub(1,1)~='(' then
        left,right='('..left,right..')'
    end
    local function known(name)
        return same(old,left..name..stack..right)
    end
    local mode,rest=split(src)
    local native=mode=='large' and 'большой' or mode=='rough' and 'грубый'
    if not known(src) and not known(full) and not (native and known(G.agree(native,g)..' '..rest)) then
        -- Native agreement can already have rearranged a cabochon
        -- or replaced "large" before clipping the complete label.
        local style,mat,noun=rest:match('^([^ ]+) (.+) (кабошоны?)$')
        if not style or not cabs[style] then return end
        local size=mode=='large' and 'большой ' or ''
        local start=size..G.agree(style,g)..' '
        local gender=stones[mat] and stones[mat].g or glass_gender(mat)
        local agreed=G.agree(style,gender)..' '..mat..' '..noun
        local prefix=mode=='large' and G.agree('большой',gender)..' ' or ''
        if not known(start..G.material_name(mat,noun,g)) and not known(start..mat..' '..noun)
            and not known(start..noun..' из '..G.inflect(mat,2))
            and not known(size..agreed) and not known(prefix..agreed) then return end
    end
    local name=G.gem_name(src,kind,cap-#left-#right-#stack)
    if name then paint(x,y,old,left..name..stack..right) end
end

local function gem_stock(stocks,w,h,text,paint)
    local kind=df.item_type[stocks.current_type]
    if not kinds[kind] or w<134 then return end
    local x=w//3-3
    local y=10-stocks.scroll_position_item
    local index=0
    local items=stocks.current_type_i_list
    for i,count in ipairs(stocks.current_type_a_amount) do
        if y>=10 and y<=h-6 then
            local old=G.trim(text(x,y,w-52-x))
            local stack=old:match('( %[%d+%])$') or ''
            local body=old:sub(1,#old-#stack)
            local inner=body:match('^%((.+)%)$')
            local title=G.gem_name(G.uncap(inner or body),kind,w-52-x-#stack-(inner and 2 or 0))
            if title then
                title=G.cap(title)
                if inner then title='('..title..')' end
                paint(x,y,old,title..stack)
            end
        end
        y=y+3
        -- Group counts are in units. A stack of five stones takes a single
        -- row, including when a previous group was folded or scrolled off.
        if count>1 and kind~='GEM' then
            local units=count
            count=0
            while units>0 do
                if index+count>=#items then return end
                local n=items[index+count]:getStackSize()
                if n<1 or n>units then return end
                count=count+1
                units=units-n
            end
        end
        if stocks.current_type_a_expanded[i] then
            for j=math.max(0,(12-y)//3),math.min(count-1,(h-6-y)//3) do
                if index+j>=#items then break end
                gem_row(items[index+j],x+5,y+j*3,w-57-x,text,paint)
            end
            y=y+3*count
        end
        if y>h-6 then break end
        index=index+count
    end
end
return {gem_row=gem_row,gem_stock=gem_stock}
end
