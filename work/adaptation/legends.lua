-- The final stage sees already laid-out words, including event labels that
-- contain their own links. Translate captions without replacing link objects.
return function(G)
local titles={}
local function lookup(id,sole)
    if not df or not df.global or not id or id<0 then return end
    local records=df.global.world.artifacts.all
    local record=id<#records and records[id] or nil
    if not record or record.id~=id then record=df.artifact_record.find(id) end
    if not record or record.id~=id then return end
    local item=record.item
    if not item then return end
    local cover=df.item_bookst:is_instance(item) and item.title~='' and item.title
    if cover and not sole then return cover end
    local ok,improvements=pcall(function() return item.improvements end)
    if not ok or not improvements then return end
    local work
    for _,im in ipairs(improvements) do
        local found,contents=pcall(function() return im.contents end)
        if found and contents and #contents>0 then
            if sole and (#contents>1 or work) then return end
            local key=contents[0]
            local wc=df.global.world.written_contents.all
            local w=key>=0 and key<#wc and wc[key] or nil
            if key>=0 and (not w or w.id~=key) then w=df.written_content.find(key) end
            if w and w.id==key and w.title~='' then
                if not sole then return w.title end
                work=w.title
            elseif sole then return end
        end
    end
    if work and (not cover or cover==work) then return work end
end
local function book(id)
    if not id then return end
    if titles[id]==nil then
        local good,raw=pcall(lookup,id)
        local name=good and raw and G.booktitle(raw)
        titles[id]=name and name:gsub('[«»]','"') or false
    end
    return titles[id]
end
G.codex_title=book
-- Recover the uncut written title only when this artifact has a single
-- work and the cover has not been renamed. Its own link supplies the ID.
local function page_title(box)
    if #box.word==0 then return end
    local k=box.word[0].link_index
    if k<0 or k>=#box.link or box.link[k].type~=3 then return end
    local ok,raw=pcall(lookup,box.link[k].id,true)
    if ok and raw then
        local text=G.booktitle(raw)
        if text~='' and not text:find('[a-zA-Z]') then return (text:gsub('[«»]','"')) end
    end
end
local function work_heading(s,title)
    if not title then return s end
    local a,b=s:match('^(Это [^«%.]+ «).-([»] объёмом в %d+ стр%..*)$')
    if not a then a,b=s:match('^(На предмете записан текст «).-(»%. Жанр .*)$') end
    if a then return a..title..b end
    return s
end
local function without(s)
    return (s:gsub('^[Tt]he ',''):gsub('^[Aa]n? ',''))
end
local function duel(x,y)
    return 'Поединок. Участники — '..without(x)..' и '..without(y)
end
local function battle(n,who,where)
    if n then
        n=n:gsub('^(%d+)([a-z]+)$',function(num,endpart)
            if endpart=='st' or endpart=='nd' or endpart=='rd' or endpart=='th' then return num..'-й' end
        end)
    end
    local prefix=n and n~='' and n..' набег' or 'Набег'
    return prefix..' на '..G.place(where,true)..'. Нападающий — '..G.english_label(without(who))
end
local function label(s)
    local x=without(s)
    local item,town=x:match('^Кража of (.-) at (.+)$')
    if item and not (item..town):find('[a-zA-Z]') then
        return 'Кража артефакта '..item..' в поселении '..town
    end
    local victim,site=x:match('^Похищение of the (.+) at (.+)$')
    if victim and not (victim..site):find('[a-zA-Z]') then
        return 'Похищение в поселении '..site..'. Жертва — '..victim
    end
    local ordinal,location=x:match('^(.-) *Кража at (.+)$')
    if location then
        local n=ordinal:match('^(%d+)st$') or ordinal:match('^(%d+)nd$')
            or ordinal:match('^(%d+)rd$') or ordinal:match('^(%d+)th$')
        local label=ordinal=='' and 'Кража' or (n and n..'-я' or G.d.ordf[ordinal] or G.agree(ordinal,2))..' кража'
        return label..'. Место — '..location
    end
    ordinal,location=x:match('^(.-) *Похищение at (.+)$')
    if location then
        local label=ordinal=='' and 'Похищение' or (ordinal=='Третий' and 'Третье' or G.agree(ordinal,3))..' похищение'
        return label..'. Место — '..location
    end
    local a,b=x:match('^Дуэль (.+) and (.+)$')
    local ordinal,l,r=x:match('^([^ ]+) Дуэль (.-) and (.+)$')
    if ordinal then return ordinal..' '..G.uncap(duel(l,r)) end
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
G.legend_event_label=label
-- Older artifact pages can have an untranslated material only in the
-- last sentence. Read it before the description strips any English plural.
local function inlaid_artifact(s)
    local intro,inlay,rim,spikes=s:match(
        '^(This is an? [^%.]+%. Все ремесленникство высшего качества%.) It is инкрустирован ([^%.]+) and обвит полосами '..
        '([^%.]+ кабошоны)%. Этот предмет угрожает шипами из ([^%.]+)%.$')
    local mat=spikes and G.d.pref[spikes] and G.material_name(spikes,'шипы',4):match('^шипы из (.+)$')
    if not mat then return end
    local body=G.relic_description(intro)
    local gems=G.gem_name(inlay)
    local band=G.gem_name(rim)
    if not gems or not band or (body..gems..band..mat):find('[a-zA-Z]') then return end
    return body..' Инкрустация — '..gems..'. По краю — '..band..'. Предмет усажен шипами из '..mat..'.'
end
local function material(s)
    if s:find('^This is an? ') then s=inlaid_artifact(s) or s end
    local text=s:gsub('^This — легендарный кодекс','Это легендарный кодекс')
    text=text:gsub('этоn изображение','изображение'):gsub('это хорошего исполнения изображение','умело выполненное изображение')
    text=G.old_parchment(G.old_slab(text))
    if text:find('статуэтка',1,true) or text:find('Предмет изображение of a',1,true) then text=G.old_figurine(text) end
    if text:find('[a-zA-Z]') and (text:find('^Это ') or text:find('^— легендарное изделие: ')) then
        text=G.old_instrument(text)
    end
    if text:find('пергаментный свиток',1,true) then
        text=text:gsub('^был легендарным пергаментный свиток из кожи ','— легендарное изделие: пергаментный свиток из кожи ')
        text=text:gsub('^был легендарным (.+) пергаментный свиток%.$',function(animal)
            if not animal:find('[a-zA-Z]') then
                return '— легендарное изделие: пергаментный свиток из кожи '..G.gen(animal)..'.'
            end
        end)
    end
    text=text:gsub('во время события «Кража of (.-) at (.-)»',function(relic,town)
        return 'во время события «Кража предмета "'..relic..'" в поселении "'..town..'"»'
    end)
    text=text:gsub('в области «the idea of source reliability»',function()
        return 'в области «'..G.terms.clause['the idea of source reliability']..'»'
    end)
    text=text:gsub('Все детали выполнены с непревзойдённым мастерством%.','Отделка безупречна.')
    text=text:gsub('Валки сделаны из ([^%.]+)%.',function(stone) return 'Валики сделаны из '..G.gen(stone)..'.' end)
    if text:find('-переплётный кодекс',1,true) then
        text=text:gsub('^This был легендарным ([^%.:]-)%-переплётный кодекс%.$',function(m)
            if G.cases[m] then return 'Это легендарный кодекс в переплёте из '..G.gen(m)..'.' end
        end)
        text=text:gsub('^был легендарным ([^%.:]-)%-переплётный кодекс',function(m) return '— легендарный кодекс в переплёте из '..G.gen(m) end)
        text=text:gsub('легендарное изделие: ([^%.:]-)%-переплётный кодекс',function(m) return 'легендарный кодекс в переплёте из '..G.gen(m) end)
        text=text:gsub('^Это ([^%.:]-)%-переплётный кодекс',function(m) return 'Это кодекс в переплёте из '..G.gen(m) end)
    end
    text=text:gsub('^This — легендарный кодекс','Это легендарный кодекс')
    text=text:gsub('^Это — легендарный кодекс','Это легендарный кодекс')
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
    text=text:gsub('large (.-) gem',function(v)
        if v=='хрусталь' then return G.material_name(v,'крупный самоцвет',1) end
        return 'крупный самоцвет из '..G.gen(v)
    end)
    text=text:gsub('large (.-) из ',function(v) return 'крупный камень ('..v..') из ' end)
    text=text:gsub('из кабана слоновая кость','из клыка кабана')
    text=text:gsub('из горный козёл рог','из рога горного козла')
    text=text:gsub('тролль слоновая костяное кольцо','кольцо из бивня тролля')
    text=text:gsub('small висмутовая бронза сапог','малый сапог из висмутовой бронзы')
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
local function zombie_name(species)
    if species:find('-',1,true) then return species..' (зомби)' end
    return species..'-зомби'
end
-- A nameless undead figure has a link to the individual, but DF prints
-- only a species. The noun supplies both case and grammatical gender.
local raised={['эльф']=true,['гоблин']=true,['дварф']=true,
    ['человек']=true,['горлак']=true,['кобольд']=true}
local function raised_label(s,left)
    local species,tail=s:match('^зомби ([^ ,%.]+)([%,%.]?)$')
    if not species then species,tail=s:match('^зомби — ([^ ,%.]+)([%,%.]?)$') end
    if not raised[species] then return s end
    local ix=G.governed_case(left) or 1
    if left:find(' тела$') or left:find(' тело$') then ix=2 end
    if left:find('дружбу с$') then ix=5 end
    return zombie_name(G.inflect(species,ix))..tail
end
function G.raised_figure(shown,race,index)
    if not raised[race] or not shown then return end
    if shown=='зомби '..race then return zombie_name(G.inflect(race,index)),false end
    local word=shown:match('^([^ ,%.]+)%-зомби[%,%.]?$')
    if not word then return end
    for i=1,6 do
        if G.inflect(race,i)==word then return zombie_name(G.inflect(race,index)),false end
    end
end
local function index_name(s)
    s=G.english_label(s)
    s=s:gsub(', зомби ([а-яёоп][а-яёоп %-]*)$',function(species) return ', '..zombie_name(species) end)
    s=s:gsub('тёмный ямы$','тёмные ямы'):gsub('тёмный крепость$','тёмная крепость')
    s=s:gsub('ский богиня$','ская богиня'):gsub('гномий богиня$','гномья богиня')
    s=s:gsub(', Шпиль подземного мира$',', шпиль преисподней')
    local head,animal,divinity=s:match('^(.*, )([^,]+) ([^ ]+)$')
    if not head then animal,divinity=s:match('^([^,]+) ([^ ]+)$') end
    if (divinity=='бог' or divinity=='богиня' or divinity=='божество') and G.cases[animal] and not G.d.peoples[animal] then
        s=(head or '')..divinity..' в облике '..G.inflect(animal,2)
    end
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
-- The native index truncates the text before we see it. Use the item's
-- actual subtype on both the index and its own page, never a partial word.
local uncut={['ил']=true,['песок']=true,['глинистый песок']=true,['чугун']=true,['известковое молоко']=true}
local function known_genitive(noun)
    if not noun or noun:find('[^абвгдеёжзийклмнопрстуфхцчшщъыьэюя %-]') then return end
    local genitive=G.inflect(noun,2)
    if genitive~=noun then return genitive end
end
local function artifact_label(raw,kind,def)
    if kind=='INSTRUMENT' and def and def.name and def.name~='' and
       not raw:find('[«»"]') and raw:sub(-#def.name-1)==' '..def.name then
        if raw:find('[a-zA-Z]') then
            local old=G.old_instrument('Это '..raw..'.')
            if not old:find('[a-zA-Z]') then return old:match('^Это (.+)%.$') end
            return
        end
        return G.instrument_name(raw,def),raw
    elseif kind=='TOTEM' then
        local creature=known_genitive(raw:match('^(.+) череп тотем$'))
        if creature then
            local name=creature=='человека' and 'человеческого черепа' or 'черепа '..creature
            return 'тотем из '..name,'череп '..creature..' тотем'
        end
    elseif kind=='HELM' then
        local creature=known_genitive(raw:match('^(.+) костяной шлем$'))
        if creature then return 'шлем из кости '..creature,'костяной шлем '..creature end
        local fibre=raw:match('^(.+) шапка$')
        local mat=known_genitive(fibre)
        if mat and G.material_name(fibre,'шапка',2)=='шапка из волокон '..mat then
            return 'шапка из '..mat
        end
    elseif kind=='SHIELD' and raw:match('^[^ ]+ый щит$') and known_genitive(raw) then
        return raw
    elseif kind=='SHOES' and raw:find(' носок$') then
        local fibre=raw:match('^(.+) носок$')
        local mat=known_genitive(fibre)
        if mat and G.material_name(fibre,'носок',1)=='носок из волокон '..mat then
            return 'носок из '..mat,'носок '..mat
        end
    elseif kind=='BOX' then
        local stone=raw:match('^(.+) кофр$')
        local mat=known_genitive(stone)
        -- The item pass may already have turned the material into an
        -- adjective. Only accept that wording for this exact stone.
        if mat then return 'кофр из '..mat,raw,nil,G.material_name(stone,'кофр',1) end
    elseif kind=='GEM' then
        local stone=raw:match('^превосходного качества (.+)$')
        local mat=known_genitive(stone)
        if not mat then return end
        if uncut[stone] then
            return 'крупный самоцвет превосходного качества из '..mat,raw,'крупный самоцвет из '..mat
        end
        local name=G.agree('крупный',G.gem_gender(stone))..' '..stone
        return name..' превосходного качества',raw,name
    elseif kind=='TRAPCOMP' then
        local metal=raw:match('^большой зубчатый (.+) диск$')
        if known_genitive(metal) then return 'большой зубчатый '..G.material_name(metal,'диск',1) end
        metal=raw:match('^гигантский (.+) лезвие топора$')
        if known_genitive(metal) then return 'гигантское '..G.material_name(metal,'лезвие топора',3) end
    end
end
local function art_text(raw,kind,def)
    local special,_,short=artifact_label(raw,kind,def)
    if special then return G.cap(short or special) end
    if kind=='FIGURINE' then
        local person=G.old_figurine(raw)
        if person~=raw then
            -- The subject is kept in full on the card. The list has
            -- room for the object and its material on two short lines.
            local mat=raw:match('^(.+) статуэтка of ')
            if known_genitive(mat) then return G.cap(G.material_name(mat,'статуэтка',2)) end
            return G.cap(person)
        end
    end
    if raw:find('пергаментный свиток',1,true) then
        local parchment=G.old_parchment(raw)
        if parchment~=raw then return G.cap(parchment) end
    end
    if kind=='SLAB' and G.old_slab(raw)~=raw then return G.cap(G.old_slab(raw)) end
    if kind=='BOOK' then
        local cover=raw:match('%(([^()]+)%-переплётный кодекс%)$') or raw:match('^([^()]+)%-переплётный кодекс$')
        if cover then return 'Кодекс в переплёте из '..G.gen(cover) end
    end
    local name=G.supply_text and G.supply_text(raw)
    if name and not name:find('[a-zA-Z]') then return G.cap(name) end
end
local function item_details(item)
    local t=item:getType()
    local kind,def=df.item_type[t]
    if kind=='INSTRUMENT' and item:getSubtype()>=0 then def=dfhack.items.getSubtypeDef(t,item:getSubtype()) end
    return dfhack.items.getDescription(item,0),kind,def
end
local function artifact_page(scr,page)
    local refs=scr.artifacts
    if not refs or page.index>=#refs then return end
    local id=refs[page.index]
    local all=df.global.world.artifacts.all
    local rec=id>=0 and id<#all and all[id]
    if not rec or rec.id~=id or not rec.item or (rec.name and (rec.name.nickname or '')~='') then return end
    local label,shown,_,variant=artifact_label(item_details(rec.item))
    return {id=id,item=rec.item,label=label,shown=shown,variant=variant}
end
local function artifact_paragraph(parts,card)
    if not card.seen then
        card.seen=true
        if #parts~=2 or parts[1].kind~=2 or parts[1].id~=card.id or parts[2].link>=0 then return end
        local lead='— легендарное изделие: '
        local shown=parts[2].new:match('^— легендарное изделие: (.+)%.$')
        if not shown or (card.shown and card.shown~=shown and card.variant~=shown) then return end
        if not card.shown then card.label=shown end
        card.shown=shown
        parts[2].new=lead..card.label..'.'
        card.body=true
    elseif card.body then
        card.body=false
        if #parts~=1 or parts[1].link>=0 then return end
        local lead='Это '..card.shown..'.'
        if parts[1].new:sub(1,#lead)==lead then
            local rest=parts[1].new:sub(#lead+1)
            local ok,text,images=pcall(G.artifact_details,rest,card.item)
            parts[1].new='Это '..card.label..'.'..(ok and text or rest)
            if ok then card.images=images end
        end
    elseif card.images and parts[1].link<0 then
        -- A scene with links to historical figures sits in a separate
        -- paragraph. Its unlinked lead still belongs to this exact item.
        local lead,mat,tail=parts[1].new:match('^(На предмете — [^%.]-изображение из )([^%.]+ лося)(%..*)$')
        if mat and card.images[mat] then parts[1].new=lead..card.images[mat]..tail end
    end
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
    if mode==3 and rec.name and (rec.name.nickname or '')~='' then return end
    local cached=descriptions[id]
    if cached and cached.rec==rec then return cached.text,cached.title end
    local new=art_text(item_details(rec.item))
    local name=mode==4 and codex_name(id) or nil
    descriptions[id]={rec=rec,text=new,title=name}
    return new,name
end
local function draw_item(x,y,w,h,old,new,text,paint,artifact)
    local width=math.min(w-x-2,21)
    if new=='Плита из необработанного адамантина' then new='Плита из сырого адамантина' end
    local first,second=G.fit_pack_name(new,width)
    if second then
        if y+1>h-3 or text(x,y+1,width):find('[^ ]') then return end
        local pen=dfhack.screen.readTile(x,y,false)
        if not pen then return end
        dfhack.screen.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},x,y+1,second,false)
    end
    paint(x,y,old,first)
    if artifact then
        -- DF sometimes draws the end of the old noun beyond the column,
        -- even across a scrollbar. Clear only matching Cyrillic letters.
        local tail=text(w-2,y,2)
        local letters=tail:match('^([абвгдеёжзийклмнопрстуфхцчшщъыьэюя]+) *$')
        if letters and G.lower(new):find(letters,1,true) then
            paint(w-2,y,letters,string.rep(' ',#letters))
        end
    end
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
            local label=text(3,y,x-5):gsub(' +$','')
            local era=G.epoch(label)
            if label~=era and #era<=x-5 then paint(3,y,label,era) end
        elseif item and old~='' then
            local valid,caption,name=pcall(description,scr,page,math.floor((y-13)/3))
            if valid and caption then
                draw_item(x,y,w,h,old,caption,text,paint,mode==3)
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
function G.necromancer(race)
    local form=necromancers[G.lower(race)]
    if form then return race..'-'..form end
end
local singular_heading={
    ['Известные убийства']='Известное убийство',['Прочие убийства']='Прочее убийство',['Убийства']='Убийство',
}
local function kill_heading(s)
    local amount=s:match('^(.+) Notable Kills?$')
    local prefix='Известные убийства'
    if not amount then
        amount=s:match('^(.+) Other Kills?$')
        prefix='Прочие убийства'
    end
    if not amount then amount=s:match('^(.+) Kills?$') prefix='Убийства' end
    local count=amount and (G.d.num[amount] or amount:match('^%d+$'))
    if not count then return end
    if count=='1' then prefix=singular_heading[prefix] end
    return prefix..': '..count
end
-- The native number rule consumes just the first token of e.g. "Four
-- hundred twenty-two", moving 4 into the suffix of a kill tally.
local function tally(s)
    local rest,marker,count=s:match('^(.-) (%(.%)): (%d+) —$')
    if not count then rest,count=s:match('^(.-) %((%d+)%) —$') end
    if not count or (marker and marker~='('..string.char(11)..')' and marker~='('..string.char(12)..')') then return s end
    local prefix=tonumber(count)
    local scaled,group,seen=0,prefix,false
    while true do
        local word,tail=rest:match('^([a-z%-]+) (.+)$')
        if not word then break end
        if word=='thousand' and scaled==0 and group>0 then
            scaled,group=group*1000,0
        elseif word=='hundred' and group>=1 and group<=9 then group=group*100
        elseif seen and word=='and' then -- optional connector
        elseif seen and G.d.num[word] and tonumber(G.d.num[word]) and group%100==0 then
            group=group+tonumber(G.d.num[word])
        else break end
        seen=true
        rest=tail
    end
    if rest:find('[a-zA-Z]') then
        -- Apostrophes and old creator names can survive the number rule.
        local role=G.terms.role[rest]
        rest=G.plural_creature(rest) or (role and role[1]) or rest
        if rest:find("'s",1,true) or rest:find(' of ',1,true) then rest=G.english_label(rest) end
    end
    rest=rest:gsub('^zombie (.+)$',zombie_name)
    if not marker then return rest..' ('..(scaled+group)..') —' end
    return rest..' '..marker..': '..(scaled+group)..' —'
end
local function undead(s)
    if s:find(' некромант ',1,true) then
        s=s:gsub('([^ ]+) некромант ',function(n)
            local form=G.necromancer(n)
            if form then return form..' ' end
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
local textiles={
    bodywear={'верхняя одежда',2},cloth={'ткань',2},headwear={'головные уборы',4},
    handwear={'перчатки',4},legwear={'штаны',4},footwear={'обувь',2},
}
local metal_goods={
    ['leg armor']={'поножи',4},['hand armor']={'латные рукавицы',4},
    ['foot armor']={'латная обувь',2},armor={'доспехи',4},ammunition={'боеприпасы',4},
    crafts={'поделки',4},
}
local old_equipment={
    ['бронежилет']='foot armor',['латная обувь']='foot armor',
    ['наручи']='hand armor',['латные рукавицы']='hand armor',
}
local function equipment(item)
    local material,kind=item:match('^([^ ]+) (.+)$')
    local metal=kind and metal_goods[old_equipment[kind] or kind]
    if metal and G.cases[material] then return G.material_name(material,metal[1],metal[2]) end
    local cloth,part=item:match('^(.+) ([a-z]+)$')
    local goods=textiles[part]
    if not goods then return end
    local owner=cloth:match('^кожа (.+)$')
    if owner then return goods[1]..' из кожи '..owner end
    local animal=cloth:match('^(.+) кожа$')
    if animal and G.cases[animal] then
        return goods[1]..' из кожи '..G.inflect(animal,2)
    end
    if G.cases[cloth] then return G.material_name(cloth,goods[1],goods[2]) end
end
local function goods(s)
    return (s:gsub('Товар — (.+)%.$',function(item)
        local species,n=item:match('^(.+) ([^ ]+)$')
        local name
        if n=='boxes' and G.cases[species] then
            name=G.material_name(species,'сундуки',4)
        elseif n=='crafts' then
            -- In «кость большой крысы» the whole species name is
            -- already genitive. The native order can also be reversed.
            local part,animal=species:match('^([^ ]+) (.+)$')
            local genitive=part=='кость' or part=='кожа' or part=='рог' or part=='панцирь'
            if not genitive then animal,part=species:match('^(.+) ([^ ]+)$') end
            local kind=({['кость']='кости',['кожа']='кожи',['рог']='рога',['панцирь']='панциря'})[part]
            if kind then name='поделки из '..kind..' '..(genitive and animal or G.inflect(animal,2)) end
        end
        if n and trade_parts[n] then name=trade_parts[n]..' '..G.inflect(species,2) end
        return 'Товар — '..(name or equipment(item) or G.supply_text(item) or item)..'.'
    end))
end
G.trade_goods=goods
-- On older pages the cover, its description and later references may
-- contain the same partially localized title. Resolve its original frame
-- through the book dictionary, including this world's subject names.
local partial_titles={
    ['Sacred Фолиант и Coming Беды']='The Sacred Tome and The Coming Troubles',
    ['Exploration of Мензурка']='An Exploration of the Beaker',
    ['Exploration of Стезя of Луна']='An Exploration of the Path of the Moon',
    ['Record of Свет of День']='A Record of the Light of Day',
    ['Course on Осадки и Реки']='A Course on Rainfall and Rivers',
    ['Смиренный Offering to Восхождение of Солнце']='A Humble Offering to the Rising of the Sun',
    ['Город и Other Topics']='The City and Other Topics',
    ['Give Me Орден of Леопарды']='Give Me The Order of Leopards',
    ['Особый Леса Uncovered']='The Special Forests Uncovered',
    ['Монастырь и More']='The Monastery and More',
    ['Мастер of Человек']='Master of the Human',
    ['Башня Easy Путь']='The Tower The Easy Way',
    ['Истинный Birdscurse']='The True Birdscurse',
}
local function recorded_title(s)
    local name=G.booktitle(s)
    if name:find('[a-zA-Z]') then
        local full=partial_titles[s] or s:gsub('^Смиренный Offering to ','Humble Offering to ')
            :gsub('^Раздумье on ','Meditation on ')
        if full~=s then name=G.booktitle(full) end
        if name:find('[a-zA-Z]') then return s end
    end
    return (name:gsub('[«»]','"'))
end
local function caption(s,kind)
    if kind==-1 or kind==0 then s=G.english_label(s) end
    if kind==-1 then s=index_name(s) end
    if kind==11 then
        local left,body,right=s:match('^(«?)(.-)(»?%.?)$')
        if left then return left..G.english_label(label(body))..right end
    end
    if kind~=3 and (s:find('^The ') or s:find('^Age of ') or s:find('^Эпоха ')) then s=G.epoch(s) end
    if kind==0 or kind==2 or kind==3 or kind==-1 then
        local capital=s:match('^The ')
        s=without(s)
        if capital then s=G.cap(s) end
        s=s:gsub(' the (.-)%-переплётный кодекс',function(m) return ' — кодекс с переплётом из '..G.gen(m) end)
        s=s:gsub(' the ', ', '):gsub(' , ', ', ')
        if kind==2 then s=s:gsub(', small бронза сапог([%.]?)$',', маленький бронзовый сапог%1') end
        s=undead(s)
        s=s:gsub('^zombie ','зомби — '):gsub('^Zombie ','Зомби — ')
        s=s:gsub('^Untitled','Без названия')
        if kind==3 then
            -- Sentence punctuation is sometimes part of the final linked
            -- word. It must not change the gender of a title's last noun.
            local title,stop=G.trim(s):match('^(.-)([.,]?)$')
            local quoted=title:match('^«([^«»]+)»$')
            if quoted and quoted:find('[a-zA-Z]') then
                s='«'..recorded_title(quoted)..'»'..stop
            else
                s=G.booktitle(title)..stop
            end
        end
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
G.legend_when=when
local creatures={}
for _,noun in ipairs(G.words('исчадие чудище огрица урод титан создание гигант вампир исполин великан громила зверь дьявол карга чудовище человек женщина мужчина демон огр ужас существо дракон дух призрак рух дварф',' ')) do
    creatures[noun]=true
end
local neuter={['исчадие']=true,['чудище']=true,['создание']=true,['чудовище']=true,['существо']=true}
local function creature_case(s,lead,governed)
    local adj,noun,rest=s:match('^([^ ]+) ([^ %.,!%?]+)(.*)$')
    if not noun or not creatures[noun] or not adj:match('^[абвгдеёжзийклмнопрстуфхцчшщъыьэюя%-]+$') then return s end
    local ix
    if governed==2 or lead:match('от руки$') or lead:match('от натиска$') or lead:match('от выстрела$')
       or lead:find('^разбивает ') or lead:find('^рассекает ') then
        if adj:find('[ое]го$') or adj:find('[ое]й$') then ix=2 end
    elseif governed==5 or lead:match('стычку с$') or lead:match('схватку с$') or lead:match('сражается с$') then
        if adj:find('[иы]м$') or adj:find('[ое]й$') then ix=5 end
    elseif governed==3 or lead:match(' к$') or lead:match('помогает$') or lead:match('в дар$') then
        if adj:find('[ое]му$') or adj:find('[ое]й$') then ix=3 end
    elseif governed==4 or lead:match('встречает$') or lead:match('нападает.- на$') or lead:match('убивает$') or lead:match('побеждает$') then
        if adj:find('[ую]ю$') or adj:find('[ое]го$') then
            ix=4
            if neuter[noun] then adj=adj:gsub('ого$','ое'):gsub('его$','ее')
            elseif noun=='ужас' then ix=2 end
        end
    end
    if not ix then return s end
    if adj~='большой' then adj=adj:gsub('([щшчж])ой$','%1ей') end
    return adj..' '..G.inflect(noun,ix)..rest
end
G.creature_descriptor=creature_case
local function unnamed(s)
    for _,lead in ipairs({'гибнет от руки','спасается от натиска','гибнет от выстрела','вступает в стычку с'}) do
        if s:sub(1,#lead+1)==lead..' ' then
            return lead..' '..creature_case(s:sub(#lead+2),lead)
        end
    end
    return s
end
-- Earlier worlds printed malformed action nouns in the final slot of
-- generated names. Compare the entire slot with the previous dictionary.
local former={}
for id,old in pairs(G.d.former_action or {}) do
    local row=G.name_roots[tonumber(id)+1]
    if row and row[16] then
        local key=old:gsub('[^ %-]+',G.cap)
        local last=key:match('[^ ]+$')
        former[last]=former[last] or {}
        former[last][key]=row[16]:gsub('[^ %-]+',G.cap)
    end
end
local function former_caption(s)
    local last,stop=s:match('^.* ([А-ЯЁ][а-нр-яёоп]+)([%.%,%!%?»:;"]* *)$')
    -- In the generated title "{1}, My Love" only the first part is
    -- the name. Keep the end of the title and its punctuation intact.
    if not last and s:find(', любовь моя',1,true) then
        last,stop=s:match('^«?[А-ЯЁ][А-ЯЁа-нр-яёоп %-]+ ([А-ЯЁ][а-нр-яёоп]+)(, любовь моя[%.%,%!%?»:;"]* *)$')
    end
    local forms=former[last]
    if not forms then return s end
    local name=s:sub(1,#s-#stop)
    if G.subject_caption(name:gsub('^«','')) then return s end
    local suffix
    for key in pairs(forms) do
        if name:sub(-#key-1)==' '..key and (not suffix or #key>#suffix) then suffix=key end
    end
    if not suffix then return s end
    local head=name:sub(1,-#suffix-1)
    if head:find('[А-ЯЁ][а-нр-яёоп%-]+ $') then return head..forms[suffix]..stop end
    return s
end
local function former_titles(p,prev,nextpart)
    local s=p.new
    if p.link>=0 and p.kind==0 then
        if not s:find(' — ',1,true) then return s end
        local title,role=s:match('^(.+ — [^,]+)(, .+,)$')
        return title and former_caption(title)..role or former_caption(s)
    end
    if p.link>=0 and p.kind<=7 then return former_caption(s) end
    if p.kind==11 then
        if s:find('"',1,true) then s=s:gsub('"([^"]+)"',function(t) return '"'..former_caption(t)..'"' end) end
        if s:find(' — ',1,true) then s=former_caption(s) end
    elseif p.link<0 then
        -- The same native clause appears in dated biographies and in an
        -- event recounted at a festival. A job in a site has a type 1 link.
        if prev and prev.kind==0 and nextpart and nextpart.kind==6 then
            local word,tail=s:match('^получает должность «([^«»]+)» (.+)$')
            if tail=='в' or tail=='в сообществе' then s=G.offices.accession(word)..' '..tail end
        end
        if prev and prev.kind==0 and nextpart and nextpart.kind==1 then
            local title=s:match('^создаёт ([А-ЯЁ][^«»]+) в$')
            if title and former_caption(title)~=title then return 'создаёт «'..former_caption(title)..'» в' end
        end
        local title,tail=s:match('^Тема произведения — ([А-ЯЁ][^«»%.]+)( как музыкальный жанр%..*)$')
        if title then return 'Тема произведения — '..former_caption(title)..tail end
    end
    if s:find('«',1,true) then
        s=s:gsub('«([^«»]+)»',function(t) return '«'..former_caption(t)..'»' end)
    end
    return s
end
local counted_motifs={
    ['two тронs']='два трона',
    ['four рогатые дыни']='четыре рогатые дыни',
    ['three спаржа']='три побега спаржи',
}
local stored={['was stored in']=true,['сохранён в']=true,['остаётся на хранении в']=true}
local function storage(parts,i)
    return i>1 and parts[i] and (parts[i].raw=='was stored in' or stored[parts[i].raw]
        and (parts[i-1].kind==2 or parts[i-1].kind==3))
end
local envy='завидует тем, кто продолжает жить. Мысль о том, как любой ценой продлить жизнь, становится навязчивой.'
local function envies_survivors(s)
    if s=='из зависти к бессмертным не может избавиться от мыслей о смерти и ищет любой способ продлить свою жизнь.'
        or s=='завидует бессмертным. Мысль о том, как любой ценой продлить жизнь, становится навязчивой.' then return true end
    if not s:find('^стал одержим идеей ') and not s:find('^became obsessed with ') then return false end
    -- Older pages translated the two possessives independently.
    local text=s:gsub('^стал одержим идеей ','became obsessed with ')
        :gsub(' собственной смертности и поисками способа продления ',' own mortality and sought to extend ')
        :gsub(' жизнь любой ценой ',' life by any means ')
    local reason=text:match('^became obsessed with [^ ]+ own mortality and sought to extend [^ ]+ life by any means (.+)%.$')
    return reason=='due to envy of those that live on' or reason=='из-за зависти тех, кто живет на'
        or reason=='из зависти к тем, кто продолжает жить'
end
local function localized(parts,idx)
    local p=parts[idx]
    local s=p.raw
    local left=parts[idx-1]
    local right=parts[idx+1]
    local k=p.kind
    if p.link<0 and s:find(' — ',1,true) then
        local name,tail=s:match('^(.+ — .+) (was a .+)$')
        if not name then name,tail=s:match('^(.+ — .+) (— [^%.]+%. Другого такого существа не было%. .+)$') end
        if name then s=former_caption(name)..' '..tail end
    end
    if p.link>=0 then
        if k==3 or (k==-1 and left and left.link<0 and
            (left.raw:find('свиток$') or left.raw:find('переплётный кодекс$'))) then
            local name=book(p.id)
            if name then
                -- A caption may already contain both quotes. Only leave it
                -- open when the closing quote belongs to the next fragment.
                local split=s:sub(1,1)=='«' and right and right.link<0 and right.raw:find('^ *»')
                local tail=s:match('([%.%,%!%?]+)$') or ''
                if name:find('[!?]$') and tail:sub(1,1)==name:sub(-1) then tail=tail:sub(2) end
                local close=split and '' or '»'
                s='«'..name..close..tail
            end
        end
        if k==0 and left and left.link<0 then
            s=creature_case(G.english_label(s,left.raw),left.raw)
        end
        s=caption(s,k)
        if k==0 and s:find('^зомби ') then
            s=raised_label(s,left and left.link<0 and left.raw or '')
        end
        if k==0 and right and right.raw=='ревнует.' then s=s:gsub("'s$",'') end
        if left and (left.raw=='was created in' or storage(parts,idx-1) or left.raw=='was lost in'
            or (left.raw=='in' or left.raw=='в') and storage(parts,idx-3)) then
            -- A location can end the sentence or precede the depositor.
            -- A terminal full stop belongs after the closing quotation mark.
            local place=s:gsub('%.$',''):gsub('^«(.*)»$','%1')
            s='«'..place..'»'..(right and '' or '.')
        end
        if left and left.raw=='встретился' and not s:find('%.$') then s=s..'.' end
        if right and (right.raw=='was created in' or storage(parts,idx+1) or right.raw=='was lost in')
            and not s:find('«',1,true) then s='«'..s..'»' end
        if left and (left.raw:find('and получил звание as ',1,true)
            or left.raw:find('and пользуется своими полномочиями as ',1,true)) then
            s='«'..s:gsub('%.$','')..'».'
        end
        return s
    end
    -- Old Legends pages can contain the same complete description as
    -- an item card. Never pass an isolated fragment of a link to it.
    if idx==2 and left.kind==2 and not right and G.relic_description then
        local label=s:match('^был легендарным ([^%.]+)%.$')
        if label and label:find('[a-zA-Z]') then
            local description=G.relic_description('This is a '..label..'.')
            local item=description and G.old_instrument(description):match('^Это (.+)%.$')
            if item and not item:find('[a-zA-Z]') then return '— легендарное изделие: '..item..'.' end
        end
    end
    if not left and not right and s:find('^This был легендарным .+ пергаментный свиток%.$') then
        local scroll=material(s:sub(#'This '+1)):match('^— легендарное изделие: (пергаментный свиток .+%.)$')
        if scroll then return 'Это легендарный '..scroll end
    end
    if not left and not right and s:find('^This is an? ') and G.relic_description then
        -- Early instrument records separate three decorations with a
        -- comma and a conjunction. Let the card parser see both verbs.
        local raw=s:gsub('(It is инкрустирован [^%.]+), украшен ','%1 and украшен ')
        local text=G.item_inlay(raw) or G.relic_description(raw)
        if text and raw:find(' копыто%.') then
            -- A picture following the improvement may leave a single
            -- material in the older card parser. Never cross a list here.
            text=text:gsub('из ([^%. ,]+) копыто%.','из копыта %1.')
        end
        if text and text:find('На нём ',1,true) then
            text=text:gsub('На нём ([^%.]+)%.',function(scene)
                if counted_motifs[scene] then return 'На нём '..counted_motifs[scene]..'.' end
            end)
        end
        if text and text:find('[a-zA-Z]') then text=G.old_instrument(text) end
        if text and text:find(' статуэтка of ',1,true) then
            text=text:gsub('^Это ([^%.]+) статуэтка of ',function(source)
                if G.cases[source] then return 'Это '..G.material_name(source,'статуэтка',2)..' of ' end
            end)
            text=G.old_figurine(text:gsub('Предмет этоn? изображение of ', 'Предмет изображение of '))
        end
        if text and text:find('На предмете это хорошего исполнения изображение of ',1,true) then
            text=text:gsub('На предмете это хорошего исполнения изображение of (.-) in ([^%.]+)%.',function(subject,source)
                subject=subject:gsub('^an? ','')
                if G.cases[subject] and G.cases[source] then
                    return 'На предмете — умело выполненное изображение из '..G.gen(source)..'. На нём '..subject..'.'
                end
            end)
        end
        if text and text:find('^Это ') and not text:find('[a-zA-Z]') then
            return (text:gsub('Размер рассчитан на ([^%.]+)%.',function(race)
                if G.cases[race] then return 'Размер рассчитан на '..G.inflect(race,4)..'.' end
            end))
        end
    end
    if not left and right and right.kind==0 then
        -- The byline ends immediately before the author link. Older
        -- versions joined it to the last word of the title.
        local n,book=s:match('^Текстовая часть состоит из an? (%d+) page +(.-) *за авторством *$')
        if book then
            local kind,title=book:match('^(.-) *, *озаглавленный как +(.+)$')
            if not kind then kind,title=book:match('^(.-) +под названием +(.+)$') end
            if kind and kind~='' and not kind:find('[a-zA-Z]') then
                local name=G.booktitle(title):gsub('[«»]','"')
                return 'Это '..kind..' «'..name..'» объёмом в '..n..' стр. Автор —'
            end
        end
    end
    if s:find('^This — легендарное изделие') then s=s:gsub('^This ','Это ') end
    if not left and not right and s:find(' Kills?$') then
        local title=kill_heading(s)
        if title then return title end
    end
    if not left and not right and (s:find('The musician ',1,true) or s:find('The instrument has ',1,true)) then
        local instrument=G.legend_instrument(s)
        if instrument then return instrument end
    end
    if s=='Убийцаs' then return 'Убийцы' end
    if s:find('Событие носит имя «',1,true) then
        s=s:gsub('Событие носит имя «([^«»]+)»',function(n) return 'Событие носит имя «'..label(n)..'»' end)
    end
    s=G.english_prose(s)
    if s:find('^пишет сочинение «.+» в$') and s:find('[a-zA-Z]') then
        s=s:gsub('«(.+)»',function(book) return '«'..G.booktitle(book)..'»' end)
    end
    if s:find('случай)',1,true) or s:find(' набег на ',1,true) or s:find(' разгром ',1,true) then
        s=s:gsub('(%d+)([a-z]+) ([^ ]+)',function(n,ending,what)
            if (what=='набег' or what=='разгром' or what:find('^случай%)'))
               and (ending=='st' or ending=='nd' or ending=='rd' or ending=='th') then
                return n..'-й '..what
            end
        end)
    end
    if s:find('^Age of ') or s:find('^The Age of ') then
        s=s:gsub('^(.-) — время,',function(age) return G.epoch(age)..' — время,' end)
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
        if stamp then
            local title=G.booktitle(work):gsub('«([^«»]+)»','"%1"')
            return when(stamp)..' появляется сочинение «'..title..'». Автор —'
        end
        stamp=s:match('^(In [^,]+,) was authored by$')
        if stamp then return when(stamp)..' появляется сочинение без названия. Автор —' end
    end
    if s=='in' and idx==3 and parts[1].raw:find('was authored by$') then
        return '. Место написания —'
    end
    if idx==1 and right and (right.kind==1 or right.kind==4) then
        if s:find(': %d+ —$') or s:find('%(%d+%) —$') then return tally(s) end
        local num,who=s:match('^([^ ]+) (.+) in$')
        local count=num and G.d.num[num]
        if count then
            if who:match(' %(['..string.char(11,12)..']%)$') then return tally(who..': '..count..' —') end
            return tally(who..' ('..count..') —')
        end
    end
    if s:find('^as "the ') then s=assumed(s) end
    if s=='formed a false friendship where each used the other for information in' then
        return 'притворяются друзьями, чтобы выведать друг у друга тайны в'
    end
    if s:find('Товар — ',1,true) then s=goods(s) end
    if left and (left.kind==0 or left.link>=0 and left.kind==-1 and s:find(', род%.')) then
        s=s:gsub('^son,','сын,'):gsub('^daughter,','дочь,')
    end
    if s:find('^был легендарным .+ пергаментный свиток%.$') then return material(s) end
    local sheet=s:match('^был легендарным (.+) свиток%.$')
    if sheet and not sheet:find('[a-zA-Z]') then
        local desc=sheet=='пергамент' and 'пергаментный свиток' or 'свиток из '..G.gen(sheet)
        return '— легендарное изделие: '..desc..'.'
    end
    if s:find('свиток ',1,true) then
        s=s:gsub('свиток верёвочного тростника','свиток из верёвочного тростника')
           :gsub('свиток папируса','свиток из папируса')
    end
    if s:find('верёвочный тростник headwear',1,true) then
        s=s:gsub('верёвочный тростник headwear','головные уборы из верёвочного тростника')
    end
    if s:find('^and шантажировал раскрытием растраты используя должность ') then
        local position=s:match('должность (.-) of$')
        local title=position and G.legend_office(position)
        if title and not title:find('[a-zA-Z]') and right and right.kind==6 then
            return 'Шантажист грозит предать огласке растрату на посту '..G.gen(title)..' в сообществе'
        end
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
    -- The page header is derived from this prose. A title can be entirely
    -- Cyrillic and still need the same declension as its codex index entry.
    if s:find('» объёмом в ',1,true) then
        s=s:gsub('«([^«»]+)» объёмом в ',function(title)
            return '«'..recorded_title(title)..'» объёмом в '
        end)
    elseif s:find('^На предмете записан текст «') and s:find('[a-zA-Z]') then
        s=s:gsub('^На предмете записан текст «([^«»]+)»%. Жанр ',function(title)
            return 'На предмете записан текст «'..recorded_title(title)..'». Жанр '
        end)
    end
    if s:find('сочинение «',1,true) or s:find('^создаёт «') or s:find('^пишет «') then
        s=s:gsub('«([^«»]+)»',function(title)
            return '«'..recorded_title(title)..'»'
        end)
    end
    if left and left.kind==0 and right and right.kind==1 then
        local role=G.trim(s):match('^восстаёт из мёртвых в облике «([a-z ]+)» в поселении$')
        local forms=role and G.terms.role[role]
        if forms then return 'восстаёт из мёртвых в облике '..forms[2]..' в поселении' end
    end
    if right and right.kind==1 and s:find(' as a part of ',1,true) then
        s=s:gsub('завершено строительство дороги «([^«»]+) as a part of ([^«»]+)»%. Она соединяет поселения',
            'завершено строительство участка «%1» дороги «%2». Он соединяет поселения')
    end
    if storage(parts,idx) then
        return right and right.kind==7 and 'остаётся на хранении в здании' or 'остаётся на хранении в местности'
    end
    if (s=='in' or s=='в') and storage(parts,idx-2) then return 'в поселении' end
    if s=='by' and (storage(parts,idx-2) or storage(parts,idx-4)) then return '. На хранение передаёт' end
    if left and left.kind==0 and envies_survivors(s) then return envy end
    if not s:find('[A-Za-z]') and not s:find('слоновая кость',1,true) and not s:find('слоновая костяное',1,true) and not s:find('встретился',1,true) and not s:find('местом."',1,true) and not s:find('авторством',1,true) and not s:find('Текст',1,true) and not s:find('Глава ',1,true) and not s:find('проза',1,true) and not s:find(',.',1,true) and not s:find('кодекс',1,true) and not s:find('Валки',1,true) and not s:find('непревзойдённым',1,true) and not s:find('Произведение',1,true) then return s end
    if idx==1 then s=when(s) end
    if s=='was created in' then return 'появляется в местности' end
    if s=='was lost in' then return 'теряется в местности' end
    if s=='by' and idx>=3 and parts[idx-2].raw=='was created in' then return '. Создатель —' end
    if s=='встретился' and right and right.raw:match('^the ') then return 'проводит встречу. Собеседник —' end
    local office=s:match('^and получил звание as (.+) of$') or s:match('^and пользуется своими полномочиями as (.+) of$')
    if office then
        return 'Инициатор встречи пользуется полномочиями на посту «'..G.legend_office(office)..'» в сообществе'
    end
    if s:find('became obsessed with ',1,true) then
        local head='became obsessed with [a-z]+ own mortality and sought to extend [a-z]+ life by any means '
        s=s:gsub(head..'due to envy of those that live on%.',envy):gsub(head..'из%-за зависти тех, кто живет на%.',envy)
            :gsub(head..'из зависти к тем, кто продолжает жить%.',envy)
    end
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
    ['отвергает']='отвергают',['основывает']='основывают',['присваивает']='присваивают',['заявляет']='заявляют',
    ['возводит']='возводят',['побеждает']='побеждают',['насаживает']='насаживают',
    ['устраивает']='устраивают',['завершает']='завершают',['уродует']='уродуют',
    ['рассказывает']='рассказывают',['снаряжает']='снаряжают',['объявляет']='объявляют',
    ['добавляет']='добавляют',['вмуровывает']='вмуровывают',['образуется']='образуются',
    ['заменяет']='заменяют',['делает']='делают',['воздвигает']='воздвигают',
    ['проламывает']='проламывают',['создаёт']='создают',['начинает']='начинают',
    ['учреждает']='учреждают',['вступает']='вступают',['возвращается']='возвращаются',
    ['переезжает']='переезжают',['исполняет']='исполняют',['восстанавливает']='восстанавливают',
    ['покупает']='покупают',['разрушает']='разрушают',
    ['становится']='становятся',['предлагает']='предлагают',['заключает']='заключают',
    ['подвешивает']='подвешивают',['проводит']='проводят',['привлекает']='привлекают',
}
local aftermath={
    ['и грабит']='и грабят',['и разрушает']='и разрушают',
    ['и захватывает']='и захватывают',['и ставит']='и ставят',
}
-- Use link type 6 and the date prefix to distinguish an entity acting as
-- subject from an object, a location, or the name of a person in a report.
local function agree_group(parts)
    if #parts<3 or parts[1].link>=0 or parts[2].kind~=6 or parts[3].link>=0 then return end
    local date=parts[1].new
    if date~='В незапамятные времена' and not date:find(' %d+ год[ау]$') then return end
    -- Older pages already pluralised the victory, but left the second
    -- verb singular. The defeated community is never its subject.
    if parts[3].new~='побеждают' and not G.plural_group(parts[2].new) then return end
    local idx=3
    if parts[3].new=='из' and #parts>=5 and parts[4].kind==6 then idx=5 end
    local p=parts[idx]
    if p.link>=0 then return end
    local prefix,rest='',p.new
    if rest:find('^зверски ') then prefix='зверски ' rest=rest:sub(#prefix+1) end
    local verb,tail=rest:match('^([^ %.,]+)(.*)$')
    if plural_verb[verb] then p.new=prefix..plural_verb[verb]..tail end
    if (verb=='побеждает' or verb=='побеждают') and parts[idx+1] and parts[idx+1].kind==6 then
        local nextpart=parts[idx+2]
        if nextpart and nextpart.new=='из' and parts[idx+3] and parts[idx+3].kind==6 then nextpart=parts[idx+4] end
        if nextpart and nextpart.link<0 then
            nextpart.new=aftermath[nextpart.new] or nextpart.new
        end
    end
end
-- The same tale has separate renderings in the list of performances and
-- in the ceremony. The latter has links for both people and both places.
local function story_of_shot(p)
    if #p==5 and p[2].kind==6 and p[4].kind==1 and p[3].link<0 and p[5].link<0 then
        local target,shooter,site,region,season,year=p[3].new:match(
            '^held the story of the shooting of (.-) by (.-) in (.-) in (.-) in (the [a-z ]+) of (%d+) in$')
        local event=p[5].new:match('^as part of (.+)%.$')
        if not (event and season and G.d.when[season]) then return end
        local date=G.uncap(G.d.when[season])..' '..year..' года'
        p[3].new='представляет сказание на празднике «'..event..'» в поселении'
        p[4].new='«'..p[4].new..'».'
        p[5].new='Дело происходит '..date..' в поселении «'..site..'» в краю «'..region
            ..'». Цель выстрела — '..G.english_label(without(target))..', стрелок — '..G.english_label(without(shooter))..'.'
    elseif #p==13 and p[6].kind==0 and p[8].kind==0 and p[10].kind==1 and p[12].kind==4
        and p[5].link<0 and p[7].new=='by' and p[9].new=='in' and p[11].new=='in' and p[13].link<0 then
        local lead=G.trim(p[5].new):match('^(.-) The event featured a telling of the story of the shooting of$')
        local season,year,work=p[13].new:match('^in (the [a-z ]+) of (%d+), costumes, banners and a recital of (.+)%.$')
        if not (lead and season and G.d.when[season]) then return end
        p[5].new=lead..' Звучит рассказ о выстреле. Цель —'
        p[6].new=G.trim(p[6].new)..','
        p[7].new='стрелок —'
        p[8].new=G.trim(p[8].new)..'.'
        p[9].new='Дело происходит в поселении'
        p[10].new='«'..p[10].new..'»'
        p[11].new='в краю'
        p[12].new='«'..p[12].new..'»'
        p[13].new=G.uncap(G.d.when[season])..' '..year..' года. В обряде используют костюмы и знамёна. Читают произведение «'..G.booktitle(work)..'».'
    end
end
-- A title may itself quote a subject or a place. Keep the outer pair
-- around the work even when its last character is a question mark.
local function inner_quotes(s)
    return (s:gsub('«([^«»]*)«([^«»]+)»([^«»]*)»','«%1"%2"%3»'))
end
-- The first chapter can share a slot with the number of chapters. The
-- chapter pass splits the subject from its date, so finish the two parts
-- together and keep the original links to the writer, person and site.
local function book_parts(parts,journal)
    -- Older pages leave blank words after a translated run. These pad
    -- both the topic and the linked figure before the chapter pass.
    for i,word in ipairs(parts) do
        word.new=G.trim(word.new)
        if journal and (word.kind==2 or word.kind==3) then word.cited=journal:book_reference(word) end
        if journal and word.kind==0 and i>4 and (parts[i-4].kind==2 or parts[i-4].kind==3)
            and parts[i-2].kind==0 and (parts[i-1].new=='to' or parts[i-1].new=='Получатель —') then
            word.dative=journal:book_recipient(word)
        end
    end
    G.legend_chapters(parts)
    for i,word in ipairs(parts) do
        if word.link<0 then
            if word.new:find('settling of$') then
                local a,b,c,d=table.unpack(parts,i+1,i+4)
                if d and a.kind==0 and b.link<0 and b.new=='in' and (c.kind==1 or c.kind==4) and d.link<0 then
                    local date,tail=d.new:match('^([^%.]+)%. *(.*)$')
                    local year=date and date:match('^in (%d+)$')
                    local stamp=year and 'в '..year..' году'
                    local season,y=G.trim(d.raw or ''):match('^in (the [a-z ]+) of (%d+)%.')
                    if season and G.d.whenl[season] and date==G.d.whenl[season]..' '..y..' года' then stamp=date end
                    local prefix,ord=word.new:match('^(.-)The ([^ ]+) глава охватывает the settling of$')
                    local chapter=ord and (prefix=='' or prefix:match('%. $')) and G.d.chapter[ord]
                    if stamp and (chapter or word.new=='Тема произведения — settling of') then
                        word.new=chapter and prefix..chapter..'. '..G.cap(stamp) or 'В произведении рассказано, как '..stamp
                        b.new=c.kind==4 and 'обосновывается в краю' or 'обосновывается в поселении'
                        c.new='«'..c.new..'».'
                        d.new=tail
                    end
                end
            end
            if word.new:find('Работа состоит из [a-z]+ главы%. Глава ') then
                word.new=G.book(word.new)
            end
            if word.new:find('In order to pursue scholarship ',1,true) then
                local a,b,c=table.unpack(parts,i+1,i+3)
                local lead,date=word.new:match('^(.*%. )In order to pursue scholarship ([^%.]+ %d+ год[ау])$')
                if lead and c and a.kind==0 and b.link<0 and b.new=='переезжает учиться в поселение'
                    and c.kind==1 and c.new:find('^«[^«»]+»%.$') then
                    word.new=lead..G.cap(date)
                    c.new=c.new:sub(1,-2)..', '..G.terms.clause['in order to pursue scholarship']..'.'
                end
            end
            word.new=inner_quotes(word.new)
        end
    end
end
-- The native conviction templates have already resolved the number from
-- D/num. Only inflect the fixed unit after a prison term, never a link.
-- A transformed character can carry both the original species and the
-- creature form in the same link. Do not treat either as part of the name.
local transformed={['окаянное создание']=true,['погребённый труп']=true,['тёмный зомби']=true}
local function figure_caption(s)
    local race,form,name,stop=s:match('^([^ ]+) ([^ ]+ [^ ]+) ([А-ЯЁ][А-ЯЁа-нр-яёоп %-]*)([.,]?)$')
    if not transformed[form] or not G.cases[G.uncap(race)] then return s end
    return name..' ('..G.uncap(race)..', '..form..')'..stop
end
local function duration(s,prev)
    if prev and prev.kind==6 then
        s=s:gsub('^(%([^()]*, )(%d+) по настоящее время%)$','%1с %2 года по настоящее время)')
    end
    if not s:find('срок в ',1,true) then return s end
    return (s:gsub('(срок в )(%d+) ([^ .]+)%.',function(prefix,count,word)
        if word~='лет' and word~='дней' then return end
        local n=tonumber(count)
        if n%100>=11 and n%100<=14 then return end
        if n%10==1 then word=word=='лет' and 'год' or 'день'
        elseif n%10>=2 and n%10<=4 then word=word=='лет' and 'года' or 'дня'
        else return end
        return prefix..count..' '..word..'.'
    end))
end
-- A translated artifact history can reuse more word slots than the
-- Russian caption needs. Ignore empty slots only in the matching view.
-- The original box and the first/last positions of each link stay intact.
local function artifact_slots(parts)
    if #parts<4 or parts[1].link>=0 then return end
    local stamp=parts[1].raw
    if not (stamp:find('^ *In ') or stamp:find(' %d+ год[ау]') or stamp:find('^ *В незапамятные времена')) then return end
    for i=2,math.min(#parts,8) do
        if parts[i].kind==2 or parts[i].kind==3 then
            for j=#parts,1,-1 do
                local part=parts[j]
                if part.tmp[1]=='' or part.tmp[#part.tmp]=='' then
                    part.raw=G.trim(part.raw)
                    if part.link<0 and part.raw=='' then table.remove(parts,j) end
                end
            end
            return
        end
    end
end
local function paragraph(box,parts,journal,work,card,narrate)
    if #parts==0 then return false end
    local changed=false
    local padded=false
    for i,p in ipairs(parts) do
        p.raw=table.concat(p.tmp,' ')
        if p.tmp[1]=='' or p.tmp[#p.tmp]=='' then padded=true end
    end
    if padded then artifact_slots(parts) end
    for i,p in ipairs(parts) do p.new=localized(parts,i) end
    if parts[1].new:find('Автор',1,true) or parts[1].new:find('Текст',1,true) then
        book_parts(parts,journal)
    end
    if work and parts[1].link<0 then parts[1].new=work_heading(parts[1].new,work) end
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
    story_of_shot(parts)
    G.annals(parts,journal and not journal.artifact and journal or nil)
    for i,p in ipairs(parts) do
        local prev=parts[i-1]
        if p.link<0 then p.new=duration(p.new,prev) end
        -- A second meeting can be rendered by the native dictionary,
        -- without going through the English intrigue handler.
        local other=parts[i+1]
        if p.link<0 and p.new=='проводит встречу. Собеседник —' and prev and prev.kind==0
            and other and other.kind==0 and G.chronicle.actor_form(prev.id) then
            local name=G.gloss_case(other.new:gsub('[.,]$',''),5)
            if name then
                p.new='встречается с'
                other.new=name..(other.new:match('[.,]$') or '')
            end
        end
        p.new=former_titles(p,prev,parts[i+1])
        if p.kind==3 then p.new=inner_quotes(p.new) end
        if p.kind==6 and prev and prev.new:find('^Шантажист грозит предать огласке растрату на посту ') then
            local name=G.trim(p.new):gsub('%.$',''):gsub('^«(.*)»$','%1')
            p.new='«'..name..'».'
        end
    end
    agree_group(parts)
    if card then artifact_paragraph(parts,card) end
    if journal then journal:observe(parts) end
    -- Keep the original predicates for journal:finish. A confirmed world
    -- event can still replace the entire line, including names and places.
    local past=narrate and narrate(parts)
    for i,p in ipairs(parts) do
        local text=past and past[i] or p.new
        if p.kind==0 and p.link>=0 and text:find(' ',1,true) then text=figure_caption(text) end
        if text~=p.raw then
            substitute(box,p,text)
            changed=true
        end
    end
    return changed
end
local function translate(box,journal,work,card,header)
    local p={}
    local narrate=G.legend_narrator(header,journal)
    local current,changed=nil,false
    for i,w in ipairs(box.word) do
        if w.flags.NEW_LINE or w.flags.BLANK_LINE then
            changed=paragraph(box,p,journal,work,card,narrate) or changed
            p={}
            current=nil
        end
        if not (w.str=='' and (w.flags.NEW_LINE or w.flags.BLANK_LINE or w.flags.INDENT)) then
        local k=w.link_index
        if not current or k~=current.link then
            local kind=k>=0 and k<#box.link and box.link[k].type or -1
              local ref=k>=0 and k<#box.link and kind>=-1 and kind<=7
            current={link=k,kind=kind,tmp={},first=i,last=i,id=ref and box.link[k].id or nil}
            if kind==7 then current.structure=box.link[k].subid end
            p[#p+1]=current
        end
        current.tmp[#current.tmp+1]=w.str
        current.last=i
        end
    end
    changed=paragraph(box,p,journal,work,card,narrate) or changed
    if journal then changed=journal:finish(box,substitute) or changed end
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
    if name=='Это' and title:find('^Без названия, ') then return 'Без названия, '..desc end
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
    G.chronicle.step()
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
    local work=page.mode==4 and page_title(box)
    local card
    if page.mode==3 then
        local ok,record=pcall(artifact_page,scr,page)
        if ok then card=record end
    end
    translate(box,G.chronicle.page(scr,page),work,card,header)
    if page.mode==3 or page.mode==4 then title=artifact(box,title) end
    if title~=header then page.header=title end
    last[index]={page=page,size=#box.word,title=title,first=box.word[0]}
end
return {legends=enter,legend_list=list_draw,legend_item_text=art_text,legend_number=event_number,legend_creature=creature_case,legends_clear=function() last={} titles={} descriptions={} codex_index=nil G.chronicle.clear() G.clear_subjects() end, translate_label=label,artifact_book=book}
end

