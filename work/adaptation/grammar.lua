-- Grammar and dictionaries. All strings below are stored in the game's one-byte font.
local G = {d={}, adj={}, cases={}, modifier={}, gender={}, pron={}, seen={}}
local lo='абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
local hi='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
local up,down={},{}
for i=1,#lo do
    up[lo:sub(i,i)] = hi:sub(i,i)
    down[hi:sub(i,i)] = lo:sub(i,i)
end
function G.cap(s)
    return (s:gsub('^([ \t\r\n]*)(.)', function(a,b) return a .. (up[b] or (b:match('[a-z]') and b:upper()) or b) end))
end
function G.uncap(s)
    return (s:gsub('^([ \t\r\n]*)(.)', function(a,b) return a .. (down[b] or (b:match('[A-Z]') and b:lower()) or b) end))
end
function G.lower(s)
    return (s:gsub('[A-Z]',string.lower):gsub('.',down))
end
function G.trim(s)
    return (s:gsub('^[ \t\r\n]+',''):gsub('[ \t\r\n]+$',''))
end
function G.clean(s)
    return G.trim((s:gsub('[ \t\r\n]+',' '):gsub(' +([%.,!%?:])','%1')))
end
function G.words(s,sep)
    local r={}
    for v in (s..sep):gmatch('(.-)'..sep) do r[#r+1]=v end
    return r
end
function G.list(items)
    local n=#items
    if n==0 then return '' end
    if n==1 then return items[1] end
    return table.concat(items,', ',1,n-1)..' и '..items[n]
end
-- The same term can be an adjective on a weapon and a noun in a myth.
-- Select the latter only inside a list of divine spheres.
local with_o={['смертью']=true,['снами']=true,['славой']=true,['свободой']=true,
    ['справедливостью']=true,['светом']=true,['страданием']=true,['звёздами']=true,['слухами']=true}
function G.spheres(s,inst)
    local src=G.trim(s):gsub('%.+$',''):gsub(', and ',', '):gsub(' and ',', '):gsub(' и ',', ')
    local terms=G.words(src,', ')
    local d=inst and G.d.sph_i or G.d.sph_n
    local forms={}
    for _,v in ipairs(terms) do
        local name=G.trim(v):gsub('^[Tt]he ','')
        local key=G.lower(name)
        forms[#forms+1]=d[key] or name
    end
    local out=G.list(forms)
    if inst and out~='' then out=(with_o[forms[1]] and 'со ' or 'с ')..out end
    return out
end
function G.detect(s,sex)
    if s:match('^She ') or s:match('^Her ') then return 2 end
    if s:match('^He ') or s:match('^His ') then return 1 end
    if s:match('^It ') or s:match('^Its ') then return 3 end
    return sex==0 and 2 or sex==1 and 1 or 3
end
local keys={m=1,f=2,n=3,p=4}
local want={coin_action=true,coin_pose=true,coin_shape=true,item_tint=true,item_dye=true,stain_species=true,
    species_intro=true,species_brief=true,app=true,bp=true,facet=true,skill=true,value=true,mact=true,job=true,reason=true,shift=true,mind=true,pref=true,coll=true,chin=true,death=true,wound=true,body=true,conflict=true,has=true,cverb=true,cverb2=true,app_post=true,injury=true,when=true,whenl=true,feat=true,dream=true,app_have=true,mod=true,dispute=true,story=true,sph=true}
want.num=true
want.former_action=true
want.buildru=true
want.ordf=true
want.chapter=true
want.office=true
want.profession=true
want.peoples=true
want.harvest=true
want.harvest_unit=true
want.natural_m=true
want.natural_f=true
want.natural_n=true
want.natural_unit=true
want.gem_pair=true
want.gem_shape=true
want.ages=true
want.terrain=true
want.era_beast=true
want.sph_n=true
want.sph_i=true
want.emo_feels=true
want.emo_is=true
function G.load(path)
    local inp=assert(io.open(path,'rb'))
    G.quotes={}
    for line in inp:lines() do
        local kind=line:sub(1,1)
        if kind=='T' then
            -- Whole sentences only. First entry wins, as in the hook.
            local source,target=line:match('^T\t([A-Z][^\t]+[.!?])\t([^\t\r]+)\r?$')
            if source and not G.quotes[source] then G.quotes[source]=target end
        elseif kind=='D' or kind=='R' or kind=='A' or kind=='C' or kind=='N' then
            local x=G.words(line:gsub('\r$',''),'\t')
            if kind=='D' and want[x[2]] then
                local d=G.d[x[2]] or {}
                if not d[x[3]] then d[x[3]]=x[4] end
                G.d[x[2]]=d
            elseif kind=='N' then G.gender[x[2]]=keys[x[3]]
            elseif kind=='C' then G.cases[x[2]]={table.unpack(x,2)}
            elseif kind=='R' then G.pron[x[2]]={table.unpack(x,3)}
            elseif kind=='A' then
                local a={table.unpack(x,2)}
                for _,v in ipairs(a) do G.adj[v]=a end
            end
        end
    end
    inp:close()
    local nouns=assert(io.open('df-ru/adaptation/nouns.tsv','rb'))
    for l in nouns:lines() do
        local inf=G.words(l:gsub('\r$',''),'\t')
        if #inf==6 and not G.cases[inf[1]] then G.cases[inf[1]]=inf end
    end
    nouns:close()
    local mods=assert(io.open('df-ru/adaptation/modifiers.tsv','rb'))
    for l in mods:lines() do
        local inf=G.words(l:gsub('\r$',''),'\t')
        if #inf==7 then G.modifier[inf[2]]=inf end
    end
    mods:close()
    return G
end
function G.render(s,g,b)
    if not s then return end
    return (s:gsub('{([^{}]*)}',function(key)
        local k=key:match('^@B:(.+)$')
        if k then return G.words(k,'|')[b or g] end
        if key:find('|',1,true) then
            local parts=G.words(key,'|')
            return parts[g] or parts[1]
        end
        if G.pron[key] then return G.pron[key][g] end
        if key=='P' then return G.cap(G.pron.p[g]) end
        if key=='Pos' then return G.cap(G.pron.pos[g]) end
    end))
end
function G.agree(word,g)
    if not word then return '' end
    if word=='третий' then return ({'третий','третья','третье','третьи'})[g] end
    if word=='Третий' then return ({'Третий','Третья','Третье','Третьи'})[g] end
    local forms=G.adj[word]
    if forms then return forms[g] end
    local stem=word:sub(1,-3)
    local last=stem:sub(-1)
    local ending=word:sub(-2)
    if ending=='ой' or ending=='ый' then
        local pl=('кгхжшщч'):find(last,1,true) and 'ие' or 'ые'
        return stem..({ending,'ая','ое',pl})[g]
    elseif ending=='ий' then
        if ('кгх'):find(last,1,true) then return stem..({'ий','ая','ое','ие'})[g] end
        if ('жшщч'):find(last,1,true) then return stem..({'ий','ая','ее','ие'})[g] end
        return stem..({'ий','яя','ее','ие'})[g]
    end
    return word
end
-- Treat a multi-word modifier as a unit when it precedes the noun.
-- In "обнесённая стеной крепость" the middle word never changes.
G.special_adj={}
local lengths={}
function G.register_modifier(group)
    for _,v in ipairs(group) do
        if not v or v=='' then return end
    end
    for _,v in ipairs(group) do
        local first=v:match('^[^ ]+')
        if first and G.modifier[v] then
            G.special_adj[v]=G.modifier[v]
            G.adj[v]=G.adj[v] or group
            if first~=v then lengths[first]=math.max(lengths[first] or 1,#G.words(v,' ')) end
        end
    end
end
function G.name_words(s)
    local v=G.words(s,' ')
    local merged={}
    local i=1
    while i<=#v do
        local last=i
        local stop=lengths[G.lower(v[i])]
        if stop then
            for k=math.min(i+stop-1,#v),i+1,-1 do
                if G.special_adj[G.lower(table.concat(v,' ',i,k))] then last=k break end
            end
        end
        merged[#merged+1]=last==i and v[i] or table.concat(v,' ',i,last)
        i=last+1
    end
    return merged
end
local function same_case(word,z)
    if word:find(' ',1,true) and z:find(' ',1,true) then
        local a,b=G.words(word,' '),G.words(z,' ')
        if #a==#b then
            for i,v in ipairs(a) do if down[v:sub(1,1)] then b[i]=G.cap(b[i]) end end
            return table.concat(b,' ')
        end
    end
    return down[word:sub(1,1)] and G.cap(z) or z
end
G.source_caps=same_case
-- Leave material qualifiers ("из древесины дуба") as written. Decline the
-- head and preceding attributive adjectives, including animate accusatives.
function G.inflect(word,index)
    if not word or index==1 or not index or index<1 or index>6 then return word end
    local a=G.cases[word] or G.cases[G.uncap(word)]
    if a then return same_case(word,a[index] or word) end
    local special=G.modifier[G.lower(word)]
    if special then return same_case(word,special[index+1]) end
    if not word:find(' ',1,true) or word:find('[a-zA-Z]') then return word end
    local v=G.name_words(word)
    local mods={}
    for i=1,math.min(#v,6) do
        local j=i
        local modifier=G.modifier[G.lower(v[i])]
        for last=math.min(i+3,#v),i,-1 do
            local raw=table.concat(v,' ',i,last)
            local noun=G.cases[G.uncap(raw)]
            if noun and not (modifier and i==last and last<#v and not v[last+1]:match('^[всуки]$') and v[last+1]~='из') then
                local anim=noun[4]==noun[2] and noun[2]~=noun[1]
                local out={}
                for k,ad in ipairs(mods) do
                    local c=index
                    if anim and index==4 and (ad[1]=='m' or ad[1]=='p') then c=2 end
                    out[k]=same_case(v[k],ad[c+1])
                end
                out[#out+1]=same_case(raw,noun[index])
                if last<#v then out[#out+1]=table.concat(v,' ',last+1) end
                return table.concat(out,' ')
            end
        end
        if not modifier then return word end
        mods[j]=modifier
    end
    return word
end
function G.creature_form(name,index)
    if index==2 then
        local adj,noun=name:match('^([^ ]+)ое ([^ ]+)$')
        if adj and (noun=='исчадие' or noun=='чудище') then return adj..'ого '..G.inflect(noun,2) end
    end
    return G.inflect(name,index)
end
function G.wrap(s,n)
    local out={}
    for line in (s..'\n'):gmatch('(.-)\n') do
        local a=''
        for token in line:gmatch('[^ \t\r\n]+') do
            local word=token
            if #word+#a+1>n and #a>0 then out[#out+1]=a a='' end
            while #word>n do
                out[#out+1]=word:sub(1,n-1)..'-'
                word=word:sub(n)
            end
            if #a>0 then a=a..' ' end
            a=a..word
        end
        out[#out+1]=a
    end
    return out
end
return G

