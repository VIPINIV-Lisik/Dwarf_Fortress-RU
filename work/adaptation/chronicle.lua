-- Fact-based Legends prose. Only the displayed word strings are ever changed.
-- Keep plain Lua values between frames, never references into a previous world.
return function(G)
local C={}
G.chronicle=C
local by_person,teachers,disguises,cursor,ready,disabled
-- Use the same class as the site heading, including the distinction between
-- a market town and a hamlet. Never infer a player fortress or custom type.
local forts={[0]='castle',[1]='tower',[2]='monastery',[3]='fortress'}
local monuments={[5]='mysterious lair',[15]='mysterious dungeon',[100]='mysterious palace'}
local function site_label(s)
    if not s then return end
    local k=s.type
    if k==1 or k==3 or k==5 then
        if not s.flag or s.flag.HAS_MARKET==nil then return end
        local market=s.flag.HAS_MARKET
        if k==1 then return market and 'dark fortress' or 'dark pits' end
        if k==5 then return market and 'town' or 'hamlet' end
        if s.min_depth==nil or s.max_depth==nil then return end
        if s.min_depth>0 then return 'mountain halls' end
        if s.max_depth==0 then return 'hillocks' end
        if market then return 'fortress' end
    elseif k==2 then return 'cave'
    elseif k==4 then return 'forest retreat'
    elseif k==8 and s.subtype_info then return forts[s.subtype_info.fortress_type]
    elseif k==10 and s.subtype_info then
        local subtype=s.subtype_info.monument_type
        if subtype==0 then return 'tomb' end
        if subtype==1 then return 'vault' end
        if subtype==2 then return monuments[s.size] end
    end
end
function G.location(s,enter)
    local key=site_label(s)
    local forms=G.terms.site[key]
    if forms then return (key=='hillocks' and 'на ' or 'в ')..forms[enter and 2 or 3] end
end
function G.origin(s)
    local key=site_label(s)
    local forms=G.terms.site[key]
    if forms and forms[4] then return (key=='hillocks' and 'с ' or 'из ')..forms[4] end
end
local seasons={'весны','лета','осени','зимы'}
local phase={'начале','середине','конце'}
local when={'the early spring','the midspring','the late spring',
            'the early summer','the midsummer','the late summer',
            'the early autumn','the midautumn','the late autumn',
            'the early winter','the midwinter','the late winter'}

function C.clear()
    by_person,teachers,disguises,cursor,ready,disabled={},{},{},0,false,false
    G.bonds.clear()
    G.battles.clear()
    G.incidents.clear()
    G.manuscripts.clear()
    G.communities.territory.clear()
    G.festivals.clear()
    G.roads.clear()
end
C.clear()

local function dates(e)
    local year,seconds=e.year,e.seconds
    if year<0 or seconds< -1 or seconds>=403200 then return end
    if seconds<0 then return 'В '..year..' году','В '..year..'-м году' end
    local season=math.floor(seconds/100800)
    local t=seconds%100800
    local part=t>67200 and 3 or t>33600 and 2 or 1
    local stamp=G.d.when[when[season*3+part]]
    if stamp then
        return stamp..' '..year..' года','В '..phase[part]..' '..seasons[season+1]..' '..year..'-го года'
    end
end
local function key(kind,stamp,target,place,structure)
    if structure then place=place..'.'..structure end
    return table.concat({kind,stamp,target,place or -1},'/')
end
local function find(v,id)
    if not id or id<0 then return end
    local lo,hi=0,#v-1
    if id<=hi and v[id] and v[id].id==id then return v[id] end
    while lo<=hi do
        local mid=math.floor((lo+hi)/2)
        local a=v[mid]
        if a.id==id then return a end
        if a.id<id then lo=mid+1 else hi=mid-1 end
    end
end
-- Tense can be resolved from the linked figure before the event index
-- is complete. A page index is not a historical figure ID.
function C.actor_form(id)
    local world=df and df.global and df.global.world
    local figures=world and world.history and world.history.figures
    local actor=figures and find(figures,id)
    if actor and actor.sex==0 then return 2 end
    if actor and actor.sex==1 then return 1 end
end
local function add(e,kind,actor,target,place,mentor,work,career,role)
    if actor<0 or target<0 or (place and place<0) then return end
    local stamp,date=dates(e)
    if not stamp then return end
    local t=by_person[actor] or {}
    by_person[actor]=t
    local structure=G.construction.has_structure(kind) and e.structure
    local k=key(kind,stamp,target,work and work.title or career and career.label or role or place,structure)
    if t[k]~=nil then
        if t[k] and t[k].prey_ids and G.deaths.another(t[k],e) then return end
        -- DF displays one date for a whole month. Count separate visits
        -- home only when both the event ID and the exact time advance.
        if t[k] and kind=='return' and t[k].last_id and e.id and e.id>t[k].last_id
           and e.seconds>t[k].last_time then
            t[k].last_id,t[k].last_time=e.id,e.seconds
            t[k].copies=(t[k].copies or 1)+1
            return
        end
        t[k]=false
        return -- two events would fit the same row
    end
    t[k]={kind=kind,date=date,actor=actor,target=target,place=place,mentor=mentor,work=work,career=career}
    if kind=='return' then t[k].last_id,t[k].last_time=e.id,e.seconds end
    return t[k]
end
-- DF uses distinct keys for the career enum and the corresponding text.
local job_names={ANIMAL_CARETAKER='veterinarian',MERCHANT='trader',CHEESE_MAKER='cheesemaker'}
-- Three different changes of occupation have their own "operating out
-- of" wording. These events do not describe the previous occupation.
local base_jobs={MERCENARY='mercenary',SNATCHER='baby-snatcher',THIEF='thief'}
local decisions={
    ['решает стать наёмником и действовать из']='mercenary',
    ['решает стать вором и действовать из']='thief',
    ['решает похищать детей, действуя из']='baby-snatcher',
}
local relations={
    ['вступает в брак с']='married',['разводится с']='divorced',
    ['становится наставником']='became the master of',
    ['перестаёт быть наставником']='ceased being the master of',
    ['перестаёт быть учеником']='ceased being the apprentice of',
}
local object_case={
    married=5,divorced=5,['became the master of']=2,
    ['ceased being the master of']=2,['ceased being the apprentice of']=2,
}
local function occupation(id)
    if id==df.profession.STANDARD then return '' end
    local t=df.profession[id]
    if not t then return end
    return G.terms.occupation[job_names[t] or t:lower():gsub('_',' ')]
end
local function change_job(e)
    if e.site<0 then return end
    local decision=base_jobs[df.profession[e.new_job]]
    if decision and e.new_job~=e.old_job then
        add(e,decision,e.hfid,e.site)
        return
    end
    if e.old_job==df.profession.STANDARD and e.new_job==df.profession.POET then
        add(e,'poem',e.hfid,e.site)
        return
    end
    local old,new=occupation(e.old_job),occupation(e.new_job)
    if not old or not new or old==new then return end
    add(e,'job',e.hfid,e.site,nil,nil,nil,{label=old..'>'..new,old=old~='' and old,new=new~='' and new})
end
local function writing(e)
    local why,how=e.reason,e.circumstance
    if not why or not how then return end
    local mood=how.type
    local praise
    if why.type==df.history_event_reason.glorify_hf then
        praise=why.data.glorify_hf
        if praise<0 then return end
        if mood==181 then
            if how.data.Prayer~=praise then return end
        elseif mood==209 then
            if how.data.DreamAbout~=praise then return end
        elseif mood~=-1 then return end
    elseif why.type~=-1 or (mood~=-1 and mood~=210 and mood~=211) then return end
    local text=find(df.global.world.written_contents.all,e.content)
    if not text or text.author~=e.histfig then return end
    local title=G.booktitle(text.title):gsub('[«»]','"')
    if (title=='' and text.title~='') or title:find('[a-zA-Z]') then return end
    add(e,'work',e.histfig,e.site,nil,nil,{title=title,mood=mood,praise=praise})
end
-- The mood number and reason come from CHANGE_HF_MOOD. A failed
-- attempt is a separate event, sometimes in the very same year.
local moods={
    [0]={'нисходит таинственное вдохновение.','снизошло таинственное вдохновение.'},
    {'удаляется от общества и живёт в уединении в','уединился','уединилась'},
    {'вселяется неведомая сила.','вселилась неведомая сила.'},
    {'начинает прятаться от окружающих и предаётся мрачным мыслям.',
     'начал прятаться от окружающих и предался мрачным мыслям.',
     'начала прятаться от окружающих и предалась мрачным мыслям.'},
    {'охватывает зловещее вдохновение.','охватило зловещее вдохновение.'},
    {'впадает в тоску в','впал в тоску','впала в тоску'},
    {'теряет рассудок в','потерял рассудок','потеряла рассудок'},
    {'впадает в буйство в','впал в буйство','впала в буйство'},
}
local failure=' после неудачной попытки создать артефакт'
local mood_by_clause={['впадает в уныние в']=5}
for k,v in pairs(moods) do mood_by_clause[v[1]]=k end
local function record(e,events,i)
    local kind=df.history_event_type[e:getType()]
    if kind=='ADD_HF_HF_LINK' or kind=='REMOVE_HF_HF_LINK' then
        local link=df.histfig_hf_link_type
        local x=e.type
        if x==link.SPOUSE and e.hf~=e.hf_target then
            -- Each spouse's page puts that spouse first, regardless of
            -- which way round the two IDs occur in the history vector.
            local action=kind=='ADD_HF_HF_LINK' and 'married' or 'divorced'
            add(e,action,e.hf,e.hf_target)
            add(e,action,e.hf_target,e.hf)
            return
        end
        if x~=link.MASTER and x~=link.APPRENTICE and x~=link.FORMER_MASTER and x~=link.FORMER_APPRENTICE then return end
        local u,v=e.hf,e.hf_target
        if x==link.APPRENTICE or x==link.FORMER_APPRENTICE then u,v=v,u end
        if u<0 or v<0 or u==v then return end
        local t=teachers[u] or {}
        teachers[u]=t
        if kind=='ADD_HF_HF_LINK' and (x==link.MASTER or x==link.APPRENTICE) then
            t[v]=true
            add(e,'student',u,v)
            add(e,'became the master of',v,u)
        else
            t[v]=nil
            if not next(t) then teachers[u]=nil end
            if kind=='ADD_HF_HF_LINK' then
                add(e,'ceased being the apprentice of',u,v)
                add(e,'ceased being the master of',v,u)
            end
        end
    elseif kind=='HIST_FIGURE_SIMPLE_BATTLE_EVENT' then
        G.duels.record(e,add)
    elseif kind=='WAR_ATTACKED_SITE' or kind=='WAR_FIELD_BATTLE' then
        G.battles.record_attack(e,add,kind=='WAR_FIELD_BATTLE')
    elseif kind=='HF_ATTACKED_SITE' or kind=='HF_DESTROYED_SITE' then
        G.battles.record_raid(e,kind,add)
    elseif G.communities.territory.kinds[kind] then
        G.communities.territory.record(e,kind,dates)
    elseif G.disguises and G.disguises.kinds[kind] then
        G.disguises.record(disguises,e,kind,dates)
    elseif kind=='HIST_FIGURE_WOUNDED' or kind=='HIST_FIGURE_NEW_PET' or kind=='ITEM_STOLEN'
        or kind=='ARTIFACT_CREATED' and e.flags2 and e.flags2.name_only then
        G.incidents.record(e,kind,dates)
    elseif G.manuscripts.kinds[kind] then
        G.manuscripts.record(e,kind,dates,find)
    elseif kind=='HIST_FIGURE_DIED' or kind=='CREATURE_DEVOURED' then
        G.deaths.record(e,kind,add)
    elseif kind=='ADD_HF_ENTITY_LINK' or kind=='REMOVE_HF_ENTITY_LINK' then
        G.communities.record(e,add,kind=='REMOVE_HF_ENTITY_LINK',find)
    elseif kind=='CREATED_SITE' or kind=='CREATED_BUILDING' or kind=='RECLAIM_SITE' then
        G.construction.record(e,kind,add,find)
    elseif G.festivals.kinds[kind] then
        G.festivals.record(e,kind,i,dates)
    elseif kind=='CREATED_WORLD_CONSTRUCTION' then
        G.roads.record(e,i,dates)
    elseif kind=='ADD_HF_SITE_LINK' or kind=='REMOVE_HF_SITE_LINK' then
        G.construction.assignment(e,kind,add)
    elseif kind=='HIST_FIGURE_TRAVEL' then
        G.journeys.travel(e,add)
    elseif kind=='HIST_FIGURE_ABDUCTED' and e.snatcher~=e.target then
        add(e,'abducted',e.snatcher,e.target,e.site)
    elseif kind=='CHANGE_HF_STATE' and e.site==-1 then
        G.journeys.record(e,i+1<#events and events[i+1],add)
    elseif kind=='CHANGE_HF_STATE' and e.state==df.whereabouts_type.settler then
        if e.reason==df.history_event_reason.be_with_master then
            local t=teachers[e.hfid]
            local teacher=t and next(t)
            if teacher and next(t,teacher) then teacher=nil end
            add(e,'study',e.hfid,e.site,nil,teacher)
        elseif e.reason==df.history_event_reason.scholarship then
            add(e,'science',e.hfid,e.site)
        elseif e.reason==df.history_event_reason.none then
            add(e,'settle',e.hfid,e.site)
        elseif e.reason==df.history_event_reason.flight then
            add(e,'flee',e.hfid,e.site)
        end
    elseif kind=='CHANGE_HF_STATE' and e.state==df.whereabouts_type.visitor then
        if e.reason==df.history_event_reason.none then add(e,'visit',e.hfid,e.site)
        elseif e.reason==df.history_event_reason.gather_information then add(e,'inquiry',e.hfid,e.site)
        elseif e.reason==df.history_event_reason.on_a_pilgrimage then add(e,'pilgrimage',e.hfid,e.site) end
    elseif kind=='CHANGE_HF_JOB' then
        if e.site==-1 and e.new_job==df.profession.BEAST_HUNTER and e.old_job==df.profession.STANDARD
           and e.region>=0 and e.layer==-1 then add(e,'hunt',e.hfid,e.region)
        else change_job(e) end
    elseif kind=='CHANGE_HF_MOOD' and moods[e.mood] and e.site>=0 and e.seconds==-1
        and e.layer==-1 and e.region==-1 then
        local reason=df.history_event_reason
        if e.reason==(e.mood>=5 and reason.failed_mood or reason.none) then
            local fact=add(e,'mood/'..e.mood,e.histfig,e.site)
            if fact then fact.mood=e.mood end
        end
    elseif kind=='HF_RELATIONSHIP_DENIED' and e.type==40 and e.reason and e.reason.type==df.history_event_reason.prefers_working_alone then
        add(e,'refusal',e.seeker_hf,e.target_hf,e.site)
    elseif kind=='WRITTEN_CONTENT_COMPOSED' then
        writing(e)
    end
end
-- Walk chronologically, including relationship removals, in bounded batches.
-- An incomplete index cannot rule out duplicates. Fall back until it is complete.
local function scan()
    local events=df.global.world.history.events
    local stop=math.min(cursor+2048,#events)
    for i=cursor,stop-1 do record(events[i],events,i) end
    cursor=stop
    local complete=G.bonds.scan(df.global.world.history,add)
    if stop==#events and complete then ready=true end
end
function C.step()
    if disabled then return end
    G.battles.scan(df.global.world.history,dates)
    if ready then return end
    if not pcall(scan) then C.clear() disabled=true end
end

local function proper(a)
    if not (a and a.name and a.name.has_name) or (a.name.nickname or '')~='' then return end
    local s=dfhack.translation.translateName(a.name,false)
    if s and s:find('[a-zA-Z]') then s=G.native_person(a.name,s) end
    if not s or s=='' or s:find('[^абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ %-]') then return end
    -- In the game font the byte 0xA0 means Cyrillic а. Windows may classify
    -- it as whitespace, so only ASCII spaces separate name components.
    return (s:gsub('[^ ]+',G.cap))
end
local function person(figures,id,at_site,with_race)
    local a=find(figures,id)
    if not a or (a.sex~=0 and a.sex~=1) then return end
    local name=proper(a)
    if not name and a.name and a.name.language==-1 and a.race and a.race>=0 then
        local list=df.global.world.raws.creatures.all
        if a.race<#list then name=G.kobold_name(a.name,list[a.race].creature_id) end
    end
    local race
    if (at_site or with_race) and name then
        local races=df.global.world.raws.creatures.all
        if not a.race or a.race<0 or a.race>=#races then return end
        race=races[a.race].name[0]
        if not race or race=='' or race:find('[a-zA-Z]') then
            -- A translated role already in the link can be preserved
            -- without adding this untranslated raw name to a site.
            if at_site then return end
            race=nil
        end
        if at_site then name=name..' ('..race..')' end
    end
    return name,a.sex==0,race,a.name
end
-- The pronoun and {1} in OmegaT show the translator the grammatical
-- context. In Legends both are replaced by the two existing links.
local function report(female,action)
    if female=='neuter' then
        local template=G.terms.report['It '..action..' {1}.']
        return template and template:match('^Оно (.+) {1}%.$')
    end
    local key=(female and 'She ' or 'He ')..action..' {1}.'
    local template=G.terms.report[key]
    return template and template:match(female and '^Она (.+) {1}%.$' or '^Он (.+) {1}%.$')
end
local function participant(figures,id,index,shown,plural)
    local other,woman,race=person(figures,id,false,shown and shown:find('^зомби ')~=nil)
    -- Both subjects of a plural predicate stay in the nominative. Some
    -- generated creatures have no sex and require no gender here.
    if not other and plural and index==1 then
        local a=find(figures,id)
        if a and a.sex==-1 then other=proper(a) end
    end
    if not other then return end
    local name=G.generated_person_case(other,woman,index)
    if not name then return end
    -- Different species and special roles (e.g. a necromancer) are
    -- indicated only on some links. Keep the inflected descriptor
    -- that precedes the name, never copy a translated surname.
    local role=shown:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]+) [А-ЯЁ]')
    if role then
        -- Named undead retain the figure's gender. Check the visible role
        -- against the actual species before changing either word.
        if race and G.raised_figure then
            local label=G.raised_figure(role,race,index)
            if label then
                if index==1 then return name..' ('..label..')',woman end
                return label..' '..name,woman
            end
        end
        role=role:gsub('^спутницой ','спутницей ')
        -- DF sometimes declines only the adjective of a generated race.
        -- Apply the event's case to that role, never to the proper name.
        if index~=1 then role=G.creature_descriptor(role,'',index) end
        name=role..' '..name
    end
    return name,woman
end
-- Creatures without sex still have a grammatically gendered species name.
-- Include the noun explicitly. Do not infer a sex from a personal name.
local forgotten={'забытый зверь','забытого зверя','забытому зверю','забытого зверя','забытым зверем','забытом звере'}
local function actor(figures,id,index,shown)
    local text,female=participant(figures,id,index,shown)
    if text then return text,female end
    local fig=find(figures,id)
    if not fig or fig.sex~=-1 or not fig.race or fig.race<0 then return end
    local name=proper(fig)
    local races=df.global.world.raws.creatures.all
    if not name or fig.race>=#races then return end
    local raw=races[fig.race]
    local k,s=raw.creature_id,raw.name[0]
    if not k or not s then return end
    local beast=k:match('^FORGOTTEN_BEAST_%d+$') and s=='забытый зверь'
    local titan=k:match('^TITAN_%d+$') and (s:match('^титан [абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+$')
                  or s:match('^[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+ титан$'))
    if beast or titan or k=='COLOSSUS_BRONZE' and s=='бронзовый колосс'
       or k=='SLUG_MAN' and s=='человек-слизень' then
        if index==1 then return s..' '..name,false end
        local noun=beast and forgotten[index] or G.inflect(s,index)
        if noun and noun~=s then return noun..' по имени '..name,false end
    end
end
-- Some demons have no sex. Here the noun, not the proper name, controls
-- agreement. Do not pass a neuter subject to a two-gender event template.
local function figure(figures,id,index,shown)
    if shown and shown:find('-зомби',1,true) and G.raised_figure then
        local fig=find(figures,id)
        local races=df.global.world.raws.creatures.all
        if fig and fig.race and fig.race>=0 and fig.race<#races and not (fig.name and fig.name.has_name) then
            local value=G.raised_figure(shown,races[fig.race].name[0],index)
            if value then return value,false end
        end
    end
    local text,woman=actor(figures,id,index,shown)
    if text then return text,woman end
    local fig=find(figures,id)
    local raws=df.global.world.raws.creatures.all
    if not fig or fig.sex~=-1 or not fig.race or fig.race<0 or fig.race>=#raws then return end
    local raw=raws[fig.race]
    if not raw.creature_id or not raw.creature_id:match('^DEMON_%d+$') then return end
    local kind,name=raw.name[0],proper(fig)
    if not name or not kind then return end
    local forms=G.terms.role[kind]
    if forms then kind=forms[1] end
    if not kind or kind:find('[a-zA-Z]') then return end
    local neuter=kind:match('^[^ ]+ое исчадие$') or kind:match('^[^ ]+ое чудище$')
        or kind:match('^[^ ]+ое чудовище$')
    if index==1 and kind:match('^[^ ]+ый громила$') then return kind..' по имени '..name,false end
    if not neuter and not kind:match('^дьявол цвета [^ ]+ [^ ]+$') then return end
    local noun=forms and forms[index] or G.creature_form(kind,index)
    if index==3 and neuter and noun==kind then
        local stem,head=kind:match('^([^ ]+)ое ([^ ]+)$')
        local dat=head and G.inflect(head,3)
        if dat and dat~=head then noun=stem..'ому '..dat end
    end
    if index~=1 and noun==kind and not (neuter and index==4) then return end
    return noun..' по имени '..name,neuter and 'neuter' or false
end
-- The link may begin with an invariant species label ("человек", "эльф").
-- Make the name the subject so that a feminine verb agrees with the person.
-- Creatures without sex keep their species as the grammatical subject.
local function named_actor(figures,id,index,shown)
    local name,gender=figure(figures,id,index,shown)
    if name and index==1 then
        local role,person=name:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]+) ([А-ЯЁ].*)$')
        local f=role and find(figures,id)
        if f and (f.sex==0 or f.sex==1) then name=person..' ('..role..')' end
    end
    return name,gender
end
local function compose(e,at_site,parts)
    local w=df.global.world
    local figures=w.history.figures
    if e.kind=='festival' or e.kind=='road' or e.kind=='territory' then return parts.civic end
    if e.loss then return G.deaths.compose(e,parts,w,find,proper,figure,report) end
    if e.office then return G.offices.compose(e,parts,w,find,figure,report) end
    if G.bonds.known(e.kind) then return G.bonds.compose(e,parts,figures,participant,report) end
    if G.duels.known(e.kind) then return G.duels.compose(e,parts,figures,actor) end
    if G.communities.known(e.kind) then return G.communities.compose(e,parts,w,find,actor,report) end
    if G.construction.known(e.kind) then return G.construction.compose(e,parts,w,find,proper,figure,report) end
    if G.journeys.known(e.kind) then
        local traveler=e.kind=='regional flight' and named_actor or figure
        return G.journeys.compose(e,parts,w,find,proper,traveler,report)
    end
    if e.attack then return G.battles.compose_attack(e,parts,w,find,proper,named_actor) end
    if e.raid then return G.battles.compose_raid(e,parts,w,find,proper,named_actor) end
    local who,female=person(figures,e.actor,at_site)
    if not who then return end
    local k=e.kind
    if object_case[k] then
        if at_site then return end
        local verb=report(female,k)
        -- The text fallback may already have turned the linked name into
        -- an accusative or added "по имени". Read its original descriptor.
        local shown=parts[3].tutoring and parts[4].raw:gsub('^the ','') or parts[4].new
        local other=participant(figures,e.target,object_case[k],shown)
        if not verb or not other then return end
        if other:find('^[СЗШЖсзшж][бвгджзйклмнпрстфхцчшщ]') then verb=verb:gsub(' с$',' со') end
        return {e.date,who,verb,other..'.'}
    end
    if k=='student' or k=='refusal' then
        local other,woman=person(figures,e.target,at_site)
        if not other then return end
        if k=='student' then
            if parts[3].tutoring then
                local shown=parts[4].raw:gsub('^the ','')
                other=participant(figures,e.target,1,shown) or other
            end
            local first=female and 'начала обучение. Её ' or 'начал обучение. Его '
            return {e.date,who,first..(woman and 'наставницей стала' or 'наставником стал'),other..'.'}
        end
        local site=find(w.world_data.sites,e.place)
        local name=proper(site)
        local where=G.location(site,false)
        if not name or not where then return end
        local decision=woman and 'предпочла работать в одиночку.' or 'предпочёл работать в одиночку.'
        local request=woman and 'У неё' or 'У него'
        local answer=female and 'хотела учиться' or 'хотел учиться'
        return {e.date,other,where,name,decision..' '..request..' '..answer,who..',',
                female and 'но получила отказ.' or 'но получил отказ.'}
    end
    local site=find(w.world_data.sites,e.target)
    local name=proper(site)
    local where=G.location(site,k=='study' or k=='science' or k=='flee')
    if not name or not where then return end
    if e.mood then
        local m=e.mood
        local verbs=moods[m]
        local verb=female and verbs[3] or verbs[2]
        if m==1 or m>=5 then
            return {e.date..(m>=5 and failure or ''),who,verb..' '..where,name..'.'}
        end
        if m==3 then return {e.date..' '..where,name,who,verb} end
        local object=participant(figures,e.actor,4,parts[m==4 and 3 or 4].new)
        if not object then return end
        if m==4 then return {e.date..' '..where,name,object,verb} end
        return {e.date..' '..where,name,parts[3].new,object,verb}
    end
    if k=='mercenary' or k=='thief' or k=='baby-snatcher' then
        local verb=report(female,'decided to become a '..k..', operating out of')
        local origin=G.origin(site)
        if not verb or not origin then return end
        return {e.date,who,verb:gsub('из$',origin),name..'.'}
    end
    if k=='settle' or k=='flee' then
        local verb=k=='settle' and (female and 'поселилась' or 'поселился') or (female and 'бежала' or 'бежал')
        return {e.date,who,verb..' '..where,name..'.'}
    end
    if k=='visit' or k=='inquiry' or k=='pilgrimage' then
        local verb=(female and 'побывала ' or 'побывал ')..where
        if k=='inquiry' then return {e.date,who,verb,name..',','чтобы собрать сведения.'} end
        if k=='pilgrimage' then verb='во время паломничества '..verb end
        return {e.date,who,verb,name..'.'}
    end
    if k=='job' then
        local role=G.past_career(e.career.old,e.career.new,female)
        if role then return {e.date,who,role..' '..where,name..'.'} end
        return
    end
    if k=='poem' then
        return {e.date,who,(female and 'стала поэтессой ' or 'стал поэтом ')..where,name..'.'}
    end
    if k=='work' then
        local work=e.work
        local wrote=female and 'написала' or 'написал'
        local title=work.title=='' and 'сочинение без названия' or 'сочинение «'..work.title..'»'
        if work.praise then
            local deity=proper(find(figures,work.praise))
            if not deity then return end
            local out={e.date,who}
            if work.mood~=-1 then
                out[3]=work.mood==181 and 'после молитвы божеству по имени' or 'после сна о божестве по имени'
                out[4]=deity
            end
            out[#out+1]=wrote..' '..where
            out[#out+1]=name
            out[#out+1]=title..'. В нём прославляется'
            out[#out+1]=deity..'.'
            return out
        end
        local words={e.date,who,wrote..' '..title..' '..where,name..'.'}
        if work.mood~=-1 then
            words[5]=(female and 'Её' or 'Его')..' вдохновил '..(work.mood==210 and 'сон.' or 'кошмар.')
        end
        return words
    end
    local why='чтобы заняться исследованиями.'
    if k=='study' then
        local teacher=e.mentor and find(figures,e.mentor)
        why='ради учёбы.'
        if teacher and teacher.sex==0 then why='чтобы быть ближе к наставнице.' end
        if teacher and teacher.sex==1 then why='чтобы быть ближе к наставнику.' end
    end
    return {e.date,who,(female and 'переехала ' or 'переехал ')..where,name..',',why}
end

-- Page text is only a placement guard. It does not supply names, sex, dates
-- or roles. A second plausible paragraph invalidates the first candidate too.
local dreams={['На это автора вдохновляет сон.']=210,['На это автора вдохновляет кошмар.']=211,
              ['На создание сочинения автора вдохновляет сон.']=210,['На создание сочинения автора вдохновляет кошмар.']=211}
local function displayed_title(title)
    -- The last formatting pass may have changed inner quotation marks.
    return (G.booktitle(title):gsub('[«»]','"'))
end
local function work_row(p,stamp)
    if (#p==4 or #p==5) and p[4].kind==1 then
        local title=p[3].new:match('^пишет сочинение «(.+)» в$')
        if not title and p[3].new=='Место написания —' then
            local date=stamp:match('^(.-) появляется сочинение без названия%. Автор —$')
            if date then stamp,title=date,''
            else stamp,title=stamp:match('^(.-) появляется сочинение «(.+)»%. Автор —$') end
        end
        local mood=#p==4 and -1 or (p[5].link<0 and dreams[p[5].new])
        if title and mood then return key('work',stamp,p[4].id,displayed_title(title)),mood end
    elseif (#p==6 or #p==8) and p[#p].kind==0 and p[#p-1].link<0 and p[#p-2].kind==1
        and p[#p-3].link<0 and p[#p-3].new=='пишет в' then
        local title=p[#p-1].new:match('^сочинение «(.+)», чтобы прославить$')
        if not title then return end
        local mood=-1
        if #p==8 then
            if p[4].kind~=0 or p[4].id~=p[8].id then return end
            if p[3].new=='после молитвы божеству по имени' then mood=181
            elseif p[3].new=='после сна о' then mood=209
            else return end
        end
        return key('work',stamp,p[#p-2].id,displayed_title(title)),mood,p[#p].id
    end
end
local function row(p,actor)
    if #p<4 or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 then return end
    local stamp=p[1].new
    if #p==7 and p[4].kind==1 and p[5].link<0 and p[6].kind==0 and p[6].id==actor and p[7].link<0
       and p[3].new=='в' and p[5].new=='отказывается брать' and p[7].new=='в ученики, предпочитая работать в одиночку.' then
        return key('refusal',stamp,p[2].id,p[4].id)
    end
    if p[2].id~=actor then return end
    local s=p[3].new
    if #p==4 and p[4].kind==0 then
        local action=p[3].tutoring or relations[s] or (s=='поступает в ученики к' and 'student')
        if action then return key(action,stamp,p[4].id) end
        return
    end
    if s:find('пишет',1,true) or s:find('^после ') or s=='Место написания —' then return work_row(p,stamp) end
    if p[4].kind~=1 then return end
    if #p==4 and (p[3].poet or s=='получает титул «поэт» в') then return key('poem',stamp,p[4].id) end
    if #p==4 then
        if decisions[s] then return key(decisions[s],stamp,p[4].id) end
        if p[3].career then return key('job',stamp,p[4].id,p[3].career) end
        if s=='поселяется в' or s:find('^поселяется в ') then return key('settle',stamp,p[4].id) end
        if s=='бежит в' or s:find('^бежит в ') or s=='прилетел' then return key('flee',stamp,p[4].id) end
        if s=='посещает' or s:find('^посещает поселение') then
            local date=stamp:match('^(.-) во время паломничества$')
            return key(date and 'pilgrimage' or 'visit',date or stamp,p[4].id)
        end
    end
    if #p~=5 or p[5].link>=0 then return end
    if (s=='посещает' or s=='посещает поселение') and p[5].new=='чтобы собрать сведения.' then
        return key('inquiry',stamp,p[4].id)
    end
    if s=='переезжает учиться в' and p[5].new=='чтобы быть рядом с наставником.' then return key('study',stamp,p[4].id) end
    if s=='переезжает в' and p[5].new=='чтобы заняться наукой.' then return key('science',stamp,p[4].id) end
end
local function mood_row(page,p)
    if (#p~=4 and #p~=5) or p[1].link>=0 then return end
    local clause=p[2].kind==1 and p[#p] or p[3]
    local m=mood_by_clause[clause.new]
    if not m or clause.link>=0 then return end
    local subject,place,suffix
    if m==1 or m>=5 then
        if #p~=4 then return end
        subject,place,suffix=p[2],p[4],m==1 and '' or failure
    else
        if m==0 or m==2 then
            if #p~=5 or p[3].link>=0 or p[3].new~=(m==0 and 'на' or 'в') then return end
        elseif #p~=4 then return end
        subject,place,suffix=p[#p-1],p[2],' в'
    end
    if subject.kind~=0 or place.kind~=1 or not subject.id or not place.id
        or page.id~=subject.id and page.site~=place.id
        or not place.new:match('^[А-ЯЁ][^.,!?«»"0-9]*%.?$') then return end
    local stamp,tail=p[1].new:match('^(В %d+ году)(.*)$')
    local facts=tail==suffix and by_person[subject.id]
    return facts and facts[key('mood/'..m,stamp,place.id)]
end
local methods={}
-- Long site histories can be delivered without the native event templates.
-- Keep display facts local to this one page. No DF object is cached.
local function lookup(self,p)
    if p.kind~=0 or not p.id or p.id<0 then return end
    local item=self.people[p.id]
    if item==nil then
        local full,female,race,n=person(df.global.world.history.figures,p.id,false,true)
        item=full and {full,female,race,style=G.name_style(n)} or false
        self.people[p.id]=item
    end
    return item
end
function methods:linked_person(p,index)
    local item=lookup(self,p)
    if not item or not item[3] then return end
    return G.linked_name(item[1],p.new,item[2],index,item[3]),item[2]
end
function methods:book_reference(p)
    return G.manuscripts.citation(df.global.world,p,find)
end
function methods:book_recipient(p)
    if p.id and p.id>=0 then return G.manuscripts.participant(df.global.world,find,named_actor,p,3) end
end
-- A figure labelled "master" can also be an owner. Only a recorded
-- apprenticeship in this direction makes the label unambiguous.
function methods:is_mentor(id)
    local t=teachers[self.id]
    return ready and t and t[id] and not (teachers[id] and teachers[id][self.id])
end
-- A fixed verb and a real site link supply the case and the place. Do not
-- attempt to undo the inflection of a translated compound name.
function methods:located(p,enter)
    if p.kind~=1 or not p.id or p.id<0 then return end
    local word,tail=p.new:match('^([А-ЯЁ][^.,!?«»"]*)([.,]?)$')
    if not word or word:find('[a-zA-Z0-9]') then return end
    local data=self.locations[p.id]
    if data==nil then
        local site=find(df.global.world.world_data.sites,p.id)
        local name=proper(site)
        data=name and {name,G.location(site,false),G.location(site,true)} or false
        self.locations[p.id]=data
    end
    local phrase=data and data[enter and 3 or 2]
    if not phrase then return end
    p.new=data[1]..tail
    return phrase
end
local routes={
    ['поселяется в']=false,['покупает дом в']=false,['наследует дом в']=false,
    ['возвращается в']=true,['переезжает в']=true,['бежит в']=true,
    ['совершает путешествие в']=true,
}
local function peers(self,parts)
    if #parts==4 and parts[1].link<0 and parts[2].kind==0 and parts[3].link<0 and parts[4].kind==1 then
        local verb=parts[3].new
        if routes[verb]~=nil then
            local place=self:located(parts[4],routes[verb])
            if place then parts[3].new=verb:gsub('в$',place) end
        end
    end
    for i,p in ipairs(parts) do
        if p.kind==0 and p.id~=self.id and p.new:find(' ',1,true) then
            local item=lookup(self,p)
            local lead=i>1 and parts[i-1].link<0 and parts[i-1].new
            if item then p.new=G.peer_label(item[1],item[2],p.new,item,lead) or p.new end
        end
    end
end
function methods:linked_site(p,enter)
    if not self.site or not self.alias or p.kind~=1 or p.id~=self.site then return end
    local word,tail=p.new:match('^(.-)([.,]?)$')
    if word~=self.alias and word~=self.name then return end
    local where=find(df.global.world.world_data.sites,p.id)
    local kind=G.location(where,enter)
    if not kind then return end
    p.new=self.name..tail
    if kind:find('^на ') then return enter and 'поселение' or 'поселении' end
    return (kind:gsub('^в ',''))
end
local function self_names(self,p)
    local alias=self.alias
    if not alias then return end
    if self.site then
        if #p==2 and p[1].kind==1 and p[1].id==self.site and p[1].new==alias and p[2].new:find('^— ') then
            p[1].new=self.name
        end
        for i,word in ipairs(p) do
            if i>=2 and word.kind==1 and word.id==self.site and p[i-1].new:find('поселени[еяи]$') then
                local base,tail=word.new:match('^(.-)([.,]?)$')
                if base==alias then word.new=self.name..tail end
            end
        end
        return
    end
    local first=p[1]
    if first.link<0 and first.new:sub(1,#alias+3)==alias..' — ' then
        local title=self.forms.epithet
        local intro=self.name..(title and ' по прозвищу «'..title..'»' or '')
        first.new=intro..first.new:sub(#alias+1)
    end
    for i,word in ipairs(p) do
        if word.kind==0 and word.id==self.id then
            local base,tail=word.new:match('^(.-)([.,!?]*)$')
            local lead=i>1 and p[i-1].link<0 and p[i-1].new
            local s=G.name_in_sentence(self.forms,base,lead)
            if not s and lead and lead:find('Имя$') and base=='«'..alias..'»' then s='«'..self.name..'»' end
            if s then word.new=s..tail end
        end
    end
end
-- The second link identifies the defeated fighter in every copy of the
-- event. The current page may be the attacker, the location or the era.
local function unscathed(p)
    if #p==5 and p[1].link<0 and p[2].kind==0 and p[3].link<0 and p[3].new=='сражается с'
       and p[4].kind==0 and p[5].link<0
       and p[5].new=='Побеждённый, однако, уходит невредимым.' then
        local target=find(df.global.world.history.figures,p[4].id)
        if target and (target.sex==0 or target.sex==1) then
            p[5].new=target.sex==0 and 'Она терпит поражение, но уходит невредимой.'
                                    or 'Он терпит поражение, но уходит невредимым.'
        end
    end
end
local function remember(self,fact,parts)
    if fact.copies then
        local batch=self.seen[fact] or {}
        batch[#batch+1]=parts
        self.seen[fact]=batch
        return
    end
    if fact.kind=='wild pair' then
        local entry=self.seen[fact]
        if entry==nil then self.seen[fact]={first=parts,offset=self.offset}
        elseif entry and not entry.second and entry.offset+1==self.offset then entry.second=parts
        else self.seen[fact]=false end
        return
    end
    if self.seen[fact]~=nil then self.seen[fact]=false else self.seen[fact]=parts end
end
-- The link identifies the site. Its translated case can differ from
-- the heading, but must not contain a number or a second sentence.
local function site_caption(link,last)
    local shown=last and link.new:match('^(.-)%.$') or link.new
    return shown:match('^[А-ЯЁ][А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —%-]*$')
end
local civic_tools={find=find,proper=proper,actor=named_actor,dates=dates,report=report,site_caption=site_caption}
local function civic(parts)
    if not parts[5] then return end
    local left,right=parts[2].kind,parts[4].kind
    if left==6 and G.communities.territory.handles(parts) then return G.communities.territory end
    if left==6 and right==6 and #parts==8 then return G.roads end
    if left==6 and right==1 or left==1 and right==6 then return G.festivals end
end
function methods:observe(parts)
    self.offset=(self.offset or 0)+1
    if parts[4] and (parts[2].kind==2 or parts[2].kind==3 or parts[4].kind==2 or parts[4].kind==3
        or parts[6] and (parts[6].kind==2 or parts[6].kind==3)
           and (parts[5].new=='возвращает' or parts[5].raw=='получает' or parts[3].heirloom))
        and G.manuscripts.apply(parts,self,df.global.world,find,proper,named_actor,report) then return end
    if parts[6] and (parts[2].kind==2 or parts[2].kind==3 or parts[2].kind==0 and
        (parts[3].kind==0 or parts[3].new=='побеждает' or parts[3].new=='вывозит'))
        and G.incidents.trophy(parts,self,df.global.world,find,proper,named_actor) then return end
    -- On a weapon page both figures are third parties. Check the linked
    -- weapon and the same dated casualty as on the wielder's biography.
    if self.mode==3 and (self.weapon_list or #parts==1 and parts[1].link<0
        and parts[1].new:match('^Убийств[ао]: %d+$')) then
        self.weapon_list=self.weapon_list or {}
        self.weapon_list[#self.weapon_list+1]=parts
    end
    if self.mode==3 and parts[8] and parts[8].kind==2 then
        local event,target,location=G.deaths.match(parts,self)
        local facts=event and by_person[parts[2].id]
        local fact=facts and facts[key(event,parts[1].new,target,location)]
        if fact and fact.loss=='struck down' then
            parts.weapon_actor=named_actor
            remember(self,fact,parts)
            return
        end
    end
    if parts[3] and ((parts[2].kind==0 and parts[3].new:find('^похищает'))
        or parts[3].raw=='was stolen from' or self.site and parts[1].stolen)
        and G.incidents.theft(parts,self,df.global.world,find,proper,named_actor,report) then return end
    if self.artifact then return end
    local handler=civic(parts)
    if handler then
        local fact,text=handler.match(parts,self,df.global.world,civic_tools)
        if fact then
            parts.civic=text
            remember(self,fact,parts)
        end
    end
    if parts[4] and parts[2].kind==0 and G.disguises
        and G.disguises.apply(disguises,parts,self,df.global.world,find,proper,named_actor) then return end
    unscathed(parts)
    if self.id or self.site then
        local mood=mood_row(self,parts)
        if mood then return remember(self,mood,parts) end
    end
    local event,target,location,structure,linked_actor,stamp
    if parts[2] and parts[2].kind==6 then
        event,target,location,linked_actor,stamp=G.battles.match_attack(parts,self)
        if not event then event,target,location,structure,stamp=G.construction.match(parts,self) end
    elseif parts[2] and parts[2].kind==0 then
        if parts[3] and parts[3].new:find('участвует в сражении',1,true)
            and G.battles.apply(parts,self.id,df.global.world,find,proper,figure,report) then return end
        if #parts==4 and G.incidents.apply(parts,self,df.global.world,named_actor,report) then return end
        if parts[4] and parts[4].kind==7 then
            event,target,location,structure=G.construction.occupied(parts,self)
        elseif parts[4] and (parts[4].kind==6 or G.offices.promise_shape(parts)) then
            event,target,location,linked_actor=G.offices.match(parts,self)
            if not event and parts[4].kind==6 then
                event,target,location,stamp=G.battles.match_raid(parts,self,df.global.world,find)
            end
        end
        if not event then
            event,target,location=G.journeys.match(parts,self)
            if not event then event,target,location=G.deaths.match(parts,self) end
        end
    end
    if event then
        local t=by_person[linked_actor or parts[2].id]
        local fact=t and t[key(event,stamp or parts[1].new,target,location,structure)]
        if fact and fact.appointer and fact.appointer~=parts[2].id then fact=nil end
        if fact and (not fact.loss or self.mode~=5 or self.region==fact.region) then remember(self,fact,parts) end
        self_names(self,parts)
        return peers(self,parts)
    end
    local community=G.communities.match(parts,self.id,self.entity)
    if not self.site and not self.id and not community then return peers(self,parts) end
    local actor=self.id
    local duel=not community and G.duels.match(parts,self.id,self.site)
    if duel or community then
        -- The other participant may lack a sex. Retain the independently
        -- verified name changes even when the new verb cannot be used.
        if self.id then self_names(self,parts) end
        peers(self,parts)
    elseif self.site then
        self_names(self,parts)
        if #parts<4 or parts[2].kind~=0 then return peers(self,parts) end
        local place=(#parts==8 and parts[6].kind==1) and parts[6] or parts[4]
        if place.kind~=1 or place.id~=self.site then return peers(self,parts) end
        actor=(#parts==7 and parts[6].kind==0 and parts[5].new=='отказывается брать') and parts[6].id or parts[2].id
    end
    local bond=self.id and G.bonds.match(parts,self.id)
    local k,mood,praise
    if bond or duel or community then
        actor=parts[2].id
        k=key(bond or duel or community,parts[1].new,parts[4].id)
    else
        k,mood,praise=row(parts,actor)
    end
    local facts=by_person[actor]
    if not k then
        if not self.site then self_names(self,parts) end
        return peers(self,parts)
    end
    local fact=k and facts and facts[k]
    if fact==false then return end -- two candidates, leave this row untouched
    if duel and fact and self.site and fact.battle_site~=self.site then return end
    if not fact then
        if duel or community then return end
        if not self.site then self_names(self,parts) end
        return peers(self,parts)
    end
    -- A known destination is independent of the traveller's identity.
    -- Keep it even if the verb must remain in the present tense.
    if fact.kind=='settle' or fact.kind=='flee' then peers(self,parts) end
    if fact and (not fact.work or (fact.work.mood==mood and fact.work.praise==praise)) then
        remember(self,fact,parts)
    end
end
function methods:finish(box,substitute)
    local changed=false
    local confirmed=self.weapon_list and {}
    for fact,p in pairs(self.seen) do
        if p and fact.copies then
            if #p==fact.copies then
                local ok,text=pcall(compose,fact,self.site,p[1])
                if ok and text and #text==#p[1] then
                    for _,row in ipairs(p) do
                        for i,s in ipairs(text) do substitute(box,row[i],s) end
                    end
                    changed=true
                end
            end
        elseif p and fact.kind=='wild pair' then
            local ok,left,right=pcall(G.journeys.pair,fact,p,participant)
            if ok and left and right then
                for i,s in ipairs(left) do substitute(box,p.first[i],s) end
                for i,s in ipairs(right) do substitute(box,p.second[i],s) end
                changed=true
            end
        elseif p then
            local ok,text=pcall(compose,fact,self.site,p)
            if ok and text and #text==#p then
                for i,s in ipairs(text) do substitute(box,p[i],s) end
                if confirmed and p.weapon_actor then confirmed[#confirmed+1]=fact end
                changed=true
            end
        end
    end
    if confirmed then
        G.deaths.labels(self.weapon_list,confirmed,df.global.world,find,proper,box,substitute)
    end
    return changed
end
local function subject(t,header)
    if not header then return end
    local name,alias,rest=header:match('^([^,]+), "([^"]+)", (.*)$')
    if not name or name==alias then return end
    local w=df.global.world
    if t.site then
        if proper(find(w.world_data.sites,t.site))~=name then return end
    else
        local who,female,_,n=person(w.history.figures,t.id)
        if who~=name then return end
        local style=G.name_style(n)
        if rest:sub(1,4)~=(female and '(ж.)' or '(м.)') then
            -- God and creature captions can omit the sex marker entirely.
            -- Never accept a contrary one or rely on an unverified alias.
            if not style or rest:find('^%(') then return end
            local deity=female and 'богиня' or 'бог'
            if not rest:find(' '..deity..'$') and not rest:find('^'..deity..' в облике ')
               and not rest:find(' чудище$') and not rest:find(' исчадие$') then return end
        end
        t.forms=G.person_forms(who,alias,female,style)
        if not t.forms then return end
    end
    t.name,t.alias=name,alias
end
function C.page(scr,page)
    if not ready or page.index<0 then return end
    local id,site
    if page.mode==1 and page.index<#scr.histfigs then
        id=scr.histfigs[page.index]
    elseif page.mode==2 and scr.sites and page.index<#scr.sites then
        site=scr.sites[page.index]
    elseif page.mode==3 or page.mode==4 then
        local refs=page.mode==3 and scr.artifacts or scr.codices
        if refs and page.index<#refs and refs[page.index]>=0 then
            return setmetatable({mode=page.mode,artifact=refs[page.index],seen={}},{__index=methods})
        end
        return
    elseif page.mode==5 or page.mode==6 or page.mode==8 or page.mode==9 or page.mode==12 then
        -- DF uses mode 12 for the underground layer and 6 for entities.
        -- Region, organisation, building and event histories also link to actors.
        -- Their page index does not identify a historical figure.
        local t={mode=page.mode,seen={},people={},locations={}}
        if page.mode==6 and scr.entities and page.index<#scr.entities then t.entity=scr.entities[page.index] end
        if page.mode==5 and scr.regions and page.index<#scr.regions then t.region=scr.regions[page.index] end
        if page.mode==12 and scr.layers and page.index<#scr.layers then t.layer=scr.layers[page.index] end
        if page.mode==8 and scr.structure_sites and scr.structures_indices
           and page.index<#scr.structure_sites and page.index<#scr.structures_indices then
            t.building_site,t.structure=scr.structure_sites[page.index],scr.structures_indices[page.index]
        end
        return setmetatable(t,{__index=methods})
    else return end
    local t={id=id,site=site,seen={},people={},locations={}}
    subject(t,page.header)
    return setmetatable(t,{__index=methods})
end
end
