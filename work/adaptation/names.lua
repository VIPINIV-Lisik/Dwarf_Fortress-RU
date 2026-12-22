-- Inflect the heads of generated names. Preserve inherited genitives and epithets.
return function(G)
local ends={}
local forms={}
local singular,plural={},{}
local unusual={
 ['дитя']='дитяти',['дитё']='дитяти',['гарпия']='гарпии',['зверь']='зверя',
 ['титан']='титана',['чудище']='чудища',['чудовище']='чудовища',['громила']='громилы',
 ['призрак']='призрака',['ухо']='уха',['боец']='бойца',['козёл']='козла',
 ['козел']='козла',['бык']='быка',['пёс']='пса',['пес']='пса',['бобр']='бобра',
 ['собака']='собаки',['существо']='существа',['огонь']='огня',['лёд']='льда',
 ['кровь']='крови',['лошадь']='лошади',['моль']='моли',['медведь']='медведя',
 ['матерь']='матери',['дочь']='дочери',['отец']='отца',['мать']='матери',
 ['солнце']='солнца',['человек']='человека',['демон']='демона',['ад']='ада',
 ['дракон']='дракона',['вошь']='вши',['горец']='горца',['камень']='камня',
 ['барсук']='барсука',['король']='короля',['рожь']='ржи',['осёл']='осла',
 ['гоблин']='гоблина',['дварф']='дварфа',['гусь']='гуся',['свинья']='свиньи',
}
local f=assert(io.open('df-ru/words.txt','rb'))
for l in f:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    for _,i in ipairs({7,11}) do
        local base=x[i]
        if base and (base:find('ся$') or base:find(' ',1,true)) then
            G.register_modifier({x[i],x[i+1],x[i+2],x[i+3]})
        end
    end
    if x[1] and x[1]~='' and x[2] and x[2]~='' then
        local v=x[1]
        forms[v]=x[2]
        if x[5]=='p' then plural[v]=true else singular[v]=true end
        if x[3]~='' then plural[x[3]]=true end
        if x[3]~='' and x[4]~='' and not forms[x[3]] then forms[x[3]]=x[4] end
        if #v>=4 then
            local tail=v:sub(-1)
            local lst=ends[tail] or {}
            lst[#lst+1]={v,x[2]}
            ends[tail]=lst
        end
    end
end
f:close()
for _,ls in pairs(ends) do table.sort(ls,function(a,b) return #a[1]>#b[1] end) end
local function like(old,s)
    if G.cap(old)==old and G.uncap(old)~=old then return G.cap(s) end
    return s
end
local function adj(w,acc)
    local last=w:sub(-2)
    local stem=w:sub(1,-3)
    if last=='ая' then return stem..(acc and 'ую' or ('жчшщ'):find(stem:sub(-1),1,true) and 'ей' or 'ой') end
    if last=='яя' then return stem..(acc and 'юю' or 'ей') end
    if last=='ое' or last=='ый' or last=='ой' then return acc and w or stem..'ого' end
    if last=='ее' or last=='ий' then return acc and w or stem..(('кгх'):find(stem:sub(-1),1,true) and 'ого' or 'его') end
    if last=='ые' then return acc and w or stem..'ых' end
    if last=='ие' then return acc and w or stem..'их' end
end
local function main(w,acc)
    if #w<2 or w:find('[A-Za-z0-9]') then return w end
    local k=G.lower(w)
    local s
    if not acc then
        s=unusual[k] or forms[k] or (G.cases[k] and G.cases[k][2])
        if not s then
            for _,p in ipairs(ends[k:sub(-1)] or {}) do
                if k:sub(-#p[1])==p[1] then s=k:sub(1,-#p[1]-1)..p[2] break end
            end
        end
    end
    if not s then
        local last=k:sub(-1)
        local before=k:sub(1,-2)
        if last=='а' then s=before..(acc and 'у' or ('кхгжчшщ'):find(before:sub(-1),1,true) and 'и' or 'ы')
        elseif last=='я' then s=before..(acc and 'ю' or 'и')
        elseif acc then return w
        elseif last=='й' or last=='е' then s=before..'я'
        elseif last=='о' then s=before..'а'
        elseif last=='ь' then s=before..((k:sub(-3)=='сть' or k:sub(-3)=='знь') and 'и' or 'я')
        elseif ('бвгджзклмнпрстфхцчшщ'):find(last,1,true) then s=k..'а' end
    end
    return s and like(w,s) or w
end
-- A generated collective name can be singular ("Братство ...") or
-- plural ("Советы ..."). A following genitive names a different group.
function G.plural_group(s)
    local head=G.lower(s):match('^[«"]?([^ «»,%."]+)')
    if not head then return false end
    local special=G.special_adj[G.lower(G.name_words(s)[1] or '')]
    if special then return special[1]=='p' end
    if singular[head] and not plural[head] then return false end
    if plural[head] and not singular[head] then return true end
    if head:find('ые$') or head:find('ие$') then return true end
    local second=head:match('.+%-([^%-]+)$')
    return second~=nil and plural[second]==true and not singular[second]
end
function G.place(s,acc)
    local full=G.cases[s] or G.cases[G.lower(s)]
    if full then return like(s,full[acc and 4 or 2]) end
    local head=true
    local words=G.name_words(s)
    for i,w in ipairs(words) do
        if head and w~='' then
            local form=G.special_adj[G.lower(w)] or (#words==1 and G.modifier[G.lower(w)])
            local prop=form and G.source_caps(w,form[acc and 5 or 3]) or (i<#words and adj(w,acc))
            if prop then words[i]=prop else words[i]=main(w,acc) head=false end
        elseif w=='и' then head=true end
    end
    return table.concat(words,' ')
end
function G.gen(w) return G.place(w) end
return {}
end

