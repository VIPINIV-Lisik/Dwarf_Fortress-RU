-- Titles of generated works and fragments split by live links.
return function(G)
local function number(n) return G.d.num[n] or n end
local title=G.booktitle
local function describe(s)
    local text=G.prose_review and G.prose_review(s) or s
    text=text:gsub('Текстовая часть состоит из an? (%d+) page безымянный письмоза авторством','Это письмо без названия объёмом в %1 стр. Автор —')
    text=text:gsub('Произведение связано с нюансы of ([^%.]+)%.','В произведении подробно разбирается тема «%1».')
    text=text:gsub('Это (.-) «(.-)» объёмом в (%d+) стр%. ([^%.]-)за авторством','Это %1 «%2. %4» объёмом в %3 стр. Автор —')
    text=text:gsub('На предмете написано an? (.-) , озаглавленный как (.-)за авторством','На предмете записан текст «%2». Жанр — %1. Автор —')
    text=text:gsub('Произведение связано с the ([^%.]+)$','Тема произведения — %1')
    text=text:gsub('Произведение связано с ([^%.]+)%.',function(what)
        if not what:find('[A-Za-z]') then return 'Тема произведения — '..what..'.' end
    end)
    text=text:gsub('Произведение связано с приемы','В произведении разобраны приёмы')
    text=text:gsub('Произведение связано с теория, что','В произведении рассматривается теория о том, что')
    text=text:gsub('Произведение связано с метод ','В произведении изложен метод ')
    text=text:gsub('Произведение связано с создание ','Тема произведения — создание ')
    text=text:gsub('Произведение связано с (.-) как музыкальный жанр%.','Тема произведения — музыкальный жанр «%1».')
    text=text:gsub('Работа состоит из ([a-z -]+) глав[ыи]?%.',function(n) return 'Число глав — '..number(n)..'.' end)
    text=text:gsub('Глава (%d+)%. ([^ ])',function(i,c) return 'Глава '..i..'. '..G.cap(c) end)
    text=text:gsub('(И [A-Za-z]+ пели: [«"][^«»"]+![»"])',title)
    text=text:gsub('«([^»]-)»',function(n) return '«'..title(n)..'»' end)
    text=text:gsub('«([^»]-)«([^»]-)»»','«%1"%2"»')
    text=text:gsub('«([^«»]+)«([^«»]+)»»','«%1"%2"»')
    text=text:gsub('Текст настолько порочное, насколько возможно%.','Текст проникнут порочностью.')
    text=text:gsub('Текст абсолютно злобное%.','Каждая строка дышит злобой.')
    text=text:gsub('Текст очень сострадательное%.','Текст проникнут состраданием.')
    text=text:gsub('Текст цветасто%.','Стиль цветистый.')
    text=text:gsub('Текст тщательно механизирован','Стиль сухой и выверенный')
    text=text:gsub('Текст (.-) and it ','Повествование %1 и ')
    text=text:gsub(' and it ',' и '):gsub(' yet it ',', но при этом ')
    text=text:gsub(' и абсолютно злобное%.',', а тон крайне злобный.')
    text=text:gsub('немного снисходительное','слегка снисходительный тон')
    text=text:gsub('В целом, проза не так уж плоха, но и не лучше других%.','В целом проза вполне сносная, хотя ничем не выделяется.')
    text=text:gsub('В целом, проза довольно сносная%.','В целом проза вполне сносная.')
    return text
end
local function art(s)
    local text=s
    text=text:gsub('На нём two ромбы','На нём два ромба'):gsub('На нём three ромбы','На нём три ромба')
    text=text:gsub('На нём ([a-z-]+) ([^%.]+)%.',function(n,subj)
        if G.d.num[n] then return 'Сюжет — '..subj..'. Количество — '..number(n)..'.' end
    end)
    text=text:gsub('^and дварфы%.','и другие дварфы.'):gsub('^and гоблины%.','и другие гоблины.'):gsub('^and эльфы%.','и другие эльфы.')
    text=text:gsub('^and ([^%.]+)%.','и %1.')
    text=text:gsub('greenа glass','зелёного стекла'):gsub('clearа glass','прозрачного стекла'):gsub('crystalа glass','хрусталя')
    text=text:gsub(' and обвит полосами ','. Предмет обвивают ')
    text=text:gsub(' and угрожает шипами из ([^%.]-) кость%.',function(creature) return '. На нём шипы из кости '..G.gen(creature)..'.' end)
    text=text:gsub(' and угрожает шипами из (.-)%.',function(m) return '. На нём шипы из '..G.gen(m)..'.' end)
    text=text:gsub(' and инкрустирован ','. Материал инкрустации — ')
    text=text:gsub('шипы из ([^%.]-) and ([^%.]+)%.',function(a,b) return 'шипы из '..a..' и '..G.gen(b)..'.' end)
    text=text:gsub('из ([^%.]-) and ([^%.]+)%.',function(a,b) return 'из '..a..' и '..G.gen(b)..'.' end)
    text=text:gsub('гранитных кабошон ','гранитных кабошонов ')
    text=text:gsub('Из предмета грозно торчат шипы из','Предмет усажен шипами из')
    text=text:gsub('С предмета свисают кольца из','Подвески выполнены из')
    return text
end
local function book(s)
    local v=s
    if v:find('Текст',1,true) or v:find('«',1,true) or v:find('роизведение',1,true) or v:find('авторством',1,true) or v:find('Глава',1,true) or v:find('проза',1,true) then v=describe(v) end
    if v:find(' and ',1,true) or v:find('^and ') or v:find('На нём',1,true) or v:find(' glass',1,true) then v=art(v) end
    v=v:gsub('Убийств — ([a-zA-Z-]+)',function(n) return 'Убийств — '..number(n) end)
    v=v:gsub('^and угрожал%.','В ход идут угрозы.'):gsub('^and сделал лестные замечания%.','В ход идёт лесть.')
    v=v:gsub('^и угрожал%.','В ход идут угрозы.'):gsub('^и сделал лестные замечания%.','В ход идёт лесть.')
    v=v:gsub('^One ([^%.]+) in$','Место обитания (%1) —')
    v=v:gsub('^the ([^ ]+)$','%1')
    v=v:gsub('^and$','и')
    v=v:gsub('^in (the [a-z]+ [a-z]+) of (%d+)%.',function(m,n) if G.d.whenl[m] then return G.d.whenl[m]..' '..n..' года.' end end)
    v=v:gsub('^in (the [a-z]+) of (%d+)%.',function(m,n) if G.d.whenl[m] then return G.d.whenl[m]..' '..n..' года.' end end)
    return v
end
G.book=book
G.booktitle=title
return {tale=book}
end

