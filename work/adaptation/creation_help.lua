-- Native help uses the dictionary's short captions. Resolve those to
-- skill IDs only in the lists under a character creation tooltip.
return function()
local skill_ids={
    ['Арбалет']='CROSSBOW',['Булава']='MACE',['Копьё']='SPEAR',['Меч']='SWORD',['Молот']='HAMMER',
    ['Топор']='AXE',['Рукопашный бой']='MELEE_COMBAT',['Стрельба']='RANGED_COMBAT',['Засада']='SNEAK',
    ['Выслеживание']='TRACKING',['Щит']='SHIELD',['Броня']='ARMOR',['Удары']='GRASP_STRIKE',
    ['Пинки']='STANCE_STRIKE',['Разные вещи']='MISC_WEAPON',['Обработка кремня']='KNAPPING',
    ['Плотничество']='CARPENTRY',['Речь']='SPEAKING',['Музыка']='MAKE_MUSIC',
    ['Клавишные']='PLAY_KEYBOARD_INSTRUMENT',['Струнные']='PLAY_STRINGED_INSTRUMENT',
    ['Духовые']='PLAY_WIND_INSTRUMENT',['Ударные']='PLAY_PERCUSSION_INSTRUMENT',['Ложь']='LYING',
    ['Чтение намерений']='JUDGING_INTENT',['Разговор']='CONVERSATION',['Остроумие']='COMEDY',
    ['Умиротворение']='PACIFY',['Обтёсывание камня']='CUT_STONE',['Вскрытие животных']='DISSECT_VERMIN',
    ['Ловчее дело']='TRAPPING',['Оружейное дело']='FORGE_WEAPON',['Бронное дело']='FORGE_ARMOR',
    ['Кузнечное дело']='FORGE_FURNITURE',['Поделки из металла']='METALCRAFT',['Работа с печью']='SMELT',
    ['Огранка самоцветов']='CUTGEM',['Глазуровка']='GLAZING',['Кожевенное дело']='LEATHERWORK',
    ['Шитьё одежды']='CLOTHESMAKING',['Добыча нитей']='EXTRACT_STRAND',['Вскрытие рыбы']='DISSECT_FISH',
    ['Чистка рыбы']='PROCESSFISH',['Холощение']='GELD',['Стрижка']='SHEARING',['Дубление']='TANNER',
    ['Крашение']='DYER',['Травничество']='HERBALISM',['Молотьба']='PROCESSPLANTS',['Готовка']='COOK',
    ['Отжим']='PRESSING',['Варка поташа']='POTASH_MAKING',['Варка щёлока']='LYE_MAKING',
    ['Механизмы']='MECHANICS',['Осадное дело']='SIEGECRAFT',['Осадные машины']='SIEGEOPERATE',
    ['Оптик']='OPTICS_ENGINEER',['Гидротехник']='FLUID_ENGINEER',['Учёба']='KNOWLEDGE_ACQUISITION',
    ['Ведение учёта']='RECORD_KEEPING',['Организация']='ORGANIZATION',['Оценка']='APPRAISAL',
    ['Тактика']='MILITARY_TACTICS',
}
local attribute_ids={
    ['Восстановление']=5,['Аналитика']=7,['Фокус']=8,['Созидание']=10,['Лингвистика']=14,
    ['Координация']=17,['Эмпатия']=18,['Социальный интеллект']=19,
}

local function append_group(rows,heading,terms)
    if #terms==0 then return end
    rows[#rows+1]=heading
    local line=''
    for i,term in ipairs(terms) do
        if i<#terms then term=term..',' end
        if #line+#term+1>48 then
            rows[#rows+1]=line
            line=''
        end
        line=line=='' and term or line..' '..term
    end
    rows[#rows+1]=line
end

local function references(b,first,slots,att,attributes,skills)
    local major,minor,rows={},{},{}
    for k=first+1,#b-1 do
        local native=b[k].value
        local base,n=native:gsub(' %(слабо%)$','')
        local a=attribute_ids[base]
        local term=att and skills[skill_ids[base]] or not att and a and attributes[a][1] or base
        local list=n==0 and major or minor
        list[#list+1]=term
        rows[#rows+1]=n==0 and term or term..' (слабо)'
    end
    if #rows+1<=slots then
        table.insert(rows,1,b[first].value)
    else
        -- A single attribute can refer to over 80 skills. On the native
        -- one-per-line list the last visible row would just say "etc.".
        rows={}
        append_group(rows,'Основное влияние',major)
        if #rows>0 and #minor>0 then rows[#rows+1]=' ' end
        append_group(rows,'Слабое влияние',minor)
        if #rows>slots and slots>0 then rows[slots]='Список показан не полностью' end
    end
    return rows
end

local function draw(s,a,w,h,text,paint,skills,attributes)
    local mid=math.floor(w/2)
    local pointer=df.global.gps.mouse_x
    if pointer<0 then return end
    local att=pointer<mid
    local start=att and 2 or mid+3
    local left=start+20
    if left+48>w then return end
    local b,title,row
    if att then
        for _,mental in ipairs({false,true}) do
            local index=mental and s.tooltip_ment_att_box_index or s.tooltip_phys_att_box_index
            if index>=0 then
                local id=index+(mental and 6 or 0)
                local box=mental and s.tooltip_ment_att_box or s.tooltip_phys_att_box
                local y=17+3*(id-a.selected_att)
                if attributes[id+1] and y>=17 and y<=h-7 and #box.text>0 then
                    local top=math.min(y,math.max(17,h-6-#box.text))
                    local native=box.text[0].value
                    if native~='' and text(left,top,#native)==native then
                        b,title,row=box.text,attributes[id+1][1],y
                        break
                    end
                end
            end
        end
    elseif s.tooltip_skill_box_index>=0 then
        local id=s.tooltip_skill_box_index
        for j=0,math.floor((h-24)/3) do
            local pos=a.selected_skill+j
            if pos>=0 and pos<#a.posskill and a.posskill[pos]==id then
                b,title,row=s.tooltip_skill_box.text,skills[df.job_skill[id]],17+3*j
                break
            end
        end
    end
    if not b or #b<2 then return end
    local top=math.min(row,math.max(17,h-6-#b))
    local bottom=math.min(h-7,top+#b-1)
    local native=b[0].value
    -- The boxes persist after the pointer has moved away.
    if native=='' or text(left,top,#native)~=native then return end
    if title then paint(left,top,native,title) end
    local heading=att and 'Связанные навыки' or 'Важные характеристики'
    for k=1,bottom-top do
        if b[k].value==heading then
            local y=top+k
            local lines=references(b,k,bottom-y+1,att,attributes,skills)
            for i=0,bottom-y do
                local old=text(left,y+i,48):gsub(' +$','')
                local new=lines[i+1] or ' '
                if old~='' or new~=' ' then paint(left,y+i,old,new) end
            end
            break
        end
    end
    return start,top-1,bottom+1
end
return {creation_help=draw}
end
