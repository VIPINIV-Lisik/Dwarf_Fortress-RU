-- Procedurally generated musical instruments and instrument parts.
return function(G)
local gear={}
local f=assert(io.open('df-ru/adaptation/parts.tsv','rb'))
for l in f:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if #x>=9 then
        local key=x[1]
        local data={n=x[2],gen=x[3],acc=x[4],ins=x[5],pre=x[6],g=tonumber(x[7]),mp=x[8],mg=x[9]}
        gear[key]=data
        if key~='bellows' then gear[key..'s']={n=x[8],gen=x[9],acc=x[8],g=4,base=data} end
    end
end
f:close()
local native={['плектр']='plectrum',['плектры']='plectrums',
    ['молоток']='hammer',['молотки']='hammers',['глава']='head',['головка']='head',
    ['тело']='body',['блок']='block',['блоки']='blocks',['лук']='bow',['слиток']='bar',
    ['сундук']='chest',['коробка']='case',['шейка']='neck',['штифт']='stick'}
for id,part in pairs(gear) do native[part.n]=id end
G.music_part=function(part)
    if not part then return end
    local k=G.lower(part)
    return gear[k] or gear[native[k]]
end
local abc={a='а',b='б',c='к',d='д',e='е',f='ф',g='г',h='х',i='и',j='дж',k='к',l='л',m='м',n='н',o='о',p='п',q='к',r='р',s='с',t='т',u='у',v='в',w='в',x='кс',y='й',z='з'}
local function name(n)
    if G.terms and G.terms.instrument[n] then return G.terms.instrument[n] end
    if n:find('[a-zA-Z]') then
        n=G.lower(n):gsub('sh','ш'):gsub('ch','ч'):gsub('th','т'):gsub('zh','ж'):gsub('ee','и'):gsub('oo','у'):gsub('ay','эй'):gsub('[a-z]',abc)
    end
    return n
end
local function job(src)
    local verb,who,noun=src:match('^([^ ]+) ([^ ]+) (.+)$')
    if not verb then verb,who=src:match('^([^ ]+) ([^ ]+)$') end
    if not verb or not who then return end
    local v=({assemble='Собрать',make='Изготовить',forge='Выковать'})[G.lower(verb)]
    if not v then return end
    local part=G.music_part(noun)
    if part then return v..' '..part.acc..' для «'..name(who)..'»' end
    if noun then return end
    return v..' инструмент «'..name(who)..'»'
end
local digits={zero=0,one=1,two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,eleven=11,twelve=12,thirteen=13,
    fourteen=14,fifteen=15,sixteen=16,seventeen=17,eighteen=18,nineteen=19,twenty=20,thirty=30,forty=40,fifty=50,
    sixty=60,seventy=70,eighty=80,ninety=90}
local function numeric(s)
    if not s then return end
    if tonumber(s) then return tonumber(s) end
    if s=='a' or s=='an' or s=='A' or s=='An' then return 1 end
    local n,k=0,0
    for part in G.lower(s):gmatch('[^ %-]+') do
        if digits[part] then n=n+digits[part]
        elseif part=='hundred' then n=math.max(n,1)*100
        elseif part=='thousand' then k=k+math.max(n,1)*1000 n=0
        elseif part~='and' then return end
    end
    if n+k>0 then return n+k end
end
local function number(n,one,two,many)
    if n%100>=11 and n%100<=14 then return many end
    if n%10==1 then return one end
    if n%10>=2 and n%10<=4 then return two end
    return many
end
local function quantity(raw,part,acc)
    local n=numeric(raw)
    if not n then return raw..' '..part end
    local p=gear[part]
    if not p then return raw..' '..part end
    p=p.base or p
    if n==1 and (raw=='a' or raw=='an' or raw=='one') then return acc and p.acc or p.n end
    return n..' '..number(n,acc and p.acc or p.n,p.gen,p.mg)
end
local materials={['кость']='кости',['металл']='металла',['камень']='камня',['керамический']='керамики',
    ['деревянный']='дерева',['стекло']='стекла',['кожа']='кожи',['шёлк']='шёлка',['ткань']='ткани',
    ['рог']='рога',['панцирь']='панциря',wood='дерева',wooden='дерева',metal='металла',stone='камня',glass='стекла',
    leather='кожи',ceramic='керамики',bone='кости',silk='шёлка',cloth='ткани',shell='раковины'}
local adj={['кость']='костяной',['металл']='металлический',['камень']='каменный',['керамический']='керамический',
    ['деревянный']='деревянный',['стекло']='стеклянный',['кожа']='кожаный',['шёлк']='шёлковый',['ткань']='тканевый'}
local function material(src)
    if not src or src=='' then return '' end
    src=src:gsub('^[Aa]n? ','')
    return ' из '..(materials[src] or G.gen(src))
end
local function named(raw)
    return '«'..name(raw)..'»'
end
G.quoted_instrument=named
local function timbre(val)
    local translate={
      ['тяжелый']='тяжёлый',['свет']='лёгкий',['широких']='широкий',['растянуто']='протяжный',
      ['рябь']='переливчатый',['сосредоточенный']='собранный',['крепкий']='плотный',
      ['развивающийся']='постепенно меняющийся',['вибрирующий']='вибрирующий',['колеблющийся']='колеблющийся',
      ['водный']='водянистый',['жидкий']='жидкий',['милый']='приятный',['грациозный']='изящный',
      ['сверкающий']='блестящий',['носовой']='гнусавый',['круглый']='объёмный',['плавающий']='плывущий',
      ['гладкий']='мягкий',['деликатный']='тонкий',
      rich='насыщенный',reedy='язычковый',wavering='колеблющийся',sonorous='звучный',
      quavering='дрожащий',eerie='жутковатый',fragile='хрупкий',raspy='хрипловатый',
      strong='сильный',dark='тёмный',light='светлый',soft='мягкий',clear='чистый',
    }
    local out,seen={},{}
    for a in val:gmatch('[^ ]+') do
        local x=translate[a] or a
        if not seen[x] then seen[x]=true out[#out+1]=x end
    end
    return G.list(out)
end
local function pitch(x)
    local original=x:gsub('^an? ','')
    local compounds={['mid-low']='умеренно низкого',['mid-high']='умеренно высокого',
          ['extremely high']='предельно высокого',['extremely low']='предельно низкого',
          ['very high']='очень высокого',['very low']='очень низкого'}
    if compounds[original] then return compounds[original] end
    return (x:gsub('^an? ',''):gsub('low','низкий'):gsub('high','высокий'):gsub('middle','среднем')
         :gsub('низкий','низкого'):gsub('высокий','высокого'):gsub('среднем','среднего'):gsub('средний','среднего'))
end
local function acoustic(s)
    local quantity_,low,high=s:match('^Инструмент может издавать звуки в диапазонеn? (.-) октавы исходит из (.-) to (.-) тона$')
    if not quantity_ then
        quantity_,low,high=s:match('^The instrument has an? (.+) octave range going from (.-) to (.-) pitch$')
        if quantity_ then quantity_=quantity_:gsub('%-and%-a%-half$',' с половиной') end
    end
    if quantity_ then
        local q=quantity_:gsub('^почти ',''):gsub('с половиной$','')
        local n=numeric(q)
        if not n then return end
        local half=quantity_:find('половиной',1,true)
        local dy=half and (n..',5 октавы') or (n..' '..number(n,'октава','октавы','октав'))
        if quantity_:find('почти',1,true) then dy='почти '..dy end
        return 'Диапазон — '..dy..', от '..pitch(low)..' до '..pitch(high)..' тона'
    end
    local note=s:match('^Инструмент может издавать звуки только одного (.-) тона$')
    if note then return 'Инструмент издаёт звук лишь одного тона — '..pitch(note) end
    local tone=s:match('^На всех частотах инструмент имеет (.-) тембр$')
        or s:match('^At all pitches, the instrument has an? (.+) timbre$')
    if tone then return 'Во всём диапазоне тембр '..timbre(tone) end
    tone=s:match('^The инструмент имеет (.-) тембр$')
    if tone then return 'Тембр '..timbre(tone) end
    local count=s:match('^It has (.-) регистры$') or s:match('^It has (.-) registers$')
    if count then
        local n=numeric(count)
        if n then return 'У инструмента '..(({[2]='два',[3]='три',[4]='четыре'})[n] or n)..' '..number(n,'регистр','регистра','регистров') end
    end
    local ranges={low='Нижний',['среднем']='Средний',['высокий']='Верхний',top='Самый высокий',middle='Средний',high='Верхний'}
    local reg,start,t=s:match('^The (.-) регистре начинается с (.-) тона и has an? (.-) тембр$')
    if not reg then reg,start,t=s:match('^The (.-) register begins at (.-) pitch and has an? (.-) timbre$') end
    if reg then return (ranges[reg] or reg)..' регистр начинается с '..pitch(start)..' тона. Тембр '..timbre(t) end
    reg,t=s:match('^The (.-) регистре has an? (.-) тембр$')
    if not reg then reg,t=s:match('^The (.-) register has an? (.-) timbre$') end
    if reg then
        local place=({low='нижнем',middle='среднем',high='верхнем',['среднем']='среднем',['высокий']='верхнем',top='самом высоком'})[reg] or 'этом'
        return 'В '..place..' регистре тембр '..timbre(t)
    end
    if s=='The instrument produces a complex sound that cannot be said to be of a single pitch' then
        return 'Инструмент издаёт сложный звук без определённой высоты'
    end
end
local function part_text(s)
    local a,b=s:match('^The strings of the instrument are attached to the ([^ ]+) (.-)$')
    if a and gear[b] then
        return 'На '..gear[b].pre..' инструмента '..named(a)..' закреплены струны'
    end
    a,b=s:match('^The musician uses the ([^ ]+) (.-) to select the pitch as the air leaves the instrument$')
    if a and gear[b] then return 'Музыкант меняет высоту звука, направляя воздух через трубы инструмента '..named(a) end
    local x=s:gsub('^The hourglass ','The ')
    local raw,rest=x:match('^The ([^ ]+) (.+)$')
    if not raw then return end
    local kind,action=rest:match('^([^ ]+ [^ ]+) (.+)$')
    if not gear[kind] then kind,action=rest:match('^([^ ]+) (.+)$') end
    local data=gear[kind]
    if not data or not action then return end
    local who=named(raw)
    local title=G.cap(data.n)..' инструмента '..who
    local plural=data.g==4
    local p=action:gsub('^is ',''):gsub('^are ','')
    if p=='the housing for the workings of the instrument' then return title..' защищает его механизм' end
    if p=='the body of the instrument' then return title..' служит корпусом' end
    if p:find('^allows the musician to select') then return title..' позволяет менять высоту звука' end
    if p:find('^allows the musician room to stop') then return 'Прижимая '..(p:find('the string and') and 'струну' or 'струны')..' к грифу инструмента '..who..', музыкант меняет высоту звука' end
    if p:find('^of the instrument vibrates with') then return title..' звучит благодаря колебаниям '..(p:find('strings') and 'струн' or 'струны') end
    if p:find('^vibrates with the rest') then return title..' колеблется вместе с остальными деталями и издаёт звук' end
    if p:find('^vibrates?,') then return title..(plural and ' колеблются и издают звук' or ' колеблется и издаёт звук') end
    if p:find('^plucks the string') then return 'Медиатором защипывают '..(p:find('strings') and 'струны' or 'струну')..' инструмента '..who end
    if p:find('^used to send air') or p:find('^used to supply air') or p:find('^used by the musician to send air') then
        return title..(plural and ' нагнетают воздух' or ' подаёт воздух')
    end
    if p:find('^used by the musician to control the steady') then return title..' обеспечивает равномерную подачу воздуха' end
    if p:find('^used by the musician to select') then return title..' служит для изменения высоты звука' end
    if p:find('^produces? a constant pitch') then return title..(plural and ' дают' or ' даёт')..' непрерывный звук одной высоты' end
    if p:find('^makes? up the bulk') then
        local desc=s:find('hourglass') and ' в форме песочных часов' or ''
        return 'Основная часть инструмента '..who..' — '..data.n..desc
    end
    if p:find('^used to support') then return 'Подставка удерживает инструмент '..who end
    if p:find('^stretched over') then return title..(plural and ' натянуты для извлечения звука' or ' натянута для извлечения звука') end
    if p:find('^drawn across') then return 'Смычком водят по струнам инструмента '..who end
    if p:find('^strikes? the strings') then return title..' ударяют по струнам' end
    if p:find('^used by the musician to strike') then return title..(plural and ' служат' or ' служит')..' для извлечения звука ударами' end
end
local function identity(s)
    local wh=s:match('^This is an? (.-)%.') or s:match('^Это (.-)%.')
    if not wh then return end
    wh=G.trim(wh)
    local instr=s:match('%. +The ([^ ]+) is an? .-instrument') or s:match('%. +The ([^ ]+) is an? .-horn')
    if instr and #wh>=#instr and wh:sub(-#instr)==instr then
        local m=G.trim(wh:sub(1,#wh-#instr))
        return G.material_name(m,'инструмент '..named(instr),1)
    end
    local part,token=wh:match('([^ ]+) ([^ ]+ [^ ]+)$')
    if not part or not gear[token] then part,token=wh:match('([^ ]+) ([^ ]+)$') end
    if part and gear[token] and (s:find(part..' '..token, #wh+10, true) or s:find('instrument',#wh+10,true)) then
        local mod=G.trim(wh:sub(1,#wh-#part-#token-1))
        return G.material_name(mod,gear[token].n,gear[token].g)..' для '..named(part)
    end
end
local function phrase(s)
    local component,raw=s:match('^The (.-) сделан[аыо]? из (.+)$')
    if not component then component,raw=s:match('^The (.-) [ai][rs]e? made of (.+)$') end
    if component and raw then
        local spec=G.music_part(component)
        if spec then
            local gen=G.material_name(raw,'деталь',2)
            local m=gen:match('^деталь из (.+)$')
            local verb=({'сделан','сделана','сделано','сделаны'})[spec.g]
            return G.cap(spec.n)..' '..verb..' из '..(m or G.item_genitive(raw))
        end
    end
    return acoustic(s) or part_text(s)
end
G.music_title=identity
-- Earlier English saves can separate the name and the full description
-- by several paragraphs. Only a known instrument may consume this label.
function G.old_instrument(s)
    local lead,m,n,rest=s:match('^(Это )([^%.«»]+) ([a-z]+)(%..*)$')
    if not n then lead,m,n,rest=s:match('^(— легендарное изделие: )([^%.«»]+) ([a-z]+)(%..*)$') end
    if not n or not G.terms.instrument[n] or m:find('[a-zA-Z]') then return s end
    local label='инструмент '..named(n)..' из '..G.gen(m)
    rest=rest:gsub('%. (The [^%.]+)',function(line)
        local piece=phrase(line)
        if piece then return '. '..piece:gsub('^Кожух сделан из ','Корпус сделан из ') end
    end)
    rest=rest:gsub(', украшен зуб ([^%.]+)%.','. Украшение сделано из зуба %1.')
        :gsub(' и украшен рог ([^%.]+)%.','. Украшение сделано из рога %1.')
        :gsub('Предмет обвивают зуб ([^%.]+)%.','По краю идут полосы из зуба %1.')
    return lead..label..rest
end
function G.instrument_name(raw,id)
    if not id then return end
    local token=id.name
    if not token or token=='' or raw:sub(-#token)~=token then return end
    local mat=G.trim(raw:sub(1,#raw-#token))
    local a,b=token:match('^([^ ]+) (.+)$')
    if b and gear[b] then return G.material_name(mat,gear[b].n,gear[b].g)..' для '..named(a) end
    return G.material_name(mat,'инструмент '..named(token),1)
end
local shape={conical='конический',cylindrical='цилиндрический',closed='закрытый',
    curved='изогнутый',straight='прямой',looping='закрученный спиралью',globular='шаровидный',
    ['cylindrical bore']='с цилиндрическим каналом',['conical bore']='с коническим каналом',
    ['closed cylindrical']='с глухим цилиндрическим каналом'}
local sizes={tiny='крошечный',small='небольшой',['mid-size']='средних размеров',large='большой',huge='огромный'}
local function pipes(num,form,mat)
    local n=numeric(num)
    if not n then return end
    local stem=({conical='коническ',cylindrical='цилиндрическ',closed='закрыт'})[form]
    if not stem then return end
    local mod=stem..number(n,'ая',form=='closed' and 'ые' or 'ие',form=='closed' and 'ых' or 'их')
    return n..' '..mod..' '..number(n,'труба','трубы','труб')..material(mat)
end
local function instrument(s)
    local title,size,mode,kind=s:match('^The ([^ ]+) is an? ([^ ]+) ([^ ]+) (.+)$')
    if not title or not sizes[size] or (mode~='hand-held' and mode~='stationary') then return end
    local function lead(model)
        local width=size=='mid-size' and '' or sizes[size]..' '
        local mobility=mode=='hand-held' and 'переносной ' or 'стационарный '
        return '«'..G.cap(name(title))..'» — '..width..mobility..model..(size=='mid-size' and ' средних размеров' or '')
    end
    if kind=='percussion instrument' then return lead('ударный инструмент') end
    local strings,other=kind:match('^(.-)%-stringed instrument with an? (.+)$')
    if strings then
        local x,y,z=other:match('^([^ ]+) ([^ ]+) and an? (.-) body$')
        if not x then x,y,z=other:match('^([^ ]+) (neck) connecting to an? (.-) body$') end
        local info=x and gear[y] and G.cap(gear[y].n)..material(x)..', корпус'..material(z) or 'Корпус'..material(other:gsub(' body$',''))
        return lead('струнный инструмент')..'. '..info..', струны'..material(strings)
    end
    local form,m=kind:match('^([^ ]+) ([^ ]+) horn$')
    if form then return lead((shape[form] or form)..' рог')..material(m) end
    local num,typ,stuff=kind:match('^wind instrument consisting of (.-) adjacent (.-) (.-) pipes$')
    if num then return lead('духовой инструмент')..'. В один ряд соединены '..(pipes(num,typ,stuff) or quantity(num,'pipe')..material(stuff)) end
    local bag,source,how=kind:match('^wind instrument through which constant air flow is maintained by use of an? (.-) bag, itself supplied by an? (.-) (.-)$')
    if bag then
        local part=how=='bellows' and 'мехи' or 'вдувную трубку'
        return lead('духовой инструмент')..'. Равномерную подачу воздуха обеспечивает мешок'..material(bag)..'. Воздух поступает в него через '..part..material(source)
    end
    local base,rest=kind:match('^([^ ]+) wind instrument consisting of a central wind chest and (.+), fitted with free reeds$')
    if base then
        local wide=rest:find(' with flared bells',1,true)
        rest=rest:gsub(' with flared bells$','')
        num,typ,stuff=rest:match('^(.-) ([^ ]+) ([^ ]+) pipes?$')
        if num then
            local desc=pipes(num,typ,stuff)
            if desc then
                return lead('духовой инструмент')..material(base)..'. В центре находится воздушная камера. Вокруг неё — '..desc..(wide and ' с расширяющимися раструбами' or '')..'. В трубах установлены свободно колеблющиеся язычки'
            end
        end
    end
    form,m,other=kind:match('^(.+) ([^ ]+) wind instrument(.*)$')
    if form and shape[form] then
        local wide=other:find('flared bell')
        local word=shape[form]
        local core=word:find('^с ') and 'духовой инструмент '..word or word..' духовой инструмент'
        return lead(core)..material(m)..(wide and ' с расширяющимся раструбом' or '')
    end
    base,rest=kind:match('^([^ ]+) musical instrument(.*)$')
    if not base then return end
    local intro=lead('музыкальный инструмент')..material(base)
    if rest=='' then return intro end
    num,stuff=rest:match('^ above which hang (.-) ([^ ]+) bells$')
    if num and numeric(num) then return intro..'. Над ним '..number(numeric(num),'подвешен','подвешены','подвешены')..' '..quantity(num,'bell')..material(stuff) end
    num,stuff=rest:match('^ which houses (.-) ([^ ]+) strings$')
    if num and numeric(num) then return intro..'. Внутри '..number(numeric(num),'натянута','натянуты','натянуты')..' '..quantity(num,'string')..material(stuff) end
    local u,t,what=rest:match('^ which uses an? ([^ ]+) ([^ ]+) (.+)$')
    if u then
        num,stuff=what:match('any of (.-) ([^ ]+) pipes$')
        if num and numeric(num) then
            local pump=t=='pump'
            local cause=pump and 'Насос'..material(u)..' подаёт воду в камеру, создавая давление воздуха' or
                'Мехи'..material(u)..' нагнетают воздух'
            return intro..'. '..cause..'. Воздух можно направить в любую трубу. Всего их '..numeric(num)..', материал — '..(adj[stuff] and ({['деревянный']='дерево',['керамический']='керамика'})[stuff] or stuff)
        end
    end
end
local exact={
 ['The musician blows into the instrument and selects pitch by pressing valves to route air through different tube']='Музыкант нажимает вентили, направляя воздух по разным трубкам и меняя высоту звука',
 ['Pitch can also be altered by pedals']='Высоту звука можно также менять педалями',
 ['The musician blows across a hole in the side']='Музыкант дует поперёк бокового отверстия',
 ['All of the pipes are flue pipes']='Все трубы лабиальные',
 ['The instrument has both single reed and free reed pipes']='Здесь есть трубы с одинарными и со свободными язычками',
 ['Tuning is accomplished by pegs']='Инструмент настраивают колками',
 ['Tuning is also possible using small levers']='Для подстройки служат также небольшие рычажки',
 ['Tuning is accomplished by adjusting the tension of the head']='Для настройки меняют натяжение мембраны',
 ['Tuning is accomplished by adjusting the tension of the heads']='Для настройки меняют натяжение мембран',
 ['Tuning is possible with adjustable bridges']='Для настройки сдвигают подставки под струнами',
 ['Frets on the neck allow the musician to alter the pitch']='Изменять высоту звука помогают лады на грифе',
 ['The musician can alter the pitch of a string by stopping it against the neck']='Высоту звука меняют, прижимая струну к грифу',
 ['The musician can alter the pitch of a string by stopping it against the body']='Высоту звука меняют, прижимая струну к корпусу',
 ['The musician blows into the fipple at one end']='Музыкант дует в свистковый мундштук на одном конце',
 ['The musician blows through a double reed at one end']='Музыкант дует в двойную трость на одном конце',
 ['The musician blows over a single reed at one end']='Музыкант направляет воздух на одинарную трость на конце инструмента',
 ['The musician blows across the end hole']='Музыкант дует поперёк отверстия на конце инструмента',
 ['The musician blows across a hole in the side of each pipe']='Музыкант дует поперёк бокового отверстия каждой трубы',
 ['The musician blows across the end of each pipe']='Музыкант дует поперёк открытого конца каждой трубы',
 ['The musician blows into the fipple at the end of each pipe']='Музыкант дует в свистковый мундштук на конце каждой трубы',
 ['The musician blows through a double reed in each pipe']='В каждой трубе музыкант заставляет звучать двойную трость',
 ['The musician blows over a single reed in each pipe']='В каждой трубе музыкант заставляет звучать одинарную трость',
 ['The musician cannot control the volume']='Во время игры нельзя менять громкость',
 ['The musician blows into the instrument and selects pitch by adjusting a slide']='Музыкант вдувает воздух и меняет высоту звука кулисой',
 ['The musician blows into the instrument and selects pitch by restricting air flow out of the bell']='Музыкант меняет высоту звука, частично перекрывая раструб',
 ['The musician blows into the instrument and selects pitch by achieving higher and higher harmonics']='Музыкант меняет высоту звука передуванием, извлекая всё более высокие обертоны',
 ['The musician selects the pitch by achieving higher and higher harmonics']='Музыкант передуванием извлекает всё более высокие обертоны',
 ['The musician selects the pitch by achieving higher and higher harmonics and can also stop holes']='Музыкант меняет высоту звука передуванием или прикрывает отверстия пальцами',
 ['The musician selects the pitch by achieving higher and higher harmonics and can also press keys to stop holes']='Музыкант меняет высоту звука передуванием или нажимает клавиши, закрывающие отверстия',
 ['The musician blows into the instrument and selects pitch by pressing valves to route air through different tubes']='Музыкант нажимает вентили, направляя воздух по разным трубкам и меняя высоту звука',
 ['A drone string is occasionally plucked']='Время от времени музыкант защипывает бурдонную струну',
 ['The instrument has flue pipes and reed pipes']='Есть лабиальные и язычковые трубы',
 ['The instrument has flue pipes and free reed pipes']='Есть лабиальные трубы и трубы со свободными язычками',
 ['The instrument has flue pipes and both single reed and free reed pipes']='Здесь сочетаются лабиальные трубы и трубы с одинарными или свободными язычками',
}
local function wind(s)
    if s=='Melody pipe cylindrical bore tube' or s=='The melody pipe is a cylindrical bore tube' then
        return 'Мелодическая трубка с цилиндрическим каналом'
    end
    if s:find('^Musician uses an? .+ keyboard to select which of these strings plucked$') then
        s='The '..G.uncap(s):gsub('strings plucked$','strings are plucked')
        s=s:gsub('^The Musician ','The musician ')
    end
    local a,b,c=s:match('^The musician uses an? (.-) keyboard(.-) to select which of these (.+)$')
    if a then
        local act=({['strings are struck']='по каким струнам ударить',['bells are struck']='в какие колокола ударить',
            ['strings are plucked']='какие струны защипнуть'})[c]
        if act then return 'Музыкант выбирает, '..act..'. Для этого служит клавиатура'..material(a)..(b~='' and ' и педали' or '') end
    end
    a,b=s:match('^The musician directs air through chosen pipes by playing an? (.-) keyboard(.*)$')
    if a then return 'Музыкант направляет воздух в нужные трубы, нажимая клавиши. Для этого есть клавиатура'..material(a)..(b~='' and ' и педали' or '') end
    a=s:match('^The musician uses an? (.-) bellows to send air over interior reeds$')
    if a then return 'Мехи'..material(a)..' подают воздух на язычки внутри инструмента' end
    a=s:match('^The desired pitch is selected using an? (.-) keyboard$')
    if a then return 'Для выбора высоты звука служит клавиатура'..material(a) end
    a,b=s:match('^The musician selects the pitch by (.-)holes(.*)$')
    if a and (a=='pressing keys to stop ' or a=='stopping ') then
        local how=a=='stopping ' and 'прикрывая отверстия пальцами' or 'нажимая клавиши, закрывающие отверстия'
        local str='Музыкант меняет высоту звука, '..how
        local pipe=b:match('melody pipe') and b:match('^ in the (.-) melody pipe') or nil
        if pipe then str=str..'. Отверстия находятся в мелодической трубке'..material(pipe)..', соединённой с мешком' end
        return str
    end
    a,b,c=s:match('^The melody pipe is an? (.-) bore ([^ ]+)(.*)$')
    if a then
        return 'Мелодическая трубка '..(b=='double-tube' and 'двойная, ' or '')..(shape[a..' bore'] or a)..(c:find('flared') and ' и расширяющимся раструбом' or '')
    end
    a,b=s:match('^([^ ]+) ([^ ]+) drone pipes? provides? constant accompaniment$')
    if a then
        local n=numeric(a)
        if n==1 then return 'Бурдонная трубка'..material(b)..' даёт непрерывный аккомпанемент' end
        if n then
            return n..' '..number(n,'бурдонная трубка','бурдонные трубки','бурдонных трубок')..material(b)..' обеспечивают непрерывное сопровождение'
        end
    end
end
local percussion={
    drum={'барабану','барабанам'},head={'мембране','мембранам'},bell={'колоколу','колоколам'},
    bar={'пластине','пластинам'},ring={'кольцу','кольцам'},triangle={'треугольнику','треугольникам'},
    block={'бруску','брускам'},chime={'колокольчику','колокольчикам'},bowl={'чаше','чашам'},
}
local pluraltools={hammers='молоточками',sticks='палочками',mallets='колотушками'}
local function tool(s)
    if not s or s=='' then return '' end
    local mat,part=s:gsub('^ with ',''):gsub('^an? ',''):match('^(.-) ([^ ]+)$')
    if part and (pluraltools[part] or gear[part]) then return ' '..(pluraltools[part] or gear[part].ins)..material(mat) end
    return s
end
local function rhythm(s)
    local n,mat,skin,rest=s:match('^It consists of (.-) hourglass (.-) drums? with (.-) heads?(.*)$')
    if n then
        local single=numeric(n)==1
        local stand=rest:match(' on an? (.-) stand$')
        local title=single and 'Основа инструмента — барабан' or 'Основа инструмента — '..quantity(n,'drums')
        local how=single and 'На него натянута мембрана' or 'На барабаны натянуты мембраны'
        return title..material(mat)..' в форме песочных часов. '..how..material(skin)..(stand and '. Подставка'..material(stand) or '')
    end
    local part
    n,mat,part,rest=s:match('^It consists of (.-) ([^ ]+) ([^ ]+) attached to an? (.-) stand$')
    if n and gear[part] and numeric(n) then
        local g=(gear[part].base or gear[part]).g
        local form=({'закреплён','закреплена','закреплено','закреплены'})[g]
        return 'На подставке'..material(rest)..' '..number(numeric(n),form,'закреплены','закреплены')..' '..quantity(n,part)..material(mat)
    end
    n,mat,part=s:match('^It consists of (.-) ([^ ]+) ([^ ]+)$')
    if n and gear[part] and numeric(n) then
        return 'Основа инструмента — '..quantity(n,part)..material(mat)
    end
    local what
    what,part,rest=s:match('^The musician ([a-z]+) the ([a-z]+)(.*)$')
    if not what or not part or not gear[part] then return end
    local one=part:gsub('s$','')
    local dative=percussion[one]
    if not dative then return end
    local dat=dative[one==part and 1 or 2]
    local how=tool(rest)
    if what=='strikes' then return 'Музыкант ударяет по '..dat..how end
    if what=='scrapes' then return 'Музыкант скребёт'..how..' по '..dat end
    if what=='shakes' then return 'Музыкант встряхивает '..gear[part].acc..how end
    if what=='plucks' then return 'Музыкант извлекает звук, оттягивая и отпуская '..gear[part].acc..how end
end
local function strings(s)
    local raw=s:match('^An? (.-) bowl is attached to the neck to provide additional overtones$')
    if raw then return 'Закреплённая на грифе чаша'..material(raw)..' придаёт звучанию дополнительные обертоны' end
    local n=s:match('^(.-) other strings vibrate in sympathy and are rarely played themselves$')
    if n and numeric(n) then return 'Ещё '..quantity(n,'strings')..' звучат в резонансе. Отдельно на них играют редко' end
    if s=='Another string vibrates in sympathy and is rarely played itself' then return 'Ещё одна струна звучит в резонансе. Отдельно на ней играют редко' end
    local action
    n,action=s:match('^(.-) drone strings are occasionally (.-)$')
    if n and numeric(n) then
        local count=numeric(n)
        local amount=count..' '..number(count,'бурдонная струна','бурдонные струны','бурдонных струн')
        return 'Есть ещё '..amount..'. Время от времени музыкант '..(action=='struck' and 'ударяет по ним' or 'защипывает их')
    end
    local pos,tail=s:match('^The strings are (.-) and the musician (.*)$')
    local intro
    if pos then
        local wh=pos:match('^suspended from the (.-) down to the body$')
        if wh and gear[wh] then intro='Струны натянуты между '..gear[wh].ins..' и корпусом'
        elseif pos=='tied from the top of the neck down over the body' then intro='Струны тянутся от верхнего края грифа над корпусом' end
    else
        tail=s:match('^The instrument rests flat as the musician (.+)$')
        if tail then intro='Во время игры инструмент лежит горизонтально' end
    end
    if not intro then return end
    local verb,q,ending=tail:gsub(' the string ',' the one string '):gsub(' the string$',' the one string'):match('^(.-) the (.-) strings?(.*)$')
    if not verb then return end
    local main=q:find(' main$',1)==#q-4
    q=q:gsub(' main$','')
    local count=numeric(q)
    if not count then return end
    local how=tool(ending)
    local many=main and number(count,'основная струна','основные струны','основных струн') or number(count,'струна','струны','струн')
    local tone='У инструмента '..count..' '..many
    local action=({picks='защипывает',plucks='защипывает',strikes='ударяет по',plays='водит по'})[verb]
    if not action then return end
    local what=(verb=='strikes' or verb=='plays') and (count==1 and 'ней' or 'ним') or (count==1 and 'её' or 'их')
    return intro..'. '..tone..'. Музыкант '..action..' '..what..how
end
G.music_phrase=function(s)
    return exact[s] or phrase(s) or instrument(s) or wind(s) or rhythm(s) or strings(s)
end
-- In Legends the article and verb can disappear before the item panel's
-- sentence handler runs. Require an instrument type and playing instructions.
function G.legend_instrument(s)
    local mixed=s:find('^«[^«»]+» — ') and s:find('инструмент',1,true) and s:find('The instrument has ',1,true)
    if not mixed and not s:find('The musician ',1,true) then return end
    local header,rest=s:match('^([^%.]+)%. (.+)$')
    if not header then return end
    local n,size,mode,kind=header:match('^([^ ]+) ([^ ]+) ([^ ]+) (.+)$')
    if n and sizes[size] and (mode=='hand-held' or mode=='stationary') then
        header='The '..n..' is a '..size..' '..mode..' '..kind
    end
    local start=mixed and header or instrument(header)
    if not start then return end
    local lines={start}
    for line in (rest..'.'):gmatch('([^%.]+)%.') do
        local part=G.trim(line)
        lines[#lines+1]=G.music_phrase(part) or part
    end
    return table.concat(lines,'. ')..'.'
end
G.music_job=job
return {music_job=job}
end

