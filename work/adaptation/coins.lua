-- Coin descriptions include the issue, both faces and the historical
-- events depicted on them. Keep the date, currency and artwork names.
return function(G)
local function bare(s)
    return (G.trim(s):gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function quote(s)
    return '«'..bare(s)..'»'
end
local function coin(s,stacked)
    s=s:gsub(' монетаs$',' монеты')
    local place,num,mat=s:match('^(.-) (%d+) (.+) монет[аы]$')
    if not mat then mat,place,num=s:match('^(.+) монета [(](.+), (%d+)[)]$') end
    if not mat then return end
    local many=stacked or s:find(' монеты$')
    local g=many and 4 or 2
    local unit=many and 'монеты' or 'монета'
    local label=G.material_name(mat,unit,g)
    if mat:match('ая$') or mat:match('ые$') then label=mat..' '..unit end
    return label..' ('..place..', '..num..')',g
end
G.coin_title=coin
local quality={
    ['хорошего исполнения']='умело выполненное изображение',
    ['превосходного исполнения']='превосходное изображение',
    ['необыкновенного исполнения']='исключительно тонкая работа',
    ['шедеврального исполнения']='искусно выполненное изображение',
    ['отличного исполнения']='отличное изображение',
    ['замечательного исполнения']='отличное изображение',
    ['искусного исполнения']='искусно выполненное изображение',
}
local odd={['гробs']='гробы',['шкафs']='шкафы',['тронs']='троны',['фонтанs']='фонтаны',
    ['домs']='дома',['столs']='столы',['молотs']='молоты',['дверьs']='двери',
    ['мостs']='мосты',['щитs']='щиты',['книгаs']='книги',['бочкаs']='бочки'}
local function subject(raw)
    local s=bare(raw)
    local name,race=s:match('^(.+) the (.+)$')
    if name and not race:find('[a-zA-Z]') then return race..' '..name end
    if odd[s] then return odd[s] end
    return s
end
local function figures(s)
    local out={}
    for _,v in ipairs(G.words(s:gsub(', and ',', '):gsub(' and ',', '),', ')) do out[#out+1]=subject(v) end
    return G.list(out)
end
local function side(s)
    local on,rest=s:match('^На (.-) стороне монеты этоn?[ \t\r\n]*(.+)$')
    if not on then return end
    local face='На '..on..' стороне'
    local title,art=rest:match('^исполнение (.+), an? (.+)$')
    art=art or rest
    local q,who=art:match('^(.-)изображение of (.+)$')
    if not who then return end
    local about=figures(who)
    q=G.trim(q)
    if title then
        local rating=quality[q] or (q=='' and 'изображение' or 'изображение '..q)
        return face..' воспроизведено произведение '..quote(title)..'. На нём '..about..'. '..G.cap(rating)
    end
    if q=='' then return face..' — '..about end
    local rating=quality[q] or 'изображение '..q
    if rating:find('изображение',1,true) then
        return face..' — '..rating..'. На нём '..about
    end
    return face..' — '..about..'. '..G.cap(rating)
end
local function symbol(s)
    local who,kind=s:match('^Изображение %- символ (.+), an? (.+)$')
    if who then
        local adj=kind:match('^(.+) цивилизация$')
        if adj then return 'Это символ '..G.inflect(G.agree(adj,2)..' цивилизация',2)..' '..quote(who) end
        return 'Это символ объединения '..quote(who)..' ('..kind..')'
    end
end
local function event(s)
    local scene=s:match('^Работа относится к (.+)$')
    if not scene then return end
    local base,tail=scene:match('^(.-) в течение (.+)$')
    local title=G.event_title(base or scene,false)
    if not title then return end
    local extra=''
    if tail then
        local order,kind,festival=bare(tail):match('^([^ ]+) (.+) of (.+)$')
        if order and kind and festival then
            local contest=G.uncap(kind)
            if contest=='декламация стихов' then contest='вечер поэзии' end
            if contest=='вечер поэзии' then order=G.agree(order,1) end
            extra='. В программе — '..G.uncap(order)..' '..contest
            if not title:find(festival,1,true) then extra=extra..' на празднике '..quote(festival) end
        else extra='. В рамках события '..quote(tail) end
    end
    return title..extra
end
local function movement(s)
    local actor,others=s:match('^(.+) is окружены (.+)$')
    if not actor then actor,others=s:match('^(.+) are окружены (.+)$') end
    if actor then return 'В центре — '..subject(actor)..', вокруг — '..figures(others) end
    local who,act=s:match('^(.+) are (.+)$')
    if not who then who,act=s:match('^(.+) is (.+)$') end
    if who and not act:find('[a-zA-Z]') then return G.cap(figures(who))..' '..act end
end
local function description(s)
    local issued,place,year=s:match('Это ([^%.]-) валюта (.-) с года (%d+)%.')
    if not place then return end
    local count=s:match('^Это пачка (%d+) ')
    local money=G.material_name(issued,count and 'монеты' or 'монета',count and 4 or 2)
    local text=G.cap(money)..'. Валюта '..quote(place)..', выпуск '..year..' года'
    if count then text=text..'. Монет в стопке — '..count end
    local out={text}
    local skip=2
    for part in G.clean(s):gmatch('[^%.]+') do
        part=G.trim(part)
        if skip>0 then skip=skip-1
        elseif part~='' then
            out[#out+1]=side(part) or symbol(part) or event(part) or movement(part) or part
        end
    end
    local res=table.concat(out,'. ')..'.'
    res=res:gsub('На нём дварфы%. Дварфы ','На нём дварфы ')
    return res
end
G.coin_description=description
return {coin_description=description,coin_title=coin}
end
