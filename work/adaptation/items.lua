-- Item cards sometimes mix a translated material, an untranslated clause
-- and a Russian noun in the nominative. Compose the visible description once.
return function(G)
local mat,noun,adj,creature={},{},{},{}
local genders={m=1,f=2,n=3,p=4}
local read=assert(io.open('df-ru/agree.txt','rb'))
for l in read:lines() do
    local x=G.words(l:gsub('\r$',''),'\t')
    if x[1]=='M' then mat[x[2]]=x end
    if x[1]=='N' then noun[x[2]]={x[4] or x[2],genders[x[3]] or 1} end
    if x[1]=='A' then adj[x[2]]={x[3],x[4],x[5],x[6]} end
    if x[1]=='C' then creature[x[2]]=x[3] end
end
read:close()
local function gen(x)
    return creature[x] or (mat[x] and mat[x][4]) or G.inflect(x,2)
end
local fabrics={['шерстяной']='шерсти',['шерсть']='шерсти',['кожаный']='кожи',['кожа']='кожи',
    ['шёлковый']='шёлка',['шёлк']='шёлка',['костяной']='кости',['кость']='кости',['роговой']='рога',
    ['рог']='рога',['перламутровый']='перламутра',['раковина']='раковины',['бивень']='бивня',
    ['копыто']='копыта',['чешуя']='чешуи',['зуб']='зуба',['копытный']='копыта',['зубной']='зуба',
    ['чешуйчатый']='чешуи',['клыковый']='клыка',['бивневый']='бивня',['клык']='клыка'}
local fibers={['свинохвост']='свинохвоста',['лён']='льна',['рами']='рами',['джут']='джута',
    ['хлопок']='хлопка',['конопля']='конопли',['крапива']='крапивы',['кенаф']='кенафа',
    ['верёвочный тростник']='верёвочного тростника'}
local function parse_material(s,g)
    if not s or s=='' then return '','' end
    if fibers[s] then return '','из волокон '..fibers[s] end
    local ivory=s:match('^(.-) слоновая кость$')
    if ivory then
        local tissue=ivory=='кабан' and 'клыка ' or 'бивня '
        return '','из '..tissue..gen(ivory)
    end
    local c,what=s:match('^(.-) ([^ ]+)$')
    if c and fabrics[what] and (creature[c] or G.cases[c]) then
        return '','из '..fabrics[what]..' '..gen(c)
    end
    if c and (what=='дерево' or what=='wood' or what=='древесина') then
        if what=='дерево' and (mat[s] or G.cases[s]) then return '','из '..gen(s) end
        if c:find('древесина ',1,true)==1 then return '','из '..gen(c) end
        return '','из древесины '..gen(c)
    end
    local m=mat[s]
    if m then
        local ad=m[5+g]
        if ad and #ad>0 then return ad,'' end
        if m[4] and #m[4]>0 then return '','из '..m[4] end
    end
    if adj[s] then return adj[s][g],'' end
    if s:sub(1,10)=='древесина ' then return '','из древесины '..s:sub(11) end
end
local function article(s)
    local prefix,name=''
    if noun[s] then name=noun[s] end
    for i=1,#s do
        if name then break end
        if s:sub(i,i)==' ' and noun[s:sub(i+1)] then
            prefix=s:sub(1,i-1)
            name=noun[s:sub(i+1)]
        end
    end
    if not name then return end
    local g=name[2]
    local side=prefix:match(' ([^ ]+)$') or prefix
    local body=name[1]
    if side=='левый' or side=='правый' then
        body=G.agree(side,g)..' '..body
        prefix=G.trim(prefix:sub(1,#prefix-#side))
    end
    local mod,tail=parse_material(prefix,g)
    if not mod then return end
    if mod~='' then body=mod..' '..body end
    if tail~='' then body=body..' '..tail end
    return body,g
end
local function dye_text(s)
    local mix=s:match('^смесь (.+)') or s:match('^a mixture of (.+)')
    s=mix or s
    s=s:gsub(', and ',', '):gsub(' and ',', ')
    local all,materials={},{}
    local common=true
    for _,v in ipairs(G.words(s,', ')) do
        local ingr=v:match('^краситель из (.+)$')
        if ingr then
            materials[#materials+1]=ingr
            all[#all+1]='краситель из '..ingr
        else
            common=false
            all[#all+1]=v
        end
    end
    if common and #materials>1 then return 'Смешаны красители из '..G.list(materials) end
    if #all>1 then return 'Смешаны '..G.list(all) end
    return 'Использован '..all[1]
end
local wet={
    ['water']='На поверхности капли воды',['вода']='На поверхности капли воды',
    ['dirty water']='На поверхности капли грязной воды',['mud']='На поверхности грязь',
    ['snow']='Предмет припорошен снегом',['ice']='На поверхности наледь',['dust']='Предмет запылился',
    ['salt water']='На поверхности капли солёной воды',['stagnant water']='На поверхности капли стоячей воды',
    ['blood']='На поверхности кровь',['sweat']='На поверхности пот',['vomit']='На поверхности рвотные массы',
    ['tears']='На поверхности следы слёз',['slime']='На поверхности слизь',['magma']='На поверхности магма',
}
local function coated(s)
    if wet[s] then return wet[s] end
    for _,q in ipairs({{'blood','кровь'},{'кровь','кровь'},{'pus','гной'},{'sweat','пот'},{'vomit','рвотные массы'},{'tears','слёзы'},{'ichor','сукровица'},{'spittle','слюна'},{'venom','яд'},{'slime','слизь'},{'goo','слизь'}}) do
        local kind=s:match('^(.-) '..q[1]..'$')
        if kind then return 'На поверхности '..q[2]..' '..gen(kind) end
    end
    if not s:find('[A-Za-z]') then return 'На поверхности — '..s end
end
local function sentence(s,ctx)
    local item=s:match('^This is an? (.+)$') or s:match('^Это (.+)$')
    if item then
        if ctx.music then return 'Это '..ctx.music end
        local ru,g=article(item)
        if ru then
            ctx.first=ru ctx.g=g
            return 'Это '..ru
        end
        if G.describe_supply then
            local supply=G.describe_supply(item)
            if supply then return supply end
        end
    end
    if ctx.music and G.music_phrase then
        local line=G.music_phrase(s)
        if line then return line end
    end
    local m=s:match('^Он сделан из (.+) ткань$') or s:match('^It is made from (.+) cloth$')
    if m then
        local _,t=parse_material(m,3)
        if t and t~='' then
            if ctx.first and ctx.first:find(t,1,true) then return '' end
            return 'Ткань '..t
        end
        if not m:find('[A-Za-z]') then return 'Ткань из '..gen(m) end
    end
    local c,d=s:match('^Нить (.-) with (.+)$')
    if not c then c,d=s:match('^The thread is (.-) with (.+)$') end
    if c then return 'Цвет нити — '..c..'. '..dye_text(d) end
    c,d=s:match('^Этот предмет %- (.-) with (.+)$')
    if not c then c,d=s:match('^The item is (.-) with (.+)$') end
    if c then return 'Цвет — '..c..'. '..dye_text(d) end
    local substance=s:match('^It is покрытый with (.+)$') or s:match('^It is covered with (.+)$')
    if substance then return coated(substance) end
end
local function description(s)
    if G.coin_description and s:find(' валюта ',1,true) then
        local money=G.coin_description(s)
        if money then return money end
    end
    if G.relic_description and (s:find('ремесленникство',1,true) or s:find('Текстовая часть состоит',1,true)
        or s:find('На предмете написано ',1,true) or s:find('На плите начертано',1,true)) then
        local text=G.relic_description(s)
        if text and text~=s then return text end
    end
    local out={}
    local ctx={music=G.music_title and G.music_title(s)}
    local found=false
    for raw,delim in (s..'\1'):gmatch('(.-)([%.%!%?\1]+)') do
        local part=G.clean(raw)
        if part~='' then
            local ru=sentence(part,ctx)
            if ru then found=true end
            if ru~='' then out[#out+1]=(ru or part)..delim:gsub('\1','') end
        end
    end
    if found then return table.concat(out,' ') end
end
local last={}
local function show(p,setbox)
    if not p.open or #p.viewing_itid==0 or p.description_width<10 or #p.description.text==0 then
        last={} return
    end
    local s=p.raw_description
    if not s or #s==0 or s:find('[',1,true) then return end
    local w=p.description_width
    local first=p.description.text[0].value
    if last.s==s and last.w==w and last.first==first and last.box==p.description then return end
    local text=description(s)
    if text and #text>0 then setbox(p.description,text,w-1) end
    last={s=s,w=w,first=p.description.text[0].value,box=p.description}
end
G.item_name=article
G.item_genitive=gen
G.material_name=function(s,body,g)
    local mod,tail=parse_material(s,g)
    if not mod then return body..' из '..G.gen(s) end
    return (mod~='' and mod..' ' or '')..body..(tail~='' and ' '..tail or '')
end
return {item_show=show,item_desc=description,item_name=article}
end

