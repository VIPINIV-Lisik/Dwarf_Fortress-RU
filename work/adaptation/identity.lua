-- Only edit presentation strings in the temporary identity picker.
return function(G)
local specialties={
    BLOWGUNMAN='Стрелок из духовой трубки',MASTER_BLOWGUNMAN='Мастер духовой трубки',
    MASTER_SPEARMAN='Мастер копья',MASTER_MACEMAN='Мастер булавы',MASTER_HAMMERMAN='Мастер молота',
    MASTER_AXEMAN='Мастер топора',MASTER_WRESTLER='Элитный борец',MERCENARY='Наёмник',
    LASHER='Воин с хлыстом',
    STRAND_EXTRACTOR='Добытчик нитей',MECHANIC='Механик',
    MONSTER_SLAYER='Истребитель чудовищ',BEAST_HUNTER='Охотник на чудовищ',
}
local function profession(job,raw)
    return specialties[job] or G.cap(G.adventure_profession(job,G.lower(raw)))
end
local function surname(s,race,caste)
    if not race or race<0 or caste==nil or caste<0 then return s end
    local all=df.global.world.raws.creatures.all
    if race>=#all then return s end
    local raw=all[race]
    if raw.creature_id~='DWARF' or caste>=#raw.caste then return s end
    local sex=raw.caste[caste].sex
    -- A generated dwarf compound has a patronymic suffix. The rendering
    -- hook does not always have the speaker's sex in the list of aliases.
    if not s:match('^[^ ]+ [А-ЯЁ][^ "«»]+$') then return s end
    if sex==0 then return (s:gsub('([оеё]в)$','%1а')) end
    if sex==1 then return (s:gsub('([оеё]в)а$','%1')) end
    return s
end
local function alias(s,id)
    if s:sub(1,1)=='«' then return s end
    local label=s:match('^"(.*)"$') or s
    local first,origin=label:match('^(.-) of (.+)$')
    first=(first or label):gsub('^[Tt]he ',''):gsub('^[Aa]n? ','')
    if first==label and not origin and label==s then return s end
    local full='«'..G.cap(first)..'»'
    if id then
        local given=id.name.first_name
        local start=given~='' and G.lower(first):find(' '..G.lower(given),1,true)
        if not start then start=first:find(' [А-ЯЁ]') end
        if start then
            local job=profession(df.profession[id.profession],first:sub(1,start-1))
            local name=surname(first:sub(start+1),id.race,id.caste)
            full='«'..name..'», '..G.lower(job)
        end
    end
    if origin and #origin>0 then full=full..' (родина — '..origin..')' end
    return full
end
local function alternate(s)
    if s:find('ё',1,true) then return (s:gsub('ё','е')) end
    return ''
end
local old_search={TRADER='торговый посредник',MONSTER_SLAYER='охотник на монстров'}
local function prepare(m)
    if not m.open or m.mode==1 then return end
    for _,it in ipairs(m.base_choice) do
        local src=it.print_name
        local dest
        if m.mode==2 then dest=profession(df.profession[it.prof],src)
        elseif m.mode==0 then dest=alias(src,it.iden)
        else dest=src end
        local old=it.simple_filter_name
        -- Earlier saves and search habits use the original profession labels.
        local alias=m.mode==2 and old_search[df.profession[it.prof]]
        if alias and not old:find(alias,1,true) then old=old..' '..alias end
        local norm=G.lower(dest)
        local extra=alternate(norm)
        if not old:find(norm,1,true) then old=old..' '..norm end
        if extra~='' and not old:find(extra,1,true) then old=old..' '..extra end
        if old~=it.simple_filter_name then it.simple_filter_name=old end
        if dest~=src then
            it.print_name=dest
            it.list_name=dest
        end
    end
end
local captions={
    {'Name: ','Имя: '},{'Origin: ','Родина: '},
    {'Profession: ','Профессия: '},{'Object of worship: ','Божество: '},
}
local function draw(m,w,h,text,paint)
    if w<110 or h<49 then return end
    local x=math.floor(w/2)-49
    local top=22
    if text(x+89,top,6)~='Отмена' then
        top=nil
        for y=2,h-15 do
            if text(x+89,y,6)=='Отмена' then top=y break end
        end
        if not top then return end
    end
    if m.mode==1 then
        for i,pair in ipairs(captions) do
            local y=top+1+i
            local old=G.trim(text(x,y,96))
            local prefix,target=pair[1],pair[2]
            if old:sub(1,#prefix)==prefix then
                local val=old:sub(#prefix+1)
                if i==3 then val=profession(df.profession[m.new_id_fake_unit],val)
                elseif i==1 then
                    local unit=dfhack.world.getAdventurer()
                    val=val:gsub('^"(.*)"$',function(name)
                        return '«'..(unit and surname(name,unit.race,unit.caste) or name)..'»'
                    end)
                end
                if #target+#val<=96 then paint(x,y,old,target..val) end
            end
        end
    elseif m.mode==2 or m.mode==0 then
        local first=math.max(m.scroll_position,0)
        for idx=first,#m.choice-1 do
            local y=top+6+(idx-first)*3
            if y>=h-7 then break end
            if text(x+1,y,2):find('^[a-zA-Z] $') then
                local target=m.choice[idx].print_name
                if #target<=90 then paint(x+3,y,G.trim(text(x+3,y,90)),target) end
            end
        end
    end
end
G.identity_draw=draw
return {identity_menu=prepare,identity_job=profession,identity_alias=alias}
end
