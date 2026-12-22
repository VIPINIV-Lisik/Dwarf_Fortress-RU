-- Resolve the names of actors, workshop jobs and supplies that the vanilla
-- report formatter inserts between otherwise translatable text fragments.
return function(G)
local nouns,adjs,tails,terms,types={},{},{},{},{}
local gender={m=1,f=2,n=3,p=4}
local function unpack_rows(path,fn)
    local f=assert(io.open(path,'rb'))
    for line in f:lines() do fn(G.words(line:gsub('\r$',''),'\t')) end
    f:close()
end
unpack_rows('df-ru/adaptation/names-en.tsv',function(x)
    if x[1] and x[2] then terms[x[1]]=x[2] end
end)
unpack_rows('df-ru/jobitems.txt',function(x)
    if x[1]=='N' then
        local g=gender[x[5]] or 1
        local value=x[6]=='1' and x[4] or x[3]
        nouns[x[2]]={value,x[6]=='1' and 4 or g}
        types[x[3]]=g
        if x[4]~=x[3] then types[x[4]]=4 end
    elseif x[1]=='A' then adjs[x[2]]={x[3],x[4],x[5],x[6]}
    elseif x[1]=='P' then tails[x[2]]=x[3] end
end)
unpack_rows('df-ru/agree.txt',function(x)
    if x[1]=='N' then
        local noun=x[4] and x[4]~='' and x[4] or x[2]
        types[noun]=gender[x[3]] or types[noun]
        nouns[x[2]]={noun,types[noun] or 1}
    elseif x[1]=='M' then
        types[x[2]]=gender[x[5]] or types[x[2]]
        if x[6] and x[6]~='' then adjs[x[1]]={x[6],x[7],x[8],x[9]} end
    elseif x[1]=='A' then
        adjs[x[2]]={x[3],x[4],x[5],x[6]}
    end
end)
local function guess(w)
    if types[w] or G.gender[w] then return types[w] or G.gender[w] end
    local h=w:match('^[^ ]+') or w
    if types[h] or G.gender[h] then return types[h] or G.gender[h] end
    local mod=G.modifier[h]
    if mod then return gender[mod[1]] end
    if h:match('[ая]$') then return 2 end
    if h:match('[оеё]$') then return 3 end
    if h:match('[иы]$') then return 4 end
    return 1
end
local function part(s)
    if nouns[s] then return nouns[s][1],nouns[s][2] end
    if terms[s] then return terms[s],guess(terms[s]) end
    if G.item_name then
        local item,g=G.item_name(s)
        if item then return item,g end
    end
    if not s:find('[a-zA-Z]') then return s,guess(s) end
end
local function attribute(s,v,g)
    if not v then return end
    local label=adjs[s] or adjs[terms[s]]
    local a=label and label[g] or nil
    if a and a~='' then
        if a:find(' для ',1,true) or a:find(' на ',1,true) then return v..' '..a end
        return a..' '..v
    end
    if tails[s] then return v..' '..tails[s] end
    if terms[s] then s=terms[s] end
    if not s:find('[a-zA-Z]') and G.item_name then
        local ru=G.item_name(s..' '..v)
        if ru then return ru end
    end
    if not s:find('[a-zA-Z]') and G.cases[s] then return v..' из '..G.inflect(s,2) end
end
local function build(src,step)
    if step>5 then return end
    local found,g=part(src)
    if found then return found,g end
    for i=1,#src do
        if src:sub(i,i)==' ' then
            local prefix,rest=src:sub(1,i-1),src:sub(i+1)
            if adjs[prefix] or tails[prefix] or adjs[terms[prefix]] or terms[prefix] and G.cases[terms[prefix]] then
                local val,gender=build(rest,step+1)
                local text=attribute(prefix,val,gender)
                if text then return text,gender end
            end
        end
    end
    local s=src:match('^(.-) in a bag$')
    if s then
        local x=build(s,step+1)
        if x then return x..' в мешке' end
    end
end
local function thing(src)
    if not src or #src==0 then return src end
    local s=G.trim(src):gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if not s:find('[a-zA-Z]') then return s end
    local amount=s:match('^(%d+) ')
    local lower=G.lower(s:gsub('^(%d+) ',''))
    local val=build(lower,1)
    if not val then
        local stem,job=s:match('^(.+), (.+)$')
        if stem and not stem:find('[a-zA-Z]') and terms[G.lower(job)] then
            val=stem..', '..terms[G.lower(job)]
        end
    end
    if val then
        if amount then return val..' ('..amount..' шт.)' end
        return val
    end
    return s
end
G.thing=thing
local function actor(raw)
    local src=G.trim(raw)
    local first,last=src:match('^(.+), ([^,]+)$')
    if first and last then
        local title=thing(last)
        if not title:find('[a-zA-Z]') then return G.uncap(title)..' '..G.cap(thing(first)) end
        return thing(first)..', '..title
    end
    return thing(src)
end
G.report_actor=actor
local aliases={
    ['гладкий пол']='Шлифовка пола',['гладкая стена']='Шлифовка стены',
    ['платье wound']='Перевязка',['клетка small animal']='Посадить зверька в клетку',
    ['Make bed']='Изготовить кровать',['Make a bed']='Изготовить кровать',['Make ash']='Получить золу',
    ['Make potash']='Получить поташ',['Make soap']='Сварить мыло',['Make leather armor']='Сшить кожаные доспехи',
    ['Make rock crafts']='Сделать поделки из камня',['Make stone crafts']='Сделать поделки из камня',
    ['Prepare meal']='Приготовить еду',['Construct building']='Строительство',['Construct Building']='Строительство',
    ['Store item in stockpile']='Перенести предмет на склад',['Store Item in Stockpile']='Перенести предмет на склад',
    ['Store owned item']='Убрать личную вещь',['Collect sand']='Набрать песок',['Collect clay']='Собрать глину',
    ['Plant seeds']='Посеять семена',['Gather plants']='Собрать растения',['Fell tree']='Срубить дерево',
    ['Remove construction']='Разобрать сооружение',['Store item in barrel']='Убрать предмет в бочку',
}
local verbs={
    {'Make ','Изготовить '},{'Construct ','Построить '},{'Forge ','Выковать '},{'Smelt ','Переплавить '},
    {'Mill ','Размолоть '},{'Process ','Обработать '},{'Milk ','Подоить '},{'Shear ','Остричь '},
    {'Interrogate ','Допросить '},{'Release ','Отпустить '},{'Cage ','Посадить в клетку '},
    {'Slaughter ','Забить '},{'Geld ','Кастрировать '},{'Tame ','Приручить '},{'Chain ','Привязать '},
    {'Cut ','Огранить '},{'Polish ','Отполировать '},{'Mint ','Отчеканить '},{'Train ','Обучить '},
    {'Assemble ','Собрать '},{'Tint ','Подкрасить '},{'Mix ','Смешать '},{'Sew ','Сшить '},
    {'Build ','Построить '},{'Collect ','Собрать '},{'Catch ','Поймать '},{'Prepare ','Приготовить '},
    {'Store ','Убрать '},{'Weave ','Соткать '},{'Gather ','Собрать '},{'Destroy ','Снести '},
    {'Hunt ','Поймать '},{'Extract from ','Получить экстракт из ',2},{'Bait trap with ','Положить в ловушку '},
    {'Encrust ','Инкрустировать '},{'Stud with ','Отделать ',5},{'Decorate with ','Украсить ',5},
    {'Pen/pasture ','Перевести в загон '},{'Pit/pond ','Отправить в яму или пруд '},{'Handle ','Ухаживать за ',5},
}
local function job(src)
    if aliases[src] then return aliases[src] end
    src=src:gsub('^[Кк]летка ','Cage '):gsub('^[Цц]епь ','Chain '):gsub('^[Пп]латье ','Dress ')
    local k=G.cap(G.lower(src))
    if aliases[k] then return aliases[k] end
    if G.d.job[src] or G.d.job[k] then return G.d.job[src] or G.d.job[k] end
    if G.report_order then
        local x=G.report_order(src)
        if x then return x end
    end
    if not src:find('[a-zA-Z]') then return src end
    for _,q in ipairs(verbs) do
        if k:sub(1,#q[1])==q[1] then
            local label=thing(src:sub(#q[1]+1))
            if label and not label:find('[a-zA-Z]') then return q[2]..G.inflect(label,q[3] or 4) end
        end
    end
    if terms[G.lower(src)] then return G.cap(terms[G.lower(src)]) end
end
local function need(src,linked)
    local request=thing(src)
    local g=guess(request:gsub(' %(%d+ шт%.%)$',''))
    local word=({'нужен ','нужна ','нужно ','нужны '})[g] or 'нужно '
    return (linked and 'на связанном складе ' or '')..word..request
end
local function reason(src)
    if src=='Ведро full of extraneous material' or src=='ведро full of extraneous material' then src='Bucket full of extraneous material' end
    local t=G.d.reason[src] or G.d.reason[G.cap(G.lower(src))]
    if t then return G.uncap(t) end
    local thing1=src:match('^[Ii]nterrupted by (.+)$')
    if thing1 then return 'помеха — '..thing(thing1) end
    local arg=src:match('^[Nn]eeds? (.+) in linked stockpile$')
    if arg then return need(arg,true) end
    arg=src:match('^[Nn]eeds? (.+)$')
    if arg then return need(arg) end
    if not src:find('[a-zA-Z]') then return G.uncap(src) end
    local k=terms[G.lower(src)]
    if k then return k end
end
G.report_job=job
G.report_reason=reason
local function cancellation(s)
    if s:sub(1,11)=='You cancel ' then s='You cancels '..s:sub(12) end
    local who,doit,why,ending=s:match('^(.-) cancels (.-): (.+)([.!])$')
    if not who then who,doit,why,ending=s:match('^(.-) отменяет задание «(.-)»: (.+)([.!])$') end
    if who then
        local jobtitle,cause=job(doit) or doit,reason(why) or why
        if who=='You' or who=='Вы' then return 'Вы отменяете задание «'..jobtitle..'». '..G.cap(cause)..ending end
        return G.cap(actor(who))..' отменяет задание «'..jobtitle..'». '..G.cap(cause)..ending
    end
    local task,cause,e=s:match('^(.-) cancelled: (.+)([.!])$')
    if task and (job(task) or reason(cause)) then
        return 'Задание «'..(job(task) or task)..'» отменено. '..G.cap(reason(cause) or cause)..e
    end
    local task,who=s:match('^(.+) has been completed by (.+)%.$')
    if task and job(task) then return G.cap(actor(who))..' завершает задание «'..job(task)..'».' end
end
G.cancellation=cancellation
return {work_label=job,cancel_cause=reason,thing=thing}
end

