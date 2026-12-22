-- Automated tests for a private SDL dummy instance of DF.
-- All input is local to the test viewscreen via DFHack's Lua API.
local gui=require('gui')
local function log(s)
  local f=assert(io.open('qa/status.txt','ab'))
  f:write(tostring(s),'\n')
  f:close()
end
local function snap(out)
  local w,h=dfhack.screen.getWindowSize()
  local s=dfhack.gui.getCurViewscreen(true)
  local focus=table.concat(dfhack.gui.getFocusStrings(s),'|')
  local f=assert(io.open('qa/'..out..'.txt','wb'))
  f:write(('%d x %d  %s\n'):format(w,h,focus))
  for j=0,h-1 do
    local a={}
    for i=0,w-1 do
      local pen=dfhack.screen.readTile(i,j,false)
      local ch=pen and pen.ch or 0
      if ch<32 or ch>=256 then ch=32 end
      a[#a+1]=string.char(ch)
    end
    f:write(table.concat(a):gsub(' +$',''),'\n')
  end
  f:close()
  log(out..' '..focus)
end
local seq={}
local idx=0
local retries=0
local idle=0
local opened={}
local outfitCursor
local clearPlots={}
local function aim(px,py)
  local h=df.global.gps
  h.precise_mouse_x=px
  h.precise_mouse_y=py
  h.mouse_x=math.floor(px/h.tile_pixel_x)
  h.mouse_y=math.floor(py/h.tile_pixel_y)
  df.global.enabler.tracking_on=1
  return dfhack.gui.getMousePos()
end
local function report_file(name)
  local f=assert(io.open('qa/'..name..'.txt',opened[name] and 'ab' or 'wb'))
  opened[name]=true
  return f
end
local function run()
  if idx>=#seq then
    local f=io.open('qa/plan.txt','rb')
    if f then
      local n=0
      for l in f:lines() do
        if l:match('%S') and not l:match('^#') then
          n=n+1
          if n>#seq then seq[n]=l end
        end
      end
      f:close()
    end
  end
  if idx>=#seq then
    idle=idle+1
    if idle>16000 then log('idle stop') dfhack.run_command('die') return end
    dfhack.timeout(4,'frames',run)
    return
  end
  idle=0
  idx=idx+1
  local t={}
  for k in seq[idx]:gmatch('%S+') do t[#t+1]=k end
  local op=t[1]
  local delay=5
  local ok,err=pcall(function()
    if op=='snap' then
      assert(t[2]:match('^[%w_]+$'))
      snap(t[2])
    elseif op=='wait' then
      delay=tonumber(t[2])
    elseif op=='waitmem' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local total=0
      for i,u in ipairs(df.global.world.units.active) do
        if dfhack.units.isCitizen(u) and u.status.current_soul then
          local p=u.status.current_soul.personality
          if p.memories then total=total+1 end
        end
      end
      if total<tonumber(t[2]) and retries<tonumber(t[3]) then
        retries=retries+1
        idx=idx-1
        delay=150
      else
        log('memory holders '..total..' after '..retries..' observations')
        retries=0
      end
    elseif op=='untilcaption' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local y=tonumber(t[2])
      local pattern={}
      for i=4,#t do pattern[#pattern+1]=string.char(tonumber(t[i])) end
      local text={}
      for x=0,df.global.gps.dimx-1 do
        local tile=dfhack.screen.readTile(x,y,false)
        local c=tile and tile.ch or 0
        text[#text+1]=string.char(c>=32 and c<256 and c or 32)
      end
      if not table.concat(text):find(table.concat(pattern),1,true) then
        retries=retries+1
        if retries>tonumber(t[3]) then
          log('no display match for caption at row '..y)
          retries=0
        else
          idx=idx-1
          delay=12
        end
      else retries=0 end
    elseif op=='untiltile' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local x,y=tonumber(t[2]),tonumber(t[3])
      local tile=dfhack.screen.readTile(x,y,false)
      local c=tile and tile.ch or 0
      local valid=t[4]=='text' and c>=33 and c<=255 or t[4]=='clear' and (c<33 or c>255) or tonumber(t[4])==c
      if not valid then
        retries=retries+1
        if retries>(tonumber(t[5]) or 112) then
          log('no display match at '..x..','..y..' for '..t[4]..', got '..c)
          retries=0
        else idx=idx-1;delay=11 end
      else retries=0 end
    elseif op=='until' then
      local focus=table.concat(dfhack.gui.getFocusStrings(dfhack.gui.getCurViewscreen(true)),'|')
      if not focus:match(t[2]) then
          retries=retries+1
          if retries>(tonumber(t[3]) or 750) then
              retries=0
              log('STOPPED waiting for '..t[2]..', at '..focus)
              idx=#seq
          else idx=idx-1;delay=12 end
      else retries=0 end
    elseif op=='legart' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('legends',scr))
      local f=report_file(t[2])
      local records=df.global.world.artifacts.all
      local m=report_file(t[2]..'Meta')
      local page=scr.page[scr.active_page_index]
      for mode=3,4 do
        local filtered=mode==3 and scr.artifacts_filtered or scr.codices_filtered
        m:write(page.mode,' ',page.index,' ',page.scroll_position_list,' ',mode,' ',#filtered)
        for i,k in ipairs(filtered) do m:write(' ',k) end
        m:write('\n')
        for i,k in ipairs(mode==3 and scr.artifacts or scr.codices) do
          local rec=k>=0 and k<#records and records[k] or nil
          local id=rec and rec.id or -1
          local item=rec and rec.item
          local kind,sub,raw,mat,tok,thing='','','','','',''
          if item then
            local ty,n=item:getType(),item:getSubtype()
            kind=df.item_type[ty] or '?'
            sub=n
            pcall(function() raw=dfhack.items.getDescription(item,0) end)
            pcall(function()
              local m=dfhack.matinfo.decode(item)
              if m then mat=m:toString() tok=m:getToken() end
            end)
            if n>=0 then
              pcall(function()
                local def=dfhack.items.getSubtypeDef(ty,n)
                thing=def.name
              end)
            end
          end
          f:write(mode,'\t',i,'\t',k,'\t',id,'\t',kind,'\t',sub,'\t',mat,'\t',tok,'\t',thing or '','\t',raw,'\n')
        end
      end
      f:close()
      m:close()
    elseif op=='legfollow' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('legends',scr))
      local page=scr.page[scr.active_page_index]
      assert(page.index>=0 and page.scroll_position_text==0)
      local box=page.text_box
      local idx=assert(tonumber(t[2]))
      local ref=box.link[idx]
      local hit
      for _,w in ipairs(box.word) do
        if w.link_index==idx and #w.str>1 then hit=w break end
      end
      assert(hit and hit.py<50,'link not visible')
      local x,y=hit.px+3,hit.py+9
      local f=report_file('followed')
      f:write(idx,'\t',ref.type,'\t',ref.id,'\t',x,'\t',y,'\t',hit.str,'\n')
      f:close()
      df.global.gps.mouse_x=x
      df.global.gps.mouse_y=y
      df.global.enabler.tracking_on=1
      gui.simulateInput(scr,'_MOUSE_L')
      delay=9
    elseif op=='legpos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local mode,pos=tonumber(t[2]),tonumber(t[3])
      local target
      for i=#scr.page-1,1,-1 do
        if scr.page[i].index==-1 and scr.page[i].mode==mode then target=i break end
      end
      assert(target and pos>=0,'category '..t[2]..' not open')
      scr.active_page_index=target
      scr.page[target].scroll_position_list=pos
      -- A snapshot uses the previously rendered grid until the next redraw.
      delay=(seq[idx+1] or ''):match('^snap ') and 4 or 1
    elseif op=='legend' then
      assert(t[2]:match('^[%w_]+$'))
      local scr=dfhack.gui.getCurViewscreen(true)
      local page=scr.page[scr.active_page_index]
      if #page.text_box.word>0 and page.text_box.current_width<10 then idx=idx-1;delay=9;return end
      if t[3] then
        assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
        local f=report_file('pages')
        f:write(t[2],'\t',t[3],'\t',t[4],'\t',page.mode,'\t',page.index,'\t',#page.text_box.word,'\t',page.header,'\n')
        f:close()
        assert(page.mode==tonumber(t[3]) and page.index>=0,'unexpected category '..t[2])
        delay=1
      end
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      f:write(page.header,'\n')
      local box=page.text_box
      for i,w in ipairs(box.word) do
        local k=w.link_index
        local ref=k>=0 and box.link[k] or nil
        local typ=ref and ref.type or -1
        local idx=ref and ref.id or -1
        f:write(w.px,'\t',w.py,'\t',w.flags.NEW_LINE and 1 or 0,'\t',w.flags.BLANK_LINE and 1 or 0,'\t',w.flags.INDENT and 1 or 0,'\t',k,'\t',tostring(typ),'\t',idx,'\t',w.str,'\n')
      end
      f:close()
      log('leg '..t[2]..' '..#box.word..' width '..box.current_width)
    elseif op=='geninfo' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',scr.scroll_position_params,'\t',#scr.member,'\t',scr.sel_param,'\n')
      for i,m in ipairs(scr.member) do
        local known={}
        local hasval,vals=pcall(function() return m.value_text end)
        local hasnull,empty=pcall(function() return m.null_text end)
        if hasval then for _,k in ipairs(vals) do known[#known+1]=k.value end end
        f:write(t[3],'\tM\t',i,'\t',m.text,'\t',hasnull and empty or '','\t',table.concat(known,'|'),'\n')
      end
      f:close()
    elseif op=='scrollgen' then
      local scr=dfhack.gui.getCurViewscreen(true)
      local p=tonumber(t[2])
      assert(p and p>=0 and p<#scr.member)
      scr.scroll_position_params=p
    elseif op=='tab' then
      local s=dfhack.gui.getCurViewscreen(true)
      local n=tonumber(t[2])
      if t[2]=='lastlist' then
        for i=#s.page-1,1,-1 do if s.page[i].index==-1 then n=i break end end
      end
      assert(n>=0 and n<#s.page and s.page[n].index==-1)
      s.active_page_index=n
    elseif op=='perf' then
      assert(t[2]:match('^[%w_]+$'))
      local a=df.global.game.main_interface.adventure.perform
      local f=report_file(t[2])
      local name=t[3] or '-'
      f:write(name,'\t',a.open and 1 or 0,'\t',a.mode,'\t',#a.choice,'\n')
      if a.open then
        for i,b in ipairs(a.choice) do
          f:write(name,'\t',i,'\t',b.type,'\t',b.id,'\t',b.list_name,'\t',b.print_name,'\t',b.simple_filter_name,'\n')
        end
      end
      f:close()
    elseif op=='scrollperf' then
      local a=df.global.game.main_interface.adventure.perform
      local j=tonumber(t[2])
      assert(a.open and j>=0 and j<#a.choice)
      a.scroll_position_choice=j
    elseif op=='barterdata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local b=df.global.game.main_interface.adventure.barter
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',tostring(b.open),'\t',b.merchant and b.merchant.id or -1,'\t',b.talkline,'\t',b.entering_offer_currency,'\t',b.amount_str,'\n')
      if b.open then for side=0,1 do
        f:write(t[3],'\tS\t',side,'\t',b.scroll_position_item[side],'\t',b.i_height[side],'\t',b.item_filter[side],'\t',
            b.currency_trade[side],'\t',b.max_currency[side],'\t',#b.good[side],'\t',tostring(b.entering_item_filter[side]),'\n')
        for i,k in ipairs(b.good[side]) do
          local a=b.goodflag[side][i]
          f:write(t[3],'\tG\t',side,'\t',i,'\t',k.id,'\t',k:getType(),'\t',k:getSubtype(),'\t',k:getMaterial(),'\t',
            k:getMaterialIndex(),'\t',k:getStackSize(),'\t',b.good_amount[side][i],'\t',a.selected and 1 or 0,'\t',
            a.contained and 1 or 0,'\t',a.filtered_off and 1 or 0,'\t',dfhack.items.getDescription(k,0,true),'\n')
        end
      end end
      f:close()
    elseif op=='barterpos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local b=df.global.game.main_interface.adventure.barter
      assert(b.open)
      for side=0,1 do
        local limit=math.max(0,b.i_height[side]-(df.global.gps.dimy-30))
        local scroll=tonumber(t[2]) or limit
        b.scroll_position_item[side]=math.min(limit,scroll)
      end
    elseif op=='topic' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local c=df.global.game.main_interface.adventure.conversation
      assert(c.open and not c.selecting_conversation)
      local total,index=0,nil
      for i,k in ipairs(c.conv_choice_info) do
        if k.choice.type==tonumber(t[2]) and index==nil then index=total end
        total=total+#k.title.text+2
      end
      if index then
        local g=df.global.gps
        local pos=math.max(25,g.dimy-5-total)+index-c.choice_scroll_position
        assert(pos>=25 and pos<=g.dimy-6,'topic offscreen '..t[2])
        g.mouse_x,g.mouse_y=math.floor(g.dimx/2)-28,pos
        df.global.enabler.tracking_on=1
        gui.simulateInput(dfhack.gui.getCurViewscreen(true),'_MOUSE_L')
      elseif t[3]~='optional' then error('missing choice '..t[2]) end
    elseif op=='sayto' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local c=df.global.game.main_interface.adventure.conversation
      local count=#c.select_option
      assert(c.open and c.selecting_conversation and count>0 and count<=11)
      local pick
      for i,o in ipairs(c.select_option) do
        local kind=tostring(o):match('^<([^:> ]+)') or '?'
        if t[2]=='crowd' and (kind=='adventure_option_start_shoutingst' or kind=='adventure_option_talk_existing_conversationst') then pick=i break end
        if kind=='adventure_option_talk_new_conversationst' and o.unit_id==tonumber(t[2]) then pick=i break end
      end
      local g=df.global.gps
      assert(pick,'no match for '..t[2])
      g.mouse_x,g.mouse_y=math.floor(g.dimx/2)-26,g.dimy-5-3*(count-pick)
      df.global.enabler.tracking_on=1
      gui.simulateInput(dfhack.gui.getCurViewscreen(true),'_MOUSE_L')
    elseif op=='chatdata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local c=df.global.game.main_interface.adventure.conversation
      local f=report_file(t[2])
      local meta=report_file(t[2]..'Meta')
      f:write(t[3],'\tP\t',tostring(c.open),'\t',c.choice_scroll_position,'\t',#c.conv_choice_info,'\t',c.conv_string_filter,'\t',#c.select_option,'\t',c.select_scroll_position,'\n')
      for i,op in ipairs(c.select_option) do
        local kind=tostring(op):match('^<([^:> ]+)') or '?'
        local obj
        if df.adventure_option_talk_new_conversationst:is_instance(op) then
          obj=op.unit_id>=0 and df.unit.find(op.unit_id) or op.hfid>=0 and df.historical_figure.find(op.hfid)
        end
        local name=obj and dfhack.translation.translateName(obj.name) or ''
        local en=obj and dfhack.translation.translateName(obj.name,true) or ''
        f:write(t[3],'\tT\t',i,'\t',kind,'\t',obj and obj.id or -1,'\t',name,'\t',en,'\n')
      end
      for i,info in ipairs(c.conv_choice_info) do
        local labels,keys={},{}
        for _,k in ipairs(info.title.text) do labels[#labels+1]=k.value end
        for _,k in ipairs(info.keywords) do keys[#keys+1]=k.value end
        meta:write(t[3],'\t',i,'\t',info.orig_index,'\t',info.choice.type,'\t',info.choice.variable1,'\t',
          info.choice.variable2,'\t',info.choice.variable3,'\t',info.choice.variable4,'\t',
          table.concat(labels,'|'),'\n')
        f:write(t[3],'\tC\t',i,'\t',info.orig_index,'\t',info.choice.type,'\t',info.ranking,'\t',#labels,'\t',table.concat(labels,' '),'\t',table.concat(keys,'|'),'\n')
      end
      meta:close()
      f:close()
    elseif op=='maskdata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.adventure.assume_identity
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',tostring(m.open),'\t',m.mode,'\t',m.scroll_position,'\t',#m.choice,'\t',m.filter_str,'\t',m.new_id_fake_unit,'\t',m.new_id_fake_entity_id,'\t',m.new_id_fake_worship_hfid,'\n')
      if m.mode~=1 then
        for i,k in ipairs(m.choice) do
          local id=k.iden and k.iden.id or k.worship_hf and k.worship_hf.id or k.entity and k.entity.id or -1
          f:write(t[3],'\tM\t',i,'\t',k.prof,'\t',df.profession[k.prof] or '?','\t',id,'\t',k.print_name,'\t',k.list_name,'\t',k.simple_filter_name,'\n')
        end
      end
      f:close()
    elseif op=='talkpos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.adventure
      if m.assume_identity.open and m.assume_identity.mode~=1 then
        m.assume_identity.scroll_position=math.max(0,math.min(#m.assume_identity.choice-11,tonumber(t[2])))
      elseif m.conversation.open and not m.conversation.selecting_conversation then
        local total=0
        for i,k in ipairs(m.conversation.conv_choice_info) do total=total+#k.title.text+2 end
        local offset=t[2]=='last' and total-37 or tonumber(t[2])
        m.conversation.choice_scroll_position=math.max(0,offset)
      else error('no dialog') end
    elseif op=='qaactors' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local adventurer=assert(dfhack.world.getAdventurer())
      local f=report_file(t[2])
      local function actor(u)
        local pos=u.pos
        local p=df.profession[u.profession] or '?'
        f:write(t[3],'\t',u.id,'\t',pos.x,'\t',pos.y,'\t',pos.z,'\t',u.race,'\t',p,'\t',u.civ_id,
         '\t',dfhack.translation.translateName(u.name),'\t',dfhack.translation.translateName(u.name,true),'\t',
         u.hist_figure_id,'\t',tostring(dfhack.units.isMerchant(u)),'\n')
      end
      actor(adventurer)
      for _,u in ipairs(df.global.world.units.active) do
        if u~=adventurer and dfhack.units.isAlive(u) and u.hist_figure_id>=0 and u.pos.x>=0 and not u.flags1.caged then actor(u) end
      end
      f:close()
    elseif op=='qatalkto' or op=='qavisitor' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local me=assert(dfhack.world.getAdventurer())
      local u=assert(df.unit.find(tonumber(t[2])))
      assert(dfhack.units.isAlive(me) and dfhack.units.isAlive(u) and u.pos.x>=0 and not u.flags1.caged)
      if op=='qavisitor' then me,u=u,me end
      local landing
      for _,d in ipairs({{-1,0},{1,0},{0,-1},{0,1},{-1,1},{-1,-1},{1,1},{1,-1}}) do
        local p=xyz2pos(u.pos.x+d[1],u.pos.y+d[2],u.pos.z)
        local block=dfhack.maps.getTileBlock(p)
        if block then
          local x,y=p.x%16,p.y%16
          local occ=block.occupancy[x][y]
          if not occ.unit and not occ.unit_grounded and block.walkable[x][y]~=0 and block.designation[x][y].flow_size==0 then
            landing=p break
          end
        end
      end
      assert(landing,'no free adjacent tile')
      local moved=dfhack.units.teleport(me,landing)
      if not moved and op=='qavisitor' then
        -- Only this disposable, unsaved adventure fixture moves a visitor.
        -- Some versions of DFHack decline teleport() in adventure mode.
        assert(os.getenv('SDL_AUDIODRIVER')=='dummy' and me~=dfhack.world.getAdventurer())
        local from,to=me.pos,landing
        local old=dfhack.maps.getTileBlock(from).occupancy[from.x%16][from.y%16]
        local new=dfhack.maps.getTileBlock(to).occupancy[to.x%16][to.y%16]
        assert(not new.unit and not new.unit_grounded and not me.flags1.caged)
        if me.flags1.on_ground then
          old.unit_grounded=false
          new.unit_grounded=true
        else
          old.unit=false
          new.unit=true
        end
        me.pos.x,me.pos.y,me.pos.z=to.x,to.y,to.z
      end
      assert(me.pos.x==landing.x and me.pos.y==landing.y and me.pos.z==landing.z,
          ('could not approach %s (%s), now at %d,%d,%d'):format(u.id,tostring(moved),me.pos.x,me.pos.y,me.pos.z))
      log('approached '..u.id)
    elseif op=='adreports' then
      assert(t[2]:match('^[%w_]+$'))
      local a=df.global.game.main_interface.adventure
      local f=report_file(t[2])
      local name=t[3] or '-'
      local collections={df.global.world.status.adv_announcement,a.announcements.adv_announcement,a.conversation.adv_announcement}
      for j,ls in ipairs(collections) do
        for i,r in ipairs(ls) do
          f:write(name,'\t',j,'\t',i,'\t',r.parent and r.parent.id or -1,'\t',r.parent and r.parent.text or '','\t',r.str,'\n')
        end
      end
      f:close()
    elseif op=='desc' then
      assert(t[2]:match('^[%w_]+$'))
      local p=df.global.game.main_interface.view_sheets
      local f=report_file(t[2])
      local x={}
      for i,w in ipairs(p.description.text) do x[#x+1]=w.value end
      f:write(t[3] or '-','\t',p.description_width,'\t',p.raw_description,'\t',table.concat(x,'|'),'\n')
      f:close()
    elseif op=='needlevel' then
      -- Test all native need descriptions in the paused, throw-away QA fort.
      -- Restore the original temporary focus values before changing panels.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      local mi=df.global.game.main_interface
      assert(not mi.view_sheets.open)
      local saved=opened.qa_focus_saved
      if saved then
        for _,r in ipairs(saved) do r.need[r.key]=r.prev end
        opened.qa_focus_saved=nil
      end
      if t[2]~='restore' then
        local level=assert(tonumber(t[2]))
        assert(math.abs(level)<=100000)
        saved={}
        opened.qa_focus_saved=saved
        for i,u in ipairs(df.global.world.units.active) do
          if dfhack.units.isCitizen(u) and u.status.current_soul then
            local p=u.status.current_soul.personality
            if t[4]=='coverage' and (u.id==828 or u.id==834) then
              -- Exercise every kind of need, including solitary meditation,
              -- in two explicitly selected residents of the QA save.
              local list=p.needs
              local first=u.id==828 and 0 or 8
              assert(#list==(first==0 and 21 or 23))
              local last=#list-1
              assert(list[last].id==2 and list[last].deity_id>=0)
              for i,n in ipairs(list) do
                if i<last then
                  local key=first+i
                  if first==0 and i>=2 then key=key+1 end
                  assert(n.deity_id==-1 and key<30)
                  saved[#saved+1]={need=n,key='id',prev=n.id}
                  n.id=key
                elseif first~=0 then
                  saved[#saved+1]={need=n,key='deity_id',prev=n.deity_id}
                  n.deity_id=-1
                end
              end
            end
            if t[3] then
              local focus=assert(tonumber(t[3]))
              assert(focus>=0 and focus<=220)
              saved[#saved+1]={need=p,key='current_focus',prev=p.current_focus}
              p.current_focus=focus
              if t[4]=='coverage' then
                saved[#saved+1]={need=p,key='undistracted_focus',prev=p.undistracted_focus}
                p.undistracted_focus=100
              end
            end
            for _,n in ipairs(p.needs) do
              saved[#saved+1]={need=n,key='focus_level',prev=n.focus_level}
              n.focus_level=level
            end
          end
        end
        log('QA need focus '..level..' on '..#saved)
      else
        log('QA need focus restored')
      end
    elseif op=='sitepoint' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',scr) or dfhack.gui.matchFocusString('choose_game_type',scr))
      local h=df.global.gps
      h.mouse_x=tonumber(t[2])
      h.mouse_y=tonumber(t[3])
      h.precise_mouse_x=h.mouse_x*h.tile_pixel_x+4
      h.precise_mouse_y=h.mouse_y*h.tile_pixel_y+4
      df.global.enabler.tracking_on=1
      df.global.enabler.mouse_focus=true
      if t[4]=='click' then gui.simulateInput(scr,'_MOUSE_L') end
      if t[4]=='back' then gui.simulateInput(scr,'_MOUSE_R') end
    elseif op=='findtop' or op=='findgrade' or op=='findmeta' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',z))
      if op=='findtop' then
        local n=tonumber(t[2])
        assert(z.doing_site_finder and n>=0 and n<=#z.find_param_list-11)
        z.scroll_position_param=n
      elseif op=='findgrade' then
        local n=tonumber(t[2])
        assert(z.doing_site_finder and n>=-1 and n<=3)
        z.find_param[19]=n
      else
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',z.scroll_position_param,'\t',#z.find_param_list,'\t',z.find_results,'\t',
                z.find_cur_best_value,'\t',z.find_block_x,'\t',z.find_block_y,'\t',tostring(z.doing_site_finder),'\n')
        local ore={}
        for _,id in ipairs(z.find_metal_ore) do ore[id]=1 end
        for _,id in ipairs(z.skip_metal_ore) do ore[id]=0 end
        for i,id in ipairs(z.find_param_list) do
          local v=id<22 and z.find_param[id] or ore[id-30000] or -1
          f:write(t[3],'\tV\t',i,'\t',id,'\t',v,'\n')
        end
        f:close()
      end
    elseif op=='sitepass' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      if dfhack.gui.matchFocusString('choose_start_site',z) then
        local wd=df.global.world.world_data
        assert(wd.world_width==33 and wd.world_height==33 and z.zoomed_in and z.choosing_embark)
        local a={}
        for i=2,#t do a[#a+1]=string.char(tonumber(t[i])) end
        local needle=table.concat(a)
        assert(#needle==7)
        for y=1,38 do
          local b={}
          for x=4,10 do
            local pen=dfhack.screen.readTile(x,y,false)
            b[#b+1]=string.char((pen and pen.ch or 0)%256)
          end
          if table.concat(b)==needle then
            local h=df.global.gps
            h.mouse_x=6 h.mouse_y=y
            h.precise_mouse_x=6*h.tile_pixel_x+4
            h.precise_mouse_y=y*h.tile_pixel_y+4
            df.global.enabler.tracking_on=1
            gui.simulateInput(z,'_MOUSE_L')
            log('clicked site confirmation at '..y)
            break
          end
        end
      end
    elseif op=='sitecam' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',z))
      local wd=df.global.world.world_data
      assert(wd.world_width==33 and wd.world_height==33 and not z.zoomed_in)
      z.region_cent_x=0
      z.region_cent_y=15
    elseif op=='sitegrade' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site/SiteFinder',z))
      if z.find_block_x~=-1 and retries<200 then
        retries=retries+1
        idx=idx-1
        delay=8
      else
        local wd=df.global.world.world_data
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',z.find_param[19],'\t',z.find_results,'\t',z.find_cur_best_value,
                '\t',z.find_block_x,'\t',wd.world_width,'\t',wd.world_height,'\t',retries,'\n')
        retries=0
        for x=0,wd.world_width-1 do
          for y=0,wd.world_height-1 do
            local tile=dfhack.maps.getRegionBiome(x,y)
            f:write(t[3],'\tR\t',x,'\t',y,'\t',tile.finder_rank,'\t',tile.elevation,'\t',tile.geo_index,'\n')
          end
        end
        f:close()
        log('read search ranks '..t[3])
      end
    elseif op=='diffmeta' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/CustomSettings',scr))
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',scr.scroll_position_params,'\t',#scr.member,'\n')
      local first=scr.scroll_position_params
      for i=first,math.min(first+16,#scr.member-1) do
        local m=scr.member[i]
        local function read(fn)
          local ok,v=pcall(fn)
          return ok and tostring(v) or ''
        end
        local lo=read(function() return m.min end)
        local hi=read(function() return m.max end)
        local value=read(function() return m.val_ptr.value end)
        local range=read(function() return m.does_have_min_max end)
        f:write(t[3],'\tD\t',i,'\t',m.text,'\t',lo,'\t',hi,'\t',value,'\t',range,'\n')
      end
      f:close()
    elseif op=='expscroll' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/Dwarves',z))
      local n=tonumber(t[2])
      assert(n>=0 and n<#z.embark_skills[z.current_skill_tab])
      z.scroll=n
      z.selected_sk=n
    elseif op=='expmeta' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame',z))
      local f=report_file(t[2])
      local total=0
      for _,u in ipairs(z.dwarf_info) do total=total+u.skill_picks_left end
      local tab=z.current_skill_tab
      local u=z.dwarf_info[z.selected_u]
      local list=z.embark_skills[tab]
      f:write(t[3],'\tP\t',z.scroll,'\t',#list,'\t',tab,'\t',z.selected_u,'\t',u.skill_picks_left,
              '\t',z.points_remaining,'\t',total,'\t',tostring(z.embark_confirmation),'\t',z.saving_profile,'\n')
      for i,j in ipairs(list) do
        f:write(t[3],'\tS\t',i,'\t',j,'\t',df.job_skill[j],'\t',u.skilllevel[j],'\n')
      end
      f:close()
    elseif op=='petto' or op=='petsmeta' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/Animals',z))
      if op=='petto' then
        local n=t[2]=='last' and math.max(0,#z.etl.race-16) or tonumber(t[2])
        assert(n>=0 and n<#z.etl.race)
        z.scroll=n
        z.selected_pet=n
      else
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',z.scroll,'\t',#z.etl.race,'\t',z.points_remaining,'\t',z.selected_pet,
                '\t',z.chosen_pet_selected,'\t',#z.chosen_pet_index,'\n')
        for i,k in ipairs(z.chosen_pet_index) do
          f:write(t[3],'\tC\t',i,'\t',k,'\t',z.chosen_pet_num[i],'\n')
        end
        for i,j in ipairs(z.etl.race) do
          local r=df.global.world.raws.creatures.all[j]
          local b=z.etl.caste[i]
          local c=r.caste[b]
          local p=z.etl.profession[i]
          f:write(t[3],'\tA\t',i,'\t',j,'\t',b,'\t',p,'\t',z.availpetrace_num[i],'\t',
            r.creature_id,'\t',c.caste_id,'\t',df.profession[p],'\t',r.name[0],'\t',r.name[1],
            '\t',c.caste_name[0],'\t',c.caste_name[1],'\t',c.sex,'\n')
        end
        f:close()
      end
    elseif op=='popupinfo' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      local help=df.global.game.main_interface.help
      f:write(t[3],'\tP\t',tostring(help.open),'\t',tostring(help.context),'\t',#help.text,'\n')
      if help.open then
        for i,b in ipairs(help.text) do
          f:write(t[3],'\tB\t',i,'\t',b.current_width,'\t',#b.word,'\n')
          for j,k in ipairs(b.word) do
            if k.str~='' then
              f:write(t[3],'\tW\t',i,'\t',j,'\t',k.px,'\t',k.py,'\t',k.link_index,'\t',k.str,'\n')
            end
          end
        end
      end
      f:close()
    elseif op=='spheres' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      local enum=df.sphere_type
      assert(enum and enum._last_item)
      for i=0,enum._last_item do
        if enum[i] then
          local fields={i,enum[i]}
          local attrs=enum.attrs and enum.attrs[i]
          for _,k in ipairs({'caption','name','noun','name_plural','adjective','symbol'}) do
            local ok,v=pcall(function() return attrs[k] end)
            fields[#fields+1]=ok and v and tostring(v) or ''
          end
          f:write(table.concat(fields,'\t'),'\n')
        end
      end
      f:close()
      log('sphere names recorded')
    elseif op=='skilllex' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      local function get(s,k)
        local ok,v=pcall(function() return s[k] end)
        return ok and v and tostring(v) or ''
      end
      for i=0,df.job_skill._last_item do
        local key=df.job_skill[i]
        if key then
          local a=df.job_skill.attrs[i]
          f:write(i,'\t',key,'\t',get(a,'caption'),'\t',get(a,'caption_noun'),
              '\t',get(a,'caption_noun_plural'),'\t',get(a,'profession'),'\n')
        end
      end
      f:close()
      log('skill vocabulary recorded')
    elseif op=='worldlabels' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('new_region',z) and (t[2]=='enable' or t[2]=='disable'))
      dfhack.run_command('overlay',t[2],'ru-view.labels')
      log('QA world labels '..t[2])
      delay=20
    elseif op=='outfitlabels' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/Items',z) and (t[2]=='enable' or t[2]=='disable'))
      dfhack.run_command('overlay',t[2],'ru-view.labels')
      log('QA overlay '..t[2])
      delay=20
    elseif op=='outfitpages' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/Items',z) and z.item_filter=='')
      local w,h=dfhack.screen.getWindowSize()
      local count=math.floor((h-24)/3)+1
      local x=math.floor(w/2)+37
      local function get(k)
        while k<#z.etl.list and #z.etl.list[k]==0 do k=k+1 end
        return k
      end
      if not outfitCursor then
        local k=get(tonumber(t[3]) or 0)
        outfitCursor={k=k,p=0,n=0,steps=0}
      else
        local function row(x,y,last)
          local a={}
          for u=x,last do
            local pen=dfhack.screen.readTile(u,y,false)
            local c=pen and pen.ch or 0
            a[#a+1]=string.char(c>=32 and c<256 and c or 32)
          end
          return (table.concat(a):gsub(' +$',''))
        end
        local cur=outfitCursor
        local k,p=cur.k,cur.p
        assert(k==z.current_category and p==z.scroll_position_category_item)
        local list=z.etl.list[k]
        local price=w-(#list>count and 25 or 23)
        local f=report_file(t[2])
        f:write('P\t',k,'\t',p,'\t',#list,'\t',w,'\t',h,'\n')
        for i=p,math.min(p+count,#list)-1 do
          local it=list[i]
          local y=12+(i-p)*3
          local ty=df.item_type[it.item_type]
          local sex=-1
          if ty=='FISH' then
            local r=df.global.world.raws.creatures.all[it.mattype]
            if r and it.matindex>=0 and it.matindex<#r.caste then sex=r.caste[it.matindex].sex end
          end
          local buttons={}
          for u=price+9,price+14 do
            local pen=dfhack.screen.readTile(u,y,false)
            buttons[#buttons+1]=tostring(pen.tile or pen.ch or 0)
          end
          f:write('I\t',k,'\t',i,'\t',ty,'\t',it.item_subtype,'\t',it.mattype,'\t',it.matindex,
            '\t',it.on,'\t',sex,'\t',row(x,y-1,price+8),'\t',row(x,y,price-1),'\t',
            row(x,y+1,price+8),'\t',row(price,y,price+8),'\t',table.concat(buttons,'/'),'\n')
        end
        f:close()
        cur.n=cur.n+math.min(count,#list-p)
        cur.steps=cur.steps+1
        if p+count<#list then cur.p=math.min(p+count,#list-count)
        else cur.p=0 cur.k=get(k+1) end
        if cur.steps%100==0 or cur.k>=#z.etl.list then log(t[2]..' pages '..cur.steps..' rows '..cur.n) end
      end
      if outfitCursor.k<#z.etl.list and (not t[4] or outfitCursor.k<=tonumber(t[4])) then
        z.current_category=outfitCursor.k
        z.scroll_position_category_item=outfitCursor.p
        idx=idx-1
        delay=4
      else
        log('checked '..t[2]..' pages '..outfitCursor.steps..' rows '..outfitCursor.n)
        outfitCursor=nil
      end
    elseif op=='cropmatches' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local z=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('setupdwarfgame/Items',z))
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',z.current_category,'\t',z.scroll_position_category_item,'\t',z.item_filter,'\n')
      for k=0,#z.etl.list-1 do
        for i,it in ipairs(z.etl.list[k]) do
          if it.on~=0 then f:write(t[3],'\tM\t',k,'\t',i,'\n') end
        end
      end
      f:close()
    elseif op=='gamemodes' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local f=report_file(t[2])
      for j,mode in ipairs(scr.gametypes) do
        f:write('option\t',j,'\t',mode,'\t',df.game_type[mode] or '', '\n')
      end
      for i,z in ipairs(scr.game_type_box) do
        local lines={}
        for _,v in ipairs(z.text) do lines[#lines+1]=v.value end
        f:write('mode\t',i,'\t',table.concat(lines,'|'),'\n')
      end
      f:close()
    elseif op=='pluraldata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      local function get(o,k)
        if o==nil then return nil end
        local ok,v=pcall(function() return o[k] end)
        if ok then return v end
      end
      local function val(o,k)
        local v=get(o,k)
        return type(v)=='string' and (v:gsub('[\t\n\r]',' ')) or ''
      end
      local schema={}
      local function dump(tag,o)
        if not o or schema[tag] then return end
        schema[tag]=true
        for k,v in pairs(o) do
          local label=type(v)=='string' and (v:gsub('[\t\n\r]',' ')) or tostring(v):gsub(': 0x%x+>','>')
          f:write('schema\t',tag,'\t',tostring(k),'\t',label,'\n')
        end
      end
      local function list(o) return get(o,'all') or o or {} end
      local seen={}
      local function record(kind,v,s,p)
        if not v then return end
        local a=val(v,s)
        local b=val(v,p)
        local key=kind..'\t'..a..'\t'..b
        if a=='' and b=='' or seen[key] then return end
        seen[key]=true
        f:write(key,'\n')
      end
      local r=df.global.world.raws
      dump('raws',r)
      for _,plant in ipairs(list(r.plants)) do
        dump('plant',plant)
        for j,g in ipairs(get(plant,'growths') or {}) do
          dump('growth',g)
          record('GROWTH_NAME',g,'name','name_plural')
        end
      end
      for _,rock in ipairs(list(r.inorganics)) do
        dump('rock',rock)
        local m=get(rock,'material')
        if m then
          dump('material',m)
          record('IS_GEM',m,'gem_name1','gem_name2')
        end
      end
      for _,cr in ipairs(list(r.creatures)) do
        dump('creature',cr)
        for _,ca in ipairs(cr.caste) do
          dump('caste',ca)
          local body=get(ca,'body_info')
          if body then
            dump('body',body)
            for _,bp in ipairs(get(body,'body_parts') or {}) do
              dump('bp',bp)
              local xs,ys=bp.name_singular,bp.name_plural
              for j,v in ipairs(xs) do
                local a=v.value
                local b=j<#ys and ys[j].value or ''
                local kind=j==0 and 'BP' or 'INDIVIDUAL_NAME'
                local key=kind..'\t'..a..'\t'..b
                if not seen[key] then seen[key]=true f:write(key,'\n') end
              end
            end
          end
        end
        for _,v in ipairs(get(cr,'tissue') or {}) do
          dump('tissue',v)
          record('TISSUE_NAME',v,'tissue_name_singular','tissue_name_plural')
        end
      end
      f:close()
      log('plural sources recorded')
    elseif op=='sheetpos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_unid>0)
      local box=p.personality_box
      local total=0
      for i,z in ipairs(box) do total=total+#z.line end
      local display=df.global.gps.dimy-25
      local goal=t[2]=='last' and total-display or tonumber(t[2])
      p.scroll_position_personality=math.max(0,math.min(goal,total-1))
    elseif op=='sheetinfo' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_unid>0)
      local unit=assert(df.unit.find(p.viewing_unid[#p.viewing_unid-1]))
      local f=report_file(t[2])
      local personality=unit.status.current_soul.personality
      f:write(t[3],'\tP\t',unit.id,'\t',unit.sex,'\t',p.personality_active_tab,'\t',p.scroll_position_personality,'\t',#p.personality_box,'\t',#personality.needs,'\n')
      f:write(t[3],'\tF\t',personality.current_focus,'\t',personality.undistracted_focus,'\n')
      for i,n in ipairs(personality.needs) do
        local values={}
        for k,v in pairs(n) do values[#values+1]=tostring(k)..'='..tostring(v) end
        f:write(t[3],'\tN\t',i,'\t',table.concat(values,'\t'),'\n')
      end
      f:close()
    elseif op=='minddata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_unid>0)
      local unit=assert(df.unit.find(p.viewing_unid[#p.viewing_unid-1]))
      local f=report_file(t[2])
      local function safe(s) return (s:gsub('[\n\r\t]+',' ')) end
      local raw,shown={},{}
      for i,k in ipairs(p.current_thought.text) do shown[#shown+1]=safe(k.value) end
      f:write(t[3],'\tP\t',unit.id,'\t',unit.sex,'\t',p.thoughts_active_tab,'\t',p.scroll_position_thoughts,
          '\t',safe(p.raw_current_thought),'\t',table.concat(shown,'|'),'\n')
      for _,ls in ipairs({{'T',p.raw_thought_str,p.thought_box},{'M',p.thoughts_raw_memory_str,p.thoughts_memory_box}}) do
        local kind,src,disp=table.unpack(ls)
        for i,k in ipairs(src) do
          local a,c={},{}
          if i<#disp and disp[i] then
            for j,r in ipairs(disp[i].line) do
              a[#a+1]=safe(r.text)
              c[#c+1]=(r.color:gsub('.',function(x) return string.format('%02x',string.byte(x)) end))
            end
          end
          f:write(t[3],'\t',kind,'\t',i,'\t',safe(k.value),'\t',table.concat(a,'|'),'\t',table.concat(c,'|'),'\n')
        end
      end
      f:close()
    elseif op=='colors' then
      assert(t[2]:match('^[%w_]+$'))
      local p=df.global.game.main_interface.view_sheets
      local a=p[t[3]..'_box']
      local b=p[t[3]..'_raw_str']
      local f=report_file(t[2])
      for i,q in ipairs(a) do
        f:write('box\t',i,'\t',q.width,'\t',#q.line,'\t',t[3],'\t',i<#b and b[i].value or '','\n')
        for j,r in ipairs(q.line) do
          local c=(r.color:gsub('.',function(x) return string.format('%02x',string.byte(x)) end))
          f:write(j,'\t',r.text,'\t',c,'\n')
        end
      end
      f:close()
    elseif op=='report' then
      assert(t[2]:match('^[%w_]+$'))
      local panel=df.global.game.main_interface.view_sheets
      local raw=panel[t[3]..'_raw_str']
      local disp=panel[t[3]..'_box']
      local f=report_file(t[2])
      for i,text in ipairs(raw) do
        if text and #text.value>0 then
          local a={}
          if i<#disp and disp[i] then
            for j,l in ipairs(disp[i].line) do a[#a+1]=l.text end
          end
          f:write(t[3],'\t',text.value,'\t',table.concat(a,'|'),'\n')
        end
      end
      f:close()
    elseif op=='boxes' then
      assert(t[2]:match('^[%w_]+$'))
      local scr=dfhack.gui.getCurViewscreen(true)
      local sheet=scr.csheet[scr.active_sheet_index]
      local f=report_file(t[2])
      local sex=df.global.world.raws.creatures.all[sheet.race].caste[sheet.caste].sex
      for i,key in ipairs({'appearance_text','personality_text','civ_values_text','personal_values_text','background_text','background_desc'}) do
        local a=sheet[key].text
        if #a>0 then
          local temp={}
          for k,v in ipairs(a) do temp[#temp+1]=v.value end
          f:write(key,'\t',tostring(sex),'\t',table.concat(temp,'|'),'\n')
        end
      end
      f:close()
    elseif op=='samples' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      assert(t[2]:match('^[%w_]+$'))
      local input=assert(io.open('qa/'..t[2]..'.in','rb'))
      local f=report_file(t[3])
      local i=0
      for l in input:lines() do
        if i>=tonumber(t[4]) and i<tonumber(t[5]) then
          local s=l:gsub('\r$','')
          f:write(i,'\tSample\t',s,'\n')
          dfhack.gui.showAnnouncement(s,7,true)
        end
        i=i+1
      end
      input:close()
      f:close()
    elseif op=='reporttest' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local target=assert(io.open('df-ru/adaptation/reports.tsv','rb'))
      local names=assert(io.open('df-ru/words.txt','rb'))
      local a=names:read('*l'):match('^([^\t]+)')
      names:close()
      local unit=dfhack.units.getCitizens()[1]
      local b=unit and unit.name.first_name or a
      local f=report_file(t[2])
      local i=0
      for l in target:lines() do
        local key=l:match('^([^\t]+)')
        if key and i>=tonumber(t[3]) and i<tonumber(t[4]) then
          local value=key:gsub('{X}',b):gsub('{A}',a):gsub('{B}',b)
          f:write(i,'\t',key,'\t',value,'\n')
          dfhack.gui.showAnnouncement(value,7,true)
        end
        i=i+1
      end
      target:close()
      f:close()
    elseif op=='overprobe' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      log('overlay rc '..tostring(dfhack.run_command('enable','overlay')))
    elseif op=='overconfig' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      log('overlay config '..tostring(dfhack.run_command('overlay','disable','all')))
    elseif op=='orders' then
      assert(t[2]:match('^[%w_]+$'))
      local a=df.global.game.main_interface.create_work_order
      assert(a.open)
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      for i,x in ipairs(a.jminfo_master) do
        f:write(i,'\t',x.job_type,'\t',x.reaction_name,'\t',x.item_type,'\t',x.item_subtype,'\t',x.mat_type,'\t',x.mat_index,'\t',x.name,'\t',x.compare_str,'\n')
      end
      f:close()
      log('orders '..#a.jminfo_master)
    elseif op=='scrollorders' then
      local a=df.global.game.main_interface.create_work_order
      local n=tonumber(t[2])
      assert(a.open and n>=0 and n<#a.building[a.selected_building_index].jminfo)
      a.scroll_position_job=n
    elseif op=='wordsel' then
      assert(t[2]:match('^[%w_]+$'))
      local a=df.global.game.main_interface.name_creator
      assert(a.open)
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      for i,x in ipairs(a.word_index) do
        f:write(i,'\t',x,'\t',tostring(a.word_index_asp[i]),'\t',tostring(a.word_index_asp[i*2]),'\t',tostring(a.word_index_asp[i*2+1]),'\n')
      end
      f:close()
      log('words '..#a.word_index)
    elseif op=='scrollwords' then
      local a=df.global.game.main_interface.name_creator
      local n=tonumber(t[2])
      assert(a.open and n>=0 and n<#a.word_index)
      a.scroll_position_word=n
    elseif op=='sheetlist' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local v=df.global.game.main_interface.view_sheets
      local unit=assert(df.unit.find(v.active_id))
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',v.active_id,'\t',v.scroll_position_inventory,'\t',v.scroll_position_unit_skill,'\n')
      if t[4]=='gear' then
        local function itemrow(i,item,depth)
          f:write(t[3],'\tI\t',i,'\t',depth,'\t',item.id,'\t',df.item_type[item:getType()] or '-','\t',
            item:getSubtype(),'\t',item:getMaterial(),'\t',item:getMaterialIndex(),'\t',item.stack_size,
            '\t',dfhack.items.getDescription(item,0),'\t',dfhack.items.getDescription(item,0,true),'\n')
        end
        for i,k in ipairs(unit.inventory) do
          itemrow(i,k.item,0)
          for _,ch in ipairs(dfhack.items.getContainedItems(k.item)) do itemrow(i,ch,1) end
        end
      elseif t[4]=='ties' then
        f:write(t[3],'\tL\t',v.scroll_position_relations,'\t',#v.rel_name,'\n')
        for i,k in ipairs(v.rel_name) do
          local hf=v.rel_hf[i]
          local un=v.rel_unid[i]>=0 and df.unit.find(v.rel_unid[i])
          local sex=hf and hf.sex or un and un.sex or -1
          local job=hf and df.profession[hf.profession] or un and df.profession[un.profession]
          local race=hf and hf.race or un and un.race or -1
          f:write(t[3],'\tR\t',i,'\t',v.rel_unid[i],'\t',hf and hf.id or -1,'\t',v.relation[i],'\t',sex,'\t',
            job or '?','\t',race,'\t',un and un.custom_profession or '', '\t',k.value,'\n')
        end
      elseif t[4]=='skills' then
        for i,sk in ipairs(v.unit_skill) do
          f:write(t[3],'\tS\t',i,'\t',sk,'\t',df.job_skill[sk] or '?','\t',v.unit_skill_val[i],'\t',v.unit_skill_val_w_rust[i],'\n')
        end
      elseif t[4]=='overview' then
        for _,n in ipairs({'labor','combat','other'}) do
          for i=0,v[n..'_skill_num']-1 do
            local sk=v[n..'_skill_ind'][i]
            f:write(t[3],'\tU\t',i,'\t',n,'\t',df.job_skill[sk] or '?','\t',v[n..'_skill_val'][i],'\t',v[n..'_skill_w_rust'][i],'\n')
          end
        end
      end
      f:close()
    elseif op=='itemlabels' then
      assert(t[2]:match('^[%w_]+$'))
      local unit=assert(dfhack.gui.getSelectedUnit(true))
      local f=report_file(t[2])
      for i,x in ipairs(unit.inventory) do
        local item=x.item
        f:write(unit.id,'\t',i,'\t',item.id,'\t',item:getType(),'\t',item:getSubtype(),'\t',dfhack.items.getDescription(item,0),'\t',dfhack.items.getDescription(item,0,true),'\t',dfhack.items.getReadableDescription(item),'\n')
      end
      f:close()
    elseif op=='musicprobe' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local unit=assert(dfhack.gui.getSelectedUnit(true))
      local mat=assert(dfhack.matinfo.find('INORGANIC:IRON'))
      for i=2,#t do
        local kind=t[i]:sub(1,1)=='i' and df.item_type.INSTRUMENT or df.item_type.TOOL
        local subtype=tonumber(t[i]:sub(2))
        local list=assert(dfhack.items.createItem(unit,kind,subtype,mat.type,mat.index))
        local item=assert(list[1])
        assert(dfhack.items.moveToInventory(item,unit,0,0))
        log('music probe '..item.id..' '..subtype)
      end
    elseif op=='instruments' then
      assert(t[2]:match('^[%w_]+$'))
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      local raws=df.global.world.raws
      local sets={{'i',raws.itemdefs.instruments},{'t',raws.itemdefs.tools},{'r',raws.reactions.reactions}}
      for _,ls in ipairs(sets) do
        local k=ls[1]
        for i,v in ipairs(ls[2]) do
          if k=='r' then
            f:write(k,'\t',i,'\t',v.code,'\t',v.name,'\t\t\n')
          else
            f:write(k,'\t',i,'\t',v.id,'\t',v.name,'\t',v.name_plural,'\t',v.description:gsub('[\n\r\t]',' '),'\n')
          end
        end
      end
      f:close()
      log('instruments '..#raws.itemdefs.instruments)
    elseif op=='books' then
      assert(t[2]:match('^[%w_]+$'))
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      local wc=df.global.world.written_contents.all
      for i,w in ipairs(wc) do
        if w and w.title then f:write(w.id,'\t',w.title,'\n') end
      end
      f:close()
      log('books recorded '..#wc)
    elseif op=='adlog' then
      assert(t[2]:match('^[%w_]+$'))
      local scr=dfhack.gui.getCurViewscreen(true)
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      for _,k in ipairs({'adventure_log_event','entity_entry','histfig_entry','site_entry','artifact_entry','subregion_entry','bestiary_entry','agreement_entry'}) do
        for i,v in ipairs(scr[k]) do
          local a,b={},{}
          if k=='adventure_log_event' then
            for _,w in ipairs(v.p_list_box.text) do b[#b+1]=w.value end
          end
          for _,w in ipairs(v.main_text_box.text) do a[#a+1]=w.value end
          f:write(k,'\t',i,'\t',k=='adventure_log_event' and v.p_list_name or '','\t',table.concat(b,'|'),'\t',table.concat(a,'|'),'\n')
        end
      end
      f:close()
    elseif op=='box' then
      assert(t[2]:match('^[%w_]+$'))
      local field=dfhack.gui.getCurViewscreen(true)
      for i=3,#t do field=field[tonumber(t[i]) or t[i]] end
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      for k,v in ipairs(field.text) do f:write(v.value,'\n') end
      f:close()
    elseif op=='fields' or op=='game' or op=='world' or op=='gps' or op=='plot' then
      assert(t[2]:match('^[%w_]+$'))
      local field=op=='game' and df.global.game.main_interface or op=='world' and df.global.world or op=='gps' and df.global.gps or op=='plot' and df.global.plotinfo or dfhack.gui.getCurViewscreen(true)
      for i=3,#t do field=field[tonumber(t[i]) or t[i]] end
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      local n=0
      for k,v in pairs(field) do
        local val=type(v)=='string' and v or tostring(v):gsub(': 0x%x+>', '>')
        if type(v)=='userdata' then
          local good,count=pcall(function() return #v end)
          if good then val=val..' len='..count end
        end
        f:write(tostring(k)..'\t'..val..'\n')
        n=n+1
        if n>300 then break end
      end
      f:close()
      log('schema '..t[2])
    elseif op=='collectreports' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      for i,r in ipairs(df.global.world.status.reports) do
        if r then
          f:write(i,'\t',r.id,'\t',r.type,'\t',df.announcement_type[r.type] or '', '\t',tostring(r.repeat_count),'\t',r.text:gsub('[\t\n\r]',' '),'\n')
        end
      end
      f:close()
    elseif op=='uitouch' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/DWARF_ARENA',scr))
      local h=df.global.gps
      local e=df.global.enabler
      h.mouse_x=tonumber(t[2])
      h.mouse_y=tonumber(t[3])
      h.precise_mouse_x=h.mouse_x*h.tile_pixel_x+2
      h.precise_mouse_y=h.mouse_y*h.tile_pixel_y+3
      e.tracking_on=1
      e.mouse_focus=true
      e.mouse_lbut=tonumber(t[4])
      e.mouse_lbut_down=tonumber(t[5])
      e.mouse_lbut_lift=tonumber(t[6])
      if t[7]=='click' then gui.simulateInput(scr,'_MOUSE_L')
      elseif t[7]=='both' then gui.simulateInput(scr,'_MOUSE_L','_MOUSE_L_DOWN')
      elseif t[7]=='down' then gui.simulateInput(scr,'_MOUSE_L_DOWN')
      elseif t[7]=='lift' then gui.simulateInput(scr,{}) end
    elseif op=='fightview' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local a=df.global.game.main_interface.announcement_alert
      assert(a.open)
      local chosen,maxn=-1,-1
      for i=0,#a.zoom_line_unit-1 do
        local u=a.zoom_line_unit[i]
        local k=a.zoom_line_unit_uac[i]
        if u and k>=0 and k<=2 then
          local n=#u.reports.log[k]
          if n>maxn and (not t[2] or u.id==tonumber(t[2])) then maxn,chosen=n,i end
        end
      end
      if chosen>=0 then
        a.viewing_unit=a.zoom_line_unit[chosen]
        a.viewing_unit_uac=a.zoom_line_unit_uac[chosen]
        log('viewing unit '..a.viewing_unit.id..' count '..maxn)
      else log('unit without combat reports') end
    elseif op=='uacdata' then
      local a=df.global.game.main_interface.announcement_alert
      local f=report_file(t[2])
      for i,r in ipairs(a.uac_text.text) do
        local ann=a.uac_zoom_line_ann[i]
        f:write(i,'\t',a.uac_zoom_line_is_start[i] and 1 or 0,'\t',ann and ann.id or -1,'\t',ann and ann.text or '','\t',r.value,'\n')
      end
      f:close()
    elseif op=='viewfighter' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local a=df.global.game.main_interface.announcement_alert
      assert(a.open)
      local idx=tonumber(t[2])
      assert(idx and idx>=0 and idx<#a.zoom_line_unit)
      local unit=assert(a.zoom_line_unit[idx])
      local group=a.zoom_line_unit_uac[idx]
      assert(group>=0 and group<3)
      log('fighter '..unit.id..' group '..group..' reports '..#unit.reports.log[group])
      if t[3]=='activate' then
        a.viewing_unit=unit
        a.viewing_unit_uac=group
      end
    elseif op=='inputflags' then
      local f=report_file(t[2])
      for k,v in pairs(df.global.enabler) do
        if tostring(k):find('mouse') or tostring(k):find('but') or tostring(k):find('track') then
          f:write(tostring(k),'\t',tostring(v),'\n')
        end
      end
      f:close()
    elseif op=='arenarows' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      local f=report_file(t[2])
      for i,r in ipairs(m.races_filtered) do
        local a=df.global.world.raws.creatures.all[r]
        local c=m.castes_filtered[i]
        f:write(i,'\t',r,'\t',c,'\t',a.creature_id,'\t',a.name[0],'\t',a.caste[c].caste_name[0],'\t',a.caste[c].sex,'\n')
      end
      f:close()
    elseif op=='arenatarget' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      assert(m.open)
      for i,r in ipairs(m.races_filtered) do
        local a=df.global.world.raws.creatures.all[r]
        if a.creature_id==t[2] and m.castes_filtered[i]==tonumber(t[3]) then
          m.scroll_position_creature=i
          log('selected arena row '..i..' '..a.creature_id)
          break
        end
      end
    elseif op=='arenagear' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      assert(m.open and m.context==2)
      m.scroll_position_equipment_available=tonumber(t[2])
      if t[3] then m.scroll_position_equipment_available_cat=tonumber(t[3]) end
    elseif op=='geardata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      assert(m.open and m.context==2)
      local f=report_file(t[2])
      for i,n in ipairs(m.equipment_category) do
        local choices=m.etl.list[n]
        f:write(i..'\t'..n..'\t'..#choices..'\n')
      end
      f:close()
      if t[3]=='end' then m.scroll_position_equipment_available=math.max(0,#m.etl.list[m.current_category]-8) end
    elseif op=='findgear' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      assert(m.open and m.context==2 and m.current_category==11)
      for i,e in ipairs(m.etl.list[11]) do
        local item=df.global.world.raws.itemdefs.weapons[e.item_subtype]
        if item and item.id=='ITEM_WEAPON_'..t[2] then
          m.scroll_position_equipment_available=i
          log('selected gear '..i..' '..item.id)
          break
        end
      end
    elseif op=='arenaskill' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.arena_unit
      assert(m.open)
      m.scroll_position_skill=tonumber(t[3])
      local f=report_file(t[2])
      for i,k in ipairs(m.skills) do
        if #t>=4 then m.skill_levels[i]=tonumber(t[4])<0 and (i%21) or tonumber(t[4]) end
        f:write(i,'\t',k,'\t',df.job_skill[k],'\t',m.skill_levels[i],'\n')
      end
      f:close()
    elseif op=='pilepos' or op=='piledump' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.custom_stockpile
      assert(m.open)
      if op=='pilepos' then
        if t[2]~='-' then m.scroll_position_main=tonumber(t[2]) end
        if t[3] and t[3]~='-' then m.scroll_position_sub=tonumber(t[3]) end
        if t[4] and t[4]~='-' then m.scroll_position_spec=tonumber(t[4]) end
      else
        local n=m.cur_spec_item_sz
        local main,sub=m.cur_main_mode,m.cur_sub_mode
        assert(n<=#m.spec_item)
        local f=report_file(t[2])
        local r=report_file(t[2]..'Kinds')
        local enum=df.stockpile_list or {}
        r:write(t[3],'\t',main,'\t',enum[main] or '?','\t',sub,'\t',enum[sub] or '?','\t',n,'\t',m.counted_cur_spec_item_sz,'\n')
        for i=0,n-1 do
          local a=m.spec_item[i]
          assert(a)
          f:write(t[3],'\t',i,'\t',a.name,'\t',a.simple_name,'\t',a.on and 1 or 0,'\n')
        end
        f:close()
        r:close()
      end
    elseif op=='artpage' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('world/ARTIFACTS',scr))
      local off=tonumber(t[2])
      assert(off>=0 and off<#scr.artifact)
      scr.scroll_position_artifacts=off
    elseif op=='worldsee' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('world',scr))
      local h=df.global.gps
      h.mouse_x=tonumber(t[2])
      h.mouse_y=tonumber(t[3])
      h.precise_mouse_x=h.mouse_x*h.tile_pixel_x+4
      h.precise_mouse_y=h.mouse_y*h.tile_pixel_y+4
      df.global.enabler.tracking_on=1
      gui.simulateInput(scr,t[4] or 'CUSTOM_B')
    elseif op=='worldtext' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('world',scr))
      local f=report_file(t[2])
      local function data(box)
        local a={}
        for i,s in ipairs(box.text) do a[#a+1]=s.value end
        return (table.concat(a,' '):gsub('[\t\r\n ]+',' '):gsub('^ ',''):gsub(' $',''))
      end
      local art=scr.last_hover_artifact
      local ent=scr.last_hover_ent
      f:write(t[3],'\t',scr.view_mode,'\t',art and art.id or -1,'\t',ent and ent.id or -1,'\t',scr.last_hover_rumor_x,'\t',data(scr.artifact_description),'\t',data(scr.rumor_text),'\t',data(scr.mission_text_box),'\n')
      f:close()
    elseif op=='wmapdata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('world',scr))
      local f=report_file(t[2])
      local function words(obj)
        if not obj or not obj.name then return '-' end
        local name=obj.name
        return dfhack.translation.translateName(name)..'|'..dfhack.translation.translateName(name,true)
      end
      local function safe(fn)
        local good,x=pcall(fn)
        return tostring(x)
      end
      for i,a in ipairs(scr.artifact) do
        local loc=i<#scr.artifact_arl and scr.artifact_arl[i]
        if loc and i>=scr.scroll_position_artifacts then
          local hf=loc.hfid>=0 and df.historical_figure.find(loc.hfid)
          local site=loc.stid>=0 and df.world_site.find(loc.stid)
          f:write(i,'\t',a.id,'\t',safe(function() return words(a) end),'\t',loc.hfid,'\t',loc.stid,'\t',hf and hf.race or -1,'\t',safe(function() return words(hf) end),'\t',safe(function() return words(site) end),'\n')
        end
      end
      f:close()
    elseif op=='stockpage' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.stocks
      assert(m.open)
      m.scroll_position_type=tonumber(t[2])
    elseif op=='stockdump' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface.stocks
      assert(m.open)
      local f=report_file(t[2])
      for i,n in ipairs(m.filtered_type_list) do
        f:write(i,'\t',n,'\t',df.item_type[n] or '?','\t',m.storeamount[n] or -1,'\t',m.badamount[n] or -1,'\n')
      end
      f:close()
      local inv=report_file(t[2]..'Items')
      for i,it in ipairs(m.master_i_list.l_item) do
        inv:write(i,'\t',it.id,'\t',df.item_type[it:getType()] or '?','\t',it:getStackSize(),'\t',dfhack.items.getDescription(it,0),'\t',dfhack.items.getDescription(it,0,true),'\t',dfhack.items.getReadableDescription(it),'\n')
      end
      inv:close()
    elseif op=='testplots' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      clearPlots={}
      local seen={}
      local summary={}
      local f=report_file(t[2])
      for y=170,570,23 do
        for x=205,1005,23 do
          local a=aim(x,y)
          if a then
            local key=a.x..'/'..a.y..'/'..a.z
            if not seen[key] then
              seen[key]=true
              local tile=dfhack.maps.getTileType(a)
              local category=df.tiletype[tile] or '-'
              summary[category]=(summary[category] or 0)+1
              if df.tiletype.attrs[tile].shape==df.tiletype_shape.FLOOR and
                  dfhack.buildings.checkFreeTiles({x=a.x-1,y=a.y-1,z=a.z},{x=3,y=3}) then
                local near=false
                for _,prev in ipairs(clearPlots) do
                  if math.abs(prev.x-a.x)<4 and math.abs(prev.y-a.y)<4 then near=true break end
                end
                if not near then
                  local spot={x=a.x,y=a.y,z=a.z,px=x,py=y}
                  table.insert(clearPlots,spot)
                  f:write(#clearPlots,'\t',x,'\t',y,'\t',a.x,'\t',a.y,'\t',a.z,'\t',category,'\n')
                end
              end
            end
          end
        end
      end
      for k,v in pairs(summary) do f:write(k,' ',v,'\n') end
      log('clear 3x3 areas '..#clearPlots)
      f:close()
    elseif op=='bagslot' or op=='bagaction' or op=='gather' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local mi=df.global.game.main_interface
      local inv=mi.adventure.inventory
      local ground=mi.adventure.option_list
      local scr=dfhack.gui.getCurViewscreen(true)
      local w,h=dfhack.screen.getWindowSize()
      local max=math.floor((h-32)/3)
      local click
      if op=='gather' then
        assert(ground.open and ground.context==0 and not ground.doing_pickup_amount)
        local choices=ground.option
        for i,v in ipairs(choices) do
          if df.adventure_environment_pick_up_ground_itemst:is_instance(v) and df.item_type[v.item:getType()]==t[2] then
            click={math.floor(w/2)-23,h-8-3*(math.min(#choices,max)-1-i)}
            break
          end
        end
      else
        assert(inv.open and not mi.view_sheets.open)
        local n=math.min(#inv.option_current,max)
        local names={drop='adventure_option_drop_itemst',doff='adventure_option_remove_itemst',
          put='adventure_environment_place_in_it_containerst',wear='adventure_option_wear_itemst'}
        for i,v in ipairs(inv.option_current) do
          if op=='bagslot' and inv.context==0 and v.item and df.item_type[v.item:getType()]==t[2] and
              (not t[3] or t[3]=='pick' or v.item:getMaterialIndex()==tonumber(t[3])) then
            local start=math.max(0,math.min(i,#inv.option_current-n))
            if inv.scroll_position~=start then
              inv.scroll_position=start
              delay=9
              idx=idx-1
              return
            end
            click={math.floor(w/2)-31,h-8-3*(n-1-i+start)}
            break
          elseif op=='bagaction' and inv.context==9 and names[t[2]] and df[names[t[2]]]:is_instance(v) then
            if t[2]~='put' or df.item_type[v.container:getType()]=='BACKPACK' then
              click={math.floor(w/2)-31,h-8-3*(n-1-i)}
              break
            end
          end
        end
      end
      assert(click,'fixture missing '..op..' '..t[2])
      df.global.gps.mouse_x=click[1]
      df.global.gps.mouse_y=click[2]
      df.global.enabler.tracking_on=1
      gui.simulateInput(scr,'_MOUSE_L')
    elseif op=='bagpage' or op=='bagpick' or op=='bagshow' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dungeonmode/Inventory',scr))
      local mi=df.global.game.main_interface
      local a=mi.adventure.inventory
      assert(a.open and not mi.view_sheets.open and (op=='bagshow' and a.context==9 or op~='bagshow' and a.context==0))
      local w,h=dfhack.screen.getWindowSize()
      local max=math.floor((h-32)/3)
      local n=math.min(#a.option_current,max)
      if op=='bagpage' then
        a.scroll_position=math.max(0,math.min(tonumber(t[2]),#a.option_current-max))
      else
        local pick=op=='bagshow' and 0 or tonumber(t[2])-a.scroll_position
        assert(pick>=0 and pick<n)
        if op=='bagshow' then assert(df.adventure_option_view_itemst:is_instance(a.option_current[0])) end
        local x,y=math.floor(w/2)-31,h-8-3*(n-1-pick)
        df.global.gps.mouse_x=x
        df.global.gps.mouse_y=y
        df.global.enabler.tracking_on=1
        gui.simulateInput(scr,'_MOUSE_L')
      end
    elseif op=='bagitems' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local a=df.global.game.main_interface.adventure.inventory
      assert(a.open)
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',a.context,'\t',a.scroll_position,'\t',#a.option_current,'\n')
      for i,opt in ipairs(a.option_current) do
        local ok,item=pcall(function() return opt.item end)
        local ty=tostring(opt):match('^<([^:> ]+)') or '?'
        if ok and item then
          f:write(t[3],'\tI\t',i,'\t',ty,'\t',opt.depth,'\t',df.item_type[item:getType()] or '-','\t',
            item:getSubtype(),'\t',item:getMaterial(),'\t',item:getMaterialIndex(),'\t',item.id,'\t',
            item.stack_size,'\t',dfhack.items.getDescription(item,0),'\t',
            dfhack.items.getDescription(item,0,true),'\n')
        else f:write(t[3],'\tU\t',i,'\t',ty,'\n') end
      end
      f:close()
    elseif op=='supplypos' or op=='supplycatalog' or op=='packpos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local fort=dfhack.gui.matchFocusString('setupdwarfgame/Items',scr)
      assert(fort or df.viewscreen_setupadventurest:is_instance(scr))
      local a=fort and scr or scr.csheet[scr.active_sheet_index]
      assert(fort or a.sub_mode==10)
      local tabs=fort and {} or scr.item_tab_order
      if fort then for i=0,#a.etl.list-1 do tabs[i+1]=i end end
      if op=='packpos' then
        a.scroll_position_item=math.max(0,tonumber(t[2]))
      elseif op=='supplypos' then
        local k=tonumber(t[2])
        assert(k>=0 and k<#a.etl.list and #a.etl.list[k]>0)
        a.current_category=k
        a.scroll_position_category_item=math.max(0,math.min(#a.etl.list[k]-1,tonumber(t[3])))
        if t[4] then a.scroll_position_category=math.max(0,tonumber(t[4])) end
        delay=3
      else
        local f=report_file(t[2])
        for i,k in ipairs(tabs) do
          if k>=0 and k<#a.etl.list then
            for j,item in ipairs(a.etl.list[k]) do
              local mt,mi=item.mattype,item.matindex
              local ty=df.item_type[item.item_type] or '-'
              local ok,mat=pcall(dfhack.matinfo.decode,mt,mi)
              local name,tok='',''
              local species,singular,plural,ad,defid='','','','',''
              if ok and mat then
                pcall(function() name=mat:toString() tok=mat:getToken() end)
                pcall(function() if mat.creature then species=mat.creature.name[0] end end)
              end
              if ty=='FISH' or ty=='EGG' then
                pcall(function() species=df.global.world.raws.creatures.all[mt].name[0] end)
              end
              if item.item_subtype>=0 then
                pcall(function()
                  local def=dfhack.items.getSubtypeDef(item.item_type,item.item_subtype)
                  defid=def.id
                  singular=def.name
                  plural=def.name_plural
                  ad=def.adjective
                end)
              end
              f:write(i,'\t',k,'\t',j,'\t',ty,'\t',item.item_subtype,'\t',mt,'\t',mi,
                      '\t',tostring(item.on),'\t',name,'\t',tok,'\t',species,'\t',
                      singular or '','\t',plural or '','\t',ad or '','\t',defid,'\n')
            end
          end
        end
        f:close()
      end
    elseif op=='travelpack' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local fort=dfhack.gui.matchFocusString('setupdwarfgame/Items',scr)
      assert(fort or df.viewscreen_setupadventurest:is_instance(scr))
      local a=fort and scr or scr.csheet[scr.active_sheet_index]
      local tabs=fort and {} or scr.item_tab_order
      if fort then for i=0,#a.s_item-1 do tabs[i+1]=i end end
      local f=report_file(t[2])
      f:write(t[3],'\tP\t',fort and a.points_remaining or a.sub_mode,'\t',a.current_category,'\t',a.scroll_position_item,
        '\t',a.scroll_position_category,'\t',a.scroll_position_category_item,'\t',a.item_filter,'\n')
      for i,k in ipairs(tabs) do
        if k>=0 and k<#a.s_item then
          for j,item in ipairs(a.s_item[k]) do
            f:write(t[3],'\tI\t',i,'\t',k,'\t',j,'\t',df.item_type[item:getType()] or '-','\t',
              item:getSubtype(),'\t',item:getMaterial(),'\t',item:getMaterialIndex(),'\t',item.id,'\t',
              a.item_expander_on[k] and 1 or 0,'\t',dfhack.items.getDescription(item,0),'\t',
              dfhack.items.getDescription(item,0,true),'\n')
          end
        end
      end
      f:close()
    elseif op=='routeobs' or op=='routeslide' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local v=df.global.game.main_interface.hauling_stop_conditions
      assert(v.open)
      local station
      for _,r in ipairs(df.global.plotinfo.hauling.routes) do
        if r.id==v.route_id then
          for _,a in ipairs(r.stops) do
            if a.id==v.stop_id then station=a break end
          end
        end
      end
      assert(station)
      if op=='routeslide' then
        local n=tonumber(t[2])
        assert(n>=0 and n<#station.conditions)
        v.scroll_position=n
      else
        local f=report_file(t[2])
        for i,k in ipairs(station.conditions) do
          f:write(t[3],'\t',v.route_id,'\t',v.stop_id,'\t',v.scroll_position,'\t',i,'\t',k.mode,'\t',k.direction,'\t',k.timeout,'\t',k.load_percent,'\t',k.flags.desired and 1 or 0,'\t',k.flags.at_most and 1 or 0,'\n')
        end
        f:close()
      end
    elseif op=='citizendump' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local f=report_file(t[2])
      for i,u in ipairs(df.global.world.units.active) do
        local function str(fn,...)
          local ok,s=pcall(fn,...)
          if type(s)=='userdata' then return '<user>' end
          return ok and tostring(s) or '?'
        end
        f:write(u.id,'\t',u.sex,'\t',df.profession[u.profession],'\t',u.custom_profession,'\t',str(dfhack.units.getProfessionName,u),'\t',str(dfhack.units.getProfessionName,u,true),'\t',str(dfhack.units.getReadableName,u),'\t',str(dfhack.translation.translateName,u.name),'\t',u.training_level,'\n')
      end
      f:close()
    elseif op=='locguild' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local a=df.global.game.main_interface.location_selector
      assert(a.open and a.choosing_craft_guild)
      local n=tonumber(t[3])
      assert(n>=0 and n<#a.valid_craft_guild_type)
      a.scroll_position_guild=n
      if t[2]~='-' then
        local f=report_file(t[2])
        for i,k in ipairs(a.valid_craft_guild_type) do
          f:write(i,'\t',k,'\t',df.profession[k] or '-', '\n')
        end
        f:close()
      end
    elseif op=='zonepos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local m=df.global.game.main_interface.info
      assert(m.open)
      local a=m.buildings
      local n=tonumber(t[2])
      assert(n>=0 and n<#a.list[0])
      a.scrolling_position[0]=n
    elseif op=='equipsample' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local r=df.global.world.raws
      local f=report_file(t[2])
      for i,key in ipairs{'armor','helms','pants','gloves','shoes','shields','weapons','ammo'} do
        for j,a in ipairs(r.itemdefs[key]) do
          local ok,ad=pcall(function() return a.adjective end)
          f:write('I\t',i-1,'\t',key,'\t',j,'\t',a.id,'\t',a.name,'\t',a.name_plural,'\t',ok and ad or '','\n')
        end
      end
      for i,a in ipairs(r.inorganics.all) do
        if a.material.flags.IS_METAL then
          f:write('M\t',i,'\t',a.id,'\t',a.material.state_name.Solid,'\t',a.material.state_adj.Solid,'\n')
        end
      end
      for i,a in ipairs(r.descriptors.colors) do
        f:write('C\t',i,'\t',a.id,'\t',a.name,'\n')
      end
      f:close()
    elseif op=='equippos' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local p=df.global.game.main_interface.squad_equipment
      assert(p.open and p.customizing_equipment)
      local n=tonumber(t[2])
      assert(n>=0 and n<math.max(#p.cs_setting_material_ent,#p.cs_setting_color_pattern_index,#p.cs_add_list_type))
      p.scroll_position_cssub=n
    elseif op=='equipcheck' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local p=df.global.game.main_interface.squad_equipment
      local r=df.global.world.raws
      assert(p.open and p.customizing_equipment)
      local f=report_file(t[2])
      for i,v in ipairs(p.cs_cat) do
        local m=p.cs_civ_mat[i]
        local j=p.cs_color_pattern_index[i]
        local a=(j>=0 and j<#r.descriptors.patterns) and r.descriptors.patterns[j]
        local info=(a and #a.colors>0) and r.descriptors.colors[a.colors[0]].name or ''
        f:write(t[3],'\t',i,'\t',v,'\t',p.cs_it_type[i],'\t',p.cs_it_subtype[i],'\t',p.cs_it_spec_item_id[i],'\t',p.cs_icp_flag[i],'\t',m,'\t',df.entity_material_category[m] or '','\t',p.cs_spec_mat[i],'\t',p.cs_spec_matg[i],'\t',j,'\t',info,'\n')
      end
      f:close()
    elseif op=='fixedplots' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      clearPlots={}
      local f=report_file(t[2])
      local w,h=dfhack.screen.getWindowSize()
      local maxx=math.ceil(w*df.global.gps.tile_pixel_x)
      local maxy=math.ceil(h*df.global.gps.tile_pixel_y)
      local wanted={{95,118},{83,122},{92,122},{80,126}}
      local candidates={}
      for i,pos in ipairs(wanted) do candidates[pos[1]*1000+pos[2]]=i end
      for y=70,maxy-20,14 do for x=100,maxx-80,14 do
        local a=aim(x,y)
        local i=a and candidates[a.x*1000+a.y]
        if i and not clearPlots[i] and a.z==180 then
          clearPlots[i]={x=a.x,y=a.y,z=a.z,px=x,py=y}
          f:write(i,'\t',x,'\t',y,'\t',a.x,'\t',a.y,'\t',a.z,'\n')
        end
      end end
      f:close()
    elseif op=='addrocks' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local who=assert(dfhack.units.getCitizens()[1])
      local material=assert(dfhack.matinfo.find('INORGANIC:GRANITE'))
      local n=tonumber(t[2])
      assert(n>=1 and n<=40)
      for i=1,n do
        local objs=dfhack.items.createItem(who,df.item_type.BOULDER,-1,material.type,material.index,false)
        assert(#objs==1)
      end
      log('test granite '..n)
    elseif op=='plotclick' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local a=assert(clearPlots[tonumber(t[2])])
      local b=aim(a.px+(tonumber(t[3]) or 0),a.py+(tonumber(t[4]) or 0))
      assert(b and math.abs(b.x-a.x)<=1 and math.abs(b.y-a.y)<=1 and b.z==a.z)
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode',scr))
      gui.simulateInput(scr,'_MOUSE_L')
    elseif op=='shopscroll' or op=='shopdump' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local mi=df.global.game.main_interface
      local m,v=mi.building,mi.view_sheets
      local focus=table.concat(dfhack.gui.getFocusStrings(dfhack.gui.getCurViewscreen(true)),'|')
      assert(v.open and focus:find('/ViewSheets/BUILDING/',1,true))
      if op=='shopscroll' then
        local n=tonumber(t[2])
        assert(#m.press_button>0 and n>=0 and n<#m.filtered_button)
        v.scroll_position_building_job=n
      else
        local f=report_file(t[2])
        f:write(t[3],'\tV\t',v.viewing_bldid,'\t',#m.press_button,'\t',#m.filtered_button,'\t',#m.button,'\t',v.scroll_position_building_job,'\t',v.building_job_filter_str,'\t',focus,'\n')
        local function prop(b,key)
          local ok,s=pcall(function() return b[key] end)
          return ok and tostring(s) or ''
        end
        if #m.press_button>0 then
          for _,k in ipairs{'filtered_button','press_button','button'} do
            for i,b in ipairs(m[k]) do
              f:write(t[3],'\t',k,'\t',i,'\t',tostring(b):match('^<([^:> ]+)') or '?','\t',prop(b,'filter_str'),'\t',prop(b,'jobtype'),'\t',prop(b,'mstring'),'\t',prop(b,'objection'),'\t',prop(b,'info'),'\t',prop(b,'material'),'\n')
            end
          end
        end
        f:close()
      end
    elseif op=='quickshop' or op=='quickfurnace' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local a=assert(clearPlots[tonumber(t[2])])
      local subtype=assert((op=='quickshop' and df.workshop_type or df.furnace_type)[t[3]])
      local ty=op=='quickshop' and df.building_type.Workshop or df.building_type.Furnace
      local helpers=require('dfhack.buildings')
      local shop,fail=helpers.constructBuilding{type=ty,subtype=subtype,
          pos={x=a.x-1,y=a.y-1,z=a.z}}
      log('test shop '..t[3]..' '..(shop and tostring(shop.id) or tostring(fail)))
    elseif op=='checkshops' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local f=report_file(t[2])
      f:write(t[3],' time ',df.global.cur_year_tick,'\n')
      for i,b in ipairs(df.global.world.buildings.all) do
        local name=b:getType()==df.building_type.Workshop and df.workshop_type[b:getSubtype()] or df.building_type[b:getType()]
        f:write(i,' ',b.id,' ',name,' ',b.centerx,' ',b.centery,' ',b.z,' ',b:getBuildStage(),'/',b:getMaxBuildStage(),' ',#b.jobs,'\n')
      end
      f:close()
    elseif op=='mappoint' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      local focus=table.concat(dfhack.gui.getFocusStrings(scr),'|')
      assert(focus:find('dwarfmode/DWARF_ARENA',1,true) or focus:find('dwarfmode/Stockpile/Paint',1,true)
        or focus:find('dwarfmode/Zone/Paint',1,true) or focus:find('dwarfmode/Burrow/Paint',1,true) or focus=='dwarfmode/Hauling'
        or focus:find('dwarfmode/Building',1,true))
      local f=report_file(t[2])
      local h=df.global.gps
      h.precise_mouse_x=tonumber(t[3])
      h.precise_mouse_y=tonumber(t[4])
      h.mouse_x=math.floor(h.precise_mouse_x/h.tile_pixel_x)
      h.mouse_y=math.floor(h.precise_mouse_y/h.tile_pixel_y)
      df.global.enabler.tracking_on=1
      local a=dfhack.gui.getMousePos()
      local before=#df.global.world.units.all
      if t[5]=='place' then gui.simulateInput(scr,'_MOUSE_L') end
      f:write(h.mouse_x,' ',h.mouse_y,' at ',t[3],' ',t[4],' pos ',a and a.x or -1,' ',a and a.y or -1,' ',a and a.z or -1,' before ',before,' after ',#df.global.world.units.all,'\n')
      f:close()
    elseif op=='geom' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      local h=df.global.gps
      h.mouse_x=tonumber(t[3])
      h.mouse_y=tonumber(t[4])
      df.global.enabler.tracking_on=1
      for k,fn in pairs({mouse=dfhack.gui.getMousePos,view=dfhack.gui.getViewportPos,map=dfhack.maps.getTileSize,cursor=dfhack.gui.getCursorPos}) do
        local ok,a,b,c=pcall(fn)
        if type(a)=='userdata' or type(a)=='table' then a,b,c=a.x,a.y,a.z end
        f:write(k,'\t',tostring(ok),'\t',tostring(a),' ',tostring(b),' ',tostring(c),'\n')
      end
      f:close()
    elseif op=='edge' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local w,h=dfhack.screen.getWindowSize()
      local f=report_file(t[2])
      for y=tonumber(t[3]),tonumber(t[4]) do
        f:write(y)
        for x=tonumber(t[5]),tonumber(t[6]) do
          local p=dfhack.screen.readTile(x,y,false)
          f:write('\t',p and tostring(p.tile or p.ch or '?') or '0')
        end
        f:write('\n')
      end
      f:close()
    elseif op=='hdata' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local m=df.global.game.main_interface
      local f=report_file(t[2])
      local a=m.announcement_alert
      local g=df.global.gps
      f:write('position ',g.mouse_x,' ',g.mouse_y,' hover ',m.current_hover,' alert ',tostring(m.hover_announcement_alert),' width ',m.hover_announcement_alert_width,' open ',tostring(a.open),' alert_width ',a.alert_width,'\n')
      for _,box in ipairs({m.hover_announcement_alert_text,m.hover_announcement_alert_button_text,a.alert_text,a.uac_text}) do
        f:write('box\n')
        for k,r in ipairs(box.text) do f:write(k,'\t',r.value,'\n') end
      end
      f:close()
    elseif op=='glyphs' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      for y=tonumber(t[3]),tonumber(t[4]) do
        f:write(y)
        for x=tonumber(t[5]),tonumber(t[6]) do
          local p=dfhack.screen.readTile(x,y,false)
          f:write('\t',p and tostring(p.ch) or '-')
        end
        f:write('\n')
      end
      f:close()
    elseif op=='pens' then
      assert(t[2]:match('^[%w_]+$'))
      local w,h=dfhack.screen.getWindowSize()
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      for y=tonumber(t[3]),tonumber(t[4]) do
        local last=''
        f:write(y,' ')
        for x=0,w-1 do
          local p=dfhack.screen.readTile(x,y,false)
          if p and p.ch and p.ch>=32 and p.ch<256 then
            local now=tostring(p.fg)..'/'..tostring(p.bg)..'/'..tostring(p.bold)
            if now~=last then
              f:write('{',x,':',now,'}')
              last=now
            end
            f:write(string.char(p.ch))
          else last='' end
        end
        f:write('\n')
      end
      f:close()
    elseif op=='scrollhelp' then
      local o=df.global.game.main_interface.options
      local n=tonumber(t[2])
      assert(o.open and o.doing_help and n>=0 and n<#o.popup_context)
      o.scroll_position_popup=n
    elseif op=='tutwords' or op=='optswords' then
      assert(t[2]:match('^[%w_]+$'))
      local h=df.global.game.main_interface.help
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      f:write(h.header,'\n')
      local boxes=h.text
      if op=='optswords' then boxes={df.global.game.main_interface.options.doing_help_box} end
      for i,box in ipairs(boxes) do
        if #box.word>0 then
          f:write('box\t',i,'\t',box.current_width,'\n')
          for j,w in ipairs(box.word) do
            f:write(j,'\t',w.px,'\t',w.py,'\t',w.str,'\n')
          end
        end
      end
      f:close()
    elseif op=='tutflags' then
      local h=df.global.game.main_interface.help
      local view=h.context_flag[t[2]]
      assert(h.open and view)
      for k=3,#t do view[t[k]]=true end
    elseif op=='closehelp' then
      df.global.game.main_interface.help.open=false
    elseif op=='reload' then
      dfhack.run_script('ru-local','reload')
    elseif op=='ifkey' then
      local scr=dfhack.gui.getCurViewscreen(true)
      if dfhack.gui.matchFocusString(t[2],scr) then gui.simulateInput(scr,t[3]) end
    elseif op=='setfilter' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local mi=df.global.game.main_interface
      local letters={}
      for i=3,#t do letters[#letters+1]=string.char(tonumber(t[i])) end
      local val=table.concat(letters)..'X'
      if t[2]=='order' then
        assert(mi.create_work_order.open and mi.create_work_order.entering_job_filter)
        mi.create_work_order.job_filter=val
      elseif t[2]=='legend' then
        local scr=dfhack.gui.getCurViewscreen(true)
        assert(dfhack.gui.matchFocusString('legends',scr))
        local page=scr.page[scr.active_page_index]
        assert(page.entering_filter and page.index==-1)
        page.filter_str=val
      elseif t[2]=='name' then
        assert(mi.name_creator.open and mi.name_creator.entering_cull_str)
        mi.name_creator.cull_str=val
      elseif t[2]=='fortpack' then
        local z=dfhack.gui.getCurViewscreen(true)
        assert(dfhack.gui.matchFocusString('setupdwarfgame/Items',z) and z.entering_item_filter)
        z.item_filter=val
      elseif t[2]=='pack' then
          local scr=dfhack.gui.getCurViewscreen(true)
          assert(df.viewscreen_setupadventurest:is_instance(scr))
          local a=scr.csheet[scr.active_sheet_index]
          assert(a.sub_mode==10 and a.entering_item_filter)
          a.item_filter=val
      elseif t[2]=='perform' then
        assert(mi.adventure.perform.open and mi.adventure.perform.entering_filter)
        mi.adventure.perform.filter_str=val
        elseif t[2]=='barter0' or t[2]=='barter1' then
          local side=tonumber(t[2]:sub(-1))
          assert(mi.adventure.barter.open and mi.adventure.barter.entering_item_filter[side])
          mi.adventure.barter.item_filter[side]=table.concat(letters)
          mi.adventure.barter.buildlists=1
          return
        elseif t[2]=='dialog' then
          assert(mi.adventure.conversation.open and mi.adventure.conversation.entering_conv_string_filter)
          mi.adventure.conversation.conv_string_filter=val
        elseif t[2]=='identity' then
          assert(mi.adventure.assume_identity.open and mi.adventure.assume_identity.entering_filter)
          mi.adventure.assume_identity.filter_str=val
        elseif t[2]=='shop' then
          assert(mi.view_sheets.open and mi.view_sheets.entering_building_job_filter)
          mi.view_sheets.building_job_filter_str=val
        elseif t[2]=='pile' then
          assert(mi.custom_stockpile.open and mi.custom_stockpile.entering_spec_filter)
          mi.custom_stockpile.spec_filter=val
        elseif t[2]=='stock' then
          assert(mi.stocks.open and mi.stocks.entering_item_filter)
          mi.stocks.item_filter=val
      else error('bad filter') end
      gui.simulateInput(dfhack.gui.getCurViewscreen(true),assert(dfhack.screen.charToKey(0)))
    elseif op=='typebytes' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      for i=2,#t do
        local n=assert(tonumber(t[i]))
        local k=assert(dfhack.screen.charToKey(n))
        gui.simulateInput(scr,k)
      end
    elseif op=='key' then
      gui.simulateInput(dfhack.gui.getCurViewscreen(true),t[2])
    elseif op=='hover' or op=='click' or op=='right' then
      local x,y=tonumber(t[2]),tonumber(t[3])
      df.global.gps.mouse_x=x
      df.global.gps.mouse_y=y
      df.global.enabler.tracking_on=1
      if op~='hover' then
        gui.simulateInput(dfhack.gui.getCurViewscreen(true),op=='click' and '_MOUSE_L' or '_MOUSE_R')
        if op=='click' and (seq[idx+1] or ''):match('^legend lex%d+p%d+ %d+ %d+') then delay=4 end
      end
    elseif op=='quit' then
      log('test finished')
      dfhack.run_command('die')
    else
      error('Unknown action')
    end
  end)
  if not ok then log('ERROR '..tostring(err)) end
  if op~='quit' then dfhack.timeout(delay,'frames',run) end
end
log('test harness ready')
dfhack.timeout(30,'frames',run)
