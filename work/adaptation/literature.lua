-- Saved English titles have a literal frame and one noun phrase. Both can
-- contain articles or conjunctions. Resolve the whole phrase before inflection.
return function(G)
local cases={nomn=1,gent=2,datv=3,accs=4,ablt=5,loct=6}
local function strip(s)
    return (s:gsub('^[Tt]he ',''))
end
local function subject_key(s)
    return (strip(s):gsub(' the ',' '))
end
local topics,short={},{}
local f=assert(io.open('df-ru/adaptation/topics.tsv','rb'))
for l in f:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    local word=table.remove(x,1)
    assert(#x==7,word)
    topics[word]=x
    short[subject_key(word)]=x
    short[G.cap(x[1])]=x
end
f:close()

local rules={}
for en,entry in pairs(G.terms.titles) do
    local left,right=strip(en):gsub('^An? ',''):match('^(.-){1}(.-)$')
    assert(left and cases[entry[1]] and (left~='' or right~=''),en)
    rules[#rules+1]={pre=left,post=right,number=cases[entry[1]],target=entry[2],english=en}
end
-- Specific frames beat shorter ones, e.g. "A Brief History" and "History".
table.sort(rules,function(a,b)
    if #a.english==#b.english then return a.english<b.english end
    return #a.english>#b.english
end)
local function fill(ru,word)
    if word:find('^[аоиуэАОИУЭ]') then
        ru=ru:gsub('^О {1}','Об {1}'):gsub(' о {1}',' об {1}')
    end
    if word:find('^з[вн]') or word:find('^с[лмптвк]') then
        ru=ru:gsub(' с {1}',' со {1}')
    end
    if word:find('^в[сртл]') or word:find('^фл') then ru=ru:gsub(' в {1}',' во {1}') end
    return G.cap((ru:gsub('{1}',function() return word end)))
end
function G.literature(nouns,names,stems,adjs,unit)
    local function subject(s,n,describe)
        s=strip(s)
        local phrase=topics[s] or short[subject_key(s)]
        if phrase then return phrase[n],({m=1,f=2,n=3,p=4})[phrase[7]] end
        local v=nouns[s]
        local value=v and v[1] or names[s] and G.uncap(names[s])
        if not value then
            local label,sex,gender=G.book_subject(s,n,describe)
            return label,gender or (sex==0 and 2 or sex==1 and 1 or nil)
        end
        if n==1 then
            local entry=v or nouns[G.cap(value)]
            return value,entry and entry[3] or G.gender[value] or (value:find('[иы]$') and 4 or nil)
        end
        if n==2 and v and v[2]~='' then return v[2] end
        if G.cases[value] then return G.inflect(value,n) end
        local form=G.inflect(value,n)
        if form~=value or (n==4 and not value:match('[ая]$')) then return form end
        if n==2 then return G.gen(value) end
    end
    local function translate(s)
        local plain=strip(s):gsub('^An? ','')
        if topics[plain] then return G.cap(topics[plain][1]) end
        if #plain>228 then return end
        if not plain:find(' ',1,true) then
            if not names[plain] then return G.book_subject(plain,1) end
            return
        end
        for _,r in ipairs(rules) do
            local a,b=#r.pre,#r.post
            if #plain>a+b and plain:sub(1,a)==r.pre and (b==0 or plain:sub(-b)==r.post) then
                local raw=plain:sub(a+1,#plain-b)
                local value,gender=subject(raw,r.number,r.target:find('^Подвёл ли нас '))
                if value then
                    local target=r.target
                    if gender and target:find('^Подвёл ли нас ') then
                        target=target:gsub('^Подвёл ',({'Подвёл ','Подвела ','Подвело ','Подвели '})[gender])
                    end
                    return fill(target,value)
                end
            end
        end
        -- Descriptive titles and bare names can refer to a particular
        -- historical figure, including a name that also occurs as a noun.
        local full=G.book_subject(plain,1)
        if full then return full end
        local who=plain:match('^It Must Have Been (.+)$')
        if who then
            local person,sex=G.book_subject(who,1)
            if person and sex then return 'Должно быть, это '..(sex==0 and 'была ' or 'был ')..person end
        end
        local adj,person=plain:match('^([^ ]+) (.+)$')
        if adjs[adj] and person then
            local name,sex=G.book_subject(person,1)
            if name and sex then return G.cap(adjs[adj][sex==0 and 2 or 1])..' '..name end
        end
        local a,b=plain:match('^(.+) and (.+)$')
        if a then
            local l,r=G.book_subject(a,1),G.book_subject(b,1)
            if l or r then
                local x,y=l or unit(strip(a)),r or unit(strip(b))
                if x and y and not (x..y):find('[a-zA-Z]') then return G.cap(x)..' и '..y end
            end
        end
    end
    return translate,topics
end
end
