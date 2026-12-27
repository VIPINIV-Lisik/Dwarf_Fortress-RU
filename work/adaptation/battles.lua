-- DF lists participation on the fighter's page. The battle title is
-- plain text, but the fighter and the place are links with stable IDs.
return function(G)
local B={}
G.battles=B
local cursor,ready,groups
function B.clear()
    cursor,ready,groups=0,false,{}
end
local function key(stamp,kind,id)
    return stamp..'/'..kind..'/'..id
end
local function fighters(t,ids,side)
    for i=0,#ids-1 do
        local id=ids[i]
        if id>=0 then
            -- Several battles can occur at the same place in one month.
            -- Do not choose a side when the memberships disagree.
            if t[id] and t[id]~=side then t[id]=0 else t[id]=side end
        end
    end
end
local function record(c,dates)
    local kind,id
    if c.site>=0 then kind,id=1,c.site
    elseif c.region>=0 then kind,id=4,c.region
    else return end
    local stamp,date=dates{year=c.start_year,seconds=c.start_seconds}
    if not stamp then return end
    local k=key(stamp,kind,id)
    local t=groups[k] or {date=date}
    groups[k]=t
    fighters(t,c.attacker_hf,1)
    fighters(t,c.defender_hf,2)
    -- Noncombatants do not belong to either list of fighters.
end
local function scan(history,dates)
    local all=history.event_collections and history.event_collections.all
    local types=df.history_event_collection_type
    if not all or not types then ready=true return end
    local last=math.min(cursor+512,#all)
    for i=cursor,last-1 do
        local c=all[i]
        local kind=types[c:getType()]
        if kind=='BATTLE' then record(c,dates)
        elseif kind=='BEAST_ATTACK' or kind=='THEFT' then G.incidents.collection(c,kind) end
    end
    cursor=last
    ready=cursor==#all
end
function B.scan(history,dates)
    if not ready and not pcall(scan,history,dates) then
        -- Unsupported collections cannot invalidate unrelated biographies.
        groups,ready={},true
    end
end

local places={['защищая']=2,['нападая на']=1}
function B.apply(p,owner,w,find,proper,figure,report)
    if not ready or not owner or not p[4] or p[1].link>=0 or p[3].link>=0
        or p[2].id~=owner or (p[4].kind~=1 and p[4].kind~=4) or not p[4].id then return end
    local verb=p[3].new
    local merc=verb:find('^по найму ')~=nil
    if merc then verb=verb:sub(#'по найму '+1) end
    if not verb:find('^участвует в сражении «') then return end
    local team=#p==6 or (#p==7 and p[7].link<0 and p[7].new=='')
    if team then
        if not merc or p[5].link>=0 or p[5].new~='в составе отряда' or p[6].kind~=6 then return end
    elseif #p~=4 then return end
    local place=p[4]
    local t=groups[key(p[1].new,place.kind,place.id)]
    local side=t and t[owner]
    if not side or side==0 then return end
    local title,tail=verb:match('^участвует в сражении («[^«»]+»)(.+)$')
    if not title or title:find('[a-zA-Z]') then return end
    local who,female=figure(w.history.figures,owner,1,p[2].new)
    if not who then return end
    local action=report(female,merc and 'fought as a mercenary in the battle of' or 'took part in the battle of')
    if not action then return end
    local dest=place.new
    local stop=team and '' or '.'
    if place.kind==1 then
        local modifier=tail:match('^, (.+)$')
        if places[modifier]~=side then return end
        if side==1 then tail=', атакуя' end
        local site=find(w.world_data.sites,place.id)
        local name,where=proper(site),G.location(site,true)
        if name and where then
            tail=tail..' '..where:gsub('^в ',''):gsub('^на ','')
            dest=name..stop
        end
    else
        if tail~=' в' then return end
        local regions=w.world_data.regions
        local region=regions and place.id>=0 and place.id<#regions and regions[place.id]
        local name=region and region.index==place.id and G.region_name(region.name)
        if name then tail=' в краю' dest='«'..name..'»'..stop end
    end
    -- Keep this row's title, never substitute another battle that happened
    -- to have the same date and location. The optional company link stays put.
    p[1].new,p[2].new,p[3].new,place.new=t.date,who,action..' '..title..tail,dest
    return true
end
end
