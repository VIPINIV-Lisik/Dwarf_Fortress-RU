-- Translate temporary menu labels. Never rewrite a saved conversation.
return function(G)
-- The native templates combine a job in the nominative with an
-- organisation name. Keep the name as written in the world.
local roles={
    ['исполнитель']={'артиста','артистом'},['артист']={'артиста','артистом'},
    ['охотник на монстров']={'охотника на чудовищ','охотником на чудовищ'},
    ['охотник на чудовищ']={'охотника на чудовищ','охотником на чудовищ'},
    ['трактирщик']={'трактирщика','трактирщиком'},['писец']={'писца','писцом'},
    ['учёный']={'учёного','учёным'},['наёмник']={'наёмника','наёмником'},
    ['хирург']={'хирурга','хирургом'},['врач']={'врача','врачом'},
    ['костоправ']={'костоправа','костоправом'},['диагност']={'диагноста','диагностом'},
    ['стражник']={'стражника','стражником'},['разведчик']={'разведчика','разведчиком'},
    ['солдат']={'солдата','солдатом'},['гонец']={'гонца','гонцом'},
}
local job_en={performer='артист',scribe='писец',scholar='учёный',mercenary='наёмник',
    ['tavern keeper']='трактирщик',['monster slayer']='охотник на чудовищ',
    doctor='врач',surgeon='хирург',diagnostician='диагност',['bone doctor']='костоправ',
    guard='стражник',scout='разведчик',soldier='солдат',messenger='гонец'}
local function service(s,ask,short)
    local title,company=s:match('^(.-) for (.+)$')
    if not title then return end
    local role=G.lower(title)
    role=job_en[role] or role
    local job=roles[role]
    local group='«'..company:gsub('^[Tt]he ','')..'»'
    if not job then
        if ask then return 'Предложить свои услуги — '..role..' ('..group..')' end
        return 'Возьмёте меня на службу? Моя профессия — '..role..' ('..group..').'
    end
    if ask then return 'Попросить должность '..job[1]..' в организации '..group end
    if short then return 'В '..group..' нужен '..role..'? Примете меня?' end
    return 'Хочу служить '..job[2]..' в организации '..group..'. Примете меня?'
end
local function topic(s,kind)
    local text=G.clean(s)
    if kind==210 then
        local msg=text:match('^Попросить о назначении (.+)$') or text:match('^Ask to be made a (.+)$')
        if msg then return service(msg,true) or text end
    end
    local who,where=text:match("^Распространить слухи о (.-)'s присутствие in (.+)$")
    if not who then who,where=text:match("^Spread rumor of (.-)'s presence in (.+)$") end
    if who then
        return 'Пустить слух, что '..who..' сейчас в местности «'..where..'»'
    end
    text=text:gsub('^Распространить слухи о похищении (.+)$','Передать слух о похищении (жертва — %1)')
    text=text:gsub('^Спросить о себя$','Узнать, что обо мне говорят')
    text=text:gsub('^Ask about yourself$','Узнать, что обо мне говорят')
    text=text:gsub('^Узнать, где [Tt]he ','Узнать, где '):gsub('^Узнать, где an? ','Узнать, где ')
    text=text:gsub('^Узнать, где находится the ','Узнать, где находится ')
    text=text:gsub('^Узнать путь в (.+)$','Как добраться до места «%1»?')
    text=text:gsub('^Ask for directions to (.+)$','Как добраться до места «%1»?')
    text=text:gsub('^Ask for the whereabouts of the ','Узнать, где ')
    text=text:gsub('^Ask for the whereabouts of ','Узнать, где ')
    if kind==170 then
        text=text:gsub('^Спросить об? ','Узнать, чем славится '):gsub('^Ask about ','Узнать, чем славится ')
        text=text:gsub('^Тема разговора — ','Узнать, чем славится ')
        text=text:gsub('^Узнать, чем славится the ','Узнать, чем славится ')
    end
    if kind==80 or text:find('^Попросить проводить до the ') then
        text=text:gsub('^Попросить проводить до ','Проводите меня туда, где ')
        text=text:gsub('^Проводите меня туда, где the ','Проводите меня туда, где ')
    elseif kind==79 then
        text=text:gsub('^Попросить проводить до (.+)$','Проводите меня до места «%1»')
    end
    text=text:gsub('^Ask about the ','Тема разговора — '):gsub('^Ask about ','Тема разговора — ')
    text=text:gsub('^Спросить об? the (.+)$','Тема разговора — %1')
    text=text:gsub('^Обсудить the ','Обсудить событие — ')
    text=text:gsub('^Discuss the ','Обсудить событие — ')
    text=text:gsub('^Talk about the ','Тема разговора — ')
    text=text:gsub('^The (.+)$',G.cap)
    return text
end
-- A remark between bystanders names the addressee inside the speaker
-- label. Keep the two proper names intact, even when both bear titles.
local peoples={['гоблин']=true,['дварф']=true,['эльф']=true,['человек']=true,['кобольд']=true}
local function participant(s)
    s=s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if s=='You' or s=='you' then return 'вы' end
    local race,job,name=s:match('^([^ ]+) ([^ ]+) (.+)$')
    if race and peoples[race] and G.lower(job)==job and G.uncap(name)~=name then
        local role=G.d.office[job] or job
        if not role:find('[a-zA-Z ]') then return race..'-'..role..' '..name end
    end
    return s
end
local spoken
local function embedded(words)
    if not words:find('[A-Za-z]') then return words end
    if not spoken then
        local f=assert(io.open('df-ru/adaptation/say.tsv','rb'))
        spoken={}
        for line in f:lines() do
            local from,to=line:gsub('\r$',''):match('^([^\t]+)\t(.+)$')
            if from then spoken[from]=to end
        end
        f:close()
    end
    local original=G.clean(words)
    if spoken[original] then return spoken[original] end
    -- A greeting, a warning and a response can be one record. Try the
    -- longest complete line first, preserving every unmatched segment.
    local parts={}
    local start=1
    while start<=#original do
        local left,right=original:find('[.!?]+ +',start)
        parts[#parts+1]=original:sub(start,right and right-1 or -1)
        if not right then break end
        start=right+1
    end
    local out={}
    local i=1
    while i<=#parts do
        local ru,stop
        for j=math.min(i+3,#parts),i,-1 do
            ru=spoken[table.concat(parts,' ',i,j)]
            if ru then stop=j break end
        end
        out[#out+1]=ru or parts[i]
        i=(stop or i)+1
    end
    return table.concat(out,' ')
end
local function heard(speaker,words,short)
    words=embedded(words)
    local who,to=speaker:match('^(.+) %(к (.+)%)$')
    if not who then who,to=speaker:match('^(.+) %(to (.+)%)$') end
    if who then
        local addr=participant(to)
        speaker=G.cap(participant(who))..(short and ' > '..G.cap(addr) or ' (кому — '..addr..')')
    end
    local joke=words:match('^Так вот, (.+)$') or words:match('^So, the (.+)$')
    if joke then
        joke=joke:gsub(' and the ',' и '):gsub(' and a ',' и '):gsub(' and an ',' и '):gsub(' and ',' и ')
        words='Так вот, '..joke
    end
    local name,ending=words:match('^Приветствую ([^,.!?:]+)([.!?].*)$')
    if name and G.uncap(name)~=name then words='Приветствую, '..name..ending end
    return speaker,words
end
local function report(s,short)
    if G.adventure_strike and (s:find('^Вы ') or s:find('^You ')) then
        local hit=G.adventure_strike(s,short)
        if hit then return hit end
    end
    local speaker,words=s:match('^(.-):[ \t\r\n]*(.*)$')
    if words then
        local role,speech=heard(speaker,words,short)
        if role~=speaker or speech~=words then
            speaker,words=role,speech
            s=speaker..': '..words
        end
        local msg=words:match('^Хочу стать (.-)%.[ \t\r\n]*Вы меня примете%?$')
            or words:match('^I wish to become a (.-)%.[ \t\r\n]*Will you have me%?$')
        if msg then
            local request=service(msg,false,short)
            if request then
                return G.cap(speaker:gsub('^You$','Вы'):gsub('^The ',''))..': '..request
            end
        end
    end
    if G.inventory_report then
        local text=G.inventory_report(s,short)
        if text then return text end
    end
    if G.translate_report then
        local text=G.translate_report(s)
        if text then return text end
    end
    s=s:gsub('^You:','Вы:'):gsub('^You say:','Вы:'):gsub('^You shout:','Вы кричите:')
    s=s:gsub('^The ([^:]+):',function(speaker) return G.cap(speaker)..':' end)
    s=s:gsub('^An? ([^:]+):',function(speaker) return G.cap(speaker)..':' end)
    s=s:gsub('^You: ','Вы: '):gsub('^Someone:','Кто-то:')
    s=s:gsub('^Somebody:','Кто-то:'):gsub('^Unknown:','Незнакомый голос:')
    s=s:gsub('^A voice:','Голос:'):gsub('^A distant voice:','Голос издали:')
    s=s:gsub('^You ','Вы ')
    s=s:gsub('^Некоторые дети начинаете ','Некоторые дети начинают '):gsub('^Исполнители начинаете ','Исполнители начинают ')
    s=s:gsub('^Some children begin ','Несколько детей начинают '):gsub('^The performers begin ','Исполнители начинают ')
    s=s:gsub(' begins playing make believe%.$',' начинает играть понарошку.')
    s=s:gsub(' playing make believe%.$',' играть понарошку.')
    s=s:gsub(' начинает играют в выдуманные миры%.$',' начинает играть понарошку.')
    s=s:gsub(' начинают играют в выдуманные миры%.$',' начинают играть понарошку.')
    s=s:gsub(' начинает играют с ',' начинает играть с '):gsub(' начинают играют с ',' начинают играть с ')
    local left,title=s:match('^(.-) the story of (.-)%.$')
    if not left then left,title=s:match('^(.-) историю про (.-)%.$') end
    if left and title and G.event_title then
        local ru=G.event_title(title,short)
        if not ru:find('[A-Za-z]') then
            left=left:gsub('^Вы begin','Вы начинаете'):gsub('^Вы finish','Вы заканчиваете')
            return left..' рассказ «'..ru:gsub('«','"'):gsub('»','"')..'».'
        end
    end
    s=s:gsub('^Вы начинаете импровизированное чтение произведения (.-)%.$','Вы с ходу читаете произведение «%1».')
    s=s:gsub('^Вы заканчиваете импровизированное чтение произведения (.-)%.$','Вы заканчиваете чтение произведения «%1».')
    s=s:gsub('^Вы прерываете импровизированное чтение произведения (.-)%.$','Вы прерываете чтение произведения «%1».')
    s=s:gsub('^Вы начинаете импровизированная декламация произведения ','Вы с ходу читаете произведение ')
    s=s:gsub('^Вы начинаете импровизированное чтение произведения ','Вы с ходу читаете произведение ')
    s=s:gsub('^Вы начинаете декламация ','Вы начинаете читать ')
    s=s:gsub('^Вы начинаете исполнение произведения ','Вы начинаете исполнять произведение ')
    if s:find('^The ') or s:find('^An? ') then
        s=G.cap((s:gsub('^The ',''):gsub('^An? ','')))
    end
    return s
end
local memo={}
local function previews(v,kind)
    local n=#v
    if n==0 then memo[kind]=nil return end
    local endrow=v[n-1]
    local final_id=(endrow and endrow.parent) and endrow.parent.id or -1
    local seen=memo[kind]
    if seen and seen.n==n and final_id==seen.id and endrow and seen.last==endrow.str and seen.head==v[0].str then return end
    local low=math.max(0,n-140)
    local i=low
    while i<n do
        local row=v[i]
        local j=i+1
        if row and row.parent then
            local raw=row.parent.text
            local id=row.parent.id
            while j<n and v[j] and v[j].parent and v[j].parent.id==id do j=j+1 end
            if raw and #raw<=3000 and (raw:find('[A-Za-z]') or raw:find(': Приветствую ',1,true) or raw:find(' (к ',1,true)
                or raw:find(' начинаете ',1,true) or raw:find(' играют ',1,true) or raw:find('^Вы промахиваетесь по ')) and (i==0 or not v[i-1].parent or v[i-1].parent.id~=id) then
                local value=report(raw,false)
                if value~=raw then
                    local max_width=kind=='upper' and 96 or 80
                    local width=0
                    for k=i,j-1 do width=math.max(width,#v[k].str) end
                    if width<12 then width=math.min(math.max(#raw,24),max_width) end
                    if j==i+1 and #value<=max_width then width=math.max(width,#value) end
                    local lines=G.wrap(value,width)
                    if #lines>j-i then lines=G.wrap(report(raw,true),width) end
                    if #lines<=j-i then
                        for k=i,j-1 do
                            local ru=lines[k-i+1] or ' '
                            if v[k].str~=ru then v[k].str=ru end
                        end
                    elseif raw:find('^You ') then
                        local first=row.str
                        if #first==0 then first=raw end
                        row.str=first:gsub('^You ','Вы ')
                    end
                end
            end
        elseif row and row.str then
            local text=report(row.str,false)
            if text~=row.str then row.str=text end
        end
        i=j
    end
    memo[kind]={n=n,id=final_id,last=endrow and endrow.str,head=v[0].str}
end
local subjects={
    [210]='должность, служба, наняться, вступить, работа',
    [17]='слух, событие, происшествие, рассказать',
    [172]='чувства, эмоции, самочувствие',
    [11]='беды, проблемы, неприятности',
    [76]='дорога, направление, путь, где',
    [169]='репутация, слава, кто',
    [115]='правитель, власть, оккупация',
    [2]='торговля, обмен, сделка, долги, купить, продать',
    [94]='обменять, обмен, дать, взять, показать, предложить',
    [88]='услуга, просьба, требование, приказ',
    [225]='расследование, допрос',
    [3]='спутник, присоединиться, группа',
    [104]='владение, притязания, группа',
    [124]='соседи, город, деревня, торговые партнёры',
    [4]='окрестности, места',
    [196]='выразить, чувства, эмоции',
    [197]='убеждения, ценности, взгляды',
    [143]='погода',[144]='природа',[231]='комплимент, лесть',
    [232]='успокоить, утешить, спокойствие',[233]='шутка, юмор',
    [10]='обвинение, ночь, чудовище',[8]='профессия, работа, занятие, ремесло',
    [7]='семья, родня, родственники',[102]='хвастовство, расправа, убийство',
    [5]='до свидания, прощай, закончить, выйти',[21]='сменить, тема, назад',
    [32]='приключение, спутник',[33]='проводник, место, дорога',[180]='выступление, развлечь',
    [226]='хозяин, начальник',[227]='замысел, заговор, план',
    [77]='место, дорога, путь',[78]='местонахождение, где, имя',
    [79]='проводник, место, дорога',[80]='проводник, имя, где',
    [170]='репутация, имя, слава',
}
local function fold(s) return (G.lower(s):gsub('ё','е')) end
local function readbox(b)
    local rows={}
    for i,r in ipairs(b.text) do
        if not r then return '' end
        rows[#rows+1]=r.value
    end
    return G.clean(table.concat(rows,' '))
end
local function option(raw,kind,which,level)
    if kind==198 and G.belief then
        local phrase,keys,more=G.belief(raw,which,level)
        if phrase then return phrase,keys,more end
    end
    local text=topic(raw,kind)
    local keys=subjects[kind]
    if kind==13 then
        if text:find('слух о похищении',1,true) then keys='слух, похищение, жертва'
        elseif text:find('Пустить слух, что ',1,true) then keys='слух, присутствие, место' end
    end
    return text,keys
end
local function score(q,title,keys,extra)
    local points=0
    local function scan(s,base)
        if not s then return end
        local norm=fold(s)
        if norm==q then points=math.max(points,base+3)
        elseif norm:find(q,1,true) then
            local hit=(' '..norm:gsub('[ \t\r\n,%.%(%)%?«»]',' ')..' '):find(' '..q..' ',1,true)
            if hit then points=math.max(points,base+2)
            elseif (' '..norm):find(' '..q,1,true) then points=math.max(points,base+1)
            else points=math.max(points,base) end
        end
    end
    scan(keys,7)
    scan(title,4)
    scan(extra,1)
    return points
end
-- Use the native menu's pointers as indivisible entries. Never reconstruct
-- a choice from its text or carry references across input events.
local function sort_choices(c,rows,query)
    local indexed={}
    local list=c.conv_choice_info
    local used={}
    for i=0,#list-1 do
        local info=list[i]
        if not info or used[info.orig_index] then return end
        local row=rows[i+1]
        local rank=score(query,row.title,row.keys,row.also)
        used[info.orig_index]=true
        indexed[i+1]={info=info,rank=rank,original=info.orig_index}
    end
    table.sort(indexed,function(a,b)
        if a.rank==b.rank then return a.original<b.original end
        return a.rank>b.rank
    end)
    for i,row in ipairs(indexed) do
        row.info.ranking=row.rank*1000000
        if list[i-1].orig_index~=row.original then list[i-1]=row.info end
    end
    c.choice_scroll_position=0
end
local filter
local function choice(setbox)
    local a=df.global.game.main_interface.adventure
    local c=a.conversation
    if c.open then
        local list=c.conv_choice_info
        local q=c.conv_string_filter
        local russian=q:find('[\128-\255]') and #G.trim(q)>0
        local rerank=russian and not c.selecting_tact and #list>0 and
            (not filter or filter.q~=q or filter.n~=#list or filter.top~=list[0].orig_index
            or filter.label~=readbox(list[0].title) or filter.rank~=list[0].ranking)
        local pos=math.max(0,c.choice_scroll_position)
        local _,height=dfhack.screen.getWindowSize()
        local offset=0
        local rows={}
        for i,info in ipairs(list) do
            -- Scroll units are individual screen lines, including a search
            -- hint and a separator for each option. Rich titles can wrap.
            local n=#info.title.text
            if not rerank and offset>pos+height then break end
            if rerank or offset+n+2>=pos then
                local raw=readbox(info.title)
                local k=info.choice
                local text,keys,more=option(raw,k.type,k.variable1,k.variable2)
                if text~=raw and text~='' and n>0 then
                    setbox(info.title,text,80)
                    n=#info.title.text
                end
                if rerank then
                    local also={more or ''}
                    for _,v in ipairs(info.keywords) do also[#also+1]=v.value end
                    rows[i+1]={title=text,keys=keys,also=table.concat(also,' ')}
                end
            end
            offset=offset+n+2
        end
        if rerank then
            sort_choices(c,rows,fold(G.trim(q)))
            filter={q=q,n=#list,top=list[0].orig_index,label=readbox(list[0].title),rank=list[0].ranking}
        elseif not russian then filter=nil end
        previews(c.adv_announcement,'dialogue')
    else filter=nil end
    local m=a.announcements
    if m.open then previews(m.adv_announcement,'journal') end
end
-- The native renderer gives translated keywords the width of the English
-- source. Repaint just the affected lines, retaining the native shortcuts.
local hint='Поиск  —  '
local attitudes={['Нейтральное отношение']='нейтральное',['Доброжелательное отношение']='доброжелательное',
    ['Неприязненное отношение']='неприязненное'}
local contextual={['Анимационная']='оживление',['Пустой']='опустошённость',['Изолированные']='чувство изоляции',
    ['Содержание']='удовлетворённость',['Свободный']='чувство свободы',['Нейтрально']='спокойствие'}
local function mood(s)
    local attitude,emotion=s:match('^К вам: (.-), (.+)$')
    if not emotion then return end
    local base=attitudes[attitude]
    local start=base and 'Отношение к вам — '..base or attitude
    return start..'. Настрой — '..(contextual[emotion] or G.lower(emotion))
end
-- DF clips the title *after* the person's name. Keep the spelling used by
-- the game and reconstruct only the epithet, from this option's own figure.
local function interlocutor(old,name,sex)
    if not name or not name.has_name or (name.nickname or '')~='' then return end
    local shown=old:match('^Разговор — (.+)%.%.%.$') or old:match('^Заговорить с (.+)%.%.%.$')
    if not shown or shown:find('[«»"]') then return end
    local person,stub=shown:match('^(.+) —(.*)$')
    if not person or #person>43 then return end
    local words={[0]=-1,[1]=-1}
    for k=2,6 do words[k]=name.words[k] end
    local title
    if words[5]>=0 then
        title=G.generated_name{has_name=true,words=words,parts_of_speech=name.parts_of_speech}
    elseif words[2]>=0 and words[3]<0 and words[4]<0 and words[6]<0 and (sex==0 or sex==1) then
        -- A personal epithet can consist of a single adjective ("the Safe").
        -- Use this figure's own form, never a guess from the surname.
        local root=G.name_roots[words[2]+1]
        local base=({[2]=7,[6]=11,[7]=11})[name.parts_of_speech[2]]
        local adj=root and base and root[base+(sex==0 and 1 or 0)]
        if adj and adj~='' then title=G.cap(adj) end
    end
    stub=G.trim(stub)
    if not title or #title>43 or G.lower(title:sub(1,#stub))~=G.lower(stub) then return end
    return person,title
end
local function conversation_list(c,w,h,text,paint)
    local x=math.floor(w/2)-21
    local list=c.select_option
    local start=c.select_scroll_position
    if start<0 or start>=#list then return end
    for y=h-8,math.max(7,h-53),-3 do
        if text(x-8,y,26)=='Выберите, с кем заговорить' then
            for row=y+3,h-8,3 do
                if start>=#list then break end
                local opt=list[start]
                start=start+1
                local old=text(x,row,45):gsub(' +$','')
                if old:find('%.%.%.$') and text(x-2,row,2):match('^[a-z] $')
                    and df.adventure_option_talk_new_conversationst:is_instance(opt) then
                    local obj=opt.unit_id>=0 and df.unit.find(opt.unit_id)
                        or opt.hfid>=0 and df.historical_figure.find(opt.hfid)
                    local first,second=interlocutor(old,obj and obj.name,obj and obj.sex)
                    if first and G.trim(text(x,row+1,44))=='' then
                        local pen=dfhack.screen.readTile(x,row,false)
                        paint(x,row,old,first)
                        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,row+1,second,false)
                    end
                end
            end
            return
        end
    end
end
local function dialogue_draw(c,w,h,text,paint)
    if w<110 or h<49 then return end
    if c.selecting_conversation then return conversation_list(c,w,h,text,paint) end
    local left=math.floor(w/2)-49
    for row=5,19 do
        if text(left,row,7)=='К вам: ' then
            local old=G.trim(text(left,row,96))
            local new=mood(old)
            if new and #new<=96 then paint(left,row,old,new) end
        end
    end
    if c.selecting_tact then return end
    local x=math.floor(w/2)-41
    local list=c.conv_choice_info
    local total=0
    for _,info in ipairs(list) do
        total=total+#info.title.text+2
        if total>=h then break end
    end
    local top=math.max(25,h-5-total)
    local y=top-c.choice_scroll_position
    local screen=dfhack.screen
    for _,info in ipairs(list) do
        if y>h-6 then break end
        local n=#info.title.text
        local row=y+n
        if row>=top-1 and row<=h-6 and text(x,row,#hint)==hint then
            local k=info.choice
            local _,keys=option(readbox(info.title),k.type,k.variable1,k.variable2)
            if keys then
                local old=G.trim(text(x+#hint,row,80-#hint))
                local pen=screen.readTile(x+#hint,row,false)
                local color=pen and pen.fg or 2
                if color==0 or old=='' then color=2 end
                local str=keys..string.rep(' ',math.max(0,#old-#keys))
                screen.paintString({fg=color,bold=true,bg=pen and pen.bg or 0},x+#hint,row,str,false)
            end
            if k.type==13 or k.type==77 or k.type==78 or k.type==79 or k.type==80 or k.type==170 or k.type==198 or k.type==210 then
                for j,v in ipairs(info.title.text) do
                    local line=y+j
                    if line>=top-1 and line<h-6 and #v.value>0 and #v.value<=80 then
                        paint(x,line,G.trim(text(x,line,80)),v.value)
                    end
                end
            end
        end
        y=row+2
    end
end
G.dialogue_draw=dialogue_draw
return {embedded_speech=embedded,dialogue=choice,topic=topic,announcement=report,previews=previews,
    preview_clear=function() memo={} filter=nil end,choice_option=option,
    dialogue_draw=dialogue_draw,interlocutor=interlocutor,choice_score=score,dialogue_mood=mood,service_request=service}
end
