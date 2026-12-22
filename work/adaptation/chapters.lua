-- Titles of books and records of events mentioned in their chapters. Links
-- remain separate words in their original order, including nested subjects.
return function(G)
local function quoted(p)
    local n,tail=p.new:match('^(.-)([%.%,%!%?]*)$')
    if n:sub(1,1)~='«' then p.new='«'..n..'»'..tail end
end
local function date(s)
    s=s:gsub('in (the [a-z ]-) of (%d+)%.',function(k,y)
        if G.d.whenl[k] then return G.d.whenl[k]..' '..y..' года.' end
    end)
    return (s:gsub('^in (%d+)%.','в %1 году.'))
end
local function at(p)
    if not p or p.link>=0 then return '' end
    local stamp,rest=date(p.new):match('^([^%.]+ %d+ год[ау])(%..*)$')
    if not stamp then return '' end
    p.new=rest
    return stamp..' '
end
local function chapter(a,i)
    local here=a[i]
    local first,second,task=here.new:match('^(.-)The ([^ ]+) глава охватывает the (.-) of$')
    local label=second and G.d.chapter[second]
    if not label then return end
    local prefix=first..label..'. '
    local one,two,three,four=a[i+1],a[i+2],a[i+3],a[i+4]
    local five,six,seven,eight=a[i+5],a[i+6],a[i+7],a[i+8]
    if task=='rise' and three and two.new=='as an enemy of' then
        local stamp=at(four)
        here.new=prefix..G.cap(stamp)
        if stamp=='' then one.new=G.cap(one.new) end
        two.new='становится врагом сообщества'
        quoted(three)
    elseif task=='foundation' and five and two.new=='by' and four.new=='of' then
        local stamp=at(six)
        here.new=prefix..G.cap(stamp..'основано поселение')
        quoted(one)
        two.new='. Его основывает группа'
        quoted(three)
        four.new='из сообщества'
        quoted(five)
    elseif task=='construction' and seven and two.new=='in' and four.new=='by' and six.new=='of' then
        local stamp=at(eight)
        here.new=prefix..G.cap(stamp..'завершено строительство объекта')
        quoted(one)
        two.new='в поселении'
        quoted(three)
        four.new='. Его возводит группа'
        quoted(five)
        six.new='из сообщества'
        quoted(seven)
    end
end
local function subject(a,i)
    local here=a[i]
    local s=here.new
    local name=s:match('^Тема произведения — (.+)$')
    local one,two,three,four,five,six=a[i+1],a[i+2],a[i+3],a[i+4],a[i+5],a[i+6]
    if not one then return end
    local start='В произведении рассказано, как '
    if s=='Произведение связано с a foot race held by' and four and two.new=='in' then
        here.new='В произведении описан забег. Его устраивает сообщество'
        quoted(one)
        two.new='в поселении'
        quoted(three)
        four.new=date(four.new:gsub('^as part of (.-) in the ','на празднике «%1» in the '))
    elseif s=='Произведение связано с' and three and two.new=='attack on' then
        here.new='В произведении описано нападение. Нападающий —'
        one.new=one.new:gsub("'s$",'')
        two.new='. Цель нападения —'
    elseif s=='Произведение связано с' and one.kind==6 and one.new:find('%.$') then
        here.new='Тема произведения — сообщество'
        quoted(one)
    elseif name=='marriage of' and four and two.new=='и' then
        here.new=start..at(four)
        four.new='вступают в брак'..four.new
    elseif name=='learning of тайны жизни и смерти by' and three and two.new=='from' then
        here.new=start..at(four)
        two.new='узнаёт тайны жизни и смерти из книги'
        quoted(three)
    elseif name=='acquisition of' and five and two.new=='in' and four.new=='by' then
        here.new='В произведении описано, как '..at(six)..'у книги'
        quoted(one)
        two.new='в поселении'
        quoted(three)
        four.new='появляется новый владелец —'
    elseif name=='denial of apprenticeship of' and five and two.new=='under' and four.new=='in' then
        here.new=start..at(six)
        two.new='просит взять себя в ученики.'
        three.new=G.cap(three.new)
        four.new='отказывает в этой просьбе в поселении'
        quoted(five)
    elseif (name=='apprenticeship of' or name=='former apprenticeship of') and three and two.new=='under' then
        if name=='apprenticeship of' then
            here.new=start..at(four)
            two.new='начинает учиться. Наставник —'
        else
            here.new='В произведении рассказано, у кого '..at(four)
            two.new='проходит обучение. Наставник —'
        end
    elseif name=='studies of' and four and two.new=='in' then
        local why=four.new:find('^in order to be with the master ')
        if why then four.new=four.new:gsub('^in order to be with the master ','') end
        here.new=start..at(four)
        two.new='переезжает учиться в поселение'
        quoted(three)
        if why then four.new=', чтобы быть рядом с наставником'..four.new end
    elseif name and three and two.new=='in' then
        local before,after=name:match('^career change from (.-) to (.-) of$')
        local title=name:match('^authoring of (.-) by$')
        if title or before then
            here.new=start..at(four)
            if title then two.new='пишет сочинение «'..G.booktitle(title)..'» в поселении'
            else two.new='меняет профессию «'..before..'» на профессию «'..after..'» в поселении' end
            quoted(three)
        end
    end
end
function G.legend_chapters(a)
    for i,p in ipairs(a) do
        if p.link<0 then
            local s=p.new
            if s:find('глава охватывает',1,true) then chapter(a,i)
            elseif s:find('^Тема произведения') or s:find('^Произведение связано с') then subject(a,i) end
            p.new=G.trim(p.new)
        end
    end
end
return {}
end
