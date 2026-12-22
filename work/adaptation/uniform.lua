-- Squad uniform editor: compose the display string from the current native
-- selection. Never write back a translated material, colour or subtype.
return function(G)
local slots={[0]='armor','helms','pants','gloves','shoes','shields','weapons','ammo'}
local plain={[0]={'доспехи',4},{'головной убор',1},{'штаны',4},{'перчатки',4},
    {'обувь',2},{'щит или баклер',1},{'оружие',3},{'боеприпасы',4}}
local families={Leather='кожа',Metal='металл',Armor='металл',Wood='дерево',PlantFiber='растительное волокно',
                Silk='шёлк',Wool='пряжа',Yarn='пряжа',Bone='кость',Shell='панцирь'}
local gender={['шоссы']=4,['поножи']=4,['трусы']=4,['штаны']=4,['гамаши']=4,['порты']=4,
              ['доспехи']=4,['вуаль']=2,['плеть']=2,['кираса']=2,['цеп']=1,['лук']=1,['щит']=1}
local function agree(s)
    if gender[s] then return gender[s] end
    local h=s:match('([^ ]+)$') or s
    if gender[h] then return gender[h] end
    if h:match('[ая]$') then return 2 end
    if h:match('[оеё]$') then return 3 end
    if h:match('[иы]$') then return 4 end
    return 1
end
local function model(cat,name,plural,ad,flag)
    if not plain[cat] then return end
    if not name or name=='' then
        if cat==6 and flag~=0 then
            return ({[1]='оружие на выбор',[2]='ближний бой на выбор',[4]='дальний бой на выбор'})[flag] or 'оружие',3
        end
        return table.unpack(plain[cat])
    end
    if cat==3 or cat==4 or cat==7 then name=plural or name end
    local g=agree(name)
    if ad and ad~='' then name=G.agree(ad,g)..' '..name end
    return name,g
end
local function describe(name,g,mat,tint)
    local s=name
    if mat and mat~='' then
        if mat=='растительное волокно' then s=name..' из растительного волокна'
        elseif mat=='пряжа' then s=name..' из пряжи'
        elseif mat=='дерево' or mat=='древесина' then s=G.agree('деревянный',g)..' '..name
        else s=G.material_name(mat,name,g) end
    end
    if tint and tint~='' then
        if tint=='красного дерева' then tint='цвета красного дерева' end
        if tint=='шартрёз' then tint='салатовый' end
        if tint:find('^цвета ') or tint=='экрю' then s=s..' '..tint
        else s=G.agree(tint,g)..' '..s end
    end
    return s
end
local function compact(s,name,g,mat,tint,cap)
    if #s<=cap then return s end
    s=s:gsub('растительного волокна','раст. волокна'):gsub('головной убор','голов. убор')
    if #s<=cap then return s end
    if mat~='' and s:find(' из ',1,true) then
        local t=describe(name,g,'',tint)..', '..mat
        if #t<#s then s=t end
    end
    if #s<=cap then return s end
    s=s:gsub('пузырчатый металл','пузырчатый мет.'):gsub('прозрачно%-синий металл','прозр.-синий мет.')
        :gsub('стерлинговое серебро','стерл. серебро'):gsub('висмутовая бронза','висм. бронза')
        :gsub('растительное волокно','раст. волокно'):gsub('цвета морской волны','морской волны')
        :gsub('цвета морской зелени','морской зелени'):gsub('цвета слоновой кости','слоновой кости')
    if #s<=cap then return s end
    -- Give priority to the type of the item in very long combinations.
    local alt=name
    if mat~='' then alt=alt..', '..mat end
    if tint~='' then alt=alt..', '..tint end
    if #alt<=cap then return alt end
    local remain=cap-#name
    if remain>7 then
        if mat~='' and tint~='' and remain>=12 then
            local share=math.floor((remain-4)/2)
            local function shorten(v,budget)
                if #v<=budget then return v end
                return v:sub(1,budget-1)..'.'
            end
            return name..', '..shorten(mat,share)..', '..shorten(tint,remain-share-4)
        end
        return alt:sub(1,cap-3)..'...'
    end
    if #s>cap then return s:sub(1,cap-3)..'...' end
    return s
end
local function label(cat,name,plural,ad,flag,mat,tint,cap)
    local body,g=model(cat,name,plural,ad,flag)
    if not body then return end
    local s=describe(body,g,mat,tint)
    if cap then return compact(s,body,g,mat or '',tint or '',cap) end
    return s
end
local function row(p,i,cap)
    local cat=p.cs_cat[i]
    if not slots[cat] or p.cs_it_spec_item_id[i]>=0 then return end
    local raw=df.global.world.raws
    local sub=p.cs_it_subtype[i]
    local def=raw.itemdefs[slots[cat]]
    local name,plural,ad
    if sub>=0 then
        if not def or sub>=#def then return end
        local item=def[sub]
        if not item then return end
        name,plural,ad=item.name,item.name_plural,item.adjective
        if name:find('[a-zA-Z]') then return end
    end
    local mat=''
    local token=p.cs_civ_mat[i]
    local mt,mg=p.cs_spec_mat[i],p.cs_spec_matg[i]
    if mt==0 and mg>=0 then
        if mg>=#raw.inorganics.all then return end
        mat=raw.inorganics.all[mg].material.state_name.Solid
    elseif mt>0 and mg>=0 then
        local info=dfhack.matinfo.decode(mt,mg)
        if not info or not info.material then return end
        mat=info.material.state_name.Solid
        if not mat or mat=='' or mat:find('[a-zA-Z]') then return end
    elseif token>=0 then
        mat=families[df.entity_material_category[token]]
        if not mat then return end
    elseif mt>=0 then return end
    local tint=''
    local k=p.cs_color_pattern_index[i]
    if k>=0 then
        local d=raw.descriptors
        if k>=#d.patterns or #d.patterns[k].colors~=1 then return end
        local col=d.patterns[k].colors[0]
        if col<0 or col>=#d.colors then return end
        tint=d.colors[col].name
    end
    return label(cat,name,plural,ad,p.cs_icp_flag[i],mat,tint,cap)
end
return {uniform_label=label,uniform_row=row}
end

