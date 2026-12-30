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

-- A battle's participants do not identify its commanders. The separate
-- WAR_ATTACKED_SITE record also distinguishes a local government from
-- its defending civilisation. Hired companies have their own link layouts.
local function attack(attacker,group,defender)
    return 'attack/'..attacker..'/'..group..'/'..defender
end
function B.record_attack(e,add)
    if e.attacker_merc_enid~=-1 or e.defender_merc_enid~=-1
        or e.attacker_civ<0 or e.site_civ<0 or e.defender_civ<0 or e.site<0
        or e.attacker_civ==e.site_civ or e.attacker_civ==e.defender_civ
        or e.attacker_general_hf<0 or e.defender_general_hf< -1
        or e.attacker_general_hf==e.defender_general_hf then return end
    local k=attack(e.attacker_civ,e.site_civ,e.defender_general_hf)
    local fact=add(e,k,e.attacker_general_hf,e.defender_civ,e.site)
    if fact then fact.attack=true end
end
function B.match_attack(p,page)
    local n=#p
    if (n~=8 and n~=10 and n~=12) or p[1].link>=0 or p[2].kind~=6 or p[3].link>=0
        or p[3].new~='нападает на' and p[3].new~='нападают на' or p[4].kind~=6 then return end
    local pos=n==12 and 8 or 6
    if n==12 and (p[5].link>=0 or p[5].new~='из' or p[6].kind~=6 or p[4].id==p[6].id) then return end
    if p[pos-1].link>=0 or p[pos-1].new~='в' or p[pos].kind~=1 or p[pos+1].link>=0
        or p[pos+1].new~='Нападение возглавляет' or p[pos+2].kind~=0 then return end
    if n>8 and (p[n-1].link>=0 or p[n-1].new~='оборону —' or p[n].kind~=0) then return end
    for i=2,n,2 do
        local mark=(i==pos or i==n) and '.' or i==pos+2 and ',' or ''
        local shown=p[i].new:match('^[А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —%-]+([,.]?)$')
        if not p[i].id or p[i].id<0 or shown~=mark then return end
    end
    local civ,local_group,other=p[2].id,p[4].id,p[pos-2].id
    local leader,defence=p[pos+2].id,n>8 and p[n].id or -1
    if page.site~=p[pos].id and page.id~=leader and (defence<0 or page.id~=defence)
        and page.entity~=civ and page.entity~=local_group and page.entity~=other then return end
    return attack(civ,local_group,defence),other,p[pos].id,leader
end
local function ending(female)
    return female=='neuter' and 'о' or female and 'а' or ''
end
function B.compose_attack(e,p,w,find,proper,actor)
    local kind,invader=G.communities.caption(w,find,p[2].id,1)
    local target,group=G.communities.caption(w,find,p[4].id,1)
    local site=find(w.world_data.sites,e.place)
    local where,name=G.location(site,false),proper(site)
    if kind~='цивилизацию' or not group or not where or not name then return end
    local out={e.date..' цивилизация',invader,'напала на '..target,group}
    if #p==12 then
        local origin,title=G.communities.caption(w,find,e.target,2)
        if origin~='цивилизации' then return end
        out[5],out[6]='из '..origin,title
    end
    local pos=#out+2
    out[pos-1],out[pos]=where,name..'.'
    local figures=w.history.figures
    local who,female=actor(figures,e.actor,1,p[pos+2].new)
    if not who then return end
    out[pos+1],out[pos+2]='Нападение возглавил'..ending(female),who..'.'
    if #p>8 then
        local defender,woman=actor(figures,p[#p].id,1,p[#p].new)
        if not defender then return end
        out[pos+3],out[pos+4]='Защитниками командовал'..ending(woman),defender..'.'
    end
    return out
end
end
