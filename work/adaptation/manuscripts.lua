-- Legends links to an artifact or a physical book, scroll or inscribed slab,
-- distinct from the work written on it. Active and passive layouts have different
-- link order. Leave each link in its original slot.
return function(G)
local M={}
G.manuscripts=M
local events
function M.clear() events={} end
local kinds={ARTIFACT_CREATED='create',ARTIFACT_POSSESSED='receive',
            ARTIFACT_STORED='store',ARTIFACT_LOST='lose',
            ARTIFACT_CLAIM_FORMED='claim',ARTIFACT_GIVEN='gift',
            ARTIFACT_FOUND='find',HF_ACT_ON_ARTIFACT='view',ARTIFACT_RECOVERED='recover',
            AGREEMENT_FORMED='plan'}
M.kinds=kinds
local function key(action,stamp,id)
    return action..'/'..stamp..'/'..id
end
-- More than one person may lay claim to the same item in one month.
-- Match the actor too, and leave genuinely ambiguous records alone.
local function mark(k,value)
    if events[k]~=nil then events[k]=false else events[k]=value end
end
local function offer_key(stamp,id,giver,recipient,group)
    return table.concat({'gift',stamp,id,giver,recipient,group},'/')
end
local function succession_key(stamp,id,recipient,site,kind,source)
    return table.concat({'succession',stamp,id,recipient,site,kind,source},'/')
end
local function plan_key(stamp,item,actor,source,agent)
    return table.concat({'plan',stamp,item,actor,source,agent},'/')
end
-- Agreement parties are referenced by their slot within this agreement.
-- Only scalar IDs are kept after the history index is built.
local function party(parties,slot)
    if slot<0 or slot>=#parties then return end
    local entry=parties[slot]
    if #entry.histfig_ids~=1 or #entry.entity_ids~=0 then return end
    if entry.histfig_ids[0]>=0 then return entry.histfig_ids[0] end
end
local function plan(e,stamp,date,find)
    local list=df.global.world.agreements
    local pact=list and list.all and find(list.all,e.agreement_id)
    if not pact or #pact.details~=1 then return end
    local detail=pact.details[0]
    if df.agreement_details_type[detail.type]~='PlotStealArtifact' or detail.year~=e.year
        or detail.year_tick~=e.seconds then return end
    local info=detail.data.PlotStealArtifact
    local parties=pact.parties
    if info.artifact_id<0 or #parties~=(info.intermediary_index==-1 and 2 or 3) then return end
    local actor=party(parties,info.actor_index)
    local source=party(parties,info.influencer_index)
    local agent=info.intermediary_index==-1 and -1 or party(parties,info.intermediary_index)
    if not actor or not source or not agent or actor==source or agent==actor or agent==source then return end
    local k=plan_key(stamp,info.artifact_id,actor,source,agent)
    if events[k]==nil then events[k]=date elseif events[k]~=date then events[k]=false end
end
function M.record(e,kind,dates,find)
    local stamp,date=dates(e)
    local action=kinds[kind]
    if not stamp or not action then return end
    if action=='plan' then return plan(e,stamp,date,find) end
    if action=='gift' then
        if e.artifact<0 or e.giver_hf<0 or e.giver_entity~=-1 or e.spec_flag.inherited
           or e.circumstance.type~=-1 or e.reason.type~=-1 then return end
        -- Repeated offers on different days of the same visible month have
        -- identical text. The key fixes every participant and both entities.
        local k=offer_key(stamp,e.artifact,e.giver_hf,e.receiver_hf,e.receiver_entity)
        if events[k]==nil then events[k]=date elseif events[k]~=date then events[k]=false end
        return
    end
    if action=='claim' then
        if e.artifact<0 or e.reason.type~=-1 then return end
        local context=e.circumstance.type
        if e.position_profile>=0 then
            if e.claim_type==0 and e.histfig==-1 and e.entity>=0 and context==-1 then
                mark(key('badge',stamp,e.artifact)..'/'..e.entity,{date=date,assignment=e.position_profile})
            end
            return
        end
        local k,id
        if e.histfig>=0 and e.entity==-1 then
            id=e.histfig
            if e.claim_type==1 and context==-1 then k='family'
            elseif e.claim_type==2 and context==251 then k='afar'
            elseif e.claim_type==2 and context==-1 then k='personal' end
        elseif e.histfig==-1 and e.entity>=0 and e.claim_type==2 and context==-1 then
            k,id='community',e.entity
        end
        if k then mark(key(k,stamp,e.artifact)..'/'..id,date) end
        return
    end
    if action=='receive' and e.reason and e.reason.type~=-1 then
        if e.artifact<0 or e.histfig<0 or e.site<0 or e.subregion_id>=0 or e.feature_layer_id>=0 then return end
        local reason,context=e.reason,e.circumstance
        local source,kind,family
        if reason.type==77 and context.type==-1 then
            source,kind=reason.data.artifact_is_symbol_of_entity_position,6
        elseif reason.type==70 and context.type==4 then
            source,kind=context.data.Death,0
            family=reason.data.artifact_is_heirloom_of_family_hfid
            if not family or family<0 then return end
        end
        if source and source>=0 then
            mark(succession_key(stamp,e.artifact,e.histfig,e.site,kind,source),{date=date,family=family})
        end
        return
    end
    if action=='receive' and e.circumstance and e.circumstance.type~=-1 then return end
    local actor,artifact,b,region,home=-1,-1,-1,-1,false
    if action=='create' then
        actor,artifact=e.creator_hfid,e.artifact_id
    else
        artifact=e.artifact
        if action~='lose' then actor=e.histfig end
        if action=='store' then b=e.building
        elseif action=='view' then
            if e.action~=0 then return end
            b=e.structure
        elseif action=='recover' then
            if e.layer>=0 then return end
            b,region=e.structure,e.region
        else
            if action=='find' and (e.site_property_id>=0 or e.layer_id>=0) then return end
            if action=='lose' then
                if (e.layer_id or -1)>=0 then return end
                home=(e.site_property_id or -1)>=0
            end
            region=e.subregion_id
        end
    end
    if artifact<0 then return end
    local k=key(action,stamp,artifact)
    events[k]={date=date,actor=actor,site=e.site,building=b,region=region,home=home,other=events[k]}
end
-- Use the same seven name slots and typography as the slab's own page.
function M.slab(rec)
    if not rec or not rec.item or rec.item:getType()~=df.item_type.SLAB then return end
    local name=G.generated_name(rec.name,true)
    if not name then return end
    local text=G.booktitle(name)
    if text~='' and not text:find('[a-zA-Z«»]') then return '«'..text..'»' end
end
local function object(w,id,shown,find)
    if not w.artifacts or not w.artifacts.all then return end
    local rec=find(w.artifacts.all,id)
    if not rec or not rec.item or (rec.name and (rec.name.nickname or '')~='') then return end
    local item=rec.item
    local t=item:getType()
    if t==df.item_type.SLAB then
        local name=M.slab(rec)
        if name then return name,'плита','плиту',true end
        return
    end
    local noun
    if t==df.item_type.BOOK then noun='кодекс'
    elseif t==df.item_type.TOOL then
        local def=dfhack.items.getSubtypeDef(t,item:getSubtype())
        if def and (def.name=='свиток' or def.name=='scroll') then noun='свиток' end
    end
    if not noun then return end
    local title=G.codex_title(id)
    if title and title~='' and not title:find('[a-zA-Z«»]') then
        return '«'..title..'»',noun,noun,false
    end
    if not title and shown:match('^Без названия%.?$') then return 'без названия',noun,noun,false end
end
local function title(w,ref,find)
    if not ref.id or ref.id<0 then return end
    if ref.kind==3 then
        local shown=ref.new
        if ref.raw=='Untitled' and shown=='«Без названия»' then shown='Без названия' end
        return object(w,ref.id,shown,find)
    end
    if ref.kind~=2 or not w.artifacts or not w.artifacts.all then return end
    local rec=find(w.artifacts.all,ref.id)
    if not rec or not rec.item or not rec.name or (rec.name.nickname or '')~='' then return end
    local name=G.generated_name(rec.name,true)
    if not name or name=='' or name:find('[a-zA-Z«»]') then return end
    return '«'..name..'»','артефакт','артефакт',false
end
M.title=title
local function past(stem,gender)
    return stem..(gender=='neuter' and 'о' or gender and 'а' or '')
end
local function claim(p,page,w,find,figure)
    local reverse=p[2].kind==2 or p[2].kind==3
    local ref,actor,verb=p[4],p[2],p[3].new
    if reverse then ref,actor=p[2],p[4] end
    local k
    if reverse then
        if #p~=4 then return end
        if p[3].raw=='was claimed by' then
            if actor.kind==0 then k='personal' elseif actor.kind==6 then k='community' end
        elseif actor.kind==0 and p[3].raw=='was made a family heirloom by' then k='family' end
    elseif actor.kind==0 then
        if #p==4 and verb=='издалека заявляет свои права на' then k='afar'
        elseif #p==4 and verb=='присваивает' then k='personal'
        elseif #p==5 and verb=='делает' and p[5].link<0 and p[5].new=='семейной реликвией.' then k='family' end
    elseif #p==4 and actor.kind==6 and (verb=='присваивает' or verb=='присваивают') then
        k='community'
    end
    if not k then return end
    if page.artifact~=ref.id then
        if actor.kind==6 and page.entity~=actor.id or actor.kind==0 and page.id~=actor.id then return end
    end
    local date=events[key(k,p[1].new,ref.id)..'/'..actor.id]
    if not date then return end
    local name,_,acc=title(w,ref,find)
    if not name then return end
    local who,word
    if k=='community' then
        local group,label=G.communities.caption(w,find,actor.id,2)
        if not group then return end
        who='представители '..group..' '..label
        word='заявили права'
    else
        local gender
        who,gender=G.participant_name(w,find,figure,actor,1)
        if not who then return end
        if k=='family' then word=past('объявил',gender)
        else word=(k=='afar' and 'издалека ' or '')..past('заявил',gender)..' права' end
    end
    if reverse then
        p[1].new,ref.new=date..(k=='family' and ' ' or ' на ')..acc,name
        p[3].new,actor.new=word..(k=='family' and ' семейной реликвией' or ''),who..'.'
    else
        p[1].new,actor.new=date,who
        p[3].new,ref.new=word..(k=='family' and ' ' or ' на ')..acc,name..(k=='family' and '' or '.')
    end
    return true
end
-- A symbol belongs to an office, not to the current holder. The claim
-- references an assignment within one entity. Both ID lists are sparse.
local function only(list,id)
    if not list then return end
    local match
    for i=0,#list-1 do
        if list[i].id==id then
            if match then return end
            match=list[i]
        end
    end
    return match
end
local official={['глава']='главы',['главарь']='главаря',['вожак']='вожака'}
local function badge(p,page,w,find)
    local reverse=p[4].kind==6
    local ref,owner,where=p[4],p[2],''
    if reverse then
        if #p~=4 or not p[3].raw:find('^was made a symbol of .+ by$') then return end
        ref,owner=p[2],p[4]
    else
        if #p~=5 or owner.kind~=6 or p[5].link>=0 then return end
        local verb,tail=p[3].new,p[5].new
        if verb~='делает' and verb~='делают' and verb~='объявляет' and verb~='объявляют' then return end
        if not tail:match('^символом .+%.$') and not tail:match('^знаком .+%.$') then return end
        where=tail:match('»( в .+)%.$') or ''
    end
    if page.artifact~=ref.id and page.entity~=owner.id then return end
    local e=events[key('badge',p[1].new,ref.id)..'/'..owner.id]
    if not e then return end
    local org=find(w.entities.all,owner.id)
    local posts=org and org.positions
    local assignment=posts and only(posts.assignments,e.assignment)
    local position=assignment and only(posts.own,assignment.position_id)
    local raw=position and position.name[0]
    if not raw or raw=='' then return end
    local office=raw=='master' and 'глава' or G.legend_office(raw)
    if not office or office=='' or office:find('[a-zA-Z«»]') then return end
    if where~='' and position.code~='COUNT' and position.code~='BARON' and position.code~='DUKE' then return end
    local name,nom,acc,fem=title(w,ref,find)
    local group,label=G.communities.caption(w,find,owner.id,reverse and 4 or 2)
    if not name or not group then return end
    local gen=official[office] or G.inflect(office,2)
    local symbol='знаком должности «'..office..'»'
    if position.code~='HIGHEST_PRIEST' and gen and gen~=office then symbol='знаком власти '..gen end
    if reverse then
        p[1].new,ref.new=e.date..' '..nom,name
        p[3].new,owner.new=(fem and 'стала ' or 'стал ')..symbol..' в '..group,label..'.'
    else
        p[1].new,owner.new=e.date,'представители '..group..' '..label
        p[3].new,ref.new,p[5].new='объявили '..acc,name,symbol..where..'.'
    end
    return true
end
-- The native Russian clause can put the giver first. The fallback turns
-- the English sequence into item, recipient, optional community, giver.
-- Both forms describe an offer, without asserting that it was accepted.
local function offer(p,page,w,find,figure)
    local n=#p
    if n~=6 and n~=8 or p[5].link>=0 or n==8 and p[7].link>=0 then return end
    local ref,giver,recipient,group
    if p[2].kind==0 then
        if n~=8 or p[3].new~='преподносит' or p[5].new~='в дар' or p[7].new~='из' then return end
        ref,giver,recipient,group=p[4],p[2],p[6],p[8]
    elseif p[3].raw=='was offered to' and p[n-1].raw=='by' then
        ref,giver=p[2],p[n]
        if n==8 then
            if p[5].raw~='of' then return end
            recipient,group=p[4],p[6]
        elseif p[4].kind==6 then group=p[4]
        else recipient=p[4] end
    else return end
    if giver.kind~=0 or recipient and recipient.kind~=0 or group and group.kind~=6 then return end
    local person=recipient and recipient.id or -1
    local home=group and group.id or -1
    if not giver.id or page.artifact~=ref.id and page.id~=giver.id and page.id~=person and page.entity~=home then return end
    local date=events[offer_key(p[1].new,ref.id,giver.id,person,home)]
    if not date then return end
    local name,nom,acc=title(w,ref,find)
    local who,gender=G.participant_name(w,find,figure,giver,1)
    if not name or not who then return end
    local target,form,organization
    if recipient then
        target=G.participant_name(w,find,figure,recipient,3)
        if not target then return end
    end
    if group then
        form,organization=G.communities.caption(w,find,home,recipient and 2 or 3)
        if not form then return end
    end
    local verb=past('предложил',gender)
    if giver==p[2] then
        p[1].new,giver.new,p[3].new,ref.new=date,who,verb..' '..acc,name
        p[5].new,recipient.new,p[7].new,group.new='в дар',target,'из '..form,organization..'.'
    else
        p[1].new,ref.new,p[3].new=date..' '..nom,name,'в дар'
        if recipient then recipient.new=target end
        if group then
            p[n-3].new=(recipient and 'из ' or 'в дар ')..form
            group.new=organization
        end
        p[n-1].new,giver.new=verb,who..'.'
    end
    return true
end
local function ownership(p,page,w,find,figure)
    if p[1].link>=0 or p[3].link>=0 or not p[2].id or not p[4].id then return end
    if #p<=5 then return badge(p,page,w,find) or claim(p,page,w,find,figure) end
    return offer(p,page,w,find,figure)
end
local active={['создаёт']='create',['получает']='receive',['оставляет']='store',
    ['находит']='find',['осматривает артефакт']='view',['возвращает']='recover'}
local home_loss={['теряется в доме']=true,['теряется в доме в поселении']=true}
local passive={['теряется в']='lose',['теряется в местности']='lose',
    ['обретает нового владельца в поселении']='receive',
    ['появляется в местности']='create',['остаётся на хранении в здании']='store',
    ['остаётся на хранении в местности']='store',['хранится в здании']='store',['хранится в']='store',
    ['возвращает']='recover'}
local function layout(p,first,action)
    local n=#p
    if first then
        if action=='lose' and n==4 then return nil,4 end
        if action=='find' and n==6 and p[5].new=='Находку делает' then return 6,4 end
        if action=='receive' and n==6 and p[3].raw=='was acquired in' and p[5].raw=='by' then return 6,4 end
        if action=='recover' and p[3].raw=='was recovered by' then
            if n==6 and p[5].raw=='in' then return 4,6 end
            if n==8 and p[5].raw=='from' and p[7].raw=='in' then return 4,8,6 end
        end
        if action=='create' then
            if n==6 and p[5].new=='Создатель —' then return 6,4 end
            if n==4 and p[3].raw=='was created by' then return 4 end
        end
        if action=='store' then
            if (n==6 or n==8) and p[n-1].new=='На хранение передаёт' then
                if n==6 then return 6,4 end
                if p[5].new=='в поселении' then return 8,6,4 end
            elseif n==6 and (p[3].new=='хранится в здании' and p[5].new=='в'
                or p[3].new=='остаётся на хранении в здании' and p[5].new=='в поселении') then
                return nil,6,4
            elseif n==4 and (p[3].new=='хранится в' or p[3].new=='остаётся на хранении в местности') then
                return nil,4
            end
        end
    elseif action=='store' then
        if n==6 and p[5].new=='на хранение в' then return 2,6 end
        if n==8 and p[5].new=='на хранение в здании' and p[7].new=='в' then return 2,8,6 end
    elseif action=='view' then
        if n==8 and p[3].raw=='viewed' and p[5].raw=='in' and p[7].raw=='in' then return 2,8,6 end
    elseif action=='recover' then
        if n==8 and p[5].new=='из' and p[7].new=='в' then return 2,8,6 end
        if n==6 and p[3].raw=='in' and p[5].new=='возвращает' then return 2,4 end
    elseif n==4 and action=='create' then return 2
    elseif n==6 and p[5].new=='в' then return 2,6 end
end
local function location(e,ref,w,find,proper)
    if e.site>=0 and ref.kind==1 and e.site==ref.id then
        local site=find(w.world_data.sites,e.site)
        local where,name=G.location(site,false),proper(site)
        if where and name then return where,name,site end
    elseif e.site<0 and e.region>=0 and ref.kind==4 and e.region==ref.id then
        local regions=w.world_data.regions
        local r=regions and ref.id<#regions and regions[ref.id]
        local name=r and r.index==ref.id and G.region_name(r.name)
        if name then return 'в краю','«'..name..'»' end
    end
end
-- Multiple inspections or deposits may share the same month. Check every
-- visible participant and location, including the building's site-local ID.
local function matches(e,p,u,s,b)
    if u and (p[u].kind~=0 or p[u].id~=e.actor) or not u and e.actor>=0 then return false end
    if b and (p[b].kind~=7 or p[b].id~=e.site or p[b].structure~=e.building)
       or not b and e.building>=0 then return false end
    if not s then return e.site<0 and e.region<0 end
    return e.site>=0 and p[s].kind==1 and p[s].id==e.site or
        e.site<0 and e.region>=0 and p[s].kind==4 and p[s].id==e.region
end
local actions={create='created',receive='acquired',store='stored'}
local function movement(action,gender,first,report)
    if action=='find' then return gender=='neuter' and 'нашло' or gender and 'нашла' or 'нашёл' end
    if action=='view' then return past('осмотрел',gender) end
    if action=='recover' then return past('вернул',gender) end
    return report(gender,first and action=='store' and 'handed over' or actions[action])
end
-- A symbol of authority is linked to an entity. For an heirloom, the
-- previous owner is a link, but the family's name comes from a third ID.
local function succession(p,page,w,find,proper,figure)
    if #p~=8 then return end
    local first=p[2].kind==2 or p[2].kind==3
    local item,actor,site,source,context
    if first and p[3].raw=='was acquired in' and p[5].raw=='by' then
        item,site,actor,source,context=p[2],p[4],p[6],p[8],p[7].raw
    elseif not first and p[5].raw=='получает' and p[7].new=='в' then
        actor,source,item,site,context=p[2],p[4],p[6],p[8],p[3].raw
    else return end
    if site.kind~=1 or actor.kind~=0 or not item.id or not actor.id or not source.id or not site.id then return end
    local symbol=source.kind==6 and context=='as a symbol of authority within'
    if not symbol and (source.kind~=0 or not context:match('^as an heirloom of the .+ family after the death of$')) then return end
    local e=events[succession_key(p[1].new,item.id,actor.id,site.id,source.kind,source.id)]
    if not e then return end
    if page.artifact~=item.id and page.id~=actor.id and page.site~=site.id and page.mode~=9
        and not (source.kind==0 and (page.id==source.id or page.id==e.family)
              or symbol and page.entity==source.id) then return end
    local name,_,acc=title(w,item,find)
    local who,gender=G.participant_name(w,find,figure,actor,1)
    local town=find(w.world_data.sites,site.id)
    if not town then return end
    local where,place=G.location(town,false),proper(town)
    if not name or not who or not place or not where then return end
    local verb=past(symbol and 'получил' or 'унаследовал',gender)
    local detail,other
    if symbol then
        local form,label=G.communities.caption(w,find,source.id,2)
        if not form or not label then return end
        detail,other='знак власти '..form,label
    else
        local family=figure(w.history.figures,e.family,2,'')
        other=G.participant_name(w,find,figure,source,2)
        if not family or not other then return end
        detail='реликвию семьи '..family
    end
    if first then
        p[1].new=e.date..' '..acc
        item.new=name..(symbol and '' or ',')
        p[3].new=symbol and where or detail..', '..where
        site.new,p[5].new,actor.new=place,verb,who
        p[7].new,source.new=symbol and 'как '..detail or 'после смерти',other..'.'
    else
        p[1].new,actor.new=e.date,who
        p[3].new,source.new=symbol and verb..' '..detail or 'после смерти',other
        p[5].new=(symbol and '' or verb..' '..detail..' ')..'— '..acc
        item.new,p[7].new,site.new=name,where,place..'.'
    end
    return true
end
local delegation='to handle the matter directly or through another party'
local function theft_plan(p,page,w,find,figure)
    local n=#p
    if n<6 or n>8 or p[2].kind~=0 or p[4].kind~=2 or p[6].kind~=0 or n==8 and p[8].kind~=0 then return end
    for i=1,n,2 do if p[i].link>=0 then return end end
    local request=p[5].raw=='approached by'
    if request then
        if n==6 or p[7].raw~=delegation..(n==7 and '.' or ' via') then return end
    elseif p[5].raw~='under the influence of' or n==7 or n==8 and p[7].raw~='via' then return end
    local agent=n==8 and p[8].id or -1
    if not p[2].id or not p[4].id or not p[6].id or n==8 and agent<0 then return end
    if page.artifact~=p[4].id and page.id~=p[2].id and page.id~=p[6].id
        and (agent<0 or page.id~=agent) then return end
    local date=events[plan_key(p[1].new,p[4].id,p[2].id,p[6].id,agent)]
    if not date then return end
    local label=title(w,p[4],find)
    local actor,gender=G.participant_name(w,find,figure,p[2],1)
    local source=G.participant_name(w,find,figure,p[6],2)
    if not label or not actor or not source then return end
    local tail=request and 'Кражу можно было совершить лично или поручить другому.' or ''
    local middle
    if n==8 then
        local sex
        middle,sex=G.participant_name(w,find,figure,p[8],1)
        if not middle then return end
        local role=sex==true and 'Посредницей ' or 'Посредником '
        tail=(request and tail..' ' or '')..role..past('выступил',sex)
    end
    p[1].new,p[2].new=date,actor
    p[3].new,p[4].new=past('задумал',gender)..' похитить артефакт',label
    p[5].new,p[6].new=request and 'по просьбе' or 'под влиянием',source..'.'
    if n>=7 then p[7].new=tail end
    if n==8 then p[8].new=middle..'.' end
    return true
end
function M.apply(p,page,w,find,proper,figure,report)
    if p[3].raw=='plotted to steal' then return theft_plan(p,page,w,find,figure) end
    if ownership(p,page,w,find,figure) then return true end
    -- On the copy's page DF can put the closing parenthesis in a
    -- separate, already consumed run after the site link.
    if #p==5 and p[2].kind==3 and p[3].new=='теряется в доме' and p[4].kind==1
       and p[5].link<0 and p[5].raw==').' and p[5].new=='' then
        p={p[1],p[2],p[3],p[4]}
    end
    local n=#p
    if n~=4 and n~=6 and n~=8 then return end
    for i=1,n,2 do if p[i].link>=0 then return end end
    if succession(p,page,w,find,proper,figure) then return true end
    local first=p[2].kind==3 or p[2].kind==2
    local last=n==6 and p[6].kind==2 and p[5].new=='возвращает' and p[3].raw=='in'
    local a=first and 2 or last and 6 or 4
    local id=p[a].id
    if p[a].kind~=3 and p[a].kind~=2 or not id or id<0 then return end
    local home=first and home_loss[p[3].new] or false
    local maker=first and p[3].raw=='was created by' and p[1].new:match('^(.-) появляется произведение$')
    local action=maker and 'create' or home and 'lose' or last and 'recover' or first and p[3].raw=='was found in' and 'find'
        or (first and passive or active)[p[3].new]
    if not action then return end
    if p[a].kind==3 and action=='view' then return end
    local e=events[key(action,maker or p[1].new,id)]
    if not e then return end
    local u,s,b=layout(p,first,action)
    if not u and not s then return end
    local candidate=e
    e=nil
    while candidate do
        if candidate.home==home and matches(candidate,p,u,s,b) then
            -- A physical copy may be recorded in two places on one day.
            -- Leave an ambiguous match alone. Identical repeat visits to
            -- a named artifact show the same participants and date.
            if e and (p[a].kind==3 or candidate.date~=e.date) then return end
            e=candidate
        end
        candidate=candidate.other
    end
    if not e then return end
    if page.artifact~=id and page.id~=e.actor and page.site~=e.site and page.region~=e.region
       and (page.building_site~=e.site or page.structure~=e.building) and page.mode~=9 then return end
    local display,nom,acc,fem=title(w,p[a],find)
    if not display then return end
    local out={[1]=e.date,[a]=display}
    local verb
    if u then
        local who,gender
        if p[a].kind==2 or action=='find' or action=='recover' or maker or first and action=='receive' then
            who,gender=G.participant_name(w,find,figure,p[u],1)
        else who,gender=figure(w.history.figures,e.actor,1,p[u].new) end
        if not who then return end
        verb=movement(action,gender,first,report)
        if not verb then return end
        out[u]=who
    end
    if last then
        out[5],out[6]=verb..' '..acc,display..'.'
    elseif first and (action=='find' or action=='recover' or action=='receive' or maker) then
        out[1]=e.date..' '..acc
        out[u-1]=verb
        if u==n then out[u]=out[u]..'.' end
    elseif first then
        out[1]=out[1]..' '..nom
        if action=='lose' then
            out[3]=(fem and 'была утрачена' or 'был утрачен')..(home and ' в доме' or '')
        elseif action=='store' then out[3]=fem and 'поступила на хранение' or 'поступил на хранение'
        else out[3]=fem and 'появилась' or 'появился' end
        if u then
            out[u-1]=(fem and 'Её ' or 'Его ')..verb
            out[u]=out[u]..'.'
        end
    else
        out[3]=verb..' '..acc
        if not s then out[4]=display..'.' end
    end
    if s then
        local where,place,site=location(e,p[s],w,find,proper)
        if not where then return end
        local destination=first and action=='store'
        if destination and site and not b then
            where=G.location(site,true)
            if not where then return end
        end
        out[s]=place..((last or first and (action=='find' or action=='receive')) and '' or '.')
        if b then
            local label,form=G.construction.description(site,e.building,find)
            if not label or not form then return end
            out[b]='«'..label..'»'
            out[s-1]=where
            if action=='recover' then where=(form[1]=='рынок' and 'с ' or 'из ')..form[4]
            else where=(form[1]=='рынок' and 'на ' or 'в ')..form[destination and 2 or 3] end
        end
        local pos=(b or s)-1
        out[pos]=out[pos] and out[pos]..' '..where or where
    end
    for i=1,n do if not out[i] then return end end
    for i=1,n do p[i].new=out[i] end
    return true
end
end
