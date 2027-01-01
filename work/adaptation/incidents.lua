-- A figure can injure the same opponent several times in one month.
-- Confirm the actual body part, not just the two names and the date.
return function(G)
local I={}
G.incidents=I
local wounds,pets,thefts,groups,prizes
function I.clear()
    wounds,pets,thefts,groups,prizes={},{},{},{},{}
end
-- The group number is local to the site. Several thieves can act together
-- and the first one listed need not be the one who took this object.
function I.collection(c,kind)
    if c.site<0 or not c.ordinal or c.ordinal<1 or not c.events then return end
    local actors=kind=='BEAST_ATTACK' and c.attacker_hf or c.thief_hf
    if not actors or #actors==0 then return end
    local group={site=c.site,kind=kind,number=c.ordinal,members={}}
    for i=0,#actors-1 do group.members[actors[i]]=true end
    for i=0,#c.events-1 do
        local id=c.events[i]
        if groups[id]==nil then groups[id]=group else groups[id]=false end
    end
end
local function key(actor,target,stamp,kind,part)
    return table.concat({actor,target,stamp,kind,part},'/')
end
local hands={['левая кисть']='левой руке',['правая кисть']='правой руке',
    ['левая ступня']='левой ноге',['правая ступня']='правой ноге'}
local actions={
    ['разбивает']={0,'smashed'},['раздробляет']={0,'smashed'},
    ['отсекает']={1,'severed'},['рассекает']={1,'slashed'},['вырезает']={1,'cut out'},
    ['пронзает']={2,'pierced'},['выкалывает']={2,'gouged out'},['срывает']={2,'ripped off'},
    ['отрывает']={3,'tore off'},['вырывает']={3,'tore out'},['разрывает']={3,'tore'},
}
local function part_name(s)
    local digit,place=s:match('^(.-), (.+)$')
    if digit and hands[place] and (digit:find(' палец$') or digit:find(' палец ноги$')) then
        return digit:gsub(' палец ноги$',' палец')..' на '..hands[place]
    end
    local bp=G.encounters.body(s)
    if bp then return G.inflect(bp,4) end
end
local function injury(e,raws,stamp,date)
    local u,v=e.wounder,e.woundee
    if u<0 or v<0 or u==v or e.woundee_race<0 or e.woundee_race>=#raws then return end
    local castes=raws[e.woundee_race].caste
    if e.woundee_caste<0 or e.woundee_caste>=#castes then return end
    local info=castes[e.woundee_caste].body_info
    local parts=info and info.body_parts
    if not parts or e.body_part<0 or e.body_part>=#parts then return end
    local names=parts[e.body_part].name_singular
    if #names==0 then return end
    local source=names[0].value
    local name=part_name(source)
    if not name or name:find('[a-zA-Z]') then return end
    local ref=key(u,v,stamp,e.injury_type,G.inflect(source,4))
    local row=wounds[ref]
    if row==false then return end
    if row and (row.part~=name or row.site~=e.site or row.region~=e.region) then
        wounds[ref]=false
    elseif not row then
        wounds[ref]={date=date,part=name,site=e.site,region=e.region}
    end
end
local function domestication(e,raws,stamp,date)
    if #e.group~=1 or #e.pets~=1 or e.group[0]<0 or e.pets[0]<0 or e.pets[0]>=#raws then return end
    local place,kind
    if e.region>=0 then place,kind=e.region,4
    elseif e.layer>=0 then place,kind=e.layer,5
    else return end
    local names=raws[e.pets[0]].name
    local name=names[1]
    if not name or name=='' or name:find('[a-zA-Z]') then return end
    local object=G.inflect(name,4)
    if object==name and not G.cases[name] then return end
    -- With indeclinable nouns (кеа) DF can display the adjective in the
    -- singular. Both spellings refer to the species in this event.
    for _,shown in ipairs({name,names[0]}) do
        if shown~='' and not shown:find('[a-zA-Z]') then
            local ref=key(e.group[0],place,stamp,kind,shown)
            local row=pets[ref]
            if row==nil then pets[ref]={date=date,object=object}
            elseif row and row.object~=object then pets[ref]=false end
        end
    end
end
-- Unnamed loot has no link. Never choose a different object from a
-- simultaneous theft. Use the actual words from this paragraph.
local ornaments={['статуэтка']='статуэтку',['корона']='корону',['серьга']='серьгу',
    ['скипетр']='скипетр',['браслет']='браслет',['кольцо']='кольцо',['амулет']='амулет'}
local tusks={['кабан']='клыка кабана',['тролль']='бивня тролля'}
local function loot(s)
    if not s or s:find('[a-zA-Z]') then return end
    local animal,item=s:match('^рог (.+) ([^ ]+)$')
    if animal and ornaments[item] then return ornaments[item]..' из рога '..animal end
    animal,item=s:match('^([^ ]+) слоновая костян[^ ]+ ([^ ]+)$')
    if tusks[animal] and ornaments[item] then return ornaments[item]..' из '..tusks[animal] end
    s=s:gsub('^поджелудочную железа ','поджелудочную железу ')
       :gsub('из хрустали$','из хрусталя'):gsub('^яйцо голубую сойку$','яйцо голубой сойки')
       :gsub('^яйцо ехидну$','яйцо ехидны')
    if s:match(', [\011\012]$') then
        s=s:gsub('рыба%-клоун, ','рыбу-клоуна, '):gsub('рыба, ','рыбу, ')
           :gsub('черепаха, ','черепаху, '):gsub('алоза, ','алозу, ')
           :gsub('сырой пещерный рак, ','сырого пещерного рака, ')
           :gsub('^пещерный рак, ','пещерного рака, '):gsub(', ([\011\012])$',' (%1)')
    end
    return s
end
local function theft_key(who,stamp,site,building,stash,artifact)
    return table.concat({who,stamp,site,building,stash,artifact},'/')
end
local orders=G.words('первый второй третий четвёртый пятый шестой седьмой восьмой девятый десятый '..
    'одиннадцатый двенадцатый тринадцатый четырнадцатый пятнадцатый шестнадцатый семнадцатый восемнадцатый девятнадцатый',' ')
local function theft_number(group,q,place)
    if group.kind~='THEFT' then return end
    local n,title=group.number,q.title
    if n==1 and (q.slab or q.theft=='' or title:match('^во время события «Кража в [^«»()]+»$')) then return '' end
    local num=title:match('^во время события «Кража в [^«»()]+ %((%d+)%-й случай%)»$')
    local word=q.theft or title:match('^во время события «([^ ]+) кража в [^«»()]+»$')
    if num and tonumber(num)==n then word=num..'-я'
    elseif not word or not orders[n] or G.d.ordf[G.cap(orders[n])]~=word then return end
    local origin=G.origin(place)
    if origin then return 'Это была '..G.uncap(word)..' кража в истории '..origin:gsub('^[^ ]+ ','')..'.' end
end
-- A generated rampage title repeats the linked names, but in the
-- translated language of the world. Say each name just once.
local function raid(group,q,w,find,actor,who,place)
    if group.kind~='BEAST_ATTACK' then return end
    local n,title=group.number,q.title
    local word=orders[n]
    local prefix=word and G.cap(word) or n..'-й'
    local named=n==1 and title:match('^во время события «Нападение [^«»]+ на [^«»]+»$')
       or n>1 and title:match('^во время события «([^ ]+) набег на [^«»]+%. Нападающий — [^«»]+»$')==prefix
    local collective=n==1 and title:match('^во время события «Буйство [^«»]+%. Место — [^«»]+»$')
       or n>1 and word and title:match('^во время события «([^ ]+) буйство [^«»]+%. Место — [^«»]+»$')==G.cap(G.agree(word,3))
    if not named and not collective and q.attack~=(n==1 and '' or prefix) then return end
    local location=G.location(place,true)
    if not location then return end
    if not who:find(' %([^()]+%)$') then
        local fig=find(w.history.figures,actor)
        local races=w.raws.creatures.all
        if not fig or not fig.race or fig.race<0 or fig.race>=#races then return end
        local raw=races[fig.race]
        local caste=fig.caste and fig.caste>=0 and fig.caste<#raw.caste and raw.caste[fig.caste]
        local kind=caste and caste.caste_name[0] or raw.name[0]
        if not kind or kind=='' or kind:find('[a-zA-Z]') then return end
        if title:find('-зомби',1,true) then kind=kind..'-зомби' end
        who=who..' ('..kind..')'
    end
    local num=n==1 and '' or n==3 and 'третьего ' or word and word:sub(1,-3)..'ого ' or n..'-го '
    return who,'во время '..num..'набега на '..location:gsub('^[^ ]+ ','')
end
-- Two events can even share the actor, place, stash and displayed month.
-- Match the ordinal in this paragraph, or leave the original title alone.
local function episode(fact,q,site,actor,place,w,find,who)
    local match,attack,summary
    for _,id in ipairs(fact) do
        local group=groups[id]
        if group and group.site==site and group.members[actor] then
            local label,action=raid(group,q,w,find,actor,who,place)
            local number=theft_number(group,q,place)
            if action or number then
                if match then return end
                match,attack,summary=label or who,action,number
            end
        end
    end
    return match,attack,summary
end
local function source(p,first,passive)
    local i=first
    if p[i] and p[i].kind==7 then
        if not p[i].structure or p[i].structure<0 or not p[i+1] or p[i+1].link>=0
            or (passive and p[i+1].raw~='in') or (not passive and p[i+1].new~='в') then return end
        i=i+2
    end
    if not p[i] or p[i].kind~=1 or not p[i].id then return end
    if i~=first and p[first].id~=p[i].id then return end
    return i
end
local function active(p)
    local first,item,artifact=4,nil,-1
    if p[4].kind==3 or p[4].kind==2 then
        if p[3].new~='похищает' or not p[4].id or p[4].id<0 or p[5].link>=0 or p[5].new~='из' then return end
        first,artifact=6,p[4].id
    else
        item=loot(p[3].new:match('^похищает (.+) из$'))
        if not item then return end
    end
    local i=source(p,first,false)
    if not i then return end
    local title,rest
    if #p==i and artifact>=0 and p[i].new:find('%.$') then
        title,rest='','.'
    elseif (#p==i+1 or #p==i+2) and p[i+1].link<0 then
        title,rest=p[i+1].new:match('^(во время события «.+»)(.*)$')
    end
    if not title then return end
    local stash=-1
    if #p==i+2 then
        if rest~=' и уносит в' or p[i+2].kind~=1 or not p[i+2].id or p[i+2].id<0 then return end
        stash=p[i+2].id
    elseif rest~='.' then return end
    return {first=first,site=i,actor=2,stamp=p[1].new,artifact=artifact,item=item,stash=stash,title=title}
end
-- DF reverses the order on long site histories. Keep every link in
-- its original position, including the building before the town.
local function passive(p)
    local row=p[1].stolen
    local first,item,artifact,stash=2,nil,-1,-1
    if (p[2].kind==2 or p[2].kind==3) and p[2].id>=0 and p[3].raw=='was stolen from' then
        first,artifact=4,p[2].id
    elseif row and row.item then
        item=loot(G.inflect(row.item,4))
        if not item then return end
    else return end
    local i=source(p,first,true)
    if not i or not p[i+2] or p[i+1].link>=0 or p[i+1].raw~='by' or p[i+2].kind~=0 then return end
    if row then
        if not p[i+3] or p[i+3].link>=0 then return end
        if #p==i+4 and p[i+4].kind==1 and p[i+4].id and p[i+4].id>=0 then stash=p[i+4].id
        elseif #p~=i+3 then return end
    elseif #p~=i+2 then return end
    return {first=first,site=i,actor=i+2,stamp=row and row.stamp or p[1].new,artifact=artifact,
        item=item,stash=stash,title='',attack=row and row.attack,theft=row and row.theft}
end
function I.theft(p,page,w,find,proper,figure,report)
    if #p<5 or p[1].link>=0 or p[3].link>=0 or not p[2].id then return end
    local q
    if p[2].kind==0 then q=active(p) else q=passive(p) end
    if not q then return end
    local first,i,j=q.first,q.site,q.actor
    local b=first==i and -1 or p[first].structure
    local actor,site,artifact,stash=p[j].id,p[i].id,q.artifact,q.stash
    if not actor or actor<0 or (j~=2 and artifact<0 and page.site~=site) then return end
    local fact=thefts[theft_key(actor,q.stamp,site,b,stash,artifact)]
    if not fact then return end
    if page.id~=actor and page.site~=site and (stash<0 or page.site~=stash)
       and (artifact<0 or page.artifact~=artifact)
       and (b<0 or page.building_site~=site or page.structure~=b) then return end
    local item,title,label,noun=q.item,q.title
    -- Inscribed slabs, books and scrolls share a link type. The object
    -- record supplies both the title and the accusative noun in either order.
    if artifact>=0 then
        local name,_,acc=G.manuscripts.title(w,p[first-2],find)
        if not name then return end
        label,noun=name,acc
    end
    local shown=j==2 and p[j].new or p[j].raw:gsub('^the ','')
    local who,gender=figure(w.history.figures,actor,1,shown)
    local verb=who and report(gender,'stole')
    local place=find(w.world_data.sites,site)
    local name,where=proper(place),G.location(place,false)
    if not verb or not name or not where then return end
    local building,town
    if b>=0 then
        local label,form=G.construction.description(place,b,find)
        local origin=G.origin(place)
        if not label or not form or not origin then return end
        where=(form[1]=='рынок' and 'на ' or 'в ')..form[3]
        building,town='«'..label..'»',origin:gsub('^[^ ]+ ','')
    end
    local repeated=title:match('^во время события «Кража предмета "([^"]+)" в поселении "[^"]+"»$')
    q.slab=repeated and noun=='плиту' and G.lower('«'..repeated..'»')==G.lower(label)
    local participant,attack,summary=episode(fact,q,site,actor,place,w,find,who)
    if (q.attack or q.theft) and not participant then return end
    if participant then who,title=participant,'' end
    if attack then
        if building then town=attack else where=attack end
    end
    local last=j==2 and i or j
    local stop=summary and summary~='' or stash<0 and title==''
    if stash>=0 then
        local dest=find(w.world_data.sites,stash)
        local target,into=proper(dest),G.location(dest,true)
        local carried=report(gender,'took the loot')
        if not target or not into or not carried then return end
        local lead=(title=='' and '' or title..' ')..'и '
        if summary and summary~='' then
            local pronoun=gender=='neuter' and 'оно' or gender and 'она' or 'он'
            lead=summary..' Затем '..pronoun..' '
        end
        p[last+1].new,p[last+2].new=lead..carried..' '..into,target..'.'
    elseif stop and p[last+1] then
        p[last+1].new=summary or ''
    end
    p[1].new,p[j].new,p[i].new=fact.date,who,name
    if stop then p[last].new=p[last].new..'.' end
    if j~=2 then
        if item then
            p[1].new,p[i+1].new=fact.date..' '..where,item..' '..verb
        else
            p[1].new,p[2].new,p[3].new=fact.date..' '..noun,label,where
            p[i+1].new=verb
        end
    elseif item then
        p[3].new=verb..' '..item..' '..where
    else
        p[3].new,p[4].new,p[5].new=verb..' '..noun,label,where
    end
    if building then p[first].new,p[first+1].new=building,town end
    return true
end
-- ITEM_STOLEN also covers confiscation, spoils and recovery. The method,
-- not the item's previous owner or the outcome of a battle, decides the verb.
local function prize_key(stamp,method,id,actor,site,building,context,other)
    return table.concat({stamp,method,id,actor,site,building,context,other},'/')
end
-- When name_only is set, the item already existed. Its history reports
-- why a name was chosen rather than who manufactured it.
local function name_record(e,stamp,date)
    local why=e.circumstance
    if e.artifact_id<0 or e.creator_hfid<0 or not why or not e.reason then return end
    local other
    if why.type==229 and e.reason.type==-1 then other=why.data.Defeated
    elseif (why.type==230 or why.type==231) and e.reason.type==69 then
        other=e.reason.data.sanctify_hf
    end
    if not other or other<0 or other==e.creator_hfid then return end
    local k=prize_key(stamp,'name',e.artifact_id,e.creator_hfid,e.site,-1,why.type,other)
    if prizes[k]==nil then prizes[k]={date=date} else prizes[k]=false end
end
local function prize_record(e,stamp,date)
    if (e.theft_method~=1 and e.theft_method~=2 and e.theft_method~=3) or e.item<0 or e.histfig<0 or e.region>=0 or e.layer>=0 or e.stash_site>=0
        or not e.circumstance or e.reason.type~=-1 then return end
    local why=e.circumstance
    local other
    if why.type==233 and e.site>=0 and e.theft_method~=3 then
        local id=why.data.HistEventCollection
        if not id or id<0 then return end
        local k=prize_key(stamp,e.theft_method,e.item,e.histfig,e.site,e.structure,233,-1)
        if prizes[k]==nil then
            prizes[k]={date=date,id=e.id,campaign=id,year=e.year,seconds=e.seconds}
        else prizes[k]=false end
        return
    elseif why.type==-1 and e.theft_method==1 then other=-1
    elseif why.type==232 then other=why.data.Murdered
    elseif why.type==229 then other=why.data.Defeated end
    if not other or other<0 and why.type~=-1 or other==e.histfig then return end
    local k=prize_key(stamp,e.theft_method,e.item,e.histfig,e.site,e.structure,why.type,other)
    if prizes[k]==nil then prizes[k]={date=date} else prizes[k]=false end
end
local function past(stem,gender)
    return stem..(gender=='neuter' and 'о' or gender and 'а' or '')
end
-- After DF rearranges a trophy sentence, the first two links can be
-- adjacent. In a duel without a named site the defeated person comes first.
local function victory(p,page,w,find,proper,figure)
    local duel=#p==6 and p[3].kind==0 and p[4].new=='забирает' and p[6].new=='как трофей.'
    local stamp,actor,target,obj,site
    if duel then
        if p[1].link>=0 or p[4].link>=0 or p[6].link>=0 then return end
        stamp=p[1].new:match('^(.-) после победы над$')
        actor,target,obj,site=3,2,5,-1
    elseif (#p==8 or #p==9 and p[9].link<0 and p[9].new=='') and p[3].new=='побеждает'
        and p[5].new=='в' and p[6].kind==1 and p[7].new=='и забирает в качестве трофея' then
        for i=1,7,2 do if p[i].link>=0 then return end end
        stamp=p[1].new
        actor,target,obj,site=2,4,8,p[6].id
    end
    if not stamp or not site or p[actor].kind~=0 or p[target].kind~=0 or p[obj].kind~=2 then return end
    local item,who,other=p[obj].id,p[actor].id,p[target].id
    if not item or not who or not other then return end
    if page.artifact~=item and page.id~=who and page.id~=other and (site<0 or page.site~=site) then return end
    local fact=prizes[prize_key(stamp,2,item,who,site,-1,229,other)]
    if not fact then return end
    local label=G.manuscripts.title(w,p[obj],find)
    local name,gender=G.participant_name(w,find,figure,p[actor],1)
    local opponent=G.participant_name(w,find,figure,p[target],4)
    if not label or not name or not opponent then return end
    local verb=past('забрал',gender)
    if duel then
        p[1].new,p[2].new,p[3].new=fact.date..', победив',opponent..',',name
        p[4].new,p[5].new=verb..' артефакт',label
    else
        local place=find(w.world_data.sites,site)
        local at,town=G.location(place,false),proper(place)
        if not at or not town then return end
        p[1].new,p[2].new,p[3].new,p[4].new=fact.date,name,past('победил',gender),opponent
        p[5].new,p[6].new,p[7].new,p[8].new=at,town,'и '..verb..' как трофей артефакт',label..'.'
    end
    return true
end
local function memorial(s)
    return s=='in order to sanctify' or s=='чтобы освещать' or s=='чтобы почтить память'
end
local function naming(p,page,w,find,proper,figure)
    local n=#p
    if n~=6 and n~=8 and n~=9 or p[2].kind~=2 then return end
    for i=1,n,2 do if p[i].link>=0 then return end end
    local actor,source,site,why
    if n>=8 and p[3].raw=='received its name in' and p[4].kind==1 and p[5].raw=='from' then
        if n==8 and p[7].raw=='after defeating' then why=229
        elseif n==9 and memorial(p[7].raw) then
            if p[9].raw=='as the item was a favorite possession.' or p[9].raw=='поскольку это была любимая вещь.' then why=230
            elseif p[9].raw=='by preserving a part of the body.' or p[9].raw=='благодаря сохранению части тела.' then why=231 end
        end
        if not why then return end
        actor,source,site=6,8,4
    elseif n==6 and p[3].raw=='received its name from' and p[5].raw=='after defeating' then
        actor,source,why=4,6,229
    elseif n>=8 and p[3].new:find('^получает своё имя в ') and p[4].kind==1 and p[5].new=='Имя даёт' then
        if n==8 and (p[7].new=='после победы над' or p[7].new=='Этому предшествует победа в бою. Поверженный противник —') then
            why=229
        elseif n==9 and p[7].new=='Так чтят память о персонаже' then
            if p[9].new=='Это любимая вещь того, в чью честь назван предмет.' then why=230
            elseif p[9].new=='Для этого сохраняют часть останков.' then why=231 end
        end
        if not why then return end
        actor,source,site=6,8,4
    elseif p[3].new=='получает имя в' and n==8 and p[4].kind==1 and p[5].new=='от'
        and p[7].new=='после победы над' then
        actor,source,site,why=6,8,4,229
    elseif p[3].new=='получает имя от' and n==6 and p[5].new=='после победы над' then
        actor,source,why=4,6,229
    elseif p[3].new=='получает имя от' and n==8 and p[8].kind==1 then
        if p[5].new=='Так чтят память о персонаже' then
            if p[7].new=='Это любимая вещь того, в чью честь назван предмет. Это происходит в' then why=230
            elseif p[7].new=='Для этого сохраняют часть останков. Это происходит в' then why=231 end
        elseif memorial(p[5].raw) then
            if p[7].raw=='as the item was a favorite possession в' or p[7].raw=='поскольку это была любимая вещь в' then why=230
            elseif p[7].raw=='by preserving a part of the body в' or p[7].raw=='благодаря сохранению части тела в' then why=231 end
        end
        if not why then return end
        actor,source,site=4,6,8
    end
    if not actor or p[actor].kind~=0 or p[source].kind~=0 then return end
    local id,u,v,s=p[2].id,p[actor].id,p[source].id,site and p[site].id or -1
    if not id or not u or not v or site and s<0 then return end
    if page.artifact~=id and page.id~=u and page.id~=v and (not site or page.site~=s) and page.mode~=9 then return end
    local stamp=p[1].new:gsub(' артефакт получает имя$',''):gsub(' артефакт$','')
    local fact=prizes[prize_key(stamp,'name',id,u,s,-1,why,v)]
    if not fact then return end
    local label=G.manuscripts.title(w,p[2],find)
    local name,gender=G.participant_name(w,find,figure,p[actor],1)
    local other,sex=G.manuscripts.participant(w,find,figure,p[source],why==229 and 4 or 2)
    if not name or not label or not other then return end
    local at,town
    if site then
        local place=find(w.world_data.sites,s)
        at,town=G.location(place,false),proper(place)
        if not at or not town then return end
    end
    if why~=229 then
        local what=why==230 and 'любимой вещи' or 'реликвии с частицей останков'
        local whose=sex==true and 'её' or 'его'
        if n==9 then
            p[1].new,p[2].new=fact.date..' артефакт получил имя',label
            p[3].new,p[4].new,p[5].new,p[6].new=at,town..'.','Так',name
            p[7].new,p[8].new=past('почтил',gender)..' память',other..','
            p[9].new=why==230 and 'дав имя '..whose..' любимой вещи.'
                or 'сохранив частицу '..whose..' останков как реликвию.'
            return true
        end
        p[1].new,p[2].new,p[3].new,p[4].new=fact.date..' имя',label,'',name
        p[5].new,p[6].new=past('дал',gender)..' '..what,other..','
        p[7].new,p[8].new='почтив '..whose..' память '..at,town..'.'
        return true
    end
    p[1].new=fact.date..' артефакт получил имя'
    p[2].new=label..(site and '' or '.')
    if site then p[3].new,p[4].new=at,town..'.' end
    p[actor-1].new,p[actor].new='Так его '..past('назвал',gender),name..','
    p[source-1].new,p[source].new='победив',other..'.'
    return true
end
-- A site's main event can be a sack, a conquest or a destruction. Keep
-- its own ordinal and check that this item was actually listed in the episode.
local episodes={[1]={'разрушение','разрушении','разрушения'},[47]={'разгром','разгроме','разграбления'},
                [48]={'завоевание','завоевании','завоевания'},[50]={'завоевание','завоевании','завоевания'}}
local function conquest(fact,place,tail,seized,w,find)
    local list=w.history.event_collections
    local c=list and list.all and find(list.all,fact.campaign)
    if not c or df.history_event_collection_type[c:getType()]~='SITE_CONQUERED'
        or c.site~=place.id or c.start_year~=fact.year or c.start_seconds~=fact.seconds then return end
    local act,number=episodes[c.main_event_type],c.ordinal
    if not act or number<1 then return end
    local found=false
    for i=0,#c.events-1 do if c.events[i]==fact.id then found=true break end end
    if not found then return end
    local word=orders[number]
    if not word then return end
    if seized and tail.raw:find('^Это происходит во время ') then
        local order=number==1 and '' or number==3 and 'третьего ' or word:sub(1,-3)..'ого '
        if tail.raw~='Это происходит во время '..order..act[3]..' поселения.' then return end
    elseif seized or tail.raw:find('^during The ') then
        local title=tail.raw:match('^during The (.-) of .+%.$')
        local noun=c.main_event_type==47 and 'Мародёрство' or G.cap(act[1])
        if not title or title~=(number==1 and '' or G.cap(word)..' ')..noun then return end
    else
        local text=tail.new:match('^как добычу%. Событие носит имя «([^«»]+)»%.$')
        local expected=number==1 and act[1] or
            (c.main_event_type==47 and word or G.agree(word,3))..' '..act[1]
        if not text or G.uncap(text):find(expected..' ',1,true)~=1 then return end
    end
    local count=number==1 and '' or number==3 and 'третьем ' or word:sub(1,-3)..'ом '
    local origin=G.origin(place)
    if origin then return 'при '..count..act[2]..' '..origin:gsub('^[^ ]+ ','') end
end
local function plunder(p,page,w,find,proper,figure)
    local n=#p
    if n~=7 and n~=9 or p[n-1].kind~=1 or p[4].kind~=2 and p[4].kind~=3 then return end
    for i=1,n,2 do if p[i].link>=0 then return end end
    local id,u,s,b=p[4].id,p[2].id,p[n-1].id,-1
    if not id or not u or not s then return end
    if n==9 then
        if p[5].new~='из здания' or p[6].kind~=7 or p[6].id~=s or p[7].new~='в поселении' then return end
        b=p[6].structure
        if not b or b<0 then return end
    elseif p[5].new~='из' then return end
    if page.artifact~=id and page.id~=u and page.site~=s
        and (b<0 or page.building_site~=s or page.structure~=b) then return end
    local fact=prizes[prize_key(p[1].new,2,id,u,s,b,233,-1)]
    if not fact then return end
    local place=find(w.world_data.sites,s)
    local at=place and conquest(fact,place,p[n],false,w,find)
    local town=proper(place)
    if not at or not town then return end
    local label,_,noun=G.manuscripts.title(w,p[4],find)
    local actor,gender=G.participant_name(w,find,figure,p[2],1)
    if not label or not actor then return end
    if b>=0 then
        local building,form=G.construction.description(place,b,find)
        if not building or not form or not form[4] then return end
        p[5].new=(form[1]=='рынок' and 'с ' or 'из ')..form[4]
        p[6].new='«'..building..'»'
    end
    p[1].new,p[2].new=fact.date,actor
    p[3].new,p[4].new=past('захватил',gender)..' как добычу '..noun,label
    p[n-2].new,p[n-1].new,p[n].new=at,town..'.',''
    return true
end
local function seizure(p,page,w,find,proper,figure,method)
    local n=#p
    if n~=7 and n~=9 and (n~=6 or method~=1) then return end
    for i=1,n,2 do if p[i].link>=0 then return end end
    local a=n==9 and 8 or 6
    if p[a-2].kind~=1 or p[a].kind~=0 then return end
    local previous=p[a-1].raw~='by'
    if previous then
        local role=method==1 and 'Конфискацию проводит' or 'Добычу забирает'
        if p[a-1].raw~=role then return end
    end
    local id,u,s,b=p[2].id,p[a].id,p[a-2].id,-1
    if not id or not u or not s then return end
    if n==9 then
        if p[4].kind~=7 or p[4].id~=s or not (previous and p[5].raw:find('^в ') or p[5].raw=='in') then return end
        b=p[4].structure
        if not b or b<0 then return end
    end
    if page.artifact~=id and page.id~=u and page.site~=s
        and (b<0 or page.building_site~=s or page.structure~=b) then return end
    local stamp=p[1].new:gsub(' артефакт$','')
    local fact=prizes[prize_key(stamp,method,id,u,s,b,n>a and 233 or -1,-1)]
    if not fact then return end
    local label,_,noun=G.manuscripts.title(w,p[2],find)
    local actor,gender=G.manuscripts.participant(w,find,figure,p[a],1)
    local place=find(w.world_data.sites,s)
    local at,town=G.location(place,false),proper(place)
    if n>a and place then at=conquest(fact,place,p[n],true,w,find) end
    if not label or not actor or not at or not town then return end
    if b>=0 then
        local building,form=G.construction.description(place,b,find)
        if not building or not form or not form[4] then return end
        p[3].new=(form[1]=='рынок' and 'с ' or 'из ')..form[4]
        p[4].new='«'..building..'»'
    end
    if n>a then p[n].new='' end
    p[1].new,p[2].new=fact.date..' '..noun,label
    p[a-3].new,p[a-2].new=at,town
    p[a-1].new=method==1 and past('конфисковал',gender) or past('захватил',gender)..' как добычу'
    p[a].new=actor..'.'
    return true
end
function I.trophy(p,page,w,find,proper,figure)
    if p[2].kind==2 or p[2].kind==3 then
        local verb,tail=p[3].raw,p[#p].raw
        if verb=='was confiscated from' or verb:find('^конфискуют в ') or verb=='конфискуют из здания' then
            return seizure(p,page,w,find,proper,figure,1)
        end
        if verb=='was looted from' and tail:find('^during The ') or
            (verb:find('^уносят в ') or verb=='уносят из здания') and tail:find('^Это происходит во время ') then
            return seizure(p,page,w,find,proper,figure,2)
        end
    end
    if p[3].raw=='received its name in' or p[3].raw=='received its name from' or p[3].new=='получает имя в'
        or p[3].new=='получает имя от' or p[3].new:find('^получает своё имя в ') then
        return naming(p,page,w,find,proper,figure)
    end
    if p[2].kind==0 and p[3].new=='вывозит' then return plunder(p,page,w,find,proper,figure) end
    if p[2].kind==0 then return victory(p,page,w,find,proper,figure) end
    -- In the unreordered duel the item comes first. There is no place
    -- link, so its record must explicitly have no site or building.
    local duel=#p==6 and p[3].raw=='was looted by' and p[5].raw=='after defeating'
    if not duel and (#p~=8 or p[5].raw~='by' and not p[3].loot) then return end
    local a=duel and 4 or 6
    local action=p[3].loot or p[3].raw
    local outcome=p[a+1].loot or p[a+1].raw
    local method=duel and 2 or action=='was recovered from' and 3 or action=='was looted from' and 2
    local reason=outcome=='after murdering' and 232 or outcome=='after defeating' and 229
    if not method or not reason then return end
    for i=1,a+1,2 do if p[i].link>=0 then return end end
    if (p[2].kind~=2 and p[2].kind~=3) or not duel and p[4].kind~=1 or p[a].kind~=0 or p[a+2].kind~=0 then return end
    local item,site,who,other=p[2].id,duel and -1 or p[4].id,p[a].id,p[a+2].id
    if not item or not site or not duel and site<0 or not who or not other then return end
    if page.artifact~=item and page.id~=who and page.id~=other and (duel or page.site~=site) then return end
    local stamp=p[1].new:gsub(' артефакт$','')
    local fact=prizes[prize_key(stamp,method,item,who,site,-1,reason,other)]
    if not fact then return end
    local label,_,noun=G.manuscripts.title(w,p[2],find)
    local actor,gender=G.manuscripts.participant(w,find,figure,p[a],1)
    local victim=G.manuscripts.participant(w,find,figure,p[a+2],4)
    if not label or not actor or not victim then return end
    if not duel then
        local place=find(w.world_data.sites,site)
        local from,town=G.origin(place),proper(place)
        if not from or not town then return end
        p[3].new,p[4].new=from,town
    end
    p[1].new,p[2].new=fact.date..' '..noun,label
    p[a-1].new=method==3 and past('вернул',gender) or past('забрал',gender)..
        (reason==229 and ' как трофей' or ' как добычу')
    p[a].new=actor..','
    p[a+1].new,p[a+2].new=reason==232 and 'убив' or 'победив',victim..'.'
    return true
end
function I.record(e,kind,dates)
    local stamp,date=dates(e)
    if not stamp then return end
    if kind=='ARTIFACT_CREATED' then return name_record(e,stamp,date) end
    if kind=='ITEM_STOLEN' then
        if e.theft_method~=0 then return prize_record(e,stamp,date) end
        if e.histfig>=0 and e.site>=0 then
            local ref=theft_key(e.histfig,stamp,e.site,e.structure,e.stash_site,e.item)
            local fact=thefts[ref] or {date=date}
            fact[#fact+1]=e.id
            thefts[ref]=fact
        end
        return
    end
    local raws=df.global.world.raws.creatures.all
    if kind=='HIST_FIGURE_WOUNDED' then injury(e,raws,stamp,date)
    elseif kind=='HIST_FIGURE_NEW_PET' then domestication(e,raws,stamp,date) end
end
function I.apply(p,page,w,figure,report)
    if #p~=4 or p[1].link>=0 or p[3].link>=0 or not p[2].id or not p[4].id then return end
    local actor,other,stamp=p[2].id,p[4].id,p[1].new
    if p[4].kind==0 then
        local verb,part=p[3].new:match('^([^ ]+) (.+)$')
        local move=actions[verb]
        if not move then return end
        local row=wounds[key(actor,other,stamp,move[1],part)]
        if not row or (page.id~=actor and page.id~=other and page.site~=row.site and page.region~=row.region) then return end
        local who,gender=figure(w.history.figures,actor,1,p[2].new)
        local target=figure(w.history.figures,other,2,p[4].new)
        if not who or not target then return end
        local action=report(gender,move[2])
        if not action then return end
        p[1].new,p[2].new,p[3].new,p[4].new=row.date,who,action..' '..row.part..' у',target..'.'
        return true
    elseif p[4].kind==4 or p[4].kind==5 then
        local animal=p[3].new:match('^приручает местных животных %((.+)%) в$')
        if not animal or (page.id~=actor and page.region~=other and page.layer~=other) then return end
        local row=pets[key(actor,other,stamp,p[4].kind,animal)]
        if not row then return end
        local who,gender=figure(w.history.figures,actor,1,p[2].new)
        local action=who and report(gender,'tamed')
        if not action then return end
        local text=action..' '..row.object..' в'
        local regions=w.world_data.regions
        if p[4].kind==4 and regions and other>=0 and other<#regions then
            local region=regions[other]
            local place=region and region.index==other and G.region_name(region.name)
            if place then text=text..' краю' p[4].new='«'..place..'».' end
        end
        p[1].new,p[2].new,p[3].new=row.date,who,text
        return true
    end
end
end
