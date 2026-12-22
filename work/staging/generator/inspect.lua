return function(mode,label,file)
assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
local w=df.global.world
local scr=dfhack.gui.getCurViewscreen(true)
local function pretty(v)
    if type(v)=='userdata' then
        local info=tostring(v):gsub(': 0x%x+>','>')
        local ok,k=pcall(function() return #v end)
        return info..(ok and '['..k..']' or '')
    end
    return (tostring(v):gsub('[\r\n\t]',' '))
end
local function row(f,...)
    local cols={}
    for i=1,select('#',...) do cols[i]=pretty((select(i,...))) end
    f:write(table.concat(cols,'\t'),'\n')
end
local function get(v,k)
    local ok,x=pcall(function() return v[k] end)
    if ok then return x end
end
local function describe(f,tag,v)
    if not v then row(f,tag,'none','-') return end
    local ok,err=pcall(function()
        for k,r in pairs(v) do row(f,tag,k,r) end
    end)
    if not ok then row(f,tag,'error',err) end
end
local function name(v,en)
    if not v or not v.name or not v.name.has_name then return '' end
    local ok,n=pcall(dfhack.translation.translateName,v.name,en)
    if ok then return n end
    return ''
end
local function what(e)
    local id=e:getType()
    return df.history_event_type[id] or 'enum'..id
end
local function prot(f,tag,fn)
    local ok,err=pcall(fn)
    if not ok then row(f,'failure',tag,err) end
end
local function currentpage()
    assert(dfhack.gui.matchFocusString('legends',scr))
    return scr.page[scr.active_page_index]
end
if mode=='survey' then
    local f=file('access')
    row(f,'version',dfhack.getDFVersion(),dfhack.getDFHackVersion and dfhack.getDFHackVersion() or '-',dfhack.isWorldLoaded(),dfhack.isMapLoaded())
    row(f,'screen',table.concat(dfhack.gui.getFocusStrings(scr),'|'),df.global.cur_year,df.global.cur_year_tick)
    describe(f,'history',w.history)
    describe(f,'collections',w.history.event_collections)
    describe(f,'page',currentpage())
    describe(f,'box',currentpage().text_box)
    describe(f,'historyui',scr)
    local t=file('types')
    local samples=file('samples')
    local groups={}
    local count,unique,valid,negative,previous,unsorted=0,0,0,0,-1,0
    local idSet={}
    for i,e in ipairs(w.history.events) do
        local key=what(e)
        if not groups[key] then
            describe(samples,key,e)
            groups[key]=0
        end
        groups[key]=groups[key]+1
        if not idSet[e.id] then idSet[e.id]=true unique=unique+1 end
        count=count+1
        if e.year>=0 then valid=valid+1 else negative=negative+1 end
        if e.id<=previous then unsorted=unsorted+1 end
        previous=e.id
    end
    t:write('kind\tcount\n')
    for key,n in pairs(groups) do row(t,key,n) end
    row(f,'found',count,unique,valid,negative,unsorted)
    t:close()
    samples:close()
    for _,pair in ipairs({
        {'figures',w.history.figures},{'sites',w.world_data.sites},
        {'entities',w.entities.all},{'artifacts',w.artifacts.all},{'writing',w.written_contents.all},
        {'regions',w.world_data.regions},{'creatures',w.raws.creatures.all},
        
    }) do
        prot(f,pair[1],function()
            local k,v=table.unpack(pair)
            row(f,'collection',k,#v)
            if #v>0 then
                describe(f,k,v[0])
                if k~='creatures' and get(v[0],'name') then row(f,'propername',k,name(v[0],false),name(v[0],true)) end
            end
        end)
    end
    f:close()
elseif mode=='detail' then
    local f=file('detail')
    local p=currentpage()
    describe(f,label..'.page',p)
    local b=p.text_box
    describe(f,label..'.box',b)
    if #b.word>0 then describe(f,label..'.word',b.word[0]) end
    if #b.link>0 then describe(f,label..'.link',b.link[0]) end
    row(f,'sample',label,p.header,#b.word,#b.link)
    for i,k in ipairs(b.link) do
        if i>=24 then break end
        row(f,'ref',label,i,k.type,k.id)
    end
    f:close()
elseif mode=='dump' then
    local f=file('objects')
    local r=file('events')
    local info=file('properties')
    local function named(v) return name(v,false),name(v,true) end
    for i,rec in ipairs(w.history.figures) do
        row(f,'hf',rec.id,rec.sex,rec.race,rec.caste,rec.born_year,rec.died_year,rec.profession,rec.name.first_name,named(rec))
    end
    for i,rec in ipairs(w.world_data.sites) do row(f,'site',rec.id,rec.type,rec.civ_id,rec.cur_owner_id,named(rec)) end
    for i,rec in ipairs(w.entities.all) do row(f,'civ',rec.id,rec.type,named(rec)) end
    for i,rec in ipairs(w.artifacts.all) do row(f,'art',rec.id,named(rec)) end
    for i,rec in ipairs(w.written_contents.all) do row(f,'text',rec.id,rec.type,rec.author,rec.title) end
    for i,rec in ipairs(w.world_data.regions) do row(f,'reg',rec.index,named(rec)) end
    for i,rec in ipairs(w.raws.creatures.all) do row(f,'race',i,rec.creature_id,rec.name[0],rec.name[1]) end
    f:close()
    local seen={}
    for i,e in ipairs(w.history.events) do
        local ty=what(e)
        local fields={}
        for k,v in pairs(e) do
            local kind=type(v)
            if kind=='number' or kind=='boolean' or kind=='string' then
                if k~='id' and k~='year' and k~='seconds' then fields[#fields+1]=k..'='..pretty(v) end
            elseif v and kind=='userdata' then
                if k=='group1' or k=='group2' or k=='group' then
                    local ids={} for _,a in ipairs(v) do ids[#ids+1]=tostring(a) end
                    fields[#fields+1]=k..'='..table.concat(ids,',')
                elseif k=='reason' or k=='circumstance' then
                    if not seen[ty] then describe(info,ty..'.'..k,v) end
                    for prop,val in pairs(v) do
                        if type(val)=='number' or type(val)=='boolean' then fields[#fields+1]=k..'.'..tostring(prop)..'='..tostring(val) end
                    end
                end
            end
        end
        row(r,e.id,ty,e.year,e.seconds,table.concat(fields,';'))
        seen[ty]=true
    end
    r:close()
    for _,k in ipairs({'profession','world_site_type','whereabouts_type','history_event_reason','histfig_hf_link_type','histfig_entity_link_type','pronoun_type','written_content_type','history_event_type'}) do
        prot(info,k,function()
            local enum=df[k]
            if not enum then row(info,k,'absent') return end
            for i=enum._first_item,enum._last_item do row(info,k,i,enum[i]) end
        end)
    end
    for _,rec in ipairs({{'hf',scr.histfigs},{'site',scr.sites},{'entity',scr.entities},{'art',scr.artifacts},{'books',scr.codices}}) do
        for i,k in ipairs(rec[2]) do row(info,'ui',rec[1],i,k) end
    end
    info:close()
elseif mode=='fort' then
    local f=file('fort')
    local d=file('personality')
    local g=file('messages')
    row(f,'summary',label,table.concat(dfhack.gui.getFocusStrings(scr),'|'),dfhack.isWorldLoaded(),dfhack.isMapLoaded(),df.global.pause_state,#w.history.events,#w.units.active,#w.status.reports)
    local nums={}
    local function once(k,v)
        if v and not nums[k] then describe(f,k,v) nums[k]=true end
    end
    for i,u in ipairs(w.units.active) do
        if dfhack.units.isCitizen(u) and u.status.current_soul then
            local p=u.status.current_soul.personality
            once('personality',p)
            row(f,'citizen',u.id,u.hist_figure_id,u.sex,u.race,u.profession,name(u,false),#u.inventory,#p.needs,#p.emotions,#p.values,u.job.current_job and u.job.current_job.job_type or -1)
            for _,k in ipairs({'needs','emotions','values'}) do
                for j,v in ipairs(p[k]) do
                    once(k,v)
                    local a={}
                    for key,x in pairs(v) do
                        if type(x)=='number' or type(x)=='boolean' then a[#a+1]=key..'='..tostring(x) end
                    end
                    row(d,u.id,k,j,table.concat(a,';'))
                end
            end
            for _,inv in ipairs(u.inventory) do
                local item=inv.item
                row(f,'item',u.id,item.id,df.item_type[item:getType()],item:getSubtype(),item:getMaterial(),item:getMaterialIndex())
            end
        end
    end
    for i,rec in ipairs(w.status.reports) do
        once('report',rec)
        row(g,i,rec.id,rec.type,df.announcement_type[rec.type],rec.text)
    end
    describe(f,'status',w.status)
    f:close() d:close() g:close()
elseif mode=='chat' then
    local f=file('speech')
    local c=df.global.game.main_interface.adventure.conversation
    row(f,'summary',label,table.concat(dfhack.gui.getFocusStrings(scr),'|'),c.open,#c.conv_choice_info,#c.select_option,#c.adv_announcement)
    if label=='topics' then
        describe(f,'conv',c)
        if #c.adv_announcement>0 then describe(f,'say',c.adv_announcement[0]) end
        if #c.conv_choice_info>0 then describe(f,'meta',c.conv_choice_info[0]) describe(f,'item',c.conv_choice_info[0].choice) end
    end
    if label=='rumors' then
        local known={}
        for i,k in ipairs(c.conv_choice_info) do
            local r=k.choice.rumor
            if r then
                local ty=get(r,'type') or get(r,'event_type') or '?'
                if not known[ty] then describe(f,'rumor'..ty,r) known[ty]=true end
                row(f,'rumorref',i,ty,get(r,'id'),get(r,'event_id'),get(r,'year'),get(r,'site'),get(r,'histfig'),get(r,'hfid'))
            end
        end
    end
    if label=='topics' then
        describe(f,'act',c.conv_actce)
        local adv=df.global.game.main_interface.adventure
        for _,list in ipairs({w.status.adv_announcement,adv.announcements.adv_announcement,c.adv_announcement}) do
            row(f,'announcement',#list)
            if #list>0 then describe(f,'announcementdata',list[0]) end
        end
    end
    if #c.conv_choice_info>0 then describe(f,label..'.choice',c.conv_choice_info[0].choice) end
    for i,rec in ipairs(c.adv_announcement) do
        row(f,'line',label,i,get(rec,'speaker_id'),get(rec,'activity_id'),get(rec,'activity_event_id'),get(rec,'type'),get(rec,'text'))
    end
    f:close()
elseif mode=='speak' then
    local f=file('utterances')
    local a=df.global.game.main_interface.adventure
    local c=a.conversation
    local act=c.conv_actce
    row(f,'stage',label,c.open,#c.conv_choice_info,#w.status.reports,act and #act.turns or -1)
    if act then
        row(f,'act',label,#act.participants,act.menu,act.event_id,act.activity_id)
        if #act.participants>0 then describe(f,'participant'..label,act.participants[0]) end
        for i,k in ipairs(act.turns) do describe(f,'turn'..label..i,k) end
    end
    for i,k in ipairs(w.status.reports) do
        if i<=8 then row(f,'record',label,k.id,df.announcement_type[k.type],k.activity_id,k.activity_event_id,k.speaker_id,k.text) end
    end
    for j,list in ipairs({w.status.adv_announcement,a.announcements.adv_announcement,c.adv_announcement}) do
        for i,k in ipairs(list) do
            if i<=5 then row(f,'said',label,j,i,k.parent and k.parent.id or -1,k.parent and k.parent.text or '-',k.str) end
        end
    end
    f:close()
elseif mode=='make' or mode=='preview' then
    -- Diagnostic only. Everything up to "placement" works on event records, without a page.
    local fs,sites={},{}
    for i,rec in ipairs(w.history.figures) do fs[rec.id]=rec end
    for i,rec in ipairs(w.world_data.sites) do sites[rec.id]=rec end
    local low='абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    local cap='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
    local function upper(c)
        local k=low:find(c,1,true)
        return k and cap:sub(k,k) or c:upper()
    end
    local function proper(rec)
        local s=name(assert(rec),false)
        assert(#s>0)
        return (s:gsub('(%S)(%S*)',function(c,r) return upper(c)..r end))
    end
    local function date(e)
        if e.seconds<0 then return 'В '..e.year..'-м году' end
        local season=math.floor(e.seconds/100800)
        local part=e.seconds%100800
        local phase=part>67200 and 'конце' or part>33600 and 'середине' or 'начале'
        local label=({'весны','лета','осени','зимы'})[season+1]
        return 'В '..phase..' '..label..' '..e.year..'-го года'
    end
    local into={[1]='тёмную крепость',[3]='горную крепость',[4]='эльфийское поселение',[5]='селение'}
    local at={[1]='тёмной крепости',[3]='горной крепости',[4]='эльфийском поселении',[5]='селении'}
    local teachers={}
    local function remember(e)
        local k=what(e)
        if k~='ADD_HF_HF_LINK' and k~='REMOVE_HF_HF_LINK' then return end
        local x=e.type
        if x~=8 and x~=9 and x~=11 and x~=12 then return end
        local a,b=e.hf,e.hf_target
        if x==9 or x==12 then a,b=b,a end
        local t=teachers[a] or {}
        teachers[a]=t
        if k=='ADD_HF_HF_LINK' and (x==8 or x==9) then t[b]=true else t[b]=nil end
    end
    local function goal(u)
        local t=teachers[u.id] or {}
        local id=next(t)
        if not id or next(t,id) then return 'ради учёбы.' end
        local teach=assert(fs[id])
        return teach.sex==0 and 'чтобы быть ближе к наставнице.' or 'чтобы быть ближе к наставнику.'
    end
    local function create(e)
        local k=what(e)
        if k=='CHANGE_HF_STATE' and e.state==df.whereabouts_type.settler and
            (e.reason==df.history_event_reason.be_with_master or e.reason==df.history_event_reason.scholarship) then
            local u=assert(fs[e.hfid])
            local v=assert(sites[e.site])
            local phrase=u.sex==0 and 'переехала в ' or 'переехал в '
            local why=e.reason==df.history_event_reason.be_with_master and goal(u) or 'чтобы заняться исследованиями.'
            return {u.id,1,v.id,e.reason==47 and 'study' or 'science',
                    {date(e),proper(u),phrase..assert(into[v.type]),proper(v)..',',why}}
        elseif k=='ADD_HF_HF_LINK' and (e.type==df.histfig_hf_link_type.MASTER or e.type==df.histfig_hf_link_type.APPRENTICE) then
            local u,v=fs[e.hf],fs[e.hf_target]
            if e.type==df.histfig_hf_link_type.APPRENTICE then u,v=v,u end
            local first=u.sex==0 and 'начала обучение. Её ' or 'начал обучение. Его '
            local second=v.sex==0 and 'наставницей стала' or 'наставником стал'
            return {u.id,0,v.id,'student',{date(e),proper(u),first..second,proper(v)..'.'}}
        elseif k=='CHANGE_HF_JOB' and e.new_job==df.profession.POET and e.old_job==df.profession.STANDARD and e.site>=0 then
            local u=assert(fs[e.hfid])
            local v=assert(sites[e.site])
            local phrase=u.sex==0 and 'стала поэтессой в ' or 'стал поэтом в '
            return {u.id,1,v.id,'poem',{date(e),proper(u),phrase..assert(at[v.type]),proper(v)..'.'}}
        end
    end
    local results={}
    for i,e in ipairs(w.history.events) do
        remember(e)
        local r=create(e)
        if r then
            assert((fs[r[1]].sex==0 or fs[r[1]].sex==1) and (r[2]~=0 or fs[r[3]].sex>=0))
            r.id,r.year,r.tick=e.id,e.year,e.seconds
            results[#results+1]=r
        end
    end
    if mode=='make' then
        local f=file('created')
        for _,r in ipairs(results) do
            row(f,r.id,r[4],r.year,r.tick,r[1],r[2],r[3],table.concat(r[5],' '))
        end
        f:close()
        return
    end
    -- Placement test on two known, disposable biography pages only.
    -- The page has link targets and a printed year. It has no direct event key.
    local page=currentpage()
    assert(page.mode==1 and (page.index==412 or page.index==350))
    local box=page.text_box
    local f=file('placements')
    local rows,blocks={},{}
    local function finish()
        if #blocks>0 then rows[#rows+1]=blocks end
        blocks={}
    end
    for i,word in ipairs(box.word) do
        if word.flags.NEW_LINE or word.flags.BLANK_LINE then finish() end
        if word.str~='' then
            local k=word.link_index
            if #blocks==0 or blocks[#blocks].link~=k then
                local ref=k>=0 and box.link[k] or nil
                blocks[#blocks+1]={link=k,kind=ref and ref.type or -1,id=ref and ref.id or -1,words={}}
            end
            local part=blocks[#blocks]
            part.words[#part.words+1]=word
        end
    end
    finish()
    local function fill(part,s)
        local words={}
        for x in s:gmatch('%S+') do words[#words+1]=x end
        local n=#part.words
        for i,k in ipairs(part.words) do
            k.str=(i==n and i<=#words) and table.concat(words,' ',i) or words[i] or ''
        end
    end
    local done=0
    local allow={[2967]=true,[2968]=true,[2918]=true,[2647]=true,[2648]=true,[2584]=true,[3692]=true}
    for _,r in ipairs(results) do
        if allow[r.id] and r[1]==page.index then
            local matches={}
            for pi,parts in ipairs(rows) do
                if #parts>=4 and parts[1].link<0 and parts[2].kind==0 and parts[2].id==r[1] and parts[3].link<0 and
                    parts[4].kind==r[2] and parts[4].id==r[3] then
                    local year
                    for _,word in ipairs(parts[1].words) do year=year or tonumber(word.str:match('%d+')) end
                    local extras=false
                    for i=5,#parts do if parts[i].link>=0 then extras=true end end
                    if year==r.year and not extras then matches[#matches+1]=pi end
                end
            end
            if #matches~=1 then
                row(f,'skip',r.id,page.index,#matches)
            else
                local parts=rows[matches[1]]
                assert(#parts==#r[5],'shape '..r.id..' '..#parts..' vs '..#r[5])
                for i,s in ipairs(r[5]) do fill(parts[i],s) end
                row(f,'placed',r.id,page.index,matches[1]-1,parts[2].link,parts[4].link,r[3],table.concat(r[5],' '))
                done=done+1
            end
        end
    end
    if done>0 then box.current_width=0 end
    f:close()
else error('unsupported '..mode) end
end
