-- The generation screen and Legends build an age from several fragments.
-- An age named after a living creature needs the genitive once, unlike
-- the predefined ages and the already declined names of two powers.
return function(G)
local function power(s)
    s=G.lower(s):gsub('^the ','')
    if G.terms.role[s] then return G.terms.role[s][2] end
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
-- The short world-generation chronicle uses the already painted grid.
-- DF can draw "of" over two letters of the translated month. Only rebuild
-- a complete creation record, with its year, title, place and author.
local months={['середина весны']='весны',['середина лета']='лета',
              ['середина осени']='осени',['середина зимы']='зимы'}
local function creation(line)
    local raw,y,body=line:match('^In the ([^%d]+)(%d+), (.+)$')
    if not raw then return end
    raw=G.trim(raw):gsub(' of$','')
    local stamp=G.d.when['the '..raw]
    if not stamp then
        for month,form in pairs(months) do
            local pos=raw:find('of',1,true)
            if month==raw or (pos and #raw==#month and raw:sub(1,pos-1)==month:sub(1,pos-1)
                and raw:sub(pos+2)==month:sub(pos+2)) then
                stamp='В середине '..form
                break
            end
        end
    end
    if not stamp then return end
    local title,where,who=body:match('^(.+) был создал в +(.-) от the (.+)%.$')
    if not title then title,where,who=body:match('^(.+) was created in (.-) by the (.+)%.$') end
    if not title or where=='' or who=='' then return end
    title=title:gsub(': Природа Или Чудо%?$',': природа или чудо?')
    title=G.booktitle(title):gsub('[«»]','"')
    local out=stamp..' '..y..' года '..G.english_label(who)..' создаёт «'..title..'» в поселении '..where..'.'
    if not out:find('[a-zA-Z]') then return out end
end
-- Some rejection messages have an English opening followed by Russian
-- advice. Correct only a complete known sentence between the dialog controls.
local function warning(text,paint)
    if text(5,4,10)~='The world ' or text(7,12,10)~='Продолжить'
        or text(7,15,8)~='Прервать' then return end
    local old={}
    for y=4,10 do old[#old+1]=text(5,y,66) end
    local opener,rest=G.clean(table.concat(old,' ')):match('^(The world generator [^.]+%.)(.*)$')
    local label=opener and G.d.terrain and G.d.terrain[opener]
    if not label or rest:find('[a-zA-Z]') then return end
    local lines=G.wrap(label..rest,65)
    if #lines>#old then return end
    for i,line in ipairs(old) do
        if lines[i] or G.trim(line)~='' then paint(5,i+3,line,lines[i] or ' ',5,4) end
    end
end
local function draw(w,h,text,paint)
    if w<113 or h<32 then return end
    warning(text,paint)
    local cap=math.floor(w/2)-2
    for _,y in ipairs({1,5}) do
        local old=text(1,y,cap+1):gsub(' +$','')
        if #old<=cap then
            local next=y==1 and header(old) or year(old)
            if next~=old and #next<=cap then paint(1,y,old,next) end
        end
    end
    if not text(1,8,18):find('^Краткая летопись') then return end
    for y=10,19 do
        if text(1,y,7)=='In the ' then
            local a=text(1,y,cap):gsub(' +$','')
            local b=text(1,y+1,cap):gsub(' +$','')
            local next=creation(a..' '..b)
            if next then
                local lines=G.wrap(next,cap)
                if #lines==2 then
                    paint(1,y,a,lines[1])
                    paint(1,y+1,b,lines[2])
                end
            end
        end
    end
end
return {generation_draw=draw,generation_header=header,era_year=year,era_title=epoch}
end
