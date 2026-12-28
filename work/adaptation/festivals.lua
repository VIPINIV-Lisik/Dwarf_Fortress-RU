-- Legends can put several performances in the same month. Use the actual
-- schedule of the organising entity, never the order of the paragraphs.
return function(G)
local F={kinds={PERFORMANCE=true,COMPETITION=true,CEREMONY=true,PROCESSION=true}}
G.festivals=F
local index
function F.clear()
    index={}
end
local function key(stamp,group,site)
    return stamp..'/'..group..'/'..site
end
function F.record(e,kind,i,dates)
    if not e.entity or e.entity<0 or not e.site or e.site<0 or not e.occasion or e.occasion<0
        or not e.schedule or e.schedule<0 or not e.id or e.id<0 then return end
    local stamp,date=dates(e)
    if not stamp then return end
    local k=key(stamp,e.entity,e.site)
    local bucket=index[k] or {}
    index[k]=bucket
    -- Store no DF object or UI pointer between frames.
    bucket[#bucket+1]={kind='festival',id=e.id,slot=i,date=date,category=kind,
        year=e.year,seconds=e.seconds,occasion=e.occasion,schedule=e.schedule}
end

local shows={
    MUSICAL_PERFORMANCE={'musical_forms','исполнение','выступление музыкантов в стиле'},
    DANCE_PERFORMANCE={'dance_forms','исполнение','выступление танцоров в стиле'},
    POETRY_RECITAL={'poetic_forms','декламацию','чтение стихов в форме'},
}
-- Older labels sometimes displayed an adjective in slot 4 as a noun
-- before a hyphen. Check the entire alternate label against those same
-- word IDs, without changing the saved name or accepting a loose prefix.
local function verified(n,name,shown)
    if not name or not shown then return end
    if name==shown or G.lower(name)==G.lower(shown) then return name end
    if n.words[4]<0 or n.parts_of_speech[4]~=2 then return end
    local pos={}
    for i=0,6 do pos[i]=n.parts_of_speech[i] end
    pos[4]=0
    local old=G.generated_name({has_name=true,words=n.words,parts_of_speech=pos},true)
    if old==shown then return name end
end
-- DF can skip its native sentence template deep into a long history.
-- On these rows the last two fields are the winner and then the verb.
local function description(p)
    if p[2].kind==1 then
        local title=p[3].new:match('^на празднике «([^«»]+)» сообщество$')
        local stamp=p[1].new:match('^(.+) в$')
        local group=p[4].new:match('^«([^«»]+)»$')
        if stamp and title and group then
            return {site_first=true,title=title,stamp=stamp,group=group,tail=p[5].new}
        end
        return
    end
    local raw=p[3].raw:match('^held (.+) in$')
    local title,tail,action,art
    if raw then
        title,tail=p[5].raw:match('^as part of ([^%.]+)%.(.*)$')
        action=raw
        art=raw:match('^a competition involving (.+)$')
    elseif p[3].new:match('^устраива[ею]т в$') then
        art,title,tail=p[5].new:match('^состязание «([^«»]+)» на празднике «([^«»]+)»%.(.*)$')
        action=art and 'состязание'
    else
        title,tail=p[5].new:match('^в рамках события «([^«»]+)»%.(.*)$')
        action=p[3].new:match('^устраива[ею]т (.+) в$')
        if p[3].new:match('^рассказыва[ею]т историю ') then action='история' end
        if action=='гладиаторские бои' then
            title,tail=p[5].new:match('^на празднике «([^«»]+)»%.(.*)$')
        end
    end
    if title and action then
        local stamp,group=p[1].new,p[2].new
        if raw and stamp:find(' сообщество$') then
            stamp=stamp:match('^(.+) сообщество$')
            group=group:match('^«([^«»]+)»$')
        end
        return {long=raw~=nil,title=title,tail=tail,action=action,art=art,source=p[3].raw,
            stamp=stamp,group=group,translated=p[3].new}
    end
end
local function performance(row,s,kind)
    if row.tail~='' then return end
    local action=row.action
    if kind=='STORYTELLING' and s.reference==-1 and action==(row.long and 'a story recital' or 'чтение историй') then
        return 'чтение рассказов'
    end
    local cfg=shows[kind]
    if not cfg or s.reference<0 then return end
    local form=row.tools.find(row.world[cfg[1]].all,s.reference)
    local shown
    if row.long then
        local lead=kind=='POETRY_RECITAL' and 'a recital of ' or 'a performance of '
        shown=action:match('^'..lead..'(.+)$')
    else
        shown=action:match('^'..cfg[2]..' «([^«»]+)»$')
    end
    local name=form and verified(form.name,G.generated_name(form.name,true),shown)
    if not name then return end
    return cfg[3]..' «'..name..'»'
end

local sports={FOOT_RACE={'забег','a foot race'},WRESTLING_COMPETITION={'состязание по борьбе','a wrestling competition'}}
local competitions={
    POETRY_COMPETITION={'poetic_forms','конкурс стихов в форме'},
    MUSICAL_COMPETITION={'musical_forms','состязание музыкантов в стиле'},
    DANCE_COMPETITION={'dance_forms','состязание танцоров в стиле'},
}
local function discipline(row,kind,s)
    local w,find=row.world,row.tools.find
    local pair=sports[kind]
    if pair and row.action==pair[row.long and 2 or 1] then return pair[1] end
    local art=competitions[kind]
    if art and row.art then
        local form=find(w[art[1]].all,s.reference)
        local name=form and verified(form.name,G.generated_name(form.name,true),row.art)
        if name then return art[2]..' «'..name..'»' end
        return
    end
    if kind~='THROWING_COMPETITION' then return end
    local category=df.item_type[s.reference]
    if category~='WEAPON' and category~='TOOL' then return end
    local defs=category=='TOOL' and w.raws.itemdefs.tools or w.raws.itemdefs.weapons
    local item=s.reference2>=0 and s.reference2<#defs and defs[s.reference2]
    local word=item and item.name
    if not word or word=='' then return end
    local label=row.long and row.action:match('^an? (.+) throwing competition$')
        or row.source:match('^устраива[ею]т состязание по метанию %((.+)%) в$')
    if label~=word then return end
    if category=='TOOL' then
        -- DF sometimes picks a locally made instrument part. The
        -- existing Legends adapter already knows its Russian name.
        if not item.id:match('^ENT%d+ INK%d+_') then return end
        return row.translated:match('^устраива[ею]т (состязание по метанию [^«»]+ инструмента «[^«»]+») в')
    end
    if word:find('[a-zA-Z]') then return end
    local gen=G.inflect(word,2)
    if gen and gen~=word then return 'состязание по метанию '..gen end
end
local function entrant(row,slot)
    local shown=slot.new:gsub('[,.]$','')
    if shown=='' or shown:find('[,.;!?]') then return end
    if shown:find('^[А-ЯЁ][^ ]+ [абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+ [А-ЯЁ]') then
        shown=G.uncap(shown)
    end
    local name,female=row.tools.actor(row.world.history.figures,slot.id,1,shown)
    if not name then return end
    -- On long pages the earlier pass has sometimes already moved
    -- the species or occupation after the native personal name.
    if shown:find('[()]') then
        local native,role=shown:match('^(.-) %(([А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]+)%)$')
        if not role then return end
        if native==name then
            name=native..' ('..role..')'
        else
            -- A transformed creature can have both a leading role
            -- and a second designation in brackets.
            local label=native:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]+) [А-ЯЁ]')
            if not label or name:sub(-#label-3)~=' ('..label..')' then return end
            name=name:sub(1,-2)..', '..role..')'
        end
    end
    return name,female
end
local function contest(row,e,s,kind)
    local p,page,title=row.parts,row.page,row.festival
    local entrants,winners=e.competitor_hf,e.winner_hf
    local count,n=#entrants,#p
    if kind=='GLADIATORY_COMPETITION' then
        if n==5 and not page.id and count==0 and #winners==0 and row.tail==''
          and row.action==(row.long and 'a gladiatory competition' or 'гладиаторские бои') then
            return {[5]='гладиаторские бои на празднике «'..title..'».'}
        end
        return
    end
    local sport=discipline(row,kind,s)
    if not sport then return end
    local last=row.long and n-1 or n
    if #winners~=1 or count<1 or p[last].kind~=0 or p[last].id~=winners[0] then return end
    local ids={}
    for i=0,count-1 do
        local id=entrants[i]
        if id<0 or ids[id] then return end
        ids[id]=true
    end
    if not ids[winners[0]] or (page.id and not ids[page.id]) then return end
    local who,female=entrant(row,p[last])
    if not who then return end
    local ending=female=='neuter' and 'о' or female and 'а' or ''
    local win='Победил'..ending
    local start=sport..' на празднике «'..title..'».'
    local text={}
    if row.long then
        if p[n].link>=0 or p[n].raw~='was the victor.' then return end
        text[n-1],text[n]=G.cap(who),'одержал'..ending..' победу.'
    else
        text[n]=who..'.'
    end
    if count>4 then
        start=start..' Число участников — '..count..'.'
    end
    if count==1 or (count>4 and not page.id) then
        if row.long then
            if n~=7 or row.tail~=(count==1 and '' or ' There were '..count..' competitors.') then return end
            text[5]=start
        else
            local prefix=count==1 and '' or ' Число участников — '..count..'.'
            if n~=6 or row.tail~=prefix..' Победу одерживает' then return end
            text[5]=start..' '..win
        end
        return text
    end
    if not row.long then
        if p[n-1].link>=0 or p[n-1].new~='Победу одерживает' then return end
        text[n-1]=win
    end
    if count>4 then
        -- On a biography only the subject of this page is singled out.
        local lead=row.long and ' There were '..count..' competitors including' or ' Число участников — '..count..'. Среди них —'
        if n~=8 or row.tail~=lead or p[6].kind~=0 or p[6].id~=page.id then return end
        local name=entrant(row,p[6])
        if not name then return end
        text[5],text[6]=start..' Среди них —',name..'.'
    else
        if n~=count+8 or row.tail~=(row.long and ' Competing were' or ' Участники:')
           or p[n-3].link>=0 or p[n-3].new~='и' then return end
        text[5],text[n-3]=start..' Участники —','и'
        for i=0,count-1 do
            local slot=i==count-1 and n-2 or 6+i
            if p[slot].kind~=0 or p[slot].id~=entrants[i] then return end
            local name=entrant(row,p[slot])
            if not name then return end
            text[slot]=name..(i==count-1 and '.' or i==count-2 and '' or ',')
        end
    end
    return text
end

-- The feature list belongs to a schedule slot, not to the whole occasion.
local features={
    [2]='storytelling',[7]='criers in front',[8]='an order of precedence',[9]='banners',
    [10]='images',[13]='acrobats',[14]='incense burning',[15]='costumes',[16]='candles',
    [17]='the giving of items',[18]='the sacrifice of items',
}
-- Building IDs are local to the host site. Match both endpoints in
-- their displayed cases before replacing either of the captions.
local function route(line,s,town,find,long)
    local a,b=s.reference,s.reference2
    if a==-1 and b==-1 then return '',line end
    if a<0 or b<0 then return end
    local name,forms=G.construction.description(town,a,find)
    if not name or not forms[4] then return end
    local start=forms[4]..' «'..name..'»'
    local expected,text
    if a==b then
        expected=long and 'Шествие начинается у здания «'..name..'» и, пройдя весь путь, возвращается туда же. '
            or 'Пройдя по всему маршруту, участники шествия возвращаются к месту сбора в '..G.inflect(G.lower(name),6)..'. '
        text='Маршрут начинался и заканчивался у '..start..'. '
    else
        local dest,other=G.construction.description(town,b,find)
        if not dest or not other[4] then return end
        expected=long and 'Шествие начинается у здания «'..name..'» и заканчивается у здания «'..dest..'». '
            or 'Путь шествия пролегает от '..G.inflect(G.lower(name),2)..' до '..G.inflect(G.lower(dest),2)..'. '
        text='Путь пролегал от '..start..' до '..other[4]..' «'..dest..'». '
    end
    if G.lower(line:sub(1,#expected))==G.lower(expected) then return text,line:sub(#expected+1) end
end
local arts={
    [3]={'poetic_forms','декламация','читали стихи в форме'},
    [4]={'musical_forms','исполнение','исполняли музыку в стиле'},
    [5]={'dance_forms','исполнение','танцевали в стиле'},
}
local actions={
    [2]='рассказывали истории',[14]='воскуряли благовония',
    [17]='раздавали подарки',[18]='приносили жертвенные дары',
}
-- The schedule lists simultaneous features, without an implied
-- chronology. Distinguish things carried in a procession from actions.
local function describe(s,items,first,parade,last_image)
    local props,acts,seen={},{},{}
    for i=first,#items do
        local k=s.features[i-1].feature
        seen[k]=true
        if k==9 or k==10 or k==16 or (k==15 and not parade) then
            props[#props+1]=k==15 and 'праздничные костюмы' or items[i]
        elseif actions[k] or arts[k] then
            acts[#acts+1]=actions[k] or items[i]
        elseif not (k==13 or parade and (k==7 or k==8 or k==15)) then return end
    end
    local lines={}
    if seen[7] then lines[#lines+1]='Впереди шли глашатаи.' end
    local details
    if parade then
        local who=seen[15] and 'Участники в праздничных костюмах' or 'Участники'
        if seen[8] then
            details=who..' шли по старшинству'..(#props>0 and ', неся '..G.list(props) or '')..'.'
        elseif #props>0 then details=who..' несли '..G.list(props)..'.'
        elseif seen[15] then details='Участники были в праздничных костюмах.' end
    elseif #props>0 then details='В обряде использовали '..G.list(props)..'.' end
    if not last_image and details then lines[#lines+1]=details end
    if #acts==1 and seen[4] then
        lines[#lines+1]=acts[1]:gsub('^исполняли музыку','Звучала музыка')..'.'
    elseif #acts>0 then
        local lead=parade and 'По пути ' or 'Участники '
        lines[#lines+1]=lead..G.list(acts)..'.'
    end
    if seen[13] then lines[#lines+1]='Выступали акробаты.' end
    if last_image and details then lines[#lines+1]=details end
    if #lines>0 then return table.concat(lines,' ') end
end
-- The link for a named image can split the list before the last
-- conjunction. Join only for comparison, then put the name and its
-- punctuation back into the very same link.
local image='изображения божества по имени'
local function featured(p,caption)
    local source=p[5].raw:match('%. The event featured (.+)$')
    if not source or not source:find('images of$') then return end
    local rest=p[7] and p[7].raw or ''
    local stop=p[6].raw:match('([,.]?)$')
    source=source..stop..(rest~='' and ' '..rest or '')
    if source:sub(-1)~='.' then return end
    local text=G.festival_program(source:sub(1,-2))
    if text then return 'В программе — '..text:gsub(image,caption)..'.' end
end
local function program(line,s,row,parade)
    local p,w,find,long=row.parts,row.world,row.tools.find,row.long
    local old,items={},{}
    local who,story,at
    local caption=image..' @'
    for i=0,#s.features-1 do
        local x=s.features[i]
        if (x.reference2 or -1)~=-1 or (x.reference3 or -1)~=-1 or (x.reference4 or -1)~=-1 then return end
        local art=arts[x.feature]
        local word=features[x.feature] and G.d.feat[features[x.feature]]
        if word and x.reference==-1 then
            old[#old+1],items[#items+1]=word,word
        elseif x.feature==2 and x.reference>=0 then
            if story or who then return end
            line,story=F.telling(row,x.reference,line)
            if not story then return end
            at=#items+1
            old[at],items[at]='@','рассказ о том, как'
        elseif x.feature==10 and x.reference>=0 then
            if who or story or (#p~=6 and #p~=7) or p[6].kind~=0 or p[6].id~=x.reference
                or (p[7] and p[7].link>=0) then return end
            local hf=find(w.history.figures,x.reference)
            if not hf or not hf.name.has_name or (hf.name.nickname or '')~='' then return end
            local stop
            -- Lowercase о and п occupy separate slots in the game font.
            who,stop=p[6].new:match('^([А-ЯЁ][А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —%-]*)([,.]?)$')
            if not who then return end
            local tail=p[7] and p[7].new or ''
            line=featured(p,caption) or (line..' @'..stop..(tail~='' and ' '..tail or ''))
            old[#old+1],items[#items+1]=caption,caption
        elseif art and x.reference>=0 then
            local form=find(w[art[1]].all,x.reference)
            local name=form and G.generated_name(form.name,true)
            if not name then return end
            local label=' «'..name..'»'
            local recital=long or p[5].raw:find('%. The event featured ')
            old[#old+1]=(recital and x.feature==3 and 'чтение произведения' or art[2])..label
            items[#items+1]=art[3]..label
        else return end
    end
    if #items==0 or (not who and not story and #p~=5) then return end
    if G.lower(line)~=G.lower('В программе — '..G.list(old)..'.') then return end
    if story then
        local lead=at==1 and 'Участникам рассказали, как' or 'В программе — '..G.list({table.unpack(items,1,at)})
        local rest=describe(s,items,at+1,parade)
        if not rest or #story+5~=#p then return end
        local slots={[5]=lead..' '..story[1],[#p]=rest}
        for i=2,#story do slots[4+i]=story[i] end
        return slots
    end
    local rendered=describe(s,items,1,parade,who and items[#items]==caption)
    if not rendered then return end
    if not who then return {[5]=rendered} end
    local lead,stop,tail=rendered:match('^(.-) @([,.]?) ?(.*)$')
    if not lead or (#p==6 and tail~='') then return end
    return {[5]=lead,[6]=who..stop,[7]=p[7] and tail}
end
local function ritual(row,s,kind)
    local p=row.parts
    local parade=kind=='PROCESSION'
    local event=parade and 'шествие' or 'обряд'
    local line
    if row.site_first then
        local lead=parade and 'устраивает шествие. ' or 'проводит обряд. '
        if row.tail:sub(1,#lead)~=lead then return end
        line=row.tail:sub(#lead+1)
    elseif row.long and row.action==(parade and 'a procession' or 'a ceremony') then
        local lead='на празднике «'..row.title..'». '
        if p[5].new:sub(1,#lead)~=lead then return end
        line=p[5].new:sub(#lead+1)
    else return end
    local path=''
    if parade then path,line=route(line,s,row.town,row.tools.find,row.long) end
    if not line then return end
    local text=program(line,s,row,parade)
    if not text then return end
    local verb=parade and 'устроила' or 'провела'
    local festival='на празднике «'..row.festival..'»'
    if row.site_first then
        text[1],text[2]=row.date..' '..row.where,row.place
        text[3],text[4]='цивилизация','«'..row.name..'»'
        text[5]=verb..' '..event..' '..festival..'. '..path..text[5]
        return text
    end
    text[5]=event..' '..festival..'. '..path..text[5]
    return text,verb
end
local function generate(row,candidate,e,s)
    local kind=df.occasion_schedule_type[s.type]
    -- If a slot contains more subjects than its known template can
    -- express, leave all of DF's original details in place.
    if (s.reference3 or -1)~=-1 or (s.reference4 or -1)~=-1 then return end
    if kind~='THROWING_COMPETITION' and kind~='PROCESSION' and (s.reference2 or -1)~=-1 then return end
    if (sports[kind] or kind=='GLADIATORY_COMPETITION' or kind=='CEREMONY') and s.reference~=-1 then return end
    if kind~='PROCESSION' and kind~='CEREMONY' and s.features and #s.features>0 then return end
    if candidate.category=='PERFORMANCE' and not row.page.id and #row.parts==5 and not row.site_first then
        if kind=='STORYTELLING' and s.reference>=0 and row.tail=='' then
            local story=F.recital(row,s.reference)
            if story then
                return {row.date..' на празднике «'..row.festival..'» цивилизация','«'..row.name..'»',
                    'представила '..row.where,row.place,story}
            end
            return
        end
        local action=performance(row,s,kind)
        if action then return {[5]=action..' на празднике «'..row.festival..'».'},'устроила' end
    elseif candidate.category=='COMPETITION' and not row.site_first then
        return contest(row,e,s,kind),'провела'
    elseif candidate.category==kind and not row.page.id then
        return ritual(row,s,kind)
    end
end
local function resolve(p,page,w,tools)
    if p[1].link>=0 or p[3].link>=0 or p[5].link>=0 then return end
    local row=description(p)
    if not row then return end
    if not tools.site_caption(p[row.site_first and 2 or 4]) then return end
    local group,site=p[2].id,p[4].id
    if row.site_first then group,site=site,group end
    if not group or not site or (not page.id and page.entity~=group and page.site~=site) then return end
    local list=index[key(row.stamp,group,site)]
    if not list then return end
    local find=tools.find
    local host=find(w.entities.all,group)
    local info=host and host.occasion_info
    if not info or host.type~=0 then return end
    local name=verified(host.name,G.entity_name(host.name),row.group)
    if not name then return end
    local town=find(w.world_data.sites,site)
    local place,where=tools.proper(town),G.location(town,false)
    if not place or not where then return end
    row.parts,row.page,row.world,row.tools=p,page,w,tools
    row.host,row.name,row.town,row.place,row.where=host,name,town,place,where
    local fact,text
    for _,candidate in ipairs(list) do
        local e=w.history.events[candidate.slot]
        if e and e.id==candidate.id and df.history_event_type[e:getType()]==candidate.category
           and e.entity==group and e.site==site and e.year==candidate.year and e.seconds==candidate.seconds
           and e.occasion==candidate.occasion and e.schedule==candidate.schedule then
            local o=find(info.occasions,e.occasion)
            local s=o and o.site==site and e.schedule>=0 and e.schedule<#o.schedule and o.schedule[e.schedule]
            if s and s.start_year_tick==e.seconds then
                row.date,row.event=candidate.date,e
                row.festival=verified(o.name,G.generated_name(o.name,true),row.title)
                local lines,verb
                if row.festival then lines,verb=generate(row,candidate,e,s) end
                if lines then
                    if fact then return end
                    fact=candidate
                    text=lines
                    if verb then
                        text[1],text[2],text[3],text[4]=fact.date..' цивилизация','«'..name..'»',verb..' '..where,place
                    end
                end
            end
        end
    end
    return fact,text
end
function F.match(...)
    local ok,fact,text=pcall(resolve,...)
    if ok then return fact,text end
end
end
