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
local with_o={['счастьем']=true,['щедростью']=true,
    ['смертью']=true,['снами']=true,['славой']=true,['свободой']=true,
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
    local subject=s:match('^Like others in [a-z]+ culture, ([a-z]+) ')
    if subject=='she' or s:match('^She ') or s:match('^Her ') then return 2 end
    if subject=='he' or s:match('^He ') or s:match('^His ') then return 1 end
    if subject=='it' or s:match('^It ') or s:match('^Its ') then return 3 end
    return sex==0 and 2 or sex==1 and 1 or 3
end
-- Parse only complete actor, recipient and owner slots. The same English
-- word may be an object ("help her") or a determiner ("her shield").
local persons={
    i={'я','меня','мне','меня','мной','мне'},we={'мы','нас','нам','нас','нами','нас'},
    you={'вы','вас','вам','вас','вами','вас'},thou={'ты','тебя','тебе','тебя','тобой','тебе'},
    he={'он','его','ему','его','им','нём'},she={'она','её','ей','её','ей','ней'},
    it={'оно','его','ему','его','им','нём'},they={'они','их','им','их','ими','них'},
    self={false,'себя','себе','себя','собой','себе'},
    someone={'кто-то','кого-то','кому-то','кого-то','кем-то','ком-то'},
    something={'что-то','чего-то','чему-то','что-то','чем-то','чём-то'},
    everyone={'все','всех','всем','всех','всеми','всех'},
}
local aliases={me='i',us='we',him='he',her='she',them='they',thee='thou',ye='you',
    somebody='someone',everybody='everyone',['вы']='you',['вас']='you',['вам']='you',
    ['он']='he',['она']='she',['оно']='it',['они']='they',['мы']='we',['я']='i'}
for _,word in ipairs({'myself','yourself','yourselves','himself','herself','itself','themselves','ourselves'}) do
    aliases[word]='self'
end
function G.personal(raw,c,prep)
    if not raw or #raw>12 then return end
    local key=G.lower(raw)
    key=aliases[key] or key
    local forms=persons[key]
    c=c or 1
    if not forms or not forms[c] then return end
    if prep and c>1 and c<6 and (key=='he' or key=='she' or key=='it' or key=='they') then
        return 'н'..forms[c]
    end
    return forms[c]
end
local own={my='мо',your='ваш',our='наш',thy='тво',self='сво',his='его',her='её',its='его',their='их'}
local own_end={
    {{'й','его','ему','й','им','ём'},{'я','ей','ей','ю','ей','ей'},
     {'ё','его','ему','ё','им','ём'},{'и','их','им','и','ими','их'}},
    {{'','его','ему','','им','ем'},{'а','ей','ей','у','ей','ей'},
     {'е','его','ему','е','им','ем'},{'и','их','им','и','ими','их'}},
}
-- Possessives here modify inanimate objects and anatomical parts.
function G.possessive(owner,g,c)
    local stem=own[owner]
    if not stem or not g then return end
    if owner=='his' or owner=='her' or owner=='its' or owner=='their' then return stem end
    local series=(owner=='your' or owner=='our') and 2 or 1
    return stem..own_end[series][g][c or 1]
end
local keys={m=1,f=2,n=3,p=4}
local want={coin_action=true,coin_pose=true,coin_shape=true,item_tint=true,item_dye=true,stain_species=true,
    species_intro=true,species_brief=true,app=true,bp=true,facet=true,skill=true,value=true,mact=true,job=true,reason=true,shift=true,mind=true,pref=true,coll=true,chin=true,death=true,wound=true,body=true,conflict=true,has=true,cverb=true,cverb2=true,app_post=true,injury=true,when=true,whenl=true,feat=true,dream=true,app_have=true,mod=true,dispute=true,story=true,sph=true}
want.num=true
want.gear_wood=true
want.fort_m,want.fort_f,want.fort_n,want.fort_p=true,true,true,true
want.fort_work=true
want.fort_activity=true
want.snow_tile=true
want.sky_phase=true
want.gear_solid=true
want.gear_limb=true
want.gear_fish=true
want.gear_fish_many=true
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
want.trade_site=true
want.adventure_intro=true
want.adventure_guidance=true
want.era_beast=true
want.sph_n=true
want.sph_i=true
want.emo_feels=true
want.emo_is=true
-- Short fragments do not have a T record. Keep just the source keys used
-- by Lua, with their original boundary spaces. Both hooks can supply text.
local caption_keys={
    'Tasks','Workers','Craftsman','Chief Medical Dwarf',
    'This creature can be found in ','This creature lives in ',
    'You worship this figure.',"You've known this person your entire life.",
    'You have heard this name suggested as a potential guide to faraway places.',
    'This is your lover.','This is your former spouse.','This is your deceased spouse.',
    'You have recently encountered one of these creatures.',
    'You have encountered these creatures in the past but not recently.',
    'It was last rumored to be ','It is traditionally thought to be ','It was last seen ','held by ','in ',
    'You first heard this ','You last',' heard this ','This event occurred on the ',' in the year ',
    'on the ',' from ',' and ',
    'The force bends the ','The force twists the ','The force pulls the ',' away from ',' out of ',' away',
    ' is ripped into loose shreds!', ' is torn apart!', ' is ripped to shreds!', ' is crushed!',
    ' is smashed into the body, an unrecognizable mass!', ' collapses!', ' splits in gore!',
    ' explodes into gore!', ' is cloven asunder!', ' collapses into a lump of gore!',
    'It concerns ',' as a musical form',' as a poetic form',' as a dance form',
    'For lyrics, the composer has selected ','For musical accompaniment, the choreographer has selected ',
    '"Greetings.  I am ', ', and I have chosen you', ' as my instrument of ', 'The remnants of creation, ',
    ', belong with my followers, ', 'Seek out ', ' and fulfill your destiny."',
    'requested that you','offer your services to','the ascension',
}
local captions,short={},{}
local function add(list,s)
    if not s or s=='' then return end
    for _,other in ipairs(list) do if other==s then return end end
    list[#list+1]=s
end
local function load_captions()
    captions,short={},{}
    for _,key in ipairs(caption_keys) do captions[key]={} end
    for _,file in ipairs({'exe_dict','dictionary','short_ui'}) do
        local f=io.open('df-ru/'..file..'.txt','rb')
        if f then
            for line in f:lines() do
                local key,val=line:match('^([^\t]+)\t([^\r\n]+)')
                if key and file=='short_ui' then
                    local full,compact=val:match('^([^\t]+)\t([^\t]+)$')
                    if full then short[key]={full,compact} end
                elseif captions[key] and not val:find('\t',1,true) then
                    add(captions[key],val)
                end
            end
            f:close()
        end
    end
end
-- Prefer the display dictionary, then the ordinary one. G.labels is sorted
-- by length for matching and cannot tell us which translation to display.
function G.caption(key,fallback)
    return captions[key] and captions[key][1] or fallback
end
function G.labels(key,legacy,address)
    local list={}
    add(list,key)
    for _,s in ipairs(captions[key] or {}) do add(list,s) end
    for _,s in ipairs(legacy or {}) do add(list,s) end
    local pair=short[address]
    if pair then
        for _,s in ipairs(list) do
            if pair[1]==s then add(list,pair[2]) break end
        end
    end
    table.sort(list,function(a,b) return #a>#b end)
    return list
end
-- Translations are data. In particular %, + and parentheses are not
-- pattern operators in captions read from the user's tables.
function G.after_label(s,labels)
    for _,label in ipairs(labels) do
        if #s>#label and s:sub(1,#label)==label then return s:sub(#label+1) end
    end
end
function G.split_label(s,labels,accept)
    for _,label in ipairs(labels) do
        local a,b=s:find(label,1,true)
        while a and b<#s do
            if a>1 and (not accept or accept(s:sub(b+1),label)) then
                return s:sub(1,a-1),s:sub(b+1)
            end
            a,b=s:find(label,b+1,true)
        end
    end
end
function G.literal(s)
    return (s:gsub('(%W)','%%%1'))
end
-- Scan only separators outside quotations, including nested «...» and
-- unfinished quotes in a clipped log row.
function G.boundaries(text,pattern)
    local cursor,quoted,depth=1,false,0
    return function()
        while true do
            local left,right=text:find(pattern,cursor)
            if not right then return end
            for mark in text:sub(cursor,left-1):gmatch('[«»"]') do
                if mark=='"' then quoted=not quoted
                elseif mark=='«' then depth=depth+1
                else depth=math.max(depth-1,0) end
            end
            cursor=right+1
            if not quoted and depth==0 then return left,right end
        end
    end
end
function G.load(path)
    load_captions()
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
    -- Both the role in the unit record and the shorter caption from
    -- reports can appear as a recipient. Add only known missing heads.
    for _,role in ipairs({
        'артист','бумажник','восковщик','глазуровщик','гончар','давильщик',
        'диагност','добытчик','зашивальщик','инкрустатор','каменотёс','камнетёс',
        'камнедел','коробейник','костоправ','красильщик','металлург','насосчик',
        'переплётчик','плавильщик','поташник','холостильщик','щелочник',
        'аббат','архидруид','архитектор','художник','супруг','посредник','командир',
        'вожак','гражданин','декан','губернатор','переводчик','законник','музыкант',
        'священник','архивариус','сержант','оратор','ученик',
        'сын','племянник','кузен','внук',
    }) do
        G.cases[role]=G.cases[role] or {role,role..'а',role..'у',role..'а',role..'ом',role..'е'}
    end
    for _,role in ipairs({
        'делопроизводитель','исполнитель','зашиватель','гость','предводитель',
        'распорядитель','повелитель','обвинитель','представитель','житель',
        'сенешаль','посетитель','писатель','носитель','родитель','истребитель',
    }) do
        local stem=role:sub(1,-2)
        G.cases[role]=G.cases[role] or {role,stem..'я',stem..'ю',stem..'я',stem..'ем',stem..'е'}
    end
    for _,role in ipairs({'аббатиса','супруга','предводительница','истребительница','графиня','герцогиня',
                           'глава','священнослужительница','жена','дедушка','бабушка','внучка','племянница'}) do
        local stem=role:sub(1,-2)
        local soft=role:sub(-1)=='я'
        G.cases[role]=G.cases[role] or {role,stem..((soft or stem:find('[гкхжчшщ]$')) and 'и' or 'ы'),
            stem..'е',stem..(soft and 'ю' or 'у'),stem..((soft or stem:sub(-1)=='ц') and 'ей' or 'ой'),stem..'е'}
    end
    for _,forms in ipairs({
        {'мастер-вор','мастера-вора','мастеру-вору','мастера-вора','мастером-вором','мастере-воре'},
        {'стригаль','стригаля','стригалю','стригаля','стригалём','стригале'},
        {'управленец','управленца','управленцу','управленца','управленцем','управленце'},
        {'осадный расчётчик','осадного расчётчика','осадному расчётчику','осадного расчётчика',
         'осадным расчётчиком','осадном расчётчике'},
        {'главарь','главаря','главарю','главаря','главарём','главаре'},
        {'подмастерье','подмастерья','подмастерью','подмастерья','подмастерьем','подмастерье'},
        {'связной','связного','связному','связного','связным','связном'},
        {'ополчение','ополчения','ополчению','ополчение','ополчением','ополчении'},
        {'жвалы','жвал','жвалам','жвалы','жвалами','жвалах'},
        {'лоб','лба','лбу','лоб','лбом','лбе'},
        {'дочь','дочери','дочери','дочь','дочерью','дочери'},
    }) do
        G.cases[forms[1]]=G.cases[forms[1]] or forms
    end
    local mods=assert(io.open('df-ru/adaptation/modifiers.tsv','rb'))
    for l in mods:lines() do
        local inf=G.words(l:gsub('\r$',''),'\t')
        if #inf==7 then G.modifier[inf[2]]=inf end
    end
    mods:close()
    -- Some full body labels in the game table only decline the first
    -- adjective. Compose both sides from the same inanimate plural.
    for noun,positions in pairs({
        ['ступни']={'','передние','задние','первые','вторые','третьи','четвёртые','пятые'},
        ['копыта']={'','передние','задние'},['клыки']={''},
    }) do
        for _,side in ipairs({'левые','правые'}) do
            for _,position in ipairs(positions) do
                local label=side..' '..(position~='' and position..' ' or '')..noun
                local head,adj,part=G.cases[noun],G.modifier[side],G.modifier[position]
                if G.cases[label] and head and adj and (part or position=='') then
                    local forms={}
                    for c=1,6 do
                        forms[c]=adj[c+1]..' '..(part and part[c+1]..' ' or '')..head[c]
                    end
                    G.cases[label]=forms
                end
            end
        end
    end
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
-- DF puts wear on the outside of the quality marks. The two highest
-- grades are bytes in the game font; neither is punctuation or a space.
local marks='^([xX«{%+%*%-=\15\240]+)'
-- In «во +флягу+» the marks do not affect pronunciation. A preceding
-- possessive or material does: «в её флягу», «в железную флягу».
function G.gear_preposition(p,name)
    if p~='с' and p~='к' and p~='в' and p~='из' then return p end
    local first=G.uncap((name:gsub(marks,'')):match('^[^ ]+') or '')
    if p=='с' and (first=='мной' or first=='всеми' or first:find('^[сзшж][бвгджзклмнпрстфхцчшщ]')
        or first:find('^щ') or first:find('^ль[вдн]')) then return 'со' end
    if p=='к' and (first=='мне' or first=='всем' or first:find('^льв')) then return 'ко' end
    if p=='в' and (first:find('^[вф][бвгджзклмнпрстфхцчшщ]') or first=='рту') then return 'во' end
    if p=='из' and (first=='рта' or first=='ртов' or first=='льда' or first=='льна') then return 'изо' end
    return p
end
function G.gear_marks(s)
    local stack=s:match(' %[%d+%]$') or ''
    local base=s:sub(1,#s-#stack)
    local left=base:match(marks)
    if left and #base>2*#left then
        local right=left:reverse():gsub('«','»'):gsub('{','}')
        if base:sub(-#right)==right then
            -- In "+flask+ filled with +water+" the first pair closes
            -- before the next opens. A single outer pair is also legal.
            local stop=base:find(right..' ',#left+1,true)
            local inner=stop and base:find(' '..left,#left+1,true)
            if inner and stop<inner then return base,'','',stack end
            return base:sub(#left+1,-#right-1),left,right,stack
        end
    end
    return base,'','',stack
end
-- DF uses Latin x / X as *paired* wear marks. Only ignore matched
-- wrappers around translated labels, never an English word or a name.
function G.gear_latin(label)
    if not label:find('[a-zA-Z]') then return false end
    if label:find('[a-wyzA-WYZ]') then return true end
    local rest=label:gsub('([xX]+)([^xX]+)([xX]+)',function(left,body,right)
        if right==left:reverse() and body:find('[А-Яа-яЁё]') then return body end
    end)
    return rest:find('[xX]')~=nil
end
-- After a numeral, the direct cases use 1 пара / 2 пары / 5 пар.
-- In the oblique cases the numeral and the noun share the same case.
function G.pair_unit(n,c)
    local last,teen=n%10,n%100>=11 and n%100<=14
    if not teen and last==1 then return G.inflect('пара',c),2 end
    if not c or c==1 or c==4 then
        return not teen and last>=2 and last<=4 and 'пары' or 'пар',4
    end
    return G.inflect('пары',c),4
end
-- Leave material qualifiers ("из древесины дуба") as written. Decline the
-- head and preceding attributive adjectives, including animate accusatives.
local function inflect(word,index,cases)
    if not word or index==1 or not index or index<1 or index>6 then return word end
    local a=cases[word] or cases[G.uncap(word)]
    if a then return same_case(word,a[index] or word) end
    if word:find(marks) then
        local base,left,right,stack=G.gear_marks(word)
        if left~='' and left~='«' and (left~='{' or cases~=G.cases) then
            return left..inflect(base,index,cases)..right..stack
        end
        if cases~=G.cases then
            -- A decorated container can be followed by unmarked contents.
            left=word:match(marks)
            right=left:reverse():gsub('«','»'):gsub('{','}')
            local stop=word:find(right..' ',#left+1,true)
            if stop and left~='«' then
                return left..inflect(word:sub(#left+1,stop-1),index,cases)..word:sub(stop)
            end
        end
    end
    local count,unit,tail=word:match('^(%d+) (пар[аы]?)( .+)$')
    if count and unit==G.pair_unit(tonumber(count),1) then
        return count..' '..G.pair_unit(tonumber(count),index)..tail
    end
    local special=G.modifier[G.lower(word)]
    if special then return same_case(word,special[index+1]) end
    if not word:find(' ',1,true) then return word end
    if word:find('[a-zA-Z]') and (cases==G.cases or G.gear_latin(word)) then return word end
    local v=G.name_words(word)
    local mods={}
    for i=1,math.min(#v,6) do
        local j=i
        local modifier=G.modifier[G.lower(v[i])]
        for last=math.min(i+3,#v),i,-1 do
            local raw=table.concat(v,' ',i,last)
            local noun=cases[G.uncap(raw)]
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
function G.inflect(word,index)
    return inflect(word,index,G.cases)
end
-- Object slots have extra nouns and inanimate readings of ambiguous
-- terms. The ordinary creature and person dictionaries stay unchanged.
local gear_cases=setmetatable({},{__index=G.cases})
for _,row in ipairs({
    'вилка вилки вилке вилку вилкой вилке',
    'вилки вилок вилкам вилки вилками вилках',
    'лестницы лестниц лестницам лестницы лестницами лестницах',
    'скалка скалки скалке скалку скалкой скалке',
    'скалки скалок скалкам скалки скалками скалках',
    'страница страницы странице страницу страницей странице',
    'страницы страниц страницам страницы страницами страницах',
    'тарелка тарелки тарелке тарелку тарелкой тарелке',
    'тарелки тарелок тарелкам тарелки тарелками тарелках',
    'шарф шарфа шарфу шарф шарфом шарфе',
    'шарфы шарфов шарфам шарфы шарфами шарфах',
    'носки носков носкам носки носками носках',
    'половник половника половнику половник половником половнике',
    'половники половников половникам половники половниками половниках',
    'моргенштерн моргенштерна моргенштерну моргенштерн моргенштерном моргенштерне',
    'моргенштерны моргенштернов моргенштернам моргенштерны моргенштернами моргенштернах',
    'гриф грифа грифу гриф грифом грифе',
    'грифы грифов грифам грифы грифами грифах',
    'пики пик пикам пики пиками пиках',
    'свитки свитков свиткам свитки свитками свитках',
    'вязанки вязанок вязанкам вязанки вязанками вязанках',
    'моток мотка мотку моток мотком мотке',
    'мотки мотков моткам мотки мотками мотках',
    'отрез отреза отрезу отрез отрезом отрезе',
    'отрезы отрезов отрезам отрезы отрезами отрезах',
    'комплект комплекта комплекту комплект комплектом комплекте',
    'комплекты комплектов комплектам комплекты комплектами комплектах',
    'боб боба бобу боб бобом бобе',
    'бобы бобов бобам бобы бобами бобах',
    'кочан кочана кочану кочан кочаном кочане',
    'кочаны кочанов кочанам кочаны кочанами кочанах',
    'горошина горошины горошине горошину горошиной горошине',
    'горошины горошин горошинам горошины горошинами горошинах',
    'фасолина фасолины фасолине фасолину фасолиной фасолине',
    'фасолины фасолин фасолинам фасолины фасолинами фасолинах',
    'виноградина виноградины виноградине виноградину виноградиной виноградине',
    'виноградины виноградин виноградинам виноградины виноградинами виноградинах',
    'образец образца образцу образец образцом образце',
    'образцы образцов образцам образцы образцами образцах',
    'поташ поташа поташу поташ поташом поташе',
    'щёлок щёлока щёлоку щёлок щёлоком щёлоке',
    'стекло стекла стеклу стекло стеклом стекле',
    'хрусталь хрусталя хрусталю хрусталь хрусталём хрустале',
    'опал опала опалу опал опалом опале',
    'талькохлорит талькохлорита талькохлориту талькохлорит талькохлоритом талькохлорите',
    'нейзильбер нейзильбера нейзильберу нейзильбер нейзильбером нейзильбере',
    'перламутр перламутра перламутру перламутр перламутром перламутре',
    'зола золы золе золу золой золе',
    'масса массы массе массу массой массе',
    'бумажник бумажника бумажнику бумажник бумажником бумажнике',
}) do
    local forms=G.words(row,' ')
    gear_cases[forms[1]]=forms
end
gear_cases['вдувные трубки']={'вдувные трубки','вдувных трубок','вдувным трубкам',
    'вдувные трубки','вдувными трубками','вдувных трубках'}
gear_cases['обручальное кольцо']={'обручальное кольцо','обручального кольца','обручальному кольцу',
    'обручальное кольцо','обручальным кольцом','обручальном кольце'}
gear_cases['обручальные кольца']={'обручальные кольца','обручальных колец','обручальным кольцам',
    'обручальные кольца','обручальными кольцами','обручальных кольцах'}
G.modifier['спальный']={'m','спальный','спального','спальному','спальный','спальным','спальном'}
G.modifier['спальные']={'p','спальные','спальных','спальным','спальные','спальными','спальных'}
G.modifier['стоячая']={'f','стоячая','стоячей','стоячей','стоячую','стоячей','стоячей'}
G.modifier['священный']={'m','священный','священного','священному','священный','священным','священном'}
G.modifier['святейший']={'m','святейший','святейшего','святейшему','святейший','святейшим','святейшем'}
G.modifier['сводный']={'m','сводный','сводного','сводному','сводный','сводным','сводном'}
G.modifier['сводная']={'f','сводная','сводной','сводной','сводную','сводной','сводной'}
G.modifier['сводные']={'p','сводные','сводных','сводным','сводные','сводными','сводных'}
G.modifier['собственный']={'m','собственный','собственного','собственному','собственный','собственным','собственном'}
G.modifier['собственная']={'f','собственная','собственной','собственной','собственную','собственной','собственной'}
G.modifier['собственное']={'n','собственное','собственного','собственному','собственное','собственным','собственном'}
G.modifier['собственные']={'p','собственные','собственных','собственным','собственные','собственными','собственных'}
G.modifier['рвотная']={'f','рвотная','рвотной','рвотной','рвотную','рвотной','рвотной'}
G.modifier['древесная']={'f','древесная','древесной','древесной','древесную','древесной','древесной'}
for _,stem in ipairs({'прессованн','очищенн'}) do
    G.modifier[stem..'ый']={'m',stem..'ый',stem..'ого',stem..'ому',stem..'ый',stem..'ым',stem..'ом'}
end
for _,stem in ipairs({'горящ','кричащ','пульсирующ'}) do
    G.modifier[stem..'ий']={'m',stem..'ий',stem..'его',stem..'ему',stem..'ий',stem..'им',stem..'ем'}
end
-- parts.tsv supplies singular forms and two plural cases. Supplement only
-- missing forms, inside a component name, after music.lua has loaded.
local component_cases
local function music_cases()
    local forms=setmetatable({},{__index=gear_cases})
    for key,extra in pairs({
        case={'кожуху','кожухам','кожухами','кожухах'},
        bellows={'мехам','мехам','мехами','мехах'},
        plectrum={'медиатору','медиаторам','медиаторами','медиаторах'},
        blowpipe={'вдувной трубке','вдувным трубкам','вдувными трубками','вдувных трубках'},
        bag={'воздушному мешку','воздушным мешкам','воздушными мешками','воздушных мешках'},
        ['melody pipe']={'мелодической трубке','мелодическим трубкам','мелодическими трубками','мелодических трубках'},
        head={'мембране','мембранам','мембранами','мембранах'},
        bow={'смычку','смычкам','смычками','смычках'},
        mallet={'колотушке','колотушкам','колотушками','колотушках'},
        ['wind chest']={'воздушной камере','воздушным камерам','воздушными камерами','воздушных камерах'},
        console={'пульту','пультам','пультами','пультах'},
        pump={'насосу','насосам','насосами','насосах'},
    }) do
        local p=G.music_part(key)
        if p then
            forms[p.n]={p.n,p.gen,extra[1],p.acc,p.ins,p.pre}
            forms[p.mp]={p.mp,p.mg,extra[2],p.mp,extra[3],extra[4]}
        end
    end
    return forms
end
function G.gear_case(word,index)
    if word and G.music_part and word:find(' для «',1,true) then
        component_cases=component_cases or music_cases()
        return inflect(word,index,component_cases)
    end
    return inflect(word,index,gear_cases)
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

