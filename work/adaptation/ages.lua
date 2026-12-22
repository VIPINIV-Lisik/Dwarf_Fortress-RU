-- The generation screen and Legends build an age from several fragments.
-- An age named after a living creature needs the genitive once, unlike
-- the predefined ages and the already declined names of two powers.
return function(G)
local function power(s)
    s=G.lower(s):gsub('^the ','')
    local word=G.d.era_beast[s] or s
    if word:find('[A-Za-z]') then return end
    return G.gen(word)
end
local function epoch(s)
    local prefix=s:match('^[Tt]he (.+)$') or s
    local low=G.lower(prefix)
    local old=G.d.ages[low]
    if old then return old end
    local v=low:match('^age of (.+)$') or low:match('^(.+) age$')
    if v then
        local first,last=v:match('^(.+) and (.+)$')
        if not first then first,last=v:match('^(.+) и (.+)$') end
        if first then
            local a,b=power(first),power(last)
            if a and b then return 'Эпоха '..a..' и '..b end
        else
            local a=power(v)
            if a then return 'Эпоха '..a end
        end
    end
    if low=='эпоха двух сил' or low=='age of two powers' then return 'Эпоха двух сил' end
    if low:find('^эпоха ') or low:find('^эра ') or low:find('^век ') or low:find('^время ') then
        return G.cap(prefix)
    end
    return s
end
G.epoch=epoch
local function year(s)
    local label,n=s:match('^(.+), год (%d+)$')
    if not label then label,n=s:match('^(.+), year (%d+)$') end
    if label then return epoch(label)..', год '..n end
    return s
end
local function header(s)
    local name,n=s:match('^Создаётся (.+) %((%d+) отбраковано%)$')
    name=name or s:match('^Создаётся (.+)$')
    if not name then return s end
    local base,meaning=name:match('^(.+), "([^"]+)"$')
    if not base then return s end
    local head='Мир '..base..' («'..meaning..'»)'
    if not n then return head end
    local x=tonumber(n)
    local form=(x%100>=11 and x%100<=14) and 'карт' or x%10==1 and 'карта'
        or (x%10>=2 and x%10<=4) and 'карты' or 'карт'
    return head..' ('..(form=='карта' and 'отклонена ' or 'отклонено ')..n..' '..form..')'
end
local function draw(w,h,text,paint)
    if w<113 or h<32 then return end
    local cap=math.floor(w/2)-2
    for _,y in ipairs({1,5}) do
        local old=text(1,y,cap+1):gsub(' +$','')
        if #old<=cap then
            local next=y==1 and header(old) or year(old)
            if next~=old and #next<=cap then paint(1,y,old,next) end
        end
    end
end
return {generation_draw=draw,generation_header=header,era_year=year,era_title=epoch}
end
