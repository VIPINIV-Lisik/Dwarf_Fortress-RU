-- Interpret a casualty only if the historical event and the visible clause
-- agree. A site and a region have separate ID spaces. Keep every link in
-- its original UI slot, even when both biographies describe the same death.
return function(G)
local D={}
G.deaths=D
local active={
    STRUCK_DOWN={'убивает','struck down'},
    SHOT={'убивает выстрелом','shot and killed'},
    MURDER={'убивает','murdered'},
    BURY_ALIVE={'погребает','buried {1} alive','заживо в'},
    DROWN_BY={'топит','drowned'},
    FEED_TO_BEASTS={'отдаёт','fed {1} to beasts','на растерзание зверям в'},
}
local passive={
    STRUCK_DOWN={'гибнет от руки','was struck down by'},
    SHOT={'гибнет от выстрела','was shot and killed by'},
    MURDER={'гибнет от руки убийцы','was murdered by'},
}
local alone={
    EXECUTION_GENERIC={'гибнет на казни в','was executed'},
    LEAPT_FROM_HEIGHT={'бросается с большой высоты в','leapt from a great height'},
    HACK_TO_PIECES={'погибает, изрубленный на куски в','was hacked to pieces'},
}
local age='умирает от старости.'
local clauses={['пожирает']='в',['сражает']='в'}
local endings={}
for _,list in ipairs({active,passive}) do
    for _,v in pairs(list) do clauses[v[1]]=v[3] or 'в' end
end
for _,v in pairs(alone) do endings[v[1]]=true end
local function species(race,caste,index)
    local raws=df.global.world.raws.creatures.all
    if race<0 or race>=#raws or caste<0 then return end
    local forms=raws[race].caste
    if not forms or caste>=#forms then return end
    local name=forms[caste].caste_name[0]
    if not name or name=='' or name:find('[a-zA-Z]') then return end
    return G.creature_form(name,index)
end
local function key(location,verb) return 'death/'..location..'/'..verb end
local function register(add,e,region,u,v,verb,action,index,animal)
    local site=e.site>=0
    local location=site and 1 or 4
    local fact=add(e,key(location,verb),u,v,site and e.site or region)
    if not fact then return end
    fact.loss=action
    fact.case=index
    fact.region=region
    fact.animal=animal
    if animal and index==4 then
        fact.prey_ids={[e.id]=true}
        fact.copies=1
    end
end
function D.record(e,kind,add)
    if kind=='CREATURE_DEVOURED' then
        if e.eater<0 or e.victim==e.eater then return end
        if e.victim>=0 then
            register(add,e,e.region,e.eater,e.victim,'пожирает','devoured',4)
        elseif e.entity>=0 and e.site>=0 then
            local animal=species(e.race,e.caste,4)
            if animal then
                register(add,e,e.region,e.eater,e.entity,'пожирает '..animal..' из','devoured',4,animal)
            end
        end
        return
    end
    local cause=df.death_type[e.death_cause]
    local u,v=e.victim_hf,e.slayer_hf
    if u<0 or u==v then return end
    if cause=='OLD_AGE' and v==-1 and e.site==-1 and e.subregion==-1 then
        local fact=add(e,key(0,age),u,u)
        if fact then fact.loss='died of old age' end
        return
    end
    local region=e.subregion
    if v>=0 then
        local a,b=active[cause],passive[cause]
        if a then register(add,e,region,v,u,a[1],a[2],4) end
        if b then register(add,e,region,u,v,b[1],b[2],2) end
    elseif cause=='STRUCK_DOWN' then
        local animal=species(e.slayer_race,e.slayer_caste,2)
        if animal then
            register(add,e,region,u,u,'гибнет от руки '..animal..' в',passive[cause][2],2,animal)
        end
    elseif alone[cause] then
        register(add,e,region,u,u,alone[cause][1],alone[cause][2])
    end
end
-- Multiple anonymous animals of the same kind can be eaten at the same
-- time. Render only a complete group with distinct event IDs. No per-event
-- identity or order is inferred from identical descriptions.
function D.another(fact,e)
    if not fact.prey_ids or fact.prey_ids[e.id] then return false end
    fact.prey_ids[e.id]=true
    fact.copies=fact.copies+1
    return true
end
function D.match(p,page)
    local n=#p
    -- Closing punctuation sometimes occupies a separate, now empty slot.
    -- The paragraph pass has already moved it to the artifact caption.
    if n==9 and p[9].link<0 and p[9].raw=='».' and p[9].new=='' then n=8 end
    if (n~=3 and n~=4 and n~=6 and n~=8) or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 then return end
    local u,verb=p[2].id,p[3].new
    if not u or u<0 then return end
    if n==3 then
        if page.id==u and verb==age then return key(0,age),u end
        return
    end
    local at=n==4 and p[4] or p[6]
    if (at.kind~=1 and at.kind~=4) or not at.id or at.id<0 then return end
    local v=u
    local ok=page.id==u or (at.kind==1 and page.site==at.id) or page.mode==5 or page.mode==9
    if n==4 then
        if not endings[verb] and not verb:match('^гибнет от руки .+ в$') then return end
    else
        if p[5].link>=0 then return end
        v=p[4].id
        if not v or v<0 then return end
        if n==8 then
            if verb~='сражает' or p[7].link>=0 or p[7].new~='Орудие убийства —' or p[8].kind~=2 then return end
            if page.mode==3 and page.artifact and page.artifact==p[8].id then ok=true end
        elseif verb=='сражает' then return end
        if p[4].kind==6 then
            if not verb:match('^пожирает .+ из$') or p[5].new~='в' then return end
            ok=ok or page.entity==v
        elseif p[4].kind==0 then
            if p[5].new~=clauses[verb] then return end
            ok=ok or page.id==v
        else return end
        if n==8 then verb='убивает' end
    end
    if ok then return key(at.kind,verb),v,at.id end
end
local function location(e,w,find,proper)
    if e.kind:find('^death/4/') then
        local regions=w.world_data.regions
        if not regions or e.place>=#regions then return end
        local region=regions[e.place]
        if not region or region.index~=e.place then return end
        local name=G.region_name(region.name)
        if name then return 'в краю','«'..name..'».' end
    else
        local site=find(w.world_data.sites,e.place)
        local at,name=G.location(site,false),proper(site)
        if at and name then return at,name..'.' end
    end
end
local function phrase(female,action)
    if female=='neuter' then
        local sentence=G.terms.death['It '..action..'.']
        return sentence and sentence:match('^Оно (.+)%.$')
    end
    local sentence=G.terms.death[(female and 'She ' or 'He ')..action..'.']
    return sentence and sentence:match(female and '^Она (.+)%.$' or '^Он (.+)%.$')
end
function D.compose(e,p,w,find,proper,figure,report)
    local who,female=(p.weapon_actor or figure)(w.history.figures,e.actor,1,p[2].new)
    if not who then return end
    if #p==3 then
        local verb=phrase(female,e.loss)
        if verb then return {e.date,who,verb..'.'} end
        return
    end
    local at,name=location(e,w,find,proper)
    if not at then return end
    if #p==4 then
        local verb
        if e.animal then
            local hit=report(female,e.loss)
            if hit then verb=hit..' '..e.animal end
        else verb=phrase(female,e.loss) end
        if verb then return {e.date,who,verb..' '..at,name} end
        return
    end
    local verb,other
    if e.animal then
        local group,title=G.communities.caption(w,find,e.target,2)
        verb=report(female,e.loss)
        if not group or not verb then return end
        verb=verb..' '..e.animal..' из '..group
        other=title
    else
        other=figure(w.history.figures,e.target,e.case,p[4].new)
        if e.loss:find('{1}',1,true) then
            local text=phrase(female,e.loss)
            if not text then return end
            local ending
            verb,ending=text:match('^(.+) {1} (.+)$')
            if ending then at=ending..' '..at end
        else verb=report(female,e.loss) end
    end
    if not other or not verb then return end
    local out={e.date,who,verb,other,at,name}
    if #p>=8 then
        if e.loss~='struck down' then return end
        out[7],out[8]=p[7].new,p[8].new
        if p[9] then out[9]=p[9].new end
    end
    return out
end
-- DF lists the victims first and the slayers separately. A list can include
-- other causes of death or several slayers. Only expand a complete list
-- whose figures have already been verified in the events on this weapon.
function D.labels(rows,events,w,find,proper,box,substitute)
    local count=#events
    if count==0 or #rows~=count+3 then return end
    local heading=rows[count+2]
    if #heading~=1 or heading[1].link>=0 or heading[1].new~='Убийца'
        or rows[1][1].new~=(count==1 and 'Убийство: ' or 'Убийства: ')..count then return end
    local actor,targets=events[1].actor,{}
    for _,e in ipairs(events) do
        if e.actor~=actor or targets[e.target] then return end
        targets[e.target]=e
    end
    local changes={}
    for i=2,#rows do
        local p=rows[i]
        if p~=heading then
            if #p~=2 or p[1].kind~=0 or p[2].link>=0 then return end
            local id=p[1].id
            local fig=find(w.history.figures,id)
            local name=proper(fig)
            local races=w.raws.creatures.all
            if not name or not fig.race or fig.race<0 or fig.race>=#races
                or not fig.born_year or not fig.died_year then return end
            local alias,role,mark=p[1].new:match('^([^,]+), ([^,.]+)([,.])$')
            if not alias or alias==name or alias:match('^[^ ]+')~=name:match('^[^ ]+')
                or alias:find('[^А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —%-]')
                or role~=races[fig.race].name[0] then return end
            if i==#rows then
                local born=fig.born_year>=0 and 'род. '..fig.born_year..'. ' or ''
                if id~=actor or fig.died_year~=-1 or mark~=(born=='' and '.' or ',')
                    or p[2].new~=born..'Убийств — '..count then return end
            else
                local death=targets[id]
                if not death or mark~=',' or fig.born_year<0 or fig.died_year<0
                    or not death.date:find(' '..fig.died_year..'-',1,true)
                    or p[2].new~='род. '..fig.born_year..' ум. '..fig.died_year then return end
                targets[id]=nil
            end
            local shown=name..', «'..alias..'», '..role..mark
            if box.current_width>0 and #shown+1+#p[2].new>box.current_width then return end
            changes[p[1]]=shown
        end
    end
    for link,text in pairs(changes) do substitute(box,link,text) end
end
end
