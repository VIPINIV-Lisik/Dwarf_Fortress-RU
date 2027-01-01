-- Both entry points load this before conversation.lua and field.lua.
-- Each handler takes one display string and returns a complete translation
-- or nil. The caller continues its existing rules on nil.
return function(G)
    local function unhandled(text) return nil end
    for _,key in ipairs({'route_topic','road_speech','road_speaker','field_event','field_tile'}) do
        G[key]=G[key] or unhandled
    end
    -- Native word substitutions can remove the last ASCII letter before
    -- either the HUD or the journal sees the text. The field and combat
    -- handlers still check the complete sentence before translating it.
    local leads={'Здесь находится ','Солнце ','Вы слышите, как ','Вы чувствуете запах ',
                 'Ясень падает с неба','Путь через ','Вы не можете '}
    function G.combat_preview(s)
        return s:find(' теряет захват ',1,true) or G.force_preview and G.force_preview(s)
            or s:find('^[Лл]етящ[^ ]+ ') or s:find('^[Вв]ращаясь,? ')
            or (G.combat_status_preview and G.combat_status_preview(s))
    end
    function G.field_preview(s)
        if G.combat_preview(s) then return true end
        for _,lead in ipairs(leads) do
            if s:sub(1,#lead)==lead then return true end
        end
        return G.field_native_lead and G.field_native_lead(s) or false
    end

    -- The occupation catalogue also includes statuses. Keep the existing
    -- career parser in charge of links, locations and unknown professions.
    -- Only its leading clause changes when a person loses a status.
    local status={['гость']=true,['посетитель']=true,['житель']=true,['гражданин']=true}
    local function leave_status(text,old)
        if not text or not status[old] then return text end
        local verb,rest=text:match('^(перестала?) работать (.+)$')
        if verb then return verb..' быть '..rest end
        if text:find('^перестаёт работать ') then return (text:gsub('^перестаёт работать ','перестаёт быть ')) end
        local left,role,tail=text:match('^(.-) работу ([^ ]+)( и .+)$')
        if not role then return text end
        local stopped=({['оставил']='перестал',['оставила']='перестала',['оставляет']='перестаёт'})[left]
        if not stopped then return text end
        for _,name in ipairs({old,G.feminine_job[old]}) do
            if G.inflect(name,2)==role then return stopped..' быть '..G.inflect(name,5)..tail end
        end
        return text
    end
    local past,career=G.past_career,G.career
    function G.past_career(old,new,female)
        return leave_status(past(old,new,female),old)
    end
    function G.career(p,j)
        career(p,j)
        local part=p[3]
        if part and type(part.career)=='string' then
            part.new=leave_status(part.new,part.career:match('^([^>]+)>'))
        end
    end

    -- In a requirement such as "2 bars", "bars" is also the name of
    -- an instrument component. Ask the same parser as the cancellation
    -- report first. Keep the dedicated workshop captions for other needs.
    local function shop_need(objection)
        return function(s)
            local what=s:match('^%[Требуется (.+)%]$')
            if what then
                if what:find('^%d+$') then return nil end
                local head,part=what:match('^([^ ]+) (.+)$')
                local amount=head and head:find('^%d+$')
                if amount or (head and G.music_part(part)) then
                    local reason=G.report_reason('Needs '..G.uncap(what))
                    if reason and reason~='' then return '['..G.cap(reason)..']' end
                    -- An unknown quantity must not become an instrument name.
                    if amount then return nil end
                end
            end
            return objection(s)
        end
    end

    -- In the short world history, native replacements can overlap the
    -- title and the next word. The damaged forms below were checked against
    -- written content in the same world's Legends. Never read history while
    -- the generator is running, or change titles in the general dictionary.
    local function dated(s)
        return s:find('^В %d+ году ') or s:find('^[^%d]+ %d+ года ')
    end
    local function event(s)
        if not dated(s) or s:sub(-1)~='.' then return end
        local lead,place=s:match('^(.+ получает должность )«самый священный seducer» в (.+%.)$')
        if lead then
            local office=G.legend_office('most sacred seducer')
            if office and not office:find('[a-zA-Z]') then return lead..'«'..office..'» в '..place end
        end
        lead,place=s:match('^(.+ создаёт )Без назвави([А-ЯЁ].+%.)$')
        if lead then return lead..'сочинение без названия в '..place end
        lead,place=s:match('^(.+ создаёт )Эасатнльно Тнмы «те Моунтаинхоме» в (.+%.)$')
        if lead then
            local title=G.booktitle('Касательно темы «the Mountainhome»'):gsub('[«»]','"')
            if not title:find('[a-zA-Z]') then return lead..'«'..title..'» в '..place end
        end
    end
    local function generation(draw)
        return function(w,h,text,paint)
            if w<113 or h<32 or not text(1,8,18):find('^Краткая летопись') then
                return draw(w,h,text,paint)
            end
            local cap=math.floor(w/2)-2
            local original,repaired={},{}
            for y=10,19 do original[y]=text(1,y,cap):gsub(' +$','') end
            for y=10,19 do
                local a,b=original[y],original[y+1]
                if b and a:find('^In the ') and not dated(b) and not b:find('^In the ') then
                    -- Give the existing calendar and author parser the whole
                    -- record. Only paint if it accepts both lines.
                    local s=a..' '..b
                    local clean=s:gsub(' был создал +в +',' был создал в ')
                        :gsub(', Аринципы%. Те Моунтаин Халлс был создал ', ', Принципы. the Mountain Halls был создал ')
                        :gsub(' от the дварф некромант ', ' от the дварф-некромант ')
                    if clean~=s then
                        local lines=G.wrap(clean,cap)
                        if #lines==2 then repaired[y],repaired[y+1]=lines[1],lines[2] end
                    end
                elseif dated(a) then
                    local more=a:sub(-1)~='.' and b and b~='' and not dated(b) and not b:find('^In the ')
                    local result=event(more and a..' '..b or a)
                    if result then
                        local lines=G.wrap(result,cap)
                        if #lines==(more and 2 or 1) then
                            paint(1,y,a,lines[1])
                            if more then paint(1,y+1,b,lines[2]) end
                        end
                    end
                end
            end
            if not next(repaired) then return draw(w,h,text,paint) end
            local function source(x,y,n)
                if x==1 and n==cap and repaired[y] then return repaired[y] end
                return text(x,y,n)
            end
            local function render(x,y,old,new,...)
                if x==1 and repaired[y]==old then old=original[y] end
                paint(x,y,old,new,...)
            end
            draw(w,h,source,render)
        end
    end

    -- Both entry points load the same display handlers. Only the workshop
    -- passes an optional cancellation reason to cap. If the catalogue has
    -- no match, let the native prompt stand and leave G.cap strict elsewhere.
    function G.load_handlers(name,load)
        if name=='workshop' then
            local terms=setmetatable({cap=function(s) return s and G.cap(s) end},{__index=G})
            local handlers=load(terms)
            handlers.shop_need=shop_need(handlers.shop_need)
            return handlers
        end
        local handlers=load(G)
        if name=='ages' then handlers.generation_draw=generation(handlers.generation_draw) end
        if name=='background' then
            -- The generated summary can be read again after a redraw.
            -- Only the source uses "Ваша вера" to introduce a patron.
            local background=handlers.background_text
            handlers.background_text=function(text,sex)
                local s=G.clean(text)
                if s=='Ваша вера непоколебима.' then return s end
                local prefix=s:match('^(.-[.!?]) Ваша вера непоколебима%.$')
                if prefix then return background(prefix,sex)..' Ваша вера непоколебима.' end
                return background(text,sex)
            end
        end
        return handlers
    end
end
