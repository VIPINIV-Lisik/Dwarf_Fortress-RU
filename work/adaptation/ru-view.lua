--@module = true
-- Draw only the translated labels that are assembled by DF at render time.
-- No framing or input handlers. All interactions remain native.
local overlay=require('plugins.overlay')
local screen=dfhack.screen
local G,handlers
local lists={}
local function text(x,y,n)
    local data={}
    for i=x,x+n-1 do
        local p=screen.readTile(i,y,false)
        local c=p and p.ch or 0
        data[#data+1]=c>=32 and c<256 and string.char(c) or ' '
    end
    return table.concat(data)
end
local function paint(x,y,old,val,style_x,style_y,half)
    if not val or val==old or val=='' then return end
    local p=screen.readTile(style_y and style_x or x,style_y or y,false)
    if not p then return end
    if #val<#old then val=val..string.rep(' ',#old-#val) end
    if not half then
        -- DFHack 53.18 draws a plain glyph over the standard interior even
        -- with keep_lower. Preserve the native backgrounds under this label,
        -- including any padding that clears the previous caption.
        local gps=df.global.gps
        local h=gps.dimy
        if x<0 or y<0 or y>=h or x>=gps.dimx then return end
        if x+#val>gps.dimx then val=val:sub(1,gps.dimx-x) end
        local lower=gps.top_in_use and gps.screentexpos_top_lower or gps.screentexpos_lower
        local tiles={}
        for i=1,#val do
            local cell=screen.readTile(x+i-1,y,false)
            if cell and cell.tile and cell.tile>0 then tiles[i]=cell.tile end
        end
        screen.paintString({fg=p.fg,bg=p.bg,bold=p.bold,keep_lower=true},x,y,val,false)
        if lower then
            for i,tile in pairs(tiles) do lower[(x+i-1)*h+y]=tile end
        end
        return
    end
    -- A tab needs its own sprite and half-height flags in every cell.
    for i=1,#val do
        local cell=screen.readTile(x+i-1,y,false)
        if cell then
            screen.paintTile({fg=cell.fg,bg=cell.bg,bold=cell.bold,tile=cell.tile,
                write_to_lower=true,top_of_text=half=='top',bottom_of_text=half=='bottom'},
                x+i-1,y,val:byte(i))
        end
    end
end
local tags={[0]='Сущ. в ед. числе',[1]='Сущ. во мн. числе',[2]='Прилагательное',[3]='Префикс',
            [4]='Инфинитив',[5]='Глагол, 3-е лицо',[6]='Прошедшее время',[7]='Причастие',[8]='Название действия'}
local base_lists={}
local filter_key
local function fold(s) return (G.lower(s):gsub('ё','е')) end
-- Word IDs and both parts of the part-of-speech entry are taken from the
-- unfiltered native menu. Reuse menu rows only for a Cyrillic search.
function update_filter(nc)
    if not nc.open then base_lists={} filter_key=nil return end
    local q=nc.cull_str
    local slot=nc.cur_word_place
    local ids,asp=nc.word_index,nc.word_index_asp
    local n=#ids
    if #asp~=2*n or not G then return end
    local key=nc.context..'/'..nc.name_type..'/'..slot
    if q=='' then
        filter_key=nil
        if n>0 and (not base_lists[key] or #base_lists[key]~=n) then
            local data={}
            for i=0,n-1 do
                local wid,p=ids[i],asp[2*i]
                local word=lists[wid] and lists[wid][p] or nil
                data[i+1]={wid,p,asp[2*i+1],word and fold(word[1]) or ''}
            end
            base_lists[key]=data
        end
        return
    end
    if not q:find('[\128-\255]') then filter_key=nil return end
    local base=base_lists[key]
    if not base then return end
    local stamp=key..'/'..q
    if filter_key==stamp then return end
    local match=fold(q)
    local subset,beginning,middle={},{},{}
    for _,v in ipairs(base) do
        local hit=v[4]:find(match,1,true)
        if v[4]==match then subset[#subset+1]=v
        elseif hit==1 then beginning[#beginning+1]=v
        elseif hit then middle[#middle+1]=v end
    end
    for _,v in ipairs(beginning) do subset[#subset+1]=v end
    for _,v in ipairs(middle) do subset[#subset+1]=v end
    -- If the game's own filter found a native-language word, preserve it.
    if #subset>0 then
        local used={}
        for _,v in ipairs(subset) do used[v[1]*16+v[2]]=true end
        for i=0,n-1 do
            local wid,p=ids[i],asp[2*i]
            if not used[wid*16+p] then subset[#subset+1]={wid,p,asp[2*i+1]} end
        end
        ids:resize(#subset)
        asp:resize(2*#subset)
        for i,v in ipairs(subset) do
            ids[i-1]=v[1]
            asp[2*i-2]=v[2]
            asp[2*i-1]=v[3]
        end
        nc.scroll_position_word=0
    end
    filter_key=stamp
end
local function get_name(nc,i)
    if i<0 or i>=#nc.word_index or i*2>=#nc.word_index_asp then return end
    local id=nc.word_index[i]
    local part=nc.word_index_asp[i*2]
    local row=lists[id]
    if row then return row[part],tags[part] end
end
local function verify(s,data)
    if not data or not s then return false end
    return s==data[1] or s==data[2] or s==data[3]
end
local anchors={}
local function locate(nc,w,h)
    local pos=nc.scroll_position_word
    local info,kind=get_name(nc,pos)
    if not info or not kind then return end
    local key=w..'x'..h
    local x,y=(anchors[key] or {}).x,(anchors[key] or {}).y
    if x and y and x+22<w and y<h and verify(G.trim(text(x,y,23)),info) then return x,y end
    if w>=110 and h>=16 and verify(G.trim(text(46,13,23)),info) then
        anchors[key]={x=46,y=13}
        return 46,13
    end
    -- Different graphics scales may center the sheet. Use an exact match
    -- for a visible word and its part of speech before painting any text.
    for j=5,math.min(25,h-1) do
        local s=text(0,j,w)
        local part=s:find(kind,1,true)
        if part then
            local best
            for _,label in ipairs(info) do
                local a=s:find(' '..label..' ',1,true)
                if a and a<part-15 and a>20 and a+23<=w and verify(G.trim(s:sub(a+1,a+23)),info) then
                    best=a break
                end
            end
            if best then
                anchors[key]={x=best,y=j}
                return best,j
            end
        end
    end
end
local function names(nc,w,h)
    local x,y=locate(nc,w,h)
    if not x then return end
    local pos=nc.scroll_position_word
    for j=y,h-1,3 do
        local data,kind=get_name(nc,pos)
        if not data then break end
        local old=G.trim(text(x,j,23))
        if verify(old,data) and #data[1]<=23 then paint(x,j,old,data[1]) end
        pos=pos+1
    end
end
local function compact_title(s,cap)
    if not s or #s<=cap then return s end
    s=s:gsub('гигантского пещерного паука','гиг. пещ. паука'):gsub('гигантской пещерной ','гиг. пещ. ')
    if #s<=cap then return s end
    s=s:gsub('левая ','лев. '):gsub('правая ','пр. ')
    if #s<=cap then return s end
    s=s:gsub(' из шёлка ',', шёлк '):gsub(' из шерсти ',', шерсть '):gsub(' из кожи ',', кожа ')
    if #s<=cap then return s end
    s=s:gsub('латная рукавица','латн. рукавица'):gsub('перчатка,','перч.,')
    if #s<=cap then return s end
    s=s:gsub('инструмент «','«'):gsub(' для «',' «')
    if #s<=cap then return s end
    return s:sub(1,cap-3):gsub(' +$','')..'...'
end
local function item_label(item)
    if not item then return end
    local typ=item:getType()
    local i=item:getSubtype()
    local raw=dfhack.items.getDescription(item,0)
    local decorated=dfhack.items.getDescription(item,0,true)
    local name
    if i>=0 and (typ==df.item_type.INSTRUMENT or typ==df.item_type.TOOL) then
        local defs=df.global.world.raws.itemdefs
        local ls=typ==df.item_type.INSTRUMENT and defs.instruments or defs.tools
        if i<#ls and ls[i] and ls[i].id:find('^ENT%d+ IN') then name=G.instrument_name(raw,ls[i]) end
    end
    name=name or G.item_name(raw)
    if not name or raw==name or name:find('[A-Za-z]') then return end
    local st=decorated:find(raw,1,true)
    if not st then return end
    return raw,decorated,name,decorated:sub(1,st-1),decorated:sub(st+#raw)
end
local function shown_title(item,old,cap)
    local raw,decorated,new,pre,post=item_label(item)
    if not raw then return end
    if old==raw then pre='' post='' end
    local direct=old==raw or old==decorated
    if not direct and old:sub(-3)=='...' then
        local brief=old:sub(1,-4)
        direct=decorated:sub(1,#brief)==brief or raw:sub(1,#brief)==brief
        if not direct then
            -- DF-RU can render the material before clipping the complete
            -- item. Match that form as well, including side and wear marks.
            local label,mat=new:match('^(.-) из (.+)$')
            if mat then
                local token=mat:gsub('^шёлка ','шёлк '):gsub('^шерсти ','шерсть '):gsub('^кожи ','кожа ')
                local kind=label:gsub('^левая ','левый '):gsub('^правая ','правый ')
                local alt=pre..token..' '..kind
                direct=alt:sub(1,#brief)==brief or (pre..token..' '..label):sub(1,#brief)==brief
            end
        end
    end
    if not direct then return end
    return pre..compact_title(new,cap-#pre-#post)..post
end
local function draw_gear(v,w,h)
    local unit=df.unit.find(v.active_id)
    if not unit then return end
    local i=math.max(v.scroll_position_inventory,0)
    local x=w-89
    if x<0 or x+39>w then return end
    for y=18,h-4,3 do
        local old=G.trim(text(x,y,39))
        if old~='' and i<#unit.inventory then
            local dest=shown_title(unit.inventory[i].item,old,38)
            if dest then paint(x,y,old,dest) end
            if y+1<h then
                local place=text(x,y+1,36):gsub(' +$','')
                local label=handlers.inventory_slot(place,nil,unit.inventory[i].item)
                if label and #label<=38 then paint(x,y+1,place,label) end
            end
        elseif y+1<h and (old:find('^слой ') or old:find('^брызги ') or old:find('^пятно ')) then
            local place=text(x,y+1,38):gsub(' +$','')
            local site=G.encounters.body(G.lower(place))
            if site and #site<=38 then paint(x,y+1,place,G.cap(site)) end
        end
        i=i+1
    end
end
local function draw_item(p,w,h)
    if #p.viewing_itid~=1 or not p.open or h<10 then return end
    local item=df.item.find(p.viewing_itid[0])
    if not item then return end
    local x,y=w-91,5
    if x<0 or x+41>w then return end
    handlers.item_weight(p,w,h,text,paint)
    G.item_refresh(p,w,h,text,paint)
    handlers.item_people(item,w,h,text,paint)
    G.fort_storage(item,x,h,text,paint)
    G.fort_uses(p,w-96,h,text,paint)
    if item:getType()==df.item_type.STATUE then
        G.statue_row(item,x,6,40,text,paint)
    elseif item:getType()==df.item_type.TRAPPARTS then
        G.mechanism_row(item,x,6,40,text,paint)
    elseif item:getType()==df.item_type.GEM or item:getType()==df.item_type.SMALLGEM or item:getType()==df.item_type.ROUGH then
        handlers.gem_row(item,x,6,36,text,paint)
    elseif item:getType()==df.item_type.PLANT or item:getType()==df.item_type.PLANT_GROWTH or item:getType()==df.item_type.SEEDS then
        handlers.harvest_row(item,x,6,40,text,paint)
    elseif item:getType()==df.item_type.BAG or item:getType()==df.item_type.BARREL then
        G.filled_heading(item,x,6,40,text,paint)
        handlers.harvest_contents(p,item,x,h,text,paint)
    end
    local old=G.trim(text(x,y,36))
    if old=='' then return end
    local dest=shown_title(item,old,36)
    if dest then paint(x,y,old,dest) end
end
local function short_order(s,cap)
    if not s or #s<=cap then return s end
    local v=s:gsub('^Изготовить ',''):gsub('^Выковать ',''):gsub('^Сделать ',''):gsub('^Сшить ','')
    v=G.cap(v)
    if #v<=cap then return v end
    v=v:gsub(' из пьютера высшего сорта',', пьютер высш. сорта')
    v=v:gsub(' из пьютера среднего сорта',', пьютер ср. сорта')
    v=v:gsub(' из пьютера низшего сорта',', пьютер низш. сорта')
    v=v:gsub(' из среднего пьютера',', средний пьютер'):gsub(' из чистого пьютера',', чистый пьютер')
    v=v:gsub(' из простого пьютера',', простой пьютер'):gsub(' для «',' «'):gsub('Оружейную стойку','Оружейная стойка')
    if #v<=cap then return v end
    v=v:gsub('Стойку для доспехов','Стойка доспехов'):gsub('Оружейная стойка','Стойка оружия')
    return compact_title(v,cap)
end
local function draw_orders(mi,w,h)
    if w<86 or h<12 then return end
    local list=df.global.world.manager_orders.all
    local off=mi.info.work_orders.scroll_position_work_orders
    if off<0 then return end
    local x=12
    for y=9,h-3,3 do
        if off>=#list then break end
        local t=list[off]
        if t then handlers.limit_draw(t,w,y,text,paint) end
        if t and text(x,y,1)~=' ' then
            local line=G.trim(text(x,y,35))
            if line~='' then
                local val=handlers.order_text(t,line)
                if val and val~=line then paint(x,y,line,short_order(val,32)) end
            end
        end
        off=off+1
    end
end
local function announce_text(mi,w,h)
    local box=mi.announcements.stack.rect
    local x=box.x1+2
    local width=math.min(w-x,box.x2-x-3)
    if x<0 or width<25 then return end
    for y=math.max(box.y1+2,2),math.min(box.y2,h-1) do
        local prefix=text(x,y,5)
        if prefix=='Date:' or prefix=='Дата:' then
            if prefix=='Date:' then paint(x,y,prefix,'Дата:') end
            local old=G.trim(text(x,y-1,width))
            if old~='' then
                local val=G.translate_report(old)
                if val and #val>width then
                    val=val:gsub(' отменяет задание «',' отменяет «',1):gsub(' отменяете задание «',' отменяете «',1)
                end
                if val and #val<=width then paint(x,y-1,old,val) end
            end
        end
    end
end
local combat_skills={
    MELEE_COMBAT='Ближний бой',RANGED_COMBAT='Стрельба',AXE='Топоры',SWORD='Мечи',DAGGER='Ножи и кинжалы',
    MACE='Булавы',HAMMER='Молоты',SPEAR='Копья',PIKE='Пики',WHIP='Хлысты',CROSSBOW='Арбалеты',
    BOW='Луки',BLOWGUN='Духовые трубки',WRESTLING='Борьба',GRASP_STRIKE='Удары руками',
    STANCE_STRIKE='Удары ногами',BITE='Укусы',DODGING='Уклонение',SHIELD='Владение щитом',
    ARMOR='Ношение доспехов',THROW='Метание',SNEAK='Скрытность',SWIMMING='Плавание',
    SITUATIONAL_AWARENESS='Наблюдательность',DISCIPLINE='Дисциплина',TRACKING='Чтение следов',
    CLIMBING='Лазание',RIDING='Верховая езда',MISC_WEAPON='Прочее оружие',
}
local levels={'новичок','ученик','подмастерье','умелец','знаток','талант','искусник',
    'эксперт','профессионал','мастак','виртуоз','мастер','высший мастер','великий мастер','легенда'}
local function arena_skills(a,w,h)
    if w>=68 and h>=20 then
        local old=text(13,7,30):match('^(with %d+ items?)')
        if old then
            local count=old:match('%d+')
            paint(13,7,old,'Снаряжение — '..count..' шт.')
        end
    end
    if a.context~=1 or w<68 or h<20 then return end
    local x,y=13,13
    if text(19,10,6)~='Навыки' and text(19,11,6)~='Навыки' then return end
    local off=a.scroll_position_skill
    for row=y,h-5,3 do
        if off<0 or off>=#a.skills or off>=#a.skill_levels then break end
        local skill=combat_skills[df.job_skill[a.skills[off]]]
        local level=a.skill_levels[off]
        if skill and level>=0 then
            local old=G.trim(text(x,row,45))
            if old~='' then
                local val='без навыка'
                if level>0 then
                    local rank=levels[math.min(15,level)]
                    val='ур. '..tostring(level)..' ('..rank..')'
                end
                paint(x,row,old,skill..' — '..val)
            end
        end
        off=off+1
    end
end
local function stock_labels(stocks,w,h)
    if w<86 or h<16 then return end
    local off=stocks.scroll_position_type
    local types=stocks.filtered_type_list
    if off<0 or off>=#types then return end
    for y=7,h-4,3 do
        if off>=#types then break end
        local old=G.trim(text(8,y,26))
        local title=handlers.stock_names[df.item_type[types[off]]]
        if old~='' and title and #title<=26 then paint(8,y,old,title) end
        off=off+1
    end
    -- The category column grows by one cell for every three columns.
    local group_x=w//3-3
    handlers.gem_stock(stocks,w,h,text,paint)
    handlers.harvest_stock(stocks,w,h,text,paint)
    local kind=df.item_type[stocks.current_type]
    if (kind=='STATUE' or kind=='TRAPPARTS') and w>=134 then
        local draw_row=kind=='STATUE' and G.statue_row or G.mechanism_row
        -- Group headers and item rows are three cells high. Scrolling
        -- counts screen lines, including a header even when collapsed.
        local y=10-stocks.scroll_position_item
        local index=0
        local items=stocks.current_type_i_list
        for i,count in ipairs(stocks.current_type_a_amount) do
            y=y+3
            if stocks.current_type_a_expanded[i] then
                local start=math.max(0,(12-y)//3)
                for j=start,math.min(count-1,(h-5-y)//3) do
                    if index+j>=#items then break end
                    local x=group_x+5
                    draw_row(items[index+j],x,y+j*3,w-52-x,text,paint)
                end
                y=y+3*count
            end
            if y>=h-4 then break end
            index=index+count
        end
    elseif kind=='PANTS' then
        for y=10,h-4,3 do
            local raw=text(group_x,y,math.min(85,w-group_x))
            if raw:find('^Пары штаны ') then
                raw=G.trim(raw:match('^(.-)  ') or raw)
                paint(group_x,y,raw,raw:gsub('^Пары штаны ','Штаны '))
            end
        end
    end
end
local function pile_labels(w,h)
    if w<80 or h<15 then return end
    for y=10,h-4,3 do
        local main=G.trim(text(13,y,24))
        local sub=G.trim(text(45,y,29))
        if main~='' then paint(13,y,main,handlers.stock_main[main]) end
        if sub~='' then paint(45,y,sub,handlers.stock_sub[sub]) end
    end
end
local function world_labels()
    local scr=dfhack.gui.getCurViewscreen(true)
    if not scr or not dfhack.gui.matchFocusString('world',scr) or df.global.game.main_interface.help.open then return end
    local w,h=screen.getWindowSize()
    if w<80 or h<15 then return end
    local x=w-56
    local function fit(y,old,s)
        if not s or s==old or old=='' then return end
        if #s>48 and s:sub(-1)=='»' then s=compact_title(s,47)..'»' end
        paint(x,y,old,compact_title(s,48))
    end
    local function mission(y,idx)
        local old=G.trim(text(x,y,48))
        if old=='' or idx<0 or idx>=#scr.army_controller then return end
        local ac=scr.army_controller[idx]
        local book
        -- Goal 17 is RECOVER_ARTIFACT in 53.18. Other controller goals
        -- use different fields of the data union.
        if ac and ac.goal==17 and old:find('^Вернуть ') then
            book=handlers.artifact_book(ac.data.goal_recover_artifact.artifact_id)
        end
        fit(y,old,handlers.world_mission(old,book))
    end
    local mode=scr.view_mode
    if mode==7 then
        local idx=scr.scroll_position_artifacts
        for y=2,h-37,3 do
            if idx<0 or idx>=#scr.artifact then break end
            local a=scr.artifact[idx]
            local old=G.trim(text(x,y,48))
            if a and old~='' then
                local name=handlers.artifact_book(a.id)
                if name and #name>0 and not name:find('[a-zA-Z]') then
                    fit(y,old,'«'..name:gsub('«(.-)»','"%1"')..'»')
                elseif old:find('^изначальный камень') then
                    fit(y,old,G.cap(old))
                end
                local owner=G.trim(text(x+1,y+1,47))
                paint(x+1,y+1,owner,compact_title(handlers.world_holder(owner),47))
            end
            idx=idx+1
        end
    elseif mode==3 then
        mission(1,scr.selected_ac)
    elseif mode==2 then
        local i=scr.scroll_position_ac
        for y=2,h-37,3 do
            if i>=#scr.army_controller then break end
            mission(y,i)
            i=i+1
        end
    elseif mode==8 then
        local old=G.trim(text(x,1,48))
        fit(1,old,handlers.world_site(old))
    elseif mode==1 then
        local i=scr.scroll_position_civlist
        for y=2,h-37,3 do
            if i>=#scr.civlist then break end
            local old=G.trim(text(x,y,48))
            fit(y,old,handlers.world_civ(old))
            i=i+1
        end
    end
end
local tasks,workers,crafts,shop_pos
local function boundary(s,at)
    local c=s:sub(at,at)
    return c=='' or c==' ' or c=='|' or c=='[' or c==']'
end
local function exact(s,start,label)
    return (start==1 or boundary(s,start-1)) and boundary(s,start+#label)
        and s:sub(start,start+#label-1)==label
end
local function next_label(s,labels,first,last)
    local pos,word
    for _,label in ipairs(labels) do
        local at=s:find(label,first,true)
        while at and at+#label-1<=last and (not pos or at<pos) do
            if exact(s,at,label) then pos,word=at,label break end
            at=s:find(label,at+1,true)
        end
    end
    return pos,word
end
local function anchor(w,h)
    if w<86 or h<24 then return end
    local c=shop_pos
    if c and c.w==w and c.h==h then
        local header=text(c.x-1,c.y,c.other-c.x+#c.right+2)
        if exact(header,2,c.left) and exact(header,c.other-c.x+2,c.right)
            and not next_label(header,tasks,2+#c.left,c.other-c.x+1) then return c.x,c.y end
    end
    shop_pos=nil
    -- Sidebar position depends on the window and interface scale.
    for y=7,math.min(24,h-12) do
        local header=text(0,y,w)
        local j,left=next_label(header,tasks,26,w)
        while j and j+54<=w do
            local other,right=next_label(header,workers,j+#left+1,j+53)
            if other and not next_label(header,tasks,j+#left,other-1) then
                shop_pos={w=w,h=h,x=j-1,y=y,left=left,other=other-1,right=right}
                return j-1,y
            end
            j,left=next_label(header,tasks,j+#left,w)
        end
    end
end
local function craft_header(x,y)
    for _,label in ipairs(crafts) do
        if text(x,y,#label+2)==label..'  ' then
            paint(x,y,label,'Ремесленная мастерская')
            return
        end
    end
end
local function draw_workshop(mi,w,h,scr)
    if mi.help.open or mi.create_work_order.open then return end
    local v,p=mi.view_sheets,mi.building
    local x,y=anchor(w,h)
    if not x or v.building_entering_nickname then return end
    if dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Workshop/Craftsdwarfs',scr) then
        craft_header(x+5,y-2)
    end
    if v.active_sub_tab==1 and dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Workshop',scr)
            and not dfhack.gui.matchFocusString('dwarfmode/UnitSelector',scr) then
        local b=df.building.find(v.viewing_bldid)
        local workers=b and b.profile.permitted_workers
        local u=workers and #workers==1 and df.unit.find(workers[0])
        if u and u.custom_profession=='' then
            for _,j in ipairs({y+4,y+11}) do
                local old=G.trim(text(x+6,j,50))
                local name,role=old:match('^(.+), ([^,]+),$')
                if role and G.report_role(role) then
                    local suffix=j==y+4 and '' or ','
                    paint(x+6,j,old,name..', '..G.lower(role)..suffix)
                end
            end
        end
        return
    end
    local offset=v.scroll_position_building_job
    if offset<0 then return end
    if #p.press_button>0 then
        local list=p.filtered_button
        if #list>#p.press_button then return end
        -- DF clamps its effective scroll position at render time. Count
        -- only visible buttons so an overscroll never shifts the captions.
        local count=0
        for row=y+7,h-2,3 do
            if count>=#list or text(x,row,1)==' ' then break end
            count=count+1
        end
        offset=math.min(offset,#list-count)
        for row=y+7,y+7+(count-1)*3,3 do
            local label=handlers.shop_button(list[offset])
            if label then
                local old=G.trim(text(x,row,54))
                local s=handlers.shop_short(label)
                if #s<=54 and old~=s then paint(x,row,old,s) end
            end
            if text(x+1,row+1,1)=='[' then
                local s=text(x+1,row+1,math.min(74,w-x-1)):match('^%[.-%]')
                if s then
                    local val=handlers.shop_need(s)
                    if val and #val<=53 then paint(x+1,row+1,s,val) end
                end
            end
            offset=offset+1
        end
    elseif v.active_sub_tab==0 then
        local b=df.building.find(v.viewing_bldid)
        if not b or #b.jobs==0 then return end
        for row=y+4,h-3,3 do
            if offset>=#b.jobs then break end
            local s=text(x-18,row,53)
            local old=G.trim(s)
            local job=b.jobs[offset]
            local val=handlers.shop_current(old,job and job.reaction_name)
            if val and old~='' and val~=old and #val<=47 then
                local left=x-18+s:find('[^ ]')-1
                local target=x+9-math.ceil(#val/2)
                local origin=math.min(left,target)
                local pad=string.rep(' ',left-origin)
                local fill=string.rep(' ',target-origin)
                local pen=screen.readTile(left,row,false)
                if pen then
                    local value=fill..val..string.rep(' ',math.max(0,#pad+#old-#fill-#val))
                    screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},origin,row,value,false)
                end
            end
            offset=offset+1
        end
    end
end
-- The native "+ 2 tasks" counter can start in the middle of the assigned
-- master's profession. Keep both columns legible, including on 160 columns.
local function workshop_row(w,y,x)
    local info=df.global.game.main_interface.info.buildings
    local list=info.list[info.mode]
    local i=info.scrolling_position[info.mode]+(y-11)//3
    local b=i>=0 and i<#list and list[i]
    local workers=b and df.building_workshopst:is_instance(b) and b.profile.permitted_workers
    local u=workers and #workers==1 and df.unit.find(workers[0])
    local near=math.max(19,x-8)
    local col,counter=text(near,y+1,40):match('()(%+ %d+ tasks?)')
    local at=col and near+col-1
    local raw=text(13,y+1,at and at-13 or 48)
    local who=G.trim(raw:match('^(.-)  +') or raw)
    local label=G.item_person(who,u,48,at and #who==#raw)
    if at then
        local extra=handlers.shop_extra(counter)
        local pad=math.max(0,13+#label+2-at)
        if pad>0 and G.trim(text(at+#counter,y+1,pad+#extra-#counter))~='' then
            label=G.item_person(who,u,at-15,true)
            pad=0
        end
        paint(at,y+1,counter,string.rep(' ',pad)..extra)
    end
    if u and who~='' then paint(13,y+1,who,label) end
end
local function draw_jobs(w,h,places)
    if w<100 then return end
    local x=places and math.floor((w-37)/3) or 6
    local limit=places and math.min(54,w-x) or 48
    local jobs=df.global.game.main_interface.info.jobs
    for y=places and 11 or 9,h-3,3 do
        if places then
            if text(13,y,1)==' ' then break end
            if x>=36 then craft_header(13,y) end
            workshop_row(w,y,x)
        else
            if w>=127 then craft_header(102,y) end
            if text(x,y,1)==' ' then break end
        end
        if text(x,y,1)~=' ' then
            local old=G.trim(text(x,y,limit))
            local entry
            if not places then
                local i=jobs.scroll_position_cri_job+(y-9)//3
                if i>=0 and i<#jobs.cri_job then entry=jobs.cri_job[i] end
            end
            local job=entry and entry.jb
            local val,target=G.fitting_job(old,job)
            val=val or handlers.shop_list_job(old,job)
            if val and #val<=limit then paint(x,y,old,val) end
            if job and w>=134 then
                local name=G.trim(text(102,y,math.min(34,w-102)))
                if target and name=='Витрина' then paint(102,y,name,target)
                elseif name:find('Склад #',1,true) then
                    local b=dfhack.job.getHolder(job)
                    if b and df.building_stockpilest:is_instance(b) then
                        local label=handlers.pile_name(b,name)
                        if label and #label<=30 then paint(102,y,name,label) end
                    end
                end
            end
        end
    end
end
local kit_names={
    {'Ближний бой, кожан','Ближний бой, кожа'},
    {'Ближний бой, металл','Ближний бой, металл'},
    {'Арбалеты, кожан','Арбалеты, кожа'},
    {'Арбалеты, металл','Арбалеты, металл'},
}
local function assignment(w,h)
    if h<38 or w<110 then return end
    local x=w-67
    local t=text(x,21,32)
    local role=t:match("^(.+)'s +$")
    if role and text(x,22,7)=='отряда.' then
        local title=({['командир ополчения']='командира ополчения',
                      ['капитан ополчения']='капитана ополчения'})[G.lower(role)]
        if title then
            paint(x,21,G.trim(t),'отряда '..title..'.')
            paint(x,22,'отряда.','       ')
        end
    elseif text(6,20,8)=='Выберите' then
        -- The left pane becomes narrower when the squad equipment is open.
        local space=math.min(w-137,35)
        if space<19 then return end
        for y=24,math.min(h-3,54),3 do
            local label=G.trim(text(8,y,space))
            for _,pair in ipairs(kit_names) do
                if label:find(pair[1],1,true)==1 then paint(8,y,label,pair[2]) break end
            end
        end
    end
end
local function squad_labels(mi,scr,w,h)
    if h<44 or w<128 or mi.help.open then return end
    handlers.routine_draw(mi,scr,w,h,text,paint)
    if mi.assign_uniform.open then assignment(w,h) end
    local p=mi.squad_equipment
    if p.open then
        if p.customizing_equipment and dfhack.gui.matchFocusString('dwarfmode/Squads/Equipment/Customizing/Default',scr) then
            local start=w-121
            if p.cs_adding_new_entry_category>=0 then
                if text(start,27,13)=='щитs/bucklers' then paint(start,27,'щитs/bucklers','щиты и баклеры') end
                return
            end
            local off=math.max(p.scroll_position_cs,0)
            for y=24,h-7,3 do
                if off>=#p.cs_cat then break end
                local empty=text(start+18,y,40):find('Ничего не назначено',1,true)
                local cols=empty and 17+empty or 25
                local s=G.trim(text(start,y,cols))
                if s~='' then
                    local val=handlers.uniform_row(p,off,cols-1)
                    if val then paint(start,y,s,val) end
                end
                off=off+1
            end
        elseif not p.setting_ammo and not p.setting_supplies and text(w-88,20,7)=='Боеприп' then
            paint(w-88,20,'Боеприп','Снаряды')
        end
    end
    if mi.squad_schedule.open and dfhack.gui.matchFocusString('dwarfmode/Squads/Schedule',scr) then
        for x=w-112,w-52,20 do
            for y=27,h-5,6 do
                local a=text(x,y,7)
                if a:find('^Edit') then paint(x,y,'Edit','Изм.')
                elseif a:find('^Очисти') then paint(x,y,a,'Сброс') end
            end
        end
    end
end
local welcome
local quantities={'Очень мало','Мало','Умеренно','Много','Очень много'}
local wildness={'Очень низкая','Низкая','Средняя','Высокая','Очень высокая'}
local minerals={'Очень скудные','Скудные','Умеренные','Богатые','Очень богатые'}
local function creation_menu(w,h)
    if w<113 or h<45 or text(2,2,17)~='Размер карты мира' then return end
    local cx=math.floor(w/2)
    -- The heading is centred differently on a clean first launch and
    -- when worlds are already present. Both variants cover the grid.
    local intro=text(cx-31,7,62):find('Добро пожаловать',1,true)
    if intro then
        -- The introduction is drawn over the option grid. Repaint the
        -- complete text, spaces included, so letters below cannot show.
        if not welcome then
            local f=assert(io.open('df-ru/adaptation/welcome.txt','rb'))
            welcome=G.wrap(G.clean(f:read('*a')),57)
            f:close()
        end
        local x=cx-29
        if text(x,11,12)==welcome[1]:sub(1,12) and text(cx-4,14+#welcome,6)=='Хорошо' then
            local pen=screen.readTile(x,11,false)
            for i,line in ipairs(welcome) do
                screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,10+i,
                    line..string.rep(' ',57-#line),false)
            end
        end
    end
    if text(4,4,9)~='Карманный' then return end
    if text(w-45,h-4,17)=='  Подробный режим' then
        paint(w-44,h-4,' Подробный режим','Подробный режим',w-43,h-4)
    end
    for _,y in ipairs({14,19,24,29,39}) do
        local options=y==29 and wildness or y==39 and minerals or quantities
        -- Only the choices fully to the left of the welcome box are visible
        -- in the first three rows. Never read or overwrite the box itself.
        local limit=intro and y<=25 and cx-31 or w
        for i,v in ipairs(options) do
            local x=4+(i-1)*22
            if x+#v>limit then break end
            -- The last caption can start one cell earlier or later. Match
            -- the colour of the first real letter, never the blank margin.
            local old=text(x-2,y,math.min(20,limit-x+2)):gsub(' +$','')
            local first=old:find('[^ ]')
            if first and first<=5 then
                local pos=x-3+first
                local start=math.min(pos,x)
                paint(start,y,old:sub(start-x+3),string.rep(' ',x-start)..v,pos,y)
            end
        end
    end
end
-- The native construction UI switches bottom modes between the menu (0),
-- map placement (1), and material selection (2).
local function construction_mode(mi)
    local mode=mi.bottom_mode_selected
    return mode==0 or mode==1 or mode==2
end
local function draw()
    if not G then return end
    local mi=df.global.game.main_interface
    local w,h=screen.getWindowSize()
    if mi.settings.open then
        handlers.options_settings(mi.settings,w,h,text,paint)
        handlers.building_keys(mi.settings,w,h,text,paint)
        handlers.notification_settings(mi.settings,w,h,text,paint)
        return
    end
    if mi.hotkey.open then
        handlers.recenter_labels(w,h,text,paint)
        return
    end
    if mi.name_creator.open then names(mi.name_creator,w,h) return end
    local scr=dfhack.gui.getCurViewscreen(true)
    if not mi.help.open and (mi.view_sheets.open or mi.info.open or dfhack.gui.matchFocusString('title/Default',scr)) then
        handlers.compact_labels(scr,w,h,text,paint)
    end
    if dfhack.gui.matchFocusString('legends',scr) then
        handlers.legend_header(w,h,text,paint)
        handlers.legend_list(scr,w,h,text,paint)
        return
    end
    if dfhack.gui.matchFocusString('new_region/Basic',scr) then creation_menu(w,h) return end
    if dfhack.gui.matchFocusString('new_region/Advanced',scr) then
        handlers.world_params(scr,w,h,text,paint)
    end
    if dfhack.gui.matchFocusString('new_region',scr) then handlers.generation_draw(w,h,text,paint) return end
    if dfhack.gui.matchFocusString('setupdwarfgame',scr) then
        handlers.embark_draw(scr,w,h,text,paint,handlers)
        return
    end
    if dfhack.gui.matchFocusString('choose_start_site/SiteFinder',scr) then
        handlers.site_finder(scr,w,h,text,paint)
        return
    end
    if dfhack.gui.matchFocusString('choose_start_site',scr) then
        handlers.landscape(w,h,text,paint,handlers.site)
        return
    end
    if mi.adventure.inventory.open and not mi.view_sheets.open then
        handlers.inventory_draw(mi,scr,w,h,text,paint)
    end
    if mi.adventure.option_list.open and not mi.view_sheets.open then
        handlers.inventory_ground(mi,scr,w,h,text,paint)
    end
    if mi.adventure.attack.open and not mi.view_sheets.open then
        handlers.aim_draw(mi,scr,w,h,text,paint)
    end
    if construction_mode(mi) and not mi.help.open then
        if dfhack.gui.matchFocusString('dwarfmode/Building/Placement',scr) then
            handlers.placement_draw(w,h,text,paint)
            return
        elseif dfhack.gui.matchFocusString('dwarfmode/Building/PickMaterials',scr) then
            handlers.pick_fitting(w,h,text,paint)
            return
        elseif dfhack.gui.matchFocusString('dwarfmode/Building',scr) then
            handlers.building_menu(mi.construction,w,h,text,paint)
        end
    end
    if mi.bottom_mode_selected==3 or mi.location_selector.open or mi.location_details.open or mi.info.open then
        handlers.venue_draw(mi,scr,w,h,text,paint)
    end
    handlers.roster_draw(mi,scr,w,h,text,paint)
    if mi.stockpile_link.open then handlers.workshop_links(mi.stockpile_link,w,h,text,paint) end
    if mi.hauling_stop_conditions.open then handlers.haul_draw(mi,scr,w,h,text,paint) end
    if mi.squads.open or mi.assign_uniform.open or mi.squad_equipment.open then
        squad_labels(mi,scr,w,h)
    end
    if mi.bottom_mode_selected==5 and not mi.help.open and
            dfhack.gui.matchFocusString('dwarfmode/Stockpile/Some/Default',scr) then
        handlers.pile_panel(mi.stockpile,w,h,text,paint)
        return
    end
    if mi.custom_stockpile.open then
        if dfhack.gui.matchFocusString('dwarfmode/Stockpile/Some/Customize',scr)
            or dfhack.gui.matchFocusString('dwarfmode/Hauling',scr) then pile_labels(w,h) end
        return
    end
    if mi.stocks.open and dfhack.gui.matchFocusString('dwarfmode/Stocks',scr) and not mi.help.open then
        stock_labels(mi.stocks,w,h)
        return
    end
    if mi.assign_display_item.open and not mi.help.open and
            dfhack.gui.matchFocusString('dwarfmode/AssignDisplayItem',scr) then
        stock_labels(mi.assign_display_item,w,h)
        return
    end
    if mi.arena_tree.open and dfhack.gui.matchFocusString('dwarfmode/DWARF_ARENA/ConfigureTree',scr) then
        handlers.arena_tree(mi.arena_tree,w,h,text,paint)
        return
    end
    if mi.arena_weather.open and dfhack.gui.matchFocusString('dwarfmode/DWARF_ARENA',scr) then
        handlers.arena_weather(w,h,text,paint)
    end
    if mi.arena_unit.open and dfhack.gui.matchFocusString('dwarfmode/DWARF_ARENA/ConfigureUnit',scr) then
        handlers.arena_unit(mi.arena_unit,w,h,text,paint,handlers)
        handlers.arena_gear(mi.arena_unit,w,h,text,paint)
        arena_skills(mi.arena_unit,w,h)
        return
    end
    if mi.view_sheets.open then
        local visitor=dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT',scr)
        if visitor then handlers.visitor_title(mi.view_sheets,w,text,paint) end
        if not mi.help.open and (visitor or dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT',scr)) then
            handlers.unit_gloss(mi.view_sheets,w,h,text,paint)
        end
        if dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT/Items',scr) then draw_gear(mi.view_sheets,w,h)
        elseif dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Items',scr) then
            handlers.worn_gear(mi.view_sheets,w,h,text,paint,compact_title)
        elseif dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT/Overview',scr) then
            handlers.skill_display(mi.view_sheets,w,h,text,paint,true,false)
            if not mi.help.open then handlers.sheet_thought_refresh(mi.view_sheets,w,h,text,paint,true) end
        elseif not mi.help.open and dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT/Thoughts/Recent',scr) then
            handlers.sheet_thought_refresh(mi.view_sheets,w,h,text,paint,false)
        elseif dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Overview',scr) then
            handlers.skill_display(mi.view_sheets,w,h,text,paint,true,true)
        elseif dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT/Skills',scr)
            or dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT/Skills',scr) then
            handlers.skill_display(mi.view_sheets,w,h,text,paint,false,false)
        elseif dfhack.gui.matchFocusString('dwarfmode/ViewSheets/ITEM',scr) then draw_item(mi.view_sheets,w,h)
        elseif dfhack.gui.matchFocusString('dungeonmode/ViewSheets/ITEM',scr) then
            handlers.inventory_sheet(mi.view_sheets,w,h,text,paint,compact_title)
        elseif dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Workshop',scr)
            or dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Furnace',scr) then draw_workshop(mi,w,h,scr)
        elseif not mi.help.open and dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING',scr) then
            handlers.access_panel(mi.view_sheets,w,h,text,paint)
        end
    elseif dfhack.gui.matchFocusString('dwarfmode/Info/JOBS',scr) then draw_jobs(w,h,false)
    elseif dfhack.gui.matchFocusString('dwarfmode/Info/BUILDINGS/WORKSHOPS',scr) then draw_jobs(w,h,true)
    elseif dfhack.gui.matchFocusString('dwarfmode/Info/BUILDINGS/STOCKPILES',scr) then
        handlers.pile_list(mi.info.buildings,w,h,text,paint)
    elseif dfhack.gui.matchFocusString('dwarfmode/Info/WORK_ORDERS/Default',scr) then draw_orders(mi,w,h)
    elseif dfhack.gui.matchFocusString('dwarfmode/Info/WORK_ORDERS/Conditions',scr) and not mi.help.open then
        handlers.conditions_draw(mi.info.work_orders.conditions,w,h,text,paint,compact_title)
    end
end
local function visible()
    if not G then return false end
    local mi=df.global.game.main_interface
    -- The shared exit button is present on every settings tab, including
    -- Video and Audio, which do not otherwise need dynamic labels.
    if mi.settings.open then return true end
    if mi.hotkey.open then return true end
    local scr=dfhack.gui.getCurViewscreen(true)
    if dfhack.gui.matchFocusString('title/Default',scr)
        or dfhack.gui.matchFocusString('new_region',scr)
        or dfhack.gui.matchFocusString('legends',scr)
        or dfhack.gui.matchFocusString('setupdwarfgame',scr)
        or dfhack.gui.matchFocusString('choose_start_site',scr) then return true end
    return mi.name_creator.open or mi.view_sheets.open or mi.info.open or mi.arena_unit.open or mi.stocks.open
        or mi.arena_tree.open or mi.arena_weather.open
        or mi.custom_stockpile.open or mi.stockpile_link.open or mi.assign_display_item.open
        or construction_mode(mi) or mi.bottom_mode_selected==3 or mi.bottom_mode_selected==5
        or mi.bottom_mode_selected==7 or mi.bottom_mode_selected==9
        or mi.location_selector.open or mi.location_details.open or mi.hauling_stop_conditions.open
        or mi.squads.open or mi.assign_uniform.open or mi.squad_equipment.open or mi.adventure.inventory.open
        or mi.adventure.option_list.open or mi.adventure.attack.open
end
local previous
TranslationLabels=defclass(TranslationLabels,overlay.OverlayWidget)
TranslationLabels.ATTRS{
    desc='Russian labels in generated text.',
    default_enabled=true,
    viewscreens={'dwarfmode','dungeonmode','setupadventure','setupdwarfgame','new_region','choose_start_site','legends','title'},
    fullscreen=true,
    visible=visible,
}
function TranslationLabels:onRenderFrame(dc,rect)
    local ok,err=pcall(draw)
    if not ok and err~=previous then previous=err dfhack.printerr('ru-view: '..tostring(err)) end
end
ReportLabels=defclass(ReportLabels,overlay.OverlayWidget)
ReportLabels.ATTRS{
    desc='Russian labels in the fortress report list.',
    default_enabled=true,
    viewscreens='dwarfmode/Announcements',
    fullscreen=true,
}
function ReportLabels:onRenderFrame(dc,rect)
    if not G then return end
    local ok,err=pcall(announce_text,df.global.game.main_interface,screen.getWindowSize())
    if not ok and err~=previous then previous=err dfhack.printerr('ru-view: '..tostring(err)) end
end
MapLabels=defclass(MapLabels,overlay.OverlayWidget)
MapLabels.ATTRS{
    desc='Russian labels on the regional map.',
    default_enabled=true,
    viewscreens='world',
    fullscreen=true,
}
function MapLabels:onRenderFrame(dc,rect)
    if not G then return end
    local ok,err=pcall(world_labels)
    if not ok and err~=previous then previous=err dfhack.printerr('ru-view: '..tostring(err)) end
end
PackLabels=defclass(PackLabels,overlay.OverlayWidget)
PackLabels.ATTRS{
    desc='Russian equipment labels for adventurers.',
    default_enabled=true,
    viewscreens={'setupadventure','dungeonmode'},
    fullscreen=true,
}
function PackLabels:onRenderFrame(dc,rect)
    if not G then return end
    local w,h=screen.getWindowSize()
    local scr=dfhack.gui.getCurViewscreen(true)
    local ok,err
    if dfhack.gui.matchFocusString('dungeonmode',scr) then
        ok,err=pcall(handlers.adventure_bearings,w,h,text,paint)
        if ok then ok,err=pcall(handlers.adventure_view,df.global.game.main_interface,scr,w,h,text,paint) end
    else
        ok,err=pcall(handlers.pack_draw,scr,w,h,text,paint)
        if ok then ok,err=pcall(handlers.creation_draw,scr,w,h,text,paint,handlers) end
        if ok then ok,err=pcall(handlers.home_list,w,h,text,paint) end
    end
    if not ok and err~=previous then previous=err dfhack.printerr('ru-view: '..tostring(err)) end
end
OVERLAY_WIDGETS={labels=TranslationLabels,reports=ReportLabels,map=MapLabels,pack=PackLabels}
function attach(grammar,functions)
    G,handlers=grammar,functions
    tasks=G.labels('Tasks',{'Задания','Задачи'},'185A59')
    workers=G.labels('Workers',{'Работники'})
    crafts=G.labels('Craftsman',{'Ремесленник'})
    shop_pos=nil
    local f=assert(io.open('df-ru/adaptation/names.tsv','rb'))
    for l in f:lines() do
        local x=G.words(l:gsub('\r$',''),'\t')
        local k,pos=tonumber(x[1]),tonumber(x[2])
        if k and pos then
            local t=lists[k] or {}
            t[pos]={x[3],x[4],x[5]}
            lists[k]=t
        end
    end
    f:close()
end

