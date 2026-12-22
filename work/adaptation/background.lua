-- Background, residence and faith on the Adventure character sheet.
return function(G)
local noun_gender={
    ['крепость']=2,['твердыня']=2,['яма']=2,['деревня']=2,['башня']=2,['пещера']=2,['гробница']=2,
    ['селение']=3,['поселение']=3,['убежище']=3,['логово']=3,['кладбище']=3,['подземелье']=3,
    ['город']=1,['форт']=1,['лагерь']=1,['монастырь']=1,['замок']=1,['рынок']=1,['храм']=1,
    ['руины']=4,['земли']=4,['катакомбы']=4,['ямы']=4,['поля']=4,
}
local function location(s)
    s=s:gsub('^an? ',''):gsub('^the ','')
    local adj,noun=s:match('^([^ ]+) (.+)$')
    if not adj then return s end
    local g=noun_gender[noun] or noun_gender[noun:match('[^ ]+$')] or G.gender[noun]
    if not g then return s end
    return G.agree(adj,g)..' '..noun
end
local sect={
    ['сомневающийся']='Иногда вы сомневаетесь в своей вере.',
    ['обыкновенный']='Вы чтите это божество от случая к случаю.',
    ['верный']='Вы храните верность своему божеству.',
    ['горячий']='Ваша вера горяча и непоколебима.',
    ['ревностный']='Вы ревностно служите своему божеству.',
}
local divinity={['бог']=true,['богиня']=true,['божество']=true}
local function legend(s)
    local name,form,things=s:match('^(.-), the (.-) of (.+)$')
    if not name then name,form,things=s:match('^(.-), (.-) of (.+)$') end
    if not name then return s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ') end
    local noun=form:match('[^ ]+$')
    local desc=form:sub(1,-#noun-2)
    if not divinity[noun] then noun=form desc='' end
    local guise=''
    if desc~='' then
        if desc:match('ий$') or desc:match('ый$') or desc:match('ой$') then
            local gender=noun=='божество' and 3 or (noun=='богиня' and 2 or 1)
            noun=G.agree(desc,gender)..' '..noun
        else
            guise=' Облик — '..desc..'.'
        end
    end
    local spheres=G.spheres(things,false)
    local line=name..', '..noun..'.'..guise
    if spheres~='' then line=line..' Сферы влияния — '..spheres..'.' end
    return line
end
local function faith(text)
    local strength,who=text:match('^(.-)поклонник (.+)$')
    if not who then return legend(text) end
    strength=G.trim(strength:gsub('^—',''))
    local res=legend(who)
    if not res:match('[%.%!%?]$') then res=res..'.' end
    return 'Ваше божество — '..res..(sect[strength] and ' '..sect[strength] or '')
end
local function background(text,sex)
    local s=G.clean(text)
    local story,belief=s:match('^(.-) *Ваша вера (.+)$')
    s=story or s
    s=s:gsub('Вы только что вступили в должность%. Вы — ','С недавних пор вы — ')
    s=s:gsub('^Your wanderings have led you to ','Странствия привели вас в ')
    s=s:gsub('^You are a newly%-minted ','С недавних пор вы — ')
    s=s:gsub(', and you have never strayed far from home%.',', и вы никогда не уходили далеко от дома.')
    s=s:gsub('Странствия привели вас в (.-), an? ([^%.]+)%.',function(name,kind)
        return 'После долгих странствий вы оказались в новом месте. Это '..location(kind)..' '..name..'.'
    end)
    s=s:gsub('Ваши странствия привели вас к (.-), an? ([^%.]+)%.',function(name,kind)
        return 'Странствия привели вас сюда. Это '..location(kind)..' '..name..'.'
    end)
    s=s:gsub(' in (.-), an? ([^%.]+)%.',function(name,kind)
        return '. Ваш дом — '..location(kind)..' '..name..'.'
    end)
    s=s:gsub('С недавних пор вы — стражник крепости на службе у правителя по имени (.-)%.','С недавних пор вы служите в крепостной страже. Ваш правитель — %1.')
    s=s:gsub('Судьба зовет!','Судьба зовёт!'):gsub('%. Вы здесь чужак%.','.'..(sex==0 and ' Вы здесь чужая.' or ' Вы здесь чужак.'))
    s=s:gsub(' in the ',' в '):gsub(' in ',' в '):gsub(', an? ([^%.]+)%.',function(kind) return ', '..location(kind)..'.' end)
    s=s:gsub(', the ',', '):gsub(' of ',' — '):gsub(' and ',' и ')
    if belief then s=s..' '..faith(belief) end
    return G.clean(s)
end
local function site(s)
    return G.cap(location(s))
end
return {background_text=background,background_desc=site,legend=legend,site=site,faith=faith}
end

