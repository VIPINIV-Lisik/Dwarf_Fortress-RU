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

local function region_label(w,id)
    local regions=w.world_data.regions
    local region=regions and id>=0 and id<#regions and regions[id]
    local name=region and region.index==id and G.region_name(region.name)
    if name then return '«'..name..'»' end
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
        local name=region_label(w,place.id)
        if name then tail=' в краю' dest=name..stop end
    end
    -- Keep this row's title, never substitute another battle that happened
    -- to have the same date and location. The optional company link stays put.
    p[1].new,p[2].new,p[3].new,place.new=t.date,who,action..' '..title..tail,dest
    return true
end

-- A battle's participants do not identify its commanders. The separate
-- WAR_ATTACKED_SITE record also distinguishes a local government from
-- its defending civilisation. Hired companies have their own link layouts.
local function attack(field,attacker,group,defender,offence,defence)
    return table.concat({field and 'field' or 'attack',attacker,group,defender,offence,defence},'/')
end
function B.record_attack(e,add,field)
    -- A field battle has a region and only two forces. A region and a
    -- settlement can have the same number in their respective lists.
    if field and e.layer~=-1 then return end
    local group=field and e.defender_civ or e.site_civ
    local place=field and e.region or e.site
    local a,b=e.attacker_merc_enid,e.defender_merc_enid
    if not a or not b or a< -1 or b< -1 or a>=0 and a==b
        or e.attacker_civ<0 or group<0 or e.defender_civ<0 or place<0
        or e.attacker_civ==group or e.attacker_civ==e.defender_civ
        or e.attacker_general_hf<0 or e.defender_general_hf< -1
        or e.attacker_general_hf==e.defender_general_hf then return end
    local k=attack(field,e.attacker_civ,group,e.defender_general_hf,a,b)
    local fact=add(e,k,e.attacker_general_hf,e.defender_civ,place)
    if fact then fact.attack,fact.field=true,field end
end
local function caption(p,kind,mark)
    if not p or p.kind~=kind or not p.id or p.id<0 then return end
    return G.trim(p.new):match('^[А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —«»%-]+([,.]?)$')==mark
end
-- Company IDs alone do not say who hired them. In older pages the
-- attacker's scouts precede the hiring clause and the defender's follow it.
local function companies(p,i)
    local a,b=-1,-1
    if not p[i] then return a,b end
    local scouts=p[#p].link<0 and G.trim(p[#p].new)==G.terms.clause['as scouts.']
    local last=scouts and #p-1 or #p
    if p[i].kind==6 then
        if not caption(p[i],6,'') or not p[i+1] or p[i+1].link>=0 then return end
        local tail=G.trim(p[i+1].new)
        if #p==i+1 and (tail=='нападающие наняли для разведки.' or tail=='наняли нападающие.') then
            return p[i].id,-1
        end
        if last==i+2 and caption(p[last],6,scouts and '' or '.') and
            (tail=='— отряд, который нападающие нанимают для разведки. Защитники нанимают'
             or tail=='нападающие наняли для разведки. Защитники наняли отряд'
             or tail=='наняли нападающие. Защитники наняли отряд') then return p[i].id,p[last].id end
        return
    end
    if p[i].link<0 and (p[i].new=='Нападавшие нанимают' or p[i].new=='Нападающие нанимают') then
        if not caption(p[i+1],6,'.') then return end
        a,i=p[i+1].id,i+2
    end
    if not p[i] then return a,b end
    if last==i+1 and p[i].link<0 and (p[i].new=='Защитники нанимают' or p[i].new=='Защитники наняли отряд')
        and caption(p[last],6,scouts and '' or '.') then return a,p[last].id end
end
-- The native formatter puts the verb before the first commander. The
-- English link layout has that same commander immediately after the place.
local function commanders(p,pos,legacy)
    local a,b,last=pos+2,nil,pos+2
    if legacy then
        a=pos+1
        if p[last].link>=0 then return end
        local action=G.trim(p[last].new)
        if action=='командует нападающими, а защитниками командует' then b=last+1
        elseif action~='командует нападающими.' then return end
    else
        if p[pos+1].link>=0 or p[pos+1].new~='Нападение возглавляет' then return end
        if p[last+1] and p[last+1].link<0 and p[last+1].new=='оборону —' then b=last+2 end
    end
    if not caption(p[a],0,legacy and '' or b and ',' or '.') or b and not caption(p[b],0,'.') then return end
    return a,b,b or last
end
function B.match_attack(p,page)
    local n=#p
    if n<8 or n>17 or p[1].link>=0 or p[3].link>=0 then return end
    local stamp=p[3].new=='напало на сообщество' and G.trim(p[1].new):match('^(.+) сообщество$')
    if not stamp and p[3].new~='нападает на' and p[3].new~='нападают на' then return end
    if not caption(p[2],6,'') or not caption(p[4],6,'') then return end
    local pos=p[5].new==(stamp and 'из сообщества' or 'из') and 8 or 6
    if pos==8 and (n<10 or p[5].link>=0 or not caption(p[6],6,'') or p[4].id==p[6].id) then return end
    local field=pos==6 and p[pos].kind==4
    local where=stamp and (field and 'в краю' or 'в поселении') or 'в'
    if p[pos-1].link>=0 or p[pos-1].new~=where or not caption(p[pos],field and 4 or 1,'.') then return end
    local first,second,last=commanders(p,pos,stamp)
    if not first then return end
    local a,b=companies(p,last+1)
    if not a or not b then return end
    local civ,local_group,other=p[2].id,p[4].id,p[pos-2].id
    local leader,defence=p[first].id,second and p[second].id or -1
    local here=field and page.region==p[pos].id or not field and page.site==p[pos].id
    if not here and page.id~=leader and (defence<0 or page.id~=defence)
        and page.entity~=civ and page.entity~=local_group and page.entity~=other
        and (a<0 or page.entity~=a) and (b<0 or page.entity~=b) and page.mode~=9 then return end
    p.commands={place=pos,first=first,second=second}
    return attack(field,civ,local_group,defence,a,b),other,p[pos].id,leader,stamp
end
local function ending(female)
    return female=='neuter' and 'о' or female and 'а' or ''
end
-- An individual attack and the subsequent destruction of a settlement
-- are separate records. Only the latter names a parent civilisation.
local function raid(parent)
    return parent and 'routed/'..parent or 'attacked site'
end
function B.record_raid(e,kind,add)
    local parent
    if kind=='HF_DESTROYED_SITE' then
        if e.defender_civ< -1 or e.defender_civ==e.site_civ then return end
        parent=e.defender_civ
    elseif e.defender_civ~=e.site_civ then return end
    local f=add(e,raid(parent),e.attacker_hf,e.site_civ,e.site)
    if f then f.raid,f.parent=true,parent end
end
function B.match_raid(p,page,w,find)
    local n=#p
    if (n~=6 and n~=8) or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=6
        or p[5].link>=0 or p[n].kind~=1 then return end
    local verb,origin,parent=p[3].new,p[5].new
    if verb=='разбивает' or verb=='разбивает силы общины' then
        if n==8 and p[6].kind==6 and p[7].link<0 and (origin=='из' or origin=='из цивилизации')
            and (p[7].new=='и разрушает' or p[7].new=='и разрушает поселение') then
            parent=p[6].id
            if not parent or parent<0 then return end
        elseif n==6 and (origin=='из неизвестной цивилизации и разрушает'
            or origin=='из неизвестной цивилизации и разрушает поселение') then parent=-1
        else return end
    elseif n~=6 then return
    elseif verb=='нападает на сообщество' then
        -- A previously rendered link can already identify a town or a
        -- dark fortress. Require its exact site form before replacing it.
        if origin~='в поселении' and p[5].raw~='at'
            and origin~=G.location(find(w.world_data.sites,p[n].id),false) then return end
    elseif verb~='нападает на' or origin~='в' then return end
    -- Older links can contain unused word slots. Ignore those spaces but
    -- never replace a second sentence attached to a link.
    for i=2,n,2 do
        local label=G.trim(p[i].new)
        if label=='' or label:find('[a-zA-Z0-9]') or label:find('%. ') then return end
    end
    local who,group,site=p[2].id,p[4].id,p[n].id
    if not who or who<0 or not group or group<0 or not site or site<0 then return end
    if page.site==site or page.id==who or page.entity==group or page.mode==9
        or parent and parent>=0 and page.entity==parent then
        return raid(parent),group,site,G.trim(p[1].new)
    end
end
function B.compose_raid(e,p,w,find,proper,actor)
    local target,label=G.communities.caption(w,find,e.target,1)
    local shown=G.trim(p[2].new)
    local who,gender
    if shown:find(' %([^()]+%)$') then
        who,gender=G.participant_name(w,find,actor,{id=e.actor,new=shown},1)
    else who,gender=actor(w.history.figures,e.actor,1,shown) end
    local site=find(w.world_data.sites,e.place)
    local where,name=G.location(site,e.parent~=nil),proper(site)
    if not label or not who or not where or not name then return end
    local suffix=ending(gender)
    if not e.parent then return {e.date,who,'напал'..suffix..' на '..target,label,where,name..'.'} end
    local out={e.date,who,'разбил'..suffix..' '..target,label}
    if e.parent>=0 then
        local origin,title=G.communities.caption(w,find,e.parent,2)
        if origin~='цивилизации' then return end
        out[5],out[6]='из '..origin,title
    end
    local lead=e.parent<0 and 'из неизвестной цивилизации и ' or 'и '
    out[#p-1],out[#p]=lead..'разрушил'..suffix..' '..where:gsub('^[^ ]+ ',''),name..'.'
    return out
end
local function hires(out,p,w,find)
    local first=#out+1
    if not p[first] then return out end
    local function unit(i)
        local company,label=G.communities.caption(w,find,p[i].id,1)
        if company=='отряд наёмников' then return label end
    end
    if p[first].kind==6 then
        local label=unit(first)
        if not label then return end
        out[first]='Отряд наёмников '..label
        out[first+1]=p[first+1].new:find('для разведки',1,true) and 'нападавшие наняли для разведки.'
            or 'наняли нападавшие.'
        if not p[first+2] then return out end
        label=unit(first+2)
        if not label then return end
        out[first+1]=out[first+1]..' Защитники наняли отряд наёмников'
        if first+3==#p then out[first+2],out[first+3]=label,G.terms.clause['as scouts.']
        else out[first+2]=label..'.' end
        return out
    end
    for i=first+1,#p,2 do
        local label=unit(i)
        if not label then return end
        local side=p[i-1].new:find('^Защитники ') and 'Защитники' or 'Нападавшие'
        out[i-1]=side..' наняли отряд наёмников'
        if i==#p-1 then out[i],out[i+1]=label,G.terms.clause['as scouts.']
        else out[i]=label..'.' end
    end
    return out
end
function B.compose_attack(e,p,w,find,proper,actor)
    local order=p.commands
    if not order then return end
    local kind,invader=G.communities.caption(w,find,p[2].id,1)
    local target,group=G.communities.caption(w,find,p[4].id,1)
    local where,name
    if e.field then
        where,name='в краю',region_label(w,e.place)
    else
        local site=find(w.world_data.sites,e.place)
        where,name=G.location(site,false),proper(site)
    end
    if kind~='цивилизацию' or not group or not where or not name then return end
    local out={e.date..' цивилизация',invader,'напала на '..target,group}
    local pos=order.place
    if pos==8 then
        local origin,title=G.communities.caption(w,find,e.target,2)
        if origin~='цивилизации' then return end
        out[5],out[6]='из '..origin,title
    end
    out[pos-1],out[pos]=where,name..'.'
    local figures=w.history.figures
    local shown=p[order.first].new
    local who,female=actor(figures,e.actor,1,shown)
    if not who then return end
    if order.first==pos+1 then
        -- Old pages capitalise the role after the full stop ("Эльф Феке
        -- Эйеавафи"). Recover it only if the given name matches the leader.
        if shown:find('^[А-ЯЁ]') and who:find('^[А-ЯЁ]') then
            who=G.linked_name(who,G.trim(shown),female,1) or who
        end
        out[pos+1],out[pos+2]=G.cap(who),'возглавил'..ending(female)..' нападение.'
    else
        out[pos+1],out[pos+2]='Нападение возглавил'..ending(female),who..'.'
    end
    if order.second then
        local ref=p[order.second]
        local defender,woman=actor(figures,ref.id,1,ref.new)
        if not defender then return end
        local verb='Защитниками командовал'..ending(woman)
        if order.second==pos+3 then out[pos+2]=out[pos+2]..' '..verb
        else out[pos+3]=verb end
        out[order.second]=defender..'.'
    end
    return hires(out,p,w,find)
end
end
