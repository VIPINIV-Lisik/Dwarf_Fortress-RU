-- Only loaded by legend_capture.py in a private, silent SDL test session.
-- Record values before opening pages. Do not retain native object pointers.
return function(report_file,topic)
    assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
    local scr=dfhack.gui.getCurViewscreen(true)
    assert(dfhack.gui.matchFocusString('legends',scr))
    assert(topic=='aliases' or topic=='inlays' or topic=='ownership' or topic=='movement'
        or topic=='writings' or topic=='schemes' or topic=='trophies')
    local w=df.global.world
    local f=report_file(topic)
    local function row(...)
        local fields={}
        for i=1,select('#',...) do fields[i]=tostring((select(i,...))):gsub('[\r\n\t]',' ') end
        f:write(table.concat(fields,'\t'),'\n')
    end
    local function title(rec,en)
        if rec.name and rec.name.has_name then return dfhack.translation.translateName(rec.name,en) end
        return ''
    end
    if topic=='aliases' then
        local ids,people,sites,groups={},{},{},{}
        for _,e in ipairs(w.history.events) do
            local kind=df.history_event_type[e:getType()]
            local u,v,a,b,site
            if kind=='ASSUME_IDENTITY' then
                u,v,a,b=e.trickster,e.target,e.identity,-1
            elseif kind=='HFS_FORMED_REPUTATION_RELATIONSHIP' and e.rep1==27 and (e.rep2==27 or e.rep2==5) then
                u,v,a,b,site=e.histfig1,e.histfig2,e.identity1,e.identity2,e.site
            elseif kind=='FAILED_INTRIGUE_CORRUPTION' or kind=='HFS_FORMED_INTRIGUE_RELATIONSHIP' then
                u,v,a,b,site=e.corruptor_hf,e.target_hf,e.corruptor_identity,e.target_identity,e.site
            end
            if u and v>=0 and (a>=0 or b>=0) then
                people[u]=true
                if site then sites[site],people[v]=true,true else groups[v]=true end
                if a>=0 then ids[a]=true end
                if b>=0 then ids[b]=true end
                local values={}
                for k,x in pairs(e) do
                    if type(x)=='number' then values[#values+1]=k..'='..x end
                end
                table.sort(values)
                row('event',kind,e.id,table.concat(values,';'))
            end
        end
        for _,a in ipairs(w.identities.all) do
            if ids[a.id] then
                local race=a.race>=0 and w.raws.creatures.all[a.race]
                local caste=race and a.caste>=0 and race.caste[a.caste]
                groups[a.entity_id]=true
                row('id',a.id,a.id,a.histfig_id,a.race,a.caste,caste and caste.sex,a.profession,a.entity_id,
                    title(a,false),title(a,true),a.name.first_name,a.name.nickname,a.impersonated_hf,a.type,
                    df.profession[a.profession],caste and caste.caste_name[0],race and race.name[0])
            end
        end
        for _,a in ipairs(w.history.figures) do
            if people[a.id] then row('actor',a.id,a.sex,a.race,a.caste,title(a,false),title(a,true),a.name.nickname) end
        end
        for _,a in ipairs(w.world_data.sites) do
            if sites[a.id] then row('site',a.id,a.type,title(a,false),title(a,true),a.name.nickname) end
        end
        for _,a in ipairs(w.entities.all) do
            if groups[a.id] then row('group',a.id,a.type,title(a,false),title(a,true),a.name.nickname) end
        end
    elseif topic=='ownership' or topic=='movement' or topic=='writings' or topic=='schemes' or topic=='trophies' then
        local people,groups,items,offices,sites={},{},{},{},{}
        local plots,campaigns={},{}
        if topic=='schemes' then
            for _,pact in ipairs(w.agreements.all) do
                for _,detail in ipairs(pact.details) do
                    if df.agreement_details_type[detail.type]=='PlotStealArtifact' then
                        local d=detail.data.PlotStealArtifact
                        plots[pact.id],items[d.artifact_id]=true,true
                        row('detail',pact.id,detail.year,detail.year_tick,d.artifact_id,d.actor_index,
                            d.influencer_index,d.intermediary_index)
                        for slot,party in ipairs(pact.parties) do
                            row('party',pact.id,slot,party.id,#party.histfig_ids,#party.entity_ids,party.histfig_ids[0])
                            for _,id in ipairs(party.histfig_ids) do people[id]=true end
                        end
                    end
                end
            end
        end
        local travel={ARTIFACT_CREATED=true,ARTIFACT_LOST=true,ARTIFACT_STORED=true,
            HF_ACT_ON_ARTIFACT=true,ARTIFACT_FOUND=true,ARTIFACT_RECOVERED=true}
        for _,e in ipairs(w.history.events) do
            local kind=df.history_event_type[e:getType()]
            if topic=='schemes' and kind=='AGREEMENT_FORMED' and plots[e.agreement_id] then
                row('agreement',e.id,e.agreement_id,e.year,e.seconds)
            elseif topic=='trophies' and (kind=='ITEM_STOLEN' and e.theft_method~=0 and e.item>=0
                or kind=='ARTIFACT_CREATED' and e.flags2.name_only) then
                local made=kind=='ARTIFACT_CREATED'
                local id=made and e.artifact_id or e.item
                local actor=made and e.creator_hfid or e.histfig
                local c,r=e.circumstance,e.reason
                local other,campaign=-1,-1
                if c.type==229 then other=c.data.Defeated
                elseif c.type==232 then other=c.data.Murdered
                elseif c.type==233 then campaign=c.data.HistEventCollection
                elseif r.type==69 then other=r.data.sanctify_hf end
                people[actor],people[other],sites[e.site],items[id]=true,true,true,true
                if campaign>=0 then campaigns[campaign]=true end
                row('event',e.id,e.year,e.seconds,made and 'name' or e.theft_method,id,actor,other,
                    e.site,made and -1 or e.structure,c.type,r.type,campaign)
            elseif (topic=='movement' or topic=='writings') and travel[kind]
                or topic=='writings' and kind=='ARTIFACT_POSSESSED' then
                local values={}
                for k,v in pairs(e) do
                    if type(v)=='number' then values[#values+1]=k..'='..v end
                end
                if kind=='ARTIFACT_CREATED' then
                    items[e.artifact_id],people[e.creator_hfid]=true,true
                else
                    items[e.artifact]=true
                    if kind~='ARTIFACT_LOST' then people[e.histfig]=true end
                end
                if kind=='ARTIFACT_POSSESSED' then
                    local reason=e.reason.type
                    local circumstance=e.circumstance.type
                    values[#values+1]='reason.type='..reason
                    values[#values+1]='circumstance.type='..circumstance
                    if reason==77 then
                        local entity=e.reason.data.artifact_is_symbol_of_entity_position
                        values[#values+1]='office='..entity
                        groups[entity]=true
                    elseif reason==70 and circumstance==4 then
                        local family=e.reason.data.artifact_is_heirloom_of_family_hfid
                        local previous=e.circumstance.data.Death
                        values[#values+1]='family='..family
                        values[#values+1]='previous='..previous
                        people[family],people[previous]=true,true
                    end
                end
                if e.site>=0 then sites[e.site]=true end
                table.sort(values)
                row('event',kind,e.id,table.concat(values,';'))
            elseif topic=='ownership' and (kind=='ARTIFACT_GIVEN' or kind=='ARTIFACT_CLAIM_FORMED') then
                local values={}
                for k,v in pairs(e) do
                    if type(v)=='number' then values[#values+1]=k..'='..v end
                end
                items[e.artifact]=true
                values[#values+1]='circumstance.type='..e.circumstance.type
                values[#values+1]='reason.type='..e.reason.type
                if kind=='ARTIFACT_GIVEN' then
                    people[e.giver_hf],people[e.receiver_hf]=true,true
                    groups[e.giver_entity],groups[e.receiver_entity]=true,true
                    values[#values+1]='spec_flag.inherited='..tostring(e.spec_flag.inherited)
                else
                    people[e.histfig],groups[e.entity]=true,true
                    if e.position_profile>=0 then offices[e.entity]=true end
                end
                table.sort(values)
                row('event',kind,e.id,table.concat(values,';'))
            end
        end
        if topic=='trophies' then
            for _,c in ipairs(w.history.event_collections.all) do
                if campaigns[c.id] and df.history_event_collection_type[c:getType()]=='SITE_CONQUERED' then
                    for _,id in ipairs(c.events) do
                        row('conquest',id,c.id,c.site,c.start_year,c.start_seconds,c.main_event_type,
                            df.history_event_type[c.main_event_type],c.ordinal)
                    end
                end
            end
        end
        for _,a in ipairs(w.artifacts.all) do
            if items[a.id] then row('art',a.id,a.item and df.item_type[a.item:getType()],
                title(a,false),title(a,true),a.name.nickname) end
        end
        for _,a in ipairs(w.history.figures) do
            if people[a.id] then
                local race=a.race>=0 and w.raws.creatures.all[a.race]
                row('actor',a.id,a.sex,a.race,a.caste,title(a,false),title(a,true),a.name.nickname,
                    race and race.creature_id,race and race.name[0])
            end
        end
        for _,site in ipairs(w.world_data.sites) do
            if sites[site.id] then
                row('site',site.id,site.type,title(site,false),title(site,true),site.name.nickname)
                for _,b in ipairs(site.buildings) do
                    row('building',site.id,b.id,df.abstract_building_type[b:getType()])
                end
            end
        end
        for _,a in ipairs(w.entities.all) do
            if groups[a.id] then row('group',a.id,a.type,title(a,false),title(a,true),a.name.nickname) end
            if offices[a.id] then
                for _,pos in ipairs(a.positions.assignments) do
                    row('assignment',a.id,pos.id,pos.position_id)
                end
                for _,pos in ipairs(a.positions.own) do
                    row('office',a.id,pos.id,pos.code,pos.name[0])
                end
            end
        end
    else
        local shapes=w.raws.descriptors.shapes
        for i,shape in ipairs(shapes) do row('shape',i,shape.id,shape.name,shape.name_plural) end
        for i,id in ipairs(scr.artifacts) do
            local rec=w.artifacts.all[id]
            assert(rec.id==id)
            local ok,extras=pcall(function()return rec.item.improvements end)
            if ok and extras then
                for j,p in ipairs(extras) do
                    local t=p:getType()
                    local kind=df.improvement_type[t]
                    local shape=(kind=='COVERED' or kind=='BANDS') and p.shape or -1
                    local m=dfhack.matinfo.decode(p.mat_type,p.mat_index)
                    local token,name,creature='','',''
                    if m then
                        token,name=m:getToken(),m:toString()
                        if m.creature then creature=m.creature.name[0] end
                    end
                    row('im',i,id,j,t,kind,'',token,name,creature,p.quality,shape,
                        kind=='COVERED' and p.cover_flags.glazed and 'glazed' or '')
                end
            end
        end
    end
    f:close()
end
