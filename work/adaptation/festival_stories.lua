-- A recital can name a different event, sometimes many years earlier.
-- Resolve it in the history vector. The year, people and place of the
-- subject must never be taken from the festival itself.
return function(G)
local F=G.festivals
local function subject(row,id)
    local e=row.tools.find(row.world.history.events,id)
    local now=row.event
    if not e or e.id>=now.id or e.year>now.year or (e.year==now.year and e.seconds>now.seconds) then return end
    local stamp,date=row.tools.dates(e)
    if not stamp then return end
    return {event=e,kind=df.history_event_type[e:getType()],stamp=G.uncap(stamp),date=G.uncap(date)}
end
local function english(stamp)
    local year=stamp:match('^in (%d+)$')
    if year then return 'в '..year..' году' end
    local month,y=stamp:match('^in (the .+) of (%d+)$')
    local label=month and G.d.when[month]
    if label then return G.uncap(label)..' '..y..' года' end
end

local function person(row,id)
    local w=row.world
    local hf=row.tools.find(w.history.figures,id)
    if not hf or (hf.sex~=0 and hf.sex~=1) or hf.race<0 or hf.race>=#w.raws.creatures.all then return end
    local race=w.raws.creatures.all[hf.race].name[0]
    local name=row.tools.proper(hf)
    if not name or not race or race=='' or race:find('[a-zA-Z]') then return end
    return {name=name,first=name:match('^[^ ]+'),race=race,female=hf.sex==0}
end
local function named(text,who,long)
    if not text or not who or text:find('[a-zA-Z.,«»()]') then return end
    local race=long and who.race or G.inflect(who.race,2)
    local role,first=text:match('^(.-) ([А-ЯЁ][^ ]*)')
    if not first or first~=who.first and (long or first~=G.generated_person_case(who.first,who.female,2)) then return end
    if role==race then return who.race end
    if role==race..' некромант' or role==race..'-некроманта' then return who.race..'-некромант' end
    if role==race..' мумия' then return 'мумия '..G.inflect(who.race,2) end
end
-- Use the same position lookup and instrumental as an actual appointment.
local function appointment(row,t,actor,role)
    local e=t.event
    if e.civ~=row.host.id or df.histfig_entity_link_type[e.link_type]~='POSITION' then return end
    local who=person(row,e.histfig)
    local label=named(actor,who,row.long)
    if not label then return end
    local fact
    G.offices.record(e,function(_,kind,actor,target)
        if kind=='promoted' then
            fact={kind=kind,actor=actor,target=target,date=t.date}
            return fact
        end
    end,false,row.tools.find)
    if not fact or not role or G.legend_office(role)~=fact.role then return end
    local function name() return who.name..' ('..label..')',who.female end
    return G.offices.compose(fact,row.parts,row.world,row.tools.find,name,row.tools.report)
end

local function promotion(row,t)
    local actor,role,group,stamp
    if row.long then
        actor,role,group,stamp=row.action:match('^the story of the ascension of the (.+) to the position of (.-) of (.-) (in .+)$')
        stamp=stamp and english(stamp)
    else
        actor,role,group,stamp=row.translated:match('^рассказыва[ею]т историю о восшествии (.+) на должность «([^«»]+)» %((.-)%) (.+) в$')
    end
    if stamp~=t.stamp or group~=row.group then return end
    local result=appointment(row,t,actor,role)
    if result then return 'рассказ о том, как '..table.concat(result,' ') end
end

local function site_label(n,shown)
    local name=G.generated_name(n)
    if not name or not shown then return end
    local base=G.lower(name)
    if G.inflect(base,6)==G.lower(shown) then return true end
    -- A participle in a compound name can be absent from the general
    -- adjective dictionary. Check its regular ending and the head.
    local stem,head=base:match('^([^ ]+)ый ([^ ]+)$')
    return head and stem..'ом '..G.inflect(head,6)==G.lower(shown)
end
local function death(row,t,line)
    local w,p,e=row.world,row.parts,t.event
    if row.long or e.victim_hf==e.slayer_hf or e.subregion<0 or e.subregion>=#w.world_data.regions then return end
    local region=w.world_data.regions[e.subregion]
    if not region or region.index~=e.subregion then return end
    local land=G.region_name(region.name)
    local site=row.tools.find(w.world_data.sites,e.site)
    local where,place=G.location(site,false),row.tools.proper(site)
    if not land or not where or not place then return end
    local victim=person(row,e.victim_hf)
    local slayer=person(row,e.slayer_hf)
    local a,b,displayed,program
    if line then
        if #p~=12 or line~='В программе — рассказ об убийстве' or p[6].kind~=0 or p[6].id~=e.victim_hf
            or p[7].link>=0 or p[7].new~='рукой' or p[8].kind~=0 or p[8].id~=e.slayer_hf
            or p[9].link>=0 or p[9].new~='в' or p[10].kind~=1 or p[10].id~=e.site
            or p[11].kind~=4 or p[11].id~=e.subregion or p[11].new~='('..land..')' or p[12].link>=0 then return end
        local stamp,after=p[12].new:match('^(.-), (.+)%.$')
        if stamp~=t.stamp then return end
        program='В программе — @, '..after..'.'
        a,b,displayed=p[6].new,p[8].new,p[10].new
    else
        local area,date
        a,b,displayed,area,date=row.translated:match('^рассказыва[ею]т историю об убийстве (.-) рукой (.-) в (.-) в краю «([^«»]+)» (.-)%. Рассказ звучит в поселении$')
        if area~=land or date~=t.date then return end
    end
    if not site_label(site.name,displayed) or not victim or not slayer
        or named(a,victim)~=victim.race or named(b,slayer)~=slayer.race then return end
    local killer=G.inflect(slayer.race,2)
    if killer==slayer.race then return end
    local result={t.date,victim.name..' ('..victim.race..')',victim.female and 'погибла от руки' or 'погиб от руки',
                  killer..' по имени '..slayer.name,where,place,'(край «'..land..'»).'}
    if line then return program,result end
    return 'рассказ о том, как '..table.concat(result,' ')
end

local function defeat(row,t,line)
    local e=row.parts
    local event=t.event
    if event.attacker_civ~=row.host.id or event.defender_civ~=event.site_civ
        or event.defender_civ==event.attacker_civ then return end
    local group=row.tools.find(row.world.entities.all,event.defender_civ)
    local site=row.tools.find(row.world.world_data.sites,event.site)
    local place=row.tools.proper(site)
    local name=group and group.type==1 and G.entity_name(group.name)
    local label=site and G.generated_name(site.name)
    if not name or not place or not label then return end
    local army='войска цивилизации «'..row.name..'»'
    if not line then
        local loser,where,winner,stamp=row.action:match('^the story of the defeat of (.-) and destruction of (.-) by (.-) (in .+)$')
        if loser~=name or where~=label or winner~=row.group or english(stamp)~=t.stamp then return end
        return 'рассказ о том, как '..t.date..' '..army..' разгромили сообщество «'..name..'» и разрушили поселение '..place..'.'
    end
    if #e~=11 or not e[5].raw:find('%. The event featured a telling of the story of the defeat of$')
        or e[6].kind~=6 or e[6].id~=event.defender_civ or e[6].raw~=name
        or e[7].link>=0 or e[7].raw~='and destruction of'
        or e[8].kind~=1 or e[8].id~=event.site or e[8].raw~=label
        or e[9].link>=0 or e[9].raw~='by'
        or e[10].kind~=6 or e[10].id~=event.attacker_civ or e[10].raw~=row.group or e[11].link>=0 then return end
    local stamp,tail=e[11].raw:match('^(in .-), (.+)%.$')
    local items=tail and G.festival_program(tail)
    if not items or english(stamp)~=t.stamp then return end
    return 'В программе — @, '..items..'.',{t.date..' сообщество','«'..name..'»',
        'потерпело поражение, а поселение',place,'разрушили войска цивилизации','«'..row.name..'».'}
end

function F.recital(row,ref)
    local t=subject(row,ref)
    if t and t.kind=='ADD_HF_ENTITY_LINK' then return promotion(row,t) end
    if t and t.kind=='HIST_FIGURE_DIED' then return death(row,t) end
    if t and t.kind=='WAR_DESTROYED_SITE' then return defeat(row,t) end
end

local function enthronement(row,t,line)
    local p,e=row.parts,t.event
    if #p~=9 or p[6].kind~=0 or p[6].id~=e.histfig or p[7].link>=0 or
        p[8].kind~=6 or p[8].id~=e.civ or p[9].link>=0 then return end
    local actor,role,group,stamp,before,after
    if row.long then
        if not p[5].raw:find('%. The event featured a telling of the story of the ascension of$') then return end
        actor=p[6].raw:match('^the (.+)$')
        role=p[7].raw:match('^to the position of (.-) of$')
        group=p[8].raw
        stamp,after=p[9].raw:match('^(in .-), (.+)%.$')
        stamp=stamp and english(stamp)
        before='В программе — '
        after=after and G.festival_program(after)
    else
        before=line:match('^(В программе — .-)рассказ о восшествии$')
        actor=p[6].new
        role=p[7].new:match('^на должность «([^«»]+)»$')
        group=p[8].new:match('^%((.-)%)$')
        stamp,after=p[9].new:match('^(.-), (.+)%.$')
    end
    if not before or not after or stamp~=t.stamp or group~=row.group then return end
    local parts=appointment(row,t,actor,role)
    if parts then return before..'@, '..after..'.',parts end
end
function F.telling(row,ref,line)
    local t=subject(row,ref)
    if t and t.kind=='ADD_HF_ENTITY_LINK' then return enthronement(row,t,line) end
    if t and t.kind=='HIST_FIGURE_DIED' then return death(row,t,line) end
    if t and t.kind=='WAR_DESTROYED_SITE' then return defeat(row,t,line) end
end
end
