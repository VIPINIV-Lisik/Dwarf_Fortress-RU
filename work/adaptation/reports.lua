-- Compact report grammar, shared by the adventure log and the fortress UI.
-- Source reports stay intact for links, event logic and saved history.
return function(G)
local full,rules={},{}
-- X can be the name of a stolen object, a pet or a group. Apart from
-- leading subjects, accept only the complete families in which X names
-- a person in the nominative (including after a dash).
local individual={
    ['is to blame!']=true, ['has arrived.']=true, ['is visiting.']=true,
    ['has been spotted sneaking around!']=true, ['has been missing for a week.']=true,
    ['has been elected {A}.']=true, ['has been murdered by {A}!']=true,
    ['has been drained of blood by {A}!']=true,
}
local function person_slot(src,dst)
    if not dst:find('{X}',1,true) then return false end
    if dst:sub(1,4)=='{X} ' or src=='The army is commanded by {X}.' then return true end
    if src:find('^After a polite discussion with .-, {X} has ') then return true end
    local tail=src:match('^{X} (.+)$') or src:match('^The {X} (.+)$')
    return tail and (individual[tail] or tail:find('^has been found dead[,.]')
        or tail:find('^has been found, starved to death[.!]$'))
end
local f=assert(io.open('df-ru/adaptation/reports.tsv','rb'))
for line in f:lines() do
    local source,translation=line:gsub('\r$',''):match('^([^\t]+)\t(.+)$')
    if source and translation then
        source=G.clean(source)
        if source:find('{',1,true) then
            local slots={}
            local pattern=source:gsub('([%^%$%(%)%%%.%[%]%*%+%-%?])','%%%1'):gsub('{([A-Z])}',function(k)
                slots[#slots+1]=k
                return '(.+)'
            end)
            local final=source:sub(-1)
            local family=rules[final] or {}
            local anchor=''
            for literal in source:gmatch('[A-Za-z][A-Za-z ]+[A-Za-z]') do
                if #literal>#anchor then anchor=literal end
            end
            family[#family+1]={pat='^'..pattern..'$',word=anchor,dst=translation,keys=slots,len=#source,
                person=person_slot(source,translation)}
            rules[final]=family
        else
            full[source]=translation
        end
    end
end
f:close()
for _,ls in pairs(rules) do table.sort(ls,function(a,b) return a.len>b.len end) end
local cases={gen=2,dat=3,acc=4,ins=5,pre=6}
local function convert(word,form,role)
    local s=word:gsub('^the ',''):gsub('^The ',''):gsub('^an? ','')
    local idx=cases[form]
    local pro=G.personal(s,idx,idx==6)
    if pro then return pro end
    -- A trailing arena number identifies a fighter, not an item count.
    if role=='X' and s:find('[a-zA-Z]') and s:find(' %d+$') and G.combat_fighter and G.combat_fighter(s) then
        local name=G.combat_actor(s,idx or 1)
        if name then return name end
    end
    if s:find('[a-zA-Z]') then
        if role=='X' and G.report_actor then s=G.report_actor(s)
        elseif G.thing then
            local key=G.lower(s)
            local label=G.thing(s)
            if label:find('[a-zA-Z]') then
                label=G.report_structure(s) or G.d.office[key] or G.d.profession[key] or label
            end
            s=G.resident_term(key) or label
        end
    end
    if idx then
        local v=G.inflect(s,idx)
        if idx==4 and v==s and G.place and not s:find('[A-Za-z]') then return G.place(s,true) end
        return v
    end
    return s
end
-- Match the ability shown in the adventure menu (CDI:ADV_NAME).
-- Ordinary commands like Clean have a different meaning outside this message.
local powers={
    ['Pet animal']='Погладить животное',
    ['Clean']='Умыться',
    ['Head bump']='Боднуть головой',
    ['Spit']='Плюнуть',
    ['Spit molten rock']='Плюнуть расплавленным камнем',
    ['Spray juice']='Брызнуть соком',
    ['Squirt ink']='Выпустить чернила',
    ['Breathe fire']='Дохнуть огнём',
    ['Hurl fireball']='Метнуть огненный шар',
    ['Spray jet of fire']='Выпустить струю огня',
    ['Spray web']='Выпустить паутину',
}

-- The native rider check can follow an already translated prefix. Keep
-- custom mount names intact and inflect only a known translated animal.
local function riding(s)
    if not (s:find('mount ',1,true) or s:find('^Вы не можете сесть верхом ')) then return end
    local tail=s:match('^You fail to mount (.+)$') or s:match('^You cannot mount (.+)$')
        or s:match('^Вы не можете сесть верхом (.+)$')
    if not tail then
        local animal=s:match('^You mount ([^%.!?]+)%.$')
        local from=s:match('^You dismount from ([^%.!?]+)%.$')
        local raw=animal or from
        if not raw or raw:find('[a-zA-Z]') or G.lower(raw)~=raw then return end
        if animal then return 'Вы садитесь верхом на '..convert(animal,'acc','A')..'.' end
        return 'Вы слезаете с '..convert(from,'gen','A')..'.'
    end
    local busy=tail:match('^(.+) due to the presence of an existing rider%.$')
    local raw=busy or tail:match('^(.+) in time%.$')
    if not raw then return end
    raw=raw:gsub('^the ',''):gsub('^The ','')
    local name=convert(raw,busy and 'pre' or 'acc','A')
    if name:find('[A-Za-z]') or (G.lower(raw)~=raw and name==raw) then
        name=(busy and 'животном' or 'животное')..' «'..raw..'»'
    end
    if busy then return 'Вы не можете сесть верхом. На '..name..' уже сидит другой наездник.' end
    return 'Вы не успеваете сесть верхом на '..name..'.'
end

local work_lead={
    written='Вы закончили работу над произведением ',
    authored='Вы написали произведение ',
}
local function written_work(s)
    local verb,title,ending=s:match('^You have ([a-z]+) (.+)([%.!])$')
    local lead=work_lead[verb]
    if not lead then return end
    title=title:match('^«(.+)»$') or title:match('^"(.+)"$') or title
    if G.booktitle and title:find('[a-zA-Z]') then
        -- Reject partial word substitutions in player-supplied titles.
        local known=G.booktitle(title)
        if known and known~='' and not known:find('[a-zA-Z]') then title=known end
    end
    return lead..'«'..title..'»'..ending
end

local function translate(input)
    if not input then return end
    if G.journey_intro and (input:find('^Жители поселения ') or input:find('^The citizens of ')
        or input:find('^Мирный город ') or input:find('^The peaceful town of ')
        or input:find('^В легендах говорится о ') or input:find('^Legends speak of ')
        or input:find('^"') or input:find("^Why wasn't ") or input:find('^Почему вы сперва не узнали, ')
        or input:find("^You've finally got ") or input:find('^Вот вы и собрали ')
        or input:find('^Ну вот, вы собрали ')) then
        local intro=G.journey_intro(input)
        if intro then return intro end
    end
    if not input:find('[A-Za-z]') then
        if input:find(') было завершено',1,true) then return G.fortress_report(G.clean(input)) end
        if input:find(' радует глаз[.!]') then
            local supply=G.fortress_report(G.clean(input))
            if supply then return supply end
        end
        if G.combat and G.combat_preview(input) then
            local combat=G.combat(G.clean(input))
            if combat then return combat end
        end
        if G.field_preview(input) then
            return G.field_event(G.clean(input))
        end
        -- Earlier saves can hold a fully translated cancellation, including
        -- a reason from an older dictionary. Do not rewrite current notices.
        if G.cancellation and input:find('отмен',1,true) then
            local s=G.clean(input)
            if s:find(' отменяет задание «',1,true) or s:find('^Вы отменяете задание «')
               or s:find('^Задание «.-» отменено%. ') then
                local updated=G.cancellation(s)
                if updated~=s then return updated end
            end
        end
        return
    end
    local s=G.clean(input):gsub('^Вы ([a-z])','You %1')
    if s:find(' has been found',1,true) then
        s=s:gsub(', умер от голода%.',', starved to death.')
    end
    local event,n=s:match('^(.-[%.!%?]) [xX](%d+)$')
    if event then
        local ru=translate(event)
        if ru then return ru..' х'..n end
        if not event:find('[a-zA-Z]') then return event..' х'..n end
    end
    if full[s] then return full[s] end
    if s:find('^You have ') then
        local work=written_work(s)
        if work then return work end
    end
    local mounted=riding(s)
    if mounted then return mounted end
    local power=s:match('^You have learned the power "([^"]+)"!$')
    if power then return 'Вы освоили способность «'..(powers[power] or power)..'»!' end
    local scene=G.field_event(s)
    if scene then return scene end
    -- In an exchange the words after "but" describe the defender's move.
    -- The equipment parser would otherwise include them in the unit name.
    if G.adventure_strike and s:find('^You attack ') and s:find(' but ',1,true) then
        local hit=G.adventure_strike(s,false)
        if hit then return hit end
    end
    if G.inventory_report and (s:find('^You ') or s:find('^They ') or s:find('^She ') or s:find('^He ')) then
        local event=G.inventory_report(s,false)
        if event then return event end
    end
    -- The generic actor slot can't inflect a multiword office and keep
    -- its owner's name. Let the combat parser split them first.
    if G.combat and (s:find(' spotted sneaking around',1,true) or s:find(' no longer stunned',1,true)
        or s:find(' paralyzed',1,true) or s:find(' overcome the paralysis',1,true)) then
        local event=G.combat(s,false)
        if event then return event end
    end
    local fortress=G.fortress_report(s)
    if fortress then return fortress end
    if G.cancellation then
        local job=G.cancellation(s)
        if job then return job end
    end
    -- Generic slots can swallow the second limb, the launcher after a
    -- target or the substance of a cloud. Let combat try the complete
    -- sentence first. Its nil result still falls through to the templates.
    local grip=s:find(' unable to break the grip of ',1,true)
    local shot=s:find('^You shoot ') or s:find('^You finish nocking ') or s:find('^You finish loading ')
        or s:find(' shoots a glob of ',1,true) or s:find(' breathes a cloud of ',1,true)
        or s:find(' caught in a cloud of ',1,true) or s:find(' caught in a burst of ',1,true)
    local collision=s:find(' slams into ',1,true) or s:find(' slam into ',1,true)
    local victim=s:find(' has been drained of blood by ',1,true) or s:find(' has been murdered by ',1,true)
    local strike=s:find(' batters the ',1,true) or s:find(' convulses and retches',1,true)
    -- One unit in the combat log can require a plural verb in Russian.
    local guts=s:find('[Ff]loating guts') or s:find('[Пп]арящие потроха')
    if G.combat and (shot or grip or collision or victim or strike or guts or G.force_preview and G.force_preview(s)
        or s:find(' loses hold of ',1,true) or s:find(' lose hold of ',1,true)) then
        local event=G.combat(s)
        if event then return event end
    end
    -- Some headers end in a name rather than a fixed punctuation mark.
    for pass=1,2 do
        local family=pass==1 and s:sub(-1) or '}'
        for _,rule in ipairs(rules[family] or {}) do
            if s:find(rule.word,1,true) then
                local vals={s:match(rule.pat)}
                if #vals==#rule.keys then
                    local map={}
                    for i,k in ipairs(rule.keys) do map[k]=vals[i] end
                    local subject=rule.person and map.X and G.conversation_descriptor
                        and G.conversation_descriptor(map.X,1)
                    local ru=rule.dst:gsub('{([A-Z]):?([a-z]*)}',function(k,form)
                        if subject and k=='X' and form=='' then return subject end
                        return map[k] and convert(map[k],form,k) or nil
                    end)
                    return G.cap(ru)
                end
            end
        end
    end
    if G.combat then
        local event=G.combat(s)
        if event then return event end
    end
    -- The log may already have a Russian owner or limb. Only the wound
    -- parser can confirm the whole clause and choose the body part's case.
    if G.encounters and G.encounters.wound_text and
        (s:find(' is ',1,true) or s:find(' are ',1,true)
         or s:find(' has ',1,true) or s:find(' have ',1,true)) then
        local wound=G.encounters.wound_text(s,false)
        if wound and wound~=s then return wound end
    end
    -- Third-person actors introduced by an article also occur in combat.
    -- Keep those rules first when checking the additional item subjects.
    if G.inventory_report and (s:find('^The ') or s:find('^A ') or s:find('^An ')
        or s:find('^I ') or s:find('^We ')) then
        return G.inventory_report(s,false)
    end
end
G.translate_report=translate
-- The vanilla alert window has a separate line-to-event index used for zoom
-- actions. Reuse exactly the original rows, including their outside padding.
-- Never edit the original report record or extend the line index.
local memo={}
local function localize_box(id,box,width,starts)
    if not width or width<5 then memo[id]=nil return end
    local v=box.text
    local n=#v
    if n==0 then memo[id]=nil return end
    local function stamp()
        local k=n>2 and 1 or 0
        local l=n>3 and n-2 or n-1
        return width..'/'..n..'/'..v[0].value..'/'..v[k].value..'/'..v[l].value..'/'..v[n-1].value
    end
    if n>15 and memo[id]==stamp() then return end
    local i=0
    while i<n do
        if G.trim(v[i].value)=='' then
            i=i+1
        else
            local j=i
            local source={}
            repeat
                source[#source+1]=v[i].value
                i=i+1
            until i>=n or G.trim(v[i].value)=='' or (starts and i<#starts and starts[i])
            local ru=translate(table.concat(source,' '))
            if ru then
                local lines=G.wrap(ru,width)
                local last=i-1
                if starts and i<n and i<#starts and not starts[i] and G.trim(v[i].value)=='' then last=i end
                if #lines<=last-j+1 then
                    for k=j,last do v[k].value=lines[k-j+1] or '' end
                    i=last+1
                end
            end
        end
    end
    if n>15 then memo[id]=stamp() end
end
local function alerts(mi)
    local a=mi.announcement_alert
    if a.open then
        localize_box('window',a.alert_text,a.alert_width,a.zoom_line_is_start)
        localize_box('combat',a.uac_text,a.uac_width,a.uac_zoom_line_is_start)
        return true
    end
    memo.window,memo.combat=nil,nil
    if mi.hover_announcement_alert_width>0 or mi.hover_announcement_alert_button_width>0 then
        localize_box('hover',mi.hover_announcement_alert_text,mi.hover_announcement_alert_width)
        localize_box('button',mi.hover_announcement_alert_button_text,mi.hover_announcement_alert_button_width)
        return true
    end
    memo.hover,memo.button=nil,nil
end
return {translate_report=translate,alerts=alerts}
end

