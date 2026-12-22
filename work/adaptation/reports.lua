-- Compact report grammar, shared by the adventure log and the fortress UI.
-- Source reports stay intact for links, event logic and saved history.
return function(G)
local full,rules={},{}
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
            family[#family+1]={pat='^'..pattern..'$',word=anchor,dst=translation,keys=slots,len=#source}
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
    if s:find('[a-zA-Z]') then
        if role=='X' and G.report_actor then s=G.report_actor(s)
        elseif G.thing then s=G.thing(s) end
    end
    local idx=cases[form]
    if idx then
        local v=G.inflect(s,idx)
        if idx==4 and v==s and G.place and not s:find('[A-Za-z]') then return G.place(s,true) end
        return v
    end
    return s
end
local function translate(input)
    if not input then return end
    if not input:find('[A-Za-z]') then
        if G.combat and (input:find('^Сила удара ') or input:find(' теряет захват ',1,true)) then
            return G.combat(G.clean(input))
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
    if G.cancellation then
        local job=G.cancellation(s)
        if job then return job end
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
                    local ru=rule.dst:gsub('{([A-Z]):?([a-z]*)}',function(k,form)
                        return map[k] and convert(map[k],form,k) or nil
                    end)
                    return G.cap(ru)
                end
            end
        end
    end
    if G.combat then return G.combat(s) end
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

