-- Only edit text and its parallel colour string in an already typeset
-- information panel. No world objects or raw report strings are changed.
return function(G)
local cache={}
local function source(s)
    local result={}
    s=s:gsub('%[P%]',''):gsub('%[B%]',' ')
    for a in (s..'[C:0:0:0]'):gmatch('(.-)%[C:%d+:%d+:%d+%]') do
        a=G.clean(a)
        if a~='' then result[#result+1]=a end
    end
    return result
end
local final_intro={}
for _,description in pairs(G.d.species_intro or {}) do final_intro[description]=true end
local function polish(part,original,group,color,compact)
    if (group=='unit_health' or group=='personality') and part:find('[A-Za-z]') then
        local phrase=G.attribute_clause(part,group=='unit_health' and 'body' or 'mind')
        if phrase then return phrase end
    end
    if group=='unit_health' and G.d.species_intro then
        local caption=G.clean(part)
        if final_intro[caption] then return part end
        local intro=G.d.species_intro[caption]
        if intro then return intro end
    end
    if group=='unit_health' then
        local fixed=G.encounters.wound_text(part,compact)
        if fixed~=part then return fixed end
    end
    if part:find(' is ',1,true) then
        local text=G.person_intro((part:gsub('%.$','')))
        if text then return text..(part:match('%.$') or '') end
    end
    if group=='unit_health' then
        if color==71 then return G.looks_prose(part) end
        return (part:gsub('^но он ','но '):gsub('^но она ','но '):gsub('^но оно ','но '))
    end
    if group~='personality' then return part end
    -- A fulfilled dream can come through as a complete colour run after
    -- the game has already translated either half (X19711-29).
    if part:find(', и эта мечта исполнилась',1,true) or part:find(' мечта сбылась',1,true)
            or part:find(', and this dream was realized',1,true) then
        local res=G.sheet_traits(part)
        if res and res~=part and not res:find('[A-Za-z{}%[%]]') then return res end
    end
    if original and (original:find('^Like others in ') or original:find(' personally ',1,true)) then
        local sex=(original:find('in her culture',1,true) or original:find('^She ')) and 0 or 1
        local res=G.sheet_traits(original,sex)
        if res and res~='' and not res:find('[A-Za-z{}%[%]]') and #res>#part*0.4 then return res end
    end
    if color==71 and (part:find('^Он ') or part:find('^Она ') or part:find('^Оно ')) then
        return G.traits_prose(part)
    end
    return part
end
local function fits(words,n,w)
    local rows={}
    local l=0
    local j=1
    for i,word in ipairs(words) do
        if #word.s>w then return end
        if l>0 and l+1+#word.s>w then
            rows[#rows+1]={j,i-1}
            l=0 j=i
        end
        l=l+(l>0 and 1 or 0)+#word.s
    end
    if j<=#words then rows[#rows+1]={j,#words} end
    if #rows<=n then return rows end
end
-- The Overview splits the current thought before the individual lines reach
-- the hook. Re-read the complete quote and reflow only the existing text rows.
local compact={
    ['I was close to a waterfall.']='Рядом был водопад.',
    ['I was in a snow storm.']='Меня застала метель.',
    ['I slept on the floor.']='Ночёвка на полу.',
    ['I slept on a rough cave floor.']='Сон на неровном полу пещеры.',
    ['I have entered the nobility.']='Меня возвели в дворянство.',
    ['I drank foul water.']='Вода была мерзкой на вкус.',
    ['I drank water without a well.']='Вода была не из колодца.',
}
local function part(s,short)
    if not s:find('[A-Za-z]') then return s end
    if short and compact[s] then return compact[s] end
    local text=G.quotes[s]
    if text and not text:find('[A-Za-z{}%[%]|]') then return text end
    local name=s:match('^I have fallen for ([^%.!?"]+)%.$')
    if name and G.trim(name)~='' then
        local pattern=short and 'В моём сердце — {X}.' or G.quotes['I have fallen for {X}.']
        if pattern then return (pattern:gsub('{X}',function() return name end)) end
    end
end
local function wrap_quote(raw,n,short)
    local body=raw:match('^"([^"]+)"$')
    if not body or not body:find('[A-Za-z]') or body:find('[\r\n\t{}%[%]|]') then return end
    local single=part(body,short)
    local parts={}
    if single then parts[1]=single else
        local i=1
        while i<=#body do
            local a,b=body:find('[%.!?]+ +',i)
            local sentence=G.trim(body:sub(i,b or -1))
            local translated=part(sentence,short)
            if not translated then return end
            parts[#parts+1]=translated
            if not a then break end
            i=b+1
        end
    end
    local words,lines={},{}
    local text='"'..table.concat(parts,' ')..'"'
    for s in text:gmatch('[^ \t\r\n]+') do words[#words+1]={s=s} end
    local ranges=fits(words,n,53)
    if not ranges then
        if not short then return wrap_quote(raw,n,true) end
        return
    end
    for j,r in ipairs(ranges) do
        local row={}
        for i=r[1],r[2] do row[#row+1]=words[i].s end
        lines[j]=table.concat(row,' ')
    end
    return lines
end
local function show_quote(v)
    local raw=v.raw_current_thought
    if not raw or raw=='' or not v.current_thought then return end
    local list=v.current_thought.text
    if not list or #list==0 then return end
    local memo=cache.quote
    if not memo or memo.raw~=raw or memo.n~=#list then
        memo={raw=raw,n=#list,rows=wrap_quote(raw,#list)}
        cache.quote=memo
    end
    if memo.rows then
        for i,q in ipairs(list) do
            local value=memo.rows[i+1] or ''
            if q.value~=value then q.value=value end
        end
    end
end
local function fill(words,n,w)
    local rows=fits(words,n,w)
    if not rows then return end
    -- Keep the game-owned vector at the same length, even when removing
    -- repetitions has made the paragraph shorter. Balance its line breaks.
    if #rows<n and n>2 then
        local lo=math.max(10,math.floor(w*0.68))
        local hi=w-1
        while lo<=hi do
            local width=math.floor((lo+hi)/2)
            local opt=fits(words,n,width)
            if opt then rows=opt hi=width-1 else lo=width+1 end
        end
    end
    local out={}
    for j=1,n do
        local row=rows[j]
        local t,c={},{}
        if row then
            for i=row[1],row[2] do
                local word=words[i]
                local str=word.s
                if i~=row[1] then str=' '..str end
                t[#t+1]=str
                c[#c+1]=string.rep(word.c,#str)
            end
        end
        out[j]={text=table.concat(t),color=table.concat(c)}
    end
    return out
end
-- Some short native thoughts omit either the emotion or the reason. Match
-- the complete visible clause only. Leave other English clauses untouched.
local incomplete={
    ['when caught in the rain.']={'','{попал|попала|попало} под дождь.'},
    ['when starving.']={'','голодает.'},
    ['grieves when caught in the rain.']={'горюет,','попав под дождь.'},
    ['panics when caught in the rain.']={'паникует,','попав под дождь.'},
    ['rages when caught in the rain.']={'приходит в ярость,','попав под дождь.'},
    ['is angry.']={'сердится.',''},
    ['is frustrated.']={'{раздосадован|раздосадована|раздосадовано}.',''},
    ['feels anxious.']={'тревожится.',''},
    ['feels happy.']={'{счастлив|счастлива|счастливо}.',''},
    ['feels happy after eating.']={'{счастлив|счастлива|счастливо}','после еды.'},
}
local pronoun={He=1,She=2,It=3}
local function brief_thought(text)
    local p,words=G.clean(text):match('^(%a+) (.+)$')
    local form=pronoun[p]
    local pair=incomplete[words]
    if not form or not pair then return end
    local actor=({'Он','Она','Оно'})[form]
    local feeling,reason=G.render(pair[1],form),G.render(pair[2],form)
    return G.clean(actor..' '..feeling..' '..reason),actor,feeling,reason
end
-- The first thought can be rebuilt after the update tick. Only repaint a
-- complete line matching the current unit's original text.
local function thought_refresh(v,w,h,text,paint,overview)
    if not v.open or w<114 or #v.viewing_unid~=1 then return end
    local x,y=w-(overview and 97 or 96),overview and 47 or 20
    if y>=h-4 or not v.raw_thought_str or #v.raw_thought_str==0 then return end
    local original=v.raw_thought_str[0] and v.raw_thought_str[0].value
    if not original or not (original:find('when caught in the rain.',1,true) or
        original:find('when starving.',1,true)) then return end
    if not text(x,y,1):find('^[HSI]$') then return end
    local pieces=source(original)
    local s=G.clean(table.concat(pieces,' '))
    local ru,actor,feeling,reason=brief_thought(s)
    if not ru or #ru>54 then return end
    local old=text(x,y,54):gsub(' +$','')
    if G.clean(old)~=s then return end
    if feeling=='' then paint(x,y,old,ru) return end
    -- For "He panics when caught in the rain." DF colours only the
    -- emotion. Copy that colour first, while its original tile is intact.
    if #pieces~=3 or reason=='' or pieces[3]~='when caught in the rain.' then return end
    local pos=old:find(pieces[2],1,true)
    if not pos or G.trim(old:sub(1,pos-1))~=pieces[1] then return end
    local middle=' '..feeling
    local finish=#actor+#middle
    paint(x+#actor,y,old:sub(#actor+1,finish),middle,x+pos-1,y)
    paint(x+finish,y,old:sub(finish+1),' '..reason,x,y)
    paint(x,y,old:sub(1,#actor),actor)
end
local function process(group,raw,lines,width)
    local src=source(raw)
    local piece=0
    local start=1
    local changed=false
    local result={}
    for j,q in ipairs(lines) do result[j]=q end
    while start<=#lines do
        if lines[start].text=='' then start=start+1 else
            local finish=start
            local runs={}
            local last
            while finish<=#lines do
                local l=lines[finish]
                if #l.text==0 then break end
                if #l.text~=#l.color then return end
                if last then last.s=last.s..' ' end
                for i=1,#l.text do
                    local col=l.color:sub(i,i)
                    if not last or col~=last.c then
                        last={s='',c=col}
                        runs[#runs+1]=last
                    end
                    last.s=last.s..l.text:sub(i,i)
                end
                finish=finish+1
            end
            local words={}
            local edit=false
            if group=='thought' and (#runs==3 or #runs==1) then
                local line={}
                for _,r in ipairs(runs) do line[#line+1]=G.trim(r.s) end
                local text=table.concat(line,' ')
                local whole,a,b,c=G.encounters.skill_thought(text)
                if not whole then whole,a,b,c=brief_thought(text) end
                if whole then
                    if #runs==3 then runs[1].s,runs[2].s,runs[3].s=a,b,c
                    else runs[1].s=whole end
                    edit=true
                end
            end
            local first_piece=piece
            for _,r in ipairs(runs) do
                local clean=G.trim(r.s)
                if #clean>0 then
                    piece=piece+1
                    local new=polish(clean,src[piece],group,string.byte(r.c))
                    if new~=clean then edit=true end
                    for word in new:gmatch('[^ \t\n\r]+') do words[#words+1]={s=word,c=r.c} end
                end
            end
            if edit and #words>0 then
                local rows=fill(words,finish-start,width)
                if not rows and group=='unit_health' then
                    local brief={}
                    local pos=first_piece
                    for _,r in ipairs(runs) do
                        local clean=G.trim(r.s)
                        if #clean>0 then
                            pos=pos+1
                            local new=polish(clean,src[pos],group,string.byte(r.c),true)
                            for word in new:gmatch('[^ \t\n\r]+') do brief[#brief+1]={s=word,c=r.c} end
                        end
                    end
                    rows=fill(brief,finish-start,width)
                end
                if rows then
                    for j,row in ipairs(rows) do result[start+j-1]=row end
                    changed=true
                end
            end
            start=finish
        end
    end
    if changed then return result end
end
local function show_box(kind,index,box,s)
    local n=#box.line
    if n<1 or box.width<15 then return end
    local cache_id=kind..index
    local memo=cache[cache_id]
    local first=box.line[0].text
    local last=box.line[n-1].text
    local mid=box.line[math.floor(n/2)].text
    if memo and memo.box==box and memo.n==n and memo.w==box.width and memo.raw==s
        and memo.first==first and memo.last==last and memo.mid==mid then return end
    local rows={}
    for j,v in ipairs(box.line) do rows[j+1]={text=v.text,color=v.color} end
    local updated=process(kind,s,rows,box.width)
    if updated then
        for j,r in ipairs(updated) do
            local v=box.line[j-1]
            if v.text~=r.text then v.color=r.color v.text=r.text end
        end
    end
    cache[cache_id]={raw=s,n=n,w=box.width,box=box,first=box.line[0].text,last=box.line[n-1].text,mid=box.line[math.floor(n/2)].text}
end
local function show(v)
    if not v.open or #v.viewing_unid==0 then return end
    show_quote(v)
    local thoughts,original=v.thought_box,v.raw_thought_str
    if thoughts and original and #thoughts>0 and #thoughts==#original then
        for i,box in ipairs(thoughts) do
            local src=original[i] and original[i].value
            if box and src and (src:find('upon improving ',1,true) or src:find('upon mastering ',1,true)
                or src:find('when caught in the rain.',1,true) or src:find('when starving.',1,true)
                or src:find('after eating .',1,true) or src:match('%[C:%d+:%d+:%d+%]%.$')) then
                show_box('thought',i,box,src)
            end
        end
    end
    for _,kind in ipairs({'unit_health','personality'}) do
        local list=v[kind..'_box']
        local raw=v[kind..'_raw_str']
        if #list>0 and #list==#raw and #list<75 then
            for i,box in ipairs(list) do
                if box and raw[i] and #raw[i].value>0 then
                    local s=raw[i].value
                    if (kind~='unit_health' or v.unit_health_active_tab==4) and (kind~='personality' or v.personality_active_tab<=1) then
                        show_box(kind,i,box,s)
                    end
                end
            end
        end
    end
end
return {sheet_show=show,sheet_thought_refresh=thought_refresh,sheet_quote=wrap_quote,sheet_process=process,sheet_clear=function() cache={} end}
end

