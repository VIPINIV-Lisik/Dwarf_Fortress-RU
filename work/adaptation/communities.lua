-- A translated group name can already be in an oblique case. Recover the
-- exact title from its word slots, and decline the group type instead.
return function(G)
local C={}
G.communities=C
-- Accusative for joining, genitive for hostility and leadership,
-- dative for capture and prepositional for holding an office.
local groups={
    [0]={'цивилизацию','цивилизации','цивилизации','цивилизации'},
    [1]={'сообщество','сообщества','сообществу','сообществе'},
    [4]={'банду','банды','банде','банде'},
    [5]={'религиозную общину','религиозной общины','религиозной общине','религиозной общине'},
    [6]={'отряд наёмников','отряда наёмников','отряду наёмников','отряде наёмников'},
    [7]={'общину изгоев','общины изгоев','общине изгоев','общине изгоев'},
    [8]={'труппу','труппы','труппе','труппе'},
    [9]={'торговую компанию','торговой компании','торговой компании','торговой компании'},
    [10]={'гильдию','гильдии','гильдии','гильдии'},
}
function C.caption(world,find,id,index)
    local entity=find(world.entities.all,id)
    local group=entity and groups[entity.type]
    local name=group and G.entity_name(entity.name)
    if name and group[index] then return group[index],'«'..name..'»' end
end
local actions={
    MEMBER={'вступает в','became a member of',1},
    ENEMY={'становится врагом','became an enemy of',2},
    PRISONER={'попадает в плен к','was imprisoned by',3},
    SLAVE={'попадает в рабство к','was enslaved by',3},
}
local verbs={}
for k,v in pairs(actions) do
    verbs[v[1]]=k
    verbs[v[2]]=k
end
function C.record(e,add,removed,find)
    local kind=df.histfig_entity_link_type[e.link_type]
    if kind=='POSITION' then G.offices.record(e,add,removed,find)
    elseif not removed and actions[kind] then add(e,kind,e.histfig,e.civ) end
end
function C.match(p,owner,entity)
    if #p~=4 or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=6 then return end
    if not p[2].id or not p[4].id or p[2].id<0 or p[4].id<0 then return end
    -- In a long history the fallback already supplies a generic noun
    -- after the verb. Use the original clause to identify the event, so
    -- the recorded organisation can supply its actual type and case.
    if owner==p[2].id or entity==p[4].id then return verbs[p[3].new] or verbs[p[3].raw] end
end
function C.known(kind) return actions[kind] end
function C.compose(e,p,world,find,participant,report)
    local cfg=actions[e.kind]
    local group,name=C.caption(world,find,e.target,cfg[3])
    if not name then return end
    local who,female=participant(world.history.figures,e.actor,1,p[2].new)
    if not who then return end
    local verb=report(female,cfg[2])
    if not verb then return end
    return {e.date,who,verb..' '..group,name..'.'}
end

-- A settlement may change hands again. Its present owner cannot identify
-- either the defending government or its successor in an earlier entry.
local T={kinds={SITE_DISPUTE=true,WAR_SITE_TAKEN_OVER=true,WAR_PLUNDERED_SITE=true,WAR_DESTROYED_SITE=true}}
C.territory=T
local history
function T.clear() history={} end
local function key(...) return table.concat({...},'/') end
function T.record(e,kind,dates)
    local stamp,date=dates(e)
    if not stamp then return end
    local k
    if kind=='SITE_DISPUTE' then
        if e.entity_1<0 or e.entity_2<0 or e.site_1<0 or e.site_2<0
            or e.entity_1==e.entity_2 or e.site_1==e.site_2 then return end
        k=key(stamp,kind,e.entity_1,e.site_1,e.entity_2,e.site_2,e.dispute_type)
    else
        local successor=kind=='WAR_SITE_TAKEN_OVER' and e.new_site_civ or -1
        if e.attacker_civ<0 or e.site_civ<0 or e.defender_civ<0 or e.site<0
            or e.attacker_civ==e.site_civ or e.attacker_civ==e.defender_civ
            or kind=='WAR_SITE_TAKEN_OVER' and (successor<0 or successor==e.site_civ) then return end
        k=key(stamp,kind,e.attacker_civ,e.site_civ,e.defender_civ,e.site,successor)
    end
    if history[k]==nil then history[k]={kind='territory',date=date} else history[k]=false end
end
-- In one month the same two communities can argue about several rights.
-- Match both community/place pairs in order and the actual subject.
local issues={
    [0]={'territory','за территорию'}, {'water rights','о праве на воду'},
    {'grazing rights','о праве на выпас'}, {'fishing rights','о праве на рыбную ловлю'},
    {'rights of way','о праве прохода'}, {'livestock ownership','о владении скотом'},
}
local function dispute(p,w,t)
    if #p~=9 or p[4].kind~=1 or p[6].kind~=6 or p[8].kind~=1 or p[5].new~='и'
        or (p[3].new~='из' and p[3].new~='из поселения') or p[3].new~=p[7].new then return end
    local stamp=G.trim(p[1].new):gsub(' общины$','')
    local a,b,x,y=p[2].id,p[6].id,p[4].id,p[8].id
    local tail=G.trim(p[9].new)
    for code,issue in pairs(issues) do
        local reason=G.terms.dispute[issue[1]]
        if tail=='вступают в спор '..issue[2]..'.' or reason and tail=='вступают в спор из-за '..reason..'.' then
            local f=history[key(stamp,'SITE_DISPUTE',a,x,b,y,code)]
            if not f then return end
            local left,one=C.caption(w,t.find,a,1)
            local right,two=C.caption(w,t.find,b,1)
            local first,second=t.find(w.world_data.sites,x),t.find(w.world_data.sites,y)
            local site,other=t.proper(first),t.proper(second)
            local from,also=G.origin(first),G.origin(second)
            if left~='сообщество' or right~='сообщество' or not site or not other or not from or not also then return end
            return f,{f.date..' община',one,from,site,'и община',two,also,other,'вступили в спор '..issue[2]..'.'}
        end
    end
end
local outcomes={
    WAR_PLUNDERED_SITE={'разграбила','и грабит','и грабят','и разграбило поселение'},
    WAR_DESTROYED_SITE={'разрушила','и разрушает','и разрушают','и разрушило поселение'},
    WAR_SITE_TAKEN_OVER={'захватила','и захватывает','и захватывают','и захватило поселение'},
}
local function conquest(p,w,t)
    local i=p[6].kind==6 and 8 or 6
    if not p[i] or p[i].kind~=1 or p[4].kind~=6 or i==8 and p[5].new~='из' and p[5].new~='из сообщества' then return end
    local kind,verb
    for k,v in pairs(outcomes) do
        if p[i-1].new==v[2] or p[i-1].new==v[3] or p[i-1].new==v[4] then kind,verb=k,v[1] break end
    end
    if not kind then return end
    local successor=-1
    if kind=='WAR_SITE_TAKEN_OVER' then
        if #p~=i+2 or p[i+1].new~='Новое правительство получает имя' or p[i+2].kind~=6 then return end
        successor=p[i+2].id
    elseif #p~=i then return end
    local stamp=G.trim(p[1].new):gsub(' сообщество$','')
    local a,b,c,s=p[2].id,p[4].id,p[i-2].id,p[i].id
    local f=history[key(stamp,kind,a,b,c,s,successor)]
    if not f then return end
    local force,invader=C.caption(w,t.find,a,1)
    local target,defender=C.caption(w,t.find,b,1)
    local site=t.find(w.world_data.sites,s)
    local where,name=G.location(site,true),t.proper(site)
    if force~='цивилизацию' or not target or not where or not name then return end
    local out={f.date..' цивилизация',invader,'победила '..target,defender}
    if i==8 then
        local origin,title=C.caption(w,t.find,c,2)
        if b==c or origin~='цивилизации' then return end
        out[5],out[6]='из '..origin,title
    end
    out[i-1],out[i]='и '..verb..' '..where:gsub('^в ',''):gsub('^на ',''),name..'.'
    if successor>=0 then
        local government,title=C.caption(w,t.find,successor,1)
        if government~='сообщество' then return end
        out[i+1],out[i+2]='Новое правительство получило название',title..'.'
    end
    return f,out
end
function T.handles(p)
    if p[4].kind==1 then return #p==9 and p[6].kind==6 and p[8].kind==1
        and (p[3].new=='из' or p[3].new=='из поселения') end
    return #p>=6 and p[4].kind==6 and (p[3].new=='побеждает' or p[3].new=='побеждают'
        or p[3].new=='одержало победу над сообществом')
end
function T.match(p,page,w,t)
    local related=page.mode==9
    for i,link in ipairs(p) do
        if i%2==1 then
            if link.link>=0 then return end
        else
            local label=G.trim(link.new)
            if (link.kind~=1 and link.kind~=6) or not link.id or link.id<0
                or label=='' or label:find('[a-zA-Z0-9]') or label:find('%. ') then return end
            if link.kind==1 and link.id==page.site or link.kind==6 and link.id==page.entity then related=true end
        end
    end
    if not related then return end
    local ok,fact,text=pcall(p[4].kind==1 and dispute or conquest,p,w,t)
    if ok then return fact,text end
end
end
