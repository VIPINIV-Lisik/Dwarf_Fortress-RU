-- Interpret generated titles as phrases, retaining invented proper names.
return function(G)
local nouns,adjs,names,stems={},{},{},{}
local office_nouns={}
local sex={m=1,f=2,n=3,p=4}
local f=assert(io.open('df-ru/adaptation/bookforms.tsv','rb'))
for l in f:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if x[1]=='N' then
        local n={x[3],x[4],sex[x[5]] or 1}
        nouns[x[2]]=n
        -- A procedural office uses a word root, not a research topic.
        -- Also preserve lower-case particles in "Oil of Vitriol".
        office_nouns[G.lower(x[2])]=n
        nouns[G.cap(x[3])]=nouns[G.cap(x[3])] or n
    elseif x[1]=='A' then
        adjs[x[2]]={x[3],x[4],x[5],x[6]}
    elseif x[1]=='P' then
        stems[x[2]]=x[3]
    end
end
f:close()
-- A saved English title can reach the formatter twice: once in full and
-- once after the game has already translated individual words.
local russian_adj={}
for k,a in pairs(adjs) do
    for _,v in ipairs(a) do russian_adj[G.cap(v)]=a end
end
for k,a in pairs(russian_adj) do adjs[k]=a end
f=assert(io.open('df-ru/adaptation/bookwords.tsv','rb'))
for l in f:lines() do
    local x,y=l:match('^([^\t]+)\t([^\r\n]+)')
    if x then names[x]=y end
end
f:close()
for k,v in pairs(names) do
    if adjs[k] and not adjs[v] then adjs[v]=adjs[k] end
end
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
    local entry=nouns[w] or nouns[G.cap(w)]
    if entry then return entry[1],entry[3],entry[2] end
    local first,rest=w:match('^([^ ]+) (.+)$')
    if adjs[first] and nouns[rest] then
        local head=nouns[rest]
        return adjs[first][head[3]]..' '..head[1],head[3]
    end
    local a,b=w:match('^([^ ]+) ([^ ]+)$')
    if a and b then
        local adj,n
        if adjs[a] and not adjs[b] or (adjs[a] and nouns[b]) then adj,n=adjs[a],b
        elseif adjs[b] then adj,n=adjs[b],a end
        if adj then
            local head=nouns[n] or nouns[G.cap(n)]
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
local highest={'высший','высшая','высшее','высшие'}
local holiest={'святейший','святейшая','святейшее','святейшие'}
local ranks={
    holy=sacred,sacred=sacred,['священный']=sacred,
    high=highest,highest=highest,holiest=holiest,['most sacred']=holiest,['most holy']=holiest,
    exalted={'возвышенный','возвышенная','возвышенное','возвышенные'},
    ['most exalted']={'возвышеннейший','возвышеннейшая','возвышеннейшее','возвышеннейшие'},
    first={'первый','первая','первое','первые'},
    absolute={'абсолютный','абсолютная','абсолютное','абсолютные'},
}
function G.legend_office(raw)
    if G.d.office[raw] then return G.d.office[raw] end
    if G.terms.occupation[raw] then return G.terms.occupation[raw] end
    local key=G.lower(raw)
    if G.d.office[key] then return G.d.office[key] end
    if raw=='dead хозяин' then return G.terms.occupation['dead master'] end
    if raw=='canyon командир' then return G.terms.occupation['canyon commander'] end
    local original=raw:gsub('^возвышенный ','exalted '):gsub('^высший ','highest '):gsub('^самый высокий ','highest ')
        :gsub('^абсолютный ','absolute '):gsub('^самый возвышенный ','most exalted ')
        :gsub('^святейший ','holiest '):gsub('^([a-z]+) хозяин$','%1 master')
    if G.terms.occupation[original] then return G.terms.occupation[original] end
    if raw=='master' then return 'владыка' end
    local prefix,suffix=original:match('^(most [a-z]+) (.+)$')
    if not prefix then prefix,suffix=original:match('^([^ ]+) (.+)$') end
    local rank=prefix and ranks[G.lower(prefix)]
    if rank and suffix then
        local key=suffix:gsub('([^ ]+)',function(w) return G.cap(w) end)
        local entry=office_nouns[G.lower(suffix)] or nouns[key]
        if entry then return rank[entry[3]]..' '..entry[1] end
        local n,g=unit(key)
        if n and g and not n:find('[a-zA-Z]') then return rank[g]..' '..n end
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
-- Interpret an unspaced name only where the book template expects a place.
-- Its prefix is the combining form from the same words table as the map.
local function place_genitive(word)
    if not word:match('^[A-Z][a-z]+$') or nouns[word] then return end
    local result
    for i=2,#word-2 do
        local stem=stems[word:sub(1,i):lower()]
        local head=stem and nouns[G.cap(word:sub(i+1))]
        if head and head[2]~='' then
            local name=G.cap(stem..head[2])
            if result and result~=name then return end
            result=name
        end
    end
    return result
end
local function no_article(s)
    return (G.trim(s):gsub('^[Tt]he ',''):gsub('([ «"])[Tt]he ','%1'))
end
local literary,topics=G.literature(nouns,names,stems,adjs,unit)
-- Titles can arrive whole from written_content or in pieces after the game
-- has translated individual words. Resolve both to one reviewed title.
local reviewed,topic_forms,instrumentals,accusatives={},{},{},{}
for k,v in pairs(topics) do
    local label=G.cap(v[1])
    names[k]=label
    local n={v[1],v[2],assert(sex[v[7]],k)}
    nouns[k]=n
    nouns[no_article(k)]=n
    nouns[label]=n
    topic_forms[v[1]]=v
    accusatives[v[4]]=true
    instrumentals[v[5]]=true
    reviewed[label]=label
end
for original,ru in pairs(G.terms.work) do
    local raw=no_article(original)
    reviewed[raw]=ru
    reviewed[ru]=ru
    for _,text in ipairs({raw,(raw:gsub(' [Aa]nd ',' и '))}) do
        reviewed[text]=ru
        reviewed[text:gsub('([A-Z][a-z]+)',names)]=ru
        reviewed[text:gsub('([A-Z][a-z]+ [A-Z][a-z]+)',names):gsub('([A-Z][a-z]+)',names)]=ru
    end
end
local variants={}
for part,raw in pairs({
    ['Тайны of Struggle']='Mysteries of the Struggle',['Рождение: Strategems']='The Birth of Strategems',
    ['Открытие Migration']='Discovering Migration',['Секрет Duel']='Secret Duel',
    ['Испарившийся Self-Власть']='The Evaporated Self-Control',
    ['Altruism и Первый Помеха']='Altruism and the First Distraction',
    ['History of Зверь Diets']='The History of Animal Diets',
    ['Ветер Узоры: Definitive Guide']='Wind Patterns: The Definitive Guide',
    ['Economy, My Любовь']='The Economy, My Love',['Экономика, My Любовь']='The Economy, My Love',
    ['Блоки и масло']='Blocks and Oil',['Бруски и масло']='Blocks and Oil',
    ['Молоточек и альянс']='Hammer and Alliance',['Молот и альянс']='Hammer and Alliance',
    ['Мёртвая храбрость и кровать']='Dead Bravery and Bed',
    ['Розовые палочки и грязи']='Rosy Sticks and Muds',
    ['Измученный горшки: и плети']='Anguished Pots and Scourges',
    ['Добрые доспехи и давитель']='Good Armor and Crusher',
    ['Должно быть, это был слиток']='It Must Have Been Bar',['Должно быть, это был Bar']='It Must Have Been Bar',
    ['Рождение: Корни']='The Birth of Root',['Рождение: Root']='The Birth of Root',
    ['И She пели: «Cup!»']="And She Sang 'Cup!'",['И она пела: "Чашка!"']="And She Sang 'Cup!'",
    ['Страхи и единственные корни']='Fears and Single Root',
    ['Закат над Созидание']='Sun Sets on Creation',['Закат над Индивидуальные']='Sun Sets on Individuals',
    ['Мой друг Falsehoods']='My Friend Falsehoods',['Мои друзья — лжи']='My Friend Falsehoods',
}) do
    reviewed[part]=G.terms.work[raw]
    if not part:find('[a-zA-Z]') then variants[G.lower(part)]=reviewed[part] end
end
-- The native title generator inserts a nominative topic into a Russian
-- question. Only a known topic can change the question or its agreement.
local people={
    ['автор']='такой',['человек']='такой',['дварф']='такой',['эльф']='такой',
    ['гоблин']='такой',['кобольд']='такой',['бедные']='такие',['нуждающиеся']='такие',
    ['главный палач']='такой',['предводительница']='такая',['женщина-келенкен']='такая',
    ['люди']='такие',['дварфы']='такие',['эльфы']='такие',['гоблины']='такие',['кобольды']='такие',
}
local function question(s)
    local ask=s:match('^Знаете [Лл]и [Вв]ы, [Чч]то [Тт]акое (.+)%?$')
    local word=ask or s:match('^Спасёт [Лл]и [Мм]ир (.+)%?$')
    if not word or G.subject_caption(word) then return end
    local forms=topics[word] or topic_forms[word] or topic_forms[G.uncap(word)]
    local label=forms and forms[1] or G.uncap(names[word] or word)
    -- «Глава» can also be a chapter. Only the original Boss key settles this.
    local who=word=='Boss' and 'такой' or people[label]
    if label=='глава' and not who then return end
    if not forms and not who then return end
    if ask then
        return 'Знаете ли вы, '..(who and 'кто '..who or 'что такое')..' '..label..'?'
    end
    local plural=who=='такие' or forms and forms[7]=='p'
    return (plural and 'Спасут' or 'Спасёт')..' ли мир '..label..'?'
end
local function title(s)
    s=s:gsub('^[Tt]he ([A-Z][a-z]+) язык','%1 язык')
        :gsub('^Elf язык','Эльфийский язык'):gsub('^Dwarf язык','Дварфийский язык')
        :gsub('^Human язык','Человеческий язык'):gsub('^Goblin язык','Гоблинский язык')
    s=s:gsub('^Эльф язык([:,. ])','Эльфийский язык%1'):gsub('^Дварф язык([:,. ])','Дварфийский язык%1')
        :gsub('^Гоблин язык([:,. ])','Гоблинский язык%1'):gsub('^Человек язык([:,. ])','Человеческий язык%1')
    if s=='Вопросы. труде' or s=='Вопросы. Труде' then return 'Вопросы о труде' end
    local original=s
    s=no_article(s)
    if reviewed[s] then return reviewed[s] end
    if s:sub(-1)=='?' then
        local corrected=question(s)
        if corrected then return corrected end
    end
    if s=='Целый мир: Мензурка' then return 'Целый мир '..topics.Beaker[2] end
    local give=original:match('^Дайте мне (.+)$')
    if give then
        if accusatives[give] then return s end
        local forms=topics[give:gsub('^[Tt]he ','')] or topic_forms[give] or topic_forms[G.uncap(give)]
        if forms then return 'Дайте мне '..forms[4] end
    end
    if s:find('Oil of Vitriol',1,true) then
        local n,_,gen=unit('Oil of Vitriol')
        if s=='Книга. Oil of Vitriol' then return 'Книга о купоросном масле' end
        if s=='За гранью: Oil of Vitriol' then return 'За гранью '..gen end
        s=s:gsub('Oil of Vitriol',G.cap(n))
    end
    s=s:gsub(': A Новый [Пп]одход$',': Новый подход'):gsub(': A Новый Approach$',': Новый подход')
        :gsub(': A New Approach$',': Новый подход')
    local quoted,stop=s:match('^«([^«»]+)»([.!?]?)$')
    if quoted and quoted:find('[A-Za-z]') then
        local inner=title(quoted):gsub('[«»]','"')
        return '«'..inner..'»'..stop
    end
    if s:find('[A-Za-z]') then
        if s=='Секрет Composition' then return names['Secret Composition'] end
        local who,song=s:match([[^And (%a+) Sang ['"«](.-)!['"»]$]])
        if not who then who,song=s:match([[^And (%a+) Воспетый ['"«](.-)!['"»]$]]) end
        if who and pron[who] then return pron[who]..': «'..(phrase(song) or song)..'!»' end
        local about=s:match('^Interpretation [Oo]f (.+)$')
        if about then
            local place=place_genitive(about)
            if place then return 'Толкование '..place end
        end
        local mystery=s:match('^Mysteries [Oo]f (.+)$') or s:match('^Тайны [Oo]f (.+)$')
        if mystery then
            local n,_,gen=unit(mystery)
            if gen and gen~='' then return 'Тайны '..gen end
            if n and not n:find('[A-Za-z]') then return 'Тайны '..G.gen(n) end
        end
        s=s:gsub('^My Friend ','Мой друг '):gsub('^My Друг ','Мой друг ')
            :gsub('^It Must Have Been ','Должно быть, это был ')
            :gsub(' and Nothing More$',', и ничего более'):gsub(' и Nothing More$',', и ничего более')
            :gsub('^We See ','Мы видим: '):gsub('^Birth [Oo]f ','Рождение: ')
            :gsub('^Рождение [Oo]f ','Рождение: '):gsub('^Sun Sets [Oo]n ','Закат над ')
            :gsub('^Солнце Sets [Oo]n ','Закат над '):gsub(' Ever Onward$',' — всегда вперёд')
            :gsub(' [Aa]nd ',' и ')
    end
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
        -- Паром is the instrumental of пар as well as a noun in its own
        -- right. The original ferry title starts with a capital П.
        if src=='паром' or instrumentals[src] then return s end
        if not src:find('[a-zA-Z]') and src==G.uncap(src) and not nouns[G.cap(src)] then return s end
        local n,g=unit(src)
        if n then
            local form=topic_forms[n] and topic_forms[n][5] or G.inflect(n,5)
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
        if not src:find('[a-zA-Z]') and src==G.uncap(src) and not nouns[G.cap(src)] then return s end
        local n,g,gen=unit(src)
        if n then return 'Дайте мне '..(gen and (n=='гоблин' or n=='дварф' or n=='эльф' or n=='человек') and gen or G.place(n,true)) end
    end
    if s:find('— всегда вперёд',1,true) or s:find(', и ничего более',1,true) then
        local name,tail=s:match('^([^,]+)(, и ничего более)$')
        if not name then name,tail=s:match('^(.-)( — всегда вперёд)$') end
        if name then return (phrase(name) or name)..tail end
    end
    if not s:find('[a-zA-Z]') and not s:sub(2):find('[А-ЯЁ]') then return s end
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
local partial={
    ['Brief История']='A Brief History',['Brief Introduction']='A Brief Introduction',
    ['Полное руководство']='The Definitive Guide',['Истина']='The Truth',
    ['Новый подход']='A New Approach',
}
local topics_ru={['Гоблин']='Goblin',['Дварф']='Dwarf',['Дерево']='Tree',
    ['Человек']='Human',['Эльф']='Elf',['Кобольд']='Kobold'}
-- Some older saves split a topic across the native word translation and
-- the book title formatter. Resolve known subjects only inside a title.
local partial_subject={
    ['Восхождение of Солнце']='Rising of the Sun',
    ['Борьба of Животные']='Struggle of Animals',
    ['Болезни of Животные']='Diseases of Animals',
    ['Колесо-and-Axles']='Wheel-and-Axles',
}
local function mixed_title(s)
    local misconception=s:match('^Заблуждения%. (.+)$')
    if misconception then return literary('Misconceptions About '..misconception) end
    local subject,tail=s:match('^([^:]+): (.+)$')
    local frame=tail and partial[tail]
    if not frame then return end
    local key=topics_ru[subject]
    if key then
        local known=G.terms.work['The '..key..': '..frame]
        if known then return known end
    end
    subject=partial_subject[subject] or subject
    -- For people and places this uses the current world's name index.
    -- An unknown topic must leave the entire input untouched.
    return literary(subject..': '..frame)
end
function G.booktitle(s)
    s=G.correct_saved_title(s)
    -- In truncated legacy titles only the article survives after the prefix.
    if s:match('^Комментарии%. the *$') then return 'Комментарии' end
    if s:match('^После: the *$') then return 'После' end
    if G.subject_caption(s) then return s end
    -- The native pass sometimes capitalizes both nouns or translates the
    -- second one last. Keep this equivalence specific to reviewed variants.
    -- Check a complete title before replacing individual words. A literal
    -- reviewed work always has priority over a title template.
    if s:find('[A-Za-z]') then
        local known=reviewed[no_article(s)]
        if known then return known end
        local fresh=mixed_title(s) or literary(s)
        if fresh then return fresh end
    end
    local result=title(s)
    if result:find('[a-zA-Z]') and s:match('^The ') and result==s:sub(5) then return s end
    local normalized=G.lower(result):gsub('[«»]','"')
    return reviewed[result] or variants[normalized] or result
end
return {booktitle=G.booktitle}
end

