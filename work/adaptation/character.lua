-- Readable Russian for the character creation text boxes.
return function(G)
local D=G.d
local P=G.pron
local me={'он','она','оно'}
local keyP={'he','she','it'}
local keyObj={'him','her','it'}
local keyPos={'his','her','its'}
local dict={}
local function add_rule(group,g,src,rus)
    local keys={p=keyP[g],pos=keyPos[g],obj=keyObj[g],refl='себя',X='craft'}
    local en=src:gsub('{([A-Za-z]+)}',keys)
    local ru=G.render(rus,g)
    local dst=dict[g][group]
    dst[en]=ru
    if src:find('{obj}',1,true) then dst[(src:gsub('{obj}','себя'):gsub('{([A-Za-z]+)}',keys))]=ru end
    if src:find('{refl}',1,true) then dst[(en:gsub('себя',keyObj[g]..'self'))]=ru end
end
for g=1,3 do
    dict[g]={}
    for _,k in ipairs({'facet','value','dream','conflict','body'}) do
        dict[g][k]={}
        for src,rus in pairs(D[k]) do add_rule(k,g,src,rus) end
    end
end
local vindex={}
for g=1,3 do
    local ix={}
    for en,ru in pairs(dict[g].value) do
        local first=en:match('^([^ \t\r\n]+)')
        if not ix[first] then ix[first]={} end
        table.insert(ix[first],en)
    end
    for _,lst in pairs(ix) do table.sort(lst,function(a,b) return #a>#b end) end
    vindex[g]=ix
end
local function values(line,g)
    local s=line:gsub('^[A-Za-z]+ personally ',''):gsub('^Like others in [a-z]+ culture, [a-z]+ ','')
    if s==line then return end
    local shared=line:match('^Like ')
    local prefix=shared and ('Как и большинство соотечественников, '..me[g]) or ('Лично '..me[g])
    s=s:gsub('[^ ,]+ship',function(w)
        if w=='friendship' or w=='kinship' or w=='worship' or w=='leadership' then return w end
        return 'craftship'
    end)
    local out={}
    while #s>0 do
        local candidates=vindex[g][s:match('^([^ \t\r\n]+)')]
        local found=false
        for _,k in ipairs(candidates or {}) do
            if s:sub(1,#k)==k then
                local tail=s:sub(#k+1)
                if tail=='' or tail:match('^, ') or tail:match('^ and ') then
                    out[#out+1]=dict[g].value[k]
                    s=tail:gsub('^, ',''):gsub('^ ?and ','')
                    found=true
                    break
                end
            end
        end
        if not found then
            local item,tail=s:match('^(.-), (.+)$')
            if not item then item,tail=s:match('^(.-) and (.+)$') end
            item=item or s
            out[#out+1]=dict[g].value[item] or item
            s=tail or ''
        end
    end
    return G.values_prose(prefix,out)
end
local function personality(s,g)
    local vals=values(s,g)
    if vals then return vals end
    local en=s:gsub('^[A-Za-z]+ ','')
    if en==s then return end
    local a=dict[g]
    local dream=en:match('^(.-), and this dream was realized$')
    if dream and a.dream[dream] then
        local goal=a.dream[dream]:gsub('^мечтает ',G.render('{мечтал|мечтала|мечтало} ',g))
        return G.cap(me[g])..' '..goal..G.render(', и {его|её|его} мечта сбылась',g)
    end
    local ru=a.facet[en] or a.dream[en] or a.value[en]
    if not ru then
        for sep,rs in pairs(D.conj or { [', and ']=', и ', [', though ']=', хотя ', [', although ']=', хотя ', [', even though ']=', хотя ' }) do
            -- A facet can contain its own ", and ". Accept a boundary
            -- only when both the facet and its conflict are known.
            local i,j=en:find(sep,1,true)
            while i do
                local f=a.facet[en:sub(1,i-1)]
                local c=a.conflict[en:sub(j+1)]
                if f and c then ru=f..rs..c break end
                i,j=en:find(sep,j+1,true)
            end
            if ru then break end
        end
    end
    if ru then return G.cap(me[g])..' '..ru end
end
local forms={
    ['высокий']='высокого роста', ['невысокий']='невысокого роста', ['маленький']='небольшого роста',
    ['среднего размера']='среднего роста',['тонкий']='худощавого телосложения', ['коренастый']='коренастого телосложения',
    ['крупный']='крупного телосложения', ['крошечный']='совсем крошечного роста',
}
local function physical(s,g)
    local a,b=s:match('^(.-), and [A-Za-z]+ (has .+)$')
    if a and b then
        local left=physical(a,g)
        local right=physical(b,g)
        if left and right then return left..' и '..right:gsub('^У [^ ]+ ','') end
    end
    local k=s:match('^(.-) chin$')
    local chin=k and (D.chin[k] or D.chin[(k:gsub("a jutting","a prominent"))])
    local got=D.has[s] or (chin and (chin..' подбородок'))
    if got then return 'У '..P['p:gen_n'][g]..' '..got end
    local prefix=G.cap(me[g])..' '
    if forms[s] then return prefix..forms[s] end
    local en=s:gsub('^is ','')
    if dict[g].body[en] then return prefix..dict[g].body[en] end
    if not s:find('[A-Za-z]') then
        return prefix..(s:gsub('[^ ]+',function(w) return G.agree(w,g) end))
    end
end
local replacements={
    ['splayed out']='{@B:оттопырен|оттопырена|оттопырено|оттопырены}',
    ['crinkly']='{@B:мелко вьётся|мелко вьётся|мелко вьётся|вьются мелкими кудрями}',
    ['thick lips']='пухлые',
    ['close-set']='близко посажены',
    ['wide-set']='широко посажены',
}
local colour_name={
    ['золотарниковый']='медово-золотистый',['кардинально-красный']='насыщенно-красный',
    ['жжёно-сиенский']='цвета жжёной сиены',['жжёно-умбровый']='цвета жжёной умбры',
    ['красного дерева']='цвета красного дерева',['шартрёз']='жёлто-зелёный',
    ['речной синий']='цвета речной воды',['лесной зелёный']='цвета лесной зелени',
    ['коричный']='цвета корицы',['латунный']='цвета латуни',['сепиевый']='цвета сепии',
    ['гелиотроповый']='цвета гелиотропа',['экрю']='цвета экрю',['умбровый']='цвета умбры',
    ['барвинковый']='цвета барвинка',['индиговый']='цвета индиго',['фуксиевый']='цвета фуксии',
}
local hair={['волосы']=true,['борода']=true,['усы']=true,['бакенбарды']=true,['шерсть']=true}
-- The same adjective can modify a noun or describe it after the verb.
-- Keep other uses of flattened, crinkly, and splayed out unchanged.
local ear_degree={
    ['']={'',''}, slightly={'слегка ','слегка '}, somewhat={'заметно ','заметно '},
    quite={'довольно сильно ','довольно плотно '}, very={'сильно ','плотно '},
    extremely={'очень сильно ','очень плотно '}, incredibly={'невероятно сильно ','невероятно плотно '},
    sharply={'резко ','плотно '}, deeply={'сильно ','плотно '},
    extraordinarily={'необычайно сильно ','необычайно плотно '},
}
local function ears(phrase,pred)
    local degree=phrase:match('^(.-) *splayed out$')
    if degree and ear_degree[degree] then
        return ear_degree[degree][1]..(pred and 'оттопырены' or 'оттопыренные')
    end
    degree=phrase:match('^(.-) *flattened$')
    if degree and ear_degree[degree] then
        return ear_degree[degree][2]..(pred and 'прижаты к голове' or 'прижатые к голове')
    end
end
local brow_position={
    high='высоко посажены',low='низко посажены',
    ['slightly high']='расположены чуть выше обычного',['slightly low']='расположены чуть ниже обычного',
    ['somewhat high']='расположены довольно высоко',['somewhat low']='расположены довольно низко',
    ['very high']='расположены очень высоко',['very low']='расположены очень низко',
    ['extremely high']='посажены чрезвычайно высоко',['extremely low']='посажены чрезвычайно низко',
    ['incredibly high']='посажены необычайно высоко',['incredibly low']='посажены необычайно низко',
}
local eye_position={
    ['slightly close-set']='посажены чуть ближе обычного',
    ['slightly wide-set']='посажены чуть шире обычного',
}
local teeth={
    gapped='Между зубами заметны щели',['widely-spaced']='Зубы редко посажены',
    crowded='Зубы тесно прижаты друг к другу',tangled='Зубы растут внахлёст',
}
local function attr(phrase,b,g,pred)
    if not phrase or phrase=='' then return '' end
    phrase=colour_name[phrase] or phrase
    if b=='губы' then phrase=phrase:gsub('thick$','thick lips') end
    if b=='уши' then
        local label=ears(phrase,pred)
        if label then return label end
    end
    if hair[b] and phrase:find('crinkly$') then
        if pred and phrase=='crinkly' then return g==4 and 'вьются мелкими кудрями' or 'мелко вьётся' end
        local q=G.render(D.app[phrase],g,g)
        if q then return (q:gsub('сморщенн','курчав')) end
    end
    if b=='глаза' and phrase=='коричневый' then return 'карие' end
    if b=='волосы' and phrase=='коричневый' then return 'каштановые' end
    if b=='брови' and phrase=='slightly sparse' then return 'негустые' end
    if pred and b=='брови' and brow_position[phrase] then return brow_position[phrase] end
    if pred and b=='глаза' and phrase=='bulging' then return 'навыкате' end
    if pred and b=='глаза' and phrase:find('set$') then
        if eye_position[phrase] then return eye_position[phrase] end
        local q=G.render(D.app[phrase],g,g)
        if q then return (q:gsub('посаженные$','посажены')) end
    end
    local r=pred and replacements[phrase] or D.app[phrase]
    if not r and not phrase:find('[A-Za-z]') then
        if not phrase:find(' ',1,true) then return G.agree(phrase,g) end
        return phrase
    end
    if r then return G.render(r,g,g) end
    if phrase:match('thick lips$') then return (G.render(D.app[(phrase:gsub('thick lips','thick'))],g,g) or phrase):gsub('толстые','пухлые') end
    return phrase
end
local function findpart(lead)
    if D.bp[lead] or G.gender[lead] then return '',lead end
    for i=1,#lead do
        if lead:sub(i,i)==' ' then
            local k=lead:sub(i+1)
            if D.bp[k] or G.gender[k] then return lead:sub(1,i-1),k end
        end
    end
    return '',lead
end
local function qualify(pre,b,g)
    local a,post={},{}
    local positions=b=='глаза' and eye_position or b=='брови' and brow_position
    local position
    local text=pre
    while #text>0 do
        local chosen,after
        for i=#text,1,-1 do
            if i==#text or text:sub(i+1,i+1)==' ' then
                local p=text:sub(1,i)
                -- A translated shade such as "цвета морской волны" is
                -- one phrase. Its genitive never agrees with the eyes.
                if D.app[p] or D.app_post[p] or G.adj[p] or colour_name[p] or p:match('^цвета [^A-Za-z]+$') then
                    chosen=p after=text:sub(i+2) break
                end
            end
        end
        if not chosen then
            chosen,after=text:match('^([^ \t\r\n]+)[ \t\r\n]*(.*)$')
        end
        if positions and positions[chosen] then position=positions[chosen]
        elseif chosen and (colour_name[chosen] or chosen):find('^цвета ') then post[#post+1]=colour_name[chosen] or chosen
        elseif D.app_post[chosen] then post[#post+1]=D.app_post[chosen]
        elseif chosen=='medium-length' then post[#post+1]='средней длины'
        elseif chosen then a[#a+1]=attr(chosen,b,g,false) end
        text=after or ''
    end
    a[#a+1]=D.bp[b] or b
    for _,v in ipairs(post) do a[#a+1]=v end
    return table.concat(a,' '),#post==0 and a,position
end
local degrees={['довольно']=true,['весьма']=true,['очень']=true,['чрезвычайно']=true,
    ['невероятно']=true,['необычайно']=true,['слегка']=true}
-- Keep the source's qualifiers but avoid repeating the same adverb on
-- both sides of the noun. Postnominal details (e.g. ear lobes) stay put.
local function describe_parts(parts,b,g,bg,after,desc)
    if not parts then return end
    if #parts==2 then
        local lead=parts[1]:match('^([^ ]+) ')
        if degrees[lead] and desc:sub(1,#lead+1)==lead..' ' then
            return G.cap(parts[2])..' '..parts[1]..' и '..desc:sub(#lead+2)
        end
    elseif #parts==3 then
        local first,second,third
        if hair[b] and (after:match('long$') or after:match('short$')) then
            first,second,third=desc,parts[2],parts[1]
        elseif b=='уши' then
            for _,label in ipairs({parts[1],parts[2],attr(after,b,bg,false)}) do
                if label:find('короткие$') or label:find('высокие$') then first=label
                elseif label:find('узкие$') or label:find('широкие$') then second=label
                elseif label:find('оттопыренные$') or label:find('прижатые к голове$') then third=label end
            end
        end
        if first and second and third then
            return 'У '..P['p:gen_n'][g]..' '..first..', '..second..' и '..third..' '..parts[3]
        end
    end
end
local function appearance(s,g)
    if s:match('^She ') or s:match('^He ') or s:match('^It ') then
        return physical(s:gsub('^[A-Za-z]+ ',''),g)
    end
    if not (s:match('^His ') or s:match('^Her ') or s:match('^Its ')) then return end
    local rest=s:gsub('^[A-Za-z]+ ','')
    local before,verb,after=rest:match('^(.-) ([A-Za-z]+) ([^ ]+.*)$')
    for _,sep in ipairs({' is ',' are ',' have ',' has '}) do
        local i,j=rest:find(sep,1,true)
        if i then before=rest:sub(1,i-1) verb=G.trim(sep) after=rest:sub(j+1) break end
    end
    if not after then return end
    local pre,b=findpart(before)
    local bg=G.gender[b] or (verb=='are' and 4 or 1)
    if b=='зубы' and pre=='' and teeth[after] then return teeth[after] end
    local head,parts,position=qualify(pre,b,bg)
    local z=D.app_have[verb..' '..after]
    if position then
        if z then return G.cap(head)..' '..z..' '..position end
        return G.cap(attr(after,b,bg,false))..' '..head..' '..position
    end
    if z then return 'У '..P['p:gen_n'][g]..' '..head..' '..z end
    local desc=attr(after,b,bg,true)
    if desc:find('thin irises',1,true) then desc='с узкой радужкой' end
    return describe_parts(parts,b,g,bg,after,desc) or G.cap(head)..' '..desc
end
local function sentences(text,g,fn)
    local parts={}
    local a=text:gsub('\r',''):gsub('\n',' ')
    for raw,delim in (a..'~'):gmatch('(.-)([%.%!%?~]+)') do
        local s=G.clean(raw)
        if s~='' then
            local res=G.person_intro(s,g) or fn(s,g) or s
            if res:find('[A-Za-z]') and G.onmiss then G.onmiss(s,res) end
            parts[#parts+1]=res..delim:gsub('~','')
        end
    end
    return table.concat(parts,' ')
end
local function describe(text,sex)
    local g=G.detect(text,sex)
    local a=G.looks_prose(sentences(text,g,appearance))
    return (a:gsub('%. Невысокое крепкое существо','.\n\nНевысокое крепкое существо'))
end
local function traits(text,sex)
    local g=G.detect(text,sex)
    local a=sentences(text,g,personality)
    if a:find('Лично ',1,true) or a:find('Как и большинство ',1,true) then return a end
    return G.traits_prose(a)
end
G.sheet_traits=traits
return {appearance_text=describe,personality_text=traits,civ_values_text=traits,personal_values_text=traits}
end

