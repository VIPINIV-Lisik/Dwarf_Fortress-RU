-- A site and a civilisation each get a copy of the same construction
-- record. Names are ordinary text. The four entity/site links stay put.
return function(G)
local R={}
G.roads=R
local index
function R.clear()
    index={}
end
local function key(stamp,builders,civ,a,b)
    return table.concat({stamp,builders,civ,a,b},'/')
end
function R.record(e,i,dates)
    if e.id<0 or e.site_civ<0 or e.civ<0 or e.civ==e.site_civ or e.construction<0
       or e.site1<0 or e.site2<0 or e.site1==e.site2 or e.master_construction< -1
       or e.master_construction==e.construction then return end
    local stamp,date=dates(e)
    if not stamp then return end
    local k=key(stamp,e.site_civ,e.civ,e.site1,e.site2)
    local bucket=index[k] or {roots={}}
    index[k]=bucket
    local fact={kind='road',event=e.id,slot=i,object=e.construction,master=e.master_construction,
        year=e.year,seconds=e.seconds,date=date}
    bucket[#bucket+1]=fact
    if fact.master==-1 then
        if bucket.roots[fact.object]==nil then bucket.roots[fact.object]=fact
        else bucket.roots[fact.object]=false end
    end
end

local function endpoint(w,link,tools,last)
    if not tools.site_caption(link,last) then return end
    local id=link.id
    local site=tools.find(w.world_data.sites,id)
    local name=tools.proper(site)
    local origin=G.origin(site)
    if name and origin then return name,origin:match('^[^ ]+ (.+)$') end
end

-- Do not infer the category from the first noun in a translated title.
-- Recheck the event and both endpoints for the bridge and its parent.
local function lookup(w,find,f,builders,civ,a,b)
    local e=w.history.events[f.slot]
    if not e or e.id~=f.event or df.history_event_type[e:getType()]~='CREATED_WORLD_CONSTRUCTION'
        or e.year~=f.year or e.seconds~=f.seconds or e.construction~=f.object
        or e.master_construction~=f.master or e.site_civ~=builders or e.civ~=civ or e.site1~=a or e.site2~=b then return end
    local obj=find(w.world_data.constructions.list,f.object)
    if obj then return G.entity_name(obj.name),df.world_construction_type[obj:getType()] end
end
local function phrase(f,bucket,name,parent,w,find,builders,civ,a,b)
    if (f.master==-1)~=(parent==nil) then return end
    local caption,kind=lookup(w,find,f,builders,civ,a,b)
    if not caption or G.lower(caption)~=G.lower(name) then return end
    if not parent then
        if kind=='ROAD' then return 'проложила дорогу «'..caption..'»' end
        if kind=='TUNNEL' then return 'проложила туннель «'..caption..'»' end
        return false
    end
    local master=bucket.roots[f.master]
    if not master or master.year~=f.year or master.seconds~=f.seconds then return false end
    local title,category=lookup(w,find,master,builders,civ,a,b)
    if not title then return false end
    if G.lower(title)~=G.lower(parent) then return end
    if kind=='BRIDGE' and category=='ROAD' then
        return 'построила мост «'..caption..'». Он стал частью дороги «'..title..'»'
    end
    return false
end
local function description(p)
    if p[3].raw=='of' then
        local title=p[5].raw:match('^finished the construction of ([^%.]+) connecting$')
        local stamp=p[1].new:match('^(.+) община$')
        if not title or not stamp then return end
        local part,parent=title:match('^(.-) as a part of (.+)$')
        return stamp,part or title,parent,true
    end
    if p[3].new~='из' then return end
    local name,parent=p[5].new:match('^заверша[ею]т строительство «([^«»]+)» %(([^()]+)%), связав$')
    if not name then name=p[5].new:match('^заверша[ею]т строительство «([^«»]+)», связав$') end
    if name then return p[1].new,name,parent,false end
end
local function resolve(p,page,w,tools)
    if p[1].link>=0 or p[3].link>=0 or p[5].link>=0 or p[7].link>=0
        or p[6].kind~=1 or p[8].kind~=1 or p[7].new~='и' then return end
    local builders,civ,a,b=p[2].id,p[4].id,p[6].id,p[8].id
    if not ((page.entity and (page.entity==builders or page.entity==civ))
        or (page.site and (page.site==a or page.site==b))) then return end
    local stamp,displayed,parent,long=description(p)
    local bucket=stamp and index[key(stamp,builders,civ,a,b)]
    if not bucket then return end
    local find=tools.find
    local team=find(w.entities.all,builders)
    local host=find(w.entities.all,civ)
    local who=team and team.type==1 and G.entity_name(team.name)
    local sponsor=host and host.type==0 and G.entity_name(host.name)
    if not who or not sponsor then return end
    if long then
        if who~=p[2].raw or sponsor~=p[4].raw then return end
    elseif who~=p[2].new or G.inflect(G.lower(sponsor),2)~=G.lower(p[4].new) then return end
    local first,from=endpoint(w,p[6],tools)
    local last,to=endpoint(w,p[8],tools,true)
    if not first or not last or not from or not to then return end
    local fact,action
    local events,objects={},{}
    for _,candidate in ipairs(bucket) do
        local verb=phrase(candidate,bucket,displayed,parent,w,find,builders,civ,a,b)
        if verb==false then return end
        if verb then
            if fact and (fact.master~=candidate.master or action~=verb or fact.seconds~=candidate.seconds
                or events[#events]>=candidate.event or objects[candidate.object]) then return end
            events[#events+1]=candidate.event
            objects[candidate.object]=true
            fact,action=candidate,verb
        end
    end
    if not fact then return end
    local text={fact.date..' община','«'..who..'»','из цивилизации','«'..sponsor..'»',
        action..' от '..from,first,'до '..to,last..'.'}
    -- Some roads contain two distinct bridges with identical labels.
    -- Chronicle will commit these together only if the page includes
    -- exactly as many copies as the matching set in the history vector.
    if #events>1 then
        local ids=table.concat(events,'/')
        page.road_sets=page.road_sets or {}
        page.road_sets[ids]=page.road_sets[ids] or {kind='road',copies=#events}
        fact=page.road_sets[ids]
    end
    return fact,text
end
function R.match(...)
    local ok,fact,text=pcall(resolve,...)
    if ok then return fact,text end
end
end
