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
    local city,army,commander=s:match('^(Мирный город .- в опасности! Войска )(.+) выступили в поход%. Под командованием: (.+), они$')
    if not city then return end
    local function person(raw,index)
        local noun,name=raw:match('^the ([^ ]+) (.+)$')
        if not noun then noun,name=raw:match('^([^ ]+) (.+)$') end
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
local function replace_prefix(box,ctx)
    if #box.word==0 then return end
    local first=box.word[0].str
    if first~='Мирный' and first~='Мирный город' and first~='The' and first~='Game' and first~='game' and first~='Игра' and first~='Important' and first~='The game' then return end
    local source={}
    for i=0,math.min(40,#box.word-1) do
        local word=box.word[i]
        if word.link_index>=0 then return end
        source[#source+1]=word.str
        local s=table.concat(source,' ')
        local dest
        if s:find('^Мирный город ') and s:find(', они$') then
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

