-- Resolve old English book subjects against generated names in this world.
-- Never split an arbitrary word into guessed roots. The original part of
-- speech is stored for each component of the object's actual name.
return function(G)
local function cap(s)
    return (s:gsub('[^ %-]+',G.cap))
end
local genders={m=1,f=2,n=3,p=4}
local function noun(x,pos)
    if pos==0 then return x[1],genders[x[5]] end
    if pos==1 then return x[3],4 end
    if pos==8 then return x[15],3 end
end
local function modifier(x,pos,g)
    if pos==2 then return x[6+g] end
    if pos==6 or pos==7 then return x[10+g] end
end
local function join(a,b)
    if not a or a=='' or not b or b=='' then return end
    return a..' '..b
end
local function compound(x,a,y,b)
    local head,g=noun(y,b)
    local first,h=noun(x,a)
    if g and modifier(x,a,g) then return join(modifier(x,a,g),head) end
    if h and modifier(y,b,h) then return join(modifier(y,b,h),first) end
    if (a==0 or a==1) and b==5 then return join(first,y[17]) end
    local suffix=head or modifier(y,b,1) or ((b==4 or b==5) and y[18])
    local prefix=a==3 and x[19] or x[6]
    if prefix~='' and suffix and suffix~='' then return prefix..suffix end
end
function G.generated_name(n,agree_with_last)
    if not n or not n.has_name or (n.nickname or '')~='' or (n.first_name or '')~='' then return end
    local x,p={},n.parts_of_speech
    for i=0,6 do
        if n.words[i]>=0 then
            x[i]=G.name_roots[n.words[i]+1]
            if not x[i] then return end
        end
    end
    local stem
    if x[0] or x[1] then
        if not (x[0] and x[1]) then return end
        stem=compound(x[0],p[0],x[1],p[1])
        if not stem then return end
    end
    if not x[5] then
        if stem and not (x[2] or x[3] or x[4] or x[6]) then return cap(stem) end
        return
    end
    local main,g=noun(x[5],p[5])
    if not g or not main or main=='' then return end
    for i=4,2,-1 do
        if x[i] then
            local leading,gender=noun(x[i],p[i])
            if i==4 and leading and leading~='' and gender then
                -- A noun in the last modifier slot forms a hyphenated pair.
                -- Site names use the first noun. Other object
                -- captions agree with the second (e.g. Шрам-Прерия).
                main,g=leading..'-'..main,agree_with_last and g or gender
            else
                main=join(modifier(x[i],p[i],g),main)
            end
            if not main then return end
        end
    end
    if x[6] then
        local k=({[0]=2,[1]=4,[8]=16})[p[6]]
        if not k then return end
        main=join(main,x[6][k])
        if not main then return end
    end
    return cap(stem and stem..' — '..main or main)
end
function G.region_name(n) return G.generated_name(n,true) end
function G.entity_name(n)
    if not n or not n.has_name or (n.nickname or '')~='' then return end
    if n.language~=-1 then return G.generated_name(n,true) end
    if n.first_name and n.first_name:find('[A-Za-z]') then return G.simple_name(n) end
    if n.type~=-1 or not n.first_name or not n.first_name:match('^[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+$') then return end
    for i=0,6 do if n.words[i]~=-1 then return end end
    return G.cap(n.first_name)
end
-- Building captions use the same agreement and simple names as entities.
G.building_name=G.entity_name

local types={
    site={'поселение','поселения','поселению','поселение','поселением','поселении'},
    region={'край','края','краю','край','краем','крае'},
    entity={'сообщество','сообщества','сообществу','сообщество','сообществом','сообществе'},
    building={'здание','здания','зданию','здание','зданием','здании'},
    poetic_forms={'стихотворная форма','стихотворной формы','стихотворной форме',
        'стихотворную форму','стихотворной формой','стихотворной форме'},
    musical_forms={'музыкальная форма','музыкальной формы','музыкальной форме',
        'музыкальную форму','музыкальной формой','музыкальной форме'},
    dance_forms={'танец','танца','танцу','танец','танцем','танце'},
}
-- A book generated in an older localized world can contain a literal
-- copy of a name. Only remember a complete name whose final slot was
-- actually an action noun. No string in the save is ever modified.
local earlier=G.d.former_action or {}
local endings={}
for _,old in pairs(earlier) do endings[cap(old):match('[^ ]+$')]=true end
local former_names,saved_titles
local function remember(n,name)
    if not n.parts_of_speech or n.parts_of_speech[6]~=8 then return end
    local id=n.words[6]
    local old=earlier[tostring(id)]
    if not old then return end
    local suffix=' '..cap(G.name_roots[id+1][16])
    if name:sub(-#suffix)~=suffix then return end
    local former=name:sub(1,-#suffix-1)..' '..cap(old)
    local prev=former_names[former]
    if prev==nil or prev==name then former_names[former]=name else former_names[former]=false end
end
local function candidate(s)
    for word in s:gmatch('[^ ,%.!?;:«»"()]+') do
        if endings[word] then return true end
    end
end
local function edge(s)
    return s=='' or s:find('[ ,%.!?;:«»"()]')~=nil
end
local function record_title(s)
    if not candidate(s) then return end
    local replacement
    for old,name in pairs(former_names) do
        local a,b=s:find(old,1,true)
        if name and a and edge(s:sub(a-1,a-1)) and edge(s:sub(b+1,b+1)) then
            local value=s:sub(1,a-1)..name..s:sub(b+1)
            if replacement and replacement~=value then return end
            replacement=value
        end
    end
    if replacement then saved_titles[s]=replacement end
end
local by_name,localized,loaded,patrons,portraits
function G.clear_subjects()
    former_names,saved_titles={},{}
    by_name,localized,loaded,patrons,portraits={},{},false,{},{}
end
G.clear_subjects()
function G.subject_caption(s) return localized[s] end
local function add(k,entry)
    localized[entry.name]=true
    local prev=by_name[k]
    if prev==nil then by_name[k]=entry
    elseif prev and (prev.name~=entry.name or prev.kind~=entry.kind or prev.sex~=entry.sex) then
        by_name[k]=false
    end
end
function G.register_subject(kind,n,label,native,sex,patron)
    if not n or not n.has_name or (n.nickname or '')~='' or not label or #label<3 then return end
    local key=label:gsub('^[Tt]he ','')
    if kind=='hf' then
        if sex~=0 and sex~=1 then return end
        local base=G.native_person(n,native)
        -- Bare epithets such as "The Dead" are also ordinary book words.
        -- Only accept the full compound and epithet for a nameless figure.
        if n.first_name=='' and n.type==0 and key:find(' the ',1,true)
            and native and native~='' and not native:find('[a-zA-Z]') then
            base=cap(native)
        end
        if not base then return end
        -- A text can predate an epithet. Do not copy a later epithet into it.
        local short=key:match('^([^ ]+ [^ ]+) the .+$')
        local simple=base:match('^([^ ]+ [^ ]+) ')
        if short and simple then add(short,{name=simple,kind=kind,sex=sex}) end
        if patron then
            local suffix=key:match('^[^ ]+ ([A-Z][a-z]+)') or key
            local family=base:match('^[^ ]+ ([^ ]+)') or base
            local name=G.generated_person_case(family,sex==0,2)
            suffix=suffix:gsub('^[A-Z]',string.lower)
            if patrons[suffix]==nil then patrons[suffix]=name
            elseif patrons[suffix]~=name then patrons[suffix]=false end
        end
        if not key:find(' ',1,true) then return end
        add(key,{name=base,kind=kind,sex=sex})
    elseif types[kind] then
        local name
        if kind=='entity' then name=G.entity_name(n)
        elseif kind=='building' then name=G.building_name(n)
        elseif kind=='region' then name=G.region_name(n)
        else name=G.generated_name(n) end
        if name then
            add(key,{name=name,kind=kind})
            remember(n,name)
        end
    end
end
local function register(kind,a,patron)
    local n=a.name
    if not n or not n.has_name or n.nickname~='' then return end
    local text=dfhack.translation.translateName(n,true)
    if kind=='hf' then
        local native=dfhack.translation.translateName(n,false)
        G.register_subject(kind,n,text,native,a.sex,patron)
    else
        G.register_subject(kind,n,text)
    end
end
local function read_world()
    local w=df.global.world
    for _,a in ipairs(w.world_data.sites) do
        register('site',a)
        for _,b in ipairs(a.buildings) do register('building',b) end
    end
    for _,a in ipairs(w.entities.all) do register('entity',a) end
    for _,a in ipairs(w.world_data.regions) do register('region',a) end
    for _,kind in ipairs({'poetic_forms','musical_forms','dance_forms'}) do
        for _,a in ipairs(w[kind].all) do register(kind,a) end
    end
    -- Restrict the relatively expensive name conversion to candidates in
    -- actual works. No borrowed pointers or game objects survive this pass.
    local starts,gods={},{}
    for _,a in ipairs(w.raws.creatures.all) do
        local id=a.creature_id:match('^HF(%d+)[ _]DIVINE_')
        if id then gods[tonumber(id)]=true end
    end
    for _,a in ipairs(w.written_contents.all) do
        record_title(a.title)
        for token in a.title:gmatch('[^ ]+') do
            starts[(token:gsub('^[A-Z]',string.lower))]=true
        end
    end
    for _,a in ipairs(w.history.figures) do
        if starts[a.name.first_name] or gods[a.id] or (a.name.first_name=='' and a.name.type==0 and a.name.words[5]>=0) then
            register('hf',a,gods[a.id])
        end
    end
end
function G.book_subject(s,index,describe)
    if not loaded and df and df.global and dfhack and dfhack.isWorldLoaded and dfhack.isWorldLoaded() then
        loaded=true
        if not pcall(read_world) then
            by_name,localized,patrons,former_names,saved_titles={},{},{},{},{}
        end
    end
    local entry=by_name[s:gsub('^[Tt]he ','')]
    if not entry then return end
    if describe and index==1 and types[entry.kind] then
        local gender=({site=3,region=1,entity=3,building=3,musical_forms=2,poetic_forms=2,dance_forms=1})[entry.kind]
        return types[entry.kind][1]..' «'..entry.name..'»',nil,gender
    end
    if index==1 then return entry.name,entry.sex end
    if entry.kind=='hf' then
        local value=G.personal_case(entry.name,entry.sex==0,index)
        if not value then value=G.generated_person_case(entry.name,entry.sex==0,index) end
        return value,entry.sex
    end
    return types[entry.kind][index]..' «'..entry.name..'»'
end
function G.correct_saved_title(s)
    if not loaded then
        if not candidate(s) then return s end
        G.book_subject('',1)
    end
    if not next(saved_titles) then return s end
    if saved_titles[s] then return saved_titles[s] end
    local inner,stop=s:match('^«([^«»]+)»([.!?]?)$')
    if inner and saved_titles[inner] then return '«'..saved_titles[inner]..'»'..stop end
    return s
end
-- A name already translated by the game is a form name, not a book title.
-- For an English name, require a world entry of the indicated category.
function G.form_topic(kind,name)
    if name:find('[«»"]') then return end
    if name:find('[A-Za-z]') then
        local label=G.book_subject(name,1,true)
        if label and label:find(types[kind][1]..' «',1,true)==1 then return label end
    elseif name:match('^[А-ЯЁ]') then
        return types[kind][1]..' «'..G.correct_saved_title(name)..'»'
    end
end
function G.divine_owner(s)
    if not loaded then G.book_subject('',1) end
    return patrons[s:gsub('^[A-Z]',string.lower)]
end
function G.saved_site(s,index)
    if not loaded then G.book_subject('',1) end
    local entry=by_name[s:gsub('^[Tt]he ','')]
    if entry and entry.kind=='site' then return G.book_subject(s,index,true) end
end
-- A figure modelled by a sculptor need not occur in any written work.
-- Resolve only matching first names and reject ambiguous or nicknamed
-- people using the same rules as book subjects. Keep no DF pointers.
function G.portrait_subject(s)
    local key=s:match('^([A-Z][^ ,%.]+) [A-Z][^ ,%.]+$')
    if not key then return end
    key=key:gsub('^[A-Z]',string.lower)
    if not loaded then G.book_subject('',1) end
    if not portraits[key] and df and df.global and dfhack then
        local w=df.global.world
        if w and w.history and w.history.figures then
            local original=s:match('^([^ ]+) ')
            local translated={}
            for _,a in ipairs(w.history.figures) do
                local n=a.name
                if n.first_name==key then register('hf',a)
                elseif n.has_name and n.nickname=='' and n.language>=0 and n.words[0]>=0 and n.words[1]>=0
                   and (a.sex==0 or a.sex==1) then
                    -- DF can localise the first name on first display, while
                    -- the older inscription still uses the original spelling.
                    local known=translated[n.language]
                    if known==nil then
                        known=G.first_in_language(n,key) or false
                        translated[n.language]=known
                    end
                    if known and n.first_name==known then
                        local label=dfhack.translation.translateName(n,true)
                        local first,rest=label:match('^([^ ]+) (.+)$')
                        local native=dfhack.translation.translateName(n,false)
                        if rest and G.lower(first)==known and not native:find('[a-zA-Z]') then
                            add(original..' '..rest,{name=cap(native),kind='hf',sex=a.sex})
                        end
                    end
                end
            end
            portraits[key]=true
        end
    end
    local result=by_name[s]
    if result and result.kind=='hf' then return result.name,result.sex end
end
end
