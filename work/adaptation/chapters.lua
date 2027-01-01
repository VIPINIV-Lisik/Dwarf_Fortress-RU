-- Titles of books and records of events mentioned in their chapters. Links
-- remain separate words in their original order, including nested subjects.
return function(G)
local function quoted(p)
    local n,tail=p.new:match('^(.-)([%.%,%!%?]*)$')
    if n:sub(1,1)~='«' then p.new='«'..n..'»'..tail end
end
-- DF can print the author's native surname in the byline and a translated
-- surname for the same link in the account. Only reconcile plain names in
-- the nominative. Preserve the role, aliases and any additional epithets.
local function writer(a,p)
    if not p.id or p.id<0 or p.kind~=0 or a[2].kind~=0 or a[2].id~=p.id or not a[1].new:find('Автор —$') then return end
    local name=a[2].new:match('^([А-ЯЁ][а-нр-яёоп%-]+ [А-ЯЁ][а-нр-яёоп%-]+)%.?$')
    local role,first,tail=p.new:match('^([а-нр-яёоп %-]*)([А-ЯЁ][а-нр-яёоп%-]+) [А-ЯЁ][а-нр-яёоп%-]+([.,]?)$')
    if name and first==name:match('^([^ ]+) ') then p.new=role..name..tail end
end
-- Moving the date to the beginning leaves its full stop in the last
-- text slot. Put it right after the linked name, before the next sentence.
local function close_account(a,p,tail)
    writer(a,p)
    if not tail or tail.link>=0 then return end
    local rest=tail.new:match('^%. *(.*)$')
    if rest then
        p.new=p.new:gsub('%.$','')..'.'
        tail.new=rest
    end
end
local function cited(p)
    local ref=p.cited
    if not ref then quoted(p) return 'артефакт' end
    p.new=ref.name..(p.new:match('[.,]$') or '')
    return ref.acc
end
local function learning(a,who,verb,item)
    writer(a,who)
    cited(item)
    verb.new='узнаёт тайны жизни и смерти '..(item.cited and item.cited.source or 'из текста на артефакте')
end
local function offering(a,verb,donor,to,recipient)
    writer(a,donor)
    writer(a,recipient)
    donor.new=donor.new:gsub('%.$','')
    local name=recipient.dative or G.displayed_person(recipient.new,3)
    if name then
        verb.new,to.new,recipient.new='предлагает','в дар',name
    else
        verb.new,to.new='предлагает в дар','Адресат —'
        donor.new=donor.new..'.'
    end
end
local handling={['creation of']='создаёт',['storing of']='оставляет на хранение',['acquisition of']='получает'}
local earlier={
    ['В произведении описывается создание произведения']={'creation of','Автор —'},
    ['В произведении описывается хранение сочинения']={'storing of','На хранение передаёт'},
}
local function date(s)
    s=s:gsub('in (the [a-z ]-) of (%d+)%.',function(k,y)
        if G.d.whenl[k] then return G.d.whenl[k]..' '..y..' года.' end
    end)
    return (s:gsub('^in (%d+)%.','в %1 году.'))
end
local function at(p)
    if not p or p.link>=0 then return '' end
    local stamp,rest=date(p.new):match('^([^%.]+ %d+ год[ау])(%..*)$')
    if not stamp then return '' end
    p.new=rest
    return stamp..' '
end
-- Earlier editions left the date after the maker or depositor and a
-- full stop on the site link. A second "Автор" referred to the maker.
local function former_account(a,i,old)
    local item,place,site=table.unpack(a,i+1,i+3)
    if not site or (item.kind~=2 and item.kind~=3) or place.link>=0 then return end
    local pos=i+3
    if site.kind==7 and place.new=='в здании' then
        pos=pos+2
        place,site=a[pos-1],a[pos]
    end
    local verb,actor,tail=a[pos+1],a[pos+2],a[pos+3]
    if not tail or place.link>=0 or place.new~='в поселении' or site.kind~=1
        or verb.link>=0 or verb.new~=old[2] or actor.kind~=0 then return end
    local stamp=at(tail)
    if stamp=='' then return end
    a[i].new='В произведении рассказано, как '..stamp..cited(item)
    site.new=site.new:gsub('%.$','')
    verb.new=handling[old[1]]
    close_account(a,actor,tail)
end
local function term(s)
    local n=s:gsub('^the ','')
    if n=='Основы. Persecution' then return 'Основы гонений' end
    return G.booktitle(n)
end
local offices={['ascension of']='получает должность',['election of']='по итогам выборов получает должность',
               ['selection of']='получает должность',
               ['appointment of']='по назначению получает должность'}
local motives={
    ['being too vain to give in to death']='из тщеславия',
    ['being too proud to give in to death']='из гордости',
    ['due to fear of death']='из страха перед смертью',
    ['unable to face any possible judgment and the afterlife']='из страха перед загробной жизнью и возможным посмертным судом',
    ['due to envy of those that live on']='из зависти к тем, кто останется в живых,',
    ['due to panic about what happens after death']='из панического страха перед тем, что ждёт после смерти,',
    ['having ambitions for which death was only a small obstacle']='ради воплощения своих честолюбивых замыслов',
}
-- An essay and a chapter can use the same event as their subject. They may
-- carry the date in the segment introducing the next chapter.
local function account(a,i,name,prefix)
    local h,u,b,v,c,w,d,x,e=table.unpack(a,i,i+8)
    if not u or not b then return end
    local function lead(last)
        local stamp=at(last)
        h.new=prefix and (prefix..G.cap(stamp)) or ('В произведении рассказано, как '..stamp)
        if prefix and stamp=='' then u.new=G.cap(u.new) end
    end
    local function topic(s)
        h.new=prefix and (prefix..G.cap(s)) or ('В произведении описывается '..s)
    end
    local function dated(last,action)
        local stamp=at(last)
        h.new=prefix and prefix..G.cap(stamp..action) or ('В произведении рассказано, как '..stamp..action)
    end
    local function place(l,p)
        l.new='в поселении'
        quoted(p)
    end
    if name=='construction of' and x and b.new=='in' and c.new=='by' and d.new=='of'
       and u.kind==7 and v.kind==1 and w.kind==6 and x.kind==6 then
        dated(e,'завершено строительство объекта')
        quoted(u)
        place(b,v)
        c.new='. Строители — участники группы'
        quoted(w)
        d.new='из сообщества'
        quoted(x)
    elseif name=='denial of apprenticeship of' and w and u.kind==0 and v.kind==0 and w.kind==1
        and b.new=='under' and c.new=='in' then
        lead(d)
        b.new='просит взять себя в ученики.'
        v.new=G.cap(v.new)
        c.new='отказывает в этой просьбе в поселении'
        quoted(w)
    elseif name=='reunion of' and w and u.kind==0 and v.kind==0 and w.kind==1 and b.new=='with' and c.new=='in' then
        lead(d)
        b.new='и'
        c.new='вновь встречаются в поселении'
        quoted(w)
    elseif (name=='wandering of' or name=='journey of') and u.kind==0 and v and (v.kind==4 or v.kind==1)
           and b.new==(name=='journey of' and 'to' or 'in') then
        lead(c)
        local destination=v.kind==4 and 'край' or 'поселение'
        local area=v.kind==4 and 'краю' or 'поселению'
        b.new=G.terms.clause[name]..(name=='journey of' and ' в '..destination or ' по '..area)
        quoted(v)
    elseif (name=='flight of' or name=='return of') and u.kind==0 and v and (v.kind==1 or v.kind==4)
        and (b.new=='to' or b.new=='into') then
        lead(c)
        b.new=(name=='flight of' and 'бежит в ' or 'возвращается в ')..(v.kind==4 and 'край' or 'поселение')
        quoted(v)
    elseif name=='коррумпирование' and w and u.kind==0 and v.kind==0 and w.kind==1 and b.new=='by' and c.new=='in' then
        lead(d)
        b.new='вступает в заговор. Инициатор —'
        v.new=v.new..'.'
        c.new='Дело происходит в поселении'
        quoted(w)
    elseif name=='transformation of' and v and u.kind==0 and v.kind==0 and b.new:find('^from .+ by$') then
        local from,to=b.new:match('^from an? (.+) into an? (.+) by$')
        local form=to and G.terms.role[to]
        if to=='демон ночи' then form={[4]='демона ночи'} end
        if not form or from:find('[a-zA-Z]') then return end
        lead(c)
        b.new='превращается из '..G.inflect(from,2)..' в '..form[4]..'. Превращение вызывает'
    elseif name:find('^creation of .+ by$') and v and u.kind==0 and v.kind==1 and b.new=='in' then
        local work=name:match('^creation of (.+) by$')
        lead(c)
        b.new='создаёт произведение «'..work..'» в поселении'
        quoted(v)
    elseif name=='by' and u.kind==6 then
        -- The same span can still contain the date of the previous chapter.
        h.new=prefix and prefix..'Деятельность сообщества' or 'Тема произведения — деятельность сообщества'
        quoted(u)
        b.new=date(b.new)
    elseif name=='claiming of' and u.kind==2 and b.link<0 and w and w.link<0 and v.kind==0 and c.kind==0
        and v.id and v.id>=0 and c.id==v.id then
        if b.new=='by' and w.new:find('^from afar in ') then
            w.new=w.new:gsub('^from afar ','')
        elseif b.new=='Своё право на него заявляет' and c.new=='Претендент' and w.new:find('^делает это издалека ') then
            w.new=w.new:gsub('^делает это издалека ','')
            u.new=u.new:gsub('%.$','')
            v.new=v.new:gsub('%.$','')
        else return end
        writer(a,v)
        local role,who=v.new:match('^([а-нр-яёоп %-]+) ([А-ЯЁ].+)$')
        if role then
            -- The game repeats the same person in adjacent link slots.
            -- Keep both clickable and show the name only once.
            dated(w,'на '..cited(u))
            b.new='издалека заявляет права'
            v.new,c.new=role,who
            close_account(a,c,w)
        else
            h.new='Тема произведения — притязания на артефакт'
            quoted(u)
            b.new='. Права на него заявляет'
            v.new=v.new..'.'
            c.new='Претендент'
            w.new='делает это издалека '..date(w.new)
        end
    elseif name:find('^impersonation of .+ by$') then
        local who=name:match('^impersonation of (.+) by$'):gsub('^the ','')
        if b.new=='before' and v and v.kind==6 then
            lead(c)
            b.new='выдаёт себя за другого персонажа по имени «'..who..'» перед сообществом'
            quoted(v)
        elseif b.new:find('^before неизвестная цивилизация in ') then
            b.new=b.new:gsub('^before неизвестная цивилизация ','')
            lead(b)
            b.new='предстаёт перед неизвестной цивилизацией под личиной «'..who..'»'..b.new
        else return end
    elseif (name:find('^forcible creation of the position of .+ by$') or name:find('^creation of the position of .+ by$')
         or name:find('^popularly%-supported creation of the position of .+ by$')
         or name:find('^audacious creation of the position of .+ by$')) and v and b.new=='of' then
        local post=name:match('creation of the position of (.+) by$')
        lead(c)
        local act=name:find('^forcible ') and 'силой добивается учреждения должности'
            or name:find('^popularly%-supported ') and 'при поддержке народа учреждает должность'
            or name:find('^audacious ') and 'отваживается учредить должность' or 'учреждает должность'
        b.new=act..' «'..G.legend_office(post)..'» в сообществе'
        quoted(v)
    elseif name=='заговор' and w and b.new=='чтобы внедриться в' and c.new=='под влиянием' then
        lead(d)
        u.new=u.new:gsub(',$','')
        b.new='вступает в заговор, чтобы внедриться в сообщество'
        quoted(v)
        c.new='. К этому подстрекает'
    elseif name=='failed attempt by' and e and b.new=='to frame' and c.new=='for treason by fooling'
        and d.new=='и' and x.kind==6 and e.new:find('^with fabricated evidence in ') then
        e.new=e.new:gsub('^with fabricated evidence ','')
        lead(e)
        b.new='безуспешно пытается возвести обвинение в измене. Цель —'
        v.new=v.new..'.'
        c.new='Обман с подложными уликами должны были принять за правду'
        d.new='и сообщество'
        quoted(x)
    elseif name=='horrible experiments of' and u.kind==0 and b.new=='in' and v and v.kind==1 then
        lead(c)
        b.new='проводит ужасные опыты в поселении'
        quoted(v)
    elseif name=='horrible mutilation of the bodies of' or name:find('^hanging from an? .+ on .+ of the bod') then
        local n=i+1
        while a[n] and (a[n].kind==0 or a[n].new=='и') do n=n+1 end
        if not (a[n+4] and a[n].new=='by' and a[n+1].kind==6 and a[n+2].new=='in' and a[n+3].kind==1) then return end
        local verb
        if name=='horrible mutilation of the bodies of' then
            verb='тела погибших страшно изуродованы. Среди погибших —'
        else
            local tree,rope=name:match('^hanging from an? (.-) on (.-) of the bod')
            local material=({['конопля']='пеньков', ['хлопок']='хлопчатобумажн'})[
                rope:gsub('^an? ',''):match('^(.+) верёвкаs?$')]
            if not material or tree:find('[a-zA-Z]') then return end
            local multiple=name:find('bodies of$')
            local cord=material..(multiple and 'ых верёвках' or 'ой верёвке')
            verb='на дереве «'..tree..'» на '..cord..
                (multiple and ' подвешены тела погибших. Среди них —' or ' подвешено тело. Погибший персонаж —')
        end
        dated(a[n+4],verb)
        a[n].new='. Это делают члены сообщества'
        quoted(a[n+1])
        place(a[n+2],a[n+3])
    elseif name=='replacement of' and a[i+10] and u.kind==7 and v.kind==7 and w.kind==1 and x.kind==6
           and b.new=='with' and c.new=='in' and d.new=='by' and e.new=='of' and a[i+9].kind==6 then
        dated(a[i+10],'здание')
        quoted(u)
        b.new='заменяют зданием'
        quoted(v)
        place(c,w)
        d.new='. Работы ведёт группа'
        quoted(x)
        e.new='из сообщества'
        quoted(a[i+9])
    elseif name=='moment when' and w and u.kind==0 and v.kind==0 and w.kind==1 and b.new=='проклинает'
        and c.new=='— отныне тот рыщет в ночи в поисках крови in' then
        lead(d)
        b.new='налагает проклятие. Его жертва —'
        c.new='. Отныне жертва по ночам ищет кровь. Место проклятия — поселение'
        quoted(w)
    elseif name=='construction of a grisly mound from the bodies of'
        or name=='construction of a grotesque pillar from the bodies of' then
        local n=i+1
        while a[n] and (a[n].kind==0 or a[n].new=='и') do n=n+1 end
        if not (a[n+4] and a[n].new=='by' and a[n+1].kind==6 and a[n+2].new=='in' and a[n+3].kind==1) then return end
        if name:find('pillar') then
            topic('чудовищная колонна из тел погибших. Среди них')
            a[n].new='. Колонну возводит сообщество'
        else
            topic('страшный курган. В нём покоятся')
            a[n].new='. Курган из тел возводит сообщество'
        end
        quoted(a[n+1])
        place(a[n+2],a[n+3])
        a[n+4].new=date(a[n+4].new)
    elseif name:find(' held by$') and c and b.new=='in' and c.new:find('^as part of ') and u.kind==6 then
        local reading=name:match('^a recital of (.+) held by$')
        local act=name:match('^a performance of (.+) held by$')
        local tool=name:match('^an? (.+) throwing competition held by$')
        local competition=name:match('^a competition involving (.+) held by$')
        if name=='a wrestling competition held by' then topic('состязание по борьбе. Его устраивает сообщество')
        elseif name=='a foot race held by' then topic('забег. Его устраивает сообщество')
        elseif name=='a story recital held by' then topic('чтение рассказов. Его устраивает сообщество')
        elseif name=='a ceremony held by' then topic('обряд. Его проводит сообщество')
        elseif name=='a procession held by' then topic('шествие. Его устраивает сообщество')
        elseif reading then topic('чтение произведения «'..reading..'». Его устраивает сообщество')
        elseif act then topic('представление «'..act..'». Его устраивает сообщество')
        elseif tool then topic('состязание по метанию '..G.inflect(tool,2)..'. Его устраивает сообщество')
        elseif competition then topic('состязание с участием «'..competition..'». Его устраивает сообщество')
        else return end
        quoted(u)
        place(b,v)
        c.new=date(c.new:gsub('^as part of (.-) in the ','на празднике «%1» in the '))
    elseif name=='visit of' and v and b.new=='to' then
        local why=c and c.new:find('^on a pilgrimage ')
        local information=c and c.new:find('^to gather information ')
        if why then c.new=c.new:gsub('^on a pilgrimage ','') end
        if information then c.new=c.new:gsub('^to gather information ','') end
        lead(c)
        b.new=why and 'совершает паломничество в поселение' or 'посещает поселение'
        quoted(v)
        if information then c.new=', '..G.terms.clause['to gather information']..c.new end
    elseif name=='divorce of' and c and b.new=='и' then
        lead(c)
        c.new='расторгают брак'..c.new
    elseif name=='belief of' and v and b.new=='in' and v.kind==0 then
        lead(c)
        b.new='почитает божество по имени'
    elseif name=='new obsession of' and u.kind==0 and b.new:find('^with extending ') then
        local why,when=b.new:match('^with extending [a-z]+ own life (.+) (in the [a-z ]+ of %d+%..*)$')
        if not why then why,when=b.new:match('^with extending [a-z]+ own life (.+) (in %d+%..*)$') end
        local impulse=motives[why]
        if not impulse then return end
        writer(a,u)
        b.new=when
        lead(b)
        b.new=impulse..' начинает одержимо искать способ продлить себе жизнь'..b.new
    elseif name=='removal of' and v and b.new:find('^from the position of .+ of$') then
        lead(c)
        b.new='лишается должности «'..G.legend_office(b.new:match('^from the position of (.+) of$'))..'» в сообществе'
        quoted(v)
    elseif offices[name] and v and b.new:find('^to the position of .+ of$') then
        lead(c)
        b.new=offices[name]..' «'..G.legend_office(b.new:match('^to the position of (.+) of$'))..'» в сообществе'
        quoted(v)
    elseif name=='learning of тайны жизни и смерти by' and u.kind==0 and v and v.kind==3 and b.new=='from' then
        learning(a,u,b,v)
        lead(c)
    elseif name=='learning of тайны жизни и смерти by' and b.new=='from the teaching of' and v then
        lead(c)
        b.new='постигает тайны жизни и смерти. Наставник —'
    elseif name=='master-apprentice relationship of' and v and b.new=='over' then
        lead(c)
        b.new='передаёт свои знания. Ученик —'
    elseif name=='return of' and v and b.new:find('^from the dead as an? .+ in$') then
        lead(c)
        local title=b.new:match('^from the dead as an? (.+) in$')
        local role=G.terms.role[title]
        local form=role and role[1] or title
        -- A linked figure may already carry the exact title introduced by
        -- this event. Keep the species and personal name on that link.
        local race,rest=u.new:match('^([^ ]+) (.+)$')
        if u.kind==0 and G.cases[race] and rest:sub(1,#form+1)==form..' '
            and rest:sub(#form+2):find('^[А-ЯЁ]') then
            u.new=race..' '..rest:sub(#form+2)
        end
        writer(a,u)
        local guise=role and role[2] or (title:find('^[а-нр-яёоп]+ зомби$') and G.gen(title))
        b.new='восстаёт из мёртвых в облике '..(guise or '«'..title..'»')..
            (v.kind==4 and ' в краю' or ' в поселении')
        quoted(v)
    elseif name=='false friendship of' and w and b.new=='и' and c.new=='in' then
        lead(d)
        c.new='изображают дружбу в поселении'
        quoted(w)
    elseif name=='killing of' and w and u.kind==0 and v.kind==1 and w.kind==4 and c.new=='in'
        and b.new:find('^by an? .+ in$') then
        local creature=b.new:match('^by an? (.+) in$')
        if creature:find('[a-zA-Z]') then return end
        lead(d)
        b.new='погибает. Убийца — '..creature..'. Это происходит в поселении'
        quoted(v)
        c.new='в краю'
        quoted(w)
    elseif (name=='murder of' or name=='killing of' or name=='animation of the body of') and w and b.new=='by' and c.new=='in' then
        if x and d.new=='in' and x.kind==4 then
            lead(e)
            d.new='в краю'
            quoted(x)
        else lead(d) end
        b.new=name=='animation of the body of' and 'возвращается к жизни. Тело оживляет' or
              name=='murder of' and 'становится жертвой убийства. Убийца —' or 'погибает. Убийца —'
        writer(a,u)
        writer(a,v)
        v.new=v.new..'.'
        c.new='Это происходит в поселении'
        quoted(w)
    elseif name=='abduction of' and w and b.new=='from' and c.new=='by' then
        lead(d)
        b.new='становится жертвой похищения из поселения'
        quoted(v)
        c.new='. Похититель —'
    elseif name=='recruitment of монахs into' and w and b.new=='by' and c.new=='in' then
        topic('набор монахов в общину')
        quoted(u)
        b.new='. Набор проводит'
        place(c,w)
        if d then d.new=date(d.new) end
    elseif name=='viewing of' and x and (u.kind==2 or u.kind==3) and v.kind==7 and w.kind==1 and x.kind==0
         and b.new=='in' and c.new=='in' and d.new=='by' then
        dated(e,cited(u))
        close_account(a,x,e)
        b.new='в здании'
        quoted(v)
        place(c,w)
        d.new='осматривает'
    elseif handling[name] and w and (u.kind==2 or u.kind==3) and b.new=='in' then
        -- The maker, recipient or depositor is linked last, after the
        -- physical item and its location. Authorship is a separate event.
        local nested=v.kind==7 and c.new=='in' and w.kind==1 and x and x.kind==0 and d.new=='by'
        if not nested and not (v.kind==1 and c.new=='by' and w.kind==0) then return end
        local tail=nested and e or d
        dated(tail,cited(u))
        close_account(a,nested and x or w,tail)
        if nested then
            b.new='в здании'
            quoted(v)
            place(c,w)
            d.new=handling[name]
        else
            place(b,v)
            c.new=handling[name]
        end
    elseif name=='prayer inside of' and w and b.new=='in' then
        local nested=c.new=='in' and x and d.new=='by'
        if c.new~='by' and not nested then return end
        topic('молитва в здании')
        quoted(u)
        if nested then
            b.new='в здании'
            quoted(v)
            place(c,w)
            c,w,d=d,x,e
        else place(b,v) end
        c.new='. Молится'
        if d then d.new=date(d.new) end
    elseif name=='persecution of' and x and b.new=='by' and c.new=='of' and d.new=='in' then
        topic('преследование общины')
        quoted(u)
        b.new='. Гонения устраивает'
        c.new='из сообщества'
        quoted(w)
        place(d,x)
        if e then e.new=date(e.new) end
    elseif name=='reclamation of' and w and b.new=='by' and c.new=='of' then
        topic('возвращение поселения')
        quoted(u)
        b.new='. Поселение возвращает группа'
        quoted(v)
        c.new='из сообщества'
        quoted(w)
        if d then d.new=date(d.new) end
    elseif name=='smashing of' or name=='slashing off of' or name=='tearing off of' or name=='ripping off of'
         or name=='tearing out of' or name=='slashing of' then
        local body=b.new:match('^(.+) by$')
        if not v or not body or not u.new:find("'s$") then return end
        lead(c)
        u.new=u.new:sub(1,-3)
        local action=({['smashing of']='Раздробляет ',['tearing off of']='Отрывает ',['ripping off of']='Вырывает ',
            ['tearing out of']='Вырывает ',['slashing of']='Рассекает '})[name] or 'Отсекает '
        b.new='получает травму. '..action..G.inflect(body,4)
    elseif name=='apprenticeship of' and u.kind==0 and v and v.kind==0 and b.new=='under' then
        lead(c)
        writer(a,u)
        writer(a,v)
        b.new='начинает учиться. Наставник —'
    elseif name=='acceptance of' and u.kind==0 and v and v.kind==6 and b.new=='as a member of' then
        lead(c)
        b.new='вступает в сообщество'
        quoted(v)
    elseif name=='end of the membership of' and u.kind==0 and v and v.kind==6 and b.new=='in' then
        lead(c)
        writer(a,u)
        b.new='перестаёт состоять в сообществе'
        quoted(v)
    elseif name=='offering of' and x and (u.kind==2 or u.kind==3) and v.kind==0 and w.kind==0
           and x.kind==6 and b.new=='by' and c.new=='to' and d.new=='of' then
        dated(e,cited(u))
        offering(a,b,v,c,w)
        d.new='из сообщества'
        quoted(x)
    elseif name=='acceptance of an offer of peace from' and u.kind==6 and v and v.kind==6 and b.new=='by' then
        dated(c,'сообщество')
        quoted(u)
        b.new='предлагает мир. Его принимает сообщество'
        quoted(v)
    elseif name=='rise of' and u.kind==0 and v and v.kind==6 and b.new=='as an enemy of' then
        lead(c)
        b.new='становится врагом сообщества'
        quoted(v)
    elseif name=='seat of power of' and x and u.kind==0 and v.kind==7 and w.kind==6 and x.kind==1
           and b.new=='at' and c.new=='of' and d.new=='in' then
        lead(e)
        b.new='правит из здания'
        quoted(v)
        c.new='общины'
        quoted(w)
        place(d,x)
    elseif name=='working of' and w and u.kind==0 and v.kind==7 and w.kind==1 and b.new=='at' and c.new=='in' then
        lead(d)
        b.new='работает в здании'
        quoted(v)
        place(c,w)
    elseif (name:find('^initial discovery of .+ by$') or name:find('^independent discovery of .+ by$')) and u.kind==0 then
        local discovery=name:match('^%a+ discovery of (.+) by$')
        discovery=G.terms.clause[discovery] or discovery
        lead(b)
        local order=name:find('^initial') and 'впервые в истории' or 'самостоятельно'
        b.new=order..' совершает открытие в области «'..discovery..'»'..b.new
    elseif name=='conviction of' and v and u.kind==0 and v.kind==6
           and (b.new=='for embezzlement by' or b.new=='for theft by') then
        lead(c)
        b.new='получает приговор '..G.terms.clause[b.new]..'. Приговор выносит сообщество'
        quoted(v)
    elseif name=='escape of' and c and u.kind==0 and v.kind==0 and b.new=='from' and c.new:find('^after a punishing fight%.') then
        lead(nil)
        b.new=G.terms.clause['after a punishing fight']..' спасается бегством. Преследователь —'
        c.new=c.new:gsub('^after a punishing fight','')
    elseif name=='escape of' and c and u.kind==0 and v.kind==0 and b.new=='from' and c.new:find("^despite the latter's wounds%.") then
        lead(nil)
        b.new='спасается бегством. Преследователь —'
        c.new=c.new:gsub("^despite the latter's wounds%.",'. Преследованию не помешали даже раны.')
    elseif name:find('^completion of .+ connecting$') and x and u.kind==1 and v.kind==1 and w.kind==6 and x.kind==6
           and b.new=='и' and c.new=='by' and d.new=='of' then
        local road=name:match('^completion of (.+) connecting$')
        local part,whole=road:match('^(.+) as a part of (.+)$')
        local what=part and 'участка «'..part..'» дороги «'..whole..'». Он' or 'дороги «'..road..'». Она'
        dated(e,'завершено строительство '..what..' соединяет поселения')
        quoted(u)
        quoted(v)
        c.new='. Строители — участники группы'
        quoted(w)
        d.new='из сообщества'
        quoted(x)
    elseif name=='construction of' and v and u.kind==1 and v.kind==6 and b.new=='by' then
        dated(c,'построено поселение')
        quoted(u)
        b.new='. Строители — участники сообщества'
        quoted(v)
    elseif name=='construction of' and w and u.kind==1 and v.kind==0 and w.kind==6 and b.new=='by' and c.new=='for' then
        dated(d,'завершилось строительство поселения')
        quoted(u)
        b.new='. Строитель —'
        c.new='. Поселение построено для сообщества'
        quoted(w)
    elseif name=='marriage of' and c and u.kind==0 and v.kind==0 and b.new=='и' then
        lead(c)
        c.new='вступают в брак'..c.new
    elseif name=='attack by' and w and u.kind==6 and v.kind==6 and (w.kind==4 or w.kind==1)
           and b.new=='on' and c.new=='in' then
        dated(d,'сообщество')
        quoted(u)
        b.new='нападает на сообщество'
        quoted(v)
        c.new=w.kind==4 and 'в краю' or 'в поселении'
        quoted(w)
    elseif name:find('^theft of an? .+ from$') and c and u.kind==1 and v.kind==0 and b.new=='by' then
        local item=name:match('^theft of an? (.+) from$')
        local episode,stamp=c.new:match('^during (The .-Кража at .-) (in %d+%..*)$')
        if not episode or item:find('[a-zA-Z]') then return end
        item=item:gsub('^кабан слоновая кость (.+)$','%1 из клыка кабана')
        c.new=stamp
        dated(c,'из поселения')
        quoted(u)
        b.new='похищает '..item
        c.new='. Событие носит имя «'..G.legend_event_label(episode)..'»'..c.new
    elseif name=='attack on' and u.kind==6 and w and v.kind==1 and w.kind==6 and b.new=='at' and c.new=='by' then
        dated(d,'под удар попадает сообщество')
        quoted(u)
        place(b,v)
        c.new='. Нападает сообщество'
        quoted(w)
    elseif name=='attack on' and x and u.kind==6 and v.kind==6 and w.kind==1 and x.kind==6
           and b.new=='of' and c.new=='at' and d.new=='by' then
        dated(e,'под удар попадает отряд')
        quoted(u)
        b.new='из сообщества'
        quoted(v)
        place(c,w)
        d.new='. Нападает сообщество'
        quoted(x)
    elseif name=='dispute between' and e and u.kind==6 and v.kind==1 and w.kind==6 and x.kind==1
           and b.new=='of' and c.new=='и' and d.new=='of' then
        local cause,stamp=e.new:gsub('rights%-of%-way','rights of way'):match('^over (.-) (in .+)$')
        local why=G.terms.dispute[cause]
        if not why then return end
        e.new=stamp
        dated(e,'общины')
        quoted(u)
        b.new='из поселения'
        quoted(v)
        quoted(w)
        d.new='из поселения'
        quoted(x)
        e.new='вступают в спор из-за '..why..e.new
    elseif name=='defeat of' and x and u.kind==6 and v.kind==6 and w.kind==1 and x.kind==6
           and b.new=='of' and c.new=='and takeover of' and d.new=='by' then
        dated(e,'группа')
        quoted(u)
        b.new='из сообщества'
        quoted(v)
        c.new='терпит поражение. Поселение'
        quoted(w)
        d.new='захватывает победитель — сообщество'
        quoted(x)
    elseif name=='defeat of' and w and u.kind==6 and v.kind==1 and w.kind==6 and b.new=='and destruction of' and c.new=='by' then
        dated(d,'разгромлено сообщество')
        quoted(u)
        b.new='и разрушено поселение'
        quoted(v)
        c.new='. Победитель — сообщество'
        quoted(w)
    elseif name=='defeat of' and x and u.kind==6 and v.kind==6 and w.kind==0 and x.kind==1
           and b.new=='by' and c.new=='and lordship of' and d.new=='over at' then
        dated(e,'сообщество')
        quoted(u)
        b.new='терпит поражение от сообщества'
        quoted(v)
        c.new='. Власть получает'
        d.new='. Место правления — поселение'
        quoted(x)
    elseif name=='surprising of' or name=='attack on' then
        if not v or not u.new:find("'s$") then return end
        lead(c)
        u.new=u.new:sub(1,-3)
        b.new=name=='attack on' and 'совершает нападение. Цель —' or 'застаёт противника врасплох. Противник —'
    elseif name=='a scuffle between' and b.new=='и' and c and c.new:find('^in [a-z ]*%d+ in which the former emerged victorious%.') then
        c.new=c.new:gsub('^(in [a-z ]*%d+) in which the former emerged victorious%.','%1.')
        lead(c)
        c.new='затевают драку. Побеждает первый участник'..c.new
    elseif name=='authoring of by' and u.kind==0 and v and v.kind==1 and b.new=='in' then
        lead(c)
        b.new='пишет сочинение без названия в поселении'
        quoted(v)
    elseif name:find('^authoring of .+ by$') and v and b.new=='in' then
        lead(c)
        b.new='пишет сочинение «'..term(name:match('^authoring of (.+) by$'))..'» в поселении'
        quoted(v)
    elseif name:find('^giving up on being an? .+ of$') and v and b.new=='in' then
        lead(c)
        b.new='оставляет профессию «'..name:match('^giving up on being an? (.+) of$')..'» в поселении'
        quoted(v)
    elseif name:find('^start as an? .+ of$') and v and v.kind==1 and b.new=='in' then
        local post=G.legend_office(name:match('^start as an? (.+) of$'))
        lead(c)
        local role=G.inflect(post,5)
        b.new=(role==post and 'выбирает занятие «'..post..'»' or 'начинает работать '..role)..' в поселении'
        quoted(v)
    elseif name:find('^career change from .+ of$') and v and b.new=='in' then
        local old,new=name:match('^career change from (.+) to (.+) of$')
        if not old then return end
        lead(c)
        b.new='меняет профессию «'..old..'» на профессию «'..new..'» в поселении'
        quoted(v)
    elseif name:find('^devouring of an? .+ of$') and w and b.new=='by' and c.new=='in' then
        local animal=name:match('^devouring of an? (.+) of$')
        h.new=(prefix and (prefix..'Погибает ') or 'В произведении рассказано, как погибает ')..animal..' из общины'
        quoted(u)
        b.new='. Жертву пожирает'
        place(c,w)
        if d then d.new=date(d.new) end
    elseif name=='studies of' and v and b.new=='in' then
        local why=c and c.new:match('^(in order to be with the master) ')
        if not why and c then why=c.new:match('^(in order to pursue scholarship) ') end
        if why then c.new=c.new:sub(#why+2) end
        lead(c)
        b.new='переезжает учиться в поселение'
        quoted(v)
        if why then c.new=', '..(G.terms.clause[why] or 'чтобы быть рядом с наставником')..c.new end
    else return end
    return true
end

local function chapter(a,i)
    local here=a[i]
    local prior,ordinal,kind=here.new:match('^(.-)The ([^ ]+) глава охватывает (.+)$')
    local block=ordinal and G.d.chapter[ordinal]
    if not block then
        prior,kind=here.new:match('^(.-)It охватывает (.+)$')
        block=prior and ''
    end
    if block then
        local title=prior..(block=='' and '' or block..'. ')
        if account(a,i,kind:gsub('^the ',''),title) then return end
    elseif here.new:find('глава охватывает$') and a[i+2] then
        prior,ordinal=here.new:match('^(.-)The ([^ ]+) глава охватывает$')
        if ordinal and G.d.chapter[ordinal] and a[i+2].new=='attack on' then
            account(a,i,'attack on',prior..G.d.chapter[ordinal]..'. ')
            return
        end
    end
    local first,second,task=here.new:match('^(.-)The ([^ ]+) глава охватывает the (.-) of$')
    local label=second and G.d.chapter[second]
    if not label then return end
    local prefix=first..label..'. '
    local one,two,three,four=a[i+1],a[i+2],a[i+3],a[i+4]
    local five,six,seven,eight=a[i+5],a[i+6],a[i+7],a[i+8]
    if task=='foundation' and five and two.new=='by' and four.new=='of' then
        local stamp=at(six)
        here.new=prefix..G.cap(stamp..'основано поселение')
        quoted(one)
        two.new='. Его основывает группа'
        quoted(three)
        four.new='из сообщества'
        quoted(five)
    elseif task=='construction' and seven and two.new=='in' and four.new=='by' and six.new=='of' then
        local stamp=at(eight)
        here.new=prefix..G.cap(stamp..'завершено строительство объекта')
        quoted(one)
        two.new='в поселении'
        quoted(three)
        four.new='. Его возводит группа'
        quoted(five)
        six.new='из сообщества'
        quoted(seven)
    end
end
local languages={Elf='эльфийский',Dwarf='дварфийский',Human='человеческий',Goblin='гоблинский',Kobold='кобольдский',
    ['Эльф']='эльфийский',['Дварф']='дварфийский',['Человек']='человеческий',['Гоблин']='гоблинский'}
local function ideas(s)
    if not s:find(' of ',1,true) then return s end
    return (s:gsub('([^ ]+) of ([^%.]+)%.',function(concept,virtue)
        if concept~='значение' and concept~='бесполезность' and concept~='нюансы' then return end
        if virtue=='law' then virtue='право' end
        if virtue:find('[a-zA-Z]') then return end
        local label=concept..' '..(virtue=='приличия' and 'приличий' or G.gen(virtue))
        return label..'.'
    end):gsub('^Произведение связано с (значение )','Тема произведения — %1')
        :gsub('^Произведение связано с (бесполезность )','Тема произведения — %1')
        :gsub('^Произведение связано с (нюансы )','Тема произведения — %1')
        :gsub('Текст передаёт моральный урок, связанный с (значение )','Нравственный урок произведения затрагивает %1')
        :gsub('Текст передаёт моральный урок, связанный с (нюансы )','Нравственный урок произведения затрагивает %1')
        :gsub('Текст передаёт моральный урок, связанный с (бесполезность )','Нравственный урок произведения затрагивает %1')
        :gsub('В целом, текст подчёркивает ','В целом текст подчёркивает '))
end
local function subject(a,i)
    local here=a[i]
    local s=here.new
    if earlier[s] then return former_account(a,i,earlier[s]) end
    if s=='Тема произведения — притязания на артефакт' then return account(a,i,'claiming of') end
    local lang,tail=s:match('^Произведение связано с the ([^ ]+) язык(%..*)$')
    if languages[lang] then
        here.new='Тема произведения — '..languages[lang]..' язык'..tail
        return
    end
    local name=s:match('^Тема произведения — (.+)$')
    local one,two,three,four,five,six,seven=table.unpack(a,i+1,i+7)
    if not one then return end
    local start='В произведении рассказано, как '
    local offer=s:match('^(В произведении рассказано, как .+) в дар преподносят артефакт$')
    if offer and seven and (one.kind==2 or one.kind==3) and two.link<0 and two.new=='Даритель —'
        and three.kind==0 and four.link<0 and four.new=='Получатель —' and five.kind==0
        and six.link<0 and six.new=='из сообщества' and seven.kind==6 then
        one.new=one.new:gsub('%.$','')
        here.new=offer..' '..cited(one)
        offering(a,two,three,four,five)
        return
    end
    if s:find('^В произведении рассказано, как .+ артефакт$') and seven and seven.kind==0 and one.kind==2
        and two.link<0 and two.new=='в здании' and three.kind==7 and four.link<0 and four.new=='в поселении'
        and five.kind==1 and six.link<0 and six.new=='осматривает' then
        writer(a,seven)
        return
    end
    -- Older pages identified every object in the written works list as
    -- a book, even when the linked record was a stone slab or a scroll.
    if s:find('^В произведении рассказано, как ') and three and one.kind==0 and two.link<0 and three.kind==3
        and two.new=='узнаёт тайны жизни и смерти из книги' then
        learning(a,one,two,three)
        return
    end
    local stamp=s:match('^В произведении описано, как (.-)у книги$')
    if stamp and five and one.kind==3 and two.link<0 and two.new=='в поселении' and three.kind==1
        and four.link<0 and four.new=='появляется новый владелец —' and five.kind==0 then
        here.new=start..stamp..cited(one)
        four.new='получает'
        writer(a,five)
        return
    end
    if s=='Произведение связано с дача' and six and one.kind==0 and three.kind==6 and five.kind==0
        and one.new:find('^взяткиthe ') and four.new=='под влиянием' then
        local post=two.new:match('^as the (.+) of$')
        if post then
            here.new=start..at(six)
            one.new=one.new:gsub('^взяткиthe ','')
            two.new='начинает брать взятки на посту «'..G.legend_office(post)..'» в сообществе'
            quoted(three)
            four.new='. К этому склоняет'
            return
        end
    end
    if s=='Произведение связано с' and three and one.kind==0 and three.kind==6 and one.new:find('^растратаthe ') then
        local post=two.new:match('^as the (.+) of$') or two.new:match('^as an? (.+) of$')
        if post then
            here.new=start..at(four)
            one.new=one.new:gsub('^растратаthe ','')
            two.new='совершает растрату на посту «'..G.legend_office(post)..'» в сообществе'
            quoted(three)
            return
        end
    end
    local topic=name or s:match('^Произведение связано с (.+)$')
    if topic and topic:find('[a-zA-Z]') and account(a,i,(topic:gsub('^the ',''))) then return end
    if s=='Произведение связано с' and three and one.kind==0 and three.kind==0
        and one.new:find("'s$") and two.new=='cornering of' then
        here.new='В произведении рассказано, как '
        one.new=one.new:sub(1,-3)
        two.new=G.terms.clause[two.new]..' своего противника. Противник —'
        return
    end
    if s:find('^Произведение связано с родословной the ') and one.kind==0 then
        here.new=s:gsub('^Произведение связано с родословной the ','В произведении описана родословная. Её герой — ')
        return
    end
    if s=='Произведение связано с' and two and two.new=='surprising of' then
        account(a,i,'surprising of')
        return
    end
    if s=='Произведение связано с неудачная попытка со стороны' and five and two.new=='коррумпировать' and four.new=='in' then
        here.new='В произведении рассказано, как '..at(six)
        two.new='безуспешно пытается вовлечь в заговор другого персонажа. Цель —'
        three.new=three.new..'.'
        four.new='Дело происходит в поселении'
        quoted(five)
        return
    elseif s=='Произведение связано с коррумпирование' and five and two.new=='by' and four.new=='in' then
        here.new='В произведении рассказано, как '..at(six)
        two.new='присоединяется к заговору. Инициатор —'
        three.new=three.new..'.'
        four.new='Дело происходит в поселении'
        quoted(five)
        return
    end
    if s=='Произведение связано с a foot race held by' and four and two.new=='in' then
        here.new='В произведении описан забег. Его устраивает сообщество'
        quoted(one)
        two.new='в поселении'
        quoted(three)
        four.new=date(four.new:gsub('^as part of (.-) in the ','на празднике «%1» in the '))
    elseif s=='Произведение связано с' and three and two.new=='attack on' then
        here.new='В произведении описано нападение. Нападающий —'
        one.new=one.new:gsub("'s$",'')
        two.new='. Цель нападения —'
    elseif s=='Произведение связано с' and one.kind==6 and one.new:find('%.$') then
        here.new='Тема произведения — сообщество'
        quoted(one)
    elseif name=='marriage of' and four and two.new=='и' then
        here.new=start..at(four)
        four.new='вступают в брак'..four.new
    elseif name=='denial of apprenticeship of' and five and two.new=='under' and four.new=='in' then
        here.new=start..at(six)
        two.new='просит взять себя в ученики.'
        three.new=G.cap(three.new)
        four.new='отказывает в этой просьбе в поселении'
        quoted(five)
    elseif (name=='apprenticeship of' or name=='former apprenticeship of') and three and two.new=='under' then
        if name=='apprenticeship of' then
            here.new=start..at(four)
            two.new='начинает учиться. Наставник —'
        else
            here.new='В произведении рассказано, у кого '..at(four)
            two.new='проходит обучение. Наставник —'
        end
    elseif name=='studies of' and four and two.new=='in' then
        local why=four.new:match('^(in order to be with the master) ') or four.new:match('^(in order to pursue scholarship) ')
        if why then four.new=four.new:sub(#why+2) end
        here.new=start..at(four)
        two.new='переезжает учиться в поселение'
        quoted(three)
        if why then four.new=', '..(G.terms.clause[why] or 'чтобы быть рядом с наставником')..four.new end
    elseif name and three and two.new=='in' then
        local before,after=name:match('^career change from (.-) to (.-) of$')
        local title=name:match('^authoring of (.-) by$')
        if title or before then
            here.new=start..at(four)
            if title then two.new='пишет сочинение «'..G.booktitle(title)..'» в поселении'
            else two.new='меняет профессию «'..before..'» на профессию «'..after..'» в поселении' end
            quoted(three)
        end
    end
end
-- Cards and Legends share these sentences, even when the item and author
-- occupy different links. Only consume a whole sentence within one run.
local topics=G.labels('It concerns ',{'Произведение связано с ','Тема произведения — '})
local forms={
    {'musical_forms',G.labels(' as a musical form',{' как музыкальный жанр'})},
    {'poetic_forms',G.labels(' as a poetic form',{' как поэтический жанр'})},
    {'dance_forms',G.labels(' as a dance form',{' как танцевальный жанр'})},
}
local credits={
    {G.labels('For lyrics, the composer has selected ',{'В качестве текста автор выбрал ',
        'В качестве текста автор выбирает ','Композитор выбрал текст '}),'Композитор выбрал текст '},
    {G.labels('For musical accompaniment, the choreographer has selected ',
        {'В качестве музыкального аккомпанемента хореограф выбрал ','Для сопровождения танца хореограф выбрал музыку '}),
        'Для сопровождения танца хореограф выбрал музыку '},
}
local function artwork(s)
    -- Older worlds use the specific genre «поэма» for any poem.
    if s=='Жанр — поэма' then return 'Жанр — стихотворение' end
    if s:find('^Это поэма «') then return (s:gsub('^Это поэма «','Это стихотворение «')) end
    if s:find('^Поэма «') then return (s:gsub('^Поэма «','Стихотворение «')) end
    if s:find('^На свитке — поэма «') then return (s:gsub('^На свитке — поэма «','На свитке — стихотворение «')) end
    if s=='Произведение не имеет конкретной темы' or s=='The work has no particular subject' then
        return 'У произведения нет определённой темы'
    end
    if s=='Работа состоит из одной главы' or s=='The work has a single chapter' then
        return 'В произведении одна глава'
    end
    local topic=G.after_label(s,topics)
    if topic then
        for _,form in ipairs(forms) do
            for _,ending in ipairs(form[2]) do
                if #topic>#ending and topic:sub(-#ending)==ending then
                    local label=G.form_topic(form[1],topic:sub(1,-#ending-1))
                    if label then return 'Тема произведения — '..label end
                end
            end
        end
    end
    for _,credit in ipairs(credits) do
        local name=G.after_label(s,credit[1])
        if name then
            if name:match('^«[^«»]+»$') then return credit[2]..name end
            if name:find('[«»"]') then return end
            local label=G.booktitle(name)
            if label and label~='' then return credit[2]..'«'..label:gsub('«(.-)»','"%1"')..'»' end
        end
    end
end
function G.work_details(s,other)
    local first,keep,out=1,1,{}
    for stop,last in G.boundaries(s,'%. *') do
        local sentence=s:sub(first,stop-1)
        local result=artwork(sentence) or other and other(sentence)
        if result then
            out[#out+1]=s:sub(keep,first-1)..result
            keep=stop
        end
        first=last+1
    end
    if keep==1 then return s end
    return table.concat(out)..s:sub(keep)
end
function G.legend_chapters(a)
    for i,p in ipairs(a) do
        if p.link<0 then
            p.new=ideas(p.new)
            local next=a[i+1]
            if next and next.link>=0 then
                local kind=p.new:match('^Тема произведения — (.+)$')
                if next.kind==0 and G.terms.role[kind] then
                    p.new='Тема произведения — '..G.terms.role[kind][1]
                elseif p.new=='получает должность «владыка» в beastsе of' and next.kind==6 then
                    p.new='получает должность «повелитель зверей» в сообществе'
                    quoted(next)
                elseif p.new:find('^and the ') and (next.kind==0 or next.kind==7) then
                    p.new='и '..p.new:sub(9)
                elseif next.kind==-1 and p.new:find('^the ') then
                    local parchment=p.new:match('^the (.+) пергаментный свиток$')
                    local cover=p.new:match('^the (.+)%-переплётный кодекс$')
                    local sheet=p.new:match('^the (.+) свиток$')
                    if parchment then p.new='свиток из пергамента '..G.inflect(parchment,2)
                    elseif cover then p.new='кодекс в переплёте из '..G.gen(cover)
                    elseif sheet then p.new='свиток из '..G.gen(sheet) end
                end
            end
            local s=p.new
            if s:find('глава охватывает',1,true) or s:find('It охватывает',1,true) then chapter(a,i)
            elseif s:find('^Тема произведения') or s:find('^Произведение связано с') or s:find('^В произведении ') then subject(a,i) end
            p.new=p.new:gsub('как в ([a-z ]+) of (%d+) году',function(season,year)
                local name=G.d.whenl['the '..season]
                if name then return 'как '..name..' '..year..' года' end
            end)
            p.new=G.work_details(G.trim(p.new))
        end
    end
end
return {}
end
