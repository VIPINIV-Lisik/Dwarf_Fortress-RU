-- Text embedded in a world before the Russian language RAWs were installed.
-- Use the same language for every part of a name. Never change a nickname or
-- arbitrary quoted text just because it happens to contain a familiar word.
return function(G)
local roots
local function read_roots()
    local file=assert(io.open('df-ru/adaptation/name_roots.tsv','rb'))
    local result={}
    for line in file:lines() do
        local lang,word,ru=line:match('^([A-Z]+)\t([^\t]+)\t([^\r]+)')
        local words=result[lang] or {}
        result[lang]=words
        if words[word]~=nil and words[word]~=ru then words[word]=false else words[word]=ru end
    end
    file:close()
    return result
end
local function component(s,words)
    -- Unicode-looking bytes in the original spelling are in fact CP437.
    -- Only fold a leading ASCII capital, never reinterpret an accented byte.
    local raw=s:gsub('^[A-Z]',string.lower)
    local answer=words[raw]
    if answer==false then return end
    for j=1,#raw-1 do
        local first,last=words[raw:sub(1,j)],words[raw:sub(j+1)]
        if first and last then
            local joined=first..last
            if answer and answer~=joined then return end
            answer=joined
        end
    end
    return answer and G.cap(answer)
end
local function proper(name)
    if name=='' or #name>96 then return end
    roots=roots or read_roots()
    local tokens=G.words(name,' ')
    if #tokens<1 or #tokens>4 then return end
    local match
    for _,words in pairs(roots) do
        local parts={}
        for _,s in ipairs(tokens) do
            local value=component(s,words)
            if not value then break end
            parts[#parts+1]=value
        end
        if #parts==#tokens then
            local found=table.concat(parts,' ')
            if match and match~=found then return end
            match=found
        end
    end
    return match
end
-- Historical figures of an English world keep their first name in the save.
-- Their family name already comes from the current Russian language RAWs.
local languages={[0]='DWARF',[1]='ELF',[2]='GOBLIN',[3]='HUMAN'}
function G.first_in_language(n,original)
    if not n or not n.has_name or n.nickname~='' or not languages[n.language] then return end
    roots=roots or read_roots()
    return roots[languages[n.language]][original]
end
-- Generated kobold names use a separate phonetic alphabet, with no
-- language-word slots. Accept only the dedicated race and record shape.
local sounds={a='а',b='б',d='д',e='е',f='ф',g='г',i='и',j='дж',k='к',l='л',m='м',n='н',
              o='о',p='п',r='р',s='с',t='т',u='у',y='й',sh='ш',th='т',ch='ч'}
function G.simple_name(n)
    if not n or not n.has_name or n.type~=-1 or n.language~=-1 or n.nickname~='' then return end
    local s=n.first_name
    if not s or #s<4 or #s>32 or not s:match('^[A-Z][a-z]+$') then return end
    for i=0,6 do if n.words[i]~=-1 then return end end
    s=s:lower()
    local out,i={},1
    while i<=#s do
        local pair=i<#s and sounds[s:sub(i,i+1)]
        local sound=pair or sounds[s:sub(i,i)]
        if not sound then return end
        out[#out+1]=sound
        i=i+(pair and 2 or 1)
    end
    return G.cap(table.concat(out))
end
function G.kobold_name(n,race)
    if race=='KOBOLD' then return G.simple_name(n) end
end
function G.native_person(n,s)
    if not n or not s or (n.nickname or '')~='' then return end
    local given,rest=s:match('^([^ ]+) *(.*)$')
    if not given or rest:find('[a-zA-Z]') or not languages[n.language] then return end
    if given:gsub('^[A-Z]',string.lower)~=n.first_name then return end
    roots=roots or read_roots()
    local value=roots[languages[n.language]][n.first_name]
    if not value then return end
    if rest=='' then return G.cap(value) end
    return G.cap(value)..' '..rest:gsub('[^ ]+',G.cap)
end
function G.old_inscription(s)
    local terms=G.terms
    if terms.inscription[s] then return terms.inscription[s] end
    local who,title,by=s:match('^I am ([^,]+), ([^,]+), once of the Underworld%. (By [^,]+), I bind myself to this place%.$')
    if not who or not terms.epithet[title] or not terms.dedication[by] then return end
    local name=proper(who)
    if not name then return end
    local promise=terms.inscription['I bind myself to this place.']
    return 'Я — '..name..', '..terms.epithet[title]..' из глубин преисподней. '..terms.dedication[by]..' '..G.uncap(promise:gsub('%.$',''))
end
function G.old_slab(s)
    if not s:find(' metal ',1,true) then return s end
    return (s:gsub('([a-z]+ metal) плита',function(m)
        if G.old_materials[m] then return 'плита из '..G.old_materials[m] end
    end))
end
-- Parchment can be made from generated creatures that were named in the
-- original language of the save. Restrict substitution to a whole material.
local function owner(s)
    local known=G.divine_owner(s)
    if known~=nil then return known end
    local old=proper(s)
    if old then return G.generated_person_case(old,false,2) end
end
G.generated_owner=owner
local dinosaurs={lystrosaurus='листрозавр',tyrannosaurus='тираннозавр'}
function G.old_figurine(line)
    if line:find('Предмет изображение of a',1,true) then
        line=line:gsub(' +',' '):gsub('Предмет изображение of an? ([^ ]+) in ([^%.]+)%.',function(animal,material)
            if animal=='листрозавр' or animal=='тираннозавр' then
                return 'Из '..G.gen(material)..' вырезали '..G.inflect(animal,4)..'.'
            end
        end)
    end
    if not line:find('статуэтка',1,true) or not line:find(' of ',1,true) then return line end
    local start,what,rest=line:match('^([^%.«»"]-статуэтка[^%.«»"]-) of ([^%.«»"]+)(%..*)$')
    if not start then start,what=line:match('^([^%.«»"]-статуэтка[^%.«»"]-) of ([^%.«»"]+)$') rest='' end
    if not start or start:find('[a-zA-Z]') then return line end
    local animal=dinosaurs[what:match('^an? ([a-z]+)$')]
    if animal then
        local material,image,tail=rest:match('^%. Из (.-) вырезали (.-)(%..*)$')
        if image==G.inflect(animal,4) and start:find(' из '..material,1,true) then rest=tail end
        return start..', изображающая '..G.inflect(animal,4)..rest
    end
    local name=G.portrait_subject(what)
    if name then return start..' с изображением персонажа по имени '..name..rest end
    return line
end
local function creature(s)
    local role=G.terms.role[s]
    if role then return role[2] end
    for template,ru in pairs(G.terms.parchment) do
        local a,b=template:match('^(.-){1}(.-)$')
        if a and #s>#a+#b and s:sub(1,#a)==a and (b=='' or s:sub(-#b)==b) then
            local who=owner(s:sub(#a+1,#s-#b))
            if who then return (ru:gsub('{1}',function() return who end)) end
        end
    end
end
function G.old_parchment(s)
    if not s:find('пергаментный свиток',1,true) then return s end
    local where,species,tail=s:match('^(.-)([A-Za-z][^%.:,«»]-) пергаментный свиток(.*)$')
    if not species or (where~='' and not where:find(' $')) then return s end
    local gen=creature(species)
    if not gen then return s end
    return where..'пергаментный свиток из кожи '..gen..tail
end
end
