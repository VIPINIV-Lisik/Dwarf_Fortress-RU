-- Only the arena chooser. Stock totals and selected item IDs stay native.
return function(G)
local distinct={PALM=true,DATE_PALM=true,WALNUT=true,HAZEL=true}
local function source(token,sp,mat)
    local tree=token:match('^PLANT_MAT:(.-):WOOD$')
    if distinct[tree] then
        local wood=G.palm_wood[token] or mat
        local name=wood:match('^древесина (.+)$')
        if name then return 'древесины '..name end
    end
    if token=='CREATURE_MAT:EQUIPMENT_WAGON:WOOD' then return 'древесины повозки' end
    if token=='CREATURE_MAT:TROLL:HAIR' then return 'меха тролля' end
    local id,tissue=token:match('^CREATURE_MAT:([^:]+):([^:]+)$')
    if not id or not sp or sp=='' then return end
    if tissue=='LEATHER' then
        if id=='ELK' then return 'кожи вапити' end
        if id=='ELK_MAN' then return 'кожи человека-вапити' end
        if id=='GIANT_ELK' then return 'кожи гигантского вапити' end
        if id=='SHARK_REEF_BLACKTIP' or id=='BIRD_VULTURE' then return 'кожи '..G.item_genitive(sp) end
    end
    if not id:find('^NIGHT_CREATURE_') then return end
    local fabric=tissue=='LEATHER' and 'кожи ' or tissue=='SILK' and 'шёлка '
    if not fabric then return end
    if sp=='бука' then return fabric..'буки' end
    local animal=sp:match('^(.+)%-оборотень$')
    if animal then return fabric..G.item_genitive(animal)..'-оборотня' end
    if sp=='кошмар' then return fabric..'кошмара' end
end
local function phrase(gen,kind,sg,pl,adj,n)
    local many=n~=1
    if kind=='CRUTCH' then sg,pl='костыль','костыли' end
    local noun=many and pl or sg
    if not gen or not noun or noun=='' or noun:find('[a-zA-Z]') then return end
    local value=noun..' из '..gen
    if adj and adj~='' then
        local gender=4
        if not many then
            local _,g=G.item_name(sg)
            if not g then return end
            gender=g
        end
        local ad=adj:gsub('[^ ]+',function(word) return G.agree(word,gender) end)
        value=ad..' '..value
    end
    if n>1 then value=value..' ['..n..']' end
    return value,noun
end

local function row(x,y,last,ty,st,mt,mi,n,text,paint)
    if mt<0 or mi<0 then return end
    local info=dfhack.matinfo.decode(mt,mi)
    if not info then return end
    local token=info:getToken()
    local mat=token:match('^PLANT_MAT:') and info:toString() or ''
    local gen=source(token,info.creature and info.creature.name[0],mat)
    if not gen then return end
    local kind=df.item_type[ty]
    local sg,pl,ad
    if st>=0 then
        local def=dfhack.items.getSubtypeDef(ty,st)
        if not def then return end
        sg,pl=def.name,def.name_plural
        local ok,word=pcall(function() return def.adjective end)
        if ok then ad=word end
    end
    local label,noun=phrase(gen,kind,sg,pl,ad,n)
    local size=last-x+1
    if not label or #label>size then return end
    local old=text(x,y,size):gsub(' +$','')
    -- A frame can be between two categories. Never cover another menu.
    if not old:find(noun,1,true) then return end
    if n>1 and not old:find('['..n..']',1,true) then return end
    paint(x,y,old,label)
end

local function gear(a,w,h,text,paint)
    if a.context~=2 or w<134 or h<49 then return end
    local last=w-34
    local k=a.current_category
    if k<0 or k>=#a.etl.list then return end
    local offers=a.etl.list[k]
    local first=a.scroll_position_equipment_available
    local x,y=w//3+2,h//2+3
    for j=y,h-7,3 do
        if first<0 or first>=#offers then break end
        local v=offers[first]
        row(x,j,last,v.item_type,v.item_subtype,v.mattype,v.matindex,0,text,paint)
        first=first+1
    end
    local chosen=a.scroll_position_equipment
    for j=13,y-8,3 do
        if chosen<0 or chosen>=#a.equipment_quantity then break end
        row(13,j,last,a.equipment_item_type[chosen],a.equipment_item_subtype[chosen],
            a.equipment_mat_type[chosen],a.equipment_mat_index[chosen],a.equipment_quantity[chosen],text,paint)
        chosen=chosen+1
    end
end
return {arena_gear=gear,arena_source=source,arena_phrase=phrase}
end
