-- Work-order search is based on a UI-only list of job templates.
-- Leave job_type, item ids, reaction tokens and all queue entries intact.
return function(G)
local orders={}
local by_filter={}
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local catalog={}
local function key(t)
    return table.concat({t.job_type,t.reaction_name,t.item_type,t.item_subtype,t.mat_type,t.mat_index},'/')
end
local f=assert(io.open('df-ru/adaptation/orders.tsv','rb'))
for l in f:lines() do
    local k,v=l:gsub('\r$',''):match('^([^\t]+)\t([^\t]+)$')
    if k then
        orders[k]=v
        local s=fold(k)
        if by_filter[s]~=nil and by_filter[s]~=v then by_filter[s]=false
        else by_filter[s]=v end
    end
end
f:close()
local function translated(src,token)
    if orders[src] then return orders[src] end
    if token:find('^MAKE_ENT%d+ IN') and G.music_job then return G.music_job(src) end
end
G.report_order=function(src)
    return orders[src] or orders[G.cap(src)] or orders[G.uncap(src)]
end
G.shop_order=function(src) return by_filter[src] or by_filter[fold(src)] end
local offset=0
local count=0
local function row(t)
    if not t then return end
    local src=t.name
    local dest=translated(src,t.reaction_name)
    if not dest or dest==src then return end
    local k=key(t)
    local record=catalog[k]
    if not record then
        record={sources={},raw=src,dst=dest}
        catalog[k]=record
    end
    record.sources[src]=dest
    t.name=dest
    t.compare_str=G.lower(dest):gsub('ё','е')
end
local function order_text(t,str)
    local code=t and t.reaction_name or ''
    if code:find('^MAKE_ENT%d+ IN') and G.music_job then
        local known=catalog[key(t)]
        if known and str:find('^[^ ]+ ') then
            local label=known.raw:match('^[^ ]+ ([^ ]+)')
            if label and str:find(label,1,true) then return known.dst end
        end
        local pre,part,name=str:match('^(Изготовить:) (.-) ([^ ]+)$')
        if pre then
            local text=G.music_job('make '..name..' '..part)
            if text then return text end
        end
        return G.music_job(str:gsub('Изготовить: ','Make '):gsub('^Ковать ','Forge '))
    end
    if orders[str] then return orders[str] end
    if t and str:sub(-3)=='...' then
        local k=key(t)
        local record=catalog[k]
        if record then
            local prefix=str:sub(1,-4)
            local result
            for orig,dest in pairs(record.sources) do
                if orig:sub(1,#prefix)==prefix or dest:sub(1,#prefix)==prefix then
                    if result then return end
                    result=dest
                end
            end
            return result
        end
    end
end
local function menu(p)
    local n=#p.jminfo_master
    if not p.open or n==0 then offset=0 count=0 return end
    if count~=n then count=n offset=0 end
    local i=p.selected_building_index
    if i>=0 and i<#p.building then
        local jobs=p.building[i].jminfo
        local pos=math.max(p.scroll_position_job-2,0)
        for j=pos,math.min(pos+33,#jobs-1) do row(jobs[j]) end
    end
    if offset==n and p.jminfo_master[0] then
        local first=p.jminfo_master[0]
        local target=translated(first.name,first.reaction_name)
        if target and target~=first.name then offset=0 end
    end
    local stop=math.min(offset+225,n)
    for j=offset,stop-1 do row(p.jminfo_master[j]) end
    offset=stop
end
return {order_show=menu,order_title=translated,order_text=order_text,order_clear=function() offset=0 count=0 end,
    catalog_clear=function() catalog={} end}
end

