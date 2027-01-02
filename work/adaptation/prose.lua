-- Presentation rules shared by the embark and adventure character panels.
return function(G)
local verbs={'не придаёт','глубоко уважает','высоко ценит','очень дорожит','уважает','ценит','любит','чтит',
    'презирает','дорожит','не любит','терпеть не может','не выносит самой мысли о','тяготится',
    'не слишком ценит','глубоко чтит','превыше всего ставит'}
local function split_predicate(s)
    for _,v in ipairs(verbs) do
        if s:sub(1,#v+1)==v..' ' then
            local tail=s:sub(#v+2)
            -- Two relative clauses describe two groups of people. Keep
            -- both objects explicit and close the first clause with a comma.
            if tail:find('^тех, кто ') then return v,tail,'','relative' end
            if not tail:find(',') and (v=='ценит' or not tail:find(' и ',1,true)) then
                if v~='не придаёт' then return v,tail,'' end
                local word=tail:match('^(.-) особого значения$')
                if word then return v,word,' особого значения' end
            end
        end
    end
end
function G.values_prose(prefix,out)
    local predicates={}
    local i=1
    while i<=#out do
        local v,first,post,kind=split_predicate(out[i])
        if not v then
            predicates[#predicates+1]=out[i]
            i=i+1
        else
            local list={first}
            i=i+1
            while i<=#out and #list<5 do
                local nextv,n,nextp,nextkind=split_predicate(out[i])
                if v~=nextv or nextp~=post or kind~=nextkind then break end
                list[#list+1]=n
                i=i+1
            end
            -- Keep compound objects intact on both sides of the last
            -- conjunction, e.g. «праздники и веселье, а также свободное время».
            local n=#list
            local objects=G.list(list)
            if n>1 and kind=='relative' then
                objects=table.concat(list,', ',1,n-1)..', и '..list[n]
            elseif n>1 and (list[n-1]:find(' и ',1,true) or list[n]:find(' и ',1,true)) then
                objects=table.concat(list,', ',1,n-1)..', а также '..list[n]
            end
            predicates[#predicates+1]=v..' '..objects..post
        end
    end
    local sent={}
    i=1
    while i<=#predicates do
        local s=predicates[i]
        if predicates[i+1] and predicates[i+1]:find('^считает ') then
            s=s:gsub('^считает, что ','полагает, что ')
        end
        if i==1 then s=prefix..' '..s end
        if i<#predicates and #s+#predicates[i+1]<101 and not s:find(' и ',1,true)
            and not predicates[i+1]:find(' и ',1,true) and not s:find('что ',1,true)
            and not predicates[i]:find(',',1,true) and not predicates[i+1]:find(',',1,true) then
            s=s..' и '..predicates[i+1]
            i=i+1
        end
        sent[#sent+1]=G.cap(s)
        i=i+1
    end
    return table.concat(sent,'. ')
end
local function no_person(s)
    local v=s:match('^([^ ]+) ')
    if v=='Он' or v=='Она' or v=='Оно' then return s:sub(#v+2),v end
    return s
end
local function simple(s)
    return #s<44 and not s:find(',',1,true) and not s:find(' и ',1,true) and not s:find(' но ',1,true)
        and not s:find('мечтает ',1,true) and not s:find('несмотря',1,true) and not s:find('хотя ',1,true)
end
function G.traits_prose(text)
    if not text or not text:find('. ',1,true) or text:find('[A-Za-z]') then return text end
    local out={}
    local parts=G.words(text:gsub('%. ','\1'),'\1')
    local i=1
    local initial=nil
    while i<=#parts do
        local p=parts[i]
        local w,subj=no_person(p)
        if i==1 then initial=subj end
        local same=subj and subj==initial
        local show=not same or i==1 or #out%5==0
        local s=show and p or G.cap(w)
        local nx=parts[i+1]
        if same and nx and simple(w) and (i==1 or #out%3==2) then
            local b,subj2=no_person(nx)
            if subj2==initial and simple(b) and w:sub(1,3)~='не ' and b:sub(1,3)~='не ' and #w+#b<65 then
                s=s..' и '..b
                i=i+1
            end
        end
        out[#out+1]=s
        i=i+1
    end
    return table.concat(out,'. ')
end
local relabel={
    {'^средней длины ([^ ,%.]+)','%1 средней длины'},
    {'переносица вогнутая','переносица вогнута'},
    {'переносица выпуклая','переносица выступает'},
    {'волосы коричневые','волосы каштановые'},
    {'глаза коричневые','глаза карие'},
    {'кожа экрю','кожа цвета экрю'},
    {'резко крючковатый','сильно загнут крючком'},
    {'уши приплюснутые','уши прижаты к голове'},
    {'невероятно прямые','совершенно прямые'},
    {'глаза запавшие','глаза глубоко посажены'},
    {'глаза глубоко запавшие','глаза сильно запали'},
    {'глаза широко посаженные','глаза широко посажены'},
    {'глаза близко посаженные','глаза близко посажены'},
    {'брови очень высокие','брови высоко посажены'},
    {'брови невероятно высокие','брови необычайно высоко посажены'},
    {' с чётко выраженными мышцами',' с хорошо развитой мускулатурой'},
    {' имеет коренастое тело почти без жира',' коренастого телосложения, почти без жира'},
    {' имеет коренастое тело',' коренастого телосложения'},
    {' имеет худощавое тело',' худощавого телосложения'},
    {'уши со свободными мочками слегка приплюснутые','уши слегка прижаты к голове, мочки свободные'},
    {'уши со свободными мочками очень приплюснутые','уши плотно прижаты к голове, мочки свободные'},
    {'болезням и очень хлипка','болезням и очень хрупка'},
    {'он невысокий$','он невысокого роста'},
    {'она невысокая$','она невысокого роста'},
    {'он высокий$','он высокого роста'},
    {'она высокая$','она высокого роста'},
}
local tones={
    ['жжёно-сиенские']='цвета жжёной сиены',['жжёно-умбровые']='цвета жжёной умбры',
    ['жжёно-умбровая']='цвета жжёной умбры',['жжёно-сиенская']='цвета жжёной сиены',
    ['гелиотроповые']='цвета гелиотропа',['экрю']='цвета экрю',['умбровая']='цвета умбры',
    ['речной синий']='цвета речной воды',['речные синие']='цвета речной воды',
}
local function softer(x)
    for _,q in ipairs(relabel) do x=x:gsub(q[1],q[2]) end
    x=x:gsub(' ([^ ]+)$',function(w)
        if tones[w] and not x:find('цвета ',1,true) then return ' '..tones[w] end
    end)
    return x
end
local function simplify_collections(a)
    for _,noun in ipairs({'глаза','волосы'}) do
        local found,details={},{}
        for i,s in ipairs(a) do
            local part=s:match('^'..noun..' (.+)$')
            if part then
                found[#found+1]=i
                details[#details+1]=part
            end
        end
        if #found==2 then
            local x,y=details[1],details[2]
            local color=G.lower(y)
            if noun=='глаза' and y:match('^с ') then
                a[found[1]]=noun..' '..x..', '..y
                a[found[2]]=''
            elseif noun=='глаза' and G.eye_colours and G.eye_colours[x] then
                local head=x:match('^цвета ') and noun..' '..x or x..' '..noun
                a[found[1]]=head..' '..y
                a[found[2]]=''
            elseif noun=='волосы' and (x=='сбриты' or x=='вьются мелкими кудрями') then
                if y:match('^цвета ') then a[found[1]]='волосы '..y..' '..x
                elseif y:match('ые$') or y:match('ие$') then a[found[1]]=color..' волосы '..x
                elseif x=='сбриты' then a[found[1]]='волосы сбриты, от природы '..y
                else a[found[1]]='волосы '..x..', '..y end
                a[found[2]]=''
            elseif noun=='волосы' and #x<32 and #y<32 and x~=y and not y:find('сбрит',1,true) then
                a[found[1]]=noun..' '..x..', '..y
                a[found[2]]=''
            end
        end
    end
end
function G.looks_prose(s)
    if not s or s=='' or s:find('[A-Za-z]') then return s end
    local parts={}
    local punct=s:match('[.!?]$') or ''
    local str=punct~='' and s:sub(1,-2) or s
    for _,v in ipairs(G.words(str:gsub('%. +','\1'),'\1')) do
        local t=G.trim(v):gsub('^Его ',''):gsub('^Её ','')
        if t~='' then parts[#parts+1]=softer(G.uncap(t)) end
    end
    simplify_collections(parts)
    local out={}
    for i,x in ipairs(parts) do
        if x~='' then
            local prev=out[#out]
            if prev and #prev+#x<51 and not prev:find(',',1,true)
                and not prev:find(' и ',1,true) and not x:find(',',1,true) and not x:find(' и ',1,true)
                and not prev:match('^Он') and not prev:match('^У ') and not prev:match('^Невысокое крепкое')
                and not x:match('^он') and not x:match('^у ') and not x:match('^имеет ') then
                out[#out]=prev..', '..x
            else out[#out+1]=G.cap(x) end
        end
    end
    return table.concat(out,'. ')..punct
end
return {}
end

