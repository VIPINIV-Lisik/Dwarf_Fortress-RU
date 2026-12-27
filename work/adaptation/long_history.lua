-- Very long site histories may arrive with translated names but English
-- event syntax. Work on one exact paragraph shape, in the existing link order.
return function(G)
local function actor(j,p,index,caption)
    local name,female
    if j then name,female=j:linked_person(p,index) end
    if name then
        p.new=name..(p.new:match('[.,]$') or '')
        return true,female
    end
    if caption then p.new='«'..p.new:gsub('[.,]$','')..'»'..(p.new:match('[.,]$') or '') end
end
local function site(j,p,enter)
    return (j and j:linked_site(p,enter)) or (enter and 'поселение' or 'поселении')
end
local function job(n)
    local title=G.uncap(G.legend_office(n))
    if title:find('[a-zA-Z]') then return end
    local ins=G.inflect(title,5)
    if ins~=title then return ins end
end
-- Titles of nobility and offices point at an organisation. A profession
-- change points at a settlement and has at most two occupation labels.
local not_work={['преступник']=true,['паломник']=true,['монах']=true,['пророк']=true}
local titles={}
for _,title in pairs(G.terms.occupation) do titles[title]=true end
-- Both the text fallback and the event renderer use these same forms.
-- An unknown profession must never be replaced with a different occupation.
local function job_form(n,k,female)
    if not n then return end
    local title=female and G.feminine_job[n] or n
    local text=G.inflect(title,k)
    if text~=title then return text end
end
function G.past_career(old,new,female)
    local was=job_form(old,new and not not_work[old] and 2 or 5,female)
    local now=job_form(new,5,female)
    if (old and not was) or (new and not now) then return end
    local became=female and 'стала ' or 'стал '
    if not old then return now and became..now end
    local stopped=female and 'перестала ' or 'перестал '
    if not new then return stopped..(not_work[old] and 'быть ' or 'работать ')..was end
    local left=not_work[old] and stopped..'быть ' or (female and 'оставила работу ' or 'оставил работу ')
    return left..was..' и '..became..now
end
function G.career(p,j)
    if (#p~=4 and not (#p==5 and p[5].link<0 and p[5].new=='')) or p[1].link>=0 or
        p[2].kind~=0 or p[3].link>=0 or p[4].kind~=1 then return end
    local s=p[3].new
    local new=s:match('^получает титул «([^«»]+)» в$') or s:match('^получает должность «([^«»]+)» в$')
    local old=s:match('^оставляет должность «([^«»]+)» в$')
    if not new and not old then old,new=s:match('^меняет занятие «([^«»]+)» на «([^«»]+)» в$') end
    local raw=not old and not new
    if raw then
        old,new=s:match('^gave up being an? (.+) to become an? (.+) in$')
        new=new or s:match('^became an? (.+) in$')
        old=old or s:match('^stopped being an? (.+) in$')
    end
    if not old and not new then return end
    old=old and (G.terms.occupation[old] or G.uncap(old))
    new=new and (G.terms.occupation[new] or G.uncap(new))
    if not raw and ((new and not titles[new]) or (old and not titles[old])) then return end
    if (old and old:find('[a-zA-Z]')) or (new and new:find('[a-zA-Z]')) then return end
    local name,female
    if j then name,female=j:linked_person(p[2],1) end
    local was,now=job_form(old,new and 2 or 5,female),job_form(new,5,female)
    if (old and not was) or (new and not now) then return end
    local fmt=G.terms.career
    local pattern
    if old and not_work[old] then
        was=job_form(old,5,female)
        if not was then return end
        pattern=new and 'перестаёт быть {1} и становится {2} в' or 'перестаёт быть {1} в'
    elseif old and new then pattern=fmt['gave up being a {1} to become a {2} in']
    elseif old then pattern=fmt['stopped being a {1} in']
    else pattern=fmt['became a {1} in'] end
    if not pattern then return end
    p[3].new=pattern:gsub('{1}',was or now):gsub('{2}',now or '')
    local place=j and j.located and p[3].new:find(' в$') and j:located(p[4],false)
    if place then p[3].new=p[3].new:gsub('в$',place)
    elseif raw then p[3].new=p[3].new..' '..site(j,p[4]) end
    p[3].poet=not old and new=='поэт'
    p[3].career=(old or '')..'>'..(new or '')
    if name then p[2].new=name end
end
local living={
    ['settled in']='поселяется в ',['purchased дом in']='покупает дом в ',
    ['inherited дом in']='наследует дом в ',['took up residence in']='поселяется в ',
}
local departures={visited='посещает ',['returned to']='возвращается в ',['moved to']='переезжает в ',['fled to']='бежит в '}
local visits={['to gather information.']=', чтобы собрать сведения.',['on a pilgrimage.']='во время паломничества.'}
local profession={
    ['baby-snatcher']='похищать детей',['mercenary']='служить наёмником',
}
local function occupations(p,j,shape,quote,bare)
    local s=p[3].new
    if shape(p,-1,0,-1,1) then
        local role=profession[s:match('^decided to become an? (.-), operating out of$')]
        if living[s] then p[3].new=living[s]..site(j,p[4])
        elseif departures[s] then p[3].new=departures[s]..site(j,p[4],true)
        elseif role then p[3].new='решает '..role..'. Базой для этого служит поселение'
        else return end
    elseif shape(p,-1,0,-1,1,-1) then
        local how=p[5].new
        if s=='visited' and visits[how] then
            p[3].new='посещает '..site(j,p[4],true)
            if visits[how]:sub(1,1)==',' then p[4].new=bare(p[4].new)..',' end
            p[5].new=visits[how]:gsub('^, ','')
        elseif s=='moved to study in' and how=='in order to be with the master.' then
            p[3].new='переезжает учиться в'
            p[4].new=bare(p[4].new)..','
            p[5].new='чтобы быть рядом с наставником.'
        elseif (s=='moved to' or s=='moved to study in') and how=='in order to pursue scholarship.' then
            p[3].new='переезжает в'
            p[4].new=bare(p[4].new)..','
            p[5].new='чтобы заняться наукой.'
        else return end
    elseif shape(p,-1,0,-1,1,-1,0) and (living[s] or s=='покупает дом в' or s=='наследует дом в')
       and (p[5].new=='formerly owned by' or p[5].new=='е formerly owned by') then
        if p[5].new=='е formerly owned by' then p[4].new=p[4].new..'е' end
        if living[s] then p[3].new=living[s]..site(j,p[4]) end
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Прежний владелец —'
        actor(j,p[6],1)
    elseif shape(p,-1,0,-1,7,-1,1) and p[5].new=='in' and (s=='started working at' or s=='stopped working at' or s=='prayed inside') then
        p[3].new=s=='prayed inside' and 'молится в здании' or (s=='started working at' and 'начинает' or 'перестаёт')..' работать в заведении'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    elseif shape(p,-1,0,-1,7,-1,6,-1,1) and p[5].new=='of' and p[7].new=='in' then
        local verb=({['ruled from']='правит из здания',['stopped ruling from']='перестаёт править из здания',['took up residence in']='поселяется в здании',
            ['moved out of']='покидает здание'})[s]
        if not verb then return end
        p[3].new=verb
        quote(p[4])
        p[5].new='общины'
        quote(p[6])
        p[7].new='в '..site(j,p[8])
    elseif shape(p,-1,0,-1,6) then
        local office=s:match('^began embezzling funds as an? (.+) of$')
        if not office then return end
        p[3].new='начинает присваивать деньги, занимая должность «'..G.legend_office(office)..'» в сообществе'
        quote(p[4],'.')
    else return end
    actor(j,p[2],1)
end

local function combat(p,j,shape,quote,bare)
    local s=p[3].new
    if shape(p,-1,0,-1,1) and s:find('^was struck down by an? .+ in$') then
        local species=s:match('^was struck down by an? (.+) in$')
        p[3].new='погибает в бою. Убийца — '..G.english_label(species)..'. Это происходит в '..site(j,p[4])
    elseif shape(p,-1,0,-1,0,-1,2,-1,1) and s=='was struck down by' and p[5].new=='with' and p[7].new=='in' then
        p[3].new='погибает в бою. Убийца —'
        actor(j,p[4],1)
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Орудие убийства —'
        quote(p[6],'.')
        p[7].new='Это происходит в '..site(j,p[8])
    elseif shape(p,-1,0,-1,0) then
        if s=='attacked' then
            p[3].new=actor(j,p[4],4) and 'нападает на' or 'совершает нападение. Цель —'
        elseif s=='confronted' then
            p[3].new=actor(j,p[4],5) and 'вступает в противоборство с' or 'вступает в противоборство. Противник —'
        elseif s=='got into a brawl with' then
            p[3].new=actor(j,p[4],5) and 'затевает драку с' or 'ввязывается в драку. Противник —'
        elseif s=='happened upon' then
            p[3].new=actor(j,p[4],4) and 'случайно встречает' or 'встречает случайного прохожего. Это'
        elseif s=='ambushed' or s=='surprised' or s=='cornered' then
            local method=({ambushed='нападает из засады на',surprised='застаёт врасплох',cornered='загоняет в угол'})[s]
            p[3].new=actor(j,p[4],4) and method or method..' свою цель. Цель —'
        elseif s=='formed a grudge against' then
            p[3].new=actor(j,p[4],4) and 'затаивает обиду на' or 'затаивает обиду. Обидчик —'
        elseif s=='fought with and subdued' then
            p[3].new=actor(j,p[4],4) and 'одолевает в бою' or 'одерживает победу в бою. Противник —'
        else
            local body,wound=s:match('^(.+) was (.+ by)$')
            local verb=G.terms.wound[wound]
            if not verb or not p[2].new:find("'s$") then return end
            p[2].new=p[2].new:sub(1,-3)
            if actor(j,p[2],3) then
                p[3].new=verb..' '..G.inflect(body,4)
            else
                p[3].new='получает травму. '..G.cap(verb)..' '..G.inflect(body,4)
            end
            actor(j,p[4],1)
            return
        end
    elseif shape(p,-1,0,-1,0,-1) then
        local tail=p[5].new
        if s=='fought with' and tail=='While defeated, the latter escaped unscathed.' then
            local direct,female=actor(j,p[4],5)
            if direct then
                p[3].new='сражается с'
                p[5].new=female and 'Она терпит поражение, но уходит невредимой.' or 'Он терпит поражение, но уходит невредимым.'
            else
                p[3].new='вступает в бой. Противник —'
                p[5].new='Противник терпит поражение, но уходит невредимым.'
            end
        elseif s=='managed to escape from' and tail=="'s onslaught." then
            if actor(j,p[4],2) then
                p[3].new='спасается от натиска'
            else p[3].new='спасается бегством. Преследователь —' end
            p[4].new=p[4].new..'.'
            p[5].new=''
        else return end
    elseif shape(p,-1,0,-1,0,-1,1) then
        local tail=p[5].new
        local disguise=s:match('^(.-)formed a false friendship with$')
        local other=tail:match('^(.-)in order to extract information in$')
        if disguise and other then
            if actor(j,p[4],5) then p[3].new=disguise..'изображает дружбу с'
            else p[3].new=disguise..'притворяется другом. Цель обмана —' end
            if other~='' then
                p[4].new=bare(p[4].new)..','
                p[5].new=other:gsub(', $','.')..' Цель — выведать сведения в '..site(j,p[6])
            elseif p[3].new:find('дружбу с$',1) then
                p[4].new=p[4].new..','
                p[5].new='чтобы выведать сведения в '..site(j,p[6])
            else
                p[4].new=p[4].new..'.'
                p[5].new='Замысел — выведать сведения в '..site(j,p[6])
            end
        elseif s=='was reunited with' and tail=='in' then
            p[3].new=actor(j,p[4],5) and 'воссоединяется с' or 'вновь встречает давнего знакомого. Это'
            p[5].new='в '..site(j,p[6])
        elseif tail=='in' and (s=='was murdered by' or s=='was struck down by' or s=='devoured' or s=='was beheaded by'
            or s=='was shot and killed by' or s=='was hacked to pieces by') then
            if s=='devoured' then
                p[3].new=actor(j,p[4],4) and 'пожирает' or 'пожирает добычу. Жертва —'
            elseif s=='was struck down by' then
                p[3].new=actor(j,p[4],2) and 'погибает от руки' or 'погибает в бою. Убийца —'
            elseif s=='was shot and killed by' then
                p[3].new=actor(j,p[4],2) and 'гибнет от выстрела' or 'гибнет от выстрела. Стрелок —'
            elseif s=='was hacked to pieces by' then
                p[3].new='погибает под рубящими ударами. Убийца —'
                actor(j,p[4],1)
            elseif s=='was beheaded by' then
                p[3].new='лишается головы. Убийца —'
                actor(j,p[4],1)
            else
                if actor(j,p[4],2) then p[3].new='гибнет от руки'
                else p[3].new='становится жертвой убийства. Убийца —' end
            end
            if p[3].new:sub(-1)=='—' then
                p[4].new=p[4].new..'.'
                p[5].new='Это происходит в '..site(j,p[6])
            else p[5].new='в '..site(j,p[6]) end
        else return end
    elseif shape(p,-1,0,-1,1,-1,0) and s=='was abducted from' and p[5].new=='by' then
        if actor(j,p[2],4) then p[3].new='похищают из поселения'
        else p[3].new='становится жертвой похищения из поселения' end
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Похититель —'
        actor(j,p[6],1)
        return
    elseif shape(p,-1,0,-1,6,-1,1) and p[5].new=='in' then
        local prey=s:match('^devoured an? (.+) of$')
        if not prey then return end
        local food=G.inflect(prey,4)
        p[3].new='пожирает '..food..' из общины'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    elseif shape(p,-1,0,-1,0,-1,1,-1) and s=='was denied an apprenticeship under'
        and p[5].new=='in' and p[7].new=='as the latter prefers to work alone.' then
        if actor(j,p[4],2) then p[3].new='получает отказ в ученичестве от'
        else p[3].new='получает отказ в ученичестве. Отказывает' end
        p[5].new='в '..site(j,p[6])
        p[6].new=bare(p[6].new)..'.'
        p[7].new='Причина отказа — желание работать в одиночку.'
    else return end
    actor(j,p[2],1)
end

local shows={
    ['a ceremony']='проводит обряд',['a procession']='устраивает шествие',
    ['a story recital']='устраивает чтение рассказов',['a wrestling competition']='устраивает состязание по борьбе',
    ['a foot race']='устраивает забег',['a throwing competition']='устраивает состязание по метанию',
}
local function show(s)
    if shows[s] then return shows[s] end
    local act=s:match('^a competition involving (.+)$')
    if act then return 'устраивает состязание по исполнению произведения «'..act..'»' end
    local name=s:match('^a performance of (.+)$')
    if name then return 'исполняет «'..name..'»' end
    name=s:match('^a recital of (.+)$')
    if name then return 'устраивает чтение произведения «'..name..'»' end
    name=s:match('^an? (.+) throwing competition$')
    if name then return 'устраивает состязание по метанию '..G.inflect(name,2) end
end
local function attraction(s)
    if G.d.feat[s] then return G.d.feat[s] end
    local name=s:match('^a performance of (.+)$')
    if name then return 'исполнение «'..name..'»' end
    name=s:match('^a recital of (.+)$')
    if name then return 'чтение произведения «'..name..'»' end
    if s=='images of' then return 'изображения божества по имени' end
end
local function program(line,continues)
    local list={}
    for part in line:gsub(' and ', ', '):gmatch('[^,]+') do
        local v=attraction(G.trim(part))
        if not v then return end
        list[#list+1]=v
    end
    if #list<2 then return list[1] end
    if continues then return table.concat(list,', ') end
    return table.concat(list,', ',1,#list-1)..' и '..list[#list]
end
G.festival_program=program
local function details(t)
    local route=''
    local origin,dest,rest=t:match('^ It started at (.-) and ended at (.-)%.(.*)$')
    if origin then
        route=' Шествие начинается у здания «'..origin..'» и заканчивается у здания «'..dest..'».'
        t=rest
    else
        origin,rest=t:match('^ It started at (.-) and returned there after following its route%.(.*)$')
        if origin then
            route=' Шествие начинается у здания «'..origin..'» и, пройдя весь путь, возвращается туда же.'
            t=rest
        end
    end
    if t=='' then return route end
    if t==' Competing were' then return ' Участники —' end
    local n=t:match('^ There were (%d+) competitors%.$')
    if n then return ' Число участников — '..n..'.' end
    n=t:match('^ There were (%d+) competitors including$')
    if n then return ' Число участников — '..n..'. Среди них —' end
    local list,stop=t:match('^ The event featured (.-)(%.?)$')
    local rendered=list and program(list)
    if rendered then return route..' В программе — '..rendered..stop end
end
local function celebration(p,j,shape,quote,bare)
    if #p<5 or p[2].kind~=6 or p[4].kind~=1 or p[5].link>=0 then return end
    local s=p[3].new:match('^held (.+) in$')
    local event,extra=p[5].new:match('^as part of (.-)%.(.*)$')
    if not s or not event then return end
    local name,more=show(s),details(extra)
    if not name or not more then return end
    local last=p[#p]
    if last.link<0 and last.new=='was the victor.' and p[#p-1].kind==0 then
        last.new='одерживает победу.'
        actor(j,p[#p-1],1)
        for i=6,#p-2 do
            if p[i].kind==0 then actor(j,p[i],1) end
        end
    elseif #p==7 and last.link<0 and p[6].kind==0 and more:find('изображения божества по имени$') then
        local endlist=program(last.new:gsub('%.$',''):gsub('^и ',''))
        if not endlist then return end
        last.new=(last.new:find('^и ') and 'и ' or '')..endlist..'.'
        more=more:gsub(' и изображения божества',', изображения божества')
    elseif #p~=5 and not (#p==6 and p[6].kind==0) then return end
    p[3].new=name..' в '..site(j,p[4])
    p[5].new='на празднике «'..event..'».'..more
end

local trade={
    ['did well']='получает прибыль',['made a fortune']='наживает состояние',
    ['did poorly']='терпит убытки',['lost a fortune']='теряет целое состояние',
    ['broke even']='остаётся при своих',
}
local function business(p,j,shape,quote,bare)
    local s=p[3].new
    if shape(p,-1,0,-1,6,-1,1,-1,1) and s=='of' and p[7].new=='to' then
        local profit,item=p[5].new:match('^(.-) trading (.+) from$')
        if not trade[profit] then return end
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new=trade[profit]..', торгуя на пути из поселения'
        p[7].new='в '..site(j,p[8],true)
        p[8].new=bare(p[8].new)..'. Товар — '..item..'.'
    elseif shape(p,-1,0,-1,1,-1,1) and p[5].new=='to' then
        local profit,item=s:match('^(.-) trading (.+) from$')
        if not trade[profit] then return end
        p[3].new=trade[profit]..', торгуя на пути из поселения'
        p[5].new='в '..site(j,p[6],true)
        p[6].new=bare(p[6].new)..'. Товар — '..item..'.'
    elseif (shape(p,-1,0,-1,1,-1,7) or (shape(p,-1,0,-1,1,-1,7,-1) and p[7].new=='и went into debt.')) and p[5].new=='at' then
        local result=trade[s:match('^(.-) gambling in$')]
        if not result then return end
        p[3].new=result..' за азартной игрой в '..site(j,p[4])
        p[5].new='в заведении'
        quote(p[6],#p==7 and '' or '.')
        if #p==7 then p[7].new='и влезает в долги.' end
    elseif shape(p,-1,6,-1,7,-1,1) and p[5].new=='in' then
        local verb=({constructed='возводит здание',['formed in']='образуется в здании',['moved to']='переезжает в здание'})[s]
        if not verb then return end
        p[3].new=verb
        quote(p[4])
        p[5].new='в '..site(j,p[6])
        return
    elseif shape(p,-1,6,-1,1) and s=='formed in' then
        p[3].new='образуется в '..site(j,p[4])
        return
    elseif shape(p,-1,6,-1,6,-1,7,-1,1) and s=='of' and p[5].new=='constructed' and p[7].new=='in' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='возводит здание'
        quote(p[6])
        p[7].new='в '..site(j,p[8])
        return
    elseif shape(p,-1,0,-1,6,-1,7,-1,1) and s=='formed' and p[5].new=='in' and p[7].new=='in' then
        p[3].new='основывает сообщество'
        quote(p[4])
        p[5].new='в здании'
        quote(p[6])
        p[7].new='в '..site(j,p[8])
    elseif shape(p,-1,0,-1,6,-1,1) and s=='recruited монахs into' and p[5].new=='in' then
        p[3].new='привлекает монахов в общину'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    elseif shape(p,-1,0,-1,6,-1,6,-1,1) and s=='preached to' and p[5].new=='inveighing against' and p[7].new=='at' then
        p[3].new='обращается с проповедью к общине'
        quote(p[4])
        p[5].new='и обличает общину'
        quote(p[6],'.')
        p[7].new='Проповедь звучит в '..site(j,p[8])
    else return end
    actor(j,p[2],1)
end
local function theft(p,j,shape,quote,bare)
    local s=p[3].new
    if shape(p,-1,'artifact',-1,1,-1,0,-1,0) and s=='was recovered from'
       and p[5].new=='by' and p[7].new=='after defeating' then
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        p[3].new='возвращают из поселения'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Его возвращает'
        actor(j,p[6],1)
        p[6].new=bare(p[6].new)..'.'
        p[7].new='В предшествующей схватке терпит поражение'
        actor(j,p[8],1)
        return
    end
    if (#p==7 or #p==9) and (s=='was confiscated from' or s=='was looted from') then
        local building=shape(p,-1,'artifact',-1,7,-1,1,-1,0,-1) and p[5].new=='in'
        if not (building or shape(p,-1,'artifact',-1,1,-1,0,-1)) then return end
        local town=building and 6 or 4
        local action,place=p[town+3].new:match('^during The (.+) of (.+)%.$')
        if p[town+1].new~='by' or bare(p[town].new)~=place then return end
        local cause=({['Разрушение']='разрушения', ['Мародёрство']='разграбления'})[action]
        local order=action:match('^([^ ]+) Мародёрство$')
        if order and G.d.ordf[order] then cause=G.uncap(G.inflect(order,2))..' разграбления' end
        if not cause then return end
        local seize=s=='was confiscated from'
        p[1].new=p[1].new..' артефакт'
        quote(p[2])
        local at='в '..site(j,p[town])
        p[3].new=(seize and 'конфискуют ' or 'уносят ')..(building and 'из здания' or at)
        if building then quote(p[4]) p[5].new=at end
        p[town].new=bare(p[town].new)..'.'
        p[town+1].new=seize and 'Конфискацию проводит' or 'Добычу забирает'
        actor(j,p[town+2],1)
        p[town+2].new=bare(p[town+2].new)..'.'
        p[town+3].new='Это происходит во время '..cause..' поселения.'
        return
    end
    if shape(p,-1,'artifact',-1,0,-1,0) and s=='was offered to' and p[5].new=='by' then
        quote(p[2])
        if actor(j,p[4],3) then p[3].new='предлагают в дар'
        else p[3].new='предлагают в дар. Получатель —' end
        p[4].new=p[4].new..'.'
        p[5].new='Даритель —'
        actor(j,p[6],1)
    elseif shape(p,-1,'artifact',-1,7,-1,1,-1,0) and s=='was stolen from' and p[5].new=='in' and p[7].new=='by' then
        quote(p[2])
        p[3].new='похищают из здания'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
        p[6].new=p[6].new..'.'
        p[7].new='Вор —'
        actor(j,p[8],1)
    elseif shape(p,-1,'artifact',-1,1,-1,0) and s=='was found in' and p[5].new=='by' then
        quote(p[2])
        p[3].new=G.terms.clause[s]..' '..site(j,p[4])
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Находку делает'
        actor(j,p[6],1)
    elseif shape(p,-1,'artifact',-1,1,-1,0) and s=='was stolen from' and p[5].new=='by' then
        quote(p[2])
        p[3].new='похищают из поселения'
        p[4].new=p[4].new..'.'
        p[5].new='Вор —'
        actor(j,p[6],1)
    elseif shape(p,-1,'artifact',-1,1,-1,0,-1,0) and p[7].new=='after defeating'
           and ((s=='was looted from' and p[5].new=='by') or (s=='received its name in' and p[5].new=='from')) then
        quote(p[2])
        p[3].new=G.terms.clause[s]..' '..(s=='was looted from' and 'поселения' or site(j,p[4]))
        p[4].new=bare(p[4].new)..'.'
        p[5].new=s=='was looted from' and 'Добычу забирает' or 'Имя даёт'
        actor(j,p[6],1)
        if actor(j,p[8],5) then p[7].new=G.terms.clause['after defeating']
        else
            p[6].new=bare(p[6].new)..'.'
            p[7].new='Этому предшествует победа в бою. Поверженный противник —'
        end
    elseif shape(p,-1,'artifact',-1,1,-1,0,-1,0) and s=='was looted from' and p[5].new=='by' and p[7].new=='after murdering' then
        quote(p[2])
        p[3].new='забирают в качестве добычи из поселения'
        p[4].new=p[4].new..'.'
        p[5].new='Грабитель —'
        actor(j,p[6],1)
        p[6].new=p[6].new..'.'
        p[7].new=actor(j,p[8],4) and 'Перед этим грабитель убивает' or 'Перед этим грабитель совершает убийство. Жертва —'
    elseif s=='plotted to steal' and (shape(p,-1,0,-1,'artifact',-1,0) or shape(p,-1,0,-1,'artifact',-1,0,-1,0)
        or shape(p,-1,0,-1,'artifact',-1,0,-1)) then
        if p[5].new=='under the influence of' and (#p==6 or (#p==8 and p[7].new=='via')) then
            p[5].new=actor(j,p[6],2) and 'под влиянием' or 'по наущению сообщника. Подстрекатель —'
        elseif p[5].new=='approached by' and p[7] and p[7].new==('to handle the matter directly or through another party'..(#p==7 and '.' or ' via')) then
            p[5].new='по чужой просьбе. С просьбой совершить кражу лично или через посредника обращается'
            actor(j,p[6],1)
            if #p==7 then p[6].new=p[6].new..'.' p[7].new='' end
        else return end
        p[3].new='замышляет похитить артефакт'
        quote(p[4])
        actor(j,p[2],1)
        if #p==8 then
            p[6].new=p[6].new..'.'
            p[7].new='Посредник —'
            actor(j,p[8],1)
        end
    end
end
local function road(p,j,shape,quote,bare)
    local n=#p
    if n<4 or p[1].link>=0 or p[2].kind~=0 or (p[n].kind~=1 and p[n].kind~=4) or p[n-1].link>=0 then return end
    local last=p[n-1].new
    if n==4 and (last=='and others совершает путешествие в' or last=='and others возвращается в') then
        p[3].new=last:find('возвращается') and 'и другие возвращаются в ' or 'и другие отправляются в '
    elseif n>=6 and (last=='made a journey to' or last=='returned to') then
        for i=2,n-2 do
            if p[i].kind~=0 and not (p[i].link<0 and (p[i].new=='и' or p[i].new==',')) then return end
        end
        p[n-1].new=last=='returned to' and 'возвращаются в ' or 'отправляются в '
    else return end
    if p[n].kind==4 then
        p[n-1].new=p[n-1].new..'край'
        quote(p[n],'.')
    else
        p[n-1].new=p[n-1].new..site(j,p[n],true)
    end
    for i=2,n-2 do if p[i].kind==0 then actor(j,p[i],1) end end
end
local function dated(s)
    local key,year,tail=s:match('^In (the [a-z ]+) of (%d+), (.+)$')
    if key and G.d.when[key] then return G.d.when[key]..' '..year..' года',tail end
    year,tail=s:match('^In (%d+), (.+)$')
    if year then return 'В '..year..' году',tail end
end
local function turning(p,j,shape,quote,bare)
    local s=p[3].new
    local first,tail=dated(p[1].new)
    if shape(p,-1,0,-1,1) or shape(p,-1,0,-1,1,-1) then
        if s=='performed horrible experiments in' and #p==4 then
            actor(j,p[2],1)
            p[3].new=G.terms.clause[s]..' в '..site(j,p[4])
        elseif G.terms.sentence[s] and #p==4 then
            if not actor(j,p[2],4) then
                p[1].new=p[1].new..' приговор приводят в исполнение. Осуждённое существо —'
                p[2].new=bare(p[2].new)..'.'
                p[3].new='Его '..G.terms.sentence[s]..' '..site(j,p[4])
            else p[3].new=G.terms.sentence[s]..' '..site(j,p[4]) end
        elseif G.terms.mood[s] and s:find(' in$') then
            local extra=p[5] and G.terms.mood[p[5].new]
            if p[5] and not extra then return end
            actor(j,p[2],1)
            p[3].new=G.terms.mood[s]..' в '..site(j,p[4])
            if p[5] then p[5].new=extra end
        elseif first and s=='in' and tail:match('^.+ was created by$') then
            local name=tail:match('^(.+) was created by$')
            p[1].new=first..' появляется произведение «'..G.booktitle(name)..'». Автор —'
            actor(j,p[2],1)
            p[2].new=bare(p[2].new)..'.'
            p[3].new='Место создания —'
        end
    elseif shape(p,-1,0,-1,0,-1,1) then
        if G.terms.execution[s] and p[5].new=='in' then
            -- The victim precedes the executioner. Keep that order for
            -- the two distinct links even without an inflectable name.
            if actor(j,p[2],4) then p[3].new=G.terms.execution[s]
            else
                p[1].new=p[1].new..' гибнет'
                p[2].new=bare(p[2].new)..'.'
                p[3].new='Жертву '..G.terms.execution[s]
            end
            actor(j,p[4],1)
            p[5].new='в '..site(j,p[6])
        elseif s=='bit' and p[5].new:find('^passing on the .+ monster curse in$') then
            local what=G.terms.curse[p[5].new:match('^passing on the (.+) in$')]
            if not what then return end
            actor(j,p[2],1)
            if actor(j,p[4],4) then
                p[3].new='кусает'
                p[4].new=bare(p[4].new)..','
                p[5].new='передавая '..what..' в '..site(j,p[6])
            else
                p[3].new='наносит укус. Жертва —'
                p[4].new=bare(p[4].new)..'.'
                p[5].new='Через укус передаётся '..what..' в '..site(j,p[6])
            end
        elseif s=='cursed' then
            local form=p[5].new:match('^to assume the form of an? (.+) every full moon in$')
            local body=form and G.terms.curse[form]
            local fate=body and 'Отныне в каждое полнолуние жертва превращается в '..body..'.'
                or p[5].new=='to prowl the night in search of blood in' and G.terms.clause[p[5].new]
            if not fate then return end
            actor(j,p[2],1)
            if actor(j,p[4],4) then p[3].new='проклинает'
            else p[3].new='налагает проклятие. Жертва —' end
            p[4].new=bare(p[4].new)..'.'
            p[5].new='Это происходит в '..site(j,p[6])
            p[6].new=bare(p[6].new)..'. '..fate
        elseif s=='и' and p[5].new=='became friends due to a shared interest in chemistry after a scholarly lecture in' then
            p[5].new='после научной лекции становятся друзьями благодаря общему увлечению химией. Лекция проходит в '..site(j,p[6])
        elseif s=='was animated by' and p[5].new=='in' and tail=='the body of' then
            if actor(j,p[2],2) then
                p[1].new=first..' тело'
                p[3].new='оживляет'
            else
                p[1].new=first..' оживает мертвец —'
                p[2].new=bare(p[2].new)..'.'
                p[3].new='Тело оживляет'
            end
            actor(j,p[4],1)
            p[5].new='в '..site(j,p[6])
        elseif s:find('^восстаёт из мёртвых в облике «[^«»]+»%. Вечный покой нарушает$') then
            p[3].new=s:gsub('«([^«»]+)»',function(kind)
                if G.terms.role[kind] then return G.terms.role[kind][2] end
            end)
        elseif s=='was disturbed from eternal rest by' and p[5].new:find('^as an? .+ in$') then
            local what=p[5].new:match('^as an? (.+) in$')
            actor(j,p[2],1)
            local form=G.terms.role[what]
            p[3].new='восстаёт из мёртвых в облике '..(form and form[2] or '«'..what..'»')..'. Вечный покой нарушает'
            actor(j,p[4],1)
            p[5].new='в '..site(j,p[6])
        elseif s=='кусает' and p[5].new:find('^передавая проклятие .+ in$') then
            local which=p[5].new:match('^передавая проклятие (.+) in$')
            if not actor(j,p[4],4) then
                p[3].new='наносит укус. Жертва —'
                p[4].new=bare(p[4].new)..'.'
                p[5].new='Через укус передаётся проклятие '..which..' в '..site(j,p[6])
            else
                p[5].new='передавая проклятие '..which..' в '..site(j,p[6])
            end
            actor(j,p[2],1)
        elseif s=='проклинает' and (p[5].new=='in' or p[5].new=='— отныне тот рыщет в ночи в поисках крови in') then
            local blood=p[5].new~='in'
            if not actor(j,p[4],4) then
                p[3].new='налагает проклятие. Жертва —'
                p[4].new=bare(p[4].new)..'.'
                p[5].new='Это происходит в '..site(j,p[6])
            else p[5].new='в '..site(j,p[6]) end
            if blood then p[6].new=p[6].new..' Отныне жертва рыщет по ночам в поисках крови.' end
        end
    elseif shape(p,-1,0,-1,0,-1) then
        if s=='infected' and p[5].new=='with a contagious ghoulish condition.' then
            actor(j,p[2],1)
            if actor(j,p[4],3) then
                p[3].new='передаёт'
                p[5].new='болезнь вурдалаков.'
            else
                p[3].new='становится источником заражения.'
                p[4].new=G.cap(p[4].new)
                p[5].new='подхватывает болезнь вурдалаков.'
            end
        elseif s=='taught' and p[5].new=='the secrets of life and death.' then
            actor(j,p[2],1)
            local secret=G.uncap(G.terms.inscription['The secrets of life and death'])
            if actor(j,p[4],4) then
                p[3].new='посвящает'
                p[5].new='в '..secret..'.'
            else
                p[3].new='проводит урок.'
                p[4].new=G.cap(p[4].new)
                p[5].new='постигает '..secret..'.'
            end
        elseif s=='и' and p[5].new=='developed an athletic rivalry.' then
            p[5].new=G.terms.clause[p[5].new]
        elseif s=='eventually prevailed and' and p[5].new=='was forced to make a hasty escape.' then
            p[3].new=G.terms.clause[s]
            p[5].new=actor(j,p[4],3) and G.terms.clause[p[5].new] or 'обращается в поспешное бегство.'
        end
    elseif shape(p,-1,0,-1,0,-1,0,-1,1) and s=='was reunited with' and p[5].new=='и' and p[7].new=='in' then
        local a,b=p[4].new,p[6].new
        if actor(j,p[4],5) and actor(j,p[6],5) then p[3].new='воссоединяется с'
        else
            p[4].new,p[6].new=a,b
            p[3].new='вновь встречает двух знакомых. Это'
        end
        p[6].new=p[6].new..'.'
        p[7].new='Встреча происходит в '..site(j,p[8])
        actor(j,p[2],1)
    elseif shape(p,-1,0,-1,1,-1,7) and s=='was entombed in' and p[5].new=='within' then
        if not actor(j,p[2],4) then p[1].new=p[1].new..' тело покойного —' p[2].new=p[2].new..' —' end
        p[3].new='погребают в '..site(j,p[4])
        p[5].new='в усыпальнице'
        quote(p[6],'.')
    end
end

local function writing(p,j,shape,quote,bare)
    if not (shape(p,-1,0,-1,1,-1,0) or shape(p,-1,0,-1,1,-1,0,-1,0)) then return end
    local why=p[5].new
    local stamp,lead=dated(p[1].new)
    local title=lead and lead:match('^(.+) was created by$')
    if title and p[3].new=='in' and why=='in order to glorify' and (#p==6 or G.terms.clause[p[7].new]) then
        p[1].new=stamp
        p[3].new='создаёт произведение «'..G.booktitle(title)..'» в '..site(j,p[4])
        actor(j,p[2],1)
        p[4].new=bare(p[4].new)..','
        p[5].new='чтобы прославить божество по имени'
        if #p==8 then
            p[6].new=bare(p[6].new)..'.'
            p[7].new=p[7].new=='after praying to' and 'Этому предшествовала молитва божеству по имени' or 'Этому предшествовал сон о божестве по имени'
        end
        return
    end
    if why=='in order to glorify' and p[3].new=='Место написания —' then
        local stamp,work=p[1].new:match('^(.-) появляется сочинение «(.+)»%. Автор —$')
        if not stamp or (#p==8 and not G.terms.clause[p[7].new]) then return end
        p[1].new=stamp
        p[2].new=bare(p[2].new)
        actor(j,p[2],1)
        p[3].new='пишет в '..site(j,p[4])
        p[5].new='сочинение «'..G.booktitle(work):gsub('[«»]','"')..'», чтобы прославить божество по имени'
    elseif why=='(order to glorify' and p[3].new:find('^создаёт .+ в$') then
        if #p==8 and not G.terms.clause[p[7].new] then return end
        p[5].new='(в честь божества по имени'
    else return end
    if #p==8 then
        p[7].new=G.terms.clause[p[7].new]
        if why=='in order to glorify' then
            p[6].new=bare(p[6].new)..'.'
            p[7].new=(p[7].new:find('молитвы') and 'Этому предшествовала молитва божеству по имени' or 'Этому предшествовал сон о божестве по имени')
        else p[6].new=bare(p[6].new)..',' end
    end
end
local traded={weapons='оружие',tables='столы',beds='кровати',footwear='обувь',chairs='стулья',shields='щиты',cabinets='шкафы',helmets='шлемы'}
local function goods(line)
    if line:find(' crafts.',1,true) then return G.trade_goods(line) end
    local start,base,thing=line:match('^(.-Товар — )(.+) ([a-z]+)%.$')
    if not start or not traded[thing] then return line end
    if thing=='weapons' and base=='железо' then return start..'железное оружие.' end
    if thing=='helmets' and base=='железо' then return start..'железные шлемы.' end
    local material=G.inflect(base,2)
    if material~=base then return start..traded[thing]..' из '..material..'.' end
    return start..traded[thing]..'. Материал — '..base..'.'
end
local function community(p,j,shape,quote,bare)
    local s=p[3].new
    if shape(p,-1,6,-1,1) and s=='became the primary criminal organization in' then
        p[3].new='становится главной преступной организацией в '..site(j,p[4])
    elseif shape(p,-1,6,-1,6,-1,1) and s=='of' and p[5].new=='founded' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='основывает поселение'
    elseif shape(p,-1,6,-1,6,-1,1,-1,1) and s=='of' and p[7].new=='и' then
        local name=p[5].new:match('^finished the construction of (.+) connecting$')
        if not name then return end
        local part,whole=name:match('^(.-) as a part of (.+)$')
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        if part then name=part..'» на дороге «'..whole end
        p[5].new='завершает строительство объекта «'..name..'». Путь соединяет поселения'
    elseif shape(p,-1,6,-1,1,-1,6,-1,1,-1) and s=='of' and p[5].new=='и' and p[7].new=='of' then
        local reason=G.terms.dispute[p[9].new:gsub('rights%-of%-way','rights of way'):match('^became embroiled in a dispute over (.+)%.$')]
        if not reason then return end
        p[1].new=p[1].new..' общины'
        quote(p[2])
        p[3].new='из поселения'
        quote(p[6])
        p[7].new='из поселения'
        p[9].new='вступают в спор из-за '..reason..'.'
    elseif shape(p,-1,0,-1,4,-1,'artifact') and s=='in' and p[5].new=='возвращает' then
        actor(j,p[2],1)
        p[3].new='в краю'
        quote(p[4])
    elseif shape(p,-1,0,-1,1,-1,'artifact') and s=='in' and p[5].new=='возвращает' then
        p[3].new='в '..site(j,p[4])
    elseif shape(p,-1,'artifact',-1,0,-1,1) and s=='was recovered by' and p[5].new=='in' then
        quote(p[2])
        p[3].new='возвращает'
        p[5].new='в '..site(j,p[6])
        actor(j,p[4],1)
    elseif shape(p,-1,0,-1,6,-1,'artifact',-1,1) and s=='as a symbol of authority within' and p[5].new=='получает' then
        p[3].new='в знак власти в сообществе'
        quote(p[4])
    elseif shape(p,-1,0,-1,0,-1,6,-1,1) and s=='sold' and p[5].new=='to' and p[7].new=='in' then
        actor(j,p[2],1)
        if actor(j,p[4],4) then p[3].new='продаёт'
        else p[3].new='продаёт в рабство. Жертва —' end
        p[4].new=p[4].new..'.'
        p[5].new='Покупатель — сообщество'
        quote(p[6])
        p[7].new='в '..site(j,p[8])
    elseif shape(p,-1,0,-1,0,-1,1,-1,0,-1) and s=='was denied an apprenticeship under'
        and p[5].new=='in' and p[7].new=='due to' and p[9].new=='jealousy.' and p[8].new:find("'s$") then
        actor(j,p[2],1)
        p[3].new=actor(j,p[4],2) and 'получает отказ в ученичестве от' or 'получает отказ в ученичестве. Отказывает'
        p[5].new='в '..site(j,p[6])
        p[6].new=p[6].new..'.'
        p[8].new=p[8].new:sub(1,-3)
        p[7].new=actor(j,p[8],2) and 'Причина — ревность' or 'Причиной становится ревность. Ревнует'
        p[8].new=p[8].new..'.'
        p[9].new=''
    end
end

local function storydate(s)
    if s:match('^%d+$') then return 'в '..s..' году' end
    local name,year=s:match('^(the [a-z ]+) of (%d+)$')
    if name and G.d.whenl[name] then return G.d.whenl[name]..' '..year..' года' end
end
local function story(p,j,shape,quote,bare)
    if shape(p,-1,1,-1,6,-1,6,-1,1,-1,6,-1) and p[7].new=='and destruction of' and p[9].new=='by' then
        local lead=p[5].new:match('^(.-) The event featured a telling of the story of the defeat of$')
        local when,list=p[11].new:match('^in ([^,]+), (.+)%.$')
        local stamp=when and storydate(when)
        local rendered=list and program(list)
        if not (lead and stamp and rendered) then return end
        p[5].new=lead..' Участники слушают сказание о поражении сообщества'
        quote(p[6])
        p[7].new='и разрушении поселения'
        quote(p[8])
        p[9].new='силами сообщества'
        quote(p[10])
        p[11].new=stamp..'. В программе также '..rendered..'.'
        return
    end
    if #p<5 or p[2].kind~=6 or p[4].kind~=1 or p[5].link>=0 then return end
    if shape(p,-1,6,-1,1,-1) then
        local who,position,entity,time=p[3].new:match('^held the story of the ascension of the (.+) to the position of (.+) of (.+) in (.+) in$')
        local occasion=p[5].new:match('^as part of (.+)%.$')
        local defeated,place,army,year=p[3].new:match('^held the story of the defeat of (.-) and destruction of (.-) by (.-) in (.+) in$')
        local battle=year and storydate(year)
        if battle and occasion then
            p[1].new=p[1].new..' сообщество'
            quote(p[2])
            p[3].new='представляет сказание в '..site(j,p[4])
            p[5].new='на празднике «'..occasion..'». В нём рассказывается, как '..battle..
                ' войска сообщества «'..army..'» разгромили сообщество «'..defeated..'» и разрушили поселение «'..place..'».'
            return
        end
        local stamp=time and storydate(time)
        if not (stamp and occasion) then return end
        p[3].new='представляет сказание в '..site(j,p[4])
        p[5].new='на празднике «'..occasion..'». В нём рассказывается, как '..stamp..' '..who..
            ' получает должность «'..G.legend_office(position)..'» в сообществе «'..entity..'».'
    elseif shape(p,-1,6,-1,1,-1,0,-1,6,-1) and p[3].new=='held a ceremony in' then
        local occasion=p[5].new:match('^as part of (.+)%. The event featured a telling of the story of the ascension of$')
        local post=p[7].new:match('^to the position of (.+) of$')
        local when,list=p[9].new:match('^in ([^,]+), (.+)%.$')
        local stamp=when and storydate(when)
        local programlist=list and program(list)
        if not (occasion and post and stamp and programlist) then return end
        p[3].new='проводит обряд в '..site(j,p[4])
        p[5].new='на празднике «'..occasion..'». Участники слушают сказание о том, как '..stamp
        actor(j,p[6],1)
        p[7].new='получает должность «'..G.legend_office(post)..'» в сообществе'
        quote(p[8],'.')
        p[9].new='В программе также '..programlist..'.'
    end
end
local function booty(item,journal)
    local gem=item:match('^large (.+)$')
    -- On historical pages use the same name as the thief's biography.
    -- A material followed by "gem" is a different item (e.g. cut glass).
    if gem and journal and G.cases[gem] then
        return G.agree('большой',G.gem_gender(gem))..' '..gem
    end
    local material=gem and gem:match('^(.+) gem$')
    if material then return 'крупный самоцвет из '..G.inflect(material,2) end
    if gem then return 'крупный самоцвет из '..G.inflect(gem,2) end
    local name=G.item_name(item)
    if name then return name end
    local animal,form=item:match('^(.+) костяной (.+)$')
    if animal then return form..' из кости '..G.inflect(animal,2) end
    animal,form=item:match('^(.+) панцирный (.+)$')
    if animal then return form..' из панциря '..G.inflect(animal,2) end
end
local function rampage(p,j,shape,quote,bare)
    local idx,stamp,stolen
    if (shape(p,-1,1,-1,0,-1) or shape(p,-1,1,-1,0,-1,1)) and p[3].new=='by' then
        local label
        stamp,label=dated(p[1].new)
        local what=label and label:match('^(.+) was stolen from$')
        if not what then return end
        what=what:gsub('^an? ','')
        local egg=what:match('^(.+) egg$')
        stolen=egg and 'яйцо '..G.gen(egg) or booty(what,j) or what
        local order,town=p[5].new:match('^during The (.-)Кража at (.+) and brought to$')
        if town and #p==6 and town==bare(p[2].new) and not stolen:find('[a-zA-Z]') then
            local ordinal=order=='' and '' or G.d.ordf[G.trim(order)]
            if not ordinal then return end
            p[1].stolen={stamp=stamp,item=stolen,theft=ordinal}
            p[1].new=stamp..' в '..site(j,p[2])
            p[3].new='совершает кражу'
            actor(j,p[4],1)
            p[4].new=bare(p[4].new)..'.'
            p[5].new=(ordinal=='' and '' or 'Это '..G.uncap(ordinal)..' кража в этом поселении. ')..
                'Добыча — '..stolen..'. Её уносят в '..site(j,p[6],true)
            return
        end
        idx=5
    elseif shape(p,-1,7,-1,1,-1,0,-1,1) and p[3].new=='in' and p[5].new=='by' then
        local label
        stamp,label=dated(p[1].new)
        local item=label and label:match('^an? (.+) was stolen from$')
        local order,town=p[7].new:match('^during The (.-)Кража at (.+) and brought to$')
        if not (item and town and town==bare(p[4].new)) then return end
        local ordinal=order=='' and '' or G.d.ordf[G.trim(order)]
        if not ordinal then return end
        item=booty(item,j) or item
        p[1].stolen={stamp=stamp,item=item,theft=ordinal}
        p[1].new=stamp..' из здания'
        quote(p[2])
        p[3].new='в '..site(j,p[4])
        p[4].new=bare(p[4].new)
        p[5].new='совершает кражу'
        actor(j,p[6],1)
        p[6].new=bare(p[6].new)..'.'
        p[7].new=(ordinal=='' and '' or 'Это '..G.uncap(ordinal)..' кража в этом поселении. ')..
            'Добыча — '..item..'. Её уносят в '..site(j,p[8],true)
        return
    elseif shape(p,-1,'artifact',-1,7,-1,1,-1,0,-1,1) and p[3].new=='was stolen from'
        and p[5].new=='in' and p[7].new=='by' then idx=9
    else return end
    local bringing=p[idx].new:find(' and brought to$')
    local episode=p[idx].new:gsub(' and brought to$',''):gsub('%.$','')
    local number,foe,town=episode:match('^during The (.-)Rampage of the (.-) in (.+)$')
    if not foe or bare(p[idx-1].new)~=foe or (bringing and #p~=idx+1) then return end
    if number~='' and not number:match('^[А-ЯЁ][^ ]+ $') then return end
    if town==bare(p[idx-3].new) then
        p[1].stolen={stamp=stamp or p[1].new,item=stolen,attack=G.trim(number)}
    end
    if idx==5 then
        p[1].new=stamp..' в поселении'
        p[3].new='происходит кража. Добыча — '..stolen..'. Похититель —'
    else
        quote(p[2])
        p[3].new='похищают из здания'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
        p[6].new=p[6].new..'.'
        p[7].new='Похититель —'
    end
    p[idx-1].new=p[idx-1].new..'.'
    p[idx].new='Это случается во время набега на поселение «'..town..'».'
    if number~='' then p[idx].new='Это '..G.uncap(number)..'набег на поселение «'..town..'».' end
    if bringing then p[idx].new=p[idx].new..' Добычу относят в '..site(j,p[idx+1],true) end
end
local function memorial(p,j,quote,bare)
    local n=#p
    if n>=8 and p[n-3].link<0 and p[n-3].new=='were impaled on железо копья by'
       and p[n-2].kind==6 and p[n-1].new=='in' and p[n].kind==1 then
        local day,what=dated(p[1].new)
        if day and what=='the bodies of' then
            for i=2,n-4 do
                if p[i].kind~=0 and not (p[i].link<0 and p[i].new=='и') then return end
            end
            p[1].new=day..' тела погибших насаживают на железные копья. Среди погибших —'
            p[n-4].new=bare(p[n-4].new)..'.'
            p[n-3].new='Это делают члены сообщества'
            quote(p[n-2])
            p[n-1].new='в '..site(j,p[n])
            return true
        end
    end
end
local function miscellaneous(p,j,shape,quote,bare)
    local s=p[3].new
    if (shape(p,-1,0,-1,1) or shape(p,-1,0,-1,4)) and s:find('^был нанят в качестве разведчика for ') then
        local defend=s:match(' for (.+) в защиту$')
        local region=p[4].kind==4
        local battle=region and s:match(' for (.+) in$') or defend or s:match(' for (.+), нападение на$')
        if not battle then return end
        local female
        if j then
            local who
            who,female=j:linked_person(p[2],1)
            if who then p[2].new=who end
        end
        local role=female and 'разведчицей' or 'разведчиком'
        local kind=region and 'сражении' or 'операции'
        p[3].new='нанимается '..role..' для участия в '..kind..' «'..battle..'» '..
            (region and 'в краю' or defend and 'по обороне поселения' or '— нападении на поселение')
        quote(p[4],'.')
        return
    end
    if shape(p,-1,0,-1,0,-1) and s:find('^в wildsе? отказывается брать$') and
       p[5].new=='в ученики, предпочитая работать в одиночку.' then
        p[3].new='в диких землях отказывается брать'
        return
    end
    if shape(p,-1,0,-1,0) and s=='was bent toward supernatural vengeance upon' then
        actor(j,p[2],1)
        p[3].new=G.terms.clause[s]..'. Цель мести —'
        actor(j,p[4],1)
    elseif shape(p,-1,0,-1,0) and s=='shot and лишает жизни' then
        p[3].new=actor(j,p[4],4) and 'убивает выстрелом' or 'наносит смертельную рану выстрелом. Жертва —'
    elseif shape(p,-1,0,-1,0,-1,1) then
        local what=p[5].new
        if s=='beheaded' and what=='in' then
            actor(j,p[2],1)
            p[3].new=actor(j,p[4],4) and 'обезглавливает' or 'обезглавливает свою жертву. Это'
            p[4].new=bare(p[4].new)..'.'
            p[5].new='Это происходит в '..site(j,p[6])
            quote(p[6],'.')
        elseif s=='и' and what=='became friends due to a shared interest in dance after a performance in' then
            p[5].new=G.terms.clause[what]..'. Представление проходит в '..site(j,p[6])
        elseif s=='was burned alive by' and what=='in' then
            actor(j,p[2],1)
            p[3].new=G.terms.clause[s]..'. Палач —'
            actor(j,p[4],1)
            p[4].new=p[4].new..'.'
            p[5].new='Это происходит в '..site(j,p[6])
        elseif (s=='burned' and what=='alive in') or (s=='hacked' and what=='to pieces in') then
            p[3].new=s=='burned' and 'сжигает заживо' or 'разрубает на части'
            if not actor(j,p[4],4) then p[3].new=p[3].new..' жертву. Это' end
            p[4].new=p[4].new..'.'
            p[5].new='Это происходит в '..site(j,p[6])
        end
    elseif shape(p,-1,0,-1,0,-1) and s=='was forced to retreat from' and p[5].new=="despite the latter's wounds." then
        actor(j,p[2],1)
        p[3].new=G.terms.clause[s]..' '..G.terms.clause[p[5].new]..' Противник —'
        actor(j,p[4],1)
        p[4].new=p[4].new..'.'
        p[5].new=''
    elseif shape(p,-1,0,-1,7,-1,1) and s=='thrust a spire of slade up from the underworld, naming it'
        and p[5].new=='and established a gateway between worlds in' then
        p[3].new=G.terms.clause[s]
        quote(p[4])
        p[5].new=G.terms.clause[p[5].new]..' '..site(j,p[6])
    elseif shape(p,-1,0,-1,6,-1,1) and s=='attacked' and p[5].new=='at' then
        actor(j,p[2],1)
        p[3].new='нападает на сообщество'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    elseif shape(p,-1,0,-1,0,-1,1,-1,'artifact') and s=='aided'
        and (p[5].new=='in becoming a permanent part of the living world in order to make nightmares reality. Обряд проходит в'
          or p[5].new=='in becoming a permanent part of the living world that more might be murdered. Обряд проходит в') then
        local purpose=p[5].new:find('nightmares',1,true) and 'чтобы воплотить кошмары в жизнь' or 'чтобы жертв убийств стало больше'
        p[3].new='помогает существу'
        quote(p[4])
        p[5].new='навсегда обосноваться в мире живых, '..purpose..'. Обряд проходит в'
    elseif shape(p,-1,6,-1,7,-1,1) and s=='razed' and p[5].new=='in' then
        p[3].new='разрушает до основания здание'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    elseif shape(p,-1,6,-1,6,-1,7,-1,1,-1,7) and s=='of' and p[5].new=='replaced' and p[7].new=='in' and p[9].new=='with' then
        p[1].new=p[1].new..' община'
        quote(p[2])
        p[3].new='из сообщества'
        quote(p[4])
        p[5].new='заменяет здание'
        quote(p[6])
        p[7].new='в '..site(j,p[8])
        p[9].new='новым зданием'
        quote(p[10],'.')
    elseif shape(p,-1,6,-1,0,-1) and p[5].new=='received.' then
        local quality=({['purchased finely-crafted equipment, which']='искусно изготовленное', ['purchased superior quality equipment, which']='превосходное'})[s]
        if quality then
            p[3].new='покупает '..quality..' снаряжение.'
            actor(j,p[4],1)
            p[5].new='получает его.'
        end
    elseif shape(p,-1,4,-1,6,-1,1) and s=='joined with' and p[5].new=='at' then
        local year,folk=p[1].new:match('^In (%d+), hundreds (.+) from$')
        if not year then return end
        p[1].new='В '..year..' году сотни представителей народа «'..folk..'» из края'
        quote(p[2])
        p[3].new='присоединяются к сообществу'
        quote(p[4])
        p[5].new='в '..site(j,p[6])
    end
end

function G.long_history(p,journal,shape,quote,bare)
    G.intrigue(p,journal,shape,quote,bare,actor,site,dated)
    if p[1].link<0 and memorial(p,journal,quote,bare) then return end
    if shape(p,-1,0,-1) then
        local role=p[3].new:match('^получает титул «([^«»]+)» в wildsе?%.$')
        if role then
            local ins=job(role)
            p[3].new=(ins and 'становится '..ins or 'получает титул «'..role..'»')..' в диких землях.'
        end
        return
    end
    if shape(p,1,-1) then
        if p[2].new=='was a городок.' then p[2].new='— бывший городок.'
        elseif p[2].new=='was a крепость.' then p[2].new='— бывшая крепость.'
        elseif p[2].new=='was a Тёмный крепость.' then p[2].new='— бывшая тёмная крепость.' end
        return
    end
    road(p,journal,shape,quote,bare)
    if #p<4 or p[1].link>=0 or p[3].link>=0 then return end
    story(p,journal,shape,quote,bare)
    rampage(p,journal,shape,quote,bare)
    miscellaneous(p,journal,shape,quote,bare)
    if p[2].kind==0 then
        turning(p,journal,shape,quote,bare)
        writing(p,journal,shape,quote,bare)
        occupations(p,journal,shape,quote,bare)
        combat(p,journal,shape,quote,bare)
    elseif p[2].kind==6 then celebration(p,journal,shape,quote,bare) end
    business(p,journal,shape,quote,bare)
    theft(p,journal,shape,quote,bare)
    community(p,journal,shape,quote,bare)
    if p[2].kind==0 and #p>=6 and p[#p].new:find('Товар — ',1,true) then p[#p].new=goods(p[#p].new) end
end
end
