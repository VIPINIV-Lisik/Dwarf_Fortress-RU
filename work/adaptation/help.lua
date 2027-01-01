-- Display only. The game positions the words before translating the long
-- bracket key names. Shorten key labels first, keeping the live bindings.
return function(G)
-- Only touch the exposed part of a menu when a first-use panel is open.
-- The exact text and the bottom button identify the live panel, including
-- the frame in which DF has just changed focus behind it.
local popup_titles={inventory='Перед вами инвентарь.',movement='Здесь можно выбрать походку',
    sleep='Здесь можно поспать',perform='В меню выступлений можно прочесть стихи',
    wrestle='Здесь можно схватить противника'}
function G.popup_limit(w,h,text,kind)
    if w<144 or h<55 then return end
    local left=w-93
    local start=text(left,11,43):find(popup_titles[kind],1,true)
    if not start then return end
    local x=left+start-1
    for y=22,math.min(34,h-2) do
        if text(x+23,y,13):find('Хорошо',1,true) then return y+1,x-2 end
    end
end
-- The menu is still printed behind these transient instructions. Preserve
-- the live text box and key bindings. Blank only leftover menu characters
-- within the known plain text area of this particular tutorial.
function G.popup_text(panel,w,h,text,paint)
    if not panel.open or panel.context~=59 then return end
    local bottom,edge=G.popup_limit(w,h,text,'movement')
    if not bottom then return end
    local box=panel.text[0]
    if box.current_width~=57 or #box.word==0 then return end
    local x=edge+2
    local lines={}
    for _,word in ipairs(box.word) do
        if word.str~='' then
            local y=11+word.py
            if word.link_index>=0 or word.px~=0 or y<11 or y>=bottom-7 or #word.str>57 or lines[y] then return end
            if text(x,y,math.min(4,#word.str))~=word.str:sub(1,4) then return end
            lines[y]=word.str
        end
    end
    for y,v in pairs(lines) do
        local row=text(x,y,57)
        if row:gsub(' +$','')~=v then paint(x,y,row,v) end
        local speed=math.floor(w/2)-15
        local n=x-speed
        if n>1 and n<18 then
            local tail=text(speed,y,n)
            if tail:sub(1,math.min(8,n))==('Скорость'):sub(1,math.min(8,n)) then
                paint(speed,y,tail,(' '):rep(n))
            end
        end
    end
end
local saved={}
local lastctx=nil
local keys={Leftbracket='[',Rightbracket=']',Backslash='\\',LeftBracket='[',RightBracket=']'}
-- The two commanders are inserted as English noun phrases, in a single
-- tutorial paragraph. Keep the saved spelling and all later lines intact.
local people={['гоблин']=true,['дварф']=true,['эльф']=true,['человек']=true,
    ['горлак']=true,['кобольд']=true}
local function siege_opening(s)
    s=G.clean(s):gsub('^The peaceful town of ','Мирный город ')
        :gsub(' is threatened! The forces of ',' в опасности! Войска ')
        :gsub(' are on the march%. ',' выступили в поход. ')
        :gsub(' Commanded by ',' Под командованием: '):gsub(', they$',', они')
    local city,army,commander=s:match('^(Мирный город .- в опасности! Войска )(.+) выступили в поход%. Под командованием: (.+), они$')
    if not city then return end
    local function person(raw,index)
        local creature,proper=raw:match('^the ([^ ]+ое чудище) (.+)$')
        if not creature then creature,proper=raw:match('^the ([^ ]+ое исчадие) (.+)$') end
        if creature and not creature:find('[a-zA-Z]') then
            return G.creature_form(creature,index)..' '..proper
        end
        local noun,name=raw:match('^the ([^ ]+) (.+)$')
        if not noun then noun,name=raw:match('^([^ ]+) (.+)$') end
        if noun and not people[noun] and G.report_actor and noun:find('^[a-z]+$') then
            noun=G.report_actor(noun)
        end
        if people[noun] then return G.inflect(noun,index)..' '..name end
        if not raw:find('^the ') then return raw end
    end
    local leader,general=person(army,2),person(commander,1)
    if leader and general then
        -- Each empty word leaves a visible space in a DF text box.
        local lead='Ими командует '
        if army:find('^the ') and commander:find('^the ') then lead='Во главе армии стоит '
        elseif army:find('^the ') or commander:find('^the ') then lead='Во главе — ' end
        return city..leader..' выступили в поход. '..lead..general..'. Они'
    end
end
-- DF inserts the same possessor twice. The Russian reflexive belongs to
-- «имя», regardless of the creature's gender or the spelling of its name.
local function vault(s)
    local raw=s:gsub('^Legends speak of ','В легендах говорится о '):gsub(' vault, ',' убежище, ')
        :gsub(' сокровищницу, ',' убежище, '):gsub(', где ',', where ')
        :gsub(' wrested ',' смогли вырвать '):gsub(' power from the Underworld by invoking ',' силу у Преисподней, произнеся ')
        :gsub(' силу у Подземного мира, призвав ',' силу у Преисподней, произнеся ')
        :gsub(' true name%.$',' истинное имя.')
    local kind,site,who,one,two=raw:match('^В легендах говорится о (.-) убежище, (.-), where (.-) смогли вырвать ([^ ]+) силу у Преисподней, произнеся ([^ ]+) истинное имя%.$')
    local ancient=kind=='an ancient' or kind=='древнем'
    if not ancient and kind~='a' and kind~='an' then return end
    if not site or site=='' or who=='' or one~=two or not ({his=true,her=true,its=true,their=true,['его']=true,['её']=true,['их']=true})[one] then return end
    who=who:gsub('^[Tt]he ','')
    local actor=G.encounters.actor(who,1)
    if actor and who:find('[a-zA-Z]') then
        who=actor
    elseif G.gear_species then
        -- A species can precede a generated personal name. Translate that
        -- prefix only, keeping the spelling of the name and any epithet.
        local kind,name=who:match('^([a-z][a-z %-]-) ([A-ZА-ЯЁ].*)$')
        local species=kind and G.gear_species(kind)
        if species then who=species..' '..name end
    end
    if site:sub(1,1)~='«' then site='«'..site..'»' end
    return 'В легендах упоминается '..(ancient and 'древнее ' or '')..'убежище '..site..'. Там '..who..' обретает силу Преисподней, произнеся своё истинное имя.'
end
-- DF can translate each of the four fixed fragments separately. The
-- town and the leader's personal name are literal inserts, not items.
local function bandit_opening(s,box)
    local body=s:match('^Жители поселения (.+)$') or s:match('^The citizens of (.+)$')
    if not body then return end
    local site,gang=body:match('^(.+) страдают от набегов разбойников%. +Шайка (.+)$')
    if not site then site,gang=body:match('^(.+) are plagued by bandits%. +The gang (.+)$') end
    if not site or site:find('[.?!]') then return end
    local leader=gang:match('^led by (.+)$') or gang:match('^под предводительством (.+)$')
    if not leader then return end
    local who,rest=leader:match('^(.-) даже прислала сюда своих людей, чтобы те не давали горожанам покоя%.(.*)$')
    if not who then
        who,rest=leader:match('^(.-) has even sent some troublemakers to harass people right here in town%.(.*)$')
    end
    if not who or rest~='' and not rest:find('^ +') then return end
    local raw,article=who:gsub('^the ','')
    local kind,name=raw:match('^([^ ]+) (.+)$')
    if not kind or name:find('[.?!]') or G.uncap(name)==name then return end
    if not people[kind] and G.report_actor and G.lower(kind)==kind then kind=G.report_actor(kind) end
    if not people[kind] then return end
    local intro='Жители поселения '..site..' страдают от набегов разбойников. '
    -- Without the English article a preallocated box has one fewer word.
    local sent=box and article==0 and 'людей' or 'своих людей'
    return intro..'Их главарь — '..kind..' '..name..'. Шайка даже прислала сюда '..sent
        ..', чтобы те не давали горожанам покоя.',rest
end
-- Only complete DF sentences count as an opening. A name supplied by
-- the world generator stays outside the table and keeps its spelling.
local openings=G.d.adventure_intro or {}
local opening_heads={}
for line in pairs(openings) do opening_heads[line:match('^[^ ]+')]=true end
local local_info='is from here and might have some local information.'
local function opening_tail(s)
    local lead=s:match('^( *)')
    local body=G.clean(s)
    local changed=false
    local out={}
    local pos=1
    while pos<=#body do
        local stop=body:find('[.!?]',pos)
        if not stop then out[#out+1]=body:sub(pos) break end
        local sentence=body:sub(pos,stop)
        local phrase=openings[sentence]
        if not phrase and opening_heads[sentence:match('^[^ ]+')] then
            -- The equipment and siege warnings span two or three sentences.
            local last=stop
            for _=1,2 do
                last=body:find('[.!?]',last+1)
                if not last then break end
                phrase=openings[body:sub(pos,last)]
                if phrase then stop=last break end
            end
        end
        if not phrase and sentence:sub(-#local_info-1)==' '..local_info and openings[local_info] then
            local name=sentence:sub(1,-#local_info-2)
            if G.cap(name)==name and not name:find('[«»"%[%]]') then
                phrase=name..' '..openings[local_info]
            end
        end
        if phrase then changed=true end
        out[#out+1]=phrase or sentence
        pos=stop+1
        if body:sub(pos,pos)==' ' then pos=pos+1 end
    end
    if changed then return lead..table.concat(out,' ') end
end
-- The final quote can be a separate literal on the Chosen route. Only
-- convert matching boundaries after checking all parts of the message.
local guidance=G.d.adventure_guidance or {}
local needs={}
for key,ru in pairs(guidance) do
    if key:find('^in need of ') or key=='in a state' then
        needs[key]=ru
        needs[ru]=ru
    end
end
local function take(s,key,tail)
    local ru=guidance[key]
    if not ru then return end
    for _,form in ipairs{key,ru} do
        -- DF doubles spaces after a period. Match whitespace only in
        -- the fixed text, leaving spaces inside a generated name intact.
        local patt=form:gsub('([%^%$%(%)%%%.%[%]%*%+%-%?])','%%%1'):gsub(' ','[ \t\r\n]+')
        local a,b=s:find(tail and patt..'$' or '^'..patt)
        if a then return G.trim(tail and s:sub(1,a-1) or s:sub(b+1)) end
    end
end
local near='"You are close. Follow your senses to the entrance.'
local chosen='But my chosen, you are'
local warning="! See to yourself before you face what's ahead."
local snow='Remember that ice and snow can be heated by a campfire.'
local function counsel(s)
    local rest=take(s,near)
    if not rest or rest:sub(-1)~='"' then return end
    rest=G.trim(rest:sub(1,-2))
    local first=guidance[near]:sub(2)
    if rest=='' then return first end
    local body=take(rest,chosen)
    if not body then return end
    local before=take(body,snow,true)
    local need=needs[take(before or body,warning,true)]
    if not need then return end
    return first..' '..guidance[chosen]..' '..need..guidance[warning]..(before and ' '..guidance[snow] or '')
end
local journey='The journey is long. Be sure to travel to'
local walk=', rather than walking leisurely."'
local deity="Why wasn't"
local jealous=', a jealous deity, consulted first?'
local function oracle(s)
    local text=G.clean(s)
    if guidance[text] and text:find('^".+"$') then return guidance[text] end
    if text:sub(1,1)=='"' then
        local full=counsel(text)
        if full then return '«'..full:gsub('%.$','».') end
        local rest=take(s:sub(2),journey)
        if rest then
            local site=take(rest,walk,true)
            if site and site~='' and not site:find('["%[%]]') then
                return '«'..guidance[journey]..' '..site..guidance[walk]:gsub('%."$','».')
            end
        end
    else
        local rest=take(s,deity)
        if rest then
            local name=take(rest,jealous,true)
            if name and name~='' and not name:find('["%[%]]') then
                return guidance[deity]..' '..name..guidance[jealous]
            end
        end
    end
end
function G.journey_intro(s)
    if s:find('^"') or s:find("^Why wasn't ") or (s:find('^Почему вы сперва не узнали, ') and s:find('consulted first?',1,true)) then
        local message=oracle(s)
        if message then return message end
    end
    if s:find('^Жители поселения ') or s:find('^The citizens of ') then
        local label,rest=bandit_opening(s)
        if label then
            return label..(opening_tail(rest) or rest)
        end
    elseif s:find('^В легендах говорится о ') or s:find('^Legends speak of ') then
        local prefix,rest=s:match('^(.- истинное имя%.)(.*)$')
        if not prefix then prefix,rest=s:match('^(.- true name%.)(.*)$') end
        if not prefix then return end
        local dest=vault(prefix)
        if dest then
            if G.clean(rest)=='The location of this place is well-known, but none have penetrated its secrets. If the true name of the monster can be uncovered, you might be able to end this terror forever.' then
                rest=' Многие знают дорогу в это место, но ещё никому не удалось раскрыть его тайны. Узнайте истинное имя чудовища, и, быть может, вы навсегда избавите эти земли от ужаса.'
            end
            return dest..rest
        end
    elseif s:find('^Мирный город ') or s:find('^The peaceful town of ') then
        local start,rest=s:match('^(.-, они)( .+)$')
        if not start then start,rest=s:match('^(.-, they)( .+)$') end
        if not start or not (rest:find('^ +никого не пощадят%.') or rest:find('^ +will have no mercy%.')) then return end
        local label=siege_opening(start)
        if label then
            local tail=opening_tail(rest) or rest
            return label..tail:gsub('^ +will have no mercy%.',' никого не пощадят.')
        end
    elseif opening_heads[s:match('^[^ ]+')] or s:find('^Ну вот, вы собрали ') or s:find('^Вот вы и собрали ')
        or s:find(' '..local_info,1,true) then
        return opening_tail(s)
    end
end
local function replace_prefix(box,ctx)
    if #box.word==0 then return end
    local first=box.word[0].str
    local legend=first=='В' or first=='Legends' or first:find('^В легендах')
    local town=first=='Жители' or first=='Жители поселения' or first=='The' or first=='The citizens of' or first=='The peaceful town of'
    if not legend and not town and first~='Мирный' and first~='Мирный город' and first~='Game' and first~='game' and first~='Игра' and first~='Important' and first~='The game' then return end
    local source={}
    for i=0,math.min(40,#box.word-1) do
        local word=box.word[i]
        if word.link_index>=0 then return end
        source[#source+1]=word.str
        local s=table.concat(source,' ')
        local dest
        if legend and (s:find(' истинное имя%.$') or s:find(' true name%.$')) then
            dest=vault(s)
        elseif town and (s:find(' горожанам покоя%.$') or s:find(' here in town%.$')) then
            dest=bandit_opening(s,true)
        elseif (s:find('^Мирный город ') or s:find('^The peaceful town of '))
            and (s:find(', они$') or s:find(', they$')) then
            dest=siege_opening(s)
        elseif s:find('open-ended',1,true) and s:find('Mountainhome.',1,true) then
            dest='Вы сами выбираете цель игры. Попробуйте превратить поселение в баронство, а затем основать Горную обитель.'
        elseif s:find('open-ended',1,true) and s:find('reputation.',1,true) then
            dest='Вы сами выбираете свой путь. Для начала можно примкнуть к сельской общине и заслужить уважение соседей.'
        elseif s:find('Important and sometimes urgent',1,true) and s:find('screen.',1,true) then
            -- Use all 16 words so no empty slots separate the live alert count.
            dest='Слева на экране вы увидите оповещения о важных событиях. На некоторые из них нужно реагировать сразу.'
        end
        if dest then
            if ctx=='options' and box.current_width>=20 then
                -- This one panel is typeset only when it opens. Keep its
                -- original row origins, so the buttons below it never move.
                local slots={}
                for j=0,i do
                    if box.word[j].px==0 then slots[#slots+1]=j end
                end
                local lines=G.wrap(dest,box.current_width)
                if #lines>#slots then
                    local brief=s:find('Mountainhome.',1,true) and 'Путь к Горной обители начните с баронства. Цели вы выбираете сами.' or 'Вы сами выбираете свой путь. Вступите в общину и заслужите уважение.'
                    lines=G.wrap(brief,box.current_width)
                end
                if #lines<=#slots then
                    for j=0,i do box.word[j].str='' end
                    for j,l in ipairs(lines) do box.word[slots[j]].str=l end
                    return false
                end
            end
            local words=G.words(dest,' ')
            if #words>i+1 then return end
            for j=0,i do box.word[j].str=words[j+1] or '' end
            return true
        end
    end
end
local role={['Шахтёр']='шахтёр',['Шахтёр,']='шахтёр,',['Лесоруб,']='лесоруб',['Лесоруб']='лесоруб',
    ['Рыбодварф.']='рыбак.',['Рыбодварф']='рыбак',['Рыбак.']='рыбак.',['Рыбак']='рыбак'}
local function translate(box,idx,ctx)
    local n=#box.word
    if n==0 then saved[idx]=nil return end
    local prev=saved[idx]
    local first,last=box.word[0],box.word[n-1]
    if prev and prev.first==first and prev.n==n and prev.last==last and first.str==prev.stamp then
        if prev.width==box.current_width then return end
        saved[idx]=nil
        if not prev.waiting then
            for i,v in pairs(prev.old) do box.word[i].str=v end
            box.current_width=0
            return
        end
    end
    local changed=replace_prefix(box,ctx)
    for i,w in ipairs(box.word) do
        if keys[w.str] and w.link_index<0 then w.str=keys[w.str] changed=true end
        if ctx==30 and role[w.str] and w.link_index<0 then w.str=role[w.str] changed=true end
        if ctx==30 and w.str==',' and i>0 and box.word[i-1].str=='лесоруб' then w.str='' changed=true end
        -- A standalone job is capitalized again at draw time. Keep the
        -- final stop with the last job in the Survival lesson.
        if ctx==30 and w.str=='рыбак' and i+1<n and box.word[i+1].str=='.'
            and w.link_index<0 and box.word[i+1].link_index<0 then
            w.str='рыбак.'
            box.word[i+1].str=''
            changed=true
        end
        if w.str=='Libraries' then w.str='Библиотеки' changed=true end
        if w.str=='Guildhalls' then w.str='Залы гильдий' changed=true end
        if w.str=='Главный' and i+1<n and box.word[i+1].str=='Лекарь' then
            w.str='главный'
            box.word[i+1].str='лекарь'
            changed=true
        end
    end
    if changed then box.current_width=0 return end
    if box.current_width<10 then
        saved[idx]={n=n,first=first,last=last,width=box.current_width,old={},stamp=first.str,waiting=true}
        return
    end
    -- Removing the comma before the last profession leaves one extra
    -- cell in DF's layout. Only close that gap on the intact, unlinked
    -- list. DF recomputes these coordinates if the box is resized.
    if ctx==30 then
        for i=0,n-4 do
            local job,comma,and_word,last_job=box.word[i],box.word[i+1],box.word[i+2],box.word[i+3]
            if job.str=='лесоруб' and comma.str=='' and and_word.str=='и' and last_job.str=='рыбак.'
                and job.py==and_word.py and job.py==last_job.py and job.px>=0
                and and_word.px==job.px+#job.str+2 and last_job.px==and_word.px+2
                and job.link_index<0 and comma.link_index<0 and and_word.link_index<0 and last_job.link_index<0 then
                and_word.px=and_word.px-1
                last_job.px=last_job.px-1
            end
        end
    end
    -- Preserve all offsets, colors, links and gaps. One contiguous print per
    -- same-color span avoids a second alignment pass for individual words.
    local state={n=n,first=first,last=last,width=box.current_width,old={}}
    local run=nil
    for i,w in ipairs(box.word) do
        local text=w.str
        if w.link_index>=0 or text=='' or w.px<0 or w.py<0 then
            run=nil
        elseif run and run.py==w.py and run.red==w.red and run.green==w.green and run.blue==w.blue
            and not w.flags.INDENT and not w.flags.NEW_LINE and not w.flags.BLANK_LINE
            and w.px>=run.stop and w.px-run.stop<=2 then
            state.old[run.idx]=state.old[run.idx] or run.w.str
            state.old[i]=text
            run.w.str=run.w.str..(' '):rep(w.px-run.stop)..text
            w.str=''
            run.stop=w.px+#text
        else
            run={idx=i,w=w,stop=w.px+#text,py=w.py,red=w.red,green=w.green,blue=w.blue}
        end
    end
    state.stamp=first.str
    saved[idx]=state
end
local function run(h,opt)
    if not h or not h.open then
        if opt and opt.open and opt.doing_help then
            if lastctx~='options' then saved={} lastctx='options' end
            translate(opt.doing_help_box,1,'options')
            return
        end
        if lastctx then saved={} lastctx=nil end
        return
    end
    if h.context~=lastctx then saved={} lastctx=h.context end
    for j,box in ipairs(h.text) do translate(box,j,h.context) end
end
return {help=run,siege_opening=siege_opening}
end

