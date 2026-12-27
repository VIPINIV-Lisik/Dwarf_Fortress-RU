-- Combat reports consist of a main action, possessions and zero or more
-- descriptions of its effects. Work only on a copy of the displayed text.
return function(G)
local function inflect(str,i)
    return G.inflect(str,i or 1)
end
local function actor(src,c)
    local s=G.report_actor(src)
    if s=='Вы' or s=='You' then return ({'вы','вас','вам','вас','вами','вас'})[c or 1] end
    local name,num=s:match('^(.-)( %d+)$')
    if name then
        local common=G.lower(name)
        return inflect(G.cases[common] and common or G.uncap(name),c)..num
    end
    if G.cases[G.uncap(s)] then return inflect(G.uncap(s),c) end
    return inflect(s,c)
end
local normalized={
    ['верх тела']='верхняя часть тела',['низ тела']='нижняя часть тела',
    ['жир']='жировая ткань',['левую ступня']='левая ступня',['правую ступня']='правая ступня',
    ['левую кисть']='левая кисть',['правую кисть']='правая кисть',
    ['левая кисть руки']='левая кисть',['правая кисть руки']='правая кисть',
    ['шею']='шея',['голову']='голова',['левое истинное реброs']='левые истинные рёбра',
    ['правое истинное реброs']='правые истинные рёбра',['левое ложное реброs']='левые ложные рёбра',
    ['правое ложное реброs']='правые ложные рёбра',
    ['левое свободное реброs']='левые свободные рёбра',['правое свободное реброs']='правые свободные рёбра',
    ['it']='эту часть тела',['the part']='эту часть тела',
}
local function part(s,index)
    local p=G.trim(s):gsub('^[Tt]he ',''):gsub('^an? ','')
    local first,second=p:match('^(.-), (.+)$')
    if first and second then
        local name=first:gsub(' палец ноги$',' палец')
        return part(name,index)..' '..part(second,2)
    end
    local owner,object=p:match("^(.-)'s (.+)$")
    if owner then return part(object,index)..' '..part(owner,2) end
    local pre,x,post=p:match('^([xX«%{%(<>%[%]%*%+%-%=]+)(.-)([xX»%}%)<>%[%]%*%+%-%=]+)$')
    if pre then return pre..part(x,index)..post end
    local size,gear=p:match('^([a-z]+) (.+)$')
    if size and (size=='small' or size=='large') then
        local title=G.item_name(gear) or gear
        return inflect(title,index)..(size=='small' and ' малого размера' or ' большого размера')
    end
    local raw=normalized[p] or p
    if raw:find('[A-Za-z]') then raw=G.thing(raw) end
    local noun=G.item_name(raw) or raw
    return inflect(noun,index)
end
local function weapon(s)
    if not s then return '' end
    local raw=G.trim(s)
    local tip,blade=raw:match('^(.-) of [^ ]+ (.+)$')
    if tip then
        if tip:gsub('^the ','')=='плоская сторона' then return 'плашмя '..part(blade,5) end
        return part(tip,5)..' '..part(blade,2)
    end
    if raw=='левая кисть' then return 'левой рукой' end
    if raw=='правая кисть' then return 'правой рукой' end
    if raw=='левая ступня' then return 'левой ногой' end
    if raw=='правая ступня' then return 'правой ногой' end
    return part(raw,5)
end
local simple={
    ['attacks']='атакует',['charges at']='бросается на',['misses']='не попадает в',
    ['collides with']='сталкивается с',['strikes at']='пытается ударить',
}
local events={
    ['latches on firmly']='мёртвой хваткой вцепляется в цель',
    ['has оглушены']='на время теряет ориентацию',['has снова оглушены']='снова теряет ориентацию',
    ['has впадаете в ярость']='впадает в ярость',['has истёк кровью']='умирает от потери крови',
    ['has задохнулся']='задыхается и умирает',['has был сражён']='погибает в бою',
    ['is с трудом дышит']='тяжело дышит',['looks тошнит']='испытывает приступ тошноты',
    ['looks тошнит ещё сильнее']='испытывает ещё более сильную тошноту',
    ['is дышит всё тяжелее']='дышит всё тяжелее',['теряет out']='теряет сознание',
    ['has без сознания']='теряет сознание',
    ['теряет out from exhaustion']='теряет сознание от истощения',['gives in to pain']='теряет сознание от боли',
    ['is knocked over']='падает с ног',['отскакивает backward']='отскакивает назад',
    ['is knocked over and tumbles backward']='падает и кувырком откатывается назад',
    ['is propelled away']='отлетает в сторону',['has been stunned']='на время теряет ориентацию',
    ['is stunned again']='снова теряет ориентацию',['is stunned']='на время теряет ориентацию',
    ['is propelled backward']='отлетает назад',['is knocked unconscious']='теряет сознание',
    ['is having trouble breathing']='тяжело дышит',['looks sick']='испытывает приступ тошноты',
    ['has bled to death']='умирает от потери крови',['has been struck down']='погибает в бою',
    ['has растаял']='плавится',['has melted']='плавится',
    ['has застрелен']='погибает от выстрела',['has been shot and killed']='погибает от выстрела',
    ['has сгорел']='сгорает',['has burned to death']='сгорает заживо',
    ['has drowned']='тонет',['has задохнулась']='погибает от удушья',
}
local evasions={
    ['jumps away']='отпрыгивает',['scrambles away']='отскакивает в сторону',
    ['rolls away']='откатывается в сторону',['dodges']='уворачивается',
    ['jumps aside']='отпрыгивает в сторону',['leaps away']='отскакивает в сторону',
}
for en,ru in pairs(evasions) do events[en]=ru end
local function status(s)
    local shot,person=s:match('^[Tt]he flying (.-) misses (.+)$')
    if shot then return part(shot)..' пролетает мимо '..actor(person,2) end
    local evade,move,missile=s:match('^(.-) ([a-z ]+) from [Tt]he flying (.+)$')
    if evade and evasions[move] then return actor(evade)..' '..evasions[move]..', уклоняясь от '..part(missile,2) end
    local venom,victim=s:match("^(.+) проникает в (.-)'s .- кровяной$")
    if venom then return venom..' попадает в кровь '..actor(victim,2) end
    local target,cloud=s:match('^(.-) is caught in a burst of (.+)$')
    if target then return actor(target)..' попадает под выброс '..part(cloud,2) end
    target,cloud=s:match('^(.-) is caught in a cloud of (.+)$')
    if target then return actor(target)..' попадает в облако '..part(cloud,2) end
    target,cloud=s:match('^(.-) breathes (.+)$')
    if target then
        if cloud=='огонь' or cloud=='fire' then return actor(target)..' изрыгает пламя' end
        return actor(target)..' выдыхает '..part(cloud,4)
    end
    local stopped=s:match("^(.-)'s не удаётся завершить атаку$")
    if stopped then return actor(stopped,3)..' не удаётся завершить атаку' end
    local subject,meaning=s:match('^The (.-) (крепко застревает в ране)$')
    if not subject then subject,meaning=s:match('^The (.-) (ломается)$') end
    if subject then return part(subject)..' '..meaning end
    local who,other,verb=s:match('^(.+) attacks (.+) but [^ ]+ (.+)$')
    if who and evasions[verb] then return actor(who)..' атакует, но '..actor(other)..' '..evasions[verb] end
    local fighter,label=s:match('^(.-) gains possession of the (.+)$')
    if fighter then return actor(fighter)..' завладевает '..part(label,5) end
    fighter,label=s:match('^(.-) tries извлечь the (.+)$')
    if fighter then return actor(fighter)..' пытается извлечь '..part(label,4) end
    fighter,label=s:match('^(.-) pulls за застрявший (.+)$')
    if fighter then return actor(fighter)..' тянет застрявшее оружие — '..part(label,4) end
    fighter,label=s:match('^(.-) теряет захват (.+)$')
    if fighter then return actor(fighter)..' выпускает из рук '..part(label,4) end
    for v,ru in pairs(events) do
        if s:sub(-#v-1)==' '..v then return actor(s:sub(1,-#v-2))..' '..ru end
    end
    for v,ru in pairs(simple) do
        local pos=s:find(' '..v..' ',1,true)
        if pos and not s:find(' but ',1,true) then
            return actor(s:sub(1,pos-1))..' '..ru..' '..actor(s:sub(pos+#v+2),v=='collides with' and 5 or 4)
        end
    end
end
local tissues={
    ['ушиблена']='ушиб',['разорвана']='разрыв',['разорвано']='разрыв',['разорван']='разрыв',
    ['надорвана']='надрыв',['сломана']='перелом',['перебита']='разрыв',
    ['bruised']='ушиб',['torn']='разрыв',['severed']='рассечение',['fractured']='трещина',
    ['opened by the attack']='повреждение',['раздроблена']='раздробление',
}
local function hurt(s)
    if not s:find(' has been ',1,true) and not s:find(' have been ',1,true) then return end
    if G.uncap(s)=='множество нервов have been severed' then return 'повреждение множества нервов' end
    local sequence=s:gsub(' and ','\1'):gsub('( has been [^,]+), ','%1\1'):gsub('( have been [^,]+), ','%1\1')
    if sequence~=s then
        local lines={}
        for fragment in (sequence..'\1'):gmatch('(.-)\1') do
            local x=hurt(fragment)
            if not x then return end
            lines[#lines+1]=x
        end
        return G.list(lines)
    end
    local name,injury=s:match('^(.+) has been (.+)$')
    if not name or not tissues[injury] then return end
    local body,where=name:match('^(.-) in the (.+)$')
    return tissues[injury]..' '..part(G.uncap(body or name),2)..(where and ' в области '..part(where,2) or '')
end
local effects={
    ['ушибая']='ушибая',['bruising']='ушибая',['разрывая на части']='разрывая в клочья',
    ['разрывая']='надрывая',['tearing']='надрывая',['разбивая']='дробя',['ломая']='ломая',
    ['fracturing']='ломая',['повреждая']='повреждая',['разрывая на куски']='разрывая на куски',
    ['вскрывая']='рассекая',['прокусывая']='прокусывая',['рассекая']='рассекая',
    ['вдавливая']='вдавливая',['пронзая']='пронзая',['пробивая']='пробивая',['denting']='сминая',
    ['перерезая']='перерезая',['перебивая']='перебивая',['оставляя вмятину в']='оставляя вмятину в',
}
local function effect(s)
    local organs=s:match('^расплёскивая [^ ]+ (.+)$')
    if organs then return 'выпуская наружу '..part(organs,4) end
    local joint=s:match('^the (.-) collapses$')
    if joint then return part(joint)..' не выдерживает' end
    local bone,tissue=s:match('^защемляя (.-) through the (.+)$')
    if bone then return 'вдавливая '..part(bone,4)..' в '..part(tissue,4) end
    if s=='раненая часть тела collapses' then return 'повреждённая часть тела разрушается' end
    if s=='разрывая it' then return 'надрывая ткань' end
    if s=='повреждая it' then return 'повреждая эту часть тела' end
    if s=='но атака проходит мимо' then return s end
    if s:find('^но удар отражает ') then
        local a,b=s:match("^но удар отражает (.+)'s (.+)$")
        if a then return 'но удар принимает на себя '..part(b)..' '..actor(a,2) end
    end
    local verb,obj=s:match('^(.-) the (.+)$')
    if verb and effects[verb] then
        local v,protection=obj:match('^(.-) through the (.+)$')
        local ins=verb=='оставляя вмятину в' and 6 or 4
        local value=part(v or obj,ins)
        local result=effects[verb]..' '..value
        if protection then result=result..' сквозь '..part(protection,4) end
        return result
    end
    if not s:find('[a-zA-Z]') then return s end
    return s
end
local function tail(s)
    if not s or s=='' then return '' end
    local sep=(s:sub(1,5)==' and ' or s:sub(1,3)==' и ') and ', и ' or ', '
    local t=s:gsub('^, ',''):gsub('^ and ',''):gsub('^ и ',''):gsub(' and ','\1'):gsub(', ','\1')
        :gsub(' и расплёскивая ','\1расплёскивая ')
    local results={}
    for v in (t..'\1'):gmatch('(.-)\1') do
        if v~='' then
            local piece=effect(v)
            if results[#results]~=piece then results[#results+1]=piece end
        end
    end
    local parts,group,doing={},{},nil
    local function flush()
        if #group>0 then parts[#parts+1]=doing..' '..G.list(group) end
        group,doing={},nil
    end
    for _,p in ipairs(results) do
        local verb,what=p:match('^([^ ]+) (.+)$')
        if verb=='разрывая' and what:find('^в клочья ') then
            verb='разрывая в клочья'
            what=what:sub(#'в клочья '+1)
        end
        if doing and doing~=verb then flush() end
        if verb and (effects[verb] or verb=='надрывая' or verb=='дробя' or verb=='разрывая в клочья') then
            doing=verb
            group[#group+1]=what
        else
            parts[#parts+1]=p
        end
    end
    flush()
    return sep..G.list(parts)
end
local function split(s)
    local first=#s+1
    for _,marker in ipairs({', ушибая ',', разрывая ',', разбивая ',', ломая ',', но ',', разрывая на части ',', повреждая ',', вдавливая ',', вскрывая ',', прокусывая ',', пронзая ',', пробивая ',', рассекая ',', защемляя ',' и отсечённая ',' and раненая ',' and эта часть тела ',' и раненая ',' и часть тела ',' and the ', ', tearing ', ', bruising ', ', denting '}) do
        local pos=s:find(marker,1,true)
        if pos and pos<first then first=pos end
    end
    return s:sub(1,first-1),s:sub(first)
end
local function details(s)
    local impact,obj=s:match('^Сила удара ([^ ]+) (.+)$')
    if impact then
        local place,why=split(obj)
        return 'Сила удара '..impact..' '..part(place,4)..tail(why)
    end
    local owner,target,hit=s:match('^(.-) shakes (.+) around by the (.+)$')
    if owner then
        local site,result=split(hit)
        return actor(owner)..' трясёт '..actor(target,4)..', схватив за '..part(site,4)..tail(result)
    end
    local block,victim,type,item=s:match('^(.-) наносит удар по (.-), но выстрел (.-) by the (.+)$')
    if block then
        local how=type:find('ловко',1,true) and 'ловко ' or ''
        return actor(block)..' атакует, но '..actor(victim)..' '..how..'парирует удар '..part(item,5)
    end
    local action,rest=s:match('^(.-) in the (.+)$')
    if not action then action,rest=s:match('^(.-) by the (.+)$') end
    if not action then return end
    local who,verb,person
    local claws=action:find(' полосует когтями ',1,true)
    action=action:gsub(' шлёпает ',' бьёт '):gsub(' полосует когтями ',' полосует ')
    for _,v in ipairs({'бьёт','кусает','царапает','пинает','хватает','колет','полосует','ударяет','рубит','режет','толкает','пронзает','хлещет','жалит','впивается в','лупит','клюёт','колотит','бодает'}) do
        local idx=action:find(' '..v..' ',1,true)
        if idx then
            who,verb,person=action:sub(1,idx-1),v,action:sub(idx+#v+2)
            break
        end
    end
    if not who then return end
    local loc,effect=split(rest)
    local body,tip,tool=loc:match('^(.-) with (.-) of [^ ]+ (.+)$')
    if body then tool=tip..' of the '..tool else body,tool=loc:match('^(.-) with [^ ]+ (.+)$') end
    body=body or loc
    local instrument=tool and ' '..weapon(tool) or ''
    local first=actor(who)
    local last=tail(effect)
    local dest=actor(person,4)
    local missile=who:match('^[Tt]he flying (.+)$')
    if missile then return part(missile)..' попадает '..actor(person,3)..' в '..part(body,4)..last end
    if claws then instrument=' когтями' end
    if verb=='царапает' or verb=='полосует' or verb=='режет' or verb=='рубит' then
        return first..' '..verb..' '..actor(person,3)..' '..part(body,4)..instrument..last
    elseif verb=='хватает' or verb=='кусает' then
        return first..instrument..' '..verb..' '..dest..' за '..part(body,4)..last
    elseif verb=='пинает' and tool then
        verb='бьёт'
    end
    return first..' '..verb..' '..dest..instrument..' в '..part(body,4)..last
end
local function grapple(s)
    local catcher,enemy,caught,whose,using=s:match("^(.-) ловит (.-)'s (.-) with (.-)'s (.+)$")
    if catcher then return actor(catcher)..' перехватывает '..weapon(using)..' '..part(caught,4)..' '..actor(enemy,2) end
    local from,to,hold,owner,limb=s:match("^(.-) takes (.-) на землю за (.-) with (.-)'s (.+)$")
    if from then return actor(from)..' валит '..actor(to,4)..' на землю, схватив '..weapon(limb)..' за '..part(hold,4) end
    local x,y,body,z,armname=s:match("^(.-) places удушающий захват на (.+)'s (.+) with (.+)'s (.+)$")
    if x then return actor(x)..' сжимает '..part(body,4)..' '..actor(y,2)..' '..weapon(armname) end
    x,y,body=s:match("^(.-) душитеs (.+)'s (.+)$")
    if x then return actor(x)..' сдавливает '..part(body,4)..' '..actor(y,2) end
    local a,mode,b,arm,other,site=s:match("^(.-) (is unable to break )the grip of (.-)'s (.-) on (.-)'s (.+)$")
    if not a then a,mode,b,arm,other,site=s:match("^(.-) ([^ ]+ )the grip of (.-)'s (.-) on (.-)'s (.+)$") end
    if not a then a,mode,b,arm,other,site=s:match("^(.-) ([^ ]+ )the grip of (.-)'s (.-) from (.-)'s (.+)$") end
    if not a then a,mode,b,arm,other,site=s:match("^(.-) ([^ ]+ )the joint lock of (.-)'s (.-) on (.-)'s (.+)$") end
    if not a then a,mode,b,arm,other,site=s:match("^(.-) (struggles .-из хватки) (.-)'s (.-) on (.-)'s (.+)$") end
    if a then
        if mode=='releases ' then return actor(a)..' отпускает '..part(site,4)..' '..actor(other,2)..' (захват '..weapon(arm)..')' end
        if mode:find('struggles',1,true) or mode:find('unable to break',1,true) then
            return actor(a)..' не может вырваться. '..G.cap(actor(b))..' держит '..part(site,4)..' '..weapon(arm)
        end
        return actor(a)..' освобождает '..part(site,4)..' из захвата '..actor(b,2)..' ('..part(arm)..')'
    end
    local x,v,y,w,z,u=s:match("^(.-) ([a-z]+) (.-)'s (.-) with (.-)'s (.+)$")
    if x and (v=='locks' or v=='bends') then
        local limb,aft=u:match('^(.-) and the (.+) collapses$')
        local endnote=aft and '. '..G.cap(part(aft))..' не выдерживает' or ''
        return actor(x)..' '..(v=='locks' and 'захватывает' or 'выворачивает')..' '..actor(y,3)..' '..part(w,4)..' '..weapon(limb or u)..endnote
    end
end
local attack_verbs={
    ['колете']='колете',['бьёте']='бьёте',['рубите']='рубите',['режете']='режете',
    ['кусаете']='кусаете',['пинаете']='пинаете',['колотите']='бьёте',['царапаете']='царапаете',
    ['хлещете']='хлещете',['пронзаете']='пронзаете',['полосуете']='полосуете',
    ['шлёпаете']='бьёте',['ударяете']='бьёте',
    stab='колете',strike='бьёте',slash='режете',bash='бьёте',hack='рубите',bite='кусаете',kick='пинаете',
}
local evasion={['отпрыгивает']='отпрыгивает',['уклоняется']='уклоняется',['отскакивает']='отскакивает',
    dodges='уклоняется',['jumps away']='отпрыгивает',['jumps aside']='отпрыгивает в сторону',
    ['scrambles away']='отскакивает',['moves away']='отходит в сторону'}
local evade_self={dodge='уклоняетесь',['jump away']='отпрыгиваете',['jump aside']='отпрыгиваете в сторону',
    ['scramble away']='отскакиваете',['move away']='отходите в сторону',
    ['отпрыгиваете']='отпрыгиваете',['уклоняетесь']='уклоняетесь',['отскакиваете']='отскакиваете'}
local function foe(s,c,short)
    local name=G.encounters.actor(s,c) or actor(s,c)
    if short then return name:match('%(([^()]+)%)$') or name end
    return name
end
local function thrown(item,c)
    local name=G.coin_title and G.coin_title(item,false)
    return name and inflect(name,c) or part(item,c)
end
local function projectile(s)
    local charged=s:match('^The (.+) уже готово к выстрелу$')
    if charged then
        local title=part(charged)
        if title:find('арбалет$') or title:find('лук$') then return title..' уже заряжен' end
        return 'Оружие уже заряжено — '..title
    end
    local kind,rest=s:match('^([A-Za-z]+) (.+)$')
    if kind~='Spinning' and kind~='Flying' then return end
    local prefix=kind=='Spinning' and 'Вращаясь, ' or ''
    local item,target=rest:match('^(.-) промахивается по (.+)$')
    if item then
        local who=G.encounters.missed(target,2)
        if who then return prefix..thrown(item,1)..' пролетает мимо '..who end
        local action=kind=='Spinning' and 'Бросок с вращением' or 'Выстрел'
        return action..' по '..target..' — промах ('..thrown(item,1)..')'
    end
    local site
    item,target,site=rest:match('^(.-) бьёт (.-) в (.+)$')
    if not item then item,target,site=rest:match('^(.-) strikes (.-) in the (.+)$') end
    if item then
        local where,extra=split(site)
        return prefix..thrown(item,1)..' попадает '..foe(target,3)..' в '..part(where,4)..tail(extra)
    end
end
local function archery(s,short)
    local stage,ammo,rest=s:match('^([^ ]+) заряжать the (.-) into the (.+)$')
    if stage=='begin' or stage=='finish' or stage=='начинаете' or stage=='заканчиваете' then
        local intro=(stage=='begin' or stage=='начинаете') and 'Вы заряжаете ' or 'Вы зарядили '
        local bow,target=rest:match('^(.-) с намерением выстрелить в (.+)$')
        local gun,ready=(bow or rest):gsub(' и готовитесь к выстрелу$','')
        local extra=ready>0 and ' и готовы стрелять' or ''
        if target then
            extra=(short and ' для выстрела в ' or ', чтобы выстрелить в ')..foe(target,4,short)
        end
        return intro..part(gun,4)..' '..part(ammo,5)..extra
    end
    local target,bow
    ammo,target,bow=s:match('^shoot the (.-) at (.-) from the (.+)$')
    if ammo then return 'Вы выпускаете '..part(ammo,4)..' из '..part(bow,2)..' в '..foe(target,4,short) end
    target,ammo,bow=s:match('^prepare to shoot (.-) with the (.-) in the (.+)$')
    if not target then
        target,ammo,bow=s:match('^готовитесь выстрелить из (.-) with the (.-) in the (.+)$')
    end
    if target then return 'Вы целитесь в '..foe(target,4,short)..' из '..part(bow,2)..' ('..part(ammo)..')' end
end
local function prepare_throw(s,short)
    local action=s:match('^begin to throw (.+)$') or s:match('^начинаете бросок (.+)$')
    if not action then return end
    local item,enemy=action:match('^(.-) at (.+)$')
    local source=(item or action):gsub('^the ','')
    local target=enemy and ' в '..foe(enemy,4,short) or ''
    if short then return 'Готовите бросок'..target..' — '..thrown(source,1) end
    return 'Вы готовитесь метнуть '..thrown(source,4)..target
end
-- DF uses the same "shot is blocked" fragment for melee attacks, including
-- kicks. Match only a strike at the adventurer, not a flying projectile.
local function defending(s)
    local enemy,move=s:match('^(.-) attacks you but [Yy]ou (.+)$')
    if not enemy then enemy,move=s:match('^(.-) атакует you but [Yy]ou (.+)$') end
    if enemy and evade_self[move] then
        return foe(enemy,1)..' атакует вас, но вы '..evade_self[move]
    end
    local shield
    enemy,shield=s:match('^(.-) наносит удар по you, но выстрел отражён with the (.+)$')
    if not enemy then enemy=s:match('^(.-) наносит удар по you, но выстрел отражён$') end
    if enemy then
        return foe(enemy,1)..' атакует вас, но вы блокируете удар'..(shield and ' '..weapon(shield) or '')
    end
    local attacker,arm,owner,site=s:match("^(.-) разрывает the grip of [Yy]our (.-) on (.-)'s (.+)$")
    if not attacker then attacker,arm,owner,site=s:match("^(.-) разрывает the grip of [Yy]our (.-) from (.-)'s (.+)$") end
    if attacker and foe(attacker,1)==foe(owner,1) then
        return foe(attacker,1)..' высвобождает '..part(site,4)..' из вашего захвата ('..part(arm)..')'
    end
end
local function holding(s,short)
    local verb,target,site,arm=s:match('^([^ ]+) (.-) by the (.-) with [Yy]our (.+)$')
    if verb=='хватаете' or verb=='grab' then
        local back=site:find(' сзади$') or site:find(' from behind$')
        site=site:gsub(' сзади$',''):gsub(' from behind$','')
        return 'Вы '..(back and 'сзади ' or '')..'хватаете '..foe(target,4,short)..' '..weapon(arm)..' за '..part(site,4)
    end
    verb,arm,target,site=s:match("^([^ ]+) the grip of [Yy]our (.-) on (.-)'s (.+)$")
    if verb=='release' or verb=='отпускаете' then
        return 'Вы снимаете захват '..weapon(arm)..' с '..part(site,2)..' '..foe(target,2,short)
    elseif verb=='меняете' or verb=='adjust' then
        return 'Вы меняете захват '..part(site,2)..' '..foe(target,2,short)..' '..weapon(arm)
    end
end
local function adventure(input,short)
    local s,stop=G.clean(input):gsub('^Вы ','You '):match('^You (.+)([%.!])$')
    if not s then return end
    local throwing=prepare_throw(s,short) or archery(s,short)
    if throwing then return throwing..stop end
    local held=holding(s,short)
    if held then return held..stop end
    local who,pron,act=s:match('^attack (.-) but ([A-Za-z]+) (.+)$')
    if not who then who,pron,act=s:match('^атакуете (.-) but ([A-Za-z]+) (.+)$') end
    if who and evasion[act] then
        local p=({he='он',she='она',it='оно',they='они'})[pron:lower()]
        local name=foe(who,4,short)
        if p then return 'Вы атакуете '..name..', но '..p..' '..evasion[act]..stop end
    end
    local miss=s:match('^промахиваетесь по (.+)$')
    if miss then
        local label=G.encounters.missed(miss,3)
        if label then return 'Вы промахиваетесь по '..label..stop end
    end
    local verb,target,rest=s:match('^([^ ]+) (.-) в (.+)$')
    if not verb then verb,target,rest=s:match('^([^ ]+) (.-) in the (.+)$') end
    if not attack_verbs[verb] then return end
    local location,effects=split(rest)
    local site,with=location:match('^(.-) with your (.+)$')
    if not site then return end
    local back=site:find(' сзади$') or site:find(' from behind$')
    site=site:gsub(' сзади$',''):gsub(' from behind$','')
    if not G.d.bp[site] and not normalized[site] then return end
    local name=foe(target,4,short)
    local hit='Вы '..(back and 'сзади ' or '')..attack_verbs[verb]..' '..name..' '..weapon(with)..' в '..part(site,4)
    return hit..tail(effects)..stop
end
G.adventure_strike=adventure
local function combat(s)
    if s:find('^You ') or s:find('^Вы ') then
        local result=adventure(s,false)
        if result then return result end
    end
    local t,punct=s:match('^(.+)([%.!])$')
    if not t then return end
    local ru=projectile(t) or defending(t) or details(t) or hurt(t) or grapple(t) or status(t)
    if ru then
        ru=ru:gsub(' в втор',' во втор'):gsub(' в внутр',' во внутр'):gsub(' в внеш',' во внеш')
        return G.cap(G.clean(ru))..punct
    end
end
G.combat=combat
return {combat_text=combat}
end

