-- Interface localisation for Dwarf Fortress 53.18 + DFHack 53.18-r1.
-- This script only handles display strings. Saves, nicknames and simulation data are never edited.
local id='ru-local-53-18'
local version=tostring(dfhack.getDFVersion())
if not version:find('53.18',1,true) then
    dfhack.printerr('ru-local: Dwarf Fortress 53.18 required. Game reports '..version)
    return
end
local function use(file)
    return assert(loadfile('df-ru/adaptation/'..file..'.lua'))()
end
local G=use('grammar').load('df-ru/phrases.txt')
use('bestiary')(G)
use('english')(G)
use('inscriptions')(G)
use('subjects')(G)
use('literature')(G)
use('bonds')(G)
use('duels')(G)
use('battles')(G)
use('incidents')(G)
use('manuscripts')(G)
use('communities')(G)
use('offices')(G)
use('construction')(G)
use('journeys')(G)
use('deaths')(G)
use('festivals')(G)
use('festival_stories')(G)
use('roads')(G)
use('chronicle')(G)
use('legend_past')(G)
use('long_history')(G)
use('intrigue')(G)
use('annals')(G)
use('fortress')(G)
use('winter')(G)
use('wayfarer')(G)
local handlers={}
for _,module in ipairs({'names','titles','narrative','chapters','prose','character','background','log','ages','legends','beliefs','conversation','identity','help','gemstones','items','encounters','aim','sheets','story','music','orders','tasks','harvest','combat','reports','stock','relics','worldmap','finder','expedition','animals','outfit','workshop','placement','options','arena_options','title_options','arena_gear','notification_settings','uniform','venues','roster','hauling','supplies','pack','inventory','coins','barter','field','skills','creation_help','creation'}) do
    for k,f in pairs(G.load_handlers(module,use(module))) do handlers[k]=f end
end
local function lines(box)
    local text=box.text
    if not text or #text==0 then return end
    local a={}
    for i,v in ipairs(text) do if v then a[i+1]=v.value else return end end
    return table.concat(a,'\n')
end
local function setbox(box,v,width)
    local data=G.wrap(v,width)
    local vec=box.text
    for i=0,#data-1 do
        if i<#vec then
            vec[i].value=data[i+1]
        else
            local row=df.new('string')
            row.value=data[i+1]
            vec:insert('#',row)
        end
    end
    for i=#data,#vec-1 do vec[i].value='' end
end
local memo={}
local function adapt(box,key,width,sex)
    local s=lines(box)
    if not s or #s==0 or not handlers[key] then return end
    -- A new companion can have the same home and occupation. Even a
    -- fully translated biography may need another form of the title.
    local biography=key=='background_text'
    if memo[key]==s and (not biography or memo.background_sex==sex) then return end
    local target={}
    local temp=s:gsub('\n[ \t]*\n','\1')
    for part in (temp..'\1'):gmatch('(.-)\1') do
        local original=G.clean(part)
        if biography or original:find('[A-Za-z]') then
            local ru=handlers[key](original,sex)
            target[#target+1]=ru or original
        else
            target[#target+1]=original
        end
    end
    local res=table.concat(target,'\n\n')
    if G.clean(res)~=G.clean(s) then setbox(box,res,width) end
    memo[key]=lines(box) or s
    if biography then memo.background_sex=sex end
end
local function setup(scr)
    local i=scr.active_sheet_index
    if i<0 or i>=#scr.csheet then return end
    local guy=scr.csheet[i]
    if not guy or guy.race<0 or guy.caste<0 then return end
    handlers.supply_search(scr,guy)
    local race=df.global.world.raws.creatures.all[guy.race]
    if not race or guy.caste>=#race.caste then return end
    local sex=race.caste[guy.caste].sex
    adapt(guy.background_text,'background_text',52,sex)
    adapt(guy.appearance_text,'appearance_text',75,sex)
    adapt(guy.personal_values_text,'personal_values_text',75,sex)
    adapt(guy.personality_text,'personality_text',75,sex)
    adapt(guy.civ_values_text,'civ_values_text',75,sex)
end
local last_error=nil
local label_filter
local filter_was_open=false
local function update()
    local scr=dfhack.gui.getCurViewscreen(true)
    if not scr then return 5 end
    if label_filter then
        local nc=df.global.game.main_interface.name_creator
        if nc.open or filter_was_open then
            filter_was_open=nc.open
            label_filter(nc)
            if nc.open then return 1 end
        end
    end
    if dfhack.gui.matchFocusString('legends',scr) then
        handlers.legends(scr)
        return 2
    end
    if dfhack.gui.matchFocusString('world',scr) then
        handlers.world_text(scr,lines,setbox)
        return 2
    end
    if dfhack.gui.matchFocusString('setupdwarfgame/Items',scr) then
        handlers.outfit_filter(scr,handlers)
        return 2
    end
    if df.viewscreen_setupadventurest:is_instance(scr) then
        setup(scr)
        return 1
    end
    if dfhack.gui.matchFocusString('adventure_log',scr) then
        handlers.log(scr,setbox)
        return 3
    end
    if dfhack.gui.matchFocusString('dungeonmode',scr) then
        handlers.previews(df.global.world.status.adv_announcement,'upper')
        handlers.help(df.global.game.main_interface.help,df.global.game.main_interface.options)
        if dfhack.gui.matchFocusString('dungeonmode/ViewSheets/ITEM',scr) then
            handlers.item_show(df.global.game.main_interface.view_sheets,setbox)
            return 3
        end
        if dfhack.gui.matchFocusString('dungeonmode/ViewSheets/UNIT',scr) then
            handlers.sheet_show(df.global.game.main_interface.view_sheets)
            return 4
        end
        local a=df.global.game.main_interface.adventure
        if a.assume_identity.open then handlers.identity_menu(a.assume_identity) return 2 end
        if a.perform.open then handlers.perform(a.perform) return 3 end
        if a.conversation.open or a.announcements.open then
            handlers.dialogue(setbox)
            return 2
        end
        return 6
    end
    if dfhack.gui.matchFocusString('dwarfmode',scr) then
        if handlers.arena_filter(df.global.game.main_interface.arena_unit) then return 1 end
        local help=df.global.game.main_interface.help
        handlers.help(help,df.global.game.main_interface.options)
        if help.open then return 4 end
        local pile=df.global.game.main_interface.custom_stockpile
        handlers.stockpile(pile)
        if pile.open then return 2 end
        if handlers.alerts(df.global.game.main_interface) and df.global.game.main_interface.announcement_alert.open then return 3 end
        local orders=df.global.game.main_interface.create_work_order
        if orders.open then handlers.order_show(orders) return 2 end
        handlers.order_clear()
        if handlers.condition_filter(df.global.game.main_interface.info.work_orders.conditions) then return 1 end
        if df.global.game.main_interface.view_sheets.open and
            (dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Workshop',scr)
            or dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Furnace',scr)) then
            handlers.shop_menu(df.global.game.main_interface.building)
            return 2
        end
        handlers.shop_reset()
        if dfhack.gui.matchFocusString('dwarfmode/ViewSheets/ITEM',scr) then
            handlers.item_show(df.global.game.main_interface.view_sheets,setbox)
            return 3
        end
        if dfhack.gui.matchFocusString('dwarfmode/ViewSheets/UNIT',scr) then
            handlers.sheet_show(df.global.game.main_interface.view_sheets)
            return 4
        end
        return 4
    end
    return 12
end
local function event(sc)
    if sc==SC_VIEWSCREEN_CHANGED then memo={} handlers.legends_clear() handlers.sheet_clear() handlers.perform_clear() handlers.preview_clear() handlers.world_clear() handlers.supply_clear() handlers.outfit_clear() end
    if sc==SC_WORLD_UNLOADED then handlers.legends_clear() handlers.catalog_clear() handlers.shop_clear() end
end
-- Stable marker for replacing a previous instance on script reload.
local callbacks=dfhack.onStateChange
local function marker(sc)
    event(sc)
end
local function loop()
    if callbacks[id]~=marker then return end
    local ok,delay=pcall(update)
    if not ok then
        if last_error~=delay then dfhack.printerr('ru-local: '..tostring(delay)) end
        last_error=delay
        delay=30
    end
    dfhack.timeout(delay,'frames',loop)
end
callbacks[id]=marker
local ok,why=pcall(function()
    dfhack.run_command('enable','overlay')
    local display=reqscript('ru-view')
    display.attach(G,handlers)
    label_filter=display.update_filter
end)
if not ok then dfhack.printerr('ru-view: '..tostring(why)) end
dfhack.timeout(1,'frames',loop)

