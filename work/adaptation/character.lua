-- Readable Russian for the character creation text boxes.
return function(G)
local D=G.d
local P=G.pron
local me={'он','она','оно'}
local keyP={'he','she','it'}
local keyObj={'him','her','it'}
local keyPos={'his','her','its'}
local dict={}
-- Old text boxes may already contain the native translation of one
-- complete predicate. Resolve it through the same gendered rule as DF's
-- original, including when a conflict follows it after a comma.
local native_facets={
    ['is немного сварливый']='is somewhat quarrelsome',
    ['порой ворчит']='is somewhat quarrelsome',
    ['часто действует с состраданием']='often acts with compassion',
    ['из тех, кому заметно не хватает упорства']='has a noticeable lack of perseverance',
    ['имеет чувство долга']='has a sense of duty',
    ['не ищет острых ощущений']="doesn't seek out excitement",
}
-- Match complete value clauses, never isolated words like "семья" or
-- "генерал". Several native translations contain commas of their own.
local native_values={
    ['высоко ценит преданность']='greatly prizes loyalty',
    ['высоко ценит семью']='values family greatly',
    ['считает дружбу одним из лучших аспектов жизни']='sees friendship as one of the finer things in life',
    ['глубоко уважает артистов и их работу']='greatly respects artists and their works',
    ['уважает честные поступки и игру по правилам']='respects fair-dealing and fair-play',
    ['ценит сотрудничество']='values cooperation',
    ['ценит военное мастерство']='values martial prowess',
    ['values martial умения']='values martial prowess',
    ['values независимость']='values independence',
    ['ценит романтику']='values romance',
    ['ценит романтические отношения']='values romance',
    ['ценит самоконтроль']='values self-control',
    ['ценит самообладание']='values self-control',
    ['верит в высокий идеал правдивости']='believes that honesty is a high ideal',
    ['глубоко уважает тех, кто упорно трудится на своей работе']='deeply respects those that work hard at their labors',
    ['уважает торговлю']='respects commerce',
    ['считает веселье и вечеринки достойным времяпрепровождением']='finds merrymaking and partying worthwhile activities',
    ['считает, что обычно война лучше мира']='believes war is preferable to peace in general',
    ['не любит природу']='has a deep dislike of the natural world',
    ['презирает преданность']='disdains loyalty',
    ['считает романтику неприятной']='finds romance distasteful',
    ['считает тех, кто подавляет свои порывы, немного надменными']='finds those that deny their impulses somewhat stiff',
    ['не любит сотрудничать']='dislikes cooperation',
    ['ценит гармоничное существование']='values a harmonious existence',
    ['считает стремление к знаниям очень важным']='views the pursuit of knowledge as deeply important',
    ['очень не любит соперничество']='deeply dislikes competition',
    ['считает дружбу обременительной']='finds friendship burdensome',
    ['считает омерзительным само понятие жертвования собой ради других']='thinks that the entire concept of sacrifice for others is truly disgusting',
    ['видит в тяжёлой работе пустую трату времени']='sees working hard as a foolish waste of time',
    ['sees working hard as a foolish waste of время']='sees working hard as a foolish waste of time',
    ['рассматривает стойкость перед лицом невзгод как тупое упрямство и ограниченность']='sees perseverance in the face of adversity as bull-headed and foolish',
    ['не особенно беспокоится о войне или мире']="doesn't particularly care between war and peace",
    ['считает самоанализ важным']='sees introspection as important',
    ['ценит правдивость']='values honesty',
    ['считает коварство и хитрость нечестными и довольно жалкими']='sees guile and cunning as indirect and somewhat worthless',
    ['really respects those that take the time to освоить умение']='really respects those that take the time to master a skill',
    ['values leisure время']='values leisure time',
    ['values сотрудничество']='values cooperation',
    ['values боевая доблесть']='values martial prowess',
    ['values a harmonious существование']='values a harmonious existence',
    ['respects коммерция']='respects commerce',
    ['believes war is preferable to peace in генерал']='believes war is preferable to peace in general',
    ['disdains верность']='disdains loyalty',
    ['dislikes сотрудничество']='dislikes cooperation',
    ['values семья']='values family',
    ['finds maintaining decorum a silly, fumbling waste of время']='finds maintaining decorum a silly, fumbling waste of time',
    ['prefers a шумный, bustling life to boring days without activity']='prefers a noisy, bustling life to boring days without activity',
}
local function add_rule(group,g,src,rus)
    local keys={p=keyP[g],pos=keyPos[g],obj=keyObj[g],refl='себя',X='craft'}
    local en=src:gsub('{([A-Za-z]+)}',keys)
    local ru=G.render(rus,g)
    local dst=dict[g][group]
    dst[en]=ru
    if group=='value' then
        if src:find('{X}ship',1,true) then
            for _,word in ipairs({'craftsmanship','craftsdwarfship','ремесленникship','ремеслодварфship'}) do
                dst[(en:gsub('craftship',word))]=ru
            end
        end
    end
    -- Mixed boxes can contain an already translated predicate beside an
    -- English conjunction. Do not look up individual words inside it.
    dst[ru]=ru
    -- At the start of a wrapped line the game can omit the article.
    -- Index only variants of complete, known statements.
    if group=='value' or group=='facet' or group=='conflict' then
        for i in en:gmatch('() the ') do dst[en:sub(1,i)..en:sub(i+5)]=ru end
    end
    if src:find('{obj}',1,true) then dst[(src:gsub('{obj}','себя'):gsub('{([A-Za-z]+)}',keys))]=ru end
    if src:find('{refl}',1,true) then dst[(en:gsub('себя',keyObj[g]..'self'))]=ru end
end
for g=1,3 do
    dict[g]={}
    for _,k in ipairs({'facet','value','dream','conflict','body','mind'}) do
        dict[g][k]={}
        for src,rus in pairs(D[k]) do add_rule(k,g,src,rus) end
    end
    for mixed,source in pairs(native_facets) do dict[g].facet[mixed]=dict[g].facet[source] end
    for mixed,source in pairs(native_values) do dict[g].value[mixed]=dict[g].value[source] end
    dict[g].dream['мечтает навсегда положить конец войнам']=dict[g].dream['dreams of bringing lasting peace to the world']
    dict[g].dream['мечтает однажды сотворить шедевр']=dict[g].dream['dreams of crafting a masterwork someday']
end
local function index_terms(terms)
    local ix={}
    for en in pairs(terms) do
        local first=en:match('^([^ \t\r\n]+)')
        if not ix[first] then ix[first]={} end
        table.insert(ix[first],en)
    end
    for _,lst in pairs(ix) do table.sort(lst,function(a,b) return #a>#b end) end
    return ix
end
-- Match the longest complete phrase before interpreting "and" as
-- a separator. Some attributes contain it, e.g. "words and language".
local indexes={}
for g=1,3 do
    indexes[g]={}
    for _,kind in ipairs({'value','body','mind'}) do
        indexes[g][kind]=index_terms(dict[g][kind])
    end
end
local function read_list(s,g,kind)
    local index,terms=indexes[g][kind],dict[g][kind]
    local out={}
    while #s>0 do
        local candidates=index[s:match('^([^ \t\r\n]+)')]
        local found=false
        for _,k in ipairs(candidates or {}) do
            if s:sub(1,#k)==k then
                local tail=s:sub(#k+1)
                if tail=='' or tail:match('^, ') or tail:match('^ and ') or tail:match('^ и ') then
                    out[#out+1]=terms[k]
                    s=tail:gsub('^, ',''):gsub('^ ?and ',''):gsub('^ ?и ','')
                    found=true
                    break
                end
            end
        end
        if not found then return end
    end
    return out
end
local function values(line,g)
    local shared=line:match('^Like others in [a-z]+ culture, (.+)$')
        or line:match('^Как и большинство соотечественников, (.+)$')
    local s
    if shared then
        s=shared:match('^'..keyP[g]..' (.+)$') or shared:match('^'..me[g]..' (.+)$')
    else
        s=line:match('^'..G.cap(keyP[g])..' personally (.+)$')
            or line:match('^'..G.cap(me[g])..' personally (.+)$')
            or line:match('^Лично '..me[g]..' (.+)$')
    end
    if not s then return end
    local prefix=shared and ('Как и большинство соотечественников, '..me[g]) or ('Лично '..me[g])
    local out=read_list(s,g,'value')
    if not out then return line end
    return G.values_prose(prefix,out)
end

-- Some text boxes omit colour markers, while unit sheets may pass the
-- strengths and weaknesses as two runs. Keep the owner of each run.
local function attributes(s,kind)
    local verb=kind=='body' and ' is ' or ' has '
    if not s:find(verb,1,true) then return end
    local clause,mark=s:match('^(.-)([.,]?)$')
    local second=clause:match('^but (.+)$')
    if second then clause=second end
    for g=1,3 do
        local pronoun=keyP[g]
        local head=(second and pronoun or G.cap(pronoun))..verb
        if clause:sub(1,#head)==head then
            local rest=clause:sub(#head+1)
            local before,after=rest:match('^(.-), but '..pronoun..verb..'(.+)$')
            local items=read_list(before or rest,g,kind)
            if not items or #items==0 then return end
            local out=(second and 'но ' or G.cap(me[g])..' ')..G.list(items)
            if after then
                local more=read_list(after,g,kind)
                if not more then return end
                out=out..', но '..G.list(more)
            end
            return out..mark
        end
    end
end
G.attribute_clause=attributes
local links={ [', and ']=', и ', [', though ']=', хотя ', [', although ']=', хотя ',
    [', even though ']=', хотя ', [', хотя ']=', хотя ', [', и ']=', и ' }
for sep,join in pairs(D.conj or {}) do links[sep]=join end
local function personality(s,g)
    -- The hook can translate both halves independently. Even without
    -- Latin letters, resolve an exact predicate and conflict together.
    if not s:find('[A-Za-z]') and not s:match('мечта исполнилась$')
            and not s:match('мечта сбылась$') and not s:find(', хотя ',1,true)
            and not s:find(', и ',1,true) then return end
    local vals=attributes(s,'mind') or values(s,g)
    if vals then return vals end
    local en=s:match('^'..G.cap(keyP[g])..' (.+)$') or s:match('^'..G.cap(me[g])..' (.+)$')
    if not en then return end
    local a=dict[g]
    local dream=en:match('^(.-), and this dream was realized$')
        or en:match('^(.-), и эта мечта исполнилась$')
        or en:match('^(.-), и '..P['p:gen'][g]..' мечта сбылась$')
    if dream and a.dream[dream] then
        local goal=a.dream[dream]:gsub('^мечтает ',G.render('{мечтал|мечтала|мечтало} ',g))
        return G.cap(me[g])..' '..goal..G.render(', и {его|её|его} мечта сбылась',g)
    end
    local ru=a.facet[en] or a.dream[en] or a.value[en]
    if not ru then
        for sep,rs in pairs(links) do
            -- A facet can contain its own ", and ". Accept a boundary
            -- only when both the facet and its conflict are known.
            local i,j=en:find(sep,1,true)
            while i do
                local f=a.facet[en:sub(1,i-1)]
                local c=a.conflict[en:sub(j+1)]
                if f and c then ru=f..rs..c break end
                i,j=en:find(sep,j+1,true)
            end
            if ru then break end
        end
    end
    if ru then return G.cap(me[g])..' '..ru end
end
local forms={
    ['высокий']='высокого роста', ['невысокий']='невысокого роста', ['маленький']='небольшого роста',
    ['среднего размера']='среднего роста',['тонкий']='худощавого телосложения', ['коренастый']='коренастого телосложения',
    ['крупный']='крупного телосложения', ['крошечный']='совсем крошечного роста',
}
local subject_gender={he=1,she=2,it=3}
local function physical(s,g)
    local a,who,b=s:match('^(.-), and ([A-Za-z]+) (has .+)$')
    if a then
        local other=subject_gender[who]
        if not other then return end
        local left=physical(a,g)
        local right=physical(b,other)
        if not left or not right then return end
        if g==other then return left..' и '..right:gsub('^У [^ ]+ ','') end
        local owner,detail,noun=right:match('^(У [^ ]+) (.+) ([^ ]+)$')
        if noun and left:match(' ([^ ]+)$')==noun and left:match('^У ') then
            right=owner..' — '..detail
        end
        return left..', а '..G.uncap(right)
    end
    local k=s:match('^(.-) chin$')
    local chin=k and (D.chin[k] or D.chin[(k:gsub("a jutting","a prominent"))])
    local got=D.has[s] or (chin and (chin..' подбородок'))
    if got then return 'У '..P['p:gen_n'][g]..' '..got end
    local prefix=G.cap(me[g])..' '
    if forms[s] then return prefix..forms[s] end
    local build=D.buildru and D.buildru[s]
    if build then return prefix..G.render(build,g) end
    local en=s:gsub('^is ','')
    if dict[g].body[en] then return prefix..dict[g].body[en] end
    if not s:find('[A-Za-z]') then
        return prefix..(s:gsub('[^ ]+',function(w) return G.agree(w,g) end))
    end
end
local replacements={
    ['splayed out']='{@B:оттопырен|оттопырена|оттопырено|оттопырены}',
    ['crinkly']='{@B:мелко вьётся|мелко вьётся|мелко вьётся|вьются мелкими кудрями}',
    ['thick lips']='пухлые',
    ['close-set']='близко посажены',
    ['wide-set']='широко посажены',
}
local colour_name={
    ['золотарниковый']='медово-золотистый',['кардинально-красный']='насыщенно-красный',
    ['жжёно-сиенский']='цвета жжёной сиены',['жжёно-умбровый']='цвета жжёной умбры',
    ['красного дерева']='цвета красного дерева',['шартрёз']='жёлто-зелёный',
    ['речной синий']='цвета речной воды',['лесной зелёный']='цвета лесной зелени',
    ['коричный']='цвета корицы',['латунный']='цвета латуни',['сепиевый']='цвета сепии',
    ['ржавый']='цвета ржавчины',['ржаво-рыжий']='цвета ржавчины',
    ['гелиотроповый']='цвета гелиотропа',['экрю']='цвета экрю',['умбровый']='цвета умбры',
    ['барвинковый']='цвета барвинка',['индиговый']='цвета индиго',['фуксиевый']='цвета фуксии',
}
-- Only a standalone shade can be moved next to the noun when consecutive
-- sentences describe the eyes. A shade plus a shape is already a predicate.
local eye_colours={['карие']=true}
for _,name in pairs(D.item_tint or {}) do
    local colour=colour_name[name] or name
    local label=colour:match('^цвета ') and colour or G.agree(colour,4)
    if label then eye_colours[label]=true end
end
G.eye_colours=eye_colours
local hair={['волосы']=true,['борода']=true,['усы']=true,['бакенбарды']=true,['шерсть']=true}
-- The native dictionary can translate just the adjective in "somewhat
-- narrow" or inflect a colour before we see it. Keep the whole modifier
-- together so the part, not its owner, determines agreement.
local shapes,adverbs={},{}
for key,template in pairs(D.app) do
    local degree=key:match('^([a-z]+) narrow$')
    if degree then
        local word=G.render(template,1,1):match('^([^ ]+) узкий$')
        if word then adverbs[word]=degree end
        adverbs[degree]=degree
    end
    -- «Высокий» and «выпуклый» each have two English descriptors.
    -- Pick the contextual one in feature(), independent of table order.
    if (D.app['very '..key] and key~='high' and key~='protruding') or
        key=='slightly low' or key=='slightly sparse' then
        for gender=1,4 do
            local word=G.render(template,gender,gender)
            if word then shapes[word]=key end
        end
    end
end
local function feature(phrase,b)
    -- Some saved boxes contain the original descriptor. Match the entire
    -- colour, including spaces, before looking for a degree or modifier.
    phrase=(D.item_tint and D.item_tint[phrase]) or phrase
    local iris=b=='глаза' and phrase:match('^(.-) irises$')
    local detail=iris or phrase
    local first,rest=detail:match('^([^ ]+) (.+)$')
    local degree=adverbs[first]
    local word=degree and rest or detail
    if b=='уши' and word=='wide' then word='broad' end
    local shape=shapes[word] or (D.app[word] and word)
    if shape then
        if shape=='tall' and b=='брови' then shape='high' end
        if shape=='convex' and b=='глаза' then shape='protruding' end
        local original=degree and degree..' '..shape or shape
        if iris then
            if D.app_have['have '..original..' irises'] then return original..' irises' end
        elseif D.app[original] then return original end
    end
    local shade=G.adj[phrase]
    if shade and (colour_name[shade[1]] or shade[1]=='коричневый') then return shade[1] end
    return phrase
end
-- The same adjective can modify a noun or describe it after the verb.
-- Keep other uses of flattened, crinkly, and splayed out unchanged.
local ear_degree={
    ['']={'',''}, slightly={'слегка ','слегка '}, somewhat={'заметно ','заметно '},
    quite={'довольно сильно ','довольно плотно '}, very={'сильно ','плотно '},
    extremely={'очень сильно ','очень плотно '}, incredibly={'невероятно сильно ','невероятно плотно '},
    sharply={'резко ','плотно '}, deeply={'сильно ','плотно '},
    extraordinarily={'необычайно сильно ','необычайно плотно '},
}
local function ears(phrase,pred)
    local degree=phrase:match('^(.-) *splayed out$')
    if degree and ear_degree[degree] then
        return ear_degree[degree][1]..(pred and 'оттопырены' or 'оттопыренные')
    end
    degree=phrase:match('^(.-) *flattened$')
    if degree and ear_degree[degree] then
        return ear_degree[degree][2]..(pred and 'прижаты к голове' or 'прижатые к голове')
    end
end
local brow_position={
    high='высоко посажены',low='низко посажены',
    ['slightly high']='расположены чуть выше обычного',['slightly low']='расположены чуть ниже обычного',
    ['somewhat high']='расположены довольно высоко',['somewhat low']='расположены довольно низко',
    ['very high']='расположены очень высоко',['very low']='расположены очень низко',
    ['extremely high']='посажены чрезвычайно высоко',['extremely low']='посажены чрезвычайно низко',
    ['incredibly high']='посажены необычайно высоко',['incredibly low']='посажены необычайно низко',
}
local eye_position={
    ['slightly close-set']='посажены чуть ближе обычного',
    ['slightly wide-set']='посажены чуть шире обычного',
}
-- Spacing and depth are independent. DF can put either modifier before
-- the colour and the other one after the verb.
local eye_spacing={['close-set']='близко',['wide-set']='широко'}
local eye_depth={sunken='глубоко',['deeply sunken']='очень глубоко'}
local function eye_axes(first,second)
    local spacing=eye_spacing[first] or eye_spacing[second]
    local depth=eye_depth[first] or eye_depth[second]
    if spacing and depth then return 'посажены '..depth..' и '..spacing end
end
local teeth={
    gapped='Между зубами заметны щели',['widely-spaced']='Зубы редко посажены',
    crowded='Зубы тесно прижаты друг к другу',tangled='Зубы растут внахлёст',
}
local function attr(phrase,b,g,pred)
    if not phrase or phrase=='' then return '' end
    phrase=colour_name[phrase] or phrase
    if b=='губы' then phrase=phrase:gsub('thick$','thick lips') end
    if b=='уши' then
        local label=ears(phrase,pred)
        if label then return label end
    end
    if hair[b] and phrase:find('crinkly$') then
        if pred and phrase=='crinkly' then return g==4 and 'вьются мелкими кудрями' or 'мелко вьётся' end
        local q=G.render(D.app[phrase],g,g)
        if q then return (q:gsub('сморщенн','курчав')) end
    end
    if b=='глаза' and phrase=='коричневый' then return 'карие' end
    if b=='волосы' and phrase=='коричневый' then return 'каштановые' end
    if b=='брови' and phrase=='slightly sparse' then return 'негустые' end
    if pred and b=='брови' and brow_position[phrase] then return brow_position[phrase] end
    if pred and b=='глаза' and phrase=='bulging' then return 'навыкате' end
    if pred and b=='глаза' and phrase:find('set$') then
        if eye_position[phrase] then return eye_position[phrase] end
        local q=G.render(D.app[phrase],g,g)
        if q then return (q:gsub('посаженные$','посажены')) end
    end
    local r=pred and replacements[phrase] or D.app[phrase]
    if not r and not phrase:find('[A-Za-z]') then
        if not phrase:find(' ',1,true) then return G.agree(phrase,g) end
        return phrase
    end
    if r then return G.render(r,g,g) end
    if phrase:match('thick lips$') then return (G.render(D.app[(phrase:gsub('thick lips','thick'))],g,g) or phrase):gsub('толстые','пухлые') end
    return phrase
end
-- DF's equipment slots already cover most body parts. The remaining
-- features below are used in descriptions but have no equipment slot.
local portrait_parts={
    hair='волосы',['head hair']='волосы',beard='борода',sideburns='бакенбарды',
    mustache='усы',moustache='усы',eyebrows='брови',eyebrow='бровь',
    eyelashes='ресницы',eyelash='ресница',ears='уши',ear='ухо',lips='губы',
    ['nose bridge']='переносица',['bridge of the nose']='переносица',
    skin='кожа',fur='шерсть',scales='чешуя',cheeks='щёки',cheekbones='скулы',
    chin='подбородок',face='лицо',forehead='лоб',
}
local portrait_gender={['ухо']=3,['щёки']=4,['скулы']=4,['подбородок']=1,['лицо']=3,['лоб']=1}
local function part_name(text)
    local name=portrait_parts[text] or (D.gear_limb and D.gear_limb[text]) or text
    if D.bp[name] or G.gender[name] or portrait_gender[name] then return name end
end
local function findpart(lead)
    local name=part_name(lead)
    if name then return '',name end
    for i=1,#lead do
        if lead:sub(i,i)==' ' then
            local k=part_name(lead:sub(i+1))
            if k then return lead:sub(1,i-1),k end
        end
    end
    if not lead:find('[A-Za-z]') then return '',lead end
end
local function qualify(pre,b,g,after_verb)
    local a,post={},{}
    local positions=b=='глаза' and eye_position or b=='брови' and brow_position
    local position,axes
    local text=pre
    while #text>0 do
        local chosen,after
        for i=#text,1,-1 do
            if i==#text or text:sub(i+1,i+1)==' ' then
                local p=feature(text:sub(1,i),b)
                -- A translated shade such as "цвета морской волны" is
                -- one phrase. Its genitive never agrees with the eyes.
                if D.app[p] or D.app_post[p] or G.adj[p] or colour_name[p] or p:match('^цвета [^A-Za-z]+$') then
                    chosen=p after=text:sub(i+2) break
                end
            end
        end
        if not chosen then
            chosen,after=text:match('^([^ \t\r\n]+)[ \t\r\n]*(.*)$')
        end
        local pair=b=='глаза' and eye_axes(chosen,after_verb)
        if pair then axes=pair
        elseif positions and positions[chosen] then position=positions[chosen]
        elseif chosen and (colour_name[chosen] or chosen):find('^цвета ') then post[#post+1]=colour_name[chosen] or chosen
        elseif D.app_post[chosen] then post[#post+1]=D.app_post[chosen]
        elseif chosen=='medium-length' then post[#post+1]='средней длины'
        elseif chosen then a[#a+1]=attr(chosen,b,g,false) end
        text=after or ''
    end
    a[#a+1]=D.bp[b] or b
    for _,v in ipairs(post) do a[#a+1]=v end
    return table.concat(a,' '),#post==0 and a,position,axes
end
local degrees={['довольно']=true,['весьма']=true,['очень']=true,['чрезвычайно']=true,
    ['невероятно']=true,['необычайно']=true,['слегка']=true}
-- Keep the source's qualifiers but avoid repeating the same adverb on
-- both sides of the noun. Postnominal details (e.g. ear lobes) stay put.
local function describe_parts(parts,b,g,bg,after,desc)
    if not parts then return end
    if #parts==2 then
        local lead=parts[1]:match('^([^ ]+) ')
        if degrees[lead] and desc:sub(1,#lead+1)==lead..' ' then
            return G.cap(parts[2])..' '..parts[1]..' и '..desc:sub(#lead+2)
        end
        if b=='уши' and (after=='narrow' or after=='broad') and not parts[1]:find('[A-Za-z]') then
            return G.cap(parts[2])..' '..desc..' и '..parts[1]
        end
    elseif #parts==3 then
        local first,second,third
        if hair[b] and (after:match('long$') or after:match('short$')) then
            first,second,third=desc,parts[2],parts[1]
        elseif b=='уши' then
            for _,label in ipairs({parts[1],parts[2],attr(after,b,bg,false)}) do
                if label:find('короткие$') or label:find('высокие$') then first=label
                elseif label:find('узкие$') or label:find('широкие$') then second=label
                elseif label:find('оттопыренные$') or label:find('прижатые к голове$') then third=label end
            end
        end
        if first and second and third then
            return 'У '..P['p:gen_n'][g]..' '..first..', '..second..' и '..third..' '..parts[3]
        end
    end
end
local function appearance(s,g)
    local body=attributes(s,'body')
    if body then return body end
    if s:match('^She ') or s:match('^He ') or s:match('^It ') then
        return physical(s:gsub('^[A-Za-z]+ ',''),g)
    end
    if not (s:match('^His ') or s:match('^Her ') or s:match('^Its ')) then return end
    local rest=s:gsub('^[A-Za-z]+ ','')
    local before,verb,after=rest:match('^(.-) ([A-Za-z]+) ([^ ]+.*)$')
    for _,sep in ipairs({' is ',' are ',' have ',' has '}) do
        local i,j=rest:find(sep,1,true)
        if i then before=rest:sub(1,i-1) verb=G.trim(sep) after=rest:sub(j+1) break end
    end
    if not after then return end
    local pre,b=findpart(before)
    if not b then return end
    local bg=G.gender[b] or portrait_gender[b] or (verb=='are' and 4 or 1)
    after=feature(after,b)
    if b=='зубы' and pre=='' and teeth[after] then return teeth[after] end
    local head,parts,position,axes=qualify(pre,b,bg,after)
    if axes then return G.cap(head)..' '..axes end
    local z=D.app_have[verb..' '..after]
    if position then
        if z then return G.cap(head)..' '..z..' '..position end
        return G.cap(attr(after,b,bg,false))..' '..head..' '..position
    end
    if z then return 'У '..P['p:gen_n'][g]..' '..head..' '..z end
    local desc=attr(after,b,bg,true)
    if desc:find('thin irises',1,true) then desc='с узкой радужкой' end
    return describe_parts(parts,b,g,bg,after,desc) or G.cap(head)..' '..desc
end
local native_owner={['Его']=1,['Её']=2,['Он']=1,['Она']=2,['Оно']=3,['он']=1,['она']=2,['оно']=3}
local function sentences(text,sex,fn)
    local parts={}
    local owners=fn==appearance and {}
    local first,changed
    local a=text:gsub('\r',''):gsub('\n',' ')
    for raw,delim in (a..'~'):gmatch('(.-)([%.%!%?~]+)') do
        local s=G.clean(raw)
        if s~='' then
            local word=s:match('^Лично ([^ ]+) ') or s:match('^Как и большинство соотечественников, ([^ ]+) ')
                or s:match('^Like others in [a-z]+ culture, ([^ ]+) ') or s:match('^([^ ]+) ')
            local g=native_owner[word] or G.detect(s,sex)
            first=first or g
            if first~=g then changed=true end
            local res=G.person_intro(s,g) or fn(s,g) or s
            if owners and word==G.cap(keyPos[g]) and not res:find('[A-Za-z]') and not res:match('^У ') then
                owners[#parts+1]=P['p:gen'][g]
            end
            if res:find('[A-Za-z]') and G.onmiss then G.onmiss(s,res) end
            parts[#parts+1]=res..delim:gsub('~','')
        end
    end
    -- Combining hair, eyes or ears across people would give a single
    -- character two descriptions. Keep explicit owners in this case.
    if owners and changed then
        for i,owner in pairs(owners) do
            parts[i]=G.cap(owner)..' '..G.uncap(G.looks_prose(parts[i]))
        end
    end
    return table.concat(parts,' '),changed
end
local function describe(text,sex)
    if not text:find('[A-Za-z]') then return text end
    local a,changed=sentences(text,sex,appearance)
    if not changed then a=G.looks_prose(a) end
    return (a:gsub('%. Невысокое крепкое существо','.\n\nНевысокое крепкое существо'))
end
local function traits(text,sex)
    local a,changed=sentences(text,sex,personality)
    if changed or a:find('Лично ',1,true) or a:find('Как и большинство ',1,true) then return a end
    return G.traits_prose(a)
end
G.sheet_traits=traits
return {appearance_text=describe,personality_text=traits,civ_values_text=traits,personal_values_text=traits}
end

