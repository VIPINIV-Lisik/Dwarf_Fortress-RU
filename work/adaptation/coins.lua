-- Coin descriptions include the issue, both faces and the historical
-- events depicted on them. Keep the date, currency and artwork names.
return function(G)
local function bare(s)
    return (G.trim(s):gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function quote(s)
    return '«'..bare(s)..'»'
end
local metals={}
for _,m in ipairs({
    {'золото','золотой','золотая','золотые','gold'},
    {'серебро','серебряный','серебряная','серебряные','silver'},
    {'медь','медный','медная','медные','copper'},
    {'платина','платиновый','платиновая','платиновые','platinum'},
    {'бронза','бронзовый','бронзовая','бронзовые','bronze'},
    {'железо','железный','железная','железные','iron'},
    {'сталь','стальной','стальная','стальные','steel'},
}) do
    for _,token in ipairs(m) do metals[token]=m[1] end
end
local function coin(s,stacked)
    s=s:gsub(' монетаs$',' монеты')
    local place,num,mat=s:match('^(.+) (%d+) (.+) монет[аы]$')
    if not mat then mat,place,num=s:match('^(.+) монет[аы] [(](.+), (%d+)[)]$') end
    if not mat then
        local origin,metal=s:match('^(.+) ([^ ]+) монет[аы]$')
        if origin and metals[metal] then place,mat=origin,metals[metal] end
    end
    if not mat then return end
    local many=stacked or s:find(' монеты$') or s:find(' монеты (',1,true)
    local g=many and 4 or 2
    local unit=many and 'монеты' or 'монета'
    local label=G.material_name(metals[mat] or mat,unit,g)
    if not metals[mat] and (mat:match('ая$') or mat:match('ые$')) then label=mat..' '..unit end
    return label..' ('..place..(num and ', '..num or '')..')',g
end
G.coin_title=coin
local quality={
    ['хорошего исполнения']='умело выполненное изображение',
    ['превосходного исполнения']='превосходное изображение',
    ['необыкновенного исполнения']='тончайшее изображение',
    ['шедеврального исполнения']='мастерски выполненное изображение',
    ['отличного исполнения']='отличное изображение',
    ['замечательного исполнения']='отличное изображение',
    ['искусного исполнения']='искусное изображение',
}
local assessment={
    ['хорошего исполнения']='Изображение выполнено умело',
    ['превосходного исполнения']='Работа выполнена превосходно',
    ['необыкновенного исполнения']='Работа отличается исключительной тонкостью',
    ['шедеврального исполнения']='Изображение — шедевр',
    ['отличного исполнения']='Работа выполнена отлично',
    ['замечательного исполнения']='Работа выполнена отлично',
    ['искусного исполнения']='Изображение выполнено искусно',
}
local odd={['гробs']='гробы',['шкафs']='шкафы',['тронs']='троны',['фонтанs']='фонтаны',
    ['домs']='дома',['столs']='столы',['молотs']='молоты',['дверьs']='двери',
    ['мостs']='мосты',['щитs']='щиты',['книгаs']='книги',['бочкаs']='бочки',
    ['наконечник стрелы баллистыs']='наконечники стрел баллисты',['вытяжной столs']='вытяжные столы',
    ['игрушкаs']='игрушки',['тотемs']='тотемы',['инструментs']='инструменты',['сосудs']='сосуды',
    ['каменьs']='камни',['нитьs']='нити',['самоцветs']='самоцветы',['рогs']='рога',['кубs']='кубы'}
local shape_case={
    ['лунный серп']={'лунный серп','лунного серпа','лунному серпу','лунный серп','лунным серпом','лунном серпе'},
    ['лунные серпы']={'лунные серпы','лунных серпов','лунным серпам','лунные серпы','лунными серпами','лунных серпах'},
    ['половина луны']={'половина луны','половины луны','половине луны','половину луны','половиной луны','половине луны'},
    ['половинки луны']={'половинки луны','половинок луны','половинкам луны','половинки луны','половинками луны','половинках луны'},
}
local function shape_form(word,index)
    local f=shape_case[word]
    return f and f[index] or G.inflect(word,index)
end
local function subject(raw)
    local s=bare(raw)
    local shape=G.d.coin_shape and G.d.coin_shape[s]
    if shape then return shape,shape_form(shape,2) end
    local name,race=s:match('^(.+) the (.+)$')
    if name and not race:find('[a-zA-Z]') then
        local artifact=G.item_name(race)
        if artifact then return artifact..' «'..name..'»' end
        return race..' '..name
    end
    local singular=s:match('^(.+)s$')
    s=odd[s] or (singular and G.item_plurals[singular]) or s
    if G.cases[s] or s=='манго' or s=='лист бумаги' then return s,G.inflect(s,2) end
    return s
end
local quantity={
    [2]='двух',[3]='трёх',[4]='четырёх',[5]='пяти',[6]='шести',[7]='семи',
    [8]='восьми',[9]='девяти',[10]='десяти',[11]='одиннадцати',[12]='двенадцати',
    [13]='тринадцати',[14]='четырнадцати',[15]='пятнадцати',[16]='шестнадцати',
    [17]='семнадцати',[18]='восемнадцати',[19]='девятнадцати',[20]='двадцати',
}
local function counted(s)
    local number,what=s:match('^([a-z0-9-]+) (.+)$')
    if not number or what:find(' the ',1,true) or what:find(' and ',1,true) then return end
    local n=tonumber(G.d.num[number] or number)
    if not n or n<1 then return end
    local value,genitive=subject(what)
    if value:find('[a-zA-Z]') then return end
    -- In a genitive phrase (e.g. "image of two trees"), counts other than
    -- 1, 21, ... need the genitive plural, even for two through four.
    if genitive and (n%10~=1 or n%100==11) then
        return value..' ('..n..')',(quantity[n] or tostring(n))..' '..genitive
    end
    return value..' ('..n..')'
end
local function figures(s)
    local out={}
    for _,v in ipairs(G.words(s:gsub(', and ',', '):gsub(' and ',', '),', ')) do out[#out+1]=counted(v) or subject(v) end
    return G.list(out)
end
local function surround(s)
    local actor,others=s:match('^(.+) is окружены (.+)$')
    if not actor then actor,others=s:match('^(.+) are окружены (.+)$') end
    return actor,others
end
local function action(s)
    local actor,verb=s:match('^(.+) are (.+)$')
    local plural=actor~=nil
    if not actor then actor,verb=s:match('^(.+) is (.+)$') end
    if not actor then return end
    local pose=G.d.coin_pose and G.d.coin_pose[verb]
    if pose then
        local single,many=pose:match('^([^|]+)|([^|]+)$')
        return figures(actor)..' '..(plural and many or single),actor
    end
    if not G.d.coin_action then return end
    -- Match a complete verb phrase, preferring the longest one.
    for i=#verb-1,2,-1 do
        if verb:sub(i,i)==' ' then
            local forms=G.d.coin_action[verb:sub(1,i-1)]
            if forms then
                local single,many,case=forms:match('^([^|]+)|([^|]+)|(%d)$')
                local object=verb:sub(i+1)
                local value=subject(object)
                if value=='themselves' or value=='себя' then value='себя'
                elseif G.cases[value] or (G.d.coin_shape and G.d.coin_shape[bare(object)]) then
                    local figure=G.d.coin_shape and G.d.coin_shape[bare(object)]
                    if figure and case=='4' and (figure=='звёзды' or figure:match(' звёзды$')) then
                        value=figure
                    elseif figure then
                        value=shape_form(figure,tonumber(case))
                    else
                        value=G.inflect(value,tonumber(case))
                    end
                else
                    local name,kind=bare(object):match('^(.+) the (.+)$')
                    if name and G.cases[kind] then
                        value=G.inflect(kind,tonumber(case))..' '..name
                    elseif value:find('[a-zA-Z]') then return end
                end
                return figures(actor)..' '..(plural and many or single)..' '..value,actor,object
            end
        end
    end
end
-- Merge a follow-up sentence only if it accounts for all the figures.
local function scene(who,following)
    if not following then return end
    local actor,crowd=surround(following)
    if actor then
        local name,race,rest=who:match('^(.+) the (.-) and (.+)$')
        if name and bare(name)==bare(actor) and bare(rest)==bare(crowd) then
            local _,genitive=subject(crowd)
            if genitive then
                local word=subject(name..' the '..race)
                if (race=='дварф' and bare(rest)=='дварфы') or
                   (race=='эльф' and bare(rest)=='эльфы') then genitive='сородичей' end
                return word..' в окружении '..genitive
            end
        end
    end
    local laughing=following:match('^(.+) are смеются$')
    if laughing and bare(laughing)==bare(who) then return 'смеющиеся '..figures(who) end
    local travelling=following:match('^(.+) are путешествуют$')
    if travelling and bare(travelling)==bare(who) then return figures(who)..' в пути' end
    local line,actor_name,object=action(following)
    if line and figures(who)==figures(actor_name)..(object and ' и '..figures(object) or '') then
        return line,true
    end
end
local function side(s,following)
    local on,rest=s:match('^На (.-) стороне монеты этоn?[ \t\r\n]*(.+)$')
    if not on then return end
    local face='На '..on..' стороне'
    local title,art=rest:match('^исполнение (.+), an? (.+)$')
    art=art or rest
    local q,who=art:match('^(.-)изображение of (.+)$')
    if not who then return end
    q=G.trim(q)
    local about,active=scene(who,following)
    local combined=about~=nil
    local object,genitive=counted(who)
    local numbered=object~=nil
    if not object then object,genitive=subject(who) end
    if not about then about=genitive and object or figures(who) end
    local rating=quality[q] or (q=='' and 'изображение' or 'изображение '..q)
    if not combined and genitive and (quality[q] or (q=='' and (title or numbered))) then
        local lead=title and ' воспроизведена работа '..quote(title)..' — ' or ' — '
        return face..lead..rating..' '..genitive,false
    end
    local label=face..(active and ' ' or ' — ')..about
    if title then label=label..'. Название работы — '..quote(title) end
    if q~='' then label=label..'. '..(assessment[q] or G.cap(rating)) end
    return label,combined
end
local function symbol(s)
    local who,kind=s:match('^Изображение %- символ (.+), an? (.+)$')
    if who then
        local adj=kind:match('^(.+) цивилизация$')
        if adj then return 'Это символ '..G.inflect(G.agree(adj,2)..' цивилизация',2)..' '..quote(who) end
        return 'Это символ объединения '..quote(who)..' ('..kind..')'
    end
end
local offices={
    ['король']='стал королём',['королева']='стала королевой',
    ['барон']='стал бароном',['баронесса']='стала баронессой',
    ['герцог']='стал герцогом',['герцогиня']='стала герцогиней',
    ['граф']='стал графом',['графиня']='стала графиней',
}
local function coronation(scene)
    local person,role,group,year=scene:match('^the ascension of the [^ ]+ (.-) to the position of ([^ ]+) of (.+) in (%d+)$')
    if person and offices[role] and not person:find('[a-zA-Z]') then
        return 'В '..year..' году '..person..' '..offices[role]..' державы '..quote(group)
    end
end
local function event(s)
    local scene=s:match('^Работа относится к (.+)$')
    if not scene then return end
    local base,tail=scene:match('^(.-) в течение (.+)$')
    local title=coronation(base or scene) or G.event_title(base or scene,false)
    if not title then return end
    local extra=''
    if tail then
        local ordinal,festival=bare(tail):match('^(.-) [^ ]+.- Состязание в метании of (.+)$')
        if ordinal and title:find('Состязание в метании ',1,true) and title:find(festival,1,true) then
            local number=G.agree(ordinal,3)
            return (title:gsub('Состязание в метании ',function() return number..' состязание в метании ' end,1))
        end
        local order,kind,festival=bare(tail):match('^([^ ]+) (.+) of (.+)$')
        if order and kind and festival then
            local contest=G.uncap(kind)
            if contest=='декламация стихов' then contest='вечер поэзии' end
            if contest=='вечер поэзии' then order=G.agree(order,1) end
            extra='. В программе — '..G.uncap(order)..' '..contest
            if not title:find(festival,1,true) then extra=extra..' на празднике '..quote(festival) end
        else
            local name,second=tail:match('^(.+), "([^"]+)"$')
            extra=name and '. Название события — '..quote(name)..' ('..quote(second)..')' or '. В рамках события '..quote(tail)
        end
    end
    return title..extra
end
local function movement(s)
    local actor,others=surround(s)
    if actor then return 'В центре — '..subject(actor)..', вокруг — '..figures(others) end
    local act_line=action(s)
    if act_line then return G.cap(act_line) end
    local who,act=s:match('^(.+) are (.+)$')
    if not who then who,act=s:match('^(.+) is (.+)$') end
    if who and not act:find('[a-zA-Z]') then return G.cap(figures(who))..' '..act end
end
local function issue(metal,count)
    metal=metals[metal] or metal
    if not count then return G.cap(G.material_name(metal,'монета',2)) end
    local n=tonumber(count)%100
    if n<11 or n>14 then n=n%10 end
    local many=G.material_name(metal,'монеты',4)
    local unit=n==1 and G.material_name(metal,'монета',2) or n>=2 and n<=4 and many or G.inflect(many,2)
    return 'В стопке '..count..' '..unit
end
local function description(s)
    local first,issued,place,year,art=G.clean(s):match('^([^%.]+)%. Это ([^%.]-) валюта (.-) с года (%d+)%. ?(.*)$')
    if not year or not (first:find(' монет[аы]s?$') or first:find(' coins?$')) then return end
    local count=first:match('^Это пачка (%d+) ') or first:match('^This is a stack of (%d+) ')
    local out={issue(issued,count),'Валюта '..quote(place),'Год чеканки — '..year}
    local parts={}
    for part in art:gmatch('[^%.]+') do
        part=G.trim(part)
        if part~='' then parts[#parts+1]=part end
    end
    local i=1
    while i<=#parts do
        local part=parts[i]
        local face,paired=side(part,parts[i+1])
        out[#out+1]=face or symbol(part) or event(part) or movement(part) or part
        i=i+(paired and 2 or 1)
    end
    return table.concat(out,'. ')..'.'
end
G.coin_description=description
-- DF uses the same descriptions of figures, poses and historical
-- events on sculptures. Keep their grammar independent of the medium.
G.artwork={figures=figures,action=action,event=event,surround=surround,counted=counted}
return {coin_description=description,coin_title=coin}
end
