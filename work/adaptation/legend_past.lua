-- Historical events only. Names, titles and link spans are read-only.
-- Do not conjugate arbitrary text inside quotations or subordinate clauses.
return function(G)
local verbs,plural=G.terms.past,G.terms.past_plural
local seasons={}
for _,name in pairs(G.d.when) do seasons[name]=true end
for _,phase in ipairs({'начале','середине','конце'}) do
    for _,season in ipairs({'весны','лета','осени','зимы'}) do
        seasons['В '..phase..' '..season]=true
    end
end
local function date(s)
    local stamp,tail=s:match('^(В %d+ году)(.*)$')
    if not stamp then stamp,tail=s:match('^(В %d+%-м году)(.*)$') end
    if not stamp then stamp,tail=s:match('^(В незапамятные времена)(.*)$') end
    if not stamp then
        local season
        stamp,season,tail=s:match('^((.-) %d+ года)(.*)$')
        if not stamp then stamp,season,tail=s:match('^((.-) %d+%-го года)(.*)$') end
        if not seasons[season] then return end
    end
    if tail=='' or tail:sub(1,1)==' ' then return stamp,tail end
end

local modifiers={
    'издалека ','крупно ','вновь ','впервые в истории ','независимо от других ',
    'по найму ','зверски ','полностью ','из гордости не ','из тщеславия не ','ещё детьми ','вынужденно ',
    'в обычном порядке ','при широкой народной поддержке ','силой убеждения ',
    'угрозами ','неверно ','из уважения к закону ','из страха ','не ',
    'в диких землях ','на допросе ничего не ','случайно ',
    'в конце концов ','после представления ','после научной лекции ','на допросе ',
    'под впечатлением от чужого могущества ','из зависти не ',
    'из-за непомерного честолюбия не ','по прихоти ','в ужасе ',
}
local function head(s)
    local lead,rest=s:match('^(под личиной «[^«»]+», )(.+)$')
    if lead then return lead,rest end
    for _,prefix in ipairs(modifiers) do
        if s:sub(1,#prefix)==prefix then return prefix,s:sub(#prefix+1) end
    end
    return '',s
end
local function past(s,form)
    if not form then return end
    local lead,rest=head(G.trim(s))
    local verb,tail=rest:match('^([^ %.,!?:]+)(.*)$')
    if form==4 and plural[verb] then
        if verb=='становятся' and tail:match('^ друзьями ') then
            tail=tail:gsub('%. Представление проходит в ','. Представление прошло в ')
                :gsub('%. Лекция проходит в ','. Лекция прошла в ')
        end
        return lead..plural[verb]..tail
    end
    local forms=verbs[verb]
    if not forms then return end
    -- In compound predicates the second verb has the same subject. Limit
    -- replacements to these clauses, never a phrase embedded in a title.
    if verb=='выдаёт' and tail:match('^ себя за .+%) и втирается в доверие к$') then
        tail=tail:gsub(' и втирается в доверие к$',' и '..verbs['втирается'][form]..' в доверие к')
    elseif verb=='оценивает' then
        tail=tail:gsub('^( обстановку и )([^ ]+)',function(join,v)
            if verbs[v] then return join..verbs[v][form] end
        end)
    elseif verb=='проигрывается' then
        tail=tail:gsub('^ и влезает в долги',' и '..verbs['влезает'][form]..' в долги')
    elseif verb=='удаляется' then
        tail=tail:gsub('^ от общества и живёт ',' от общества и '..verbs['живёт'][form]..' ')
    elseif verb=='оставляет' or verb=='перестаёт' then
        tail=tail:gsub('^( [^«».]+ и )становится ','%1'..verbs['становится'][form]..' ')
    elseif verb=='пренебрегает' then
        tail=tail:gsub('^ законом и охотно соглашается',' законом и охотно '..verbs['соглашается'][form])
    elseif verb=='уважает' then
        tail=tail:gsub('^ закон и отказывается',' закон и '..verbs['отказывается'][form])
    elseif verb=='желает' then
        tail=tail:gsub('^( мириться со смертью и )соглашается','%1'..verbs['соглашается'][form])
    elseif verb=='начинает' then
        tail=tail:gsub('^( прятаться от окружающих и )предаётся ','%1'..verbs['предаётся'][form]..' ')
    elseif verb=='воздвигает' then
        tail=tail:gsub('^( из преисподней [^«».]+, )нарекает его$','%1'..verbs['нарекает'][form]..' его')
    elseif verb=='отказывается' then
        tail=tail:gsub('^ давать показания и выходит на свободу%.$',' давать показания и '..verbs['выходит'][form]..' на свободу.')
    elseif verb=='поддаётся' or verb=='чувствует' or verb=='смиряется' then
        tail=tail:gsub('^( [^«».]+ и )отвечает отказом','%1'..verbs['отвечает'][form]..' отказом')
        tail=tail:gsub('^( [^«».]+ и )отказывается','%1'..verbs['отказывается'][form])
    end
    return lead..forms[form]..tail
end

-- After a transformation the heading can show the new species without
-- a sex marker. Only accept the owner's own, complete birth paragraph.
local function birth_form(p,name,alias)
    if not p or #p~=5 or p[1].link>=0 or p[2].link<0 or p[3].link>=0
       or G.trim(p[3].new)~='и' or p[4].link<0 or p[5].link>=0 then return end
    local child,whose=G.trim(p[1].new):match('^(.-) — .+%. Год рождения — %d+%. (.+) родители —$')
    if not child or child~=name and child~=alias then return end
    if whose=='Её' and p[5].new:find('^ *Она их [^ .]+ дочь%.') then return 2 end
    if whose=='Его' and p[5].new:find('^ *Он их [^ .]+ сын%.') then return 1 end
end
local function header_form(s,first,name,alias)
    if s:match('^%(м%.%)') or s:match(' бог$') or s:match('^бог в облике ') then return 1 end
    if s:match('^%(ж%.%)') or s:match(' богиня$') or s:match('^богиня в облике ') then return 2 end
    local born=birth_form(first,name,alias)
    if born then return born end
    if s=='гидра-зомби' then return 2 end
    if s:match('ое чудовище$') or s:match('ое чудище$') or s:match('ое исчадие$') then return 3 end
    if s:match(' титан$') or s:match('^титан ') or s:match(' дьявол$') or s=='бронзовый колосс'
       or s:match('^дьявол цвета ') or s=='человек-слизень'
       or s=='забытый зверь' or s=='рух-зомби' or s=='человек-червь' then return 1 end
end
local function speaker(header,journal,first)
    local name,alias,description=(header or ''):match('^([^,]+), "([^"]+)", (.+)$')
    local marked=description and header_form(description,first,name,alias)
    local seen={}
    return function(p)
        if not p or p.link<0 then return end
        if p.kind==6 then return G.group_form(p.new) end
        if p.kind~=0 or not p.id or p.id<0 then return end
        local label=G.trim(p.new):gsub('[.,]$','')
        -- When an explicit neuter species heads the link, its noun
        -- controls the predicate even if the creature has a known sex.
        if label:find('^око ночи [А-ЯЁ]') or label:find('^[^ ]+ое чудище ') or label:find('^[^ ]+ое исчадие ')
           or label:find('^[^ ]+ое чудовище ') then return 3 end
        local form=seen[p.id]
        if form==nil then
            form=G.chronicle.actor_form(p.id) or false
            seen[p.id]=form
        end
        if form then return form end
        -- Offline pages retain the native sex marker and the two exact
        -- names. Never assign this marker to another participant.
        if marked and (not journal or journal.id==p.id) and (name==label or alias==label) then
            return marked
        end
        if label:find('^гидра%-зомби [А-ЯЁ]') then return 2 end
        if label:find('^забытый зверь ') or label:find('^бронзовый колосс ') or label:find('^титан ') or label:find('^[^ ]+ титан ')
           or label:find('^[^ ]+ дьявол [А-ЯЁ]') or label:find('^дьявол цвета ') or label:find('^[^ ]+ демон [А-ЯЁ]')
           or label:find('^[^ ]+%-зомби$') then return 1 end
    end
end

-- Some relatives have an indexed reference but no biography of their own.
-- Only these one-way relationships establish the role of that reference.
-- Keep the original link type and require a figure in the current world.
local function relationship_form(p,lead)
    local a,target=p[2],p[4]
    if not a.id or a.id<0 or not target or target.link<0 or target.kind~=0
       or not target.id or target.id<0 or target.id==a.id then return end
    if #p==4 and (lead=='влюбляется в' or lead=='влюбляется во')
       or #p==5 and p[5].link<0 and lead=='испытывает глубокую ненависть к'
          and p[5].new:find('^из%-за ') then
        return G.chronicle.actor_form(a.id)
    end
end

local function together(p)
    local join=G.trim(p[3].new)
    return p[4] and p[4].link>=0 and (p[4].kind==0 or p[4].kind==-1)
       and (p[2].kind==0 or p[2].kind==-1) and (join=='и' or join:match('^под личиной «.+», и$'))
end
-- The linked figure is the victim, not the subject of the verb.
local impersonal={
    ['похищают']=true,['хоронят']=true,['погребают']=true,['обезглавливают']=true,
    ['сжигают']=true,['распинают']=true,['разрубают']=true,
}
local function meeting(s,gender)
    local action=past(s,gender)
    return (action or s):gsub('%. План срабатывает%.$','. План сработал.'),action~=nil
end
-- DF can list three or more subjects with only the final «и» in a
-- separate word slot. Avoid treating a named destination as a traveller.
local function travelling_party(p)
    local n=#p
    if n<7 or p[n].kind~=1 or p[n-1].link>=0 or p[n-2].kind~=0
        or p[n-3].link>=0 or G.trim(p[n-3].new)~='и' then return end
    for i=2,n-4 do if p[i].kind~=0 then return end end
    local action=G.trim(p[n-1].new)
    if action=='совершает путешествие в' or action=='возвращается в' then return past(action,4) end
end
local function responses(s)
    return s:match('^неверно оценивает ') or s:match('^прибегает к ') or s:match('^пускает в ход ')
        or s:match('^пренебрегает законом ') or s:find('отвечает отказом',1,true)
        or s:match('^соглашается') or s:match('^предлагает ') or s:match('^подвергается изгнанию')
        or s:match('^доверяет') or s:match('^подчиняется') or s:match('^не поддаётся ')
        or s:match('^из страха подчиняется') or s:match('^поддаётся ') or s:match('^взывает к ')
        or s:match('^не боится') or s:match('^не чувствует ') or s:match('^не доверяет')
        or s:match('^на допросе ничего не выдаёт') or s:match('^смиряется с мыслью ')
        or s:match('^ведёт допрос') or s:match('^отказывается давать показания')
        or s:match('^подхватывает ') or s:match('^постигает тайны ') or s:match('^отказывается%.')
        or s=='встречается с' or s:match('^на допросе называет ') or s:match('^получает звание «')
        or s=='не уважает' or s:match('^уважает закон и отказывается') or s:match('^ненавидит') or s:match('^действует под влиянием чувств')
        or s:match('^из[^«».]+ не желает мириться со смертью и соглашается') or s:match('^под впечатлением от чужого могущества даёт согласие')
        or s=='относится с уважением к' or s=='не испытывает страха. Речь идёт о персонаже'
        or s:match('^приводит$') or s=='ревнует.'
end
local results={
    ['Она терпит поражение, но уходит невредимой.']='Она потерпела поражение, но ушла невредимой.',
    ['Он терпит поражение, но уходит невредимым.']='Он потерпел поражение, но ушёл невредимым.',
    ['Побеждённый, однако, уходит невредимым.']='Побеждённый, однако, ушёл невредимым.',
    ['Противник терпит поражение, но уходит невредимым.']='Противник потерпел поражение, но ушёл невредимым.',
    ['Это происходит в поселении']='Это произошло в поселении',
    ['Это происходит в краю']='Это произошло в краю',
    ['Проповедь звучит в поселении']='Проповедь прозвучала в поселении',
    ['Новое правительство получает имя']='Новое правительство получило имя',
    ['Нападавшие нанимают']='Нападавшие наняли',
    ['Защитники нанимают']='Защитники наняли',
    ['вселяется неведомая сила.']='вселилась неведомая сила.',
    ['Для него используют']='Для него использовали',
    ['Через укус передаётся проклятие']='Через укус передалось проклятие',
    ['На создание сочинения автора вдохновляет сон.']='На создание сочинения автора вдохновил сон.',
    ['На создание сочинения автора вдохновляет кошмар.']='На создание сочинения автора вдохновил кошмар.',
    ['нисходит таинственное вдохновение.']='снизошло таинственное вдохновение.',
    ['Так чтят память о персонаже']='Так почтили память о персонаже',
    ['охватывает зловещее вдохновение.']='охватило зловещее вдохновение.',
    ['приходится поспешно бежать.']='пришлось поспешно бежать.',
    ['Союзники пытаются помешать заговору.']='Союзники попытались помешать заговору.',
    ['оказывают давление и добиваются своего.']='оказали давление и добились своего.',
    ['На это автора вдохновляет кошмар.']='На это автора вдохновил кошмар.',
    ['На это автора вдохновляет сон.']='На это автора вдохновил сон.',
    ['Это происходит во время разрушения поселения.']='Это произошло во время разрушения поселения.',
    ['Большую часть имущества конфискуют.']='Большую часть имущества конфисковали.',
}
local lead_ins={
    ['из']=true,['из сообщества']=true,['в']=true,['на']=true,['в поселении']=true,
    ['по найму в составе отряда']=true,['при посредничестве']=true,['через посредника по имени']=true,
    ['по указанию']=true,['после смерти']=true,
    ['в знак власти в сообществе']=true,['в краю']=true,
}
local function verdict(s)
    return (s:gsub('^выносит приговор за ','вынес приговор за ')
        :gsub('^([^«».]-за [^«».]+ и )отправляет ','%1отправил ')
        :gsub('^([^«».]-за [^«».]+ и )назначает ','%1назначил ')
        :gsub('^([^«».]-за [^«».]+ и )приговаривает ','%1приговорил '))
end
local function connected(s)
    return s=='и влезает в долги.' or s:match('^и обличает ') or s:match('^и призывает ')
        or s:match('^и граб') or s:match('^и разруша') or s:match('^и захватыва')
        or s=='и ставят' or s=='и ставит' or s:match('^и забирает в качестве трофея')
        or s:match('^и открывает врата между мирами')
end
local dated_headings={
    [' происходит событие']=' произошло событие',
    [' начинается война']=' началась война',
    [' завершается война']=' завершилась война',
}
function G.legend_narrator(header,journal)
    if not next(verbs) then return end
    local form
    return function(p)
        if not form then form=speaker(header,journal,p) end
        if not p[2] or p[1].link>=0 or p[2].link<0 then return end
        local stamp,extra=date(G.trim(p[1].new))
        if not stamp then return end
        local changes={}
        local function set(i,s)
            if not s or p[i].link>=0 then return end
            local raw=p[i].new
            if G.trim(s)~=G.trim(raw) then
                changes[i]=raw:match('^ *')..G.trim(s)..raw:match(' *$')
            end
        end
        local a,b=p[2],p[3]
        if a.kind==11 and dated_headings[extra] then
            set(1,stamp..dated_headings[extra])
            return changes
        elseif a.kind==6 and extra==' возникает сообщество' then
            set(1,stamp..' возникло сообщество')
            return changes
        end
        if not b then return end
        local lead=G.trim(b.new)
        local who=a.kind==0 or a.kind==6
        if extra==' в' and a.kind==1 and lead:match('^на празднике «.+» сообщество$')
            and p[5] and p[4].kind==6 and p[5].link<0
            and (p[5].new:find('^устраивает шествие%.') or p[5].new:find('^проводит обряд%.')) then
            local text=past(p[5].new,3)
            if text then
                set(5,(text:gsub('%. Путь шествия пролегает от ','. Путь шествия пролегал от ')
                    :gsub('участники шествия возвращаются к месту сбора','участники шествия вернулись к месту сбора')))
            end
        elseif extra==' сообщество' and a.kind==6 and (lead=='побеждает сообщество' or lead=='побеждает группу') then
            set(3,past(lead,3))
            for i=5,#p,2 do
                local clause=G.trim(p[i].new)
                if clause=='и назначает' then set(i,'и назначило')
                elseif clause=='Новое правительство получает название' then set(i,'Новое правительство получило название')
                elseif clause=='и меняет власть. По решению победителей' then set(i,'и сменило власть. По решению победителей')
                elseif clause=='возглавляет поселение' then set(i,past(clause,form(p[i-1]))) end
            end
        elseif extra==' сообщество' and a.kind==6 and lead=='перебирается в' then
            set(3,'перебралось в')
        elseif extra==' сообщество' and a.kind==6 and lead=='клянётся поддержать' then
            set(3,'поклялось поддержать')
        elseif extra==' группа' and a.kind==6 and lead=='становится главной преступной организацией в' then
            set(3,past(lead,2))
        elseif extra==' сообщество' and a.kind==6 and lead=='объявляет поселение' and p[4] and p[4].kind==1 then
            set(3,past(lead,3))
        elseif extra==' община' and a.kind==6 and lead=='из сообщества' and p[5] and p[4].kind==6
            and p[5].new=='восстанавливает здание' then
            set(5,past(p[5].new,2))
        elseif a.kind==0 and (extra:match('^ появляется сочинение «.+»%. Автор —$')
            or extra:match('^ появляется произведение «.+»%. Автор —$')) then
            set(1,stamp..extra:gsub('^ появляется ',' появилось '))
        elseif a.kind==4 and p[4] and p[4].kind==6 and extra:find(' представителей народа «',1,true)
            and (lead=='присоединяются к' or lead=='присоединяются к сообществу') then
            set(3,past(lead,4))
        elseif a.kind==6 and (extra==' члены организации' or extra==' члены сообщества')
            and lead:match('^общими усилиями учреждают должность «.+»%.$') then
            set(3,(lead:gsub('^общими усилиями учреждают ','общими усилиями учредили ')))
        elseif a.kind==6 and extra=='' and lead=='и' and p[6] and p[4].kind==6 and p[6].kind==6
            and p[5].new=='клянутся поддержать' then
            set(5,past(p[5].new,4))
        elseif a.kind==0 and (extra=='' or extra==' тело покойного —') and p[4] and p[4].kind==1
            and impersonal[lead:match('^([^ ]+) ')] then
            set(3,past(lead,4))
        elseif (extra=='' or extra==' после неудачной попытки создать артефакт'
            or extra==' за боевой опыт и ратное мастерство' or extra==' после опознания и ареста'
            or extra:match('^ за умение владеть ') and lead:match('^получает звание «'))
           and who and b.link<0 then
            local actor=a
            if lead=='возвращает из мира мёртвых' or b.wound_verb and lead:find('^'..b.wound_verb..' ') then actor=p[4] end
            local gender=form(actor)
            if a.kind==6 and not gender and extra=='' and lead=='возводит' and p[4] and p[4].kind==1 then
                set(1,stamp..' сообщество')
                gender=3
            end
            if b.wound_verb and b.new:find('^получает травму%. ') then
                local wound=past(b.wound_verb,form(p[4]))
                local text=past(b.new,gender) or b.new
                if wound then
                    text=text:gsub(' '..b.wound_verb..'$',' '..wound)
                    text=text:gsub('%. '..G.cap(b.wound_verb)..' ','. '..G.cap(wound)..' ')
                end
                set(3,text)
            elseif b.new:match('^и другие ') then
                local action=past(b.new:sub(#'и другие '+1),4)
                if action then set(3,'и другие '..action) end
            elseif lead=='хоронят в' or lead:match('^хоронят в ') or lead:match('^осуждают за ') then
                set(3,past(b.new,4))
            elseif lead=='после того как умирает' and p[5] and p[4].kind==0 and p[5].new:match('^наследует ') then
                local death=past('умирает',form(p[4]))
                if death then set(3,'после того как '..death) end
                set(5,past(p[5].new,gender))
            elseif lead:match('^не в силах принять мысль о загробной жизни') and gender then
                set(3,({'был','была','было','были'})[gender]..' '..lead)
            else
                set(3,past(lead,gender))
            end
            if a.kind==6 and lead=='из' and p[4] and p[4].kind==6 and p[5] and p[5].new=='проламывает' then
                set(5,past(p[5].new,gender))
            elseif p[5] and p[5].link<0 and
               (lead_ins[lead] or lead=='из сообщества' and p[4].kind==6 and p[5].new:find(', торгуя на пути из ',1,true)
                or lead:match('^на посту «.+» в$')
                or lead:match('^на посту .+ в сообществе$')
                or b.new:match('^после молитвы ') or b.new:match('^после сна о')) then
                set(5,past(p[5].new,gender))
            elseif p[5] and lead=='признаётся в содеянном. Суд в' and p[4].kind==6 then
                set(5,verdict(p[5].new))
            end
            for i=5,#p do
                local s=G.trim(p[i].new)
                if p[i].link<0 and connected(s) then
                    local action=past(s:sub(3),gender)
                    if action then set(i,'и '..action) end
                elseif gender and s:match('^во время события «.+» и уносит в$') then
                    set(i,(s:gsub('уносит в$',verbs['уносит'][gender]..' в')))
                elseif gender and s:match('^из неизвестной цивилизации и разрушает') then
                    set(i,(s:gsub('разрушает',verbs['разрушает'][gender])))
                end
            end
        elseif extra=='' and a.kind==-1 and b.link<0 then
            set(3,past(lead,relationship_form(p,lead)))
        elseif (extra==' под влиянием' or extra==' после победы над') and a.kind==0 and b.kind==0 and p[4] then
            set(4,past(p[4].new,form(b)))
        elseif extra==' под влиянием' and (lead=='при посредничестве' or lead=='и при посредничестве'
            or lead=='и через посредника по имени') and p[6] and p[5].kind==0 then
            set(6,past(p[6].new,form(p[5])))
        elseif (extra==' после научной лекции в' or extra==' после выступления в') and a.kind==1 and p[6] and b.kind==0
           and p[4].new=='и' and p[5].kind==0 then
            set(6,past(p[6].new,4))
        elseif extra==' в' and a.kind==1 and lead=='все начинают подозревать неладное, заметив, что' then
            set(3,'все начали подозревать неладное, заметив, что')
        elseif extra==' в' and a.kind==1 and b.kind==0 and p[4] and p[4].new:match('^начинает прятаться ') then
            set(4,past(p[4].new,form(b)))
        elseif extra==' в сообществе' and a.kind==6 and lead=='судьи приговаривают к смерти' then
            set(3,'судьи приговорили к смерти')
        elseif extra==' под постоянным наблюдением находится участник заговора —' and a.kind==0
           and lead=='По мере раскрытия заговора выясняется следующее.' then
            set(1,stamp..' под постоянным наблюдением находился участник заговора —')
            set(3,'По мере раскрытия заговора выяснилось следующее.')
        elseif extra==' сообщество' and a.kind==6 and lead=='покупает добротное снаряжение. Его получает' then
            local receiving=past('получает',form(p[4])) or 'получает'
            set(3,'купило добротное снаряжение. Его '..receiving)
        elseif extra==' власти' and a.kind==6 and lead=='опознают и арестовывают' then
            set(3,'опознали и арестовали')
        elseif extra==' тело' and a.kind==0 and lead=='оживляет' then
            set(3,past(lead,form(p[4])))
        elseif extra==' существо по имени' and a.kind==0 and b.new=='возвращает из мира мёртвых' then
            set(3,past(b.new,form(p[4])))
        elseif extra==' после смерти' and a.kind==0 and b.kind==0 and p[4] and p[4].new=='овдовевает.' then
            set(4,past(p[4].new,form(b)))
        elseif extra:match(' суд в$') and a.kind==6 and lead=='осуждает' then
            set(3,'осудил')
            if p[5] then set(5,verdict(p[5].new)) end
        elseif a.kind==2 or a.kind==3 then
            if extra==' на артефакт' and lead=='заявляет права' then set(3,past(lead,form(p[4])))
            elseif extra=='' and (lead=='предлагают в дар' or lead=='предлагают в дар. Получатель —') then set(3,past(lead,4))
            elseif extra=='' and lead=='преподносят в дар сообществу' then set(3,'преподнесли в дар сообществу')
            elseif (extra=='' or extra==' артефакт' or extra==' сочинение') and (lead=='получает имя в' or lead=='получает имя от') then
                -- A title may itself be plural. Name the object explicitly
                -- so the verb always agrees with its type, not its title.
                local artifact=extra==' артефакт' or extra=='' and a.kind==2
                if extra=='' then set(1,stamp..(artifact and ' артефакт' or ' сочинение')) end
                set(3,past(lead,artifact and 1 or 3))
            elseif extra==' артефакт' and lead=='конфискуют в поселении' then
                set(3,past(lead,4))
            elseif p[5] and (extra=='' or extra==' артефакт') then
                local action=G.trim(p[5].new)
                if action=='забирает как добычу' or action=='возвращает' or action=='конфискует' or action=='наследует' then
                    set(5,past(action,form(p[6])))
                end
            end
        end
        -- These sentences also occur after an already inflected verb.
        local first=G.trim(changes[3] or b.new)
        if first:match('%. Мысль о том, как любой ценой продлить жизнь, становится навязчивой%.$') then
            set(3,(first:gsub('становится навязчивой%.$','стала навязчивой.')))
        elseif first:match('%. Желание любой ценой продлить жизнь становится навязчивым%.$') then
            set(3,(first:gsub('становится навязчивым%.$','стало навязчивым.')))
        elseif first:match('%. Приговор выносит суд сообщества$') or first:match('%. Его выносит суд сообщества$') then
            set(3,(first:gsub('выносит суд сообщества$','вынес суд сообщества')))
        elseif first:match('%. Базой для этого служит поселение$') and p[4] and p[4].kind==1 then
            set(3,(first:gsub('%. Базой для этого служит поселение$','. Базой стало поселение')))
        elseif first:match('%. Вечный покой нарушает$') then
            local action=past('нарушает',form(p[4]))
            if action then set(3,(first:gsub('нарушает$',action))) end
        end
        if extra=='' and a.kind==0 then set(#p-1,travelling_party(p)) end
        if together(p) then
            if extra==' вступают в брак' then set(1,stamp..' вступили в брак')
            elseif extra==' разводятся' then set(1,stamp..' развелись')
            elseif extra=='' and p[5] and p[5].link<0 then
                set(5,past(p[5].new,4))
                if p[7] and p[5].new:match('^после выступления в') then set(7,past(p[7].new,4)) end
            end
        end
        for i=4,#p do
            if p[i].link<0 then
                local s=G.trim(p[i].new)
                if results[s] then set(i,results[s])
                elseif p[i+1] and p[i+1].kind==1 and s:find('^Это происходит в ') then
                    set(i,(s:gsub('^Это происходит в ','Это произошло в ')))
                elseif p[i+1] and p[i+1].kind==1 and s:find('^Проповедь звучит в ') then
                    set(i,(s:gsub('^Проповедь звучит в ','Проповедь прозвучала в ')))
                elseif p[i-1].kind==0 and s:find('^Инициатор встречи ') then
                    set(i,'Инициатор встречи '..meeting(s:sub(#'Инициатор встречи '+1),1))
                elseif p[i-1].kind==0 and s:find('^где собеседник ') then
                    local gender=form(p[i-1])
                    local action,agreed=meeting(s:sub(#'где собеседник '+1),gender or 1)
                    set(i,(agreed and gender==2 and 'где собеседница ' or 'где собеседник ')..action)
                elseif p[i-1].kind==0 and s:find('^В ход идёт лесть%.') then
                    set(i,(s:gsub('^В ход идёт лесть%.','В ход пошла лесть.')))
                elseif p[i-1].kind==0 and s:find('^В ход идут угрозы%.') and form(p[i-1]) then
                    set(i,(s:gsub('^В ход идут угрозы%.','В ход пошли угрозы.')))
                elseif p[i-1].kind==0 and (s=='встречается с' or s=='проводит встречу. Собеседник —'
                    or s=='приглашает' or s=='приглашает персонажа') and p[i+1] and p[i+1].kind==0 then
                    set(i,past(s,form(p[i-1])))
                elseif p[i-1].kind==0 and s:find('^где последний предложил отомстить за преследования%.') then
                    local sex=form(p[i-1])
                    local subject=sex==2 and 'собеседница предложила' or sex==1 and 'собеседник предложил'
                        or 'было предложено'
                    set(i,(s:gsub('^где последний предложил ','где '..subject..' ')))
                elseif s:find('^на празднике «[^«»]+»%. Шествие начинается ') then
                    set(i,(s:gsub('%. Шествие начинается ','. Шествие началось ',1)
                        :gsub('и заканчивается у здания ','и закончилось у здания ',1)
                        :gsub('и, пройдя весь путь, возвращается туда же%.','и, пройдя весь путь, вернулось туда же.',1)))
                elseif s:match('^Шантажист грозит предать огласке ') then
                    set(i,(s:gsub('^Шантажист грозит ','Шантажист пригрозил ')))
                elseif (s=='любит' or s=='боится') and p[i-1].kind==0 and p[i-2].new:match('%. При этом *$') then
                    set(i,past(s,form(p[i-1])))
                elseif s:match('^в измене%. Поддельные улики не убеждают ') then
                    set(i,(s:gsub('улики не убеждают','улики не убедили')))
                elseif s:match('^навсегда закрепиться .+%. Обряд проходит в$') then
                    set(i,(s:gsub('Обряд проходит в$','Обряд прошёл в')))
                elseif s:match('^Через укус передаётся проклятие ') then
                    set(i,(s:gsub('передаётся','передалось',1)))
                elseif s:match('^Новый облик — [^«».]+%. Это происходит в ') then
                    set(i,(s:gsub('%. Это происходит в ','. Это произошло в ')))
                elseif a.kind==2 and (s:match('^Это любимая вещь ') or s:match('^Для этого сохраняют ')) then
                    set(i,(s:gsub('^Для этого сохраняют ','Для этого сохранили '):gsub('%. Это происходит в$','. Это произошло в')))
                elseif s:match('Победу одерживает$') and a.kind==6 and p[i+1] and p[i+1].kind==0 then
                    local winner=form(p[i+1])
                    set(i,(s:gsub('Победу одерживает$',winner and 'Победу '..verbs['одерживает'][winner] or 'Победитель —')))
                elseif s=='Нападение возглавляет' or s=='Оборону возглавляет' and i==#p-1 and p[i+1].kind==0
                    or s=='Конфискацию проводит' or s=='от чьей руки перед этим погибает' or s=='после того как умирает' then
                    local prefix,v=s:match('^(.* )([^ ]+)$')
                    local action=past(v,form(p[i+1]))
                    if action then set(i,prefix..action) end
                elseif s:match('С просьбой совершить кражу лично или через посредника обращается$') then
                    local action=past('обращается',form(p[i+1]))
                    if action then set(i,(s:gsub('обращается$',action))) end
                elseif a.kind==1 and lead=='по приказу' and s:find('подвешивают на ',1,true) then
                    set(i,(s:gsub('подвешивают на ','подвесили на ',1):gsub('%. Для этого используют ','. Для этого использовали ')))
                elseif p[i-1].kind==7 and s:match('^разрушают вместе с ') then
                    set(i,past(s,4))
                elseif p[i-1].kind==0 and (s:match('^приговаривают к ') or s:match('^осуждают за ')) then
                    local action=past(s,4)
                    if action then set(i,(action:gsub('%. Приговор выносит суд сообщества$','. Приговор вынес суд сообщества'))) end
                elseif s:find('святынь',1,true) and p[5] and p[5].new:find('гонения на',1,true) then
                    local endnote=s:gsub('святынь оскверняют%.$','святынь осквернили.')
                        :gsub('святынь подвергается осквернению%.$','святынь подверглась осквернению.')
                        :gsub('других изгоняют%.','других изгнали.')
                        :gsub('^Большую часть имущества конфискуют%.','Большую часть имущества конфисковали.')
                    set(i,past(endnote,form(p[i-1])) or endnote)
                elseif i>=5 and p[i-3].kind==0 and (s:match('^и отказывается') or s:match('^и соглашается')
                    or s:match('^и пользуется полномочиями на посту ') or s:match('^и получает звание «')) then
                    local answer=past(s:sub(3),form(p[i-3]))
                    if answer then set(i,'и '..answer) end
                elseif p[i-1].kind==0 and responses(s) then set(i,past(s,form(p[i-1])))
                end
            end
        end
        return changes
    end
end
end
