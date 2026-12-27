-- The native formatter can leave fragments between two clickable names.
-- Only change words in a matching event. Keep every link and its position.
return function(G)
local function bare(s)
    return (s:gsub('[.,]$',''):gsub('^«(.*)»$','%1'))
end
local function quote(p,last)
    p.new='«'..bare(p.new)..'»'..(last or '')
end
local function shape(p,...)
    if #p~=select('#',...) then return false end
    for i=1,#p do
        local k=select(i,...)
        if k==-1 then
            if p[i].link>=0 then return false end
        elseif k=='artifact' then
            if p[i].kind~=2 and p[i].kind~=3 then return false end
        elseif k~=p[i].kind then return false end
    end
    return true
end
local function ends_in_site(p)
    local v=p[#p-1]
    if v.link<0 and v.new=='in' and p[#p].kind==1 then v.new='в поселении' end
end

local function formation(p)
    if not shape(p,-1,6,-1,7,-1,1) then return end
    if p[3].new=='purchased' and p[5].new=='in' then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='приобрело здание'
        quote(p[4])
        p[5].new='в поселении'
        quote(p[6],'.')
        return
    end
    if (p[3].new=='образуется в' or p[3].new=='образуются в') and (p[5].new=='in' or p[5].new=='е in') then
        -- A prepositional ending may have been written outside the link.
        if p[5].new=='е in' and not p[4].new:find('—$') then p[4].new=p[4].new..'е' end
        p[5].new='в поселении'
    end
end
local numbers={['some hundred']='около сотни', ['dozens of']='десятки', ['a few']='несколько'}
local beings={["night's fists"]='кулаков ночи',["night's warriors"]='воинов ночи'}
local function arrivals(p)
    if not shape(p,-1,4,-1,6,-1,1) or p[3].new~='joined with' or p[5].new~='at' then return end
    local y,group=p[1].new:match('^In (%d+), (.+) from$')
    if not group then return end
    for spec,count in pairs(numbers) do
        if group:sub(1,#spec+1)==spec..' ' then
            local label=group:sub(#spec+2)
            local kind=beings[label]
            local n=label:match('^eyes of (.+)$')
            local who=n and G.generated_owner(n)
            if who then kind='очей '..who end
            if not kind and label:find('^люди%-') then
                local gen=G.inflect(label,2)
                if gen~=label then kind=gen end
            end
            if not kind then return end
            p[1].new='В '..y..' году '..count..' '..kind..' из края'
            quote(p[2])
            p[3].new='присоединились к сообществу'
            quote(p[4])
            p[5].new='в поселении'
            quote(p[6],'.')
            return
        end
    end
end
local outcomes={['and pillaged']='и разграбило поселение',['and took over']='и захватило поселение',
                at='в поселении'}
local function conflict(p)
    if #p<6 or p[1].link>=0 or p[2].kind~=6 or p[3].link>=0 or p[4].kind~=6 or p[5].link>=0 then return end
    local attack=p[3].new=='attacked'
    if not attack and p[3].new~='defeated' then return end
    local i=p[5].new=='of' and 7 or 5
    if i==7 and (not p[8] or p[6].kind~=6 or p[7].link>=0) then return end
    local what=outcomes[p[i].new]
    if not what or p[i+1].kind~=1 then return end
    if attack then
        if p[i].new~='at' or not p[i+4] or p[i+2].kind~=0 or p[i+3].link>=0 or p[i+4].kind~=0
           or p[i+3].new~='led the attack, and the defenders were led by' then return end
        p[i+3].new='командует нападающими, а защитниками командует'
    elseif #p==i+3 and p[i+2].new=='Новое правительство получает имя' and p[i+3].kind==6 then
        quote(p[i+3],'.')
    elseif #p~=i+1 then return end
    p[1].new=p[1].new..' сообщество'
    quote(p[2])
    p[3].new=attack and 'напало на сообщество' or 'одержало победу над сообществом'
    quote(p[4])
    if i==7 then p[5].new='из сообщества' quote(p[6]) end
    p[i].new=what
    quote(p[i+1],'.')
end
local function appointments(p)
    local n=#p
    if n>=4 and p[n].kind==6 and p[n-1].link<0 and p[n-2].kind==0 and
        p[n-1].new=='получает должность «капитан» в guardе of' then
        p[n-1].new='получает должность «'..G.terms.occupation['captain of the guard']..'» в сообществе'
        quote(p[n],'.')
    end
    if shape(p,-1,0,-1,6,-1) then
        local title=p[3].new:match('^received the title of (.+) in$')
        local n=p[5].new:match('^after participating in (%d+) battles%.$')
        if title=='Sergeant' and n then
            p[3].new='получает звание сержанта в ордене'
            p[5].new='после участия в '..n..' сражениях.'
        elseif title=='Spear Adept' and p[5].new=='after attaining sufficient skill with the spear.' then
            p[3].new='получает звание знатока копья в ордене'
            p[5].new='за высокий уровень владения копьём.'
        elseif p[3].new=='of' and p[5].new:find('^силой убеждения добивается введения должности') then
            p[3].new='из сообщества'
        else return end
        quote(p[4])
    elseif shape(p,-1,6,-1,0,-1) and p[3].new=='and sentenced to death»'
       and p[2].new:find('^«[^«»]+$') and p[5].new:find('^осуждают за ') then
        p[2].new=p[2].new..'»'
        p[3].new='судьи приговаривают к смерти'
        p[5].new=p[5].new:gsub('^осуждают ','')
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' then
        local lead,word=p[5].new:match('^символом ([a-z]+)а ([a-z ]+)%.$')
        local post=lead and G.legend_office(lead..' '..word)
        if not post or post:find('[a-zA-Z]') then return end
        quote(p[4])
        p[5].new='знаком должности «'..post..'».'
    end
end
local function groups(p)
    if shape(p,-1,6,-1,6,-1,0) and p[5].new:match('^а? ?under the leadership of$') then
        if p[3].new=='полностью входит в' then
            local many=G.plural_group(p[2].new) or p[2].new:match('^[^ ]+[ыи]е ')
            p[3].new=many and 'полностью входят в состав объединения' or 'полностью входит в состав объединения'
            quote(p[4],'.')
        elseif p[3].new:find('действовать по указке',1,true) then
            p[4].new=p[4].new..(p[5].new:sub(1,1)=='а' and 'а.' or '.')
        else return end
        p[5].new='Руководитель —'
    elseif shape(p,-1,0,-1,6,-1,6,-1,1) and p[3].new=='preached to'
        and p[5].new=='urging love be shown to' and p[7].new=='at' then
        p[3].new='обращается с проповедью к общине'
        quote(p[4])
        p[5].new='и призывает проявить любовь к общине'
        quote(p[6],'.')
        p[7].new='Проповедь звучит в поселении'
    elseif shape(p,-1,6,-1,1,-1) and p[3].new=='declared' and p[5].new=='to be a holy city.' then
        p[1].new=p[1].new..' сообщество'
        quote(p[2])
        p[3].new='объявляет поселение'
        p[5].new='священным городом.'
    elseif shape(p,6,-1,0) then
        local world=p[2].new:match('^— человеческий наёмник группа from (.+) посвященный поклонению$')
        if world then
            p[2].new='— отряд наёмников из числа людей. Их родной мир — «'..world..'». Они почитают божество по имени'
        end
    elseif shape(p,6,-1,6) then
        local lead,world=p[2].new:match('^— (.+) from (.+) связано с$')
        local kind=({['гоблинский разносторонний наёмник компания']='отряд гоблинов-наёмников разного профиля',
                      ['существо наёмник группа']='группа наёмников'})[lead]
        if kind then
            p[2].new='— '..kind..' из мира «'..world..'». Группа связана с сообществом'
            quote(p[3],'.')
        end
    end
end

local function trade(p)
    if #p<5 or p[2].kind~=0 or p[3].link>=0 or p[3].new~='of' or p[4].kind~=6 or p[5].link>=0 then return end
    if not p[5].new:find('торгуя на пути из',1,true) then return end
    p[3].new='из сообщества'
    quote(p[4])
    if p[8] and p[6].kind==1 and p[7].new=='в' and p[8].kind==1 then
        p[5].new=p[5].new:gsub(', торгуя на пути из$',', торгуя на пути из поселения')
        p[7].new='в поселение'
    end
    local q=p[#p]
    if q.link<0 then q.new=q.new:gsub('Товар — железо weapons%.','Товар — железное оружие.') end
end

local function expulsion(s)
    local start,what,place,stop=s:match('^(.-)Изгнание (.-) in (.-)([»%.]*)$')
    if not what or what=='' or place=='' then return end
    local opening=start:match('^«') or ''
    local n=G.trim(start:sub(#opening+1))
    local ordinal=n:match('^(%d+)th$') or n:match('^(%d+)st$') or n:match('^(%d+)nd$') or n:match('^(%d+)rd$')
    if ordinal then n=ordinal..'-е'
    elseif n=='Третий' then n='Третье'
    elseif n~='' and n:match('[ыо]й$') then n=n:sub(1,-3)..'ое'
    elseif n~='' then return end
    local head=n=='' and 'Изгнание' or n..' изгнание'
    return opening..head..' общины "'..what..'" в поселении '..place..stop
end
local victims={
    ['A thousand or more people']='не менее тысячи жителей',
    ['Five hundred or more people']='не менее пятисот жителей',
    ['A hundred or more people']='не менее ста жителей',
    ['Dozens of people']='десятки жителей',['Several people']='нескольких жителей',
    ['Hundreds of people']='сотни жителей',['Thousands of people']='тысячи жителей',
}
local temples={
    ['some sacred sites were desecrated.']='Часть святынь оскверняют.',
    ['several sacred sites were desecrated.']='Несколько святынь оскверняют.',
}
local companions={
    ['dozens of others']='десятки других жителей',['many others']='многие другие жители',
    ['a hundred or more others']='ещё как минимум сто жителей',['some others']='ещё несколько жителей',
    ['several others']='ещё несколько жителей',['hundreds of others']='сотни других жителей',
    ['a thousand or more others']='ещё как минимум тысяча жителей',
    ['five hundred or more others']='ещё как минимум пятьсот жителей',
}
local function persecution(p)
    if #p>=8 and p[2].kind==0 and p[3].new=='of' and p[4].kind==6
       and (p[5].new=='persecuted' or p[5].new=='устраивает гонения на')
       and p[6].kind==6 and (p[7].new=='in' or p[7].new=='в') and p[8].kind==1 then
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='устраивает гонения на общину'
        quote(p[6])
        if p[7].new=='in' then p[7].new='в поселении' end
    end
    local first
    for i,a in ipairs(p) do
        if a.kind==11 and a.new:find('Изгнание ',1,true) then a.new=expulsion(a.new) or a.new end
        if a.kind==11 then
            a.new=a.new:gsub('Тролль Rampage in ([^»]+)','набег тролля на поселение %1')
            a.new=a.new:gsub('«Кража of ([^«»]+) at ([^«»]+)»','«Кража артефакта %1 в поселении %2»')
        end
        if a.link<0 and (a.new=='устраивает гонения на' or a.new=='устраивает гонения на общину') then first=i+4 end
    end
    if not first or not p[first] then return end
    local last=p[#p]
    if last.link>=0 then return end
    local shrine
    if #p>=first+2 and p[#p-1].kind==7 and (last.new=='was destroyed along with several smaller sacred sites.'
           or last.new=='разрушают вместе с несколькими меньшими святынями.') then
        shrine=p[#p-1]
        last=p[#p-2]
    end
    if last.link>=0 then return end
    local s=last.new
    local extra=''
    for en,ru in pairs(temples) do
        local suffix=' and '..en
        if s:sub(-#suffix)==suffix then
            extra=' '..ru
            s=s:sub(1,-#suffix-1)..'.'
            break
        end
    end
    if shrine then s=s:gsub(' and$','.') end
    local group=s:match('^(.+) were expelled%.$')
    local others=s:match('^was expelled with (.+)%.$')
    if p[first].kind==0 and others and companions[others] then
        p[first-1].new=p[first-1].new..' Среди изгнанников —'
        last.new='и '..companions[others]..'.'..extra
    elseif p[first].kind==0 and p[first].new:find("'s$") and s=='property was confiscated.' then
        p[first].new=p[first].new:sub(1,-3)..'.'
        p[first-1].new=p[first-1].new..' Имущество конфискуют. Владелец —'
        last.new=G.trim(extra)
    elseif group and victims[group] then
        last.new='Изгоняют '..victims[group]..'.'..extra
    elseif s=='Most property was confiscated.' then last.new='Большую часть имущества конфискуют.'..extra
    elseif p[first].kind==0 and (s=='were expelled.' or s=='was expelled.' or group=='и others' or group=='и some others') then
        p[first-1].new=p[first-1].new..' Среди изгнанников —'
        p[first].new=G.uncap(p[first].new)
        local suffix=group=='и others' and 'и другие жители.' or group=='и some others' and 'и ещё несколько жителей.'
        if suffix then last.new=suffix..extra
        else
            local pos=shrine and #p-3 or #p-1
            p[pos].new=p[pos].new..'.'
            last.new=G.trim(extra)
        end
    else return end
    if shrine then
        quote(shrine)
        p[#p].new='разрушают вместе с несколькими меньшими святынями.'
    end
end

local seasons={spring='весны',summer='лета',autumn='осени',winter='зимы'}
local periods={early='начале',mid='середине',late='конце'}
local function story(p)
    if not shape(p,-1,6,-1,1,-1) or not p[5].new:find('^в рамках события ') then return end
    local start,region,phase,season,year=p[3].new:match('^(рассказыва[ею]т историю .+) в (.+) году в ([a-z]+)е? ([a-z]+) of (%d+) in$')
    if not start or not periods[phase] or not seasons[season] or region:find('[a-zA-Z«»]') then return end
    p[3].new=start..' в краю «'..region..'» в '..periods[phase]..' '..seasons[season]..' '..year..
        '-го года. Рассказ звучит в поселении'
end
local function festival(p)
    if #p>=4 and p[2].kind==6 and p[3].link<0 and p[4].kind==1 then
        local lead,word,part,place=p[3].new:match('^(устраива[ею]т состязание по метанию) %(([a-z]+) ([a-z ]+)%)( в.*)$')
        if not lead then
            lead,word,part,place=p[3].new:match('^(устраива[ею]т состязание по метанию) ([a-z]+) ([a-z ]+)( в.*)$')
        end
        local component=part and G.music_part(part)
        if lead and component and component.gen then
            -- A stringed keyboard instrument has a case around its strings.
            local gen=part=='case' and 'корпуса' or component.gen
            p[3].new=lead..' '..gen..' инструмента '..G.quoted_instrument(word)..place
        end
        return story(p)
    end
    if #p<6 or p[2].kind~=1 or p[4].kind~=6 or p[5].link>=0 or p[6].kind~=0 then return end
    local s=p[5].new
    -- An earlier formatter can close the work's title on the next linked
    -- name, or include one final feature of the procession in the quotes.
    local function close_title(text)
        return (text:gsub('(исполнение «[^«»]+), ([a-z ]+)», изображения божества по имени$',function(title,item)
            if G.d.feat[item] then return title..'», '..G.d.feat[item]..', изображения божества по имени' end
        end))
    end
    if s:find('изображения божества по имени$') then
        p[5].new=close_title(s)
        return
    end
    if not s:find('images of$',1) then return end
    if #p==6 and p[6].new:sub(-2)=='».' and s:find('«[^«»]+, banners and images of$') then
        p[5].new=s:gsub(', banners and images of$','», знамёна и изображения божества по имени')
        p[6].new=p[6].new:sub(1,-3)..'.'
    elseif #p==7 and p[6].new:match('»,?$') and s:find('«[^«»]+, images of$') then
        p[5].new=close_title(s:gsub(', images of$','», изображения божества по имени'))
        p[6].new=p[6].new:gsub('»(,?)$','%1')
    elseif #p==6 and s:find('The event featured banners, criers in front, candles, costumes and images of$') then
        p[5].new=s:gsub('The event featured .+$','Впереди идут глашатаи. Участники в праздничных костюмах несут знамёна, свечи и изображения божества по имени')
    elseif #p==6 and s:find('The event featured incense burning, an order of precedence, banners and images of$',1) then
        p[5].new=s:gsub('The event featured .+$','Участники идут по старшинству, воскуряют благовония, несут знамёна и изображения божества по имени')
    elseif #p==7 and s:find('The event featured the sacrifice of предметs, storytelling, candles, images of$',1)
         and p[7].new=='banners, costumes and incense burning.' then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, рассказывают истории и зажигают свечи. В обряде используют изображения божества по имени')
        p[7].new='знамёна и костюмы. Воскуряют благовония.'
    elseif #p==7 and s:find('The event featured the sacrifice of предметs, images of$')
         and p[7].new=='candles, incense burning and banners.' then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, несут изображения божества по имени')
        p[7].new='зажигают свечи, воскуряют благовония и поднимают знамёна.'
    elseif #p==6 and s:find('The event featured the sacrifice of предметs, storytelling, banners, candles and images of$') then
        p[5].new=s:gsub('The event featured .+$','Участники приносят дары, рассказывают истории, зажигают свечи и несут знамёна и изображения божества по имени')
    elseif #p==7 and p[7].link<0 and p[6].new:find(',$') then
        local prefix,first=s:match('^(.-)The event featured (.-), images of$')
        local before=first and G.festival_program(first,true)
        local after=before and G.festival_program((p[7].new:gsub('%.$','')))
        if after and not after:find('[a-zA-Z]') then
            p[5].new=prefix..'В программе — '..before..', изображения божества по имени'
            p[7].new=after..'.'
        end
    end
end

local construction={
    ['had a dungeon constructed within']='приказывает устроить темницу в здании',
    ['had the fortifications improved of']='приказывает укрепить сооружение',
    ['had a gated courtyard added to']='приказывает пристроить двор с воротами к зданию',
    ['had a feast hall added to']='приказывает пристроить пиршественный зал к зданию',
    purchased='покупает здание',profaned='оскверняет святыню',disturbed='нарушает покой погребённых в усыпальнице',
}
local function buildings(p)
    if shape(p,7,-1,1) and (p[2].new=='was канализация in' or p[2].new=='is канализация in') then
        quote(p[1])
        p[2].new=p[2].new:sub(1,3)=='was' and '— бывшая канализация в поселении' or '— канализация в поселении'
    elseif shape(p,-1,0,-1,7,-1,1) then
        local s=p[3].new
        if construction[s] and p[5].new=='in' then
            p[3].new=construction[s]
            quote(p[4])
            ends_in_site(p)
        elseif s=='had a dungeon возводит «within' and p[5].new=='в' then
            p[3].new='приказывает построить темницу в здании'
            p[4].new='«'..p[4].new
        end
    elseif shape(p,-1,0,-1,7,-1,1,-1,0) and (p[3].new=='purchased' or p[3].new=='inherited')
           and p[5].new=='in' and p[7].new=='formerly owned by' then
        p[3].new=G.terms.clause[p[3].new]
        quote(p[4])
        p[5].new='в поселении'
        p[6].new=p[6].new..'.'
        p[7].new='Прежний владелец —'
    elseif shape(p,-1,6,-1,6,-1,7,-1,1) and p[3].new=='of' and p[5].new=='rebuilt' and p[7].new=='in' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='восстанавливает здание'
        quote(p[6])
        ends_in_site(p)
    end
end

local function artifacts(p)
    if shape(p,-1,0,-1,'artifact',-1,7,-1,1) and p[3].new=='viewed' and p[5].new=='in' and p[7].new=='in' then
        p[3].new='осматривает артефакт'
        quote(p[4])
        p[5].new='в здании'
        quote(p[6])
        ends_in_site(p)
    elseif shape(p,-1,'artifact',-1,6,-1,0) and p[3].new=='was offered to' and p[5].new=='by' then
        quote(p[2])
        p[3].new='преподносят в дар сообществу'
        quote(p[4],'.')
        p[5].new='Даритель —'
    elseif shape(p,-1,'artifact',-1,0,-1,6,-1,0) and p[3].new=='was offered to' and p[5].new=='of' and p[7].new=='by' then
        quote(p[2])
        p[3].new='преподносят в дар. Получатель —'
        p[5].new='из сообщества'
        quote(p[6],'.')
        p[7].new='Даритель —'
    elseif shape(p,-1,'artifact',-1,1,-1,0) and p[3].new=='was confiscated from' and p[5].new=='by' then
        quote(p[2])
        p[3].new='конфискуют в поселении'
        p[4].new=p[4].new..'.'
        p[5].new='Конфискацию проводит'
    elseif shape(p,-1,'artifact',-1,6) then
        local role=p[3].new:match('^was made a symbol of the (.+) by$')
        if role then
            p[3].new='становится знаком должности «'..G.legend_office(role)..'» в сообществе'
            quote(p[2])
            quote(p[4],'.')
        elseif p[3].new=='was claimed by' then
            quote(p[2])
            p[3].new='объявляет своей собственностью сообщество'
            quote(p[4],'.')
        end
    elseif shape(p,-1,'artifact',-1,0,-1,7,-1,1) and p[3].new=='was recovered by' and p[5].new=='from' and p[7].new=='in' then
        quote(p[2])
        p[3].new='возвращает'
        p[5].new='из здания'
        quote(p[6])
        ends_in_site(p)
    end
end

local sanctity={
    ['as the item was a favorite possession']='Это любимая вещь того, в чью честь назван предмет.',
    ['by preserving a part of the body']='Для этого сохраняют часть останков.',
}
local function dedicated(p)
    local i
    if shape(p,-1,'artifact',-1,0,-1,0,-1,1) and p[3].new=='получает имя от' then i=5
    elseif shape(p,-1,'artifact',-1,1,-1,0,-1,0,-1) and p[3].new=='received its name in' and p[5].new=='from' then i=7
    else return end
    if p[i].new~='in order to sanctify' then return end
    local why=sanctity[p[i+2].new:gsub(' в$',''):gsub('%.$','')]
    if not why then return end
    quote(p[2])
    if i==7 then
        p[3].new='получает своё имя в поселении'
        p[4].new=p[4].new..'.'
        p[5].new='Имя даёт'
    end
    p[i-1].new=bare(p[i-1].new)..'.'
    p[i].new='Так чтят память о персонаже'
    quote(p[i+1],'.')
    p[i+2].new=why..(i==5 and ' Это происходит в' or '')
end
local function owners(p)
    if shape(p,-1,6,-1,3,-1,7,-1,1,-1,6,-1,7,-1,1) and p[5].new=='from' and p[7].new=='in'
          and p[9].new=='of' and p[11].new=='keeping it within' and p[13].new=='in' then
        local action=p[3].new:gsub('^made a copy of, original$','made a copy of the original')
        if action~='made a copy of the original' and action~='acquired a copy of' then return end
        p[1].new=p[1].new..' сообщество'
        p[3].new=G.terms.clause[action]
        p[5].new='из здания'
        p[7].new='в поселении'
        p[9].new='сообщества'
        p[11].new=G.terms.clause[p[11].new]
        p[13].new='в поселении'
        for i=2,14,2 do quote(p[i],(i==10 or i==14) and '.' or '') end
    elseif shape(p,-1,0,-1,'artifact',-1,7,-1,1,-1) and p[3].new=='вывозит' and p[5].new=='из'
        and p[7].new=='in' and p[9].new:find('^как добычу%.') then
        quote(p[4])
        p[7].new='в поселении'
        quote(p[8])
    elseif shape(p,-1,'artifact',-1,6) and p[3].new:find('^was made a symbol of an? .+ by$') then
        local role,place=p[3].new:match('^was made a symbol of an? (.-), (.+) by$')
        if not role or (role..place):find('[a-zA-Z]') then return end
        quote(p[2])
        p[3].new='становится знаком должности «'..role..'» в поселении «'..place..'». Такое решение принимает сообщество'
        quote(p[4],'.')
    elseif shape(p,-1,'artifact',-1,6,-1,1) and p[3].new=='was destroyed by' and p[5].new=='in' then
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='уничтожен членами сообщества'
        quote(p[4])
        p[5].new='в поселении'
        quote(p[6],'.')
    elseif shape(p,-1,'artifact',-1,0) and p[3].new=='was claimed by' then
        quote(p[2])
        p[3].new='объявляет своей собственностью'
    elseif shape(p,-1,'artifact',-1,1) and p[3].new=='was lost in дом in' then
        quote(p[2])
        p[3].new='теряется в доме в поселении'
    elseif shape(p,-1,'artifact',-1,1,-1,0,-1,0) and p[3].new=='was recovered from'
       and p[5].new=='by' and p[7].new=='after murdering' then
        quote(p[2])
        p[3].new='возвращают из поселения'
        p[4].new=p[4].new..'.'
        p[5].new='Артефакт возвращает'
        p[6].new=p[6].new..'.'
        p[7].new='Этому предшествует убийство от руки того же персонажа. Жертва —'
    elseif shape(p,-1,0,-1,0,-1,'artifact',-1,1) and p[5].new=='получает' then
        local family=p[3].new:match('^as an heirloom of the (.+) family after the death of$')
        if not family then return end
        p[3].new='наследует семейную реликвию рода «'..family..'». Умирает'
        p[4].new=p[4].new..'.'
        p[5].new='Речь идёт об артефакте'
        quote(p[6])
    elseif #p>=6 and (p[2].kind==2 or p[2].kind==3) and p[3].new=='was acquired in' and p[4].kind==1
        and p[5].new=='by' and p[6].kind==0 then
        local authority=#p==8 and p[7].new=='as a symbol of authority within' and p[8].kind==6
        local family=#p==8 and p[8].kind==0 and p[7].new:match('^as an heirloom of the (.+) family after the death of$')
        if #p~=6 and not authority and not family then return end
        quote(p[2])
        p[3].new='обретает нового владельца в поселении'
        p[4].new=p[4].new..'.'
        p[5].new='Владельцем становится'
        if authority then
            p[6].new=p[6].new..'.'
            p[7].new='Предмет служит знаком власти в сообществе'
            quote(p[8],'.')
        elseif family then
            p[6].new=p[6].new..'.'
            p[7].new='Семейная реликвия рода «'..family..'» переходит по наследству. Прежний владелец умирает. Это'
        end
    end
end
local function engraving(p)
    for i,word in ipairs(p) do
        if word.link<0 then
            local s=word.new
            local b,c,d,e,f,tail=table.unpack(p,i+1,i+6)
            if s:find('Работа относится к the foundation of$') and tail and b.kind==1 and c.new=='by' and f.kind==6
                and d.kind==6 and e.new=='of' then
                word.new=s:gsub('Работа относится к the foundation of$','Сюжет — основание поселения')
                quote(b,'.')
                c.new='Его основывает община'
                quote(d)
                e.new='из сообщества'
                quote(f)
                tail.new=tail.new:gsub('^in (%d+)%.','в %1 году.')
            elseif s:find('Работа относится к the acceptance of$') and e and b.kind==0 and c.new=='as a member of' and d.kind==6 then
                word.new=s:gsub('Работа относится к the acceptance of$','На изображении показано, как')
                c.new='вступает в сообщество'
                quote(d)
                e.new=e.new:gsub('^in (%d+)%.','в %1 году.')
            elseif s:find('Работа относится к by$') and c and b.kind==6 and c.link<0 then
                local year,victim,site=c.new:match('^in (%d+) в течение The Похищение of the (.-) at (.-)%.$')
                if year and not (victim..site):find('[a-zA-Z]') then
                    word.new=s:gsub('Работа относится к by$','Изображено похищение, которое совершает сообщество')
                    quote(b)
                    c.new='в '..year..' году в поселении «'..site..'». Жертва — '..victim..'.'
                end
            end
        end
    end
end

-- The same animal and people names also occur as personal names. Only
-- infer the divine aspect inside the group's introductory paragraph.
local faith={
    ['бог']={'бога','его'},['богиня']={'богиню','её'},['божество']={'божество','его'},
}
local function weapon_training(line)
    if not line then return end
    local arms={}
    for token in line:gsub(', and the ',', the '):gsub(' and the ',', the '):gmatch('[^,]+') do
        local weapon=G.trim(token):gsub('^the ','')
        local form=G.inflect(weapon,5)
        if form==weapon or form:find('[a-zA-Z]') then return end
        arms[#arms+1]=form
    end
    if #arms==0 then return end
    local list=#arms==1 and arms[1] or table.concat(arms,', ',1,#arms-1)..' и '..arms[#arms]
    return 'Наёмники совершенствуют навыки владения '..list..'.'
end
local function order(p,s)
    local race,kind,tail=s:match('^— ([^ ]+) (.-) from (.+)$')
    local people=race and G.d.peoples[race]
    if not people then return end
    local society
    if kind=='наёмник порядок' or kind=='разносторонний наёмник порядок' then
        society='орден наёмников'
    elseif kind=='разносторонний наёмник компания' then society='отряд наёмников'
    else return end
    if kind:find('^разносторонний') then society=society..' широкого профиля' end
    local function origin(home)
        return '— '..society..' из числа '..people..' в мире «'..home..'».'
    end
    if #p==2 then
        local world,arms=tail:match('^(.+) посвященный мастерству the (.+)%.$')
        if arms then
            local training=weapon_training(arms)
            if not training then return end
            p[2].new=origin(world)..' '..training
        elseif tail:find('%.$') and not tail:find('[a-zA-Z]') then p[2].new=origin(bare(tail))
        else return end
    elseif #p==3 or #p==4 then
        local worship=p[3].kind==0 and tail:match('^(.+) посвященный поклонению$')
        local ally=p[3].kind==6 and tail:match('^(.+) связано с$')
        if not (worship or ally) then return end
        if #p==4 then
            if p[4].link>=0 then return end
            local training=weapon_training(p[4].new:match('^и посвященный мастерству the (.+)%.$'))
            if not training then return end
            p[4].new=training
        end
        if worship then
            p[2].new=origin(worship)..' Наёмники поклоняются божеству по имени'
            p[3].new=bare(p[3].new)..'.'
        else
            local group=society:find('^отряд') and 'Отряд' or 'Орден'
            p[2].new=origin(ally)..' '..group..' связан с общиной'
            quote(p[3],'.')
        end
    else return end
    return true
end
local function affiliation(p)
    if not p[1] or p[1].kind~=6 or not p[2] or p[2].link>=0 then return end
    local s=p[2].new
    if s:find(' наёмник ',1,true) and order(p,s) then return end
    if shape(p,6,-1,0,-1) then
        local race,world=s:match('^— ([^ ]+) религия (.+) сплочены поклонением$')
        local people=race and G.d.peoples[race]
        local animal,form,things=p[4].new:match('^an? (.-) ([^ ]+) of (.+)%.$')
        local god=faith[form]
        if people and god and G.cases[animal] then
            local spheres=G.spheres(things,false)
            if spheres=='' or spheres:find('[a-zA-Z]') then return end
            local many=spheres:find(', ',1,true) or spheres:find(' и ',1,true)
            p[2].new='— религиозная община '..people..' в мире «'..world..'». Здесь почитают '..god[1]..' по имени'
            p[3].new=p[3].new:gsub(',$','')
            p[4].new='в облике '..G.inflect(animal,2)..'. '..(many and 'Сферы ' or 'Сфера ')..god[2]..' влияния — '..spheres..'.'
            return
        end
    end
    if #p==2 then
        local race,world=s:match('^— ([^ ]+) сборище оборванцев (.+)%.$')
        if race and G.d.peoples[race] then
            p[2].new='— община '..G.d.peoples[race]..'-изгоев в мире «'..world..'».'
            return
        end
        local kind,home=s:match('^— (.+) из (.+)%.$')
        if kind=='труппа' or kind=='торговая компания' then
            p[2].new='— '..kind..' в мире «'..home..'».'
            return
        end
    end
    local guild=s:match('^— чеканщик гильдия from (.+)%.$')
    if #p==2 and guild then
        p[2].new='— гильдия чеканщиков в мире «'..guild..'».'
        return
    end
    if #p<3 then return end
    local race,world=s:match('^— ([^ ]+) наёмник порядок from (.+) посвященный поклонению$')
    if race and G.d.peoples[race] and shape(p,6,-1,0,-1) then
        local arms=p[4].new:match('^и известен их использование в the (.+)%.$')
        if arms then
            p[2].new='— орден наёмников из числа '..G.d.peoples[race]..' в мире «'..world..'». Члены ордена поклоняются божеству по имени'
            p[3].new=bare(p[3].new)..'.'
            p[4].new='Их излюбленное оружие — '..arms:gsub(' and the ',' и ')..'.'
        end
    end
end
local function scouts(p)
    if #p<6 or p[2].kind~=6 or p[3].link>=0 or not p[3].new:find('^напада[ею]т на') then return end
    for i=5,#p do
        local word=p[i]
        if word.link<0 and p[i-1].kind==6 then
            local lead=p[i-2]
            local side,tail=word.new:match('^were hired as scouts by the ([a-z]+)%.(.*)$')
            local who=side=='attackers' and 'нападающие' or side=='defenders' and 'защитники'
            if who and lead.new:sub(-1)=='.' then
                quote(p[i-1])
                word.new='— отряд, который '..who..' нанимают '..G.terms.clause['as scouts.']..tail
            elseif word.new:match('^as scouts ?%.$') and lead.new:find('нанимают$') then
                word.new=G.terms.clause['as scouts.']
            end
        end
    end
end

function G.annals(parts,journal)
    -- "Became the master of" also denotes an office in an organisation.
    -- Its link is type 6. An apprentice is a historical figure (type 0).
    if shape(parts,-1,0,-1,6) and parts[3].new=='становится наставником' then
        parts[3].new='становится главой'
        return
    end
    local needed=#parts>=6 and parts[2].kind==0 and parts[3].link<0 and parts[3].new:find('коррумпир',1,true)
    if not needed then
        for _,a in ipairs(parts) do
            if a.new:find('[a-zA-Z]') then needed=true break end
        end
    end
    if not needed then
        if #parts==2 and parts[1].kind==6 then affiliation(parts) end
        return G.career(parts,journal)
    end
    -- Moving punctuation onto the preceding link can leave an empty
    -- non-link slot. Omit it only from the matching view, never from the box.
    local p={}
    for _,a in ipairs(parts) do
        if a.link<0 then a.new=G.trim(a.new) end
        if a.link>=0 or a.new~='' then p[#p+1]=a end
    end
    if #p==0 then return end
    if shape(p,0,-1) then
        local born,died=p[2].new:match('^b%. (%d+) d%. (%d+)$')
        if born then
            p[2].new='род. '..born..', ум. '..died
            p[1].new=p[1].new:gsub('^зомби ([^ ,]+),$',function(animal)
                if G.cases[animal] and not animal:find('-',1,true) then return animal..'-зомби,' end
            end)
            return
        end
    end
    if shape(p,-1,0,-1) and (p[3].new=='возвращается в unknown lands.' or p[3].new=='returned to unknown lands.') then
        p[3].new=G.terms.clause['returned to unknown lands.']
        return
    end
    if shape(p,-1,0,-1) and p[1].new=='Предмет это шедеврального исполнения изображение of' then
        local material=p[3].new:match('^in (.+)%.$')
        if material and not material:find('[a-zA-Z]') then
            p[1].new='На предмете — искусно выполненное изображение. На нём'
            p[2].new=bare(p[2].new)..'.'
            p[3].new='Изображение вырезано из '..G.gen(material)..'.'
        end
    end
    affiliation(p)
    appointments(p)
    arrivals(p)
    conflict(p)
    scouts(p)
    if shape(p,-1,'artifact',-1,0) and p[3].new=='was made a family heirloom by' then
        quote(p[2])
        p[3].new=G.terms.clause['was made a family heirloom by']
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' and p[5].new=='символом самого возвышенного cloutа.' then
        quote(p[4])
        p[5].new='знаком должности «'..G.legend_office('most exalted clout')..'».'
    elseif shape(p,-1,6,-1,'artifact',-1) and p[3].new=='делает' and p[5].new=='символом absoluteа hedge.' then
        quote(p[4])
        p[5].new='знаком должности «'..G.legend_office('absolute hedge')..'».'
    elseif shape(p,-1,3,-1,0) and p[3].new=='was created by' then
        p[1].new=p[1].new..' появляется произведение'
        quote(p[2],'.')
        p[3].new=G.terms.clause['was created by']
    elseif shape(p,-1,0,-1,6) and (p[3].new=='laid a series of oppressive edicts upon'
            or p[3].new=='lifted numerous oppressive laws from') then
        p[3].new=G.terms.clause[p[3].new]
        quote(p[4],'.')
    end
    G.career(p,journal)
    G.long_history(p,journal,shape,quote,bare)
    formation(p)
    groups(p)
    trade(p)
    persecution(p)
    festival(p)
    buildings(p)
    artifacts(p)
    dedicated(p)
    owners(p)
    engraving(p)
end
end
