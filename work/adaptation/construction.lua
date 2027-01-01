-- A founding can be shown under a site, two organisations and an era.
-- Structure links carry (site ID, local building ID). Several buildings
-- may share both the foundation date and the pair of builders.
return function(G)
local B={}
G.construction=B
local titles={
    founded='{1} of {2} founded {3}.',
    fort='{1} of {2} constructed the site of {3}.',
    constructed='{1} of {2} constructed {3} in {4}.',
    independent='{1} constructed {2} in {3}.',
}
local label={[0]='цивилизация',[1]='община',[5]='религиозная община',[9]='торговая компания',[10]='гильдия'}
local verbs={['возводит']=true,['возводят']=true}
local buildings={
    MEAD_HALL='a mead hall',KEEP='a keep',TEMPLE='a temple',DARK_TOWER='a dark tower',
    MARKET='a market',TOMB='a tomb',DUNGEON='a dungeon',UNDERWORLD_SPIRE='an underworld spire',
    INN_TAVERN='a tavern',LIBRARY='a library',COUNTING_HOUSE='a counting house',
    GUILDHALL='a guildhall',TOWER='a tower',HOSPITAL='a hospital',
}
-- Each entry pairs the start and end of a link. The building is local
-- to a site, and the same figure can hold several posts in one year.
local links={
    OCCUPATION={'started working at','stopped working at'},
    SEAT_OF_POWER={'ruled from','stopped ruling from'},
    HOME_SITE_ABSTRACT_BUILDING={'took up residence in','moved out of'},
}
local positions={
    ['начинает работать в месте под названием']=links.OCCUPATION[1],
    ['оставляет работу в заведении']=links.OCCUPATION[2],
    ['правит из']=links.SEAT_OF_POWER[1],
    ['перестаёт править из']=links.SEAT_OF_POWER[2],
    ['поселяется в']=links.HOME_SITE_ABSTRACT_BUILDING[1],
    ['съезжает из']=links.HOME_SITE_ABSTRACT_BUILDING[2],
}
local forms={}
for _,kind in pairs(positions) do forms[kind]=kind:match(' from$') and 4 or 3 end
forms['moved out of']=4
function B.has_structure(kind)
    return kind=='constructed' or kind=='independent' or forms[kind]
end
function B.assignment(e,kind,add)
    local link=df.histfig_site_link_type[e.type]
    local pair=links[link]
    if not pair or e.site<0 or e.structure<0 then return end
    local work=link=='OCCUPATION'
    if (work and e.civ~=-1) or (not work and e.civ<0) then return end
    local action=pair[kind=='ADD_HF_SITE_LINK' and 1 or 2]
    local fact=add(e,action,e.histfig,work and e.site or e.civ,e.site)
    if fact then fact.structure=e.structure end
end
function B.occupied(p,page)
    local n=#p
    if (n~=6 and n~=8) or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=7
       or p[5].link>=0 or p[5].new~='в' or p[6].kind~=1 then return end
    local action=positions[p[3].new]
    local u,s,b=p[2].id,p[6].id,p[4].structure
    if not action or not u or u<0 or not s or s<0 or p[4].id~=s or not b or b<0 then return end
    local work=action==links.OCCUPATION[1] or action==links.OCCUPATION[2]
    if work~=(n==6) then return end
    if n==8 and (p[7].link>=0 or p[7].new~='владение' or p[8].kind~=6 or not p[8].id or p[8].id<0) then return end
    local holder=work and s or p[8].id
    if u==page.id or page.site==s or (not work and page.entity==holder)
       or (page.building_site==s and page.structure==b) then return action,holder,s,b end
end
local function description(site,id,find)
    local building=site and find(site.buildings,id)
    if not building then return end
    -- In a kobold market DF may already have transliterated the first name.
    local title=G.building_name(building.name)
    local kind=df.abstract_building_type[building:getType()]
    local form=G.terms.structure[buildings[kind]]
    if title and form then return title,form end
end
B.description=description
local function assignment(e,p,w,find,proper,actor,report)
    local who,female=actor(w.history.figures,e.actor,1,p[2].new)
    if not who then return end
    local site=find(w.world_data.sites,e.place)
    local name,where=proper(site),G.location(site,false)
    local title,form=description(site,e.structure,find)
    local verb=report(female,e.kind)
    if not title or not name or not where or not verb then return end
    local text={e.date,who,verb..' '..form[forms[e.kind]],'«'..title..'»',where,name..'.'}
    if #p==8 then
        local group,holder=G.communities.caption(w,find,e.target,3)
        if not group then return end
        text[7]=G.terms.clause['The building belonged to']..' '..group
        text[8]=holder..'.'
    end
    return text
end
function B.record(e,kind,add,find)
    if kind=='RECLAIM_SITE' then
        if e.site_civ~=e.civ then add(e,'reclaim',e.site_civ,e.civ,e.site) end
        return
    end
    if e.builder_hf~=-1 or e.site_civ==e.civ or e.site<0 then return end
    if kind=='CREATED_SITE' then
        local site=find(df.global.world.world_data.sites,e.site)
        if site then add(e,site.type==8 and 'fort' or 'founded',e.site_civ,e.civ,e.site) end
    elseif e.structure>=0 then
        local actor,other=e.site_civ,e.civ
        if actor<0 then actor=other end
        if other<0 then other=actor end
        local action=actor==other and 'independent' or 'constructed'
        local fact=add(e,action,actor,other,e.site)
        if fact then fact.structure=e.structure end
    end
end
function B.match(p,page)
    local n=#p
    if n==7 and p[7].link<0 and p[7].new=='' then n=6 end
    if (n~=6 and n~=8) or p[1].link>=0 or p[2].kind~=6 or p[3].link>=0
       or p[5].link>=0 or p[n].kind~=1 then return end
    local actor,site=p[2].id,p[n].id
    local single=n==6 and p[4].kind==7
    local other=single and actor or p[4].id
    if not actor or not other or not site then return end
    -- In a long history the generic caption introduces the first link
    -- with "община". The event index is keyed by the date alone.
    local stamp
    if not single then
        if p[4].kind~=6 then return end
        if p[3].new=='из сообщества' or p[3].new=='из цивилизации' then
            stamp=G.trim(p[1].new):match('^(.+) община$')
            if not stamp then return end
        elseif p[3].new~='из' then return end
    end
    if n==6 and not single then
        if page.site~=site and page.entity~=actor and page.entity~=other and page.mode~=9 then return end
        local verb=G.trim(p[5].new)
        if verb=='снаряжает поход, чтобы вернуть' or verb=='снаряжают поход, чтобы вернуть'
            or stamp and verb=='снаряжает поход, чтобы вернуть поселение' then
            return 'reclaim',other,site,nil,stamp
        end
        if p[5].new=='основывает поселение' or p[5].new=='основывают поселение' then return 'founded',other,site,nil,stamp end
        if verbs[p[5].new] or stamp and p[5].new=='возводит поселение' then return 'fort',other,site,nil,stamp end
        return
    end
    local ref=p[n-2]
    if ref.kind~=7 or ref.id~=site or not ref.structure or ref.structure<0 or p[n-1].link>=0 then return end
    local long=p[n-3].raw=='constructed' and p[n-1].raw=='in'
    if not long and (not verbs[p[n-3].new] or p[n-1].new~='в') then return end
    if page.site~=site and page.entity~=actor and page.entity~=other
       and (page.building_site~=site or page.structure~=ref.structure) then return end
    return single and 'independent' or 'constructed',other,site,ref.structure,stamp
end
function B.known(k) return k=='reclaim' or titles[k] or forms[k] end
function B.compose(e,p,w,find,proper,actor,report)
    if forms[e.kind] then return assignment(e,p,w,find,proper,actor,report) end
    local council=find(w.entities.all,e.actor)
    local site=find(w.world_data.sites,e.place)
    local name=proper(site)
    if not council or not name then return end
    local a,what=G.entity_name(council.name),label[council.type]
    if not a or not what then return end
    if e.kind=='reclaim' then
        -- The record dates the expedition, not a successful reconquest.
        local kind,sponsor=G.communities.caption(w,find,e.target,2)
        local into=G.location(site,true)
        if council.type~=1 or kind~='цивилизации' or not into then return end
        local text={e.date..' община','«'..a..'»','из '..kind,sponsor,
            'снарядила поход, чтобы вернуть '..into:gsub('^[^ ]+ ',''),name..'.'}
        if #p==7 then text[7]='' end
        return text
    end
    local phrase=G.terms.construction[titles[e.kind]]
    if not phrase then return end
    local text={e.date..' '..what,'«'..a..'»'}
    if e.kind=='independent' then
        text[3]=phrase:match('^{1} (.+) {2} в {3}%.$')
        if not text[3] then return end
    else
        local civ=find(w.entities.all,e.target)
        if not civ or civ.type~=0 or (council.type~=1 and council.type~=5) then return end
        local b=G.entity_name(civ.name)
        local of,verb,last=phrase:match('^Община {1} (.+) {2} (.+) {3}(.*)%.$')
        if not b or not of or last~=(e.structure and ' в {4}' or '') then return end
        text[3],text[4],text[5]=of,'«'..b..'»',verb
    end
    if e.structure then
        local where=G.location(site,false)
        local title,form=description(site,e.structure,find)
        if not title or not where then return end
        local n=#text
        text[n]=text[n]..' '..form[2]
        text[n+1],text[n+2],text[n+3]='«'..title..'»',where,name..'.'
    else
        local destination=G.location(site,true)
        if not destination or (e.kind=='fort')~=(site.type==8) then return end
        text[5],text[6]=text[5]..' '..destination:gsub('^[^ ]+ ',''),name..'.'
        if #p==7 then text[7]='' end
    end
    return text
end
end
