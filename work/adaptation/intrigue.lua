-- Plot reports interleave identities, decisions, motives and links. Keep the
-- prose between links separate even if an actor occurs several times.
return function(G)
local mistakes={
    ['угрожал.']='прибегает к угрозам.',
    ['сделал лестные замечания.']='пускает в ход лесть.',
    ['предложил взятку.']='предлагает взятку.',
    ['предложил бессмертие.']='предлагает бессмертие.',
    ['сыграв на симпатии.']='пытается вызвать сочувствие.',
    ['сыграв на симпатии апеллируя к общим верованиям']='взывает к сочувствию, напоминая об общей вере в божество по имени',
}
local outcomes={
    ['уважал закон и отказался']='уважает закон и отказывается',
    ['и отказался']='и отказывается',['и согласился']='и соглашается',
    ['отверг закон и охотно согласился']='пренебрегает законом и охотно соглашается',
    ['не был затронут комментариями и отказался']='не поддаётся на уговоры и отказывается',
    ['слишком боялся, чтобы не подчиниться']='из страха подчиняется',
    ['поддался тщеславию']='поддаётся тщеславию',
    ['был охвачен жадностью']='поддаётся жадности',
    ['был под влиянием эмоциональных порывов']='действует под влиянием чувств',
    ['был слишком завистливым, чтобы принять смерть и согласился']='из зависти не желает мириться со смертью и соглашается',
    ['не боялся']='не боится',['доверился']='доверяет',['испытывал отвращение к']='испытывает отвращение к',
    ['уважал закон и отказался.']='уважает закон и отказывается.',
    ['не был затронут комментариями и отказался.']='не поддаётся на уговоры и отказывается.',
    ['не боялся и отказался.']='не поддаётся страху и отказывается.',
    ['и отказался.']='и отказывается.',['и согласился.']='и соглашается.',
    ['отверг закон и охотно согласился.']='пренебрегает законом и охотно соглашается.',
    ['и предложил взятку.']='Инициатор встречи предлагает взятку.',
    ['и предложил взятку. План сработал.']='Инициатор встречи предлагает взятку. План сработал.',
    ['ненавидел злоупотребления властью и отказался.']='не терпит злоупотреблений властью и отказывается.',
    ['принято в восхищении властью.']='соглашается под впечатлением от чужого могущества.',
    ['согласился из любви к']='соглашается из любви к',
    ['где последний предложил взятку.']='где собеседник предлагает взятку.',
    ['где последний предложил взятку. План сработал.']='где собеседник предлагает взятку. План сработал.',
    ['где последний угрожал.']='где собеседник прибегает к угрозам.',
    ['где последний угрожал. План сработал.']='где собеседник прибегает к угрозам. План сработал.',
    ['где последний сделал лестные замечания.']='где собеседник пускает в ход лесть.',
}
local causes={
    ['будучи напуганным']='страх',['презирая закон']='презрение к закону',
    ['уважая закон']='уважение к закону',['не находится под влиянием эмоционального порыва']='отсутствие сильных эмоций',
    ['будучи незатронутым комментариями']='безразличие к этим словам',
    ['не боясь в тот момент']='отсутствие страха в тот момент',['не боясь']='отсутствие страха',
    ['не чувствуя жадности']='отсутствие корысти',['ненавидя взяточничество']='ненависть к взяточничеству',
    ['усилия окружающих союзников, чтобы остановить заговор']='попытки союзников помешать заговору',
}
local feelings={
    ["'s любовь к"]={'любит',4,'испытывает любовь'},
    ["'s недостаток страха к"]={'не боится',2,'не испытывает страха'},
    ["'s непочтение к"]={'не уважает',4,'не испытывает уважения'},
    ["'s недоверие к"]={'не доверяет',3,'испытывает недоверие'},
    ["'s доверие"]={'доверяет',3,'испытывает доверие'},
    ["'s страх"]={'боится',2,'испытывает страх'},
    ["'s ненависть к"]={'ненавидит',4,'испытывает ненависть'},
}
-- In the old "distrusted ... and refused" line the verb lost its negation.
-- Match it only between two people when the refusal follows the second link.
local refused={}
for _,entry in ipairs({
    {'distrusted','доверяли','не доверяет',3}, {'was unafraid of','не боялся','не боится',2},
    {'had no respect for','не уважал','не уважает',4}, {'hated','ненавидел','ненавидит',4},
    {'felt no loyalty to','не был предан','не испытывает преданности к',3},
}) do
    local raw,old,current,index=table.unpack(entry)
    local verb={current,index}
    refused[raw],refused[old],refused[current]=verb,verb,verb
end
local resistance=G.d.resistance or {}
local function meeting_reply(verb,tail)
    local agreement=verb=='trusted' or verb=='доверился'
    if not agreement and not refused[verb] then return end
    local response=agreement and 'and agreed' or 'and refused'
    local answer=agreement and 'и соглашается' or 'и отказывается'
    if tail==response..'.' then return answer..'.' end
    local reason=tail:match('^'..response..', despite (.+)%.$')
    if reason and resistance[reason] then return answer..', несмотря на '..resistance[reason]..'.' end
end
local function reasons(s)
    local outcome,objections=s:match('^(.-)несмотря на(.*)$')
    if not outcome then return outcomes[s] or s end
    local before=outcome:gsub(', $','')
    local opener=(outcomes[before] or before)
    if opener~='' then opener=opener..', ' end
    local args=G.trim(objections):gsub(' and$','')
    if args=='' then return opener..'несмотря на' end
    local stop=args:match('%.$') or ''
    local items={}
    for part in (args:gsub('%.$','')..' and '):gmatch('(.-) and ') do
        items[#items+1]=causes[part] or resistance[part] or part
    end
    local result=table.concat(items,' и ')
    if #items>2 then result=table.concat(items,', ',1,#items-1)..' и '..items[#items] end
    return opener..'несмотря на '..result..stop
end
-- The linked text may come from a saved page or the current exe_dict.
local purpose={}
for old,current in pairs({
    ['в целях обеспечения сохранности растраченных средств в']='чтобы спрятать присвоенные средства в',
    ['чтобы иметь агента в']='чтобы обзавестись агентом в',
    ['чтобы стража смотрела в другую сторону']='чтобы стража закрыла глаза на происходящее в',
    ['для того, чтобы найти исполнителей своих коварных планов в']='чтобы найти исполнителей своих замыслов в',
}) do
    purpose[old],purpose[current]=current..' ',current..' '
end
local subordinates={['подчинялся']=true,['подчиняет себе']=true}
local plot_goal={['к выполнению замышляемых планов в']=true,['ради осуществления своих замыслов в']=true}
local relative={
    ['сосед']={'соседа','соседку'},
    ['дружественный верующий']={'своего единоверца','свою единоверку'},
    ['дружественный спортсмен']={'товарища по спорту','подругу по спорту'},
    ['согильдиец']={'члена своей гильдии','члена своей гильдии'},
    ['друг детства']={'друга детства','подругу детства'},['супруг']={'мужа','жену'},
    ['любовник']={'своего возлюбленного','свою возлюбленную'},['бывший супруг']={'бывшего мужа','бывшую жену'},
    ['отец']={'отца','отца'},['мать']={'мать','мать'},
}
-- The translated alias can change its surname ending on each load.
-- Match the record using the linked participants and the visible given
-- name. Never use a gloss or a nearby identity as the person's name.
local D={kinds={ASSUME_IDENTITY=true,HFS_FORMED_REPUTATION_RELATIONSHIP=true,
    FAILED_INTRIGUE_CORRUPTION=true,HFS_FORMED_INTRIGUE_RELATIONSHIP=true}}
G.disguises=D
local function key(kind,stamp,actor,other,site)
    return table.concat({kind,stamp,actor,other,site},'/')
end
function D.record(index,e,kind,dates)
    local actor,other,site,alias,second
    if kind=='ASSUME_IDENTITY' then
        actor,other,site,alias,second=e.trickster,e.target,-1,e.identity,-1
    elseif kind=='HFS_FORMED_REPUTATION_RELATIONSHIP' and e.rep1==27 and (e.rep2==5 or e.rep2==27) then
        if e.site<0 then return end
        actor,other,site,alias,second=e.histfig1,e.histfig2,e.site,e.identity1,e.identity2
        kind=e.rep2==27 and 'mutual' or 'friend'
    elseif kind=='FAILED_INTRIGUE_CORRUPTION' or kind=='HFS_FORMED_INTRIGUE_RELATIONSHIP' then
        if e.site<0 then return end
        actor,other,site=e.corruptor_hf,e.target_hf,e.site
        alias,second=e.corruptor_identity,e.target_identity
        kind=kind=='FAILED_INTRIGUE_CORRUPTION' and 'attempt' or 'recruited'
    else return end
    if actor<0 or other<0 or (alias<0 and second<0) then return end
    local stamp,date=dates(e)
    if not stamp then return end
    local ref=key(kind,stamp,actor,other,site)
    local list=index[ref] or {}
    list[#list+1]={date=date,first=alias,second=second}
    index[ref]=list
end
local jobs={MONSTER_SLAYER='monster slayer',BEAST_HUNTER='beast hunter',MERCENARY='mercenary',
    POET='poet',BARD='bard',DANCER='dancer',SCHOLAR='scholar',CRIMINAL='criminal',PEDDLER='peddler',
    PROPHET='prophet',PILGRIM='pilgrim',MONK='monk',MERCHANT='merchant'}
local women={['истребитель чудовищ']='истребительница чудовищ',['охотник на чудовищ']='охотница на чудовищ',
    ['похититель']='похитительница',['купец']='купчиха'}
local exceptions={
    ['истребитель чудовищ']={'истребителя чудовищ','истребителя чудовищ'},
    ['истребительница чудовищ']={'истребительницы чудовищ','истребительницу чудовищ'},
    ['наёмница']={'наёмницы','наёмницу'},['похитительница']={'похитительницы','похитительницу'},
    ['купчиха']={'купчихи','купчиху'},
}
local function occupation(a,female,case)
    local job=df.profession[a.profession]
    local role=job=='SNATCHER' and 'похититель' or G.terms.occupation[jobs[job]]
    if not role then return end
    local feminine=female and (women[role] or G.feminine_job[role])
    local noun=feminine or role
    local special=exceptions[noun]
    local label=special and special[case==2 and 1 or 2] or G.inflect(noun,case)
    if label~=noun then return label,feminine~=nil and feminine~=false end
end
local function identity_data(w,find,proper,id,owner)
    if not (w.identities and w.identities.all and w.entities and w.entities.all) then return end
    local a=find(w.identities.all,id)
    if not a or a.histfig_id~=owner or a.impersonated_hf~=-1 or a.type~=3 or a.entity_id<0 then return end
    local races=w.raws.creatures.all
    if a.race<0 or a.race>=#races then return end
    local race=races[a.race]
    if a.caste<0 or a.caste>=#race.caste then return end
    local sex=race.caste[a.caste].sex
    if sex~=0 and sex~=1 and not (sex==-1 and race.creature_id=='SLUG_MAN'
        and race.name[0]=='человек-слизень') then return end
    return a,race,sex,proper(a)
end
local function persona(w,find,proper,id,owner,shown,case,home)
    local a,race,sex,name=identity_data(w,find,proper,id,owner)
    if not name or not shown:find(' '..name:match('^[^ ]+')..' ',1,true) then return end
    local job,feminine=occupation(a,sex==0,case)
    local group,title=G.communities.caption(w,find,a.entity_id,2)
    if not job or not title then return end
    local origin=' из '..group..' '..title
    if a.entity_id==home then
        job=(feminine and 'местную ' or 'местного ')..job
        origin=''
    end
    local fig=find(w.history.figures,owner)
    if not fig then return end
    if fig.race~=a.race then
        local label=race.name[0]
        if not label or label=='' or label:find('[a-zA-Z]') then return end
        name=name..' ('..label..')'
    end
    return job..' по имени '..name..origin
end
-- DF can show the same person in the instrumental on the trickster's
-- page and the dative on the target's. Decline the actual name anew.
local titles={['некромант']=true,['вампир']=true,['мумия']=true}
-- The caste, not the actor's race, names a night creature's consort.
-- In particular, "супругу" alone does not determine the nominative.
local consorts={
    ['супруг']={['супругу']=true,['супругом']=true},
    ['супруга']={['супруге']=true,['супругой']=true},
    ['жена']={['жене']=true,['женой']=true},
    ['муж']={['мужу']=true,['мужем']=true},
    ['спутник']={['спутнику']=true,['спутником']=true},
    ['спутница']={['спутнице']=true,['спутницей']=true,['спутницой']=true},
}
local roles={}
for _,forms in pairs(G.terms.role) do
    for _,word in ipairs(forms) do
        if roles[word]==nil then roles[word]=forms[1]
        elseif roles[word]~=forms[1] then roles[word]=false end
    end
end
local function description(role,race,fig)
    local caste=fig.caste and fig.caste>=0 and fig.caste<#race.caste and race.caste[fig.caste]
    local label=caste and caste.caste_name[0]
    if label and not label:find('[a-zA-Z]') then
        local title,rest=label:match('^([^ ]+) (.+)$')
        local word,tail=role:match('^([^ ]+) (.+)$')
        if consorts[title] and tail==rest and consorts[title][word] then return label end
    end
    if roles[role] then return roles[role] end
    -- A procedurally generated demonic adjective may be absent from the
    -- dictionary. Verify both the adjective stem and the separate noun.
    if race.creature_id and race.creature_id:match('^DEMON_%d+$') then
        local noun=race.name[0]
        local stem,head=noun:match('^([^ ]+)[ыо][йе] ([^ ]+)$')
        if stem and not noun:find('[a-zA-Z]') then
            local prefix=stem..'ому '
            if role==prefix..head or role==prefix..G.inflect(head,3) then return noun end
        end
    end
    local species={}
    for _,noun in ipairs({race.name[0],label}) do
        if noun and noun~='' and not noun:find('[a-zA-Z]') then
            for i=1,6 do
                local form=G.inflect(noun,i)
                if role==form then return noun end
                species[form]=noun
            end
        end
    end
    -- Early worlds can place a profession before or after the species.
    -- Only separate phrases when both have independently known forms.
    for pos in role:gmatch('()[ %-]') do
        local a,b=role:sub(1,pos-1),role:sub(pos+1)
        local x,y=species[a] or roles[a],species[b] or roles[b]
        -- A procedural undead title can already be in the nominative
        -- while just the species preceding it is inflected.
        if not y and species[a] and role:sub(pos,pos)==' ' then
            if b:find('^[^ ]+ое создание$') or b:find('^[^ ]+ий труп$') or
                b:find('^[^ ]+ый охотник$') or b:find('^[^ ]+ый мясник$') then y=b end
        end
        if x and y then
            if titles[x] and species[b] then return y..'-'..x end
            if titles[y] and species[a] then return x..'-'..y end
            return x..(role:sub(pos,pos)=='-' and '-' or ', ')..y
        end
    end
    return role
end
-- Gift recipients use the same role captions. The item's history also
-- supports neuter subjects, while the intrigue templates use two genders.
function G.participant_name(w,find,figure,p,case)
    local shown=p.new:gsub('^the ','')
    local name,female=figure(w.history.figures,p.id,case,'')
    if not name then return end
    local f=find(w.history.figures,p.id)
    if f.sex==-1 then return name,female end
    local role=shown:match(' %(([^()]+)%)[.,]?$')
        or shown:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]+) [А-ЯЁ]')
    if role then
        local races=w.raws.creatures.all
        if not f.race or f.race<0 or f.race>=#races then return end
        name=name..' ('..description(role,races[f.race],f)..')'
    end
    return name,female
end
local function participant(w,find,figure,p,case)
    local name,female=G.participant_name(w,find,figure,p,case)
    if female~='neuter' then return name,female end
end
local function assume(index,p,page,w,find,proper,figure)
    if #p~=5 or p[3].new~='вводит в заблуждение сообщество' or p[5].link>=0
        or not p[5].new:find('^Вымышленная личность — ') then return end
    local actor,other=p[2].id,p[4].id
    if page.id~=actor and page.entity~=other and page.mode~=9 then return end
    local list=index[key('ASSUME_IDENTITY',p[1].new,actor,other,-1)]
    if not list then return end
    local who,female=participant(w,find,figure,p[2],1)
    if not who or female=='neuter' then return end
    local alias,date
    for _,event in ipairs(list) do
        local value=persona(w,find,proper,event.first,actor,p[5].new,4,other)
        if value then
            if alias then return end
            alias,date=value,event.date
        end
    end
    if not alias then return end
    local group,title=G.communities.caption(w,find,other,2)
    if not title then return end
    p[1].new,p[2].new=date,who
    p[3].new=(female and 'обманула' or 'обманул')..' представителей '..group
    p[4].new,p[5].new=title..',','выдав себя за '..alias..'.'
    return true
end
local function both_masks(list,w,find,proper,actor,other,left,right,case,other_case)
    if not list then return end
    local date,first,second
    for _,event in ipairs(list) do
        if (event.first>=0)==(left~=nil) and (event.second>=0)==(right~=nil) then
            local a=left and persona(w,find,proper,event.first,actor,left,case)
            local b=right and persona(w,find,proper,event.second,other,right,other_case or case)
            if (not left or a) and (not right or b) then
                if date then return end
                date,first,second=event.date,a,b
            end
        end
    end
    return date,first,second
end
local function friendship(index,p,page,w,find,proper,figure)
    if (#p~=6 and #p~=7) or p[5].link>=0 or p[6].kind~=1 or not p[6].id then return end
    local actor,other,site=p[2].id,p[4].id,p[6].id
    if page.id~=actor and page.id~=other and page.site~=site then return end
    local left,right=p[3].new,p[5].new
    local mutual=right:find('притворяются друзьями, чтобы выведать друг у друга тайны в',1,true)
    if mutual then
        if #p~=6 or (left~='и' and not left:find('^под личиной «.+», и$')) then return end
        if left=='и' then left=nil end
    elseif #p==7 then
        if p[7].link>=0 or not p[7].new:find('^Вымышленная личность — ') or left~='заводит мнимую дружбу с' then return end
        left=p[7].new
    elseif not left:find('и втирается в доверие к$') and not left:find('^под личиной ') then return end
    if not mutual and not right:find('выведать тайны в',1,true) and not right:find('выведать сведения в',1,true) then return end
    if not right:find('^под личиной ') then right=nil end
    local list=index[key(mutual and 'mutual' or 'friend',p[1].new,actor,other,site)]
    local date,alias,second=both_masks(list,w,find,proper,actor,other,left,right,mutual and 2 or 4)
    if not date then return end
    local who,female=participant(w,find,figure,p[2],1)
    local target,woman=participant(w,find,figure,p[4],mutual and 1 or 3)
    local town=find(w.world_data.sites,site)
    local where,name=G.location(town,false),proper(town)
    if not who or not target or not where or not name then return end
    if mutual then
        p[1].new,p[2].new,p[4].new=date,who,target
        p[3].new=alias and 'под видом '..alias..' и' or 'и'
        p[5].new=(second and 'под видом '..second..' ' or '')..
            'притворились друзьями, чтобы выведать друг у друга тайны '..where
        p[6].new=name..'.'
        return true
    end
    local trick=female and 'выдала себя за ' or 'выдал себя за '
    local befriended=female and ' и втёрлась в доверие к' or ' и втёрся в доверие к'
    local goal='чтобы выведать тайны '..where
    if second then
        local given=who:match('^([А-ЯЁ][^ ]*)')
        if not given then return end
        local reply=woman and 'которая сама выдавала себя за ' or 'который сам выдавал себя за '
        goal=reply..second..'. '..given..(female and ' хотела ' or ' хотел ')..'выведать тайны '..where
    end
    p[1].new,p[2].new,p[3].new=date,who,trick..alias..befriended
    p[4].new,p[5].new,p[6].new=target..',',goal,name..'.'
    if p[7] then p[7].new='' end
    return true
end
local function disguise(s)
    local prefix,rest=s:match('^(под личиной «.+», )(.+)$')
    return prefix or '',rest or s
end
local partners={
    ['своего единоверца']={'своего единоверца','свою единоверку'},
    ['члена своей гильдии']=relative['согильдиец'],
    ['товарища по спорту']=relative['дружественный спортсмен'],
    ['своего друга детства']={'своего друга детства','свою подругу детства'},
    ['своего бывшего супруга']={'своего бывшего супруга','свою бывшую супругу'},
    ['своего возлюбленного']={'своего возлюбленного','свою возлюбленную'},
    ['своего отца']={'своего отца','своего отца'},
}
local past={
    ['приводит']={'привёл','привела'},['оценивает']={'оценил','оценила'},
    ['прибегает']={'прибег','прибегла'},['предлагает']={'предложил','предложила'},
    ['пускает']={'пустил','пустила'},['поддаётся']={'поддался','поддалась'},
    ['пренебрегает']={'пренебрёг','пренебрегла'},['отвечает']={'ответил','ответила'},
    ['доверяет']={'доверял','доверяла'},['соглашается']={'согласился','согласилась'},
    ['подчиняется']={'подчинился','подчинилась'},
}
local function past_action(text,woman)
    local changed=false
    local action=text:gsub('[^ .,!]+',function(word)
        local pair=past[word] or (word=='желает' and G.terms.past[word])
        if pair then changed=true return pair[woman and 2 or 1] end
    end)
    if changed then return action end
end
-- A middleman can bring the target to a different speaker. Inflect each
-- linked participant independently, including the final reply.
local function meeting(p,w,find,figure)
    local inflect,subject
    if p[7].kind==0 and #p==14 and p[8].new=='приводит' and p[10].new=='на встречу, где' then
        inflect,subject={[7]=1,[9]=4,[11]=1,[13]=1},{[8]=7,[12]=11,[14]=13}
    elseif p[7].link<0 and p[7].new:find('При встрече с$') then
        if #p==14 and p[12].new~='доверяет' then return end
        inflect,subject={[8]=5,[9]=1,[11]=1,[13]=3},{[10]=9,[12]=11,[14]=11}
    else return end
    local lines,gender,seen={},{},{[p[2].id]=true,[p[4].id]=true}
    for i=7,#p do
        local part=p[i]
        if inflect[i] then
            if part.kind~=0 or not part.id then return end
            local name,female=participant(w,find,figure,part,inflect[i])
            if not name then return end
            lines[i]=seen[part.id] and name:gsub(' %([^()]+%)$','') or name
            gender[i],seen[part.id]=female,true
        elseif subject[i] then
            if part.link>=0 then return end
            lines[i]=past_action(part.new,gender[subject[i]])
            if not lines[i] then return end
        elseif part.link>=0 then return end
    end
    return lines
end
local function plot(index,p,page,w,find,proper,figure)
    if (#p~=10 and #p~=12 and #p~=14) or p[5].link>=0 or p[6].kind~=1 or not p[6].id then return end
    local left,verb=disguise(p[3].new)
    local right,goal=disguise(p[5].new)
    if left=='' and right=='' then return end
    local failed=verb:match('^пытается вовлечь в заговор *(.*)$')
    local whom=failed or verb:match('^вовлекает в заговор *(.*)$')
    if not whom or (whom~='' and not partners[whom]) or not goal:match('^чтобы .+ в$') then return end
    local actor,other,site=p[2].id,p[4].id,p[6].id
    local list=index[key(failed and 'attempt' or 'recruited',p[1].new,actor,other,site)]
    if not list then return end
    if page.id and page.id~=actor and page.id~=other then
        local involved=false
        for i=7,#p do if p[i].kind==0 and p[i].id==page.id then involved=true break end end
        if not involved then return end
    elseif page.site and page.site~=site then return end
    local date,alias,second=both_masks(list,w,find,proper,actor,other,left~='' and left or nil,right~='' and right or nil,2,4)
    if not date then return end
    local who,female=participant(w,find,figure,p[2],1)
    local target,woman=participant(w,find,figure,p[4],4)
    local town=find(w.world_data.sites,site)
    local where,name=G.location(town,false),proper(town)
    if not who or not target or not where or not name then return end
    local lines=meeting(p,w,find,figure)
    if not lines then return end
    local action=failed and (female and 'попыталась вовлечь' or 'попытался вовлечь') or (female and 'вовлекла' or 'вовлёк')
    if alias then action='под видом '..alias..' '..action end
    if whom~='' then whom=' '..partners[whom][woman and 2 or 1] end
    if second then
        goal=(woman and 'выдававшую себя за ' or 'выдававшего себя за ')..second..', '..goal
    end
    p[1].new,p[2].new,p[3].new=date,who,action..' в заговор'..whom
    p[4].new,p[5].new=target..',',goal:gsub(' в$',' '..where)
    p[6].new=name..(p[6].new:match('%.$') or '')
    for i,line in pairs(lines) do p[i].new=line end
    return true
end
-- Match a quoted identity against the profession, given name and home
-- of this event's persona. Its translated surname can change between
-- launches. Use the actual name only after the whole report matches.
local printed={MONSTER_SLAYER='истребитель чудовищ',BEAST_HUNTER='охотник на чудовищ',
    BARD='бард',PROPHET='пророк',PILGRIM='паломник',DANCER='танцор',MERCENARY='наёмник',
    POET='поэт',SCHOLAR='учёный'}
local function known_label(w,find,proper,id,owner,text)
    local a,race,sex,native=identity_data(w,find,proper,id,owner)
    if not native or sex==-1 then return end
    local role=df.profession[a.profession]
    local job=printed[role]
    if not job then return end
    local home=find(w.entities.all,a.entity_id)
    local place=home and G.entity_name(home.name)
    local given=native:match('^([^ ]+) ')
    if not place or not given then return end
    local caption=text:match('^под личиной «([^«»]+)»[,.] .+$')
    local label,origin
    if caption then label,origin=caption:match('^(.+) из (.+)$') end
    if not label or origin~=G.gen(place) then return end
    local name,species=label:match('^([^,]+)(, .+)$')
    if species and species~=', '..race.name[0] then return end
    name=name or label
    if role=='MONSTER_SLAYER' and name:find('^охотник на монстров ') then job='охотник на монстров' end
    local start=job..' '..given..' '
    if name:sub(1,#start)~=start or not name:sub(#start+1):match('^[А-ЯЁ][абвгдеёжзийклмнопрстуфхцчшщъыьэюя%-]+$') then return end
    return true
end
-- Histories of people and sites sometimes put the two speakers in
-- opposite orders. Keep the link slots and inflect the speaker in each.
local relations={
    ['члена своей гильдии']=relative['согильдиец'],
    ['товарища по спорту']=relative['дружественный спортсмен'],
    ['своего друга детства']={'своего друга детства','свою подругу детства'},
    ['подругу детства']={'своего друга детства','свою подругу детства'},
    ['дружественный спортсмен']={'товарища по спорту','подругу по спорту'},
    ['подругу по спорту']={'товарища по спорту','подругу по спорту'},
    ['своего единоверца']=partners['своего единоверца'],
    ['свою единоверку']=partners['своего единоверца'],
    ['отца']={'своего отца',false},['свою мать']={false,'свою мать'},
    ['бывшую жену']={false,'свою бывшую жену'},
}
local function repeat_name(w,find,figure,word,case)
    if not word or word.kind~=0 or not word.id then return end
    local name,female=participant(w,find,figure,word,case)
    if name then return name:gsub(' %([^()]+%)$',''),female end
end
local function appeal(p,w,find,proper,lines,who,female,reversed)
    local belief='взывает к сочувствию, напоминая об общей вере в'
    local words=reversed and belief or 'Инициатор встречи '..belief..' божество по имени'
    if #p~=12 or p[10].new~=words or p[11].kind~=0 or p[12].link>=0 or p[12].new~='План сработал.' then return end
    if p[11].id==p[2].id or p[11].id==p[4].id then return end
    local deity=find(w.history.figures,p[11].id)
    local god=proper(deity)
    if not god then return end
    local old=G.generated_person_case(god,deity.sex==0,4)
    if p[11].new~=god..'.' and (not old or p[11].new~=old..'.') then return end
    local said=female and 'напомнила' or 'напомнил'
    local begin=reversed and (female and 'попыталась' or 'попытался')..' вызвать сочувствие, напомнив'
        or 'В надежде на сочувствие '..who:match('^[^ ]+')..' '..said
    lines[10]=begin..' об их общей вере в божество по имени'
    lines[11],lines[12]=god..'.',p[12].new
    return lines
end
local function outcome(p,w,find,figure,lines,failed)
    if p[11].id~=p[4].id or p[12].link>=0 then return end
    local name,female=repeat_name(w,find,figure,p[11],1)
    if not name then return end
    lines[11]=name
    local answer=p[12].new
    if #p==14 and not failed and p[13].id==p[2].id and p[14].link<0 then
        local person=repeat_name(w,find,figure,p[13],3)
        if not person then return end
        local agreed=female and 'согласилась' or 'согласился'
        if answer=='соглашается из любви к' and p[14].new=='несмотря на уважение к закону.' then
            lines[12],lines[13],lines[14]=agreed..' из любви к',person..',',p[14].new
        elseif (answer=='доверяет' or answer=='доверяется') and p[14].new=='и соглашается, несмотря на уважение к закону.' then
            lines[12],lines[13]=female and 'доверилась' or 'доверился',person
            lines[14]='и '..agreed..', несмотря на уважение к закону.'
        else return end
    elseif #p~=12 then return
    elseif failed and (answer=='уважает закон и отказывается.' or answer=='уважает закон и отказывается, несмотря на страх.') then
        lines[12]='из уважения к закону '..(female and 'отказалась' or 'отказался')..
            (answer:find('страх%.$') and ', несмотря на страх.' or '.')
    elseif failed and answer=='не поддаётся на уговоры и отказывается.' then
        lines[12]=female and 'не поддалась на уговоры и отказалась.' or 'не поддался на уговоры и отказался.'
    elseif not failed and answer=='из страха подчиняется, несмотря на уважение к закону.' then
        lines[12]=female and 'из страха подчинилась, хотя и уважала закон.' or 'из страха подчинился, хотя и уважал закон.'
    elseif not failed then
        local reason=answer:match('^пренебрегает законом и охотно соглашается, несмотря на (.+)%.$')
        if reason~='попытки союзников помешать заговору' and reason~='безразличие к этим словам' then return end
        local yes=female and 'пренебрегла законом и охотно согласилась' or 'пренебрёг законом и охотно согласился'
        lines[12]=yes..', несмотря на '..reason..'.'
    else return end
    return lines
end
local function proposal(p,w,find,proper,figure,lines,speaker,female,reversed,failed)
    local action=p[10].new
    if not failed then
        local belief=appeal(p,w,find,proper,lines,speaker,female,reversed)
        if belief then return belief end
    end
    if reversed and not failed then
        if action=='пускает в ход лесть.' then lines[10]=female and 'пустила в ход лесть.' or 'пустил в ход лесть.'
        elseif action=='прибегает к угрозам.' then lines[10]=female and 'прибегла к угрозам.' or 'прибег к угрозам.'
        else return end
    elseif failed then
        local method=action:match('^Инициатор встречи неверно оценивает обстановку и (.-)%.')
        local finish=#p==10 and ' План провалился.' or ''
        if not method or action~='Инициатор встречи неверно оценивает обстановку и '..method..'.'..finish then return end
        local verb
        if method=='прибегает к угрозам' then verb=female and 'прибегла к угрозам' or 'прибег к угрозам'
        elseif method=='пускает в ход лесть' then verb=female and 'пустила в ход лесть' or 'пустил в ход лесть'
        else return end
        lines[10]=speaker:match('^[^ ]+')..(female and ' неверно оценила' or ' неверно оценил')..' обстановку и '..verb..'.'..finish
    elseif action=='В ход идёт лесть.' then lines[10]='В ход пошла лесть.'
    elseif action=='В ход идут угрозы.' then lines[10]='В ход пошли угрозы.'
    elseif #p==10 and action=='В ход идут угрозы. План сработал.' then lines[10]='В ход пошли угрозы. План сработал.'
    else return end
    if #p==10 then return lines end
    return outcome(p,w,find,figure,lines,failed)
end
local function details(p,w,find,proper,figure,failed)
    local first,other=p[2].id,p[4].id
    local lines={}
    -- In this report "pulled rank as keeper of the seal" means the
    -- speaker invoked an existing office. No appointment took place.
    if #p==15 and not failed and p[7].link<0 and p[7].new=='исполнителей своих замыслов.'
       and p[8].id==first and p[9].link<0 and p[9].new=='встречается с' and p[10].id==other
       and p[11].link<0 and (p[11].new=='и получает звание «хранитель печати» в сообществе'
           or p[11].new=='и пользуется полномочиями на посту «хранитель печати» в сообществе')
       and p[12].kind==6 and p[13].link<0 and p[14].id==other and p[15].link<0
       and p[15].new=='под впечатлением от чужого могущества даёт согласие.' then
        local speaker,female=repeat_name(w,find,figure,p[8],1)
        local listener=repeat_name(w,find,figure,p[10],5)
        local person,woman=repeat_name(w,find,figure,p[14],1)
        local org=find(w.entities.all,p[12].id)
        local label=org and G.entity_name(org.name)
        if not speaker or not listener or not person or not label or p[12].new..p[13].new~='«'..label..'».' then return end
        lines[7],lines[8],lines[9],lines[10]='Затем',speaker,female and 'встретилась с' or 'встретился с',listener
        lines[11]=(female and 'и воспользовалась' or 'и воспользовался')..' полномочиями хранителя печати в сообществе'
        lines[12],lines[13],lines[14]='«'..label..'».','',person
        lines[15]=(woman and 'согласилась' or 'согласился')..' под впечатлением от чужой власти.'
        return lines
    end
    if (#p==12 or #p==14) and p[7].link<0 and p[7].new=='исполнителей своих замыслов. При встрече с'
        and p[8].id==other and p[9].id==first and p[10].link<0 then
        local speaker,female=repeat_name(w,find,figure,p[9],1)
        local listener=repeat_name(w,find,figure,p[8],5)
        if not speaker or not listener then return end
        lines[7],lines[8],lines[9]='При встрече с',listener,speaker
        return proposal(p,w,find,proper,figure,lines,speaker,female,true,failed)
    end
    if (#p==10 or #p==12 or #p==14) and p[7].kind==0 and p[8].link<0 and p[8].new=='встречается с'
        and p[9].kind==0 and p[9].id==other and p[10].link<0 then
        local speaker,female=participant(w,find,figure,p[7],1)
        local listener=repeat_name(w,find,figure,p[9],5)
        if not speaker or not listener or p[7].id==other then return end
        if p[7].id==first then speaker=speaker:gsub(' %([^()]+%)$','') end
        lines[7],lines[8],lines[9]=speaker,female and 'встретилась с' or 'встретился с',listener..'.'
        return proposal(p,w,find,proper,figure,lines,speaker,female,false,failed)
    end
end
local function report_plot(p,w,find,proper,figure,e,verb,failed)
    local title=verb:match(failed and '^пытается вовлечь в заговор *(.*)$' or '^вовлекает в заговор *(.*)$')
    if not title or (title~='' and not relations[title]) then return end
    local who,female=participant(w,find,figure,p[2],1)
    local target,woman=participant(w,find,figure,p[4],4)
    local town=find(w.world_data.sites,p[6].id)
    local where,name=G.location(town,false),proper(town)
    if not who or not target or not where or not name then return end
    local _,goal=disguise(p[5].new)
    local aim
    for _,purpose_text in pairs(purpose) do
        local known=purpose_text:match('^(.+) в $')
        if known and (goal==known..' '..where or goal==known..' в поселении') then
            aim=known
            break
        end
    end
    if goal=='чтобы найти в' and p[7].new:find('^исполнителей своих замыслов%.') then
        aim='чтобы найти исполнителей своих замыслов'
    end
    if not aim then return end
    local action=failed and (female and 'попыталась вовлечь' or 'попытался вовлечь') or (female and 'вовлекла' or 'вовлёк')
    local label=title=='' and '' or relations[title][woman and 2 or 1]
    if not label then return end
    if e.first>=0 then
        local alias=persona(w,find,proper,e.first,p[2].id,p[3].new,2)
        if not alias then return end
        action='под видом '..alias..' '..action
    end
    if e.second>=0 then
        local alias=persona(w,find,proper,e.second,p[4].id,p[5].new,4)
        if not alias then return end
        aim=(woman and 'выдававшую себя за ' or 'выдававшего себя за ')..alias..', '..aim
    end
    local lines=details(p,w,find,proper,figure,failed)
    if not lines then return end
    lines[1],lines[2]=e.date,who
    lines[3]=action..' в заговор'..(label~='' and ' '..label or '')
    lines[4],lines[5],lines[6]=target..',',aim..' '..where,name..'.'
    for i=1,#p do if not lines[i] then return end end
    for i=1,#p do p[i].new=lines[i] end
    return true
end
local function named_cover(index,p,page,w,find,proper,figure)
    if #p~=6 and #p~=8 and #p~=10 and #p~=12 and #p~=14 and #p~=15 then return end
    local place=#p==8 and p[8] or p[6]
    if p[5].link>=0 or place.kind~=1 or not place.id then return end
    if not place.new:match('^[А-ЯЁ][А-ЯЁабвгдеёжзийклмнопрстуфхцчшщъыьэюя —%-]*%.?$') then return end
    local actor,other,site=p[2].id,p[4].id,place.id
    if page.site~=site and page.id~=actor and page.id~=other and
        not (#p==15 and page.entity and p[12].kind==6 and page.entity==p[12].id) then return end
    local left,verb=disguise(p[3].new)
    local has_left,has_right=left~='',p[5].new:find('^под личиной «')~=nil
    if has_left==has_right then return end
    local kind
    if #p==6 then
        if has_left or not has_right then return end
        if not ((verb=='заводит мнимую дружбу с' and p[5].new:find('», ради сведений в$'))
             or (verb=='изображает дружбу с' and p[5].new:find('»%. Цель — выведать сведения в '))) then return end
        kind='friend'
    elseif #p==8 then
        if not has_left or has_right or not subordinates[verb] or p[5].new~='в качестве члена'
           or p[6].kind~=6 or p[7].link>=0 or not plot_goal[p[7].new] then return end
        kind='recruited'
    elseif verb:find('^вовлекает в заговор') then kind='recruited'
    elseif verb:find('^пытается вовлечь в заговор') then kind='attempt'
    else return end
    local list=index[key(kind,p[1].new,actor,other,site)]
    if not list or #list~=1 then return end
    local e=list[1]
    if (e.first>=0)~=has_left or (e.second>=0)~=has_right then return end
    if has_left and not known_label(w,find,proper,e.first,actor,p[3].new) then return end
    if has_right and not known_label(w,find,proper,e.second,other,p[5].new) then return end
    if #p==8 then
        local who,female=participant(w,find,figure,p[2],1)
        local target=participant(w,find,figure,p[4],4)
        local alias=persona(w,find,proper,e.first,actor,p[3].new,4)
        local group,title=G.communities.caption(w,find,p[6].id,2)
        local town=find(w.world_data.sites,site)
        local where,name=G.location(town,false),proper(town)
        if not who or not target or not alias or not title or not where or not name then return end
        if title~='«'..p[6].new..'»' then return end
        p[1].new,p[2].new=e.date,who..','
        p[3].new='выдав себя за '..alias..(female and ', подчинила себе' or ', подчинил себе')
        p[4].new,p[5].new,p[6].new=target..',','члена '..group,title..','
        p[7].new,p[8].new='чтобы осуществить свои замыслы '..where,name..'.'
        return true
    end
    if kind=='friend' then
        local who,female=participant(w,find,figure,p[2],1)
        local target,woman=participant(w,find,figure,p[4],5)
        local alias=persona(w,find,proper,e.second,other,p[5].new,4)
        local town=find(w.world_data.sites,site)
        local where,name=G.location(town,false),proper(town)
        if not who or not target or not alias or not where or not name then return end
        p[1].new,p[2].new=e.date,who
        p[3].new=female and 'притворилась, что дружит с' or 'притворился, что дружит с'
        p[4].new=target..','
        p[5].new=(woman and 'которая выдавала себя за ' or 'который выдавал себя за ')..alias..
            '. '..who:match('^[^ ]+')..(female and ' хотела ' or ' хотел ')..'выведать сведения '..where
        p[6].new=name..'.'
        return true
    end
    return report_plot(p,w,find,proper,figure,e,verb,kind=='attempt')
end
function D.apply(index,p,page,w,find,proper,figure)
    if p[1].link>=0 or p[3].link>=0 or not p[2].id or not p[4].id then return end
    if p[4].kind==6 then return assume(index,p,page,w,find,proper,figure) end
    if p[4].kind==0 then
        if #p>=10 then
            if plot(index,p,page,w,find,proper,figure) then return true end
        elseif friendship(index,p,page,w,find,proper,figure) then
            return true
        end
        return named_cover(index,p,page,w,find,proper,figure)
    end
end
local function recruit(p,j,actor,site,bare)
    if #p<6 or p[2].kind~=0 or p[4].kind~=0 or p[6].kind~=1 or p[3].link>=0 or p[5].link>=0 then return end
    local left,s=disguise(p[3].new)
    local right,goal=disguise(p[5].new)
    local invite=s:match('^пытался коррумпировать *(.*)$') or s:match('^пытается склонить к сговору *(.*)$')
    local whom=invite or s:match('^коррумпирован *(.*)$') or s:match('^склоняет к сговору *(.*)$')
    if not whom or not purpose[goal] or (whom~='' and not relative[whom]) then return end
    local how=invite and 'пытается вовлечь в заговор' or 'вовлекает в заговор'
    actor(j,p[2],1)
    local ok,female=actor(j,p[4],4)
    if not ok and whom=='сосед' then
        local gender=G.chronicle.actor_form(p[4].id)
        local name=G.gloss_case(bare(p[4].new),4)
        if name and (gender==1 or gender==2) then
            p[4].new,ok,female=name,true,gender==2
        end
    end
    if ok then
        local label=relative[whom]
        p[3].new=left..how..(label and ' '..label[female and 2 or 1] or '')
        p[4].new=bare(p[4].new)..','
        p[5].new=right..purpose[goal]..site(j,p[6])
    else
        local title=({['дружественный верующий']='единоверца',['дружественный спортсмен']='товарища по спорту',
            ['друг детства']='друга детства',['отец']='отца',['мать']='мать',['любовник']='возлюбленного',
            ['согильдиец']='члена своей гильдии',['сосед']='кого-то из соседей',
            ['супруг']='супруга',['бывший супруг']='бывшего супруга'})[whom]
        if whom=='сосед' then title=relative[whom][G.chronicle.actor_form(p[4].id)] or title end
        p[3].new=left..how..(title and ' '..title or ' другого персонажа')..'. Это'
        p[4].new=bare(p[4].new)..(right=='' and '.' or ',')
        local aim=purpose[goal]
        if aim:find('^чтобы найти ') then aim=aim:gsub('^чтобы ','Цель — ')
        else aim='Замысел в том, '..aim end
        p[5].new=right:gsub(', $','. ')..aim..site(j,p[6])
    end
    for i=7,#p do
        if p[i].kind==0 and p[i-1].new:find('%.$') then actor(j,p[i],1) end
    end
    return true
end

-- Some saved pages already contain a fully translated meeting. An ordinary
-- appointment also says "получает звание". Only revisit this clause when
-- the speaker and listener are the same linked figures from the deal.
local function responding_to(p,i,leader,listener)
    local other=p[i+1].id
    if not other or other<0 or other==listener then return false end
    if other==leader then return true end
    -- A go-between can be the one who actually spoke to the target.
    for k=7,i-3 do
        if p[k].link<0 and G.trim(p[k].new):find('При встрече с$')
            and p[k+1].kind==0 and p[k+1].id==listener
            and p[k+2].kind==0 and p[k+2].id==other then return true end
    end
    return false
end
function G.old_plot_reply(p)
    if #p<10 or p[2].kind~=0 or p[3].link>=0 or p[4].kind~=0 or not p[2].id or not p[4].id
        or p[2].id<0 or p[4].id<0 or p[2].id==p[4].id then return end
    local action=G.trim(p[3].new)
    local speaker,listener
    if action=='начинает передавать' and p[5].link<0 and G.trim(p[5].new)=='часть незаконно полученных денег.' then
        speaker,listener=p[4].id,p[2].id
    elseif p[6].kind==1 and (action:find('^вовлекает в заговор') or action:find('^пытается вовлечь в заговор')) then
        local title=action:match('в заговор (.+)$')
        if (title=='согильдиец' or title=='дружественный спортсмен') and p[5].new:find('^чтобы ') then
            return p[3]
        end
        speaker,listener=p[2].id,p[4].id
    else return end
    for i=8,#p-1 do
        if p[i].link<0 and p[i-1].kind==0 and p[i-1].id==listener then
            local word=G.trim(p[i].new)
            if p[i+1].kind==6 and p[i-3].kind==0 and p[i-3].id==speaker and p[i-2].link<0 then
                local meeting=G.trim(p[i-2].new)
                if meeting=='встречается с' and word:match('^и получает звание «[^«»]+» в сообществе$') then
                    return p[i]
                end
                if (meeting=='встретился' or meeting=='проводит встречу. Собеседник —')
                    and word:find('^Инициатор встречи пользуется полномочиями на посту «') then return p[i] end
            end
            if refused[word] and p[i+1].kind==0 and p[i+2] and p[i+2].link<0 then
                local reply=G.trim(p[i+2].new)
                if (reply:find('^и отказался') or word=='доверяли' and reply:find('^и отказывается'))
                    and responding_to(p,i,speaker,listener) then return p[i] end
            end
        end
    end
end
local function meeting_case(j,person,index,actor)
    if actor(j,person,index) then return true end
    local label=G.displayed_person and G.displayed_person(person.new,index)
    if not label then return end
    person.new=label..(person.new:match('[.,]$') or '')
    return true
end
local function recruitment(p,j,quote,bare,actor,site)
    local previous=G.old_plot_reply(p)
    local active=recruit(p,j,actor,site,bare) or previous
    if previous==p[3] then
        local action,role=G.trim(previous.new):match('^(.-в заговор) (.+)$')
        local known,female=actor(j,p[4],4)
        previous.new=action..' '..relative[role][female and 2 or 1]..(known and '' or ' —')
    end
    for i,word in ipairs(p) do
        if word.link<0 then
            local s=word.new
            local left,right=p[i-1],p[i+1]
            if s:find('При встрече с$') or s:find('Собеседник —',1,true) or s:find('на встречу с$') then active=true end
            if left and left.kind==0 and right and right.kind==0 and p[i+2] and p[i+2].link<0 then
                -- legends.lua can have localized the office before the
                -- linked figures have been put into their grammatical cases.
                local tail=p[i+2].new
                local rank=tail:match('^and pulled rank as (.+) of$')
                    or tail:match('^and получил звание as (.+) of$')
                    or tail:match('^and пользуется своими полномочиями as (.+) of$')
                    or tail:match('^Инициатор встречи пользуется полномочиями на посту «(.+)» в сообществе$')
                if rank and (s=='met with' or s=='встретился' or s=='проводит встречу. Собеседник —')
                    and p[i+3] and p[i+3].kind==6 then
                    active=true
                    word.new=meeting_case(j,right,5,actor) and 'встречается с' or 'встречается с персонажем по имени'
                    s=word.new
                    right.new=bare(right.new)
                    p[i+2].new='и пользуется полномочиями на посту «'..G.legend_office(rank)..'» в сообществе'
                    quote(p[i+3],'.')
                elseif s=='встретился' and (tail:find('^and ') or outcomes[tail]) then
                    active=true
                    word.new='проводит встречу. Собеседник —'
                else
                    local response=meeting_reply(s,tail)
                    if response then
                        active=true
                        if s=='trusted' then s='доверился' end
                        p[i+2].new=response
                    end
                end
            end
            if left and left.kind==0 and right and right.kind==0 and s=='via' and p[i-2] and p[i-2].new=='начинает передавать' then
                word.new=actor(j,right,4) and 'через' or 'через посредника по имени'
            end
            if left and left.kind==0 and right and right.kind==6 then
                local position=s:match('^.-шантажировал раскрытием растраты используя должность (.+) of$')
                local office=s:match('^где последний получил звание as (.+) of$')
                    or s:match('^где последний пользуется своими полномочиями as (.+) of$')
                if position and G.terms.occupation[position] then
                    word.new=(s:find('^and ') and 'Инициатор встречи грозит' or 'где звучит угроза')..
                        ' раскрыть растрату на посту «'..G.terms.occupation[position]..'» в сообществе'
                    quote(right,'.')
                elseif office then
                    word.new='где собеседник пользуется полномочиями на посту «'..G.legend_office(office)..'» в сообществе'
                    quote(right,'.')
                elseif word==previous then
                    word.new=s:gsub('^и получает звание «','и пользуется полномочиями на посту «')
                elseif s:find('должность «',1,true) or s:find('пост «',1,true) or s:find('титул «',1,true) then
                    word.new=s:gsub('«([^«»]+)»',function(n) return '«'..G.legend_office(n)..'»' end)
                end
            end
            if active and left and left.kind==0 then
                local after=s:match('( План [^%.]+%.)$') or ''
                local response=mistakes[s:sub(1,#s-#after):match('^and, неправильно оценив ситуацию, (.+)$')]
                local mistaken=mistakes[s:match('^где последний, неправильно оценив ситуацию, (.+)$')]
                if response then word.new='Инициатор встречи неверно оценивает обстановку и '..response..after
                elseif mistaken then word.new='где собеседник неверно оценивает обстановку и '..mistaken
                elseif s=='привлек' and right and right.kind==0 and p[i+2] and p[i+2].new=='на встречу с' then
                    if actor(j,right,4) then word.new='приглашает'
                    else word.new='приглашает персонажа' quote(right) end
                elseif s=='на встречу с' and right and right.kind==0 then
                    if not actor(j,right,5) then word.new='на встречу с персонажем' quote(right,',') end
                elseif s=='проводит встречу. Собеседник —' and right and right.kind==0
                    and meeting_case(j,right,5,actor) then
                    word.new='встречается с'
                elseif s=='согласился будучи верным' and right and right.kind==0 then
                    if actor(j,right,3) then word.new='соглашается из верности'
                    else word.new='соглашается из верности персонажу' quote(right,',') end
                elseif refused[s] and right and right.kind==0 and p[i+2] and p[i+2].link<0
                    and (p[i+2].new:find('^и отказался') or p[i+2].new:find('^и отказывается')) then
                    local verb,case=table.unpack(refused[s])
                    word.new=verb
                    if not meeting_case(j,right,case,actor) then
                        word.new=verb..(case==3 and ' персонажу' or ' персонажа')
                        quote(right,right.new:match(',$'))
                    end
                elseif s=='желал мести и охотно подчинился.' then word.new='жаждет мести и охотно подчиняется.'
                elseif s=='and сыграв на симпатии апеллируя к общим верованиям' then
                    word.new='Инициатор встречи '..mistakes[s:sub(5)]
                elseif s=='and предложил месть против преследователя' then
                    word.new='Инициатор встречи предлагает отомстить за преследования. Цель мести —'
                elseif s=='где последний предложил месть против преследователя' and right and right.kind==0 then
                    word.new='где последний предложил отомстить за преследования. Цель мести —'
                elseif feelings[s] and right and right.kind==0 and p[i-2] then
                    local a,b,c=table.unpack(feelings[s])
                    local prev=p[i-2]
                    prev.new=prev.new:gsub(', несмотря на$',''):gsub('^несмотря на$','')
                    if prev.new~='' then prev.new=prev.new:gsub('%.?$','.')..' При этом' else prev.new='При этом' end
                    actor(j,left,1)
                    if actor(j,right,b) then word.new=a
                    elseif b==3 then word.new=a..' персонажу' quote(right,right.new:match('%.$'))
                    else word.new=c..'. Речь идёт о персонаже' quote(right,right.new:match('%.$')) end
                    if p[i+2] and p[i+2].new=='и усилия окружающих союзников, чтобы остановить заговор.' then
                        right.new=right.new..'.'
                        p[i+2].new='Союзники пытаются помешать заговору.'
                    end
                elseif s:find('несмотря на',1,true) or outcomes[s] then
                    word.new=reasons(s)
                    if right and right.kind==0 and (s=='не боялся' or s=='доверился' or s=='согласился из любви к') then
                        if not meeting_case(j,right,s=='не боялся' and 2 or 3,actor) then
                            word.new=word.new..(s=='не боялся' and ' персонажа' or ' персонажу')
                            quote(right)
                        end
                    end
                end
            end
        end
    end
end

local years={one='один год',two='два года',three='три года',four='четыре года',five='пять лет',six='шесть лет',
    seven='семь лет',eight='восемь лет',nine='девять лет',ten='десять лет'}
local offences={
    ['was convicted of disorderly conduct by']='за нарушение общественного порядка',
    ['was convicted as a go-between in a conspiracy to commit treason by']='за посредничество в заговоре с целью измены',
    ['was convicted as a go-between in a conspiracy to commit attempted theft by']='за посредничество в заговоре с целью кражи',
    ['was convicted as a go-between in a conspiracy to commit attempted murder by']='за посредничество в заговоре с целью убийства',
    ['was convicted as a go-between in a conspiracy to commit attempted kidnapping by']='за посредничество при попытке похищения по сговору',
}
local partial='При этом допрашиваемый рассказывает не всё.'
local testimony_tail={
    ['during interrogation.']='', ['во время допроса.']='', ['на допросе.']='',
    ['during interrogation but did not reveal everything.']=partial,
    ['во время допроса но не раскрыл все.']=partial,
    ['на допросе и сообщает лишь часть сведений.']=partial,
}
local function testimony(p,j,quote,bare,actor,dated)
    local n=#p
    local stamp,lead=dated(p[1].new)
    local plot='due to ongoing surveillance as the plot unfolded,'
    if not stamp and p[1].new:sub(-#plot)==plot then stamp=p[1].new:sub(1,-#plot-2) lead=plot end
    if stamp and lead==plot then p[1].new=stamp..' благодаря постоянному наблюдению за ходом заговора' end
    if stamp and lead=='due to ongoing surveillance on a coconspirator,' and p[2].kind==0 and p[3].new=='as the plot unfolded,' then
        p[1].new=stamp..' под постоянным наблюдением находится участник заговора —'
        p[2].new=bare(p[2].new)..'.'
        p[3].new='По мере раскрытия заговора выясняется следующее.'
    end
    if n>=7 and p[2].kind==6 and p[3].new=='due to ongoing surveillance on the contact'
        and p[4].kind==0 and p[5].new=='as the plot unfolded,' and p[6].kind==0
        and p[7].new:find('^осуждают за ') and p[1].new:find(' в сообществе$') then
        p[3].new='постоянно следили за связным по имени'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='Когда заговор раскрылся,'
        if not meeting_case(j,p[6],4,actor) then p[5].new=p[5].new..' персонажа по имени' end
    elseif p[2].kind==6 and p[3].new=='осуждает due to ongoing surveillance on the contact' and p[4].kind==0 and p[5].new=='as the plot unfolded,' then
        p[3].new='принимает во внимание результаты постоянной слежки за связным по имени'
        p[4].new=bare(p[4].new)..'.'
        p[5].new='В итоге суд осуждает'
        if not actor(j,p[6],4) then p[5].new=p[5].new..' персонажа' quote(p[6]) end
    end
    for i,word in ipairs(p) do
        if word.link<0 then
            local s=word.new
            local accusation=offences[s]
            if accusation and i>=3 and p[i-1].kind==0 and p[i+1] and p[i+1].kind==6 then
                if meeting_case(j,p[i-1],4,actor) then word.new='осудили '..accusation..'. Приговор вынес суд сообщества'
                else word.new='предстаёт перед судом. Обвинительный приговор '..accusation..' выносит суд сообщества' end
                quote(p[i+1],'.')
                if i+2<=n and p[i+2].link<0 then
                    local t=p[i+2].new
                    local tenure=years[t:match('for a term of ([a-z]+) years?%.$')]
                    if tenure then p[i+2].new='Срок заключения — '..tenure..'.'
                    elseif t=='и sentenced to death.' then p[i+2].new='Наказание — смертная казнь.' end
                end
            elseif (s=='implicated' or s=='замешан' or s=='называет в числе причастных')
                and i>=3 and p[i-1].kind==0 and p[i+1] and p[i+1].kind==0
                and p[n].link<0 and testimony_tail[p[n].new] then
                if i+2==n then word.new='на допросе называет сообщника. Это'
                else word.new='на допросе называет сообщников. Это' end
                p[n-1].new=bare(p[n-1].new)..'.'
                p[n].new=testimony_tail[p[n].new]
            end
        end
    end
end
local function assignment(p,j,shape,quote,bare,actor,site)
    local s=p[3].new
    if s=='attempted to frame' and #p==11 and p[5].new=='for treason at the behest of' and p[7].new=='by fooling'
        and p[4].kind==0 and p[6].kind==0 and p[8].kind==0 and p[10].kind==6 then
        actor(j,p[2],1)
        p[3].new=actor(j,p[4],4) and 'пытается ложно обвинить в измене' or 'пытается возвести обвинение в измене. Цель —'
        p[4].new=p[4].new..'.'
        p[5].new='Поручение даёт'
        actor(j,p[6],1)
        p[6].new=p[6].new..'.'
        p[7].new=actor(j,p[8],4) and 'Для этого пытаются обмануть' or 'Обман направлен на персонажа'
        p[9].new='и сообщество'
        quote(p[10])
        p[11].new=p[11].new:gsub('сфабрикованными доказательствами','с помощью подложных улик')
    elseif shape(p,-1,0,-1,0,-1,1) and p[5].new=='at' and s=='sabotaged the activities of' then
        p[3].new=actor(j,p[4],2) and 'срывает планы' or 'срывает планы противника. Противник —'
        p[5].new='в '..site(j,p[6])
    elseif p[4].kind==0 and s=='plotted to sabotage the activities of' and p[5] then
        if shape(p,-1,0,-1,0,-1,0,-1) and p[5].new=='approached by'
            and p[7].new=='to handle the matter directly or through another party.' then
            p[5].new='С просьбой действовать лично или через посредника обращается'
            p[6].new=p[6].new..'.'
            p[7].new=''
        elseif shape(p,-1,0,-1,0,-1,1,-1,0) and p[5].new=='at' and p[7].new=='under the influence of' then
            p[5].new='Дело происходит в '..site(j,p[6])
            p[6].new=p[6].new..'.'
            p[7].new='За замыслом стоит'
        else return end
        actor(j,p[2],1)
        p[3].new=actor(j,p[4],2) and 'замышляет сорвать планы' or 'замышляет саботаж. Цель —'
        p[4].new=bare(p[4].new)..'.'
    end
end
-- The game says A "subordinated" B. The old dictionary's reflexive
-- verb reverses their roles. Match the entire, unmasked plot only.
local function subordination(p,j,shape,quote,actor,site)
    if not shape(p,-1,0,-1,0,-1,6,-1,1) or not p[1].new:match('^В %d+ году$')
        or (not subordinates[p[3].new] and p[3].new~='subordinated')
        or (p[5].new~='в качестве члена' and p[5].new~='as a member of')
        or (not plot_goal[p[7].new] and p[7].new~='toward the fulfillment of plots and schemes in')
        or p[2].id==p[4].id then return end
    for i=2,8,2 do
        if not p[i].id or p[i].id<0 or p[i].link<0 or not p[i].new:find('[^ ]') then return end
    end
    local known,female=actor(j,p[2],1)
    p[3].new=known and (female and 'подчинила себе' or 'подчинил себе') or 'подчиняет себе'
    if actor(j,p[4],4) then p[4].new=p[4].new..','
    else
        p[3].new=p[3].new..' персонажа'
        quote(p[4],',')
    end
    p[5].new='члена сообщества'
    quote(p[6],',')
    p[7].new='чтобы осуществить свои замыслы в '..site(j,p[8])
    quote(p[8],'.')
    return true
end
-- The native text already declines the instigator after «под влиянием».
-- The recipient of the promise and the appointee are separate links.
local function promises(p,j,shape,bare,actor)
    local function recipient(w)
        if not meeting_case(j,w,3,actor) then w.new='персонажу по имени '..bare(w.new) end
        w.new=bare(w.new)
    end
    if shape(p,-1,0,0,-1,0,-1,0,-1,6) and p[1].new:find('под влиянием$')
        and p[4].new=='обещает' and p[6].new=='to give' and p[8].new=='должность в сообществе' then
        recipient(p[5])
        p[6].new='предоставить'
        recipient(p[7])
        return true
    end
    if shape(p,-1,0,-1,6,-1,0,-1,0) and p[3].new:find('^получает должность «[^»]+» в$')
        and p[5].new=='appointed by' and p[7].new=='in fulfillment of a promise to' then
        p[4].new=bare(p[4].new):gsub('ие,е$','ии')..'.'
        local gender=G.chronicle.actor_form(p[6].id)
        if gender==1 or gender==2 then
            p[5].new='Решение о назначении '..(gender==2 and 'приняла' or 'принял')
            p[6].new=bare(p[6].new)..','
            p[7].new='сдержав обещание, данное'
        else
            p[5].new='Инициатор назначения —'
            p[6].new=bare(p[6].new)..'.'
            p[7].new='Так было исполнено обещание, данное'
        end
        recipient(p[8])
        p[8].new=p[8].new..'.'
        return true
    end
end
function G.intrigue(p,j,shape,quote,bare,actor,site,dated)
    if #p<4 then return end
    if #p==8 and subordination(p,j,shape,quote,actor,site) then return end
    if (#p==9 or #p==8) and promises(p,j,shape,bare,actor) then return end
    if shape(p,-1,0,-1,0,0,-1,0,-1,0,-1,6) and p[1].new:find('под влиянием$') and p[3].new=='via'
        and p[6].new=='обещает' and p[8].new=='to give' and p[10].new=='должность в сообществе' then
        actor(j,p[2],2)
        p[3].new=meeting_case(j,p[4],2,actor) and 'и при посредничестве' or 'и через посредника по имени'
        actor(j,p[5],1)
        meeting_case(j,p[7],3,actor)
        p[7].new=bare(p[7].new)..','
        p[8].new='что'
        actor(j,p[9],1)
        p[10].new='получит должность в сообществе'
        return
    end
    recruitment(p,j,quote,bare,actor,site)
    if p[1].link>=0 then return end
    testimony(p,j,quote,bare,actor,dated)
    if p[2].kind==0 and p[3].link<0 then assignment(p,j,shape,quote,bare,actor,site) end
end
end
