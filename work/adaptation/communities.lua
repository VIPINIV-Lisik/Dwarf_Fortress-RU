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
for k,v in pairs(actions) do verbs[v[1]]=k end
function C.record(e,add,removed,find)
    local kind=df.histfig_entity_link_type[e.link_type]
    if kind=='POSITION' then G.offices.record(e,add,removed,find)
    elseif not removed and actions[kind] then add(e,kind,e.histfig,e.civ) end
end
function C.match(p,owner,entity)
    if #p~=4 or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=6 then return end
    if not p[2].id or not p[4].id or p[2].id<0 or p[4].id<0 then return end
    if owner==p[2].id or entity==p[4].id then return verbs[p[3].new] end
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
end
