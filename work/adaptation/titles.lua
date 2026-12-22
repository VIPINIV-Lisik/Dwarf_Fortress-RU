-- Interpret generated titles as phrases, retaining invented proper names.
return function(G)
local nouns,adjs,names={},{},{}
local sex={m=1,f=2,n=3,p=4}
local f=assert(io.open('df-ru/adaptation/bookforms.tsv','rb'))
for l in f:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if x[1]=='N' then
        local n={x[3],x[4],sex[x[5]] or 1}
        nouns[x[2]]=n
        nouns[G.cap(x[3])]=nouns[G.cap(x[3])] or n
    elseif x[1]=='A' then
        adjs[x[2]]={x[3],x[4],x[5],x[6]}
    end
end
f:close()
f=assert(io.open('df-ru/adaptation/bookwords.tsv','rb'))
for l in f:lines() do
    local x,y=l:match('^([^\t]+)\t([^\r\n]+)')
    if x then names[x]=y end
end
f:close()
local pron={
    She='И она пела',He='И он пел',They='И они пели',We='И мы пели',
    You='И вы пели',It='И оно пело',I='И я пою',
}
local subjects={
    Wise={'мудрецы',true},Sands={'пески',true},Wind={'ветер'},Dirt={'земля'},
    Past={'прошлое'},Future={'будущее'},Day={'день'},Night={'ночь'},Time={'время'},
    Fool={'глупец'},Sea={'море'},It={'оно'},Nobody={'никто',false,true},Nothing={'ничто',false,true},
    Earth={'земля'},Sun={'солнце'},Moon={'луна'},Rain={'дождь'},Stars={'звёзды',true},
}
local actions={
    ['Will Tell']={'расскажет','расскажут'},['Can Say']={'может сказать','могут сказать'},
    ['Mourn']={'скорбит','скорбят'},['Laugh']={'смеётся','смеются'},
    ['Know']={'знает','знают'},['Weep']={'плачет','плачут'},['Foretell']={'предрекает','предрекают'},
}
local mood={Then='тогда',Only='только',Suddenly='вдруг',Surely='наверняка',Slowly='медленно'}
local endings={['In The Beginning']='вначале',['In The End']='под конец',There='там',Afterward='потом',Here='здесь'}
local function verse(s)
    local prefix=s:match('^([A-Za-z]+) ')
    local intro=mood[prefix]
    if intro then s=s:sub(#prefix+2) else intro='' end
    s=s:gsub('^The ','')
    local subj,verb=s:match('^([A-Z][a-z]+) (.+)$')
    if not subjects[subj] then return end
    local adverb=''
    for k,v in pairs(endings) do
        if verb:sub(-#k-1)==' '..k then adverb=v verb=verb:sub(1,-#k-2) break end
    end
    local act=actions[verb] or actions[verb:gsub('s$','')]
    if not act then return end
    local n=subjects[subj]
    local pred=act[n[2] and 2 or 1]
    if n[3] then pred='не '..pred end
    if adverb=='там' or adverb=='здесь' then
        if intro=='' then intro=adverb else intro=adverb..' '..intro end
        adverb=''
    end
    return G.cap(G.clean(intro..' '..n[1]..' '..pred..' '..adverb))
end
local function unit(w)
    w=w:gsub('^[Tt]he ','')
    local entry=nouns[w]
    if entry then return entry[1],entry[3],entry[2] end
    local a,b=w:match('^([^ ]+) ([^ ]+)$')
    if a and b then
        local adj,n
        if adjs[a] and not adjs[b] or (adjs[a] and nouns[b]) then adj,n=adjs[a],b
        elseif adjs[b] then adj,n=adjs[b],a end
        if adj then
            local head=nouns[n]
            local h=head and head[1] or G.uncap(names[n] or n)
            local g=head and head[3] or G.gender[h] or (h:match('[ыи]$') and 4 or h:match('[ая]$') and 2 or h:match('[ое]$') and 3 or 1)
            return adj[g]..' '..h,g
        end
    end
    local u=names[w]
    if u then
        local v=G.uncap(u)
        return v,G.gender[v] or 1
    end
    local v=G.uncap(w)
    if not v:find('[A-Za-z]') and #G.words(v,' ')==1 then
        return v,G.gender[v] or (v:match('[ыи]$') and 4 or v:match('[ая]$') and 2 or v:match('[ое]$') and 3 or 1)
    end
end
-- A procedural office name is quoted in biographies and repeated in the
-- affiliation list. The noun supplies the adjective's gender and number.
local sacred={'священный','священная','священное','священные'}
function G.legend_office(raw)
    if G.d.office[raw] then return G.d.office[raw] end
    if raw=='master' then return 'владыка' end
    local suffix=raw:match('^[Hh]oly (.+)$') or raw:match('^священный (.+)$')
    if suffix then
        local key=suffix:gsub('([^ ]+)',function(w) return G.cap(w) end)
        local entry=nouns[key]
        if entry then return sacred[entry[3]]..' '..entry[1] end
        local n,g=unit(key)
        if n and g and not n:find('[a-zA-Z]') then return sacred[g]..' '..n end
    end
    return raw
end
local function phrase(s)
    local v=verse(s)
    if v then return v end
    local n=unit(s)
    if n then return G.cap(n) end
    local x,y=s:match('^(.+) и (.+)$')
    if x and y then
        local a=unit(x)
        local b=unit(y)
        if a and b then return G.cap(a)..' и '..b end
    end
end
local function title(s)
    if s=='Вопросы. труде' or s=='Вопросы. Труде' then return 'Вопросы о труде' end
    local original=s
    s=G.trim(s):gsub('^[Tt]he ',''):gsub(' [Tt]he ',' '):gsub('«[Tt]he ','«')
    local q=s:match('^Подвергни сомнению: (.+)$')
    if q then
        local n=unit(q)
        if n then return G.cap(n)..' под сомнением' end
    end
    q=s:match('^Всё начинается так: (.+)$')
    if q then
        local n,g,gen=unit(q)
        if gen and #gen>0 then return 'Всё начинается с '..gen end
    end
    q=s:match('^Целый мир: (.+)$')
    if q then
        local n,g,gen=unit(q)
        if gen and #gen>0 then return 'Целый мир '..gen end
    end
    q=s:match('^Комментарии%. (.+)$')
    if q then
        local n=unit(q)
        if n then return G.cap(n)..'. Комментарии' end
    end
    local a,b=s:match('^И ([A-Za-z]+) пели: [«"](.-)![»"]$')
    if a and pron[a] then return pron[a]..': «'..(phrase(b) or b)..'!»' end
    local src=s:match('^Мой друг (.+)$')
    if src then
        local n,g=unit(src)
        if n then return ({'Мой друг — ','Моя подруга — ','Мой друг — ','Мои друзья — '})[g]..n end
    end
    src=s:match('^Должно быть, это был (.+)$')
    if src then
        local n,g=unit(src)
        if n then return 'Должно быть, это '..({'был ','была ','было ','были '})[g]..n end
    end
    src=s:match('^Рождение: (.+)$')
    if src then
        local n,g,gen=unit(src)
        if gen and #gen>0 then return 'Рождение '..gen end
    end
    src=s:match('^Закат над (.+)$')
    if src then
        local n,g=unit(src)
        if n then
            local form=G.inflect(n,5)
            if form~=n then return 'Закат над '..form end
            return 'На закате — '..n
        end
    end
    src=s:match('^Мы видим: (.+)$')
    if src then local n=unit(src) if n then return 'Перед нами — '..n end end
    src=s:match('^Подвёл ли нас (.+)%?$')
    if src then
        local n,g=unit(src)
        if n then return ({'Подвёл','Подвела','Подвело','Подвели'})[g]..' ли нас '..n..'?' end
    end
    src=s:match('^Дайте мне (.+)$')
    if src then
        local n,g,gen=unit(src)
        if n then return 'Дайте мне '..(gen and (n=='гоблин' or n=='дварф' or n=='эльф' or n=='человек') and gen or G.place(n,true)) end
    end
    if s:find('— всегда вперёд',1,true) or s:find(', и ничего более',1,true) then
        local name,tail=s:match('^([^,]+)(, и ничего более)$')
        if not name then name,tail=s:match('^(.-)( — всегда вперёд)$') end
        if name then return (phrase(name) or name)..tail end
    end
    local full=verse(original) or phrase(s)
    if full and not full:find('[A-Za-z]') then return full end
    local start,rest=original:match('^(.+): (.+)$')
    if start then
        local v=verse(rest)
        if v then return (phrase(start) or start)..'. '..v end
    end
    s=s:gsub('([A-Z][a-z]+ [A-Z][a-z]+)',names)
    s=s:gsub('([A-Z][a-z]+)',names)
    s=s:gsub('«([^»]-)«([^»]-)»»','«%1"%2"»')
    return s
end
G.booktitle=title
return {booktitle=title}
end

