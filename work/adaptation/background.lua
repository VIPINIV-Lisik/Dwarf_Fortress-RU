-- Background, residence and faith on the Adventure character sheet.
return function(G)
local noun_gender={
    ['крепость']=2,['твердыня']=2,['яма']=2,['деревня']=2,['башня']=2,['пещера']=2,['гробница']=2,
    ['селение']=3,['поселение']=3,['убежище']=3,['логово']=3,['кладбище']=3,['подземелье']=3,
    ['город']=1,['городок']=1,['форт']=1,['лагерь']=1,['монастырь']=1,['замок']=1,['рынок']=1,['храм']=1,
    ['руины']=4,['земли']=4,['катакомбы']=4,['ямы']=4,['поля']=4,['пригорки']=4,
}
local function location(s)
    s=s:gsub('^an? ',''):gsub('^the ','')
    local adj,noun=s:match('^([^ ]+) (.+)$')
    if not adj then return s end
    local g=noun_gender[noun] or noun_gender[noun:match('[^ ]+$')] or G.gender[noun]
    if not g then return s end
    return G.agree(adj,g)..' '..noun
end
local jobs={
    ['изготовитель луков']='лучный мастер',['камнерез']='резчик по камню',
    ['зашиватель ран']='специалист по наложению швов',['бумажник']='бумажный мастер',
    ['клерк']='писарь',['торговец']='торговый посредник',['кастратор']='кастратор скота',
}
local function job_name(raw)
    local role,service=raw:match('^(.-)( на службе у правителя по имени .+)$')
    local v=G.lower(role or raw)
    return (jobs[v] or v)..(service or '')
end
-- Key by the canonical noun from the existing 130-sphere dictionary.
-- The same word can be an unrelated adjective in other parts of the game.
local sphere_genitive={
    ['угасание дня']='угасания дня',['рыбы']='рыб',['рыболовство']='рыболовства',['дар убеждения']='дара убеждения',['песни']='песен',
    ['земледелие']='земледелия',['животные']='животных',['искусство']='искусства',
    ['равновесие']='равновесия',['красота']='красоты',['рождение']='рождения',['порча']='порчи',
    ['границы']='границ',['пещеры']='пещер',['хаос']='хаоса',['милосердие']='милосердия',
    ['дети']='детей',['побережья']='побережий',['утешение']='утешения',['отвага']='отваги',
    ['ремёсла']='ремёсел',['творение']='творения',['танец']='танца',['тьма']='тьмы',
    ['рассвет']='рассвета',['день']='дня',['смерть']='смерти',['уродство']='уродства',
    ['порок']='порока',['дисциплина']='дисциплины',['болезни']='болезней',['сны']='снов',
    ['вечерние сумерки']='вечерних сумерек',['долг']='долга',['земля']='земли',['семья']='семьи',
    ['слава']='славы',['судьба']='судьбы',['плодородие']='плодородия',['празднества']='празднеств',
    ['огонь']='огня',['рыба']='рыб',['рыбалка']='рыбалки',['еда']='еды',['прощение']='прощения',
    ['крепости']='крепостей',['свобода']='свободы',['азартные игры']='азартных игр',['игры']='игр',
    ['щедрость']='щедрости',['счастье']='счастья',['исцеление']='исцеления',
    ['гостеприимство']='гостеприимства',['охота']='охоты',['вдохновение']='вдохновения',
    ['ревность']='ревности',['драгоценности']='драгоценностей',['справедливость']='справедливости',
    ['труд']='труда',['озёра']='озёр',['законы']='законов',['ложь']='лжи',['свет']='света',
    ['молния']='молнии',['долголетие']='долголетия',['любовь']='любви',['верность']='верности',
    ['удача']='удачи',['похоть']='похоти',['брак']='брака',['милость']='милости',
    ['металлы']='металлов',['минералы']='минералов',['страдание']='страданий',['туман']='тумана',
    ['луна']='луны',['горы']='гор',['грязь']='грязи',['убийство']='убийства',['музыка']='музыки',
    ['природа']='природы',['ночь']='ночи',['кошмары']='кошмаров',['клятвы']='клятв',
    ['океаны']='океанов',['порядок']='порядка',['живопись']='живописи',['мир']='мира',
    ['убеждение']='убеждения',['растения']='растений',['поэзия']='поэзии',
    ['беременность']='беременности',['дождь']='дождя',['радуги']='радуг',
    ['возрождение']='возрождения',['веселье']='веселья',['месть']='мести',['реки']='рек',
    ['власть']='власти',['слухи']='слухов',['жертвоприношение']='жертвоприношений',['соль']='соли',
    ['учёность']='учёности',['времена года']='времён года',['тишина']='тишины',['небо']='неба',
    ['песня']='песен',['речь']='речи',['звёзды']='звёзд',['бури']='бурь',['сила']='силы',
    ['самоубийство']='самоубийства',['солнце']='солнца',['воровство']='воровства',
    ['рабство']='рабства',['гром']='грома',['пытки']='пыток',['торговля']='торговли',
    ['путники']='путников',['предательство']='предательства',['деревья']='деревьев',
    ['обман']='обмана',['истина']='истины',['сумерки']='сумерек',['доблесть']='доблести',
    ['победа']='победы',['вулканы']='вулканов',['война']='войны',['вода']='воды',
    ['богатство']='богатства',['погода']='погоды',['ветер']='ветра',['мудрость']='мудрости',
    ['письменность']='письменности',['молодость']='молодости',
}
local function domains(s)
    local nouns=G.spheres(s,false)
    local list=G.words(nouns:gsub(' и ',', '),', ')
    for i,nom in ipairs(list) do
        local gen=sphere_genitive[G.lower(nom)]
        if not gen then return nil,nouns end
        list[i]=gen
    end
    return G.list(list),nouns
end
local sect={
    ['сомневающийся']='Вы сомневаетесь в своей вере.',
    ['обыкновенный']='Вы лишь изредка чтите это божество.',
    ['']='Вы чтите своё божество.',
    ['верный']='Вы верно служите своему божеству.',
    ['горячий']='Ваша вера непоколебима.',
    ['ревностный']='Вы ревностно служите своему божеству.',
}
local nature_faith={
    ['сомневающийся']='Вы сомневаетесь в своей вере.',
    ['обыкновенный']='Вы редко обращаетесь к этой силе.',
    ['']='Вы чтите эту силу.',
    ['верный']='Вы преданы этой силе.',
    ['горячий']='Ваша вера непоколебима.',
    ['ревностный']='Вы ревностно служите этой силе.',
}
local divinity={['бог']=true,['богиня']=true,['божество']=true}
local function legend(s)
    local name,form,things=s:match('^(.-), the (.-) of (.+)$')
    if not name then name,form,things=s:match('^(.-), (.-) of (.+)$') end
    if not name then return s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ') end
    local noun=form:match('[^ ]+$')
    local desc=form:sub(1,-#noun-2)
    if not divinity[noun] then noun=form desc='' end
    local guise=''
    if desc~='' then
        if G.cases[desc] then
            guise=' в облике '..G.inflect(desc,2)
        elseif desc:match('ий$') or desc:match('ый$') or desc:match('ой$') then
            local gender=noun=='божество' and 3 or (noun=='богиня' and 2 or 1)
            noun=G.agree(desc,gender)..' '..noun
        else
            guise='. Облик — '..desc
        end
    end
    local gen,spheres=domains(things)
    if gen and gen~='' then return name..', '..noun..' '..gen..guise..'.' end
    local line=name..', '..noun..guise..'.'
    if spheres~='' then line=line..' Сферы влияния — '..spheres..'.' end
    return line
end
local function faith(text)
    local strength,who=text:match('^(.-)поклонник (.+)$')
    if not who then return legend(text) end
    strength=G.trim(strength:gsub('^—',''))
    local name,land=who:match('^(.-), силы, которая пронизывает (.-)%.?$')
    if name then
        local res=name..' — сила, пронизывающая '..land..'.'
        if strength=='горячий' or strength=='сомневающийся' then
            res='Вы почитаете силу по имени '..name..'. Она пронизывает '..land..'.'
        end
        return res..(nature_faith[strength] and ' '..nature_faith[strength] or '')
    end
    local patron,group=who:match('^(.-), и принадлежите к (.-)%.?$')
    local res=legend(patron or who)
    if not res:match('[%.%!%?]$') then res=res..'.' end
    if group then res=res..' Ваша община — «'..group..'».' end
    return 'Ваше божество — '..res..(sect[strength] and ' '..sect[strength] or '')
end
local function background(text,sex)
    local s=G.clean(text)
    local story,belief=s:match('^(.-) *Ваша вера (.+)$')
    s=story or s
    s=s:gsub('Вы только что вступили в должность%. Вы — ','С недавних пор вы — ')
    s=s:gsub('^Your wanderings have led you to ','Странствия привели вас в ')
    s=s:gsub('^You are a newly%-minted ','С недавних пор вы — ')
    -- In the Wanderer path the newcomer may have had to prove
    -- themselves before taking up the profession recorded in the box.
    s=s:gsub('^Вы emerged from the wilds ','You emerged from the wilds ')
    local settled='Вы пришли из диких земель. Теперь вы — '
    local trusted='Вы пришли из диких земель и заслужили уважение местных жителей. Теперь вы — '
    s=s:gsub('^You emerged from the wilds and came to be an? ',settled)
       :gsub('^Вы вышли из глуши, чтобы стать ',settled)
       :gsub('^You emerged from the wilds and managed to prove yourself to the locals%. Now you are finally an? ',trusted)
       :gsub('^Вы вышли из глуши и сумели проявить себя положительно перед местными%. Наконец, вы стали ',trusted)
    s=s:gsub('Теперь вы — (.-) in ',function(job) return 'Теперь вы — '..job_name(job)..' in ' end)
    s=s:gsub('^You are an? ','Вы — '):gsub('^Вы are an? ','Вы — ')
    s=s:gsub('^Вы — (.-) in ',function(job)
        return 'Вы — '..job_name(job)..' in '
    end)
    s=s:gsub(', and you have never strayed far from home%.','. Вы ещё не бывали далеко от родных мест.')
    -- Split off the final clause before location() resolves the gender
    -- of "крепость" or "селение". Only the type belongs before the name.
    s=s:gsub(', и никогда не бывали вдалеке от дома%.','. Вы ещё не бывали далеко от родных мест.')
    s=s:gsub(', и вы никогда не уходили далеко от дома%.','. Вы ещё не бывали далеко от родных мест.')
    s=s:gsub('^Ваши странствия привели вас к ','Странствия привели вас в ')
    s=s:gsub('Странствия привели вас в (.-), an? ([^%.]+)%.',function(name,kind)
        return 'Странствия привели вас в '..G.inflect(location(kind),4)..' '..name..'.'
    end)
    s=s:gsub(' in (.-), an? ([^%.]+)%.',function(name,kind)
        return '. Ваш дом — '..location(kind)..' '..name..'.'
    end)
    s=s:gsub('С недавних пор вы — стражник крепости на службе у правителя по имени (.-)%.','С недавних пор вы служите в крепостной страже. Ваш правитель — %1.')
    s=s:gsub('С недавних пор вы — доверенное лицо на службе у правителя по имени (.-)%.','Вы недавно стали доверенным лицом правителя по имени %1.')
    s=s:gsub('Теперь вы — стражник крепости на службе у правителя по имени (.-)%.','Теперь вы служите в крепостной страже. Ваш правитель — %1.')
    s=s:gsub('Теперь вы — доверенное лицо на службе у правителя по имени (.-)%.','Теперь вы — доверенное лицо правителя по имени %1.')
    s=s:gsub('Судьба зовет!','Судьба зовёт!'):gsub('%. Вы здесь чужак%.','.'..(sex==0 and ' Вы здесь чужая.' or ' Вы здесь чужак.'))
    s=s:gsub(' in the ',' в '):gsub(' in ',' в '):gsub(', an? ([^%.]+)%.',function(kind) return ', '..location(kind)..'.' end)
    s=s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ')
    if belief then s=s..' '..faith(belief) end
    return G.clean(s)
end
local function site(s)
    return G.cap(location(s))
end
local population={
    ['пара сотен']='около 200',['несколько сотен']='несколько сотен',['тысяча']='около 1000',
    ['пара тысяч']='несколько тысяч',['пара десятков']='до нескольких десятков',
    ['несколько десятков']='несколько десятков',['примерно сто']='около 100',
    ['больше сотни']='гораздо больше 100',['несколько']='несколько',
}
local function description(s)
    s=G.clean(s)
    local force,land=s:match('^(.-) %- это сила, которая пронизывает (.-)%.?$')
    if force then return force..' — сила, пронизывающая '..land..'.' end
    local sectname,patron=s:match('^(.-) %- это религия, чьи последователи поклоняются (.+)$')
    if sectname then
        local main,place=patron:match('^(.-)%. They worship at (.-)%.?$')
        if not main then main,place=patron:match('^(.-)%. Они поклоняются в (.-)%.?$') end
        local line='«'..sectname..'». Божество — '..legend(main or patron)
        if place then line=line..' Место поклонения — '..place..'.' end
        return line
    end
    local name,kind,tail=s:match('^(.-) is an? ([^%.]+)%. (.+)$')
    if name then
        local count,group=tail:match('^Здесь жив[её]т (.-) человек и контролируется (.-)%.$')
        if count then
            return name..' — '..location(kind)..'. '..G.cap(population[count] or count)..' жителей. Власть — '..group..'.'
        end
        count=tail:match('^Здесь жив[её]т (.-) человек%.$')
        if count then return name..' — '..location(kind)..'. '..G.cap(population[count] or count)..' жителей.' end
        if tail:find('Никто здесь не жив',1,true) then return name..' — '..location(kind)..'. Здесь никто не живёт.' end
        return name..' — '..location(kind)..'. '..tail
    end
    local who,form,spheres=s:match('^(.-) is the (.-) of (.+)$')
    if who then
        local res=legend(who..', the '..form..' of '..spheres)
        if not who:find(' — ',1,true) then res=res:gsub('^([^,]+), ','%1 — ',1) end
        return res
    end
    return site(s)
end
local function tooltip(a,h,text,paint)
    local box=a.background_desc.text
    if #box==0 or #box>h-31 then return end
    local y=h-6-#box
    local title=G.trim(box[0].value)
    -- The animal-name pass may downcase one word inside a site name
    -- (e.g. Волнистый Леопард). Keep the original proper name from the box.
    if title=='' or G.lower(text(55,y,#title))~=G.lower(title) then return end
    local content={}
    for i,line in ipairs(box) do content[#content+1]=line.value end
    local raw=G.clean(table.concat(content,' '))
    local result=description(raw)
    if not result or raw==result then return end
    local lines=G.wrap(result,26)
    if #lines>#box then return end
    for i=0,#box-1 do
        local old=text(55,y+i,26):gsub(' +$','')
        paint(55,y+i,old,lines[i+1] or ' ')
    end
end
-- English number words and Russian fragments are split across separate
-- lines in the game. Use the site count, never the number of viable homes.
local function territory(raw)
    local name,race,amount,pop=raw:match('^(.-) поселились в указанных выше местах%. Это (.-) цивилизация населяют (.-) местоs? with a (.-)%.$')
    if not name then return end
    local n=tonumber(G.d.num[G.lower(amount)] or amount)
    if not n then return end
    local digit=n%10
    if n%100>=11 and n%100<=14 then digit=0 end
    local few=digit>=2 and digit<=4
    local locations=digit==1 and 'поселение' or few and 'поселения' or 'поселений'
    local verb=few and 'отмечены' or 'отмечено'
    local header=G.cap(G.agree(race,2))..' цивилизация «'..name..'»'
    return {header,'На карте '..verb..' '..n..' '..locations..'.','Население — '..pop..'.'}
end
local function territory_help(w,h,text,paint)
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) or s.mode~=4 then return end
    local box=s.civ_desc.text
    -- A new civilization page can inherit an id with no description.
    -- DF then skips the first hover over that id. Invalidate only an
    -- empty tooltip for a listed civilization, never the selection.
    if #box==0 and s.civ_desc_id>=0 then
        for _,id in ipairs(s.valid_civ_id) do
            if id==s.civ_desc_id then s.civ_desc_id=-1 break end
        end
    end
    if #box<3 or #box>h-15 then return end
    local first=h-7-#box
    local lead=G.trim(box[0].value)
    if lead=='' or G.lower(text(55,first,#lead))~=G.lower(lead) then return end
    local parts={}
    for _,v in ipairs(box) do parts[#parts+1]=v.value end
    local lines=territory(G.clean(table.concat(parts,' ')))
    if not lines then return end
    local width=math.min(65,w-57)
    if #lines[1]>width then
        local wrapped=G.wrap(lines[1],width)
        if #wrapped+2>#box then return end
        local sites,pop=lines[2],lines[3]
        lines=wrapped
        lines[#lines+1]=sites
        lines[#lines+1]=pop
    end
    if #lines<#box then table.insert(lines,#lines-1,' ') end
    for i=0,#box-1 do
        local old=text(55,first+i,width):gsub(' +$','')
        local value=lines[i+1] or ' '
        if old~='' or value~=' ' then paint(55,first+i,old,value,55,i==0 and first or first+#box-1) end
    end
end
-- The wilderness menu uses raw race ids for the rows. The selected
-- race and the one under the mouse can be different.
local function wild_forms(r)
    if r.creature_id=='ELK_MAN' then return 'человек-вапити','человека-вапити' end
    local name=r.name[0]
    return name,G.inflect(name,4)
end
local function wild_help(s,h,raws,text,paint)
    local box=s.race_desc.text
    local id=s.race_desc_index
    if id<0 or id>=#raws or #box==0 or #box>h-15 then return end
    local r=raws[id]
    local first=h-7-#box
    local header={}
    for i,line in ipairs(box) do
        local old=G.trim(line.value)
        if old=='' then break end
        if text(55,first+i,#old)~=old then return end
        header[#header+1]=old
    end
    if not table.concat(header,' '):find(' могут начать в указанных выше местах%.$') then return end
    local _,choice=wild_forms(r)
    local label='Здесь можно начать игру за '..choice..'.'
    if #label<=69 then
        for i,old in ipairs(header) do
            paint(55,first+i-1,old,i==1 and label or ' ')
        end
    end
    if r.creature_id~='ELK_MAN' then return end
    for i=1,#box-1 do
        local old=G.trim(box[i].value)
        if old=='Человек с головой лося.' and text(55,first+i,#old)==old then
            paint(55,first+i,old,'Человек с головой оленя вапити.')
        end
    end
end
local function wilderness(s,h,text,paint)
    local races=s.valid_subrace
    local index=s.selected_subrace
    if index<0 or index>=#races then return end
    local raws=df.global.world.raws.creatures.all
    local id=races[index]
    if id<0 or id>=#raws then return end
    local r=raws[id]
    local _,acc=wild_forms(r)
    local button=text(2,h-3,50):gsub(' +$','')
    if button=='Выбрать '..r.name[0] and #acc<=42 then
        paint(2,h-3,button,'Выбрать '..acc)
    end
    for y=13,h-6,3 do
        local i=s.scroll_position_subrace+(y-13)//3
        if i>=#races then break end
        local k=races[i]
        if k>=0 and k<#raws and raws[k].creature_id=='ELK_MAN' then
            local old=text(10,y,42):gsub(' +$','')
            if old=='Человек-лось' then paint(10,y,old,'Человек-вапити') end
        end
    end
    wild_help(s,h,raws,text,paint)
end
local function civilization(w,h,text,paint)
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) then return end
    if s.mode==2 and w>=125 then return wilderness(s,h,text,paint) end
    local head=text(1,11,45):gsub(' +$','')
    local race,path=head:match('^([^,]+), (.+)$')
    if race=='Человек-лось' and s.chosen_race>=0 then
        local raws=df.global.world.raws.creatures.all
        if s.chosen_race<#raws and raws[s.chosen_race].creature_id=='ELK_MAN' then race='Человек-вапити' end
    end
    if race and (path=='Герой' or path=='Избранник' or path=='Странник') then
        paint(1,11,head,race..' — '..G.lower(path))
    end
    if text(2,h-3,13)=='Выбрать изгой' then
        paint(2,h-3,'Выбрать изгой','Стать чужаком')
    end
    if not race then return end
    territory_help(w,h,text,paint)
    for y=15,h-5,3 do
        local old=text(3,y,47):gsub(' +$','')
        if old=='Изгой' then paint(3,y,old,'Чужак') end
        local civ,alias=old:match('^Из (.-), (.+)$')
        if civ then
            local label=civ..' — «'..alias..'»'
            if #label<=47 then paint(3,y,old,label) end
        end
    end
end
local strength_labels={[1]='шаткая',[18]='слабая',[50]='умеренная',[82]='крепкая',[100]='непоколебимая'}
-- Some proper names look like common item names to the per-tile
-- translator. Restore case only when the text already matches the
-- selected character's own biography, apart from upper/lower case.
local function restore_names(a,h,text,paint)
    local parts={}
    for i,line in ipairs(a.background_text.text) do
        if i>6 then break end
        local expected=G.trim(line.value)
        parts[#parts+1]=expected
        if #expected>0 and #expected<=52 then
            local now=text(0,16+i,#expected)
            if now~=expected and G.lower(now)==G.lower(expected) then paint(0,16+i,now,expected) end
        end
    end
    if a.active_column==1 then return end
    for _,line in ipairs(a.background_desc.text) do parts[#parts+1]=line.value end
    local source=G.clean(table.concat(parts,' '))
    local lower=G.lower(source)
    for y=26,h-(a.active_column==2 and 8 or 7),3 do
        local old=text(2,y,49):gsub(' +$','')
        if #old>2 and old~='Нет' then
            local start=lower:find(G.lower(old),1,true)
            if start then paint(2,y,old,source:sub(start,start+#old-1)) end
        end
    end
end
local function worship(a,h,text,paint)
    for y=26,h-8,3 do
        if text(2,y,4)=='Нет ' then
            local label=text(4,27,5)=='Сила ' and 'Не поклоняться' or 'Без божества'
            paint(2,y,'Нет',label)
        end
    end
    local y=h-7
    if text(2,y,6)~='Верить' or text(16,y,8)~='Сомнение' then return end
    paint(2,y,'Верить','Усилить')
    paint(16,y,'Сомнение','Ослабить')
    local degree=strength_labels[a.worship_strength]
    if degree and text(30,y,21):match('^ +$') then paint(30,y,'','Вера — '..degree,2,23) end
end
-- The home list is drawn separately from the biographical paragraph.
-- Only touch the indented site types, never the place names above them.
local function homes(w,h,text,paint)
    if w<100 or h<36 then return end
    if text(1,9,18)=='Создайте персонажа' then return civilization(w,h,text,paint) end
    if text(2,23,3)~='Дом' or text(10,23,7)~='Занятия' then return end
    local s=dfhack.gui.getCurViewscreen(true)
    if not s or not df.viewscreen_setupadventurest:is_instance(s) then return end
    local index=s.active_sheet_index
    if index<0 or index>=#s.csheet then return end
    local a=s.csheet[index]
    if a.sub_mode~=9 then return end
    restore_names(a,h,text,paint)
    tooltip(a,h,text,paint)
    if a.active_column==2 then return worship(a,h,text,paint) end
    if a.active_column==1 then
        for y=26,h-7,3 do
            local old=text(2,y,46):gsub(' +$','')
            if old~='' then
                local label=G.cap(job_name(old))
                if #label<=46 then paint(2,y,old,label) end
            end
        end
        return
    end
    for y=27,h-5,3 do
        local old=text(4,y,46):gsub(' +$','')
        if old=='' then break end
        local adj,noun=old:match('^([^ ]+ий) (.+)$')
        if adj and (noun_gender[noun] or noun_gender[noun:match('[^ ]+$')]) then
            local label=site(old)
            if label~=old and #label<=46 then paint(4,y,old,label) end
        end
    end
end
return {background_text=background,background_desc=description,legend=legend,site=site,faith=faith,home_list=homes}
end

