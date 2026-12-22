-- A choice represents one animal. Keep sex and training visible even
-- where the native font uses a symbol or a generic species name.
return function(G)
local names={
    YAK={'Самка яка','Як-самец','Телёнок яка'},
    DOG={'Собака (самка)','Собака (самец)','Щенок'},
    CAT={'Кошка','Кот','Котёнок'},
    MULE={'Мул','Мул','Жеребёнок мула'},
    DONKEY={'Ослица','Осёл','Ослёнок'},
    HORSE={'Кобыла','Жеребец','Жеребёнок'},
    COW={'Корова','Бык','Телёнок'},
    SHEEP={'Овца','Баран','Ягнёнок'},
    PIG={'Свиноматка','Хряк','Поросёнок'},
    GOAT={'Коза','Козёл','Козлёнок'},
    BIRD_CHICKEN={'Курица','Петух','Цыплёнок'},
    CAVY={'Морская свинка (самка)','Морская свинка (самец)','Детёныш морской свинки'},
    BIRD_DUCK={'Утка','Селезень','Утёнок'},
    WATER_BUFFALO={'Буйволица','Буйвол','Буйволёнок'},
    REINDEER={'Важенка','Северный олень','Оленёнок'},
    BIRD_GOOSE={'Гусыня','Гусак','Гусёнок'},
    LLAMA={'Лама (самка)','Лама (самец)','Детёныш ламы'},
    ALPACA={'Альпака (самка)','Альпака (самец)','Детёныш альпаки'},
    BIRD_GUINEAFOWL={'Цесарка','Цесарь','Цесарёнок'},
    BIRD_PEAFOWL_BLUE={'Пава','Павлин','Птенец павлина'},
    BIRD_TURKEY={'Индейка','Индюк','Индюшонок'},
    RABBIT={'Крольчиха','Кролик','Крольчонок'},
    CAMEL_1_HUMP={'Одногорбая верблюдица','Одногорбый верблюд','Одногорбый верблюжонок'},
    CAMEL_2_HUMP={'Двугорбая верблюдица','Двугорбый верблюд','Двугорбый верблюжонок'},
    ELEPHANT={'Слониха','Слон','Слонёнок'},
}
local function describe(id,sex,kind,amount,base)
    local pair=names[id]
    local suffix=sex==1 and ' (самец)' or sex==0 and ' (самка)' or ''
    local title
    if kind=='CHILD' or kind=='BABY' then
        if not pair then return end
        title=pair[3]..suffix
    else
        if pair and (sex==0 or sex==1 or id=='MULE') then title=pair[sex==1 and 2 or 1]
        elseif base and base~='' and not base:find('[a-zA-Z]') then title=G.cap(base)..suffix end
        if not title then return end
        if kind=='TRAINED_HUNTER' or kind=='TRAINED_WAR' then
            local hunt=kind=='TRAINED_HUNTER'
            if id=='DOG' or id=='ELEPHANT' then
                local fem=sex==0 or id=='DOG'
                local adj=hunt and (fem and 'Охотничья' or 'Охотничий') or (fem and 'Боевая' or 'Боевой')
                title=adj..' '..G.lower(title)
            else
                title=title..(hunt and ' для охоты' or ' для боя')
            end
        elseif kind~='STANDARD' then return end
    end
    if amount>0 then title=title..' ['..amount..']' end
    return title
end
local function draw(z,w,h,text,paint)
    if w<132 or h<42 or not dfhack.gui.matchFocusString('setupdwarfgame/Animals',z) then return end
    local e=z.etl
    local mid=math.floor(w/2)
    local first=z.scroll
    local capacity=math.floor((h-12-9)/3)+1
    local function row(i,y,x,price,n)
        if i<0 or i>=#e.race or not text(price,y,6):find('^%d') then return end
        local r=df.global.world.raws.creatures.all[e.race[i]]
        local c=r and r.caste[e.caste[i]]
        if not c then return end
        local ru=describe(r.creature_id,c.sex,df.profession[e.profession[i]],n,r.name[0])
        if not ru or #ru>=price-x then return end
        local old=text(x,y,price-x-1)
        if old:find('[^ ]') then paint(x,y,old,ru) end
    end
    for j=0,capacity-1 do
        local i=j+first
        if i>=0 and i<#e.race then row(i,9+j*3,mid+13,w-25,z.availpetrace_num[i]) end
    end
    local chosen=z.chosen_pet_selected
    if #z.chosen_pet_index<=capacity then chosen=0 end
    for j=0,capacity-1 do
        local i=j+chosen
        if i>=0 and i<#z.chosen_pet_index then
            row(z.chosen_pet_index[i],9+j*3,14,mid-18,z.chosen_pet_num[i])
        end
    end
end
return {animal_list=draw,animal_name=describe}
end
