-- Item cards sometimes mix a translated material, an untranslated clause
-- and a Russian noun in the nominative. Compose the visible description once.
return function(G)
local mat,noun,adj,creature={},{},{},{}
local genders={m=1,f=2,n=3,p=4}
local read=assert(io.open('df-ru/agree.txt','rb'))
for l in read:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if x[1]=='M' then mat[x[2]]=x end
    if x[1]=='N' then noun[x[2]]={x[4] and x[4]~='' and x[4] or x[2],genders[x[3]] or 1} end
    if x[1]=='A' then adj[x[2]]={x[3],x[4],x[5],x[6]} end
    if x[1]=='C' then creature[x[2]]=x[3] end
end
read:close()
-- The executable can attach an English plural ending after replacing the
-- noun. Pair only explicit singular and plural entries in the item lexicon.
-- Consumers must still check that the fragment denotes a common noun.
local plurals={}
local irregular={die='dice',body='bodies',headscarf='headscarves'}
for en,one in pairs(noun) do
    if one[2]~=4 and en:match('^[a-z %-]+$') then
        local alt=irregular[en] or en:gsub('knife$','knives')
        local many=noun[en..'s'] or noun[en..'es'] or noun[alt]
        if many and many[2]==4 and not (one[1]..many[1]):find('[a-zA-Z]') then
            local prior=plurals[one[1]]
            if prior==nil or prior==many[1] then plurals[one[1]]=many[1]
            else plurals[one[1]]=false end
        end
    end
end
G.item_plurals=plurals
local function gen(x)
    return creature[x] or (mat[x] and mat[x][4]) or G.inflect(x,2)
end
local fabrics={['шерстяной']='шерсти',['шерсть']='шерсти',['кожаный']='кожи',['кожа']='кожи',
    ['шёлковый']='шёлка',['шёлк']='шёлка',['костяной']='кости',['кость']='кости',['роговой']='рога',
    ['рог']='рога',['перламутровый']='перламутра',['раковина']='раковины',['бивень']='бивня',
    ['копыто']='копыта',['чешуя']='чешуи',['зуб']='зуба',['копытный']='копыта',['зубной']='зуба',
    ['чешуйчатый']='чешуи',['клыковый']='клыка',['бивневый']='бивня',['клык']='клыка'}
local fibers={['свинохвост']='свинохвоста',['лён']='льна',['рами']='рами',['джут']='джута',
    ['хлопок']='хлопка',['конопля']='конопли',['крапива']='крапивы',['кенаф']='кенафа',
    ['верёвочный тростник']='верёвочного тростника'}
local function parse_material(s,g)
    if not s or s=='' then return '','' end
    s=G.terms.material[s] or s
    -- Built-in jewelry materials can keep their English names both in
    -- matinfo and in the description of an item already in the pack.
    if s=='янтарь' or s=='amber' then return '','из янтаря' end
    if s=='коралл' or s=='coral' then return '','из коралла' end
    if s=='кожа' then return G.agree('кожаный',g),'' end
    if s=='шерсть' then return G.agree('шерстяной',g),'' end
    if s=='шёлк' then return G.agree('шёлковый',g),'' end
    if fibers[s] then return '','из волокон '..fibers[s] end
    local ivory=s:match('^(.-) слоновая кость$')
    if ivory then
        local tissue=ivory=='кабан' and 'клыка ' or 'бивня '
        return '','из '..tissue..gen(ivory)
    end
    local c,what=s:match('^(.-) ([^ ]+)$')
    if c and fabrics[what] and (creature[c] or G.cases[c]) then
        return '','из '..fabrics[what]..' '..gen(c)
    end
    if c and (what=='дерево' or what=='wood' or what=='древесина') then
        if what=='дерево' and (mat[s] or G.cases[s]) then return '','из '..gen(s) end
        if c:find('древесина ',1,true)==1 then return '','из '..gen(c) end
        return '','из древесины '..gen(c)
    end
    local m=mat[s]
    if m then
        local ad=m[5+g]
        if ad and #ad>0 then return ad,'' end
        if m[4] and #m[4]>0 then return '','из '..m[4] end
    end
    if adj[s] then return adj[s][g],'' end
    if s:sub(1,10)=='древесина ' then return '','из древесины '..s:sub(11) end
end
local function article(s)
    local prefix,name=''
    if noun[s] then name=noun[s] end
    for i=1,#s do
        if name then break end
        if s:sub(i,i)==' ' and noun[s:sub(i+1)] then
            prefix=s:sub(1,i-1)
            name=noun[s:sub(i+1)]
        end
    end
    if not name then return end
    local g=name[2]
    local side=prefix:match(' ([^ ]+)$') or prefix
    local body=name[1]
    if side=='левый' or side=='правый' or side=='left' or side=='right' then
        local direction=side=='left' and 'левый' or side=='right' and 'правый' or side
        body=G.agree(direction,g)..' '..body
        prefix=G.trim(prefix:sub(1,#prefix-#side))
    end
    local mod,tail=parse_material(prefix,g)
    if not mod then return end
    if mod~='' then body=mod..' '..body end
    if tail~='' then body=body..' '..tail end
    return body,g
end
-- In a mixture the material belongs in the same list as the bark, leaves
-- and roots. Emerald dye is named for its colour, not for the mineral.
local ingredients={
    ['морковный краситель']='моркови',['арбузный краситель']='арбуза',
    ['виноградный краситель']='винограда',['клюквенный краситель']='клюквы',
    ['черничный краситель']='черники',['голубичный краситель']='голубики',
    ['ежевичный краситель']='ежевики',['малиновый краситель']='малины',
}
local function dye_text(s)
    local mix=s:match('^смесь (.+)') or s:match('^a mixture of (.+)')
    s=mix or s
    s=s:gsub(', and ',', '):gsub(' and ',', ')
    local all,materials={},{}
    local common=true
    for _,raw in ipairs(G.words(s,', ')) do
        local v=G.d.item_dye and G.d.item_dye[raw] or raw
        if not v:find('краситель',1,true) then return end
        local ingr=v:match('^краситель из (.+)$') or ingredients[v]
        all[#all+1]=v
        if ingr then materials[#materials+1]=ingr else common=false end
    end
    if common and #materials>1 then return 'Смешаны красители из '..G.list(materials) end
    if #all>1 then return 'Смешаны '..G.list(all) end
    if #all==1 then return 'Использован '..all[1] end
end
local function tinted(thread,c,d)
    local colour=G.d.item_tint and G.d.item_tint[c] or c
    if colour:find('[a-zA-Z]') then return end
    local dyes=dye_text(d)
    if not dyes then return end
    local lead=thread and 'Цвет нити — ' or 'Цвет — '
    if colour:match('^цвета ') then lead=thread and 'Нить ' or 'Предмет ' end
    return lead..colour..'. '..dyes
end
local wet={
    ['water']='На поверхности капли воды',['вода']='На поверхности капли воды',
    ['dirty water']='На поверхности капли грязной воды',['mud']='На поверхности грязь',
    ['snow']='Предмет припорошен снегом',['ice']='На поверхности наледь',['dust']='Предмет запылился',
    ['salt water']='На поверхности капли солёной воды',['stagnant water']='На поверхности капли стоячей воды',
    ['blood']='На поверхности кровь',['sweat']='На поверхности пот',['vomit']='На поверхности рвотные массы',
    ['tears']='На поверхности следы слёз',['slime']='На поверхности слизь',['magma']='На поверхности магма',
}
for native,en in pairs({['грязная вода']='dirty water',['солёная вода']='salt water',
                        ['стоячая вода']='stagnant water',['снег']='snow',['грязь']='mud',
                        ['лёд']='ice',['пыль']='dust',['магма']='magma'}) do
    wet[native]=wet[en]
end
local function coated(s)
    if wet[s] then return wet[s] end
    local e=G.encounters
    if e then
        local label=e.spatter_label(s,math.huge) or e.substance(s,false,false)
        if label then return 'На поверхности '..label end
    end
    for _,q in ipairs({{'blood','кровь'},{'кровь','кровь'},{'pus','гной'},{'sweat','пот'},{'vomit','рвотные массы'},{'tears','слёзы'},{'ichor','сукровица'},{'spittle','слюна'},{'venom','яд'},{'slime','слизь'},{'goo','слизь'}}) do
        local kind=s:match('^(.-) '..q[1]..'$')
        if kind and not kind:find('[a-zA-Z]') then return 'На поверхности '..q[2]..' '..gen(kind) end
    end
    if not s:find('[A-Za-z]') then return 'На поверхности — '..s end
end
-- The executable can translate the quality before it assembles the rest
-- of a native item card ("This is a превосходного качества гранит дверь").
-- Recognise that slot only. Russian sentences and quoted names may use
-- these same adjectives in their ordinary sense.
local grade_prefix={
    ['хорошего качества']='well-crafted',
    ['замечательного качества']='finely-crafted',
    ['превосходного качества']='superior quality',
    ['необыкновенный']='exceptional',
    ['шедевральный']='masterful',
}
local function quality_parts(item,translate)
    if translate then
        for prefix,key in pairs(grade_prefix) do
            if item:sub(1,#prefix+1)==prefix..' ' then
                item=key..item:sub(#prefix+1)
                break
            end
        end
    end
    for key,text in pairs(G.terms.quality) do
        if item:sub(1,#key+1)==key..' ' then
            item=item:sub(#key+2)
            -- DF appends a maker in the nominative after a masculine
            -- verb even for feminine nouns. Keep that name intact.
            if key=='masterful' or key=='masterfully crafted' then
                local product,maker=item:match('^(.-) создан (.+)$')
                if not product then product,maker=item:match('^(.-) created by (.+)$') end
                if maker and (not product:find('[«"]') or G.gem_name(product)) then
                    return product,' '..text,maker
                end
            end
            return item,' '..text
        end
    end
    return item,''
end
-- The native item name puts the contents first and the material in
-- parentheses, e.g. "грибница толстошлемника Bag (лама шерстяной)".
local function filled(s)
    local contents,container,material=s:match('^(.+) ([Bb]ag) %(([^()]+)%)$')
    if not contents then contents,container,material=s:match('^(.+) (бочка) %(([^()]+)%)$') end
    if not contents or contents:find('[a-zA-Z]') or not G.cases[G.uncap(contents)] then return end
    local kind=container=='бочка' and container or 'мешок'
    local label=article(material..' '..kind)
    if label then return label,G.uncap(contents),kind,material,contents end
end
-- DF names an individual mechanism in the plural. Keep grouped rows
-- plural and change only a single item's own label and description.
local function mechanism_name(raw)
    local material=raw:match('^(.+) механизмы$')
    if material then return article(material..' механизм') end
end
function G.mechanism_row(item,x,y,cap,text,paint)
    if not item or item:getType()~=df.item_type.TRAPPARTS or item:getStackSize()~=1 then return end
    local raw=dfhack.items.getDescription(item,0)
    local one=mechanism_name(raw)
    if not one then return end
    local old=text(x,y,cap):gsub(' +$','')
    local many=article(raw)
    -- Masterwork stars are graphical tiles. Leave both in place.
    if item:getQuality()==5 and old:sub(1,1)==' ' then
        x,cap=x+1,cap-2
        old=old:sub(2)
    end
    if old~=raw and old~=many then
        local full=dfhack.items.getDescription(item,0,true)
        local a,b=full:find(raw,1,true)
        if not a then return end
        local left,right=full:sub(1,a-1),full:sub(b+1)
        if old~=full and (not many or old~=left..many..right) then return end
        one=left..one..right
    end
    if #one<=cap then paint(x,y,old,one) end
end

local function matches_heading(value,shown)
    if value==shown then return true end
    return shown:sub(-3)=='...' and #shown>=12 and value:sub(1,#shown-3)==shown:sub(1,-4)
end
function G.filled_heading(item,x,y,cap,text,paint)
    local raw=dfhack.items.getDescription(item,0)
    local label,contents,kind,mat,topic=filled(raw)
    if not label then return end
    local old=text(x,y,cap):gsub(' +$','')
    local decorated=dfhack.items.getDescription(item,0,true)
    local a,b=decorated:find(raw,1,true)
    if not a then return end
    local left,right=decorated:sub(1,a-1),decorated:sub(b+1)
    local alt=G.cap(kind)..': '..topic..' ('..mat..')'
    -- Some stock labels were already expanded before DF clipped the
    -- title of the sheet. Accept only the same vessel and contents.
    local prefix=left..G.cap(label:gsub(' из волокон ',' из '))..': '
    if not matches_heading(decorated,old) and not matches_heading(left..alt..right,old)
        and not matches_heading(prefix..contents..right,old) and not matches_heading(prefix..topic..right,old) then return end
    local prep=contents:match('^с[кмлтп]') and ' со ' or ' с '
    local with=prep..G.inflect(contents,5)
    local title=label..with
    if #title+#left+#right>cap then title=kind..with end
    if #title+#left+#right>cap then title=label end
    if #title+#left+#right<=cap then paint(x,y,old,left..title..right) end
end
-- The native link can be shorter than the material name. Resolve the
-- actual container and leave the separate view button at x+41 intact.
function G.fort_storage(item,x,h,text,paint)
    if h<25 then return end
    local old=text(x,20,40):gsub(' +$','')
    if old:sub(1,3)~='In ' or text(x+41,20,8)~='Смотреть' then return end
    local box=dfhack.items.getContainer(item)
    if not box then return end
    local raw=dfhack.items.getDescription(box,0)
    local name=filled(raw) or article(raw)
    if not name or name:find('[a-zA-Z]') then return end
    local loc=G.inflect(name,6)
    local label=loc~=name and 'В '..loc or 'Место: '..name
    if #label<=40 then paint(x,20,old,label) end
end
-- Resource sheets use the same generated reaction names as workshops.
-- Match the reaction id and the existing label before changing its case.
local use_verb={make='Изготовить: ',assemble='Собирать ',forge='Ковать '}
function G.fort_uses(v,x,h,text,paint)
    if h<26 or x<0 or #v.item_use==0 or #v.item_use~=#v.item_use_reaction_index then return end
    local y
    for _,row in ipairs({19,23}) do
        if text(x,row,11)=='Применения:' then y=row+2 break end
    end
    if not y then return end
    local reactions=df.global.world.raws.reactions.reactions
    for i,n in ipairs(v.item_use_reaction_index) do
        if y+i>=h-3 then break end
        if n>=0 and n<#reactions then
            local r=reactions[n]
            local raw=v.item_use[i].value
            if r.code:match('^MAKE_ENT%d+ IN') and raw==G.cap(r.name) then
                local label=G.music_job(r.name)
                if label and #label<=54 then
                    local old=text(x,y+i,54):gsub(' +$','')
                    local verb,who,noun=r.name:match('^(%a+) ([^ ]+) (.+)$')
                    local part=G.music_part(noun)
                    local alt=part and use_verb[verb] and use_verb[verb]..part.n..' '..who
                    if old==raw or old==alt then paint(x,y+i,old,label) end
                end
            end
        end
    end
end
local colours={}
for _,name in pairs(G.d.item_tint or {}) do colours[name]=true end
local harvest={}
for _,name in pairs(G.d.harvest or {}) do harvest[name]=true end
local function sentence(s,ctx)
    local plural=s:match('^These are (.+)$')
    if plural then
        if plural:find(' механизмы',1,true) then
            local raw,quality,maker=quality_parts(plural,true)
            local one=mechanism_name(raw)
            if one then
                return 'Это '..one..quality..(maker and '. Создатель — '..maker or '')
            end
        end
        local gem=G.gem_name(plural,'SMALLGEM')
        if gem then return 'Это '..gem end
    end
    local item=s:match('^This is an? (.+)$') or s:match('^This is the (.+)$')
        or s:match('^It is an? (.+)$') or s:match('^Это (.+)$')
    if item then
        if ctx.music then return 'Это '..ctx.music end
        local quality,maker
        item,quality,maker=quality_parts(item,not s:find('^Это '))
        if maker then quality=quality..'. Создатель — '..maker end
        local gem=G.gem_name(item)
        if gem then return 'Это '..gem..quality end
        local container,contents=filled(item)
        if container then
            ctx.first=container
            return 'Это '..container..quality..'. Внутри — '..contents
        end
        local ru,g=article(item)
        if ru then
            ctx.first=ru ctx.g=g
            return 'Это '..ru..quality
        end
        if G.describe_supply then
            local supply=G.describe_supply(item)
            if supply then return supply..quality end
        end
        -- Unknown mod names stay untouched. A complete Cyrillic phrase can
        -- already be correctly inflected even when absent from agree.txt.
        local bare=item:gsub('«[^»]+»',''):gsub('"[^"]+"','')
        if bare:find('[А-Яа-яЁёоп]') and not bare:find('[A-Za-z{}%[%]]') then
            return 'Это '..item..quality
        end
    end
    local mass=s:match('^This is (.+)$') or s:match('^These are (.+)$')
    if mass then
        if harvest[mass] then return 'Это '..mass end
        local name,g=article(mass)
        if name then ctx.first=name ctx.g=g return 'Это '..name end
        if mat[mass] and mat[mass][3] and mat[mass][3]~='' then return 'Это '..mat[mass][3] end
    end
    local colour=s:match('^Этот материал %- (.+)$')
    if colour and colours[colour] then return 'Цвет материала — '..colour end
    if ctx.music and G.music_phrase then
        local line=G.music_phrase(s)
        if line then return line end
    end
    local m=s:match('^Он сделан из (.+) ткань$') or s:match('^It is made from (.+) cloth$')
    if m then
        local _,t=parse_material(m,3)
        if t and t~='' then
            if ctx.first and ctx.first:find(t,1,true) then return '' end
            return 'Ткань '..t
        end
        if not m:find('[A-Za-z]') then return 'Ткань из '..gen(m) end
    end
    local c,d=s:match('^Нить (.-) with (.+)$')
    if not c then c,d=s:match('^The thread is (.-) with (.+)$') end
    if c then return tinted(true,c,d) end
    c,d=s:match('^Этот предмет %- (.-) with (.+)$')
    if not c then c,d=s:match('^The object is (.-) with (.+)$') end
    if not c then c,d=s:match('^The item is (.-) with (.+)$') end
    if c then return tinted(false,c,d) end
    local substance=s:match('^It is покрытый with (.+)$') or s:match('^It is covered with (.+)$')
    if substance then return coated(substance) end
end
-- DF describes a statue twice, once in its item name and once as an
-- image. The second sentence can add a number absent from the first.
local image_counts={
    two='двух',three='трёх',four='четырёх',five='пяти',six='шести',seven='семи',
    eight='восьми',nine='девяти',ten='десяти',eleven='одиннадцати',twelve='двенадцати',
}
local figure_numbers={two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,eleven=11,twelve=12}
local subjects={
    ['забытый зверь']='забытого зверя',['забытые звери']='забытых зверей',
    ['бука']='буки',['буки']='бук',
}
-- Generated creatures use adjectives that never occur in the raw
-- creature list. Limit this fallback to known heads and endings.
local generated={
    ['демон']='демона',['дьявол']='дьявола',['титан']='титана',
    ['демоны']='демонов',['дьяволы']='дьяволов',['титаны']='титанов',
    ['чудища']='чудищ',['исчадия']='исчадий',['чудовища']='чудовищ',
    ['чудовище']='чудовища',
}
local function generated_subject(name)
    local stem,ending,head=name:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя%-]+)(..) ([^ ]+)$')
    local noun=generated[head]
    if not noun then return end
    local plural=head:match('[ыая]$')
    if plural and (ending=='ые' or ending=='ие') then
        return stem..(ending=='ые' and 'ых ' or 'их ')..noun
    elseif not plural and (ending=='ый' or ending=='ой' or ending=='ое') then
        return stem..'ого '..noun
    end
end
local function statue(s)
    local material,topic=s:match('^(.+) статуя of (.+)$')
    if not material or s:find('[«"]') then return end
    local body=article(material..' статуя')
    if not body then return end
    local name=topic:gsub('^an? ','')
    if name:find('[a-zA-Z]') or name=='' then return end
    local genitive=subjects[name] or creature[name] or G.creature_form(name,2)
    if genitive==name and not creature[name] and not G.cases[name] then
        genitive=generated_subject(name)
        local animal=name:match('^(.-)%-оборотень$') or name:match('^(.-)%-оборотни$')
        if animal and (creature[animal] or G.cases[animal]) then
            genitive=gen(animal)..(name:match('оборотни$') and '-оборотней' or '-оборотня')
        end
    end
    return {base=body,material=material,topic=topic,name=name,genitive=genitive}
end

-- Image quality belongs to the design, independently of item quality.
-- The "n" of "an image" survives when DF translates just the article.
local designs={
    ['n']='',['']='',
    ['хорошего исполнения']='хорошо',
    ['замечательного исполнения']='искусно',
    ['превосходного исполнения']='превосходно',
    ['необыкновенного исполнения']='с исключительным мастерством',
    ['шедеврального исполнения']='мастерски',
}
-- Historical figures can be followed by a pose, a separate event
-- caption, or both. Preserve the wording of names and the two titles
-- of a named event. Unknown continuations are left to DF.
local function god_image(subject)
    local name,spheres,form=subject:match('^(.-), божество (.-), изображаемое как (.+)$')
    if not name then return end
    local icon,others=form:match('^(.-) and (.+)$')
    form=icon or form
    if form:find('[a-zA-Z]') then return end
    local words={}
    for _,word in ipairs(G.words(spheres:gsub(', and ',', '):gsub(' and ',', '):gsub(' и ',', '),', ')) do
        words[#words+1]=G.gen(word)
    end
    local gender,shape=form:match('^%((.)%.%) (.+)$')
    local body
    if shape=='человек' then body=gender=='м' and 'мужчины' or gender=='ж' and 'женщины' end
    if not body and shape and G.cases[shape] then
        body=G.gen(shape)..(gender=='м' and ' мужского пола' or gender=='ж' and ' женского пола' or '')
    end
    body=body or G.gen(form)
    return 'Божество '..G.list(words)..' '..name..' изображено в облике '..body,others
end

local small_groups={['дварфы']='дварфа',['эльфы']='эльфа',['гоблины']='гоблина',
    ['люди']='человека',['кобольды']='кобольда'}
local numerals={two='два',three='три',four='четыре',five='пять',six='шесть',seven='семь',
    eight='восемь',nine='девять',ten='десять',eleven='одиннадцать',twelve='двенадцать'}
local function statue_action(shared,clause,deity)
    clause=clause:gsub('^[Tt]he ','')
    local line,actor,object=shared.action(clause)
    if not line and deity then
        local who,be,name=clause:match('^(.+) ([a-z]+) преклоняются себя перед (.+)$')
        if name==deity and (be=='are' or be=='is') then
            actor,object=who,name
            line=shared.figures(who)..(be=='are' and ' падают' or ' падает')..' ниц перед божеством '..name
        end
    end
    if not line then return end
    local n,group=actor:match('^([a-z]+) (.+)$')
    if numerals[n] then
        local name=figure_numbers[n]<=4 and small_groups[group] or figure_numbers[n]>4 and G.cases[group] and G.gen(group)
        local original=shared.figures(actor)
        if name and line:sub(1,#original)==original then
            line=numerals[n]..' '..name..line:sub(#original+1)
        end
    end
    return line,actor,object
end

local function statue_scene(art,subject,tail)
    local shared=G.artwork
    if not shared or not subject:find(art.name,1,true) then return end
    local act,history=G.trim(tail):match('^(.-)(Работа относится к .+)%.$')
    local event=history and shared.event(history)
    if history and (not event or event:find('[A-Za-z]')) then return end
    act=G.trim(act or tail)
    local lines={}
    local merged=false
    local god,company=god_image(subject)
    if god then lines[1]=god end
    local actor,race,rest=subject:match('^(.+) the (.-) and (.+)$')
    if act~='' then
        if act:sub(-1)~='.' then return end
        for clause in act:gmatch('([^%.]+)%.') do
            clause=G.trim(clause)
            local line,agent,object=statue_action(shared,clause,god and art.name)
            local center,crowd=shared.surround(clause)
            if center then
                local others=crowd:gsub('^[Tt]he ','')
                local _,counted=shared.counted(others)
                local group=shared.figures(others)
                local circle=counted or (G.cases[group] and G.gen(group))
                if not circle then return end
                local endnote=' в окружении '..circle
                if #lines>0 and lines[#lines]:sub(1,#center+1)==center..' ' then
                    lines[#lines]=lines[#lines]..endnote
                else
                    local title=actor==center and race..' '..center or shared.figures(center)
                    lines[#lines+1]=G.cap(title)..endnote
                end
            elseif not line or line:find('[A-Za-z]') then return
            elseif actor and object==actor and agent and event and
                    history:find('the killing of the '..race..' '..actor..' by ',1,true)
                    and event:find(actor,1,true) and event:find(G.cap(shared.figures(agent)),1,true)
                    and line:find(' сражает ',1,true) and event:find(' убивает ',1,true) then
                -- The action is the same killing that is dated below.
                event=event:gsub(' убивает ',' сражает ',1)
                event=event:gsub(' в «([^«»]+)» %(([^%)]+)%)','. Место — «%1» (%2)',1)
                merged=true
            elseif actor and agent==actor and object and shared.figures(object)==shared.figures(rest) then
                lines[#lines+1]=G.cap(race)..' '..line
            else
                if not god and #lines==0 then lines[1]='На статуе — '..shared.figures(subject) end
                lines[#lines+1]=G.cap(line)
            end
        end
    end
    if company and not act:find(company,1,true) then
        lines[#lines+1]='Рядом — '..shared.figures(company)
    end
    if #lines==0 and not merged then lines[1]='На статуе — '..shared.figures(subject) end
    if event then lines[#lines+1]=event end
    local value=table.concat(lines,'. ')
    if value=='' or value:find('[A-Za-z]') then return end
    return value..'.'
end

local function statue_text(s)
    local item,design,subject,source,tail=s:match('^This is an? (.-статуя of .-)%.%s+Предмет это(.-) изображение of (.-) in ([^%.]+)%.%s*(.*)$')
    if not item then return end
    local style=designs[G.trim(design)]
    if not style then return end
    local material,artist=source:match('^(.-) by (.+)$')
    local quality,maker
    item,quality,maker=quality_parts(item,true)
    local art=statue(item)
    if not art or art.material~=(material or source) then return end
    local count,rest=subject:match('^([a-z]+) (.+)$')
    local quantity=image_counts[count]
    local result='Это '..art.base..quality
    if tail~='' or (quantity and rest or subject:gsub('^an? ',''))~=art.name then
        local scene=statue_scene(art,subject,tail)
        if not scene then return end
        result=result..'. '..scene
        if style~='' then result=result..' Изображение выполнено '..style..'.' end
    elseif art.genitive then
        local who=(quantity and quantity..' ' or '')..art.genitive
        if style=='' then result=result..' с изображением '..who..'.'
        else result=result..'. Изображение '..who..' выполнено '..style..'.' end
    else
        result=result..'. На статуе — '..art.name..'.'
        if quantity then result=result..' Число фигур — '..figure_numbers[count]..'.' end
        if style~='' then result=result..' Изображение выполнено '..style..'.' end
    end
    if maker and artist and maker~=artist then
        return result..' Создатель статуи — '..maker..'. Автор изображения — '..artist..'.'
    end
    if maker or artist then result=result..' Автор — '..(maker or artist)..'.' end
    return result
end

local function statue_caption(raw,shown,cap,decorated)
    local art=statue(raw)
    if not art then return end
    local a,b=(decorated or raw):find(raw,1,true)
    local left=a and decorated and decorated:sub(1,a-1) or ''
    local right=b and decorated and decorated:sub(b+1) or ''
    local function matches(value)
        return matches_heading(value,shown)
    end
    local translated=art.base..' of '..art.topic
    local function known(value)
        if matches(value) then left,right='','' return true end
        return matches(left..value..right)
    end
    if not known(raw) and not known(translated) then
        -- DF-RU can agree a plural adjective as singular when the noun
        -- itself does not change, e.g. гигантские кенгуру. Keep the
        -- number from the native description, never from that rendering.
        local word,tail=art.name:match('^([^ ]+) (.+)$')
        if not word or not adj[word] or adj[word][4]~=word then return end
        local recognized=false
        for i=1,3 do
            local alias=adj[word][i]..' '..tail
            if creature[alias] and known(art.base..' of '..alias) then recognized=true break end
        end
        if not recognized then return end
    end
    local suffix=art.genitive and ' '..art.genitive or ' — '..art.name
    local limit=cap-#left-#right
    local value=art.base..suffix
    if #value>limit then value='статуя'..suffix end
    if #value>limit then value=G.cap(art.name) end
    if #value>limit then value=value:sub(1,limit-3):gsub(' +$','')..'...' end
    return left..value..right
end

function G.statue_row(item,x,y,cap,text,paint)
    if not item or item:getType()~=df.item_type.STATUE then return end
    local old=text(x,y,cap):gsub(' +$','')
    -- DF renders the masterwork stars as graphics-only tiles. Keep
    -- their spaces intact instead of treating them as part of the name.
    if item.quality==5 and old:sub(1,1)==' ' then
        x,cap=x+1,cap-2
        old=old:sub(2)
    end
    if not old:find(' of ',1,true) and not old:find('...',1,true) then return end
    local raw=dfhack.items.getDescription(item,0)
    -- Material agreement can leave the original longer than the space
    -- before the buttons. Match the entire old string before clearing it.
    if #old>=cap-1 and old:sub(-3)~='...' then
        local full=text(x,y,cap+16)
        old=full:match('^(.-)  ') or full
    end
    local label=statue_caption(raw,old,cap,dfhack.items.getDescription(item,0,true))
    if label then paint(x,y,old,label) end
end

local function description(s,kind,count)
    if kind and G.harvest_description then
        local text=G.harvest_description(s,kind,count)
        if text then return text end
    end
    if s:find('статуя of ',1,true) then
        local art=statue_text(s)
        if art then return art end
    end
    if G.coin_description and s:find(' валюта ',1,true) then
        local money=G.coin_description(s)
        if money then return money end
    end
    if G.relic_description and (s:find('ремесленникство',1,true) or s:find('Текстовая часть состоит',1,true)
        or s:find('На предмете написано ',1,true) or s:find('На плите начертано',1,true)
        or s:find('-переплётный кодекс',1,true) or s:find('пергаментный свиток',1,true)
        or s:find('Этот предмет угрожает шипами из ',1,true) or s:find('Этот предмет украшен ',1,true)) then
        local text=G.relic_description(s)
        if text and text~=s then return text end
    end
    local out={}
    local ctx={music=G.music_title and G.music_title(s)}
    local found=false
    for raw,delim in (s..'\1'):gmatch('(.-)([%.%!%?\1]+)') do
        local part=G.clean(raw)
        if part~='' then
            local ru=sentence(part,ctx)
            if ru then found=true end
            if ru~='' then out[#out+1]=(ru or part)..delim:gsub('\1','') end
        end
    end
    if found then return table.concat(out,' ') end
end
local last={}
local function card(p)
    if not p.open or #p.viewing_itid==0 or p.description_width<10 or #p.description.text==0 then
        last={} return
    end
    local s=p.raw_description
    if not s or #s==0 or s:find('[',1,true) then return end
    local w,id=p.description_width,p.viewing_itid[0]
    if last.s~=s or last.w~=w or last.id~=id then
        local item=df and df.item and df.item.find(id)
        local kind=item and df.item_type[item:getType()]
        local plant=kind=='PLANT' or kind=='SEEDS' or kind=='PLANT_GROWTH'
        local res=description(s,kind,plant and item:getStackSize())
        last={s=s,w=w,id=id}
        if res and #res>0 then
            last.text=res
            last.lines=G.wrap(res,w-1)
            last.long=s:find('статуя of ',1,true) or
                (s:find(' валюта ',1,true) and s:find(' с года %d+%.') and s:find(' стороне монеты ',1,true))
        end
    end
    return last
end
local function matches(box,lines)
    if #box.text<#lines then return false end
    for i,word in ipairs(box.text) do
        if word.value~=(lines[i+1] or '') then return false end
    end
    return true
end
local function show(p,setbox)
    local c=card(p)
    if c and c.text and not matches(p.description,c.lines) then setbox(p.description,c.text,c.w-1) end
end
-- DF can reconstruct a sheet between the update tick and rendering. Cover
-- this frame only if the underlying box still contains the original text.
-- Coin and statue sheets have an eight-line window. Use the existing scroll offset
-- and never change which part of the description the player has selected.
function G.item_refresh(p,w,h,text,paint)
    if w<114 or h<24 or not p.open or #p.viewing_itid~=1 or p.description_width~=54 then return end
    local n=#p.description.text
    if n==0 then return end
    local c=card(p)
    if not c or not c.lines then return end
    local start=p.scroll_position_description
    if not c.long and (n>6 or #c.lines>6 or start~=0) then return end
    if start<0 or start>=n or matches(p.description,c.lines) then return end
    local native={}
    for _,word in ipairs(p.description.text) do native[#native+1]=word.value end
    if G.clean(table.concat(native,' '))~=G.clean(c.s) then return end
    local x=w-96
    -- The built-in substitution can widen a 54-column line by two cells.
    -- Leave frame borders, the description scrollbar and action rows alone.
    for i=1,math.min(8,math.max(n,#c.lines)-start) do
        local y=9+i
        -- A native material substitution can move this line two cells
        -- left on a narrow sheet. Clear only a confirmed overhang.
        local prefix='Он сделан из '
        local line=native[start+i]
        if line and line:sub(1,#prefix)==prefix and text(x-2,y,#prefix)==prefix then
            paint(x-2,y,'Он','  ')
        end
        local old=text(x,y,56):gsub(' +$','')
        local updated=c.lines[start+i] or ' '
        if old~='' or updated~=' ' then paint(x,y,old,updated,x,10) end
    end
end
G.item_name=article
G.item_genitive=gen
G.material_name=function(s,body,g)
    local mod,tail=parse_material(s,g)
    if not mod then return body..' из '..G.gen(s) end
    return (mod~='' and mod..' ' or '')..body..(tail~='' and ' '..tail or '')
end
return {item_show=show,item_desc=description,item_name=article}
end

