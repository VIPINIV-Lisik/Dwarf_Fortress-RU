-- Long artifact descriptions appear on the regional map, in the artifact
-- list and on item cards. Work only with the temporary display strings.
return function(G)
local reviews={}
local dict=assert(io.open('df-ru/adaptation/reviews.tsv','rb'))
for line in dict:lines() do
    local prev,ru=line:match('^([^\t]+)\t([^\r\n]+)')
    if prev then reviews[prev]=ru end
end
dict:close()
local function review(s)
    local x,y=s:match('^(.+) and it (.+)$')
    if x then return review(x)..' и '..review(y) end
    x,y=s:match('^(.+) yet it (.+)$')
    if x then return review(x)..', но '..review(y) end
    return reviews[s] or s
end
local function writing(s)
    s=s:gsub('Текст ([^%.]+)%.',function(p) return 'Текст '..review(p)..'.' end)
    s=s:gsub('В целом, [^%.]+%.',function(p)
        local new=reviews[p:sub(1,-2)]
        if new then return new..'.' end
    end)
    return s
end
G.prose_review=writing
local tissues={
    ['кость']='кости',['панцирь']='панциря',['хитин']='хитина',['слоновая кость']='бивня',
    ['кожа']='кожи',['рог']='рога',['клык']='клыка',['зуб']='зуба',['перламутр']='перламутра',
    ['перо']='пера',['чешуя']='чешуи',['шерсть']='шерсти',['раковина']='раковины',
}
local function part(s,gen)
    s=s:gsub('s$','')
    local animal=s:match('^(.+) слоновая кость$')
    local what='слоновая кость'
    if not animal then animal,what=s:match('^(.+) ([^ ]+)$') end
    if animal and tissues[what] then
        local material=what=='слоновая кость' and (animal=='кабан' and 'клык' or 'бивень') or what
        return (gen and (material=='клык' and 'клыка' or tissues[what]) or material)..' '..G.gen(animal)
    end
    local source=s:match('^древесина (.+)$')
    if source and gen then return 'древесины '..source end
    return gen and G.gen(s) or s
end
local function stone(s,gen)
    local cut,gem=s:match('^(огранки «.-») (.+)$')
    if not cut then cut,gem=s:match('^([^«]- огранки) (.+)$') end
    if cut then return part(gem,gen)..' '..cut end
    local mod,mat=s:match('^(.-) (.-) кабошоны$')
    if mat and (mod:match('ый$') or mod:match('ий$')) then
        local form=G.agree(mod,4)
        return (gen and form:sub(1,-2)..'х кабошонов' or form..' кабошоны')..' из '..part(mat,true)
    end
    mat=s:match('^(.+) кабошоны$')
    if mat then return (gen and 'кабошонов из ' or 'кабошоны из ')..part(mat,true) end
    return part(s,gen)
end
local function materials(s,gen)
    s=s:gsub(', and ',', '):gsub(' and ',', ')
    local a={}
    for _,v in ipairs(G.words(s,', ')) do a[#a+1]=stone(v,gen) end
    return G.list(a)
end
local patterns={
    {'инкрустирован ','Инкрустация — ',false},
    {'обвит полосами ','По краю идут полосы из ',true},
    {'усеян ','Заклёпки из ',true},
    {'украшен висящими кольцами ','Подвесные кольца из ',true},
    {'угрожает шипами из ','Выступающие шипы из ',true},
    {'украшен ','Украшения из ',true},
    {'покрыт ','Покрытие из ',true},
    {'окружён ','Ободок из ',true},
}
local function decor(s)
    local z=s
    for _,p in ipairs(patterns) do
        z=z:gsub(' and '..p[1],'\1'..p[1])
    end
    local out={}
    for _,v in ipairs(G.words(z,'\1')) do
        local result
        for _,p in ipairs(patterns) do
            if v:sub(1,#p[1])==p[1] then result=p[2]..materials(v:sub(#p[1]+1),p[3]) break end
        end
        out[#out+1]=result or ('Предмет '..v)
    end
    return table.concat(out,'. ')
end
local function image(s)
    local who,mat=s:match('^(.+) in (.-)$')
    if not who then return 'На предмете изображение '..s end
    who=who:gsub('^an? ',''):gsub('^the ','')
    local name,race=who:match('^(.+) the (.+)$')
    local subject=name and race..' '..name or who
    return 'На предмете — изображение из '..part(mat,true)..'. На нём '..subject
end
local function material(s)
    local x=s:match('^(.-)%-переплётный кодекс$')
    if x then return 'кодекс в переплёте из '..part(x,true) end
    x=s:match('^(.-) пергаментный свиток$')
    if x and x:find('[a-zA-Z]') and G.old_parchment(s)~=s then return G.old_parchment(s) end
    if x then return 'свиток пергамента из кожи '..G.gen(x) end
    x=s:match('^огромный (.-) штопор$')
    if x then return 'огромный '..G.material_name(x,'штопор',1) end
    return G.item_name(s) or (G.supply_text and G.supply_text(s)) or s
end
local function turn(s)
    local v=s:match('^нюансы of (.+)$')
    if v then return 'тонкости '..v end
    if s:find('[a-zA-Z]') and G.event_title then
        local t=G.event_title(s,false)
        if t and t~=s and not t:find('[a-zA-Z]') then return t end
    end
    return (s:gsub('^the ',''):gsub('^an? ',''))
end
local function subject(s)
    local v=turn(s)
    local y,story=v:match('^(%d+) г%. (.*)$')
    if y then return 'Речь идёт о событии '..y..' года. '..story end
    local p,when,what=v:match('^([^ ]+) ([^ ]+ %d+ года)%. (.*)$')
    local time=({['Середина']='середины',['Начало']='начала',['Конец']='конца'})[p]
    if time then return 'Речь идёт о событии '..time..' '..when..'. '..what end
    local noun,name=v:match('^([Сс]еление) (.+)$')
    if not noun then noun,name=v:match('^([Лл]есное убежище) (.+)$') end
    if not noun then noun,name=v:match('^([Бб]ашня) (.+)$') end
    if not noun then noun,name=v:match('^([Кк]репость) (.+)$') end
    if noun then v=G.uncap(noun)..' «'..name..'»' end
    if v:find('^причины, по которым ') then
        return 'Автор объясняет, почему '..v:sub(#'причины, по которым '+1)
    end
    return 'Тема произведения — '..v
end
local function wraptitle(title)
    local t=G.booktitle(G.trim(title))
    return '«'..t:gsub('«(.-)»','"%1"')..'»'
end
local function inscription(s)
    local old=G.old_inscription(s)
    if old then return old end
    local x,y=s:match('^I am (.-)%. By (.-), Я связываю себя с этим местом%.$')
    if x then
        return 'Я — '..x..'. Призывая имя "'..y..'", я связываю себя с этим местом.'
    end
    return s
end
local function book_sentence(s)
    local topic=s:match('^Произведение связано с (.+)$')
    if topic then return subject(topic) end
    local count=G.d.num[s:match('^Работа состоит из ([a-z -]+) глав[ыи]?$')]
    if count then return 'Число глав — '..count end
    local ord,event=s:match('^The ([^ ]+) глава охватывает (.+)$')
    if ord then
        local order=G.d.ordf[ord] or G.agree(ord,2)
        return G.cap(order)..' глава. '..G.cap(turn(event))
    end
end
local function describe(s)
    if not s or s=='' then return end
    local a=G.clean(s)
    a=a:gsub('^This is an? ([^%.]+)%.',function(x) return 'Это '..material(x)..'.' end)
    a=a:gsub('^Это ([^%.]+)%.',function(x)
        if x:find('пергаментный свиток',1,true) or x:find('-переплётный кодекс',1,true) then
            return 'Это '..material(x)..'.'
        end
    end)
    a=a:gsub('Все ремесленникство высшего качества%.','Работа безупречна.')
    a=a:gsub('Валки сделаны из ([^%.]+)%.',function(x) return 'Стержни сделаны из '..part(x,true)..'.' end)
    a=a:gsub('На предмете написано безымянный письмо *за авторством ','На свитке — письмо без названия. Автор — ')
    for _,sep in ipairs({' под названием ',' *, озаглавленный как ',' entitled '}) do
        a=a:gsub('Текстовая часть состоит из an? (%d+) page (.-)'..sep..'(.-) *за авторством ',function(n,kind,name)
            return G.cap(kind)..' '..wraptitle(name)..' ('..n..' стр.). Автор — '
        end)
        a=a:gsub('На предмете написано an? (.-)'..sep..'(.-) *за авторством ',function(kind,name)
            return 'На свитке — '..kind..' '..wraptitle(name)..'. Автор — '
        end)
    end
    a=G.work_details(a,book_sentence)
    a=a:gsub('На плите начертано: "([^"]+)"%.',function(x)
        local y=inscription(x)
        return 'Надпись на плите — «'..y:gsub('%.$','')..'».'
    end)
    a=a:gsub('It is ([^%.]+)%.',function(t) return decor(t)..'.' end)
    a=a:gsub('Этот предмет ([^%.]+)%.',function(t) return decor(t)..'.' end)
    a=a:gsub('На предмете этоn? изображение of ([^%.]+)%.',function(t) return image(t)..'.' end)
    a=writing(a)
    a=a:gsub('Дварф вернувшееся создание ','Воскресший дварф '):gsub('дварф вернувшееся создание ','воскресший дварф ')
    a=a:gsub('([Дд]варф) некромант ','%1-некромант ')
    return G.clean(a)
end
G.relic_description=describe
return {relic_description=describe,writing=writing}
end

