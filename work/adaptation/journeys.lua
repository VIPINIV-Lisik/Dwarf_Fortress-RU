-- Moves outside settlements and abductions. A region and a site can share
-- an integer ID. Check both the link type and the corresponding world field.
return function(G)
local J={}
G.journeys=J
local regional={
    range='began wandering the region of',
    inhabit='settled in the region of',
    hunt='began hunting great beasts in',
    trip='made a journey to',
}
function J.travel(e,add)
    if not e.reason or e.reason.is_escape~=false or #e.group~=1 then return end
    local who=e.group[0]
    if e.reason.is_return then
        if e.site>=0 and e.region==-1 and e.layer==-1 then add(e,'return',who,e.site) end
    elseif e.site==-1 then
        if e.region>=0 and e.layer==-1 then add(e,'trip',who,e.region) end
        if e.layer>=0 and e.region==-1 then add(e,'descent',who,e.layer) end
    end
end
function J.record(e,following,add)
    if e.site~=-1 then return end
    -- "Fled into" is a refugee state. "Fled to" can instead be a
    -- wanderer's flight to a region. Neither identifies a new settlement.
    if e.layer==-1 and e.region>=0 and
       (e.state==df.whereabouts_type.refugee and e.reason==df.history_event_reason.none
        or e.state==df.whereabouts_type.wanderer and e.reason==df.history_event_reason.flight) then
        add(e,'regional flight',e.hfid,e.region)
        return
    end
    if e.reason~=df.history_event_reason.none then return end
    if e.layer>=0 and e.region==-1 and e.state==df.whereabouts_type.wanderer then
        add(e,'depths',e.hfid,e.layer)
        return
    end
    if e.layer~=-1 then return end
    if e.region>=0 then
        if e.state==df.whereabouts_type.settler then add(e,'inhabit',e.hfid,e.region)
        elseif e.state==df.whereabouts_type.wanderer then add(e,'range',e.hfid,e.region) end
        return
    end
    -- DF renders the job change and departure with identical sentences.
    -- Only distinguish them when the records themselves are consecutive.
    local b=following
    if e.region~=-1 or e.state~=df.whereabouts_type.wanderer or not b then return end
    if df.history_event_type[b:getType()]=='CHANGE_HF_JOB' and b.id==e.id+1
       and b.hfid==e.hfid and b.year==e.year and b.seconds==e.seconds
       and b.site==-1 and b.region==-1 and b.layer==-1
       and b.old_job==df.profession.STANDARD and b.new_job==df.profession.MONSTER_SLAYER then
        add(e,'wild pair',e.hfid,e.hfid)
    end
end
function J.match(p,page)
    if #p<3 or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 then return end
    local actor,verb=p[2].id,p[3].new
    if not actor or actor<0 then return end
    if #p==3 and actor==page.id and verb=='начинает скитаться по глуши.' then
        return 'wild pair',actor
    elseif #p==4 and p[4].kind==4 and p[4].id and (actor==page.id or page.region==p[4].id) then
        if verb=='бежит в' or verb=='бежит в край' or verb=='прилетел' or verb=='бежали в' then
            return 'regional flight',p[4].id
        end
        if verb=='поселяется в' then return 'inhabit',p[4].id end
        if verb=='начинает скитаться по' then return 'range',p[4].id end
        if verb=='начинает охоту на великих зверей в' then return 'hunt',p[4].id end
        if verb=='совершает путешествие в' then return 'trip',p[4].id end
    elseif #p==4 and p[4].kind==1 and p[4].id and (actor==page.id or page.site==p[4].id)
       and verb=='возвращается в' then return 'return',p[4].id
    elseif #p==4 and p[4].kind==5 and p[4].id and (actor==page.id or page.layer==p[4].id)
       then
        if verb=='начинает скитаться по' and p[4].new=='глубинам мира.' then return 'depths',p[4].id end
        if verb=='совершает путешествие в' and p[4].new=='глубины мира.' then return 'descent',p[4].id end
    elseif #p==6 and verb=='похищает' and p[4].kind==0 and p[4].id and p[5].link<0 and p[5].new=='из'
       and p[6].kind==1 and p[6].id and (actor==page.id or p[4].id==page.id or p[6].id==page.site or page.mode==9) then
        return 'abducted',p[4].id,p[6].id
    end
end
function J.known(kind)
    return regional[kind] or kind=='regional flight' or kind=='abducted' or kind=='depths' or kind=='descent' or kind=='return'
end
function J.compose(e,p,w,find,proper,participant,report)
    local who,female=participant(w.history.figures,e.actor,1,p[2].new)
    if not who then return end
    if e.kind=='return' then
        local site=find(w.world_data.sites,e.target)
        local name,where=proper(site),G.location(site,true)
        local verb=report(female,'returned to')
        if name and where and verb and verb:match(' в$') then
            return {e.date,who,verb:gsub('в$',where),name..'.'}
        end
        return
    end
    if e.kind=='descent' then
        local verb=report(female,'made a journey to')
        if verb then return {e.date,who,verb,'глубины мира.'} end
        return
    end
    if e.kind=='depths' then
        local verb=report(female,'began wandering')
        if verb then return {e.date,who,verb,'глубинам мира.'} end
        return
    end
    if e.kind=='abducted' then
        local other=participant(w.history.figures,e.target,4,p[4].new)
        local site=find(w.world_data.sites,e.place)
        local name,where=proper(site),G.origin(site)
        if not name or not where or not other then return end
        local phrase=G.terms.abduction[(female and 'She ' or 'He ')..'abducted {1} from {2}.']
        local verb=phrase and phrase:match(female and '^Она (.+) {1} из {2}%.$' or '^Он (.+) {1} из {2}%.$')
        if verb then return {e.date,who,verb,other,where,name..'.'} end
        return
    end
    local regions=w.world_data.regions
    if not regions or e.target>=#regions then return end
    local region=regions[e.target]
    if not region or region.index~=e.target then return end
    local name=G.region_name(region.name)
    if not name then return end
    if e.kind=='regional flight' then
        local verb=female=='neuter' and 'бежало' or female and 'бежала' or 'бежал'
        return {e.date,who,verb..' в край','«'..name..'».'}
    end
    local verb=report(female,regional[e.kind])
    if verb and e.kind=='hunt' then verb=verb..' краю' end
    if verb and e.kind=='trip' then verb=verb..' край' end
    if verb then return {e.date,who,verb,'«'..name..'».'} end
end
local function phrase(female,action)
    local source=(female and 'She ' or 'He ')..action..'.'
    local words=G.terms.journey[source]
    return words and words:match(female and '^Она (.+%.)$' or '^Он (.+%.)$')
end
function J.pair(e,rows,participant)
    if not rows.second or rows.first[2].new~=rows.second[2].new then return end
    local who,female=participant(df.global.world.history.figures,e.actor,1,rows.first[2].new)
    if not who then return end
    local left,right=phrase(female,'began wandering the wilds'),phrase(female,'became a monster slayer')
    if left and right then return {e.date,who,left},{e.date,who,right} end
end
end
