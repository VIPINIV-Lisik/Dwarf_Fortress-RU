-- The final stage sees already laid-out words, including event labels that
-- contain their own links. Translate captions without replacing link objects.
return function(G)
local titles={}
local function lookup(id)
    if not df or not df.global or not id or id<0 then return end
    local records=df.global.world.artifacts.all
    local record=id<#records and records[id] or nil
    if not record or record.id~=id then record=df.artifact_record.find(id) end
    if not record or record.id~=id then return end
    local item=record.item
    if not item then return end
    if df.item_bookst:is_instance(item) and item.title~='' then return item.title end
    local ok,improvements=pcall(function() return item.improvements end)
    if not ok or not improvements then return end
    for _,im in ipairs(improvements) do
        local found,contents=pcall(function() return im.contents end)
        if found and contents and #contents>0 then
            local key=contents[0]
            local wc=df.global.world.written_contents.all
            local w=key>=0 and key<#wc and wc[key] or nil
            if key>=0 and (not w or w.id~=key) then w=df.written_content.find(key) end
            if w and w.id==key and w.title~='' then return w.title end
        end
    end
end
local function book(id)
    if not id then return end
    if titles[id]==nil then
        local good,raw=pcall(lookup,id)
        titles[id]=good and raw and G.booktitle(raw) or false
    end
    return titles[id]
end
local function without(s)
    return (s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function duel(x,y)
    return 'Поединок. Участники — '..without(x)..' и '..without(y)
end
local function battle(n,who,where)
    local prefix=n and n~='' and n..' набег' or 'Набег'
    return prefix..' на '..G.place(where,true)..'. Нападающий — '..without(who)
end
local function label(s)
    local x=without(s)
    local ordinal,location=x:match('^(.-) *Кража at (.+)$')
    if location then
        local label=ordinal=='' and 'Кража' or (G.d.ordf[ordinal] or G.agree(ordinal,2))..' кража'
        return label..'. Место — '..location
    end
    ordinal,location=x:match('^(.-) *Похищение at (.+)$')
    if location then
        local label=ordinal=='' and 'Похищение' or (ordinal=='Третий' and 'Третье' or G.agree(ordinal,3))..' похищение'
        return label..'. Место — '..location
    end
    local a,b=x:match('^Дуэль (.+) and (.+)$')
    if not a then a,b=x:match('^Duel of (.+) and (.+)$') end
    if not a then a,b=x:match('^Duel between (.+) and (.+)$') end
    if a then return duel(a,b) end
    for _,pair in ipairs({{'Завоевание','Завоевание'},{'Разрушение','Разрушение'},{'Conquest','Завоевание'},{'Destruction','Разрушение'},{'Осада','Осада'},{'Capture','Взятие'},{'Attack','Атака'}}) do
        local n,loc=x:match('^(.-) *'..pair[1]..' of (.+)$')
        if loc then
            local prefix=''
            if n~='' then
                local g=pair[2]:sub(-1)=='а' and 2 or 3
                prefix=(n=='Третий' and (g==2 and 'Третья' or 'Третье') or G.agree(n,g))..' '
            end
            return prefix..(n~='' and G.uncap(pair[2]) or pair[2])..' '..G.gen(loc)
        end
    end
    local n,c,d=x:match('^(.-) *Rampage of (.-) in (.+)$')
    if c then return battle(n,c,d) end
    for _,word in ipairs({'Мародёрство','Pillage','Looting','Sack'}) do
        local prefix,name=x:match('^(.-) *'..word..' of (.+)$')
        if name then
            local kind=prefix=='' and 'Разгром' or prefix..' разгром'
            return kind..' '..G.gen(name)
        end
    end
    x=x:gsub('^Duel of ','Поединок '):gsub('^Battle of ','Битва за '):gsub('^Battle at ','Битва за ')
    x=x:gsub('^Siege of ','Осада '):gsub('^Theft at ','Кража. Место — '):gsub('^Кража at ','Кража. Место — ')
    x=x:gsub('^War of ','Война '):gsub('^Battle for ','Битва за '):gsub('^Destruction of ','Гибель ')
    x=x:gsub('^Rampage of ','Буйство '):gsub('^Raid on ','Набег на ')
    x=x:gsub('^Свержение (.-) in (.+)$','Переворот. Свергнутая власть — %1. Место — %2')
    x=x:gsub('^Изгнание (.-) in (.+)$',function(gr,loc) return 'Изгнание '..G.gen(gr)..'. Место — '..loc end)
    return x
end
local function material(s)
    local text=s:gsub('^This — легендарный кодекс','Это легендарный кодекс')
    text=text:gsub('Все детали выполнены с непревзойдённым мастерством%.','Отделка безупречна.')
    text=text:gsub('Валки сделаны из ([^%.]+)%.',function(stone) return 'Валики сделаны из '..G.gen(stone)..'.' end)
    if text:find('-переплётный кодекс',1,true) then
        text=text:gsub('^был легендарным ([^%.:]-)%-переплётный кодекс',function(m) return '— легендарный кодекс в переплёте из '..G.gen(m) end)
        text=text:gsub('легендарное изделие: ([^%.:]-)%-переплётный кодекс',function(m) return 'легендарный кодекс в переплёте из '..G.gen(m) end)
        text=text:gsub('^Это ([^%.:]-)%-переплётный кодекс',function(m) return 'Это кодекс в переплёте из '..G.gen(m) end)
    end
    text=text:gsub('^This — легендарный кодекс','Это легендарный кодекс')
    text=text:gsub('утку egg','утиное яйцо'):gsub('гуся egg','гусиное яйцо'):gsub('павлина egg','павлинье яйцо')
    text=text:gsub('курицу egg','куриное яйцо'):gsub('индюшку egg','индюшиное яйцо')
    text=text:gsub('похищает (.-) egg из',function(species) return 'похищает яйцо '..G.gen(species)..' из' end)
    for _,p in ipairs({
        {'crystal glass','хрустальный'},{'green glass','зелёный стеклянный'},{'clear glass','прозрачный стеклянный'},
        {'amber','янтарный'},{'coral','коралловый'},{'ivory','костяной'},{'pearl','жемчужный'},
        {'wax','восковой'},{'silver','серебряный'},{'gold','золотой'},{'copper','медный'},
    }) do
        text=text:gsub('похищает '..p[1]..' (.-) из',function(item)
            local g=G.gender[item] or (item:match('[ая]$') and 2 or item:match('[ое]$') and 3 or 1)
            local adj=p[2]:gsub('[^ ]+',function(w) return G.agree(w,g) end)
            if g==2 then adj=adj:gsub('ая','ую'):gsub('яя','юю') end
            return 'похищает '..adj..' '..G.place(item,true)..' из'
        end)
    end
    text=text:gsub('large (.-) хитиновый gem',function(v) return 'крупный самоцвет из хитина '..G.gen(v) end)
    text=text:gsub('large (.-) gem',function(v) return 'крупный самоцвет из '..G.gen(v) end)
    text=text:gsub('large (.-) из ',function(v) return 'крупный камень ('..v..') из ' end)
    text=text:gsub('из кабана слоновая кость','из клыка кабана')
    text=text:gsub('из горный козёл рог','из рога горного козла')
    text=text:gsub('тролль слоновая костяное кольцо','кольцо из бивня тролля')
    text=text:gsub('small висмутовая бронза сапог','малый сапог из висмутовой бронзы')
    text=text:gsub('этоn изображение','изображение'):gsub('это хорошего исполнения изображение','умело выполненное изображение')
    text=text:gsub(' Rampage in ',' Буйство in ')
    text=text:gsub('«([^«»]+) Буйство in ([^«»]+)»',function(who,place)
        local k,rest=who:match('^([^ ]+) (.+)$')
        local prefix='Буйство '
        if k and (G.d.ordf[k] or G.d.ordf[G.cap(k)]) then
            local num=G.lower(k)
            prefix=G.cap(num=='третий' and 'третье' or G.agree(num,3))..' буйство '
            who=rest
        end
        return '«'..prefix..G.inflect(G.lower(who),2)..'. Место — '..place..'»'
    end)
    text=text:gsub('«(.-) *Rampage of (.-) in (.-)»',function(n,c,d) return '«'..battle(n,c,d)..'»' end)
    return text
end
-- Description strings also appear in the unlinked column of the index.
-- Read and repaint only those cells. No tab, filter or click target changes.
local function index_name(s)
    s=s:gsub('тёмный ямы$','тёмные ямы'):gsub('тёмный крепость$','тёмная крепость')
    s=s:gsub('ский богиня$','ская богиня'):gsub('гномий богиня$','гномья богиня')
    s=s:gsub(', Шпиль подземного мира$',', шпиль преисподней')
    s=s:gsub('рыжая рысь богиня$','богиня в облике рыжей рыси')
    s=s:gsub('муравей%-рабочий бог$','бог в облике муравья-рабочего')
    s=s:gsub('муравей%-рабочий божество$','божество в облике муравья-рабочего')
    s=s:gsub('([^ ,]+) некромант$',function(race) return race..'-некромант' end)
    s=s:gsub('дварф слуга из глубин$','дварф, слуга из глубин')
    return s
end
local short_types={
    ['Dark Крепость']='Тёмная крепость',['Dark Ямы']='Тёмные ямы',
    ['Dark Fortress']='Тёмная крепость',['Dark Pits']='Тёмные ямы',
    ['Тёмный Ямы']='Тёмные ямы',['Тёмный Крепость']='Тёмная крепость',
    ['Таинственное Логово']='Таинственное логово',
    ['Мистическое Подз...']='Мистическое подземелье',
    ['Лесное Убежище']='Лесное убежище',['Зал Гильдии']='Зал гильдии',
    ['Медовый Зал']='Медовый зал',
    ['Шпиль Подземного...']='Шпиль преисподней',
}
local function event_number(n)
    local x=tonumber(n)
    local form=(x%100>=11 and x%100<=14) and 'событий' or x%10==1 and 'событие'
        or (x%10>=2 and x%10<=4) and 'события' or 'событий'
    return n..' '..form
end
-- Get an uncut description from the corresponding record. The clipped
-- material at the end of a row is insufficient to identify an item.
local descriptions={}
local function art_text(raw,kind)
    if kind=='BOOK' then
        local cover=raw:match('%(([^()]+)%-переплётный кодекс%)$') or raw:match('^([^()]+)%-переплётный кодекс$')
        if cover then return 'Кодекс в переплёте из '..G.gen(cover) end
    end
    local name=G.supply_text and G.supply_text(raw)
    if name and not name:find('[a-zA-Z]') then return G.cap(name) end
end
local codex_index
local function codex_name(id)
    local rec=df.global.world.artifacts.all[id]
    if not rec or not rec.item or rec.item:getType()==df.item_type.SLAB then return end
    local name=book(id)
    if not name or name=='' or name:find('[a-zA-Z]') then return end
    return (name:gsub('«','"'):gsub('»','"'))
end
local function folded(s) return (G.lower(s):gsub('ё','е')) end
-- Native matches are kept. Add only missing positions of books with a
-- localized title. Positions index the game's codices vector, not item IDs.
local function search_codices(scr,page)
    local q=page.filter_str
    if not q or not q:find('[\128-\255]') then return end
    local refs,ids=scr.codices,scr.codices_filtered
    if #refs==0 then return end
    if not codex_index or codex_index.scr~=scr or codex_index.size~=#refs then
        local all={scr=scr,size=#refs,items={}}
        for i,id in ipairs(refs) do
            local ok,n=pcall(codex_name,id)
            if ok and n then all.items[#all.items+1]={i,folded(n)} end
        end
        codex_index=all
    end
    local cache=codex_index
    q=folded(q)
    if cache.page==page and cache.filter==q and cache.count==#ids then return end
    local seen={}
    for _,pos in ipairs(ids) do seen[pos]=true end
    local extra={}
    for _,row in ipairs(cache.items) do
        if not seen[row[1]] and row[2]:find(q,1,true) then extra[#extra+1]=row[1] end
    end
    if #extra>0 then
        local n=#ids
        ids:resize(n+#extra)
        for i,pos in ipairs(extra) do ids[n+i-1]=pos end
        page.scroll_position_list=0
    end
    cache.page=page
    cache.filter=q
    cache.count=#ids
end
local function description(scr,page,j)
    local mode=page.mode
    local refs=mode==3 and scr.artifacts or scr.codices
    local filtered=mode==3 and scr.artifacts_filtered or scr.codices_filtered
    if not refs or not filtered then return end
    local row=page.scroll_position_list+j
    if row<0 or row>=#filtered then return end
    local pos=filtered[row]
    if pos<0 or pos>=#refs then return end
    local id=refs[pos]
    local all=df.global.world.artifacts.all
    if id<0 or id>=#all then return end
    local rec=all[id]
    if not rec or not rec.item then return end
    local cached=descriptions[id]
    if cached and cached.rec==rec then return cached.text,cached.title end
    local item=rec.item
    local raw=dfhack.items.getDescription(item,0)
    local new=art_text(raw,df.item_type[item:getType()])
    local name=mode==4 and codex_name(id) or nil
    descriptions[id]={rec=rec,text=new,title=name}
    return new,name
end
local function draw_item(x,y,w,h,old,new,text,paint)
    local width=math.min(w-x-2,21)
    if new=='Плита из необработанного адамантина' then new='Плита из сырого адамантина' end
    local first,second=G.fit_pack_name(new,width)
    if second then
        if y+1>h-3 or text(x,y+1,width):find('%S') then return end
        local pen=dfhack.screen.readTile(x,y,false)
        if not pen then return end
        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,second,false)
    end
    paint(x,y,old,first)
end
local function list_draw(scr,w,h,text,paint)
    if w<65 or h<15 or scr.active_page_index<0 or scr.active_page_index>=#scr.page then return end
    local page=scr.page[scr.active_page_index]
    if not page or page.index~=-1 then return end
    local mode=page.mode
    local item=mode==3 or mode==4
    if mode~=1 and mode~=2 and mode~=8 and mode~=9 and not item then return end
    for y=13,h-3,3 do
        -- A vertical scrollbar takes two cells on long lists.
        local x=mode==1 and 3 or w-25
        if mode~=1 and text(x,y,2)=='  ' then x=x+2 end
        local width=mode==1 and w-x-24 or w-x-2
        local old=text(x,y,width):gsub(' +$','')
        local new
        if mode==1 then new=index_name(old)
        elseif mode==9 then
            local n=old:match('^(%d+) соб%.s?$') or old:match('^(%d+) events?$')
            if n then new=event_number(n) end
        elseif item and old~='' then
            local valid,caption,name=pcall(description,scr,page,math.floor((y-13)/3))
            if valid and caption then
                draw_item(x,y,w,h,old,caption,text,paint)
            end
            if valid and name and mode==4 and #name<=x-5 then
                local original=text(3,y,x-5):gsub(' +$','')
                if original~='' then paint(3,y,original,name) end
            end
        else new=short_types[old] end
        if new and new~=old and #new<width then paint(x,y,old,new) end
    end
end
local necromancers={
    ['дварф']='некромант',['дварфа']='некроманта',['дварфу']='некроманту',['дварфом']='некромантом',['дварфе']='некроманте',
    ['человек']='некромант',['человека']='некроманта',['человеку']='некроманту',['человеком']='некромантом',['человеке']='некроманте',
    ['горлак']='некромант',['горлака']='некроманта',['горлаку']='некроманту',['горлаком']='некромантом',['горлаке']='некроманте',
    ['эльф']='некромант',['эльфа']='некроманта',['эльфу']='некроманту',['эльфом']='некромантом',['эльфе']='некроманте',
    ['гоблин']='некромант',['гоблина']='некроманта',['гоблину']='некроманту',['гоблином']='некромантом',['гоблине']='некроманте',
}
local function undead(s)
    if s:find(' некромант ',1,true) then
        s=s:gsub('([^ ]+) некромант ',function(n)
            local form=necromancers[G.lower(n)]
            if form then return n..'-'..form..' ' end
        end)
    end
    s=s:gsub('^[Zz]ombieа ([^ ]+) ',function(k)
        return 'зомби-'..G.inflect(k,2)..' '
    end)
    return s
end
local function assumed(s)
    local identity,home,tail=s:match('^as "the (.-) of (.-)",+ *(.*)$')
    if not identity then return s end
    local race,role=identity:match('^(.+) the (.+)$')
    if role then identity=role..', '..race end
    identity=identity:gsub('^наёмники ','наёмник ')
    local alias='под личиной «'..identity..' из '..G.gen(home)..'»'
    if tail=='and' then return alias..', и' end
    if tail=='formed a false friendship where each used the other for information in' then
        return alias..', притворяются друзьями, чтобы выведать друг у друга тайны в'
    end
    return alias..', '..tail
end
local trade_parts={['кишка']='кишки',['мозг']='мозг',['сердце']='сердце',
    ['лёгкое']='лёгкое',['печень']='печень',['желудок']='желудок',['кость']='кости',
    ['мясо']='мясо',['кожа']='кожа',['сало']='сало',['почка']='почка'}
local function goods(s)
    return (s:gsub('Товар — (.+)%.$',function(item)
        local species,n=item:match('^(.+) ([^ ]+)$')
        local name
        if n=='crafts' then
            local animal,part=species:match('^(.+) ([^ ]+)$')
            local genitive=animal=='кость' or animal=='кожа' or animal=='рог'
            if genitive then animal,part=part,animal end
            local kind=({['кость']='кости',['кожа']='кожи',['рог']='рога',['панцирь']='панциря'})[part]
            if kind then name='поделки из '..kind..' '..(genitive and animal or G.inflect(animal,2)) end
        end
        if n and trade_parts[n] then name=trade_parts[n]..' '..G.inflect(species,2) end
        return 'Товар — '..(name or G.supply_text(item) or item)..'.'
    end))
end
local function caption(s,kind)
    if kind==-1 then s=index_name(s) end
    if kind==11 then
        local left,body,right=s:match('^(«?)(.-)(»?%.?)$')
        if left then return left..label(body)..right end
    end
    if kind~=3 and (s:find('^The ') or s:find('^Age of ') or s:find('^Эпоха ')) then s=G.epoch(s) end
    if kind==0 or kind==2 or kind==3 or kind==-1 then
        local capital=s:match('^The ')
        s=without(s)
        if capital then s=G.cap(s) end
        s=s:gsub(' the (.-)%-переплётный кодекс',function(m) return ' — кодекс с переплётом из '..G.gen(m) end)
        s=s:gsub(' the ', ', '):gsub(' , ', ', ')
        s=undead(s)
        s=s:gsub('^zombie ','зомби — '):gsub('^Zombie ','Зомби — ')
        s=s:gsub('^Untitled','Без названия')
        if kind==3 then s=G.booktitle(s) end
        s=s:gsub('ому громила ','ому громиле '):gsub('ому дьявол ','ому дьяволу ')
        s=s:gsub('ого исчадие ','ого исчадия '):gsub('ому исчадие ','ому исчадию ')
    end
    return s
end
local function when(s)
    local m,y=s:match('^In (the [a-z ]+) of (%d+),$')
    if m and G.d.when[m] then return G.d.when[m]..' '..y..' года' end
    return (s:gsub('^In (%d+),$','В %1 году'):gsub('^In a time before time,$','В незапамятные времена'))
end
local creatures={}
for _,noun in ipairs(G.words('исчадие чудище огрица урод титан создание гигант вампир исполин великан громила зверь дьявол карга чудовище человек демон огр ужас существо дракон дух призрак рух дварф',' ')) do
    creatures[noun]=true
end
local neuter={['исчадие']=true,['чудище']=true,['создание']=true,['чудовище']=true,['существо']=true}
local function creature_case(s,lead)
    local adj,noun,rest=s:match('^([^ ]+) ([^ %.,!%?]+)(.*)$')
    if not noun or not creatures[noun] or G.lower(adj)~=adj then return s end
    local ix
    if lead:match('от руки$') or lead:match('от натиска$') or lead:match('от выстрела$')
       or lead:find('^разбивает ') or lead:find('^рассекает ') then
        if adj:find('[ое]го$') or adj:find('[ое]й$') then ix=2 end
    elseif lead:match('стычку с$') or lead:match('схватку с$') or lead:match('сражается с$') then
        if adj:find('[иы]м$') or adj:find('[ое]й$') then ix=5 end
    elseif lead:match('помогает$') or lead:match('в дар$') then
        if adj:find('[ое]му$') or adj:find('[ое]й$') then ix=3 end
    elseif lead:match('встречает$') or lead:match('нападает.- на$') or lead:match('убивает$') or lead:match('побеждает$') then
        if adj:find('[ую]ю$') or adj:find('[ое]го$') then
            ix=4
            if neuter[noun] then adj=adj:gsub('ого$','ое'):gsub('его$','ее')
            elseif noun=='ужас' then ix=2 end
        end
    end
    if not ix then return s end
    return adj..' '..G.inflect(noun,ix)..rest
end
local function unnamed(s)
    for _,lead in ipairs({'гибнет от руки','спасается от натиска','гибнет от выстрела','вступает в стычку с'}) do
        if s:sub(1,#lead+1)==lead..' ' then
            return lead..' '..creature_case(s:sub(#lead+2),lead)
        end
    end
    return s
end
local function localized(parts,idx)
    local p=parts[idx]
    local s=p.raw
    local left=parts[idx-1]
    local right=parts[idx+1]
    local k=p.kind
    if p.link>=0 then
        if k==3 then
            local name=book(p.id)
            if name then
                local prefix=s:sub(1,1)=='«' and '' or '«'
                local tail=s:match('([%.%,%!%?]+)$') or ''
                if name:find('[!?]$') and tail:sub(1,1)==name:sub(-1) then tail=tail:sub(2) end
                local close=prefix=='«' and '»' or ''
                s='«'..name..close..tail
            end
        end
        if k==0 and left and left.link<0 then s=creature_case(s,left.raw) end
        s=caption(s,k)
        if k==0 and right and right.raw=='ревнует.' then s=s:gsub("'s$",'') end
        if left and (left.raw=='was created in' or left.raw=='was stored in') then s='«'..s..'»' end
        if left and left.raw=='in' and idx>=4 and parts[idx-3].raw=='was stored in' then s='«'..s..'»' end
        if left and left.raw=='was lost in' then s='«'..s:gsub('%.$','')..'».' end
        if left and left.raw=='встретился' then s=s..'.' end
        if right and (right.raw=='was created in' or right.raw=='was lost in') and not s:find('«',1,true) then s='«'..s..'»' end
        if left and left.raw:find('and получил звание as ',1,true) then s='«'..s:gsub('%.$','')..'».' end
        return s
    end
    if left and left.kind==1 then
        s=s:gsub('^— Тёмный ямы%.$','— тёмные ямы.'):gsub('^— Тёмный крепость%.$','— тёмная крепость.')
    elseif idx==2 and left and left.kind==4 and not right then
        s=s:gsub('^находится в ([^%.]+)%.$','находится в мире «%1».')
    end
    if s:find('«',1,true) and (s:find('титул',1,true) or s:find('должност',1,true) or s:find('посту',1,true) or s:find('звание',1,true)) then
        s=s:gsub('«([^«»]+)»',function(n) return '«'..G.legend_office(n)..'»' end)
    end
    if idx==1 and s:find('was authored by$',1) then
        local stamp,work=s:match('^(In [^,]+,) (.+) was authored by$')
        if stamp then return when(stamp)..' появляется сочинение «'..G.booktitle(work)..'». Автор —' end
        stamp=s:match('^(In [^,]+,) was authored by$')
        if stamp then return when(stamp)..' появляется сочинение без названия. Автор —' end
    end
    if s=='in' and idx==3 and parts[1].raw:find('was authored by$') then
        return '. Место написания —'
    end
    if idx==1 and right and (right.kind==1 or right.kind==4) then
        local num,who=s:match('^([^ ]+) (.+) in$')
        local count=num and G.d.num[num]
        if count then return who..' ('..count..') —' end
    end
    if s:find('^as "the ') then s=assumed(s) end
    if s=='formed a false friendship where each used the other for information in' then
        return 'притворяются друзьями, чтобы выведать друг у друга тайны в'
    end
    if s:find('Товар — ',1,true) then s=goods(s) end
    if left and left.kind==0 then
        s=s:gsub('^son,','сын,'):gsub('^daughter,','дочь,')
    end
    if s:find('их son',1,true) or s:find('их daughter',1,true) then
        s=s:gsub('их son%.','их сын.'):gsub('их daughter%.','их дочь.')
    end
    if s=='after a dream.' or s=='after a nightmare.' then
        return s=='after a dream.' and '. На создание сочинения автора вдохновляет сон.'
            or '. На создание сочинения автора вдохновляет кошмар.'
    end
    if s:sub(1,1)=='(' and left and left.kind==6 then
        s=s:gsub('^%(([^,%)]+)([,%)])',function(name,stop)
            return '('..G.legend_office(name)..stop
        end)
    end
    s=s:gsub('Сферы ([^ ]+) влияния — ([^%.]+)%.',function(who,list)
        local value=G.spheres(list,false)
        local plural=value:find(', ',1,true) or value:find(' и ',1,true)
        return (plural and 'Сферы ' or 'Сфера ')..who..' влияния — '..value..'.'
    end)
    if s:find('^гибнет ') or s:find('^вступает ') or s:find('^спасается ') then s=unnamed(s) end
    if s:find('связыва',1,true) then
        s=s:gsub('(связыва.. )с ([^%.%!%?]+)%.',function(v,what)
            return v..G.spheres(what,true)..'.'
        end)
    end
    if s:find('»»',1,true) then s=s:gsub('«([^«»]+)«([^«»]+)»»','«%1"%2"»') end
    if not s:find('[A-Za-z]') and not s:find('слоновая кость',1,true) and not s:find('слоновая костяное',1,true) and not s:find('встретился',1,true) and not s:find('местом."',1,true) and not s:find('авторством',1,true) and not s:find('Текст',1,true) and not s:find('Глава ',1,true) and not s:find('проза',1,true) and not s:find(',.',1,true) and not s:find('кодекс',1,true) and not s:find('Валки',1,true) and not s:find('непревзойдённым',1,true) and not s:find('Произведение',1,true) then return s end
    if idx==1 then s=when(s) end
    if s=='was stored in' then
        return right and right.kind==7 and 'остаётся на хранении в здании' or 'остаётся на хранении в местности'
    end
    if s=='in' and idx>=3 and parts[idx-2].raw=='was stored in' then return 'в поселении' end
    if s=='by' and idx>=5 and parts[idx-4].raw=='was stored in' then return '. На хранение передаёт' end
    if s=='by' and idx>=3 and parts[idx-2].raw=='was stored in' then return '. На хранение передаёт' end
    if s=='was created in' then return 'появляется в местности' end
    if s=='was lost in' then return 'теряется в местности' end
    if s=='by' and idx>=3 and parts[idx-2].raw=='was created in' then return '. Создатель —' end
    if s=='встретился' and right and right.raw:match('^the ') then return 'проводит встречу. Собеседник —' end
    if s:match('^and получил звание as ') then
        return s:gsub('^and получил звание as (.-) of$','В результате встречи присвоено звание «%1» в организации')
    end
    s=s:gsub('became obsessed with [a-z]+ own mortality and sought to extend [a-z]+ life by any means due to envy of those that live on%.','из зависти к бессмертным не может избавиться от мыслей о смерти и ищет любой способ продлить свою жизнь.')
    s=s:gsub(', one kill',', убийств — 1'):gsub(', (%d+) kills',', убийств — %1')
    s=s:gsub('"I am (.-), из самых глубин Преисподней%.','«Я — %1 из глубин преисподней.')
    s=s:gsub('с этим местом%."%.','с этим местом».')
    s=s:gsub(',%. Убийств','. Убийств')
    return G.book(material(s))
end
local function substitute(box,p,s)
    local fields=G.words(s,' ')
    local count=p.last-p.first+1
    if #fields>count then
        local merged={}
        for i=1,count do
            local a=math.floor((i-1)*#fields/count)+1
            local b=math.floor(i*#fields/count)
            merged[i]=table.concat(fields,' ',a,b)
        end
        fields=merged
    end
    for i=p.first,p.last do
        local new=fields[i-p.first+1] or ''
        if box.word[i].str~=new then box.word[i].str=new end
    end
end
local plural_verb={
    ['нападает']='нападают',['клянётся']='клянутся',['принимает']='принимают',
    ['отвергает']='отвергают',['основывает']='основывают',['присваивает']='присваивают',
    ['возводит']='возводят',['побеждает']='побеждают',['насаживает']='насаживают',
    ['устраивает']='устраивают',['завершает']='завершают',['уродует']='уродуют',
    ['рассказывает']='рассказывают',['снаряжает']='снаряжают',['объявляет']='объявляют',
    ['добавляет']='добавляют',['вмуровывает']='вмуровывают',['образуется']='образуются',
    ['заменяет']='заменяют',['делает']='делают',['воздвигает']='воздвигают',
    ['проламывает']='проламывают',['создаёт']='создают',['начинает']='начинают',
    ['учреждает']='учреждают',['вступает']='вступают',['возвращается']='возвращаются',
    ['становится']='становятся',['предлагает']='предлагают',['заключает']='заключают',
    ['подвешивает']='подвешивают',['проводит']='проводят',['привлекает']='привлекают',
}
-- Use link type 6 and the date prefix to distinguish an entity acting as
-- subject from an object, a location, or the name of a person in a report.
local function agree_group(parts)
    if #parts<3 or parts[1].link>=0 or parts[2].kind~=6 or parts[3].link>=0 then return end
    local date=parts[1].new
    if date~='В незапамятные времена' and not date:find(' %d+ год[ау]$') then return end
    if not G.plural_group(parts[2].new) then return end
    local idx=3
    if parts[3].new=='из' and #parts>=5 and parts[4].kind==6 then idx=5 end
    local p=parts[idx]
    if p.link>=0 then return end
    local prefix,rest='',p.new
    if rest:find('^зверски ') then prefix='зверски ' rest=rest:sub(#prefix+1) end
    local verb,tail=rest:match('^([^ %.,]+)(.*)$')
    if not plural_verb[verb] then return end
    p.new=prefix..plural_verb[verb]..tail
    if verb=='побеждает' then
        local nextpart=parts[idx+2]
        if nextpart and nextpart.new=='из' then nextpart=parts[idx+4] end
        if nextpart and nextpart.link<0 then
            nextpart.new=nextpart.new:gsub('^и грабит$','и грабят'):gsub('^и разрушает$','и разрушают')
        end
    end
end
local function paragraph(box,parts)
    if #parts==0 then return false end
    local changed=false
    for i,p in ipairs(parts) do
        p.raw=table.concat(p.tmp,' ')
    end
    for i,p in ipairs(parts) do p.new=localized(parts,i) end
    if parts[1].new:find('Автор',1,true) or parts[1].new:find('Текст',1,true) then
        G.legend_chapters(parts)
    end
    for i,p in ipairs(parts) do
        local prev=parts[i-1]
        if prev and p.kind==0 and prev.new:match('[%.%!%?]$') then
            p.new=G.cap(p.new)
        end
        if prev and p.link<0 and prev.link>=0 and p.new:match('^[»%)%.,]') then
            local punct,rest=p.new:match('^([»%)%.%,!%?]+) *(.*)$')
            if punct then
                prev.new=prev.new..punct
                p.new=rest
            end
        end
    end
    agree_group(parts)
    for i,p in ipairs(parts) do
        if p.new~=p.raw then
            substitute(box,p,p.new)
            changed=true
        end
    end
    return changed
end
local function translate(box)
    local p={}
    local current,changed=nil,false
    for i,w in ipairs(box.word) do
        if w.flags.NEW_LINE or w.flags.BLANK_LINE then
            changed=paragraph(box,p) or changed
            p={}
            current=nil
        end
        if not (w.str=='' and (w.flags.NEW_LINE or w.flags.BLANK_LINE or w.flags.INDENT)) then
        local k=w.link_index
        if not current or k~=current.link then
            local kind=k>=0 and k<#box.link and box.link[k].type or -1
            current={link=k,kind=kind,tmp={},first=i,last=i,id=kind==3 and box.link[k].id or nil}
            p[#p+1]=current
        end
        current.tmp[#current.tmp+1]=w.str
        current.last=i
        end
    end
    changed=paragraph(box,p) or changed
    if changed then box.current_width=0 end
    return changed
end
local last={}
local function artifact(box,title)
    local paras,current={},{}
    local first,last
    for i,w in ipairs(box.word) do
        if w.flags.NEW_LINE or w.flags.BLANK_LINE then
            if #current>0 then
                paras[#paras+1]=G.clean(table.concat(current,' '))
                if #paras>=4 then break end
                current={}
            end
        end
        if w.str~='' then
            if #paras==0 then first=first or i last=i end
            current[#current+1]=w.str
        end
        if i>256 then break end
    end
    local top=paras[1] or ''
    local name,desc=top:match('^(.-) — легендарное изделие: (.+)%.$')
    if not name then
        name,desc=top:match('^(.-) — легендарный (кодекс .+)%.$')
    end
    if not name then
        local anonymous=top:match('^Это легендарный (кодекс .+)%.$')
        if anonymous then return 'Без названия, '..anonymous end
        return title
    end
    local raw=table.concat(paras,' ')
    local book=raw:match('Это [^«%.]+ «([^»]+)» объёмом') or raw:match('записан текст «([^»]+)»%. Жанр')
    local pre=title:match('^(.-, )"')
    if book and not pre then
        if book~=name and name~='«'..book..'»' then
            local new='«'..book..'»'
            local k=box.word[first].link_index
            if k>=0 and k<#box.link and box.link[k].type==3 then
                local id=box.link[k].id
                local start,prev
                for i=0,#box.word do
                    local j=i<#box.word and box.word[i].link_index or -1
                    if start and prev~=j then
                        local tail=box.word[i-1].str:match('([%.%,%!%?]+)$') or ''
                        substitute(box,{first=start,last=i-1},new..tail)
                        start=nil
                    end
                    if not start and j>=0 and j<#box.link and box.link[j].type==3 and box.link[j].id==id then
                        start=i
                        prev=j
                    end
                end
            elseif k<0 then
                local plain=true
                for i=first,last do if box.word[i].link_index>=0 then plain=false end end
                if plain then substitute(box,{first=first,last=last},new..' — '..desc..'.') end
            end
            box.current_width=0
        end
        return '«'..book..'», '..desc
    end
    if pre then return pre..'«'..name..'», '..desc end
    return title
end
local function enter(scr)
    local index=scr.active_page_index
    if index<0 or index>=#scr.page then return end
    local page=scr.page[index]
    if not page then return end
    if page.index<0 then
        if page.mode==4 then search_codices(scr,page) end
        return
    end
    local box=page.text_box
    if #box.word==0 then return end
    local state=last[index]
    if state and state.page==page and state.size==#box.word and state.title==page.header and state.first==box.word[0] then return end
    local header=page.header
    local title=material(caption(header,-1))
    translate(box)
    if page.mode==3 or page.mode==4 then title=artifact(box,title) end
    if title~=header then page.header=title end
    last[index]={page=page,size=#box.word,title=title,first=box.word[0]}
end
return {legends=enter,legend_list=list_draw,legend_item_text=art_text,legend_number=event_number,legend_creature=creature_case,legends_clear=function() last={} titles={} descriptions={} codex_index=nil end, translate_label=label,artifact_book=book}
end

