-- The character creator uses profession titles for skills. Resolve the
-- native skill ID before drawing a label, including zero on the custom tab.
return function(G)
local grade={
    f={[0]='очень низкая','низкая','ниже среднего','средняя','выше среднего','высокая','превосходная'},
    m={[0]='очень низкий','низкий','ниже среднего','средний','выше среднего','высокий','превосходный'},
    n={[0]='очень низкое','низкое','ниже среднего','среднее','выше среднего','высокое','превосходное'},
}
-- The game lists the six physical attributes before the thirteen mental ones.
local attributes={
    {'Сила','f'}, {'Ловкость','f'}, {'Стойкость','f'}, {'Выносливость','f'},
    {'Скорость восстановления','f'}, {'Иммунитет','m'},
    {'Способность к анализу','f'}, {'Сосредоточенность','f'}, {'Сила воли','f'},
    {'Изобретательность','f'}, {'Интуиция','f'}, {'Терпение','n'}, {'Память','f'},
    {'Чувство языка','n'}, {'Чувство пространства','n'}, {'Музыкальность','f'},
    {'Координация движений','f'}, {'Сопереживание','n'}, {'Понимание людей','n'},
}
local function attribute(a,i)
    local pair=attributes[i+1]
    if not pair then return end
    local level=i<6 and a.phys_att_range_val[i] or a.ment_att_range_val[i-6]
    local value=grade[pair[2]][level]
    if value then return pair[1]..' — '..value,level end
end
local function skill(a,id,fn,width)
    local code=df.job_skill[id]
    local name=fn.skill_names[code]
    if not name then return end
    local n=a.skilllevel[id]
    if n==0 then return name..' — нет опыта' end
    return fn.skill_label(code,n,nil,width)
end
local function column(x,y,width,label,text,paint)
    if not label or #label>width then return end
    local old=text(x,y,width):gsub(' +$','')
    if old~='' then paint(x,y,old,label) end
end
-- The native tooltip covers the remainder of a row after 18 cells.
-- Leave the border and the help text intact. There is a spare line
-- under each control for its level while help is visible.
local short={['Скорость восстановления']='Восстановление',['Способность к анализу']='Анализ',
    ['Чувство пространства']='Чувство простр.',['Координация движений']='Координация'}
local function compact(x,y,label,text,paint)
    if not label then return end
    if #label<=18 then return column(x,y,18,label,text,paint) end
    local name,value=label:match('^(.-) — (.+)$')
    if not name then return end
    name=short[name] or name
    if #name>18 then
        local first,last=name:match('^(.*) (%S+)$')
        if not first then return end
        name,value=first,last..' — '..value:gsub('нет опыта','0'):gsub('ур%. ','')
    end
    if #name>18 or #value>18 then return end
    column(x,y,18,name,text,paint)
    paint(x,y+1,'',value,x,y)
end
local function custom(s,a,w,h,text,paint,fn)
    local mid=math.floor(w/2)
    local right=mid+3
    local width=w-18-right
    local att,pos=a.selected_att,a.selected_skill
    local col,first,last=fn.creation_help(s,a,w,h,text,paint,fn.skill_names,attributes)
    local function draw_column(x,y,limit,label)
        if col==x and y>=first and y<=last then compact(x,y,label,text,paint)
        else column(x,y,limit,label,text,paint) end
    end
    for y=17,h-7,3 do
        draw_column(2,y,mid-22,attribute(a,att))
        if pos>=0 and pos<#a.posskill then
            draw_column(right,y,width,skill(a,a.posskill[pos],fn,width))
        end
        att,pos=att+1,pos+1
    end
end
-- The overview omits average attributes and untrained skills. Its skills
-- follow the numeric job_skill order, unlike the choices on the custom tab.
local function overview(a,w,h,text,paint,fn)
    if text(2,16,8)~='Архетипы' then return end
    local x,y,width=w-49,19,46
    for i=0,#attributes-1 do
        local label,level=attribute(a,i)
        if not label then return end
        if level~=3 then
            if y>=h-4 then return end
            column(x,y,width,label,text,paint)
            y=y+1
        end
    end
    for id=0,#a.skilllevel-1 do
        if a.skilllevel[id]>0 then
            if y>=h-4 then return end
            column(x,y,width,skill(a,id,fn,width),text,paint)
            y=y+1
        end
    end
end
-- These captions refer to personal values. For example Power means power
-- over others here, but the same Russian token denotes physical strength
-- on the previous tab. Keep the shared dictionary entries independent.
local values={
    ['Право']='Закон', ['Сила']='Власть', ['Истина']='Правдивость',
    ['Художники']='Искусство', ['Самоконтроль']='Самообладание',
    ['Гармония']='Согласие', ['Мастерство']='Ремесло',
    ['Боевая доблесть']='Воинская доблесть', ['Умение']='Мастерство',
    ['Тяжёлый труд']='Трудолюбие', ['Жертвенность']='Самопожертвование',
    ['Соревнование']='Соперничество', ['Свободное время']='Досуг',
    ['Коммерция']='Торговля', ['Романтика']='Любовь',
}
-- Sermon choices use the same value words as the personality panel.
-- Keep meanings such as Power separate from the physical attribute.
function G.value_caption(label) return values[label] or label end
local function personality(a,w,h,text,paint)
    if not a.doing_specific_personality or text(37,16,3)~='[C]' then return end
    if text(28,16,7)==' здесь.' then paint(28,16,' здесь.','.') end
    paint(37,16,'[C]','[К]')
    local old=' — принятое в этой культуре значение.'
    if text(40,16,#old)==old then
        paint(40,16,old,' — норма культуры. 0 — нейтральное отношение.')
    end
    -- Neutrality and the cultural default are independent. In particular
    -- the marker may overlap the padding on the active button.
    for y=19,math.min(h-3,51-a.scroll_position_specific_personality) do
        if text(51,y,3)=='N/A' then
            local label=text(1,y,28):gsub(' +$','')
            paint(1,y,label,values[label])
            paint(51,y,'N/A',' 0 ')
            for x=33,75,7 do
                if text(x,y,3)=='[C]' then
                    paint(x,y,'[C]','[К]')
                    break
                end
            end
        end
    end
end
-- The native client appends a male/female glyph after the animal's
-- description. Read the actual tile, since plain-text snapshots omit it.
local young={
    BADGER='Барсучонок',BEAVER='Бобрёнок',FOX='Лисёнок',WOLF='Волчонок',
    DEER='Оленёнок',REINDEER='Детёныш северного оленя',MOOSE='Лосёнок',['MOOSE, GIANT']='Детёныш гигантского лося',
    ELK='Оленёнок вапити',GIANT_ELK='Детёныш гигантского вапити',
    GIANT_CAMEL_1_HUMP='Гигантский одногорбый верблюжонок',GIANT_CAMEL_2_HUMP='Гигантский двугорбый верблюжонок',
    GIANT_ELEPHANT='Гигантский слонёнок',WALRUS='Моржонок',
    CENOZOIC_MAMMOTH_WOOLLY='Шерстистый мамонтёнок',CENOZOIC_MAMMOTH_PYGMY='Карликовый мамонтёнок',
    TIGER='Тигрёнок',LION='Львёнок',LYNX='Рысёнок',RACCOON='Енотёнок',
    KANGAROO='Кенгурёнок',WILD_BOAR='Детёныш кабана',SPARROW='Воробьёнок',
    GIANT_SWAN='Птенец гигантского лебедя',BIRD_STORK_WHITE='Птенец белого аиста',
    GIANT_DEER='Детёныш гигантского оленя',GAZELLE='Детёныш газели',IMPALA='Детёныш импалы',
    GIANT_GAZELLE='Детёныш гигантской газели',GIANT_IMPALA='Детёныш гигантской импалы',
}
local birds={SPARROW=true,ELK_BIRD=true,CENOZOIC_MOA=true,CENOZOIC_DODO=true,CENOZOIC_KELENKEN=true}
for key in ('ALBATROSS BLUEJAY BUSHTIT BUZZARD CARDINAL COCKATIEL CROW GRACKLE LORIKEET MAGPIE '..
        'MASKED_LOVEBIRD ORIOLE PARAKEET PEACH-FACED_LOVEBIRD RAVEN RW_BLACKBIRD SPARROW '..
        'VULTURE WHITE_STORK WREN'):gmatch('%S+') do
    birds['GIANT_'..key]=true
end
-- English "calf" also covers these mammals. Keep "телёнок" for livestock,
-- musk oxen and creatures we don't know.
local calves={
    HIPPO=true,GIANT_HIPPO=true,GIANT_ORCA=true,GIANT_SPERM_WHALE=true,['NARWHAL, GIANT']=true,
    GIRAFFE=true,GIANT_GIRAFFE=true,RHINOCEROS=true,GIANT_RHINOCEROS=true,TAPIR=true,GIANT_TAPIR=true,
    CENOZOIC_MEGACEROPS=true,CENOZOIC_DEINOTHERIUM=true,CENOZOIC_RHINOCEROS_WOOLLY=true,
    CENOZOIC_PARACERATHERIUM=true,CENOZOIC_PLATYBELODON=true,
}
local function juvenile(id,base,old)
    if calves[id] and old:match('^[Тт]ел[её]нок ') then
        return (old:gsub('^[Тт]ел[её]нок ','Детёныш '))
    end
    local noun=G.cases[base]
    if noun and noun[2] then
        if birds[id] or id:match('^BIRD_') then return 'Птенец '..noun[2] end
        if old:match(' ребёнок$') or old:match('^щенок ') then return 'Детёныш '..noun[2] end
    end
    return G.cap(old)
end
local function pet_title(fn,r,c,kind,old)
    local id=r.creature_id
    if (kind=='CHILD' or kind=='BABY') and young[id] then return young[id] end
    if kind=='STANDARD' and id=='YAK' then return 'Як' end
    local domestic=fn.animal_name(id,c.sex,kind,0,nil)
    if domestic then
        return (domestic:gsub(' %(самец%)$',''):gsub(' %(самка%)$',''):gsub('%-самец$',''))
    end
    local base=r.name[0]
    if not base or base=='' or base:find('[a-zA-Z]') then return end
    if kind=='CHILD' or kind=='BABY' then return juvenile(id,base,old) end
    if kind=='TRAINED_HUNTER' or kind=='TRAINED_WAR' then
        -- The adjective agrees with the species name, independently of
        -- the sex sign. Both male and female lynxes are "рысь".
        local female=base:match('а$') or base:match('я$') or base:match('рысь$') or base:match('мышь$')
        local word
        if kind=='TRAINED_HUNTER' then word=female and 'Охотничья' or 'Охотничий'
        else word=female and 'Боевая' or 'Боевой' end
        return word..' '..base
    end
    if kind=='STANDARD' then
        if id=='ELK' then return 'Вапити' end
        if id=='GIANT_ELK' then return 'Гигантский вапити' end
        if old:match('%-самец$') or old:match('%-самка$') or old:match('^самка ') or old:find(' самка ',1,true) then
            return G.cap(base)
        end
        return G.cap(old)
    end
end
local function pet_row(fn,text,paint,x,y,limit,race,caste,kind)
    local creatures=df.global.world.raws.creatures.all
    if race<0 or race>=#creatures then return end
    local r=creatures[race]
    if not r or caste<0 or caste>=#r.caste then return end
    local c=r.caste[caste]
    if not c then return end
    local old=text(x,y,limit):gsub(' +$','')
    if c.sex==-1 then
        if old~='' and (old==r.name[0] or old==c.caste_name[0]) and not old:find('[a-zA-Z]') then
            paint(x,y,old,G.cap(old))
        end
        return
    end
    if c.sex~=0 and c.sex~=1 then return end
    if old:sub(-1)~=',' or #old+2>limit then return end
    local mark=dfhack.screen.readTile(x+#old+1,y,false)
    if not mark or mark.ch~=12-c.sex then return end
    local title=pet_title(fn,r,c,df.profession[kind],old:sub(1,-2))
    if not title or #title+3>limit then return end
    local suffix=' '..string.char(mark.ch)
    paint(x,y,old..suffix,title..','..suffix)
end
local function companions(a,w,h,text,paint,fn)
    local mid=math.floor(w/2)
    local e=a.etl
    -- Removing an animal can leave a negative scroll position when
    -- the remaining group fits on one page.
    local left,right=math.max(0,a.selected_pet_l),math.max(0,a.selected_pet_r)
    for y=17,h-7,3 do
        if left<#a.pet then
            local p=a.pet[left]
            pet_row(fn,text,paint,10,y+1,mid-21,p.race,p.caste,p.type)
        end
        if right<#e.race and right<#e.caste and right<#e.profession then
            pet_row(fn,text,paint,mid+8,y,w-mid-27,e.race[right],e.caste[right],e.profession[right])
        end
        left,right=left+1,right+1
    end
end
-- Leave the gender tile, its click target and both personal-name fields
-- in place. The native title above the tabs stops at 24 characters.
local function long_title(original,text,paint)
    local old=original:sub(1,24)..', '
    if text(54,10,#old)~=old or text(54,11,26):find('[^ ]') then return end
    local mark=dfhack.screen.readTile(54+#old,10,false)
    if not mark or (mark.ch~=11 and mark.ch~=12) then return end
    local lines=G.wrap(original,24)
    if #lines~=2 or table.concat(lines,' ')~=original then return end
    paint(54,10,old,lines[1])
    paint(54,11,'',lines[2],54,10)
end
local function wild_identity(a,w,h,text,paint)
    if a.race<0 or a.caste<0 or a.entering_name then return end
    local raw=df.global.world.raws.creatures.all[a.race]
    if not raw or a.caste>=#raw.caste then return end
    if text(2,10,3)~='Имя' or df.global.game.main_interface.name_creator.open then return end
    local original=G.cap(raw.caste[a.caste].caste_name[0])
    if #original>24 then return long_title(original,text,paint) end
    -- Both ELK_MAN and MOOSE MAN are called a moose by the base text.
    if raw.creature_id~='ELK_MAN' then return end
    local old=' '..original..', '
    local mark=dfhack.screen.readTile(53+#old,10,false)
    if mark and (mark.ch==11 or mark.ch==12) and text(53,10,#old)==old then
        local label=original:gsub('%-лось$','-вапити')..' '
        if #label==#old then paint(53,10,old,label,54,10) end
    end
    local x=w//2-39
    if text(w//2-14,h-3,17)~='Принять внешность' then return end
    local before='Человек с головой лося.'
    for i,line in ipairs(a.appearance_text.text) do
        if 17+i>=h-12 then break end
        if G.trim(line.value)==before and text(x,17+i,#before)==before then
            paint(x,17+i,before,'Человек с головой оленя вапити.')
        end
    end
end
local function draw(scr,w,h,text,paint,fn)
    if w<132 or h<43 or not scr or not df.viewscreen_setupadventurest:is_instance(scr) then return end
    if scr.mode==12 then
        -- The left column names the party. The right column lists distinct
        -- starting sites, which need not correspond to the heroes by row.
        local n=#scr.final_start_site_id_cand
        local title=text(0,1,42):gsub(' +$','')
        if n>0 and (title=='Вас ждут приключения! Состав отряда' or title=='Состав отряда') then
            local label=n==1 and 'Место старта' or 'Выберите место старта'
            if not text(42,1,#label):find('%S') and text(42,4,40):find('%S') then
                paint(42,1,'',label,0,1)
            end
        end
        return
    end
    if scr.mode==0 then
        -- DF splits "Difficulty only / affects / starting skills / and equipment."
        -- before translation. Keep the extra word out of generic "affects".
        -- DF moves the note down a row on the 68-row grid. Match the
        -- entire four-line caption before writing into the spare cells.
        local x,first=w//2+16,(h+1)//2+12
        for y=first,first+1 do
            if text(x,y,15)=='Сложность      ' and text(x,y+1,15)=='влияет на      ' and
                    text(x,y+2,15)=='навыки и вещи  ' and text(x,y+3,15)=='в начале игры. ' then
                paint(x,y+1,'влияет на','влияет лишь на')
                break
            end
        end
        return
    end
    local index=scr.active_sheet_index
    if index<0 or index>=#scr.csheet then return end
    local a=scr.csheet[index]
    if not a or text(16,13,6)~='Навыки' then return end
    -- Citizens can have the same long race names as wilderness characters.
    if scr.mode==5 then wild_identity(a,w,h,text,paint) end
    if a.sub_mode~=6 and a.sub_mode~=8 and a.sub_mode~=11 then return end
    if a.sub_mode==11 then return companions(a,w,h,text,paint,fn) end
    if a.sub_mode==8 then return personality(a,w,h,text,paint) end
    if a.customizing_skills then custom(scr,a,w,h,text,paint,fn)
    else overview(a,w,h,text,paint,fn) end
end
return {creation_draw=draw}
end
