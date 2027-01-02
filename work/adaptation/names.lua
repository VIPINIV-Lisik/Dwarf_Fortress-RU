-- Inflect the heads of generated names. Preserve inherited genitives and epithets.
return function(G)
local ends={}
local forms={}
local roots={}
G.name_roots=roots
local singular,plural={},{}
local group_forms={}
local numbers={m=1,f=2,n=3,p=4}
local function group_form(head,form)
    if not head or head=='' or not form then return end
    local old=group_forms[head]
    group_forms[head]=old and old~=form and 0 or form
end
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
    roots[#roots+1]=x
    for _,i in ipairs({7,11}) do
        local base=x[i]
        for n=1,4 do group_form(x[i+n-1],n) end
        if base and base~='больший' and (base:find('ся$') or base:find(' ',1,true) or base:match('[шщчж]ий$') or base=='большой') then
            G.register_modifier({x[i],x[i+1],x[i+2],x[i+3]})
        end
    end
    if x[1] and x[1]~='' and x[2] and x[2]~='' then
        local v=x[1]
        forms[v]=x[2]
        group_form(v,numbers[x[5]])
        group_form(x[3],4)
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
-- Use the nominative head of a generated name, never a following genitive.
-- Ambiguous roots and player names need no guessed singular ending.
function G.group_form(s)
    if s:find('^Символ Веры ') or s:find(' Символ Веры$') then return 1 end
    local head=G.lower(s):match('^[«"]?([^ «»,%."]+)')
    if not head then return end
    if G.plural_group(s) then return 4 end
    local special=G.special_adj[head]
    local form=special and numbers[special[1]] or group_forms[head]
    if form then return form>0 and form or nil end
    local adjective=G.adj[head]
    if adjective then
        for i=1,4 do
            if adjective[i]==head then
                if form then return end
                form=i
            end
        end
        return form
    end
end
-- DF can decline a modifier but leave the head in the
-- nominative. Require a known modifier and a matching nominative noun.
local dative={}
local function known_dative(key,gender)
    if not key or not gender then return end
    dative[key]=dative[key] or {}
    dative[key][gender]=true
end
for adjective,forms in pairs(G.special_adj) do
    if adjective:find(' ',1,true) then
        known_dative(forms[4],numbers[forms[1]])
    end
end
for adjective,forms in pairs(G.adj) do
    if adjective==forms[1] and not adjective:find(' ',1,true) then
        for gender,word in ipairs(forms) do
            if gender<=4 then known_dative(G.inflect(word,3),gender) end
        end
    end
end
function G.group_dative(s)
    local prefix,head=s:match('^(.+) ([А-ЯЁ][^ ]+)$')
    local genders=prefix and dative[G.lower(prefix)]
    if genders and genders[G.group_form(head)] then
        return prefix..' '..G.inflect(head,3)
    end
    return s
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

-- Only a confirmed historical figure can supply this pair of names. The
-- first component is shared, but the Russian gloss has a Slavic surname.
local function personal(word,female)
    local last,base=word:sub(-1),word:sub(1,-2)
    if last=='а' and base:find('[бвгджзклмнпрстфхцчшщ]$') then
        local gen=base:find('[гкхжчшщ]$') and 'и' or 'ы'
        local ins=base:find('[жчшщц]$') and 'ей' or 'ой'
        return {word,base..gen,base..'е',base..'у',base..ins,base..'е'}
    elseif last=='я' then
        local dat=base:find('и$') and 'и' or 'е'
        return {word,base..'и',base..dat,base..'ю',base..'ей',base..dat}
    elseif not female and word:find('[бвгджзклмнпрстфхцчшщ]$') then
        return {word,word..'а',word..'у',word..'а',word..'ом',word..'е'}
    elseif not female and (last=='й' or last=='ь') then
        local prep=word:find('ий$') and 'и' or 'е'
        return {word,base..'я',base..'ю',base..'я',base..'ем',base..prep}
    end
    return {word,word,word,word,word,word}
end
function G.personal_case(name,female,index)
    local first,last=name:match('^([^ %-,]+) ([^ %-,]+)$')
    if not first then return end
    return personal(first,female)[index]..' '..personal(last,female)[index]
end
function G.generated_person_case(name,female,index)
    if name:find('[^абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ ]') then return end
    return (name:gsub('[^ ]+',function(w) return personal(w,female)[index] end))
end
-- о and п occupy special slots outside the usual CP866 range. Use exact
-- letters so that quotes and line-drawing glyphs cannot pass as a name.
local small='абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
local segment='[А-ЯЁ]['..small..']+'
local component='('..segment..')'
local compound='('..segment..'%-'..segment..')'
-- Only a Russian gloss carries a surname with adjectival endings.
-- The native DF name in the adjacent label follows the ordinary rules.
local function surname(gloss,female)
    if female and (gloss:find('[оеё]ва$') or gloss:find('[иы]на$')) then
        return gloss:sub(1,-2),{'а','ой','ой','у','ой','ой'}
    elseif not female and (gloss:find('[оеё]в$') or gloss:find('[иы]н$')) then
        return gloss,{'','а','у','а','ым','е'}
    end
end
local function gloss_parts(label)
    local first,last=label:match('^'..component..' '..component..'$')
    if not first then return label:match('^'..component..' '..compound..'$') end
    return first,last
end
function G.gloss_case(label,index)
    local first,last=gloss_parts(label)
    if not first then return end
    local female=last:sub(-1)=='а'
    local stem,ending=surname(last,female)
    if stem then return personal(first,female)[index]..' '..stem..ending[index] end
end
local function displayed_name(s,tail)
    local head,first,last,punct=s:match('^(.-)'..component..' '..component..tail)
    if not first and s:find('-',1,true) then
        head,first,last,punct=s:match('^(.-)'..component..' '..compound..tail)
    end
    return head,first,last,punct
end
function G.linked_name(name,shown,female,index,race)
    if shown:find('^[А-ЯЁ]') and shown:find(' [А-ЯЁ][^ ]+ [А-ЯЁ][^ ]+[.,]?$') then shown=G.uncap(shown) end
    local head,first,last=displayed_name(shown,'[.,]?$')
    if not first or head:find('[^'..small..' %-]') or name:sub(1,#first+1)~=first..' ' then return end
    local inflected=G.personal_case(name,female,index)
    if not inflected then return end
    head=G.trim(head)
    if race and head~='' and head~=race then
        for i=2,6 do
            if head==G.inflect(race,i) then head=race break end
        end
    end
    return inflected..(head=='' and '' or ' ('..head..')'),female
end
-- The native spelling and gloss of a historical name are structured
-- differently. Only a name with the game's extra word slots populated
-- can have a gloss such as "Тефин Осенелистов — Бодрый".
function G.name_style(n)
    if not n or not n.has_name or (n.nickname or '')~='' or not n.first_name or n.first_name=='' then return end
    local w=n.words
    if not w or w[0]<0 or w[1]<0 then return end
    for i=2,6 do if w[i]>=0 then return 'epithet' end end
    return 'family'
end
local function capitalized(s)
    if not s or s=='' or s:find('  ',1,true) or s:find('^ ') or s:find(' $') then return end
    for word in s:gmatch('[^ ]+') do
        if not word:match('^'..segment..'$') and not word:match('^'..compound..'$') then return end
    end
    return true
end
local function extended(name,alias,female,style)
    local first,rest=name:match('^'..component..' (.+)$')
    if not first or alias:sub(1,#first+1)~=first..' ' or name==alias or rest:find('-',1,true) or not capitalized(rest) then return end
    local family=alias:sub(#first+2)
    local epithet
    if style=='epithet' and rest:find(' ',1,true) then
        family,epithet=family:match('^(.+) — (.+)$')
        if not capitalized(epithet) then return end
    elseif style~='family' or rest:find(' ',1,true) or not family:find(' ',1,true) then return end
    if not capitalized(family) or not family:find(female and '[оеё]ва$' or '[оеё]в$') then return end
    local forms={[alias]=name,extended=alias,epithet=epithet}
    for i=2,6 do forms[i+6]=G.generated_person_case(name,female,i) end
    return forms
end
function G.person_forms(name,alias,female,style)
    if style and alias:find(' [^ ]+ ') then return extended(name,alias,female,style) end
    local first,last=name:match('^([^ %-,]+) ([^ %-,]+)$')
    local same,gloss=gloss_parts(alias)
    if not first or first~=same or name==alias then return end
    local result={[alias]=name}
    local stem,suffix=surname(gloss,female)
    if not stem then return result end
    local given,family=personal(first,female),personal(last,female)
    for i=2,6 do
        local src=given[i]..' '..stem..suffix[i]
        local dst=given[i]..' '..family[i]
        result[i]=src
        result[i+6]=dst
        if result[src]==nil then result[src]=dst
        elseif result[src]~=dst then result[src]=false end -- ambiguous ending
    end
    return result
end
local governed={
    ['вступает в брак с']=5,['расстаётся с']=5,['сражается с']=5,['встречается с']=5,
    ['вступает в схватку с']=5,['вступает в стычку с']=5,
    ['прекращает совместное путешествие с']=5,['начинает путешествовать вместе с']=5,
    ['овдовевает после смерти']=2,['В незапамятные времена после смерти']=2,
    ['нападает из засады на']=4,['побеждает']=4,['влюбляется в']=4,['убивает']=4,
    ['гибнет от руки убийцы']=2,['при посредничестве']=2,['становится наставником']=2,
    ['поступает в ученики к']=3,['помогает']=3,
}
local function name_case(lead)
    if lead:match('^В %d+ году после смерти$') or lead:match(' %d+ года после смерти$') then return 2 end
    return governed[lead] or G.governed_case(lead)
end
function G.name_in_sentence(forms,base,lead)
    if not forms then return end
    local v=forms[base]
    if forms.extended==base and lead then
        local k=name_case(lead)
        if k then return forms[k+6] end
    end
    if v~=false or not lead then return v end
    local k=name_case(lead)
    if k and forms[k]==base then return forms[k+6] end
end
-- Cross references use the translated surname, even when the heading
-- gives the original spelling. Accept only the native -ов/-ев family of
-- endings and an independently matching given name in the same case.
function G.peer_label(name,female,shown,cache,lead)
    if cache and cache.style and shown:find(' [^ ]+ ') then
        local given=name:match('^'..component..' ')
        local start=given and shown:find(given,1,true)
        if start then
            local head=shown:sub(1,start-1)
            local base,tail=shown:sub(start):match('^(.-)([.,!?]*)$')
            if base:find(' [^ ]+ ') and (head=='' or (head:sub(-1)==' ' and not G.uncap(head):find('[^'..small..' %-]'))) then
                local forms=cache.long or extended(name,base,female,cache.style)
                if not forms or base~=forms.extended then return end
                cache.long=forms
                return head..G.name_in_sentence(forms,base,lead)..tail
            end
        end
    end
    local head,first,last,tail=displayed_name(shown,'([.,!?]*)$')
    if not first or G.uncap(head):find('[^'..small..' %-]') then return end
    local given,surname=name:match('^'..component..' '..component..'$')
    if not given or first:sub(1,1)~=given:sub(1,1) then return end
    local base,ending=last:match('^(.*[оеё]в)(.*)$')
    if not base or #base<3 then return end
    if female then
        if ending~='а' and ending~='у' and ending~='ой' then return end
        base=base..'а'
    elseif ending~='' and ending~='а' and ending~='у' and ending~='ым' and ending~='е' then
        return
    end
    if base==surname then return end
    if cache and cache.alias and cache.alias~=base then return end
    local forms=cache and cache.forms or G.person_forms(name,given..' '..base,female)
    local result=G.name_in_sentence(forms,first..' '..last,lead)
    if not result or result==first..' '..last then return end
    if cache then cache.alias,cache.forms=base,forms end
    return head..result..tail
end
return {}
end

