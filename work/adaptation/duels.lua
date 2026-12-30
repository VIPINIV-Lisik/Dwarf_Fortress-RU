-- Paired encounters in Legends. The game stores the original combatants
-- in two vectors. A retreat or an escape describes the second one first.
return function(G)
local D={}
G.duels=D
local definitions={
    [0]={'сражается с',5,'fought with {1}. Despite %s defeat, the latter escaped unscathed.'},
    [1]={'нападает на',4,'attacked {1}.'},
    [2]={'застаёт',4,'surprised {1}.','врасплох.'},
    [3]={'нападает из засады на',4,'ambushed {1}.'},
    [4]={'случайно встречает',4,'happened upon {1}.'},
    [5]={'загоняет',4,'cornered {1}.','в угол.'},
    [6]={'вступает в стычку с',5,'confronted {1}.'},
    [7]={'спасается от натиска',2,"managed to escape from {1}'s onslaught."},
    [8]={'отступает, хотя противник,',1,"was forced to retreat from {1} despite the latter's wounds (%s).",'ранен.'},
    [10]={'вступает в схватку с',5,'fought with and subdued {1}.','и одерживает верх.'},
}
local verbs,actions={},{}
local retreat='приходится отступить перед'
local injuries='несмотря на раны противника.'
for i,row in pairs(definitions) do
    local kind='duel'..i
    verbs[row[1]]=kind
    row.kind,row.id=kind,i
    actions[kind]=row
end
function D.record(e,add)
    local row=definitions[e.subtype]
    if not row or #e.group1~=1 or #e.group2~=1 then return end
    local u,v=e.group1[0],e.group2[0]
    if u==v then return end
    if row.id==7 or row.id==8 then u,v=v,u end
    local fact=add(e,row.kind,u,v)
    if fact then fact.battle_site=e.site end
end
function D.match(p,owner,site)
    if (#p~=4 and #p~=5) or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=0 then return end
    if not site and owner~=p[2].id and owner~=p[4].id then return end
    if p[3].new==retreat then
        if #p==5 and p[5].link<0 and p[5].new==injuries then return definitions[8].kind end
        return
    end
    local kind=verbs[p[3].new]
    local row=actions[kind]
    if not row then return end
    if #p==4 then
        if row.id~=0 and not row[4] then return kind end
    elseif p[5].link<0 then
        local tail=p[5].new
        if row.id==0 then
            if tail=='Она терпит поражение, но уходит невредимой.' or tail=='Он терпит поражение, но уходит невредимым.'
               or tail=='Побеждённый, однако, уходит невредимым.' then return kind end
        elseif tail==row[4] then return kind end
    end
end
function D.known(kind) return actions[kind] end
function D.compose(e,p,figures,participant)
    local row=actions[e.kind]
    -- The newer retreat template already inflects any visible species
    -- in the dative and instrumental. Keep both linked names in those cases.
    if row.id==8 and p[3].new==retreat then
        local first=participant(figures,e.actor,3,p[2].new)
        local last=participant(figures,e.target,5,p[4].new)
        if not first or not last then return end
        return {e.date,first,'пришлось отступить перед',last..',',injuries}
    end
    local first,female=participant(figures,e.actor,1,p[2].new)
    local last,other=participant(figures,e.target,row[2],p[4].new)
    if not first or not last then return end
    local en=row[3]
    if row.id==0 then en=en:format(other and 'her' or 'his')
    elseif row.id==8 then en=en:format(other and 'female' or 'male') end
    local ru=G.terms.duel[(female and 'She ' or 'He ')..en]
    if not ru then return end
    local verb,stop,tail=ru:match(female and '^Она (.+) {1}([.]?) *(.*)$' or '^Он (.+) {1}([.]?) *(.*)$')
    if not verb or (#p==5)~=(tail~='') then return end
    if last:find('^[СЗШЖсзшж][бвгджзйклмнпрстфхцчшщ]') then verb=verb:gsub(' с$',' со') end
    return {e.date,first,verb,last..stop,tail~='' and tail or nil}
end
end
