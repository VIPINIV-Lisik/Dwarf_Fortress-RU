-- Executed only by the private SDL dummy capture. No localisation code is used.
return function(report_file)
    assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
    local scr=dfhack.gui.getCurViewscreen(true)
    assert(dfhack.gui.matchFocusString('legends',scr))
    local world=df.global.world
    local f=report_file('civic')
    local function row(...)
        local fields={}
        for i=1,select('#',...) do fields[i]=tostring((select(i,...))):gsub('[\r\n\t]',' ') end
        f:write(table.concat(fields,'\t'),'\n')
    end
    local function title(n,en)
        return n.has_name and dfhack.translation.translateName(n,en) or ''
    end
    local function roots(n)
        local words={}
        for i=0,6 do words[#words+1]=n.words[i]..':'..n.parts_of_speech[i] end
        return table.concat(words,',')
    end
    local actors,sites,groups,stories,regions,works={},{},{},{},{},{}
    local function members(vec)
        local ids={}
        for _,id in ipairs(vec) do
            ids[#ids+1]=id
            actors[id]=true
        end
        return table.concat(ids,',')
    end
    for _,e in ipairs(world.history.events) do
        local k=df.history_event_type[e:getType()]
        if k=='COMPETITION' or k=='PERFORMANCE' or k=='CEREMONY' or k=='PROCESSION' then
            local players,victors='',''
            if k=='COMPETITION' then players,victors=members(e.competitor_hf),members(e.winner_hf) end
            row('E',k,e.id,e.year,e.seconds,e.entity,e.site,e.occasion,e.schedule,players,victors)
            sites[e.site],groups[e.entity]=true,true
        elseif k=='CREATED_WORLD_CONSTRUCTION' then
            row('D',k,e.id,e.year,e.seconds,e.site_civ,e.civ,e.site1,e.site2,e.construction,e.master_construction)
            sites[e.site1],sites[e.site2]=true,true
            groups[e.civ],groups[e.site_civ]=true,true
            works[e.construction]=true
            if e.master_construction>=0 then works[e.master_construction]=true end
        end
    end
    for _,obj in ipairs(world.world_data.constructions.list) do
        if works[obj.id] then
            row('C',obj.id,df.world_construction_type[obj:getType()],title(obj.name,false),title(obj.name,true),roots(obj.name))
        end
    end
    for _,g in ipairs(world.entities.all) do
        if groups[g.id] then
            row('G',g.id,g.type,title(g.name,false),title(g.name,true),roots(g.name))
            local info=g.occasion_info
            if info then
                for _,o in ipairs(info.occasions) do
                    row('O',g.id,o.id,o.site,title(o.name,false),title(o.name,true),roots(o.name))
                    for idx,s in ipairs(o.schedule) do
                        local features={}
                        for _,x in ipairs(s.features) do
                            features[#features+1]=table.concat({x.feature,x.reference,x.reference2,x.reference3,x.reference4},':')
                            if x.feature==2 and x.reference>=0 then stories[x.reference]=true end
                            if x.feature==10 and x.reference>=0 then actors[x.reference]=true end
                        end
                        if df.occasion_schedule_type[s.type]=='STORYTELLING' and s.reference>=0 then stories[s.reference]=true end
                        row('S',g.id,o.id,idx,df.occasion_schedule_type[s.type],s.start_year_tick,s.end_year_tick,
                            s.reference,s.reference2,s.reference3,s.reference4,table.concat(features,','))
                    end
                end
            end
        end
    end
    for _,e in ipairs(world.history.events) do
        if stories[e.id] then
            local kind=df.history_event_type[e:getType()]
            if kind=='ADD_HF_ENTITY_LINK' then
                actors[e.histfig]=true
                row('T',kind,e.id,e.year,e.seconds,e.histfig,e.civ,e.position_id,e.link_type)
            elseif kind=='HIST_FIGURE_DIED' then
                actors[e.victim_hf],actors[e.slayer_hf]=true,true
                sites[e.site],regions[e.subregion]=true,true
                row('T',kind,e.id,e.year,e.seconds,e.victim_hf,e.slayer_hf,e.site,e.subregion)
            elseif kind=='WAR_DESTROYED_SITE' then
                sites[e.site]=true
                if not groups[e.defender_civ] then groups[e.defender_civ]='subject' end
                row('T',kind,e.id,e.year,e.seconds,e.defender_civ,e.site,e.attacker_civ,e.site_civ)
            else
                row('T',kind,e.id,e.year,e.seconds)
            end
        end
    end
    for _,g in ipairs(world.entities.all) do
        if groups[g.id] then
            if groups[g.id]=='subject' then row('G',g.id,g.type,title(g.name,false),title(g.name,true),roots(g.name)) end
            for _,p in ipairs(g.positions.own) do
                row('A',g.id,p.id,p.code,p.name[0],p.name_male[0],p.name_female[0])
            end
        end
    end
    for i,r in ipairs(world.world_data.regions) do
        if regions[i] then row('R',i,title(r.name,true),roots(r.name)) end
    end
    for _,s in ipairs(world.world_data.sites) do
        if sites[s.id] then
            row('L',s.id,s.type,title(s.name,false),title(s.name,true),roots(s.name),s.flag.HAS_MARKET,s.min_depth,s.max_depth)
            for _,b in ipairs(s.buildings) do
                if b.name and b.name.has_name then
                    row('B',s.id,b.id,df.abstract_building_type[b:getType()],title(b.name,true),roots(b.name))
                end
            end
        end
    end
    for _,hf in ipairs(world.history.figures) do
        if actors[hf.id] then
            local raw=world.raws.creatures.all[hf.race]
            row('P',hf.id,hf.sex,title(hf.name,false),title(hf.name,true),hf.name.nickname,hf.race,
                hf.name.language,hf.name.first_name,raw.creature_id,raw.name[0],roots(hf.name))
        end
    end
    for _,key in ipairs({'poetic_forms','musical_forms','dance_forms'}) do
        for _,form in ipairs(world[key].all) do
            row('F',key,form.id,title(form.name,true),roots(form.name))
        end
    end
    for i,def in ipairs(world.raws.itemdefs.weapons) do
        row('W',df.item_type.WEAPON,i,def.id,def.name)
    end
    for i,def in ipairs(world.raws.itemdefs.tools) do
        row('W',df.item_type.TOOL,i,def.id,def.name)
    end
    for i,id in ipairs(scr.histfigs) do if actors[id] then row('I',1,i,id) end end
    for i,id in ipairs(scr.sites) do if sites[id] then row('I',2,i,id) end end
    for i,id in ipairs(scr.entities) do if groups[id] then row('I',7,i,id) end end
    f:close()
end
