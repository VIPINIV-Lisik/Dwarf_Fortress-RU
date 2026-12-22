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
local function polish(part,original,group,color)
    if group=='unit_health' then
        if color==71 then return G.looks_prose(part) end
        return (part:gsub('^но он ','но '):gsub('^но она ','но '):gsub('^но оно ','но '))
    end
    if group~='personality' then return part end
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
return {sheet_show=show,sheet_process=process,sheet_clear=function() cache={} end}
end

