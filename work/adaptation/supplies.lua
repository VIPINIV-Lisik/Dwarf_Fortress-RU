-- Resolve a supply choice using its native kind, subtype and material.
-- Materials for eggs and fish are creature and caste indices, not matinfo.
return function(G)
local glass={['green glass']='зелёного стекла',['clear glass']='прозрачного стекла',
             ['crystal glass']='хрусталя',['хрусталь']='хрусталя'}
local pieces={LEATHER='кожи',SILK='шёлка',HAIR='шерсти',BONE='кости',HOOF='копыта',
    HORN='рога',SHELL='панциря',TOOTH='зуба',IVORY='бивня',PEARL='жемчуга'}
local function material(mat,name,g,token,sp)
    if glass[mat] then return name..' из '..glass[mat] end
    local source=token:match(':([^:]+)$')
    if pieces[source] and sp~='' then
        return name..' из '..pieces[source]..' '..G.item_genitive(sp)
    end
    return G.material_name(mat,name,g)
end
G.supply_material=material
local meat={LUNG='приготовленные лёгкие',HEART='приготовленные сердца',GUT='приготовленные кишки',
    LIVER='рубленая печень',STOMACH='рубцы',PANCREAS='поджелудочные железы',SPLEEN='приготовленные селезёнки',
    KIDNEY='приготовленные почки',BRAIN='приготовленные мозги',MUSCLE='мясо',EYE='приготовленные глаза',
    GIZZARD='приготовленные желудки',FAT='жир',TRIPE='рубцы'}
local simple={AMULET='амулеты',BRACELET='браслеты',CROWN='короны',EARRING='серьги',FIGURINE='статуэтки',
    RING='кольца',SCEPTER='скипетры',BLOCKS='блоки',ANVIL='наковальни',CAGE='клетки',BAG='мешки',
    CHAIN='верёвки',BARREL='бочки',QUIVER='колчаны',BACKPACK='рюкзаки',BUCKET='вёдра',
    SPLINT='шины',CRUTCH='костыли'}
local clothing={ARMOR=true,HELM=true,GLOVES=true,SHOES=true,PANTS=true,SHIELD=true,WEAPON=true,
    AMMO=true,TRAPCOMP=true,TOY=true,TOOL=true}
-- The same material and noun can describe both ordinary equipment
-- and a generated style. Read the latter's adjective on both panels.
G.styled_gear={ARMOR=true,HELM=true,GLOVES=true,SHOES=true,PANTS=true,SHIELD=true,WEAPON=true}
local function gem_gender(s)
    if G.gender[s] then return G.gender[s] end
    local head=s:match('([^ ]+)$') or s
    if head=='шпинель' or head:find('[ая]$') then return 2 end
    if head:find('[оеё]$') then return 3 end
    return 1
end
G.gem_gender=gem_gender
-- Both palms share the same adjective in DF. Keep their wood distinct.
G.palm_wood={['PLANT_MAT:PALM:WOOD']='древесина кокосовой пальмы',
             ['PLANT_MAT:DATE_PALM:WOOD']='древесина финиковой пальмы'}
local function logs(mat,stacked)
    local noun=stacked and 'брёвна ' or 'бревно '
    if mat=='кокос' then return noun..'кокосовой пальмы' end
    if mat=='древесина ребра сагуаро' then return noun..'из рёбер сагуаро' end
    local tree=mat:match('^древесина (.+)$')
    return noun..(tree or G.item_genitive(mat))
end
G.supply_logs=logs
-- ELK and MOOSE share the same translated name in some worlds.
-- Match the whole raw id so ELK_BIRD remains a different species.
local function is_wapiti(token)
    return token and token:find('CREATURE_MAT:ELK:',1,true)==1
end
G.supply_is_wapiti=is_wapiti
local function part(s,mat,token,sp)
    local instr,noun=s:match('^([^ ]+) (.+)$')
    if not instr then return end
    local type=G.music_part(noun)
    if not type then return end
    return material(mat,type.mp or type.n,4,token,sp)..' для '..G.quoted_instrument(instr)
end
local function offer(k,kind,mat,token,sp,sg,pl,ad,id)
    if sp:find('[a-zA-Z]') then sp=G.gear_species(sp) or sp end
    if is_wapiti(token) then sp='вапити' end
    if kind=='EGG' then
        if sp~='' then return 'яйца '..G.item_genitive(sp) end
        return
    elseif kind=='FISH' then return
    elseif kind=='MEAT' then
        local cut=meat[token:match(':([^:]+)$')]
        if sp~='' and cut then return cut..' '..G.item_genitive(sp) end
        return
    end
    if mat=='' then return end
    -- The glass offered here is the same unworked material as in the pack.
    if kind=='ROUGH' and token:match('^GLASS_') and G.gem_name then
        return (G.gem_name('rough '..mat,kind))
    end
    -- For logs and plant dyes DF may have clipped the native text before
    -- the dictionary sees it. The material still holds the full name.
    mat=G.palm_wood[token] or mat
    if kind=='WOOD' and token:match('^PLANT_MAT:.*:WOOD$') then return logs(G.gear_material(mat),true) end
    if kind=='POWDER_MISC' and token:match('^PLANT_MAT:.*_DYE$') then return G.d.item_dye[mat] or mat end
    if kind=='LIQUID_MISC' and token:match('^CREATURE_MAT:.*:MILK$') and sp~='' and mat:find('milk$') then
        return 'молоко '..G.item_genitive(sp)
    end
    if kind=='LIQUID_MISC' and token:match('^CREATURE_MAT:.*:MILK$') and mat:find('^молоко ') then return mat end
    local name=simple[kind]
    local g=4
    if kind=='SMALLGEM' or kind=='GEM' then mat=G.d.gear_solid[mat] or mat end
    if kind=='SMALLGEM' then return mat
    elseif kind=='GEM' then return G.agree('крупный',gem_gender(mat))..' '..mat
    elseif kind=='SKIN_TANNED' and sp~='' then return 'кожа '..G.item_genitive(sp)
    elseif kind=='SHEET' then
        if token:find(':PARCHMENT$') and sp~='' then return 'пергамент из кожи '..G.item_genitive(sp) end
        if token:find(':THREAD$') then return material(mat,'бумага',2,token,sp) end
    elseif kind=='GOBLET' then
        if token:match('^PLANT_MAT:.*:WOOD$') then name='чашки'
        elseif glass[mat] or token:match('^CREATURE_MAT:') or (token:match('^INORGANIC:') and k==63 and id=='metal') then name='кубки'
        else name='кружки' end
    elseif kind=='BAR' and k==5 then name='слитки'
    elseif kind=='FLASK' then name=token:find(':LEATHER$') and 'бурдюки' or 'фляги'
    elseif kind=='CLOTH' then name='ткань' g=2
    elseif kind=='THREAD' then name=k==59 and 'пряжа' or 'нить' g=2
    elseif kind=='INSTRUMENT' and sg~='' then
        return material(mat,'инструмент '..G.quoted_instrument(sg),1,token,sp)
    elseif kind=='TOOL' and id:find('^ENT%d+ IN') then return part(sg,mat,token,sp)
    elseif clothing[kind] and pl~='' then
        name=pl:find('[a-zA-Z]') and G.item_name(pl) or pl
        if id=='ITEM_PANTS_LEGGINGS' and token:match('^INORGANIC:') then name='кольчужные гамаши' end
        if ad~='' then
            ad=G.gear_style[ad] or ad
            local q=ad:gsub('[^ ]+',function(w) return G.agree(w,4) end)
            return q..' '..material(mat,name,g,token,sp)
        end
    end
    if name then return material(mat,name,g,token,sp) end
end
local function values(item)
    local kind=df.item_type[item.item_type]
    local mt,mi=item.mattype,item.matindex
    local sg,pl,ad,id,mat,token,sp='','','','','','',''
    if kind=='EGG' or kind=='FISH' then
        local races=df.global.world.raws.creatures.all
        if mt>=0 and mt<#races then sp=races[mt].name[0] end
    else
        local info=dfhack.matinfo.decode(mt,mi)
        if info then
            mat,token=info:toString(),info:getToken()
            if info.creature then sp=info.creature.name[0] end
            if kind=='GOBLET' and info.material.flags.IS_METAL then id='metal' end
        end
        if item.item_subtype>=0 and (clothing[kind] or kind=='INSTRUMENT') then
            local sub=dfhack.items.getSubtypeDef(item.item_type,item.item_subtype)
            if sub then
                sg,pl,id=sub.name or '',sub.name_plural or '',sub.id
                if kind=='TRAPCOMP' or kind=='TOOL' or G.styled_gear[kind] then ad=sub.adjective or '' end
            end
        end
    end
    return kind,mat,token,sp,sg,pl,ad,id
end
local function describe(k,item)
    local kind,mat,token,sp,sg,pl,ad,id=values(item)
    local next=offer(k,kind,mat,token,sp,sg,pl,ad,id)
    if next and next:find('[a-zA-Z]') then next=nil end
    local wapiti=is_wapiti(token)
    if wapiti then mat,sp=mat:gsub('^лось ','вапити '),'вапити' end
    return next,mat..' '..sp..' '..sg..' '..pl,wapiti
end
G.supply_describe=describe
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local lookup={}
local filter
local function clear()
    lookup={}
    filter=nil
end
local function item_info(k,item)
    local key=table.concat({k,item.item_type,item.item_subtype,item.mattype,item.matindex},'/')
    local info=lookup[key]
    if not info then
        local label,raw,wapiti=describe(k,item)
        info={label,fold((label or '')..' '..raw),wapiti}
        lookup[key]=info
    end
    return info
end
-- DF refilters the list when its own input changes. Retain the game's
-- matches and add matches for the inflected Russian names on screen.
local function search(scr,a)
    if a.sub_mode~=10 or a.item_filter=='' then filter=nil return end
    local q=a.item_filter
    local key=scr.active_sheet_index..'/'..q
    if filter==key then return end
    if not q:find('[\128-\255]') then filter=key return end
    local match=fold(q)
    local moose=match:find('лос',1,true)
    local first
    for _,k in ipairs(scr.item_tab_order) do
        if k>=0 and k<#a.etl.list then
            for _,item in ipairs(a.etl.list[k]) do
                if item.on==0 or moose then
                    local info=item_info(k,item)
                    if info[2]:find(match,1,true) then item.on=1
                    elseif moose and info[3] then item.on=0 end
                end
                if not first and item.on~=0 then first=k end
            end
        end
    end
    if first then
        a.current_category=first
        a.scroll_position_category=0
        a.scroll_position_category_item=0
    end
    filter=key
end
-- These groups include breastplates, greaves and helmets. Keep the names
-- local to adventure setup. The selected list uses double-height headers.
local groups={
    Bodywear='Одежда и броня',Legwear='Штаны, юбки и поножи',Headwear='Шапки и шлемы',
}
groups['Одежда для тела']=groups.Bodywear
groups['Штаны и юбки']=groups.Legwear
groups['Головные уборы']=groups.Headwear
local function group(x,y,text,paint,tall)
    local pad,old=text(x,y,24):match('^( *)(%S.-) *$')
    local label=groups[old]
    if not label or #pad+#label>24 then return end
    x=x+#pad
    if tall then
        if text(x,y+1,math.max(#old,#label)):gsub(' +$','')~=old then return end
        paint(x,y,old,label,nil,nil,'top')
        paint(x,y+1,old,label,nil,nil,'bottom')
    else
        paint(x,y,old,label)
    end
end
G.draw_supply_group=group
local function draw(a,w,h,text,paint,row)
    for y=19,h-9,3 do group(math.floor(w/2)-14,y,text,paint,false) end
    local k=a.current_category
    if k<0 or k>=#a.etl.list then return end
    local list=a.etl.list[k]
    local x=math.floor(w/2)+22
    -- A 67-line window already shows the next row at y=58.
    local count=math.floor((h-28)/3)
    local top=a.scroll_position_category_item
    local visible={}
    local n=0
    if a.item_filter=='' then
        n=#list
        for i=top,math.min(top+count,n)-1 do visible[#visible+1]=list[i] end
    else
        for _,it in ipairs(list) do
            if it.on~=0 then
                if n>=top and n<top+count then visible[#visible+1]=it end
                n=n+1
                if n>=top+count and n>count then break end
            end
        end
    end
    local price=w-(n>count and 21 or 19)
    for i,it in ipairs(visible) do
        local y=22+(i-1)*3
        row(x,y,price,20+3*count,item_info(k,it)[1],text,paint)
    end
end
G.draw_supplies=draw
return {supply_label=offer,supply_values=values,supply_search=search,supply_clear=clear}
end
