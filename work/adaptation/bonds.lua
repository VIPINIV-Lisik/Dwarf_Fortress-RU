-- Historical friendships and courtship are kept separately from ordinary
-- events. Both biographies use the original order of the links in this list.
return function(G)
local B={}
G.bonds=B
local descriptions={
    childhood_friend={'ещё детьми становятся друзьями.','became childhood friends.'},
    lover={'заводят роман.','became lovers.','влюбляются друг в друга.'},
    former_lover={'расстаются.','broke up.'},
    war_buddy={'скрепляют дружбу в пылу сражения.','cemented a bond of friendship amidst the horror of combat.'},
    athlete_buddy={'становятся друзьями благодаря общей любви к спорту.','become friends over a shared love of athletics.'},
    business_rival={'становятся соперниками в делах.','developed a business rivalry.'},
}
local actions,printed={},{}
for kind,pair in pairs(descriptions) do
    local text=G.terms.bond['{1} and {2} '..pair[2]]
    if text then
        local joint,tail=text:match('^{1} (.+) {2} (.+)$')
        if joint and tail then
            actions[pair[1]]=kind
            -- Earlier records can supply the old literal after the two linked names.
            if pair[3] then actions[pair[3]]=kind end
            printed[kind]={joint,tail}
        end
    end
end
local cursor
function B.clear()
    cursor=0
end
-- Read only used elements. The last vector entry can contain hundreds of
-- uninitialised slots. Neither saved references nor UI indices are retained.
function B.scan(history,add)
    local blocks,types=history.relationship_events,df.vague_relationship_type
    if not blocks or not types then return true end
    local limit=math.min(cursor+2,#blocks)
    local stamp={seconds=-1}
    for i=cursor,limit-1 do
        local b=blocks[i]
        if b.next_element<0 or b.next_element>1024 then error('invalid relationship event count') end
        for j=0,b.next_element-1 do
            local kind=types[b.relationship[j]]
            if printed[kind] or kind=='jealous_obsession' then
                local u,v=b.source_hf[j],b.target_hf[j]
                if u~=v then
                    stamp.year=b.year[j]
                    add(stamp,kind,u,v)
                end
            end
        end
    end
    cursor=limit
    return cursor==#blocks
end
function B.match(p,owner)
    if (#p~=4 and #p~=5) or p[1].link>=0 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=0 then return end
    if owner~=p[2].id and owner~=p[4].id then return end
    if #p==5 and p[3].new=='и' and p[5].link<0 then return actions[p[5].new] end
    if #p==4 and p[3].new=='влюбляется в' then return 'jealous_obsession' end
end
function B.known(kind)
    return printed[kind] or kind=='jealous_obsession'
end
function B.compose(e,p,figures,participant,report)
    local mutual=printed[e.kind]
    local first,female=participant(figures,e.actor,1,p[2].new,mutual~=nil)
    local last=participant(figures,e.target,mutual and 1 or 4,p[4].new,mutual~=nil)
    if not first or not last then return end
    if mutual then
        local tail=mutual[2]
        if e.kind=='lover' and p[5].new==descriptions.lover[1] then tail='завели роман.' end
        return {e.date,first,mutual[1],last,tail}
    end
    local verb=report(female,'became infatuated with')
    if not verb then return end
    if last:find('^[ВФвф][бвгджзйклмнпрстфхцчшщ]') then verb=verb:gsub(' в$',' во') end
    return {e.date,first,verb,last..'.'}
end
end
