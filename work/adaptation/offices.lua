-- Titles are scoped to a historical entity. Two promotions for the same
-- character in the same DF month can refer to different positions.
return function(G)
local O={}
G.offices=O

-- Both the native wording and a retelling can call a hereditary title a
-- position. Only a known title followed by an organisation qualifies.
local noble={}
for _,title in ipairs({'король','королева','барон','баронесса','граф','графиня','герцог','герцогиня',
                       'принц','принцесса','князь','княгиня','император','императрица'}) do noble[title]=true end
function O.accession(word)
    return 'получает '..(noble[word] and 'титул' or 'должность')..' «'..word..'»'
end

local modifiers={
    ['верховный']='верховным',['главный']='главным',['королевский']='королевским',
    ['старший']='старшим',['торговый']='торговым',['полевой']='полевым',
}
-- The rest of the title is already governed by its head, as in
-- "хранителем печати" or "уполномоченным по делам строительства".
local heads={
    ['аббат']='аббатом',['аббатиса']='аббатисой',['атаманша']='атаманшей',['барон']='бароном',['баронесса']='баронессой',
    ['босс']='главарём',['виночерпий']='виночерпием',['военачальник']='военачальником',
    ['вожак']='вожаком',['вождь']='вождём',['врач']='врачом',['генерал']='генералом',
    ['глава']='главой',['главарь']='главарём',['граф']='графом',['графиня']='графиней',
    ['герцог']='герцогом',['герцогиня']='герцогиней',['император']='императором',['императрица']='императрицей',
    ['князь']='князем',['княгиня']='княгиней',['принц']='принцем',
    ['дворецкий']='дворецким',['декан']='деканом',['дипломат']='дипломатом',['друид']='друидом',
    ['делопроизводитель']='делопроизводителем',['мэр']='мэром',['молотобоец']='молотобойцем',
    ['законодатель']='законодателем',['зодчий']='зодчим',['казначей']='казначеем',
    ['камергер']='камергером',['канцлер']='канцлером',['капитан']='капитаном',['клерк']='клерком',
    ['командир']='командиром',['констебль']='констеблем',['королева']='королевой',['король']='королём',
    ['леди']='леди',['лекарь']='лекарем',['лидер']='лидером',['лорд']='лордом',['маршал']='маршалом',
    ['молотодварф']='молотодварфом',['начальник']='начальником',['обер-камергер']='обер-камергером',
    ['палач']='палачом',['повар']='поваром',['повелитель']='повелителем',['послушник']='послушником',
    ['посредник']='посредником',['предводитель']='предводителем',['предводительница']='предводительницей',
    ['принцесса']='принцессой',['распорядитель']='распорядителем',['связной']='связным',
    ['смотритель']='смотрителем',['советник']='советником',['старейшина']='старейшиной',
    ['староста']='старостой',['судья']='судьёй',['счетовод']='счетоводом',['счётовод']='счётоводом',
    ['уполномоченный']='уполномоченным',['управляющий']='управляющим',['управленец']='управленцем',['хозяин']='хозяином',
    ['хранитель']='хранителем',['чемпион']='чемпионом',['чиновник']='чиновником',
    ['шериф']='шерифом',['эконом']='экономом',['юстициар']='юстициаром',['владыка']='владыкой',
}
local function instrumental(word,code,female)
    if word=='хозяин' and code=='CUSTOM_BANDIT_LEADER' then return 'главарём',2 end
    if word=='хозяин' and (code=='CUSTOM_LAW_MAKER' or code=='CUSTOM_COMPANY_LEADER') then return 'главой',2 end
    if word=='послушник' and female==true then return 'послушницей',4 end
    if word=='аббат' and female==true then return heads['аббатиса'],2 end
    local prefix=''
    local head,tail=word:match('^([^ ]+)(.*)$')
    if modifiers[head] then
        prefix=modifiers[head]..' '
        head,tail=tail:match('^ ([^ ]+)(.*)$')
    end
    local form=heads[head]
    if not form then return end
    local in_group=tail~='' or head=='послушник'
    return prefix..form..tail,in_group and 4 or 2
end

local function position(world,find,e)
    if not e.position_id or e.position_id<0 then return end
    local entity=find(world.entities.all,e.civ)
    local list=entity and entity.positions and entity.positions.own
    if not list then return end
    -- Position IDs are sparse. In particular id 0 need not be slot 0.
    local pos
    for i=0,#list-1 do
        if list[i].id==e.position_id then
            if pos then return end
            pos=list[i]
        end
    end
    if not pos then return end
    local hf=find(world.history.figures,e.histfig)
    if not hf then return end
    local raw=hf.sex==0 and pos.name_female[0] or hf.sex==1 and pos.name_male[0] or ''
    if raw=='' then raw=pos.name[0] end
    if not raw or raw=='' then return end
    local word=raw=='master' and 'глава' or G.legend_office(raw)
    if not word or word=='' or word:find('[a-zA-Z«»]') then return end
    return word,pos.code
end

function O.record(e,add,removed,find)
    local word,code=position(df.global.world,find,e)
    if not word then return end
    local kind=removed and 'resigned' or 'promoted'
    local by
    if not removed and e.appointer_hfid and e.appointer_hfid>=0 then
        if e.promise_to_hfid~=e.histfig or e.appointer_hfid==e.histfig then return end
        kind,by='promise',e.appointer_hfid
    end
    local event=add(e,kind,e.histfig,e.civ,nil,nil,nil,nil,word)
    if event then event.office,event.appointer,event.role=code,by,word end
end

function O.promise_shape(p)
    -- Sometimes the closing quote and the stop are outside the link.
    -- legends.lua moves both onto the caption, leaving an empty text run.
    return p[4].kind==0 and p[6] and p[6].kind==6 and
        (#p==6 or (#p==7 and p[7].link<0 and p[7].raw=='».' and p[7].new==''
          and p[6].new:sub(-2)=='».'))
end
function O.match(p,page)
    if p[1].link>=0 or p[3].link>=0 then return end
    local holder,entity=p[2].id,p[4].id
    local verb=p[3].new
    local word,kind
    if #p==4 and p[4].kind==6 then
        -- A long history keeps the quoted name in the nominative after
        -- "в сообществе". The shorter version inflects the name directly.
        verb=verb:gsub(' в сообществе$',' в')
        word=verb:match('^получает должность «([^«»]+)» в$') or verb:match('^получает титул «([^«»]+)» в$')
        if verb=='становится главой' or verb=='возглавляет сообщество' then word='глава' end
        if word then kind='promoted'
        else
            kind='resigned'
            word=verb:match('^оставляет пост «([^«»]+)» в$') or verb:match('^оставляет должность «([^«»]+)» в$')
        end
    elseif verb=='исполняя обещание, назначает' and O.promise_shape(p) and p[5].link<0 then
        holder,entity=p[4].id,p[6].id
        kind,word='promise',p[5].new:match('^на должность «([^«»]+)» в сообществе$')
    end
    if not word or not holder or not entity or holder<0 or entity<0 then return end
    if page.id==holder or page.entity==entity then return kind,entity,word,holder end
end

function O.compose(e,p,w,find,figure,report)
    local figures=w.history.figures
    local shown=e.appointer and p[4].new or p[2].new
    local who,female=figure(figures,e.actor,e.appointer and 4 or 1,shown)
    if not who then return end
    local form,index=instrumental(e.role,e.office,female)
    local verb=e.kind=='resigned' and 'ceased to be' or 'became'
    if e.kind=='promoted' and (e.office=='PRIEST' or e.office=='HIGH_PRIEST') then
        form,index,verb='«'..e.role..'»',4,'received the title of'
    end
    if not form then return end
    local group,name=G.communities.caption(w,find,e.target,index)
    if not name then return end
    local role=form..(index==4 and ' в ' or ' ')..group
    if e.appointer then
        local giver,woman=figure(figures,e.appointer,1,p[2].new)
        if not giver or woman=='neuter' then return end
        local action=report(woman,woman and 'fulfilled her promise and appointed' or 'fulfilled his promise and appointed')
        if action then
            local out={e.date,giver,action,who,role,name..'.'}
            if #p==7 then out[7]='' end
            return out
        end
    else
        local action=report(female,verb)
        if action then return {e.date,who,action..' '..role,name..'.'} end
    end
end
end
