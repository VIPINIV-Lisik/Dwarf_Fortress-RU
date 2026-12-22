-- Resolve each visible skill through its DF enum. Titles in the rest of the
-- character sheet are deliberately independent of the name of the skill.
return function(G)
local skills={
    MINING='Горное дело',WOODCUTTING='Рубка леса',CARPENTRY='Плотницкое дело',
    ENGRAVE_STONE='Гравировка',MASONRY='Каменная кладка',ANIMALTRAIN='Дрессировка',
    ANIMALCARE='Уход за животными',DISSECT_FISH='Разделка рыбы',DISSECT_VERMIN='Вскрытие мелких животных',
    PROCESSFISH='Обработка рыбы',BUTCHER='Разделка туш',TRAPPING='Ловля в силки',TANNER='Дубление кожи',
    WEAVING='Ткачество',BREWING='Пивоварение',CLOTHESMAKING='Портняжное дело',
    MILLING='Помол',PROCESSPLANTS='Обработка растений',CHEESEMAKING='Сыроварение',MILK='Доение',
    COOK='Кулинария',PLANT='Земледелие',HERBALISM='Сбор растений',FISH='Рыбалка',
    SMELT='Плавка руды',EXTRACT_STRAND='Извлечение волокон',FORGE_WEAPON='Ковка оружия',
    FORGE_ARMOR='Ковка доспехов',FORGE_FURNITURE='Ковка мебели',CUTGEM='Огранка камней',
    ENCRUSTGEM='Инкрустация',WOODCRAFT='Резьба по дереву',STONECRAFT='Поделки из камня',
    METALCRAFT='Художественная ковка',GLASSMAKER='Стеклоделие',LEATHERWORK='Работа с кожей',
    BONECARVE='Резьба по кости',AXE='Топоры',SWORD='Мечи',DAGGER='Ножи и кинжалы',MACE='Булавы',
    HAMMER='Молоты',SPEAR='Копья',CROSSBOW='Арбалеты',SHIELD='Владение щитом',ARMOR='Ношение доспехов',
    SIEGECRAFT='Осадная инженерия',SIEGEOPERATE='Осадная артиллерия',BOWYER='Изготовление луков',
    PIKE='Пики',WHIP='Хлысты',BOW='Луки',BLOWGUN='Духовые трубки',THROW='Метание',
    MECHANICS='Механика',MAGIC_NATURE='Магия природы',SNEAK='Скрытность',DRESS_WOUNDS='Перевязка ран',
    DIAGNOSE='Диагностика',SURGERY='Хирургия',SET_BONE='Вправление костей',SUTURE='Наложение швов',
    CRUTCH_WALK='Ходьба на костылях',WOOD_BURNING='Углежжение',LYE_MAKING='Получение щёлока',
    SOAP_MAKING='Мыловарение',POTASH_MAKING='Получение поташа',DYER='Окраска тканей',
    OPERATE_PUMP='Работа с насосом',SWIMMING='Плавание',PERSUASION='Убеждение',NEGOTIATION='Переговоры',
    JUDGING_INTENT='Проницательность',APPRAISAL='Оценка стоимости',ORGANIZATION='Организация труда',
    RECORD_KEEPING='Счетоводство',LYING='Обман',INTIMIDATION='Запугивание',CONVERSATION='Ведение беседы',
    COMEDY='Чувство юмора',FLATTERY='Лесть',CONSOLE='Утешение',PACIFY='Усмирение',
    TRACKING='Чтение следов',KNOWLEDGE_ACQUISITION='Обучаемость',CONCENTRATION='Сосредоточение',
    DISCIPLINE='Дисциплина',SITUATIONAL_AWARENESS='Наблюдательность',WRITING='Письмо',PROSE='Проза',
    POETRY='Поэзия',READING='Чтение',SPEAKING='Ораторское искусство',COORDINATION='Координация',
    BALANCE='Равновесие',LEADERSHIP='Лидерство',TEACHING='Преподавание',MELEE_COMBAT='Ближний бой',
    RANGED_COMBAT='Дальний бой',WRESTLING='Борьба',BITE='Укусы',GRASP_STRIKE='Удары руками',
    STANCE_STRIKE='Удары ногами',DODGING='Уклонение',MISC_WEAPON='Прочее оружие',
    KNAPPING='Скалывание камня',MILITARY_TACTICS='Военная тактика',SHEARING='Стрижка животных',
    SPINNING='Прядение',POTTERY='Гончарное дело',GLAZING='Глазурование',PRESSING='Отжим на прессе',
    BEEKEEPING='Пчеловодство',WAX_WORKING='Работа с воском',CLIMBING='Лазание',GELD='Кастрация животных',
    DANCE='Танец',MAKE_MUSIC='Сочинение музыки',SING_MUSIC='Пение',
    PLAY_KEYBOARD_INSTRUMENT='Игра на клавишных',PLAY_STRINGED_INSTRUMENT='Игра на струнных',
    PLAY_WIND_INSTRUMENT='Игра на духовых',PLAY_PERCUSSION_INSTRUMENT='Игра на ударных',
    CRITICAL_THINKING='Критическое мышление',LOGIC='Логика',MATHEMATICS='Математика',
    ASTRONOMY='Астрономия',CHEMISTRY='Химия',GEOGRAPHY='География',OPTICS_ENGINEER='Оптика',
    FLUID_ENGINEER='Гидравлика',PAPERMAKING='Изготовление бумаги',BOOKBINDING='Переплётное дело',
    INTRIGUE='Интриги',RIDING='Верховая езда',CUT_STONE='Тёска камня',CARVE_STONE='Резьба по камню',
}
local tiny={DISSECT_VERMIN='Вскрытие живности',METALCRAFT='Худож. ковка',
    SIEGEOPERATE='Осадные орудия',SPEAKING='Красноречие',CRITICAL_THINKING='Критич. мышление',
    PLAY_PERCUSSION_INSTRUMENT='Ударные',PLAY_KEYBOARD_INSTRUMENT='Клавишные',FORGE_FURNITURE='Ковка мебели',
    SITUATIONAL_AWARENESS='Наблюдательность',BOWYER='Создание луков',PROCESSPLANTS='Обраб. растений',PAPERMAKING='Выделка бумаги',
    EXTRACT_STRAND='Сбор волокон',POTASH_MAKING='Варка поташа',GELD='Кастрация',CRUTCH_WALK='На костылях'}
local function label(code,rank,active,limit)
    local name=skills[code]
    if not name or not rank or rank<0 or rank>255 then return end
    local level=rank==0 and 'азы' or 'ур. '..rank
    if active and active>=0 and active<rank then
        level=level..' (сейчас '..active..')'
    end
    if #name+#level+3<=limit then return name..' — '..level end
    name=tiny[code] or name
    if #name+#level+3<=limit then return name..' — '..level end
    if active and active>=0 and active<rank then
        level=rank..' ('..active..')'
    elseif rank~=0 then level=tostring(rank) end
    if #name+#level+3<=limit then return name..' — '..level end
end
local prefixes={}
for _,s in ipairs({'Начинающий','Неопытный','Сносный','Толковый','Умелый','Знающий','Талантливый',
    'Искусный','Опытный','Бывалый','Маститый','Великолепный','Мастер','Высший','Великий','Легендарный',
    'Dabbling','Novice','Adequate','Competent','Skilled','Proficient','Talented','Adept','Expert','Professional',
    'Accomplished','Great','Master','High','Grand','Legendary'}) do prefixes[s]=true end
local function skill_line(x,y,code,rank,rust,limit,text,paint)
    local old=text(x,y,limit):gsub(' +$','')
    local first=old:match('^([^ \t\r\n]+) ')
    if first and (prefixes[first] or old:find(' — ур%. ') or old:find(' — азы')) then
        local ru=label(code,rank,rust,limit)
        if ru then paint(x,y,old,ru) end
    end
end
local function show(v,w,h,text,paint,overview,adv)
    if w<112 or h<32 or not v.open or v.unit_overview_customizing then return end
    if overview then
        -- The quick summary shows up to five leading skills in a column.
        local group=adv and 'combat' or 'labor'
        local x,y=adv and w-67 or w-97,adv and 31 or 38
        local ids,vals,rust=v[group..'_skill_ind'],v[group..'_skill_val'],v[group..'_skill_w_rust']
        for k=0,math.min(4,v[group..'_skill_num']-1,h-y-3) do
            skill_line(x,y+k,df.job_skill[ids[k]],vals[k],rust[k],27,text,paint)
        end
        return
    end
    local i=v.scroll_position_unit_skill
    for y=20,h-6,3 do
        if i<0 or i>=#v.unit_skill or i>=#v.unit_skill_val or i>=#v.unit_skill_val_w_rust then break end
        skill_line(w-96,y,df.job_skill[v.unit_skill[i]],v.unit_skill_val[i],v.unit_skill_val_w_rust[i],44,text,paint)
        i=i+1
    end
end
return {skill_display=show,skill_label=label,skill_names=skills}
end
