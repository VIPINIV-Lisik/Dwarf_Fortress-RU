-- Automated tests for a private SDL dummy instance of DF.
-- All input is local to the test viewscreen via DFHack's Lua API.
local gui=require('gui')
local function log(s)
  local f=assert(io.open('qa/status.txt','ab'))
  f:write(tostring(s),'\n')
  f:close()
end
local record_tiles=false
local function snap(out)
  local w,h=dfhack.screen.getWindowSize()
  local s=dfhack.gui.getCurViewscreen(true)
  local focus=table.concat(dfhack.gui.getFocusStrings(s),'|')
  local f=assert(io.open('qa/'..out..'.txt','wb'))
  f:write(('%d x %d  %s\n'):format(w,h,focus))
  -- The caption, its background and the painted glyph must come from
  -- the same frame. A separate command could already see the next state.
  local edge,paint
  if record_tiles then
    edge=assert(io.open('qa/'..out..'Edge.txt','wb'))
    paint=assert(io.open('qa/'..out..'Paint.txt','wb'))
  end
  for j=0,h-1 do
    local a={}
    if record_tiles then edge:write(j) paint:write(j) end
    for i=0,w-1 do
      local pen=dfhack.screen.readTile(i,j,false)
      local ch=pen and pen.ch or 0
      if record_tiles then
        local cell=pen or {}
        edge:write('\t',cell.tile or ch)
        paint:write('\t',ch,',',cell.fg or 0,',',cell.bg or 0,',',
          cell.top_of_text and 1 or 0,',',cell.bottom_of_text and 1 or 0)
      end
      if ch<32 or ch>=256 then ch=32 end
      a[#a+1]=string.char(ch)
    end
    if record_tiles then edge:write('\n') paint:write('\n') end
    f:write(table.concat(a):gsub(' +$',''),'\n')
  end
  if record_tiles then edge:close() paint:close() end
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
local oldCaptions
local originalCard
local previousCarrier
local lastPerformancePage
local function performancePage()
  -- The scroll position can advance one redraw before any event label
  -- changes. Compare the rendered rows, without using translated strings
  -- as a condition to take a screenshot.
  local grid={}
  for y=19,52,3 do
    for x=42,119 do
      local tile=dfhack.screen.readTile(x,y,false)
      local c=tile and tile.ch or 0
      grid[#grid+1]=string.char(c>=32 and c<256 and c or 32)
    end
  end
  return table.concat(grid)
end
local function carrierRow()
  local w=dfhack.screen.getWindowSize()
  local row={}
  for x=w-91,w-51 do
    local v=dfhack.screen.readTile(x,20,false)
    row[#row+1]=v and v.ch or 0
  end
  return table.concat(row,',')
end
local qaCoinView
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
local probe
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
    if op=='tilecapture' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and (t[2]=='on' or t[2]=='off'))
      record_tiles=t[2]=='on'
    elseif op=='snap' then
      assert(t[2]:match('^[%w_]+$'))
      if t[2]:match('^L%d+at%d+i%d+$') or t[2]:match('^before%d+$') or t[2]:match('^after%d+$')
          or t[2]:match('^opened%d+p%d+$') then
        -- The active tab changes immediately, but the grid can still
        -- contain the long biography or site history from the last frame.
        local scr=dfhack.gui.getCurViewscreen(true)
        local heading=table.concat(dfhack.gui.getFocusStrings(scr),'|'):match('^legends/([^|]+)$')
        if heading then
          local row={}
          for x=0,df.global.gps.dimx-1 do
            local tile=dfhack.screen.readTile(x,7,false)
            local c=tile and tile.ch or 0
            row[#row+1]=string.char(c>=32 and c<256 and c or 32)
          end
          if not table.concat(row):find(heading,1,true) and retries<12 then
            idx=idx-1;delay=4;retries=retries+1;return
          end
          if retries>0 then log('Legends redraw '..t[2]..' after '..retries..' retries') end
          retries=0
        end
      end
      snap(t[2])
    elseif op=='frameprobe' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local n=tonumber(t[2])
      assert(n and n>=30 and n<=600 and n%1==0)
      local focus=table.concat(dfhack.gui.getFocusStrings(dfhack.gui.getCurViewscreen(true)),'|')
      -- DFHack schedules timeouts on logic frames. Measure the separate
      -- graphics queue over the same interval, excluding loading frames.
      local e=df.global.enabler
      local now=dfhack.getTickCount()
      if not probe then
        probe={start=now,last=e.gframe_last,focus=focus}
        idx=idx-1
        delay=n
        return
      end
      local elapsed=now-probe.start
      assert(probe.focus==focus and elapsed>0,'frameprobe changed screen or timer')
      local span=e.gframe_last-probe.last
      local timings=e.gframe_timings
      local total,drawn=0,0
      for i=#timings-1,0,-1 do
        if total>=span then break end
        total=total+timings[i]
        drawn=drawn+1
      end
      assert(span>0 and total==span,'frameprobe interval outside graphics history')
      log(('frameprobe %d steps %d ms %d draws %d ms %.2f gfps %s'):format(
          n,elapsed,drawn,total,1000*drawn/total,focus))
      probe=nil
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
    elseif op=='dismisswelcome' then
      -- The welcome button is painted before the initial game data have
      -- finished loading. Only click while its full label is still visible.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('new_region/Basic',scr))
      local g=df.global.gps
      local x=math.floor(g.dimx/2)-4
      local visible=true
      assert(#t==7)
      for i=2,#t do
        local cell=dfhack.screen.readTile(x+i-2,22,false)
        if not cell or cell.ch~=tonumber(t[i]) then visible=false break end
      end
      if visible then
        retries=retries+1
        assert(retries<=80,'welcome button did not close')
        aim((x+3)*g.tile_pixel_x+4,22*g.tile_pixel_y+4)
        df.global.enabler.mouse_focus=true
        if retries%2==0 then gui.simulateInput(scr,'_MOUSE_L') end
        idx=idx-1
        delay=24
      else
        log('welcome cleared after '..math.floor(retries/2)..' clicks')
        retries=0
      end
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
    elseif op=='recordfacts' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and (t[2]=='aliases' or t[2]=='inlays'))
      assert(loadfile('qa/legend_probe.lua'))()(report_file,t[2])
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
      local buildings,reported
      for i,w in ipairs(box.word) do
        local k=w.link_index
        local ref=k>=0 and box.link[k] or nil
        local typ=ref and ref.type or -1
        local idx=ref and ref.id or -1
        if typ==7 and reported~=k then
          buildings=buildings or report_file('structureLinks')
          buildings:write(t[2],'\t',k,'\t',idx,'\t',ref.subid,'\n')
          reported=k
        end
        f:write(w.px,'\t',w.py,'\t',w.flags.NEW_LINE and 1 or 0,'\t',w.flags.BLANK_LINE and 1 or 0,'\t',w.flags.INDENT and 1 or 0,'\t',k,'\t',tostring(typ),'\t',idx,'\t',w.str,'\n')
      end
      f:close()
      if buildings then buildings:close() end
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
    elseif op=='perftopics' then
      -- A new adventurer in the same world may know a different set of
      -- people and places. Follow the actual IDs, including the last page.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%a+$'))
      local a=df.global.game.main_interface.adventure.perform
      local w,h=dfhack.screen.getWindowSize()
      local kind=tonumber(t[3])
      local row=({[9]=19,[8]=22,[10]=25,[11]=28})[kind]
      assert(row and w==160 and h==66 and a.open and #a.choice>0)
      local nextstep=idx
      local function add(s)
        nextstep=nextstep+1
        table.insert(seq,nextstep,s)
      end
      for i,item in ipairs(a.choice) do
        assert(item.type==kind)
        if i>0 then
          for _,command in ipairs({'ifkey dungeonmode/Default A_PERFORM','wait 9','closehelp','wait 10',
                                  'click 41 19','wait 10','click 42 '..row,'wait 10'}) do
            add(command)
          end
        end
        local name=t[2]..i
        add('pickperf '..kind..' '..item.id)
        add('wait 16')
        add('perf performList '..name)
        add('perfpages '..name)
        add('key LEAVESCREEN')
        add('wait 9')
      end
    elseif op=='perfprobe' then
      -- A display-only control on a disposable copy. The actor may not
      -- know the archived story. Supply its original wording to one menu
      -- row, leaving all world data and all action IDs alone. Never play it.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      assert(dfhack.gui.matchFocusString('dungeonmode/Perform',dfhack.gui.getCurViewscreen(true)))
      local a=df.global.game.main_interface.adventure.perform
      local pos,key=tonumber(t[2]),tonumber(t[3])
      assert(a.open and pos>=0 and pos<12 and #a.choice>=12 and a.scroll_position_choice==0)
      assert(key and #t[4]<=1024 and #t[4]%2==0 and t[4]:match('^%x+$'))
      local source=t[4]:gsub('%x%x',function(hex) return string.char(tonumber(hex,16)) end)
      assert(source:find('^The ') and not source:find('[%c]'))
      local row=a.choice[pos]
      assert(row.type==12)
      local f=report_file('controlSources')
      f:write(pos,'\t',key,'\t',row.id,'\t',source,'\n')
      f:close()
      row.list_name=source
      row.print_name=source:sub(1,78)
      row.simple_filter_name=source:lower()
    elseif op=='perfpages' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%w+$'))
      local a=df.global.game.main_interface.adventure.perform
      assert(a.open and select(2,dfhack.screen.getWindowSize())==66)
      local n=#a.choice
      for i=math.max(0,(n-1)//12),0,-1 do
        local name=t[2]..'p'..i
        local first=math.min(i*12,math.max(0,n-12))
        table.insert(seq,idx+1,'snap '..name)
        table.insert(seq,idx+1,'perfvisible '..name..' '..first)
        if n>12 then
          table.insert(seq,idx+1,'wait 12')
          table.insert(seq,idx+1,'scrollperf '..first)
        end
      end
    elseif op=='perfvisible' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%w+$'))
      local a=df.global.game.main_interface.adventure.perform
      local first=math.min(a.scroll_position_choice,math.max(0,#a.choice-12))
      assert(a.open and first==tonumber(t[3]))
      local grid=performancePage()
      if first>0 and grid==lastPerformancePage and retries<12 then
        retries=retries+1
        if retries==7 then
          -- If waiting alone did not repaint the previous grid, visit the
          -- preceding row, then return to the exact requested position.
          -- Never change the event list or the text being checked.
          a.scroll_position_choice=first-1
          table.insert(seq,idx+1,seq[idx])
          table.insert(seq,idx+1,'wait 16')
          table.insert(seq,idx+1,'scrollperf '..first)
          delay=10
        else
          idx=idx-1;delay=6
        end
        return
      end
      if first>0 and grid==lastPerformancePage then log('Unchanged performance grid '..t[2]) end
      if retries>0 then log('Performance redraw '..t[2]..' after '..retries..' retries') end
      retries=0
      lastPerformancePage=grid
      local f=report_file('eventPages')
      for i=first,math.min(first+11,#a.choice-1) do
        local b=a.choice[i]
        assert(b.type==12)
        f:write(t[2],'\t',i-first,'\t',b.type,'\t',b.id,'\t',b.list_name,'\t',b.print_name,'\t',b.simple_filter_name,'\n')
        -- snap() replaces control bytes with spaces. In DF the same two
        -- bytes also stand for the male and female glyphs. Record the
        -- actual cells separately so a missing glyph stays detectable.
        if b.print_name:find('[\11\12]') then
          local x=dfhack.screen.getWindowSize()//2-45
          local y=19+(i-first)*3
          local raw=report_file('eventGlyphs')
          raw:write(t[2],'\t',i-first,'\t',b.id,'\t',x,'\t',y,'\t')
          for j=x,x+79 do
            local tile=dfhack.screen.readTile(j,y,false)
            raw:write(('%02x'):format(tile and tile.ch or 0))
          end
          raw:write('\n')
          raw:close()
        end
      end
      f:close()
    elseif op=='pickperf' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local a=df.global.game.main_interface.adventure.perform
      local kind,key=tonumber(t[2]),tonumber(t[3])
      local w,h=dfhack.screen.getWindowSize()
      assert(kind and key and a.open and (h==66 or h==67 or h==68))
      local found
      for i,entry in ipairs(a.choice) do
        if entry.type==kind and entry.id==key then
          assert(not found,'duplicate topic')
          found=i
        end
      end
      if not found then
        log('ERROR test performer does not know choice '..kind..'/'..key)
        dfhack.run_command('die')
        return
      end
      local capacity=h==66 and 12 or 13
      local first=math.min(a.scroll_position_choice,math.max(0,#a.choice-capacity))
      if found<first or found>=first+capacity then
        assert(t[4]~='retry')
        a.scroll_position_choice=math.min(found,math.max(0,#a.choice-capacity))
        table.insert(seq,idx+1,'pickperf '..kind..' '..key..' retry')
        table.insert(seq,idx+1,'wait 16')
      else
        local y=19+(found-first)*3
        table.insert(seq,idx+1,'click '..(w//2-39)..' '..y)
        log('selected performance topic '..kind..'/'..key..' at '..found)
      end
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
    elseif op=='qahfnames' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local f=report_file(t[2])
      for i=3,#t do
        local obj=assert(df.historical_figure.find(tonumber(t[i])))
        local n=obj.name
        f:write(obj.id,'\t',obj.sex,'\t',dfhack.translation.translateName(n,true))
        for j=0,6 do f:write('\t',n.words[j],'\t',n.parts_of_speech[j]) end
        f:write('\n')
      end
      f:close()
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
    elseif op=='hotkeys' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local f=report_file(t[2])
      for i=1,16 do
        local code=df.interface_key['OPTION'..i]
        f:write(i,'\t',code,'\t',dfhack.screen.getKeyDisplay(code),'\n')
      end
      f:close()
    elseif op=='throwpick' or op=='throwcursor' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local a=df.global.game.main_interface.adventure
      local scr=dfhack.gui.getCurViewscreen(true)
      if op=='throwpick' then
        local inv=a.inventory
        assert(inv.open and inv.context==10 and inv.scroll_position==0)
        local key
        for i,v in ipairs(inv.option_current) do
          local ok,it=pcall(function() return v.item end)
          if ok and it and df.item_type[it:getType()]==t[2] then
            key=key or i+1
            if it.stack_size==1 then key=i+1 break end
          end
        end
        gui.simulateInput(scr,'OPTION'..assert(key))
      else
        local p=a.aim_projectile
        local u=assert(df.unit.find(tonumber(t[2])))
        local dx,dy=u.pos.x-p.cursor.x,u.pos.y-p.cursor.y
        assert(p.open and u.pos.z==p.cursor.z and math.max(math.abs(dx),math.abs(dy))==1)
        local direction=(dy<0 and 'UP' or dy>0 and 'DOWN' or '')..(dx<0 and 'LEFT' or dx>0 and 'RIGHT' or '')
        gui.simulateInput(scr,'KEYBOARD_CURSOR_'..direction)
      end
    elseif op=='qafocusunit' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local look=df.global.game.main_interface.adventure.look
      assert(look.open)
      local u=assert(df.unit.find(tonumber(t[2])))
      local me=assert(dfhack.world.getAdventurer())
      assert(u.pos.z==me.pos.z and math.abs(u.pos.x-me.pos.x)<=1 and math.abs(u.pos.y-me.pos.y)<=1)
      look.cursor.x,look.cursor.y,look.cursor.z=u.pos.x,u.pos.y,u.pos.z
    elseif op=='qaviewed' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_unid>0)
      local u=assert(df.unit.find(p.viewing_unid[#p.viewing_unid-1]))
      local f=report_file(t[2])
      f:write('unit\t',u.id,'\t',u.sex,'\t',u.race,'\t',u.caste,'\t',#u.inventory,'\n')
      local function dump(tag,obj)
        for k,r in pairs(obj) do
          f:write(tag,'\t',k,'\t',tostring(r):gsub(': 0x%x+>','>'),'\n')
        end
      end
      dump('body',u.body)
      for i,z in ipairs(u.inventory) do
        local it=z.item
        f:write('inventory\t',i,'\t',df.item_type[it:getType()],'\t',dfhack.items.getDescription(it,0),'\t',dfhack.items.getDescription(it,0,true),'\n')
        for _,k in ipairs(dfhack.items.getContainedItems(it)) do
          f:write('held\t',i,'\t',df.item_type[k:getType()],'\t',dfhack.items.getDescription(k,0),'\t',dfhack.items.getDescription(k,0,true),'\n')
        end
      end
      for i,sp in ipairs(u.body.spatters) do
        if i>=10 then break end
        dump('spatter'..i,sp)
        dump('base'..i,sp.base)
        local b=sp.base
        local ok,info=pcall(function() return dfhack.matinfo.decode(b.mat_type,b.mat_index) end)
        if ok and info then
          f:write('material\t',i,'\t',info.material.id,'\t',info.mode,'\t',tostring(info.figure and info.figure.id),'\t',info:toString(),'\n')
          local part=u.body.body_plan.body_parts[sp.body_part_id]
          if info.figure then
            f:write('part\t',i,'\t',part.name_singular[0].value,'\t',info.figure.name.first_name,'\t',
              dfhack.translation.translateName(info.figure.name,true),'\t',dfhack.translation.translateName(info.figure.name),'\n')
          end
        end
      end
      f:close()
    elseif op=='qaadjacent' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local a=df.global.game.main_interface.adventure.option_list
      assert(a.open and a.context==7)
      local f=report_file(t[2])
      for i,opt in ipairs(a.option) do
        for key,value in pairs(opt) do
          f:write(i,'\t',key,'\t',tostring(value):gsub(': 0x%x+>','>'),'\n')
        end
      end
      f:close()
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
    elseif op=='travelobs' then
      -- Read the adventure map without moving units or changing the weather.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      assert(t[2]:match('^%w+$') and t[3]:match('^%w+$'))
      local hero=assert(dfhack.world.getAdventurer())
      local p=hero.pos
      local block=assert(dfhack.maps.getTileBlock(p))
      local x,y=p.x%16,p.y%16
      local d=block.designation[x][y]
      local weather=df.global.current_weather
      local f=report_file(t[2])
      f:write(t[3],'\thero\t',hero.id,'\t',p.x,'\t',p.y,'\t',p.z,
          '\t',df.tiletype[block.tiletype[x][y]],'\t',tostring(d.outside),'\t',tostring(d.subterranean),
          '\t',d.flow_size,'\t',d.flow_size==0 and 'dry' or d.liquid_type and 'magma' or 'water',
          '\t',block.temperature_1[x][y],'\t',df.weather_type[weather[2][2]] or weather[2][2],'\t')
      for i=0,4 do for j=0,4 do f:write(weather[i][j]) end end
      f:write('\n')
      if t[4]=='survey' then
        -- A single local level, sampled without revealing hidden terrain,
        -- moving the adventurer, or altering any map flags.
        local width,height=dfhack.maps.getTileSize()
        local left,right=math.max(0,p.x-64),math.min(width-1,p.x+64)
        local top,bottom=math.max(0,p.y-64),math.min(height-1,p.y+64)
        local function terrain(b,ax,ay)
          if not b then return '?' end
          local tx,ty=ax%16,ay%16
          local flags=b.designation[tx][ty]
          if flags.hidden then return '?' end
          local occ=b.occupancy[tx][ty]
          if math.abs(ax-p.x)<=8 and math.abs(ay-p.y)<=8 then
            f:write(t[3],'\tnear\t',ax,'\t',ay,'\t',p.z,'\t',df.tiletype[b.tiletype[tx][ty]],
                '\t',tostring(occ.building),'\t',b.walkable[tx][ty],'\t',tostring(flags.outside),'\n')
          end
          if flags.flow_size>0 then
            if flags.liquid_type then return '#' end
            if flags.flow_size>3 then return '~' end
          end
          if b.walkable[tx][ty]==0 then return '#' end
          if (ax~=p.x or ay~=p.y) and (occ.unit or occ.unit_grounded) then return 'u' end
          if flags.flow_size>0 then return tostring(flags.flow_size) end
          return flags.outside and 'o' or 'i'
        end
        for ay=top,bottom do
          local line,b={}
          for ax=left,right do
            if ax==left or ax%16==0 then b=dfhack.maps.getTileBlock(ax,ay,p.z) end
            line[#line+1]=terrain(b,ax,ay)
          end
          f:write(t[3],'\tmap\t',left,'\t',ay,'\t',p.z,'\t',table.concat(line),'\n')
        end
      end
      -- Each spoor belongs to its map block. Keep the block origin so local
      -- offsets can be compared with the bearing from the hero's actual tile.
      for bx=p.x-x-16,p.x-x+16,16 do
        for by=p.y-y-16,p.y-y+16,16 do
          local b=bx>=0 and by>=0 and dfhack.maps.getTileBlock(bx,by,p.z)
          if b then
            for i,event in ipairs(b.block_events) do
              if getmetatable(event)=='block_square_event_spoorst' then
                f:write(t[3],'\tspoor\t',bx,'\t',by,'\t',p.z,'\t',i)
                for k,v in pairs(event.info) do
                  f:write('\t',k,'=',(tostring(v):gsub(': 0x%x+>','>')))
                end
                f:write('\n')
                -- Skip uninitialized values in cells without a present track.
                -- A map block event can cover several individual tracks.
                local info=event.info
                for sx=0,15 do
                  for sy=0,15 do
                    local mark=info.flags[sx][sy]
                    if not b.designation[sx][sy].hidden and mark.present then
                      local flags={'bits='..tostring(mark.whole)}
                      for k,v in pairs(mark) do
                        if v==true then flags[#flags+1]=tostring(k)
                        elseif type(v)=='number' and k~='whole' then flags[#flags+1]=tostring(k)..'='..v end
                      end
                      table.sort(flags)
                      f:write(t[3],'\tmark\t',bx+sx,'\t',by+sy,'\t',p.z,'\t',i,
                          '\t',info.type[sx][sy],'\t',info.id1[sx][sy],
                          '\t',info.race[sx][sy],'\t',info.caste[sx][sy],
                          '\t',info.age[sx][sy],'\t',table.concat(flags,','),'\n')
                    end
                  end
                end
              end
            end
          end
        end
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
    elseif op=='journalopen' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      gui.simulateInput(dfhack.gui.getCurViewscreen(true),'A_ANNOUNCEMENTS')
      delay=1
    elseif op=='adreports' or op=='journalframe' then
      assert(t[2]:match('^[%w_]+$'))
      if op=='journalframe' then
        assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[3]:match('^%a+%d+$'))
        snap(t[3])
        delay=1
      end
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
    elseif op=='cardframe' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dungeonmode/ViewSheets/ITEM',scr) or
             (df.global.pause_state and dfhack.gui.matchFocusString('dwarfmode/ViewSheets/ITEM',scr)))
      if opened.gem_test and t[3]~='steady' and df.global.game.main_interface.view_sheets.description_width~=54 then
        opened.gem_wait=(opened.gem_wait or 0)+1
        assert(opened.gem_wait<=24,'gem item sheet was not ready')
        idx=idx-1
        delay=4
        return
      end
      opened.gem_wait=nil
      assert(t[2]:match('^card%d+$'))
      snap(t[2])
      local p=df.global.game.main_interface.view_sheets
      local f=report_file('cardmemory')
      local lines={}
      for i,s in ipairs(p.description.text) do lines[#lines+1]=s.value end
      f:write(t[2],'\t',p.viewing_itid[0],'\t',p.description_width,'\t',p.raw_description,'\t',table.concat(lines,'|'),'\n')
      f:close()
      delay=1
    elseif op=='coinview' then
      -- Read the live backpack, its contents and both issues without substituting text.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%a+$'))
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dungeonmode/ViewSheets/ITEM',scr))
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_itid==1 and p.scroll_position_description==0)
      local state=qaCoinView or {id=p.viewing_itid[0],ticks=0}
      state.ticks=state.ticks+1
      assert(state.ticks<=40 and state.id==p.viewing_itid[0])
      if p.description_width==0 or #p.description.text==0 then
        qaCoinView=state
        idx=idx-1
        delay=1
        return
      end
      assert(p.description_width==54)
      snap(t[2])
      local f=report_file('coinlines')
      local lines={}
      for _,s in ipairs(p.description.text) do lines[#lines+1]=s.value end
      f:write(t[2],'\t',p.viewing_itid[0],'\t',p.description_width,'\t',p.raw_description,'\t',table.concat(lines,'|'),'\n')
      f:close()
      qaCoinView=nil
    elseif op=='dyeprobe' or op=='mintprobe' or op=='winterprobe' then
      -- Exercise the real wrapping and panel width with older descriptions.
      -- Change only the text of this open card, then restore it before leaving.
      local winter=op=='winterprobe'
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and (df.global.pause_state or
        (winter and dfhack.gui.matchFocusString('dungeonmode/ViewSheets/ITEM',dfhack.gui.getCurViewscreen(true)))))
      if winter then op='mintprobe' end
      local p=df.global.game.main_interface.view_sheets
      assert(p.open and #p.viewing_itid==1)
      local index=t[2]=='original' and -1 or assert(tonumber(t[2]))
      originalCard=originalCard or {id=p.viewing_itid[0],text=p.raw_description}
      assert(originalCard.id==p.viewing_itid[0])
      -- When DF invalidates a sheet its width is zero for one frame.
      if p.description_width==0 then
        originalCard.invalid=(originalCard.invalid or 0)+1
        assert(originalCard.invalid<=8,'item card width not restored')
        if op=='mintprobe' then originalCard.layout=nil end
        originalCard.age=0
        idx=idx-1
        delay=1
        return
      end
      originalCard.invalid=0
      assert(p.description_width==54)
      local src=originalCard.text
      if index>0 and op=='mintprobe' then
        if not originalCard.samples then
          originalCard.samples={}
          local file=assert(io.open(winter and 'qa/winter-cards.tsv' or 'qa/mint-cards.tsv','rb'))
          for line in file:lines() do
            originalCard.samples[#originalCard.samples+1]=line:gsub('\r$','')
          end
          file:close()
          assert(#originalCard.samples>0)
        end
        src=assert(originalCard.samples[index])
      elseif index>0 then
        local clauses={
          "The thread is mauve with a mixture of ash bark dye, red spinach leaf dye, bayberry dye, and cranberry dye.",
          "The object is ivory with raspberry dye.",
          "The thread is aqua with a mixture of emerald dye and cranberry dye.",
          "The object is goldenrod with a mixture of blackberry dye and bayberry leaf dye.",
          "The thread is red with a mixture of raspberry dye, bilberry dye, and blueberry dye.",
          "It is covered with a spattering of dwarf blood.",
          "It is covered with a coating of giant cave spider venom.",
          "It is covered with a covering of ash bark dye.",
          "It is covered with a dusting of snow.",
          "It is covered with a coating of stagnant water.",
          "It is covered with hen blood.",
          "It is covered with a spattering of Cog Helmsmith's dwarf blood.",
          "It is covered with a covering of giant raven hatchling blood.",
          "It is covered with a coating of ogress ichor.",
          "It is covered with water.",
        }
        local base=assert(originalCard.text:match('^([^%.]+%.)'))
        src=base..'  '..assert(clauses[index])
      end
      -- DF periodically reloads this field from the real item. Hold the
      -- input steady for eight frames without looking at the translation.
      if index~=originalCard.index then
        originalCard.index=index
        originalCard.ticks,originalCard.age=0,0
      end
      originalCard.ticks=originalCard.ticks+1
      assert(originalCard.ticks<=120,'native description did not settle')
      if p.raw_description~=src then
        p.raw_description=src
        originalCard.age=0
      else originalCard.age=originalCard.age+1 end
      if op=='mintprobe' then
        -- A private replay swaps the description on an already-open card.
        -- Its width and wrapped line count can lag behind the new source.
        -- Require a stable layout before testing the real scroll position.
        local layout={}
        for _,line in ipairs(p.description.text) do layout[#layout+1]=line.value end
        local key=table.concat(layout,string.char(1))
        if originalCard.layout~=key or originalCard.age==0 then
          originalCard.layout=key
          originalCard.age=0
          originalCard.first,originalCard.settled=nil,nil
          p.scroll_position_description=0
        end
      end
      if originalCard.age<8 then
        idx=idx-1
        delay=1
      else
        if op=='mintprobe' then
          local bottom=math.max(0,#p.description.text-8)
          if not originalCard.first then
            assert(p.scroll_position_description==0)
            snap(index==-1 and 'initialMint' or 'mint'..index)
            originalCard.first=true
          end
          if bottom>0 then
            if p.scroll_position_description~=bottom then
              p.scroll_position_description=bottom
              originalCard.settled=0
            end
            -- Reading the cursor position precedes the redraw by a frame.
            -- Wait a fixed number of frames. Never test the text here.
            originalCard.settled=(originalCard.settled or 0)+1
            if originalCard.settled<5 then
              idx=idx-1
              delay=1
              return
            end
            snap('endMint'..index)
          end
          local proof=report_file('mintcursor')
          proof:write(t[2],'\t',bottom,'\t',p.scroll_position_description,'\t',originalCard.settled or 0,'\n')
          proof:close()
          p.scroll_position_description=0
          originalCard.first,originalCard.settled=nil,nil
        else
          snap(index==-1 and 'detail0' or 'dye'..index)
        end
        local f=report_file(op=='mintprobe' and 'coinproof' or 'swatches')
        local lines={}
        for _,s in ipairs(p.description.text) do lines[#lines+1]=s.value end
        f:write(t[2],'\t',p.description_width,'\t',p.raw_description,'\t',table.concat(lines,'|'),'\n')
        f:close()
        if index==0 then originalCard=nil end
      end
    elseif op=='desc' then
      assert(t[2]:match('^[%w_]+$'))
      local p=df.global.game.main_interface.view_sheets
      local f=report_file(t[2])
      local x={}
      for i,w in ipairs(p.description.text) do x[#x+1]=w.value end
      f:write(t[3] or '-','\t',p.description_width,'\t',p.raw_description,'\t',table.concat(x,'|'),'\n')
      f:close()
    elseif op=='residenttraits' then
      -- Private paused region1 only. Before each measurement restore
      -- both citizens and verify the original values including the caps.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      assert(not df.global.game.main_interface.view_sheets.open)
      local saved=opened.resident_traits
      if saved then
        for _,old in ipairs(saved) do
          old.attr.value,old.attr.max_value=old.value,old.cap
          assert(old.attr.value==old.value and old.attr.max_value==old.cap)
        end
        opened.resident_traits=nil
      end
      if t[2]=='restore' then
        assert(saved and #saved==26)
        log('QA resident attributes restored')
      else
        local tier=assert(tonumber(t[2]))
        assert(tier>=-4 and tier<=4 and math.floor(tier)==tier)
        local middle={ANALYTICAL_ABILITY=1250,FOCUS=1500,CREATIVITY=1250,
          PATIENCE=1250,MEMORY=1250,SPATIAL_SENSE=1500}
        saved={}
        opened.resident_traits=saved
        local f=report_file('residentLevels')
        for _,id in ipairs({828,834}) do
          local unit=assert(df.unit.find(id))
          assert(dfhack.units.isCitizen(unit) and unit.status.current_soul)
          assert(df.global.world.raws.creatures.all[unit.race].creature_id=='DWARF')
          for k,token in ipairs(df.mental_attribute_type) do
            local attr=unit.status.current_soul.mental_attrs[k]
            saved[#saved+1]={attr=attr,value=attr.value,cap=attr.max_value}
            local level=tier
            if t[3]=='mixed' and k%2==1 then level=-level end
            local median=middle[token] or 1000
            local new=math.max(0,median+level*250)
            attr.max_value=math.max(attr.max_value,new)
            attr.value=new
            f:write(tier,'\t',t[3] or '-','\t',id,'\t',unit.sex,'\t',k,'\t',token,'\t',level,
              '\t',new,'\t',dfhack.units.getMentalAttrValue(unit,k),'\n')
          end
        end
        f:close()
        assert(#saved==26)
      end
    elseif op=='residentfacets' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      assert(not df.global.game.main_interface.view_sheets.open)
      local saved=opened.resident_facets
      if saved then
        for _,old in ipairs(saved) do
          old.list[old.k]=old.value
          assert(old.list[old.k]==old.value)
        end
        opened.resident_facets=nil
      end
      if t[2]=='restore' then
        assert(saved and #saved>0)
        log('QA resident facets restored')
      else
        local level=assert(tonumber(t[2]))
        local first,last=tonumber(t[3]) or 0,tonumber(t[4]) or 999
        assert(level>=0 and level<=100)
        saved={}
        opened.resident_facets=saved
        local f=report_file('residentFacets')
        for _,id in ipairs({828,834}) do
          local unit=assert(df.unit.find(id))
          assert(dfhack.units.isCitizen(unit) and unit.status.current_soul)
          assert(df.global.world.raws.creatures.all[unit.race].creature_id=='DWARF')
          local p=unit.status.current_soul.personality
          for i=0,#p.traits-1 do
            local token=df.personality_facet_type[i] or 'UNKNOWN'
            local val=i>=first and i<=last and level or 50
            local orig=p.traits[i]
            saved[#saved+1]={list=p.traits,k=i,value=orig}
            p.traits[i]=val
            f:write(level,'\t',first,'\t',last,'\t',id,'\t',unit.sex,'\t',i,'\t',token,'\t',orig,'\t',p.traits[i],'\n')
          end
        end
        f:close()
      end
    elseif op=='residentvalues' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      assert(not df.global.game.main_interface.view_sheets.open)
      local saved=opened.resident_values
      if saved then
        for _,old in ipairs(saved) do
          old.v.type,old.v.strength=old.k,old.strength
          assert(old.v.type==old.k and old.v.strength==old.strength)
        end
        opened.resident_values=nil
      end
      if t[2]=='restore' then
        assert(saved and #saved>0)
        log('QA resident values restored')
      else
        local level=assert(tonumber(t[2]))
        local first=assert(tonumber(t[3]))
        assert(math.abs(level)<=50 and first>=0)
        local ordered={}
        for i,k in ipairs(df.value_type) do
          if i>=0 then ordered[#ordered+1]=i end
        end
        saved={}
        opened.resident_values=saved
        local f=report_file('residentValues')
        for _,id in ipairs({828,834}) do
          local unit=assert(df.unit.find(id))
          assert(dfhack.units.isCitizen(unit) and unit.status.current_soul)
          assert(df.global.world.raws.creatures.all[unit.race].creature_id=='DWARF')
          local values=unit.status.current_soul.personality.values
          assert(#values==4)
          local start=math.min(first,#ordered-#values)
          for i,v in ipairs(values) do
            local kind=ordered[start+i+1]
            saved[#saved+1]={v=v,k=v.type,strength=v.strength}
            v.type,v.strength=kind,level
            f:write(level,'\t',first,'\t',id,'\t',unit.sex,'\t',i,'\t',df.value_type[kind],
                '\t',kind,'\t',v.type,'\t',v.strength,'\n')
          end
        end
        f:close()
      end
    elseif op=='residentpairs' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local count=0
      for id=828,834 do
        local u=df.unit.find(id)
        if u and dfhack.units.isCitizen(u) and u.hist_figure_id>=0 then
          local hf=df.historical_figure.find(u.hist_figure_id)
          if hf then
            for _,link in ipairs(hf.histfig_links) do
              if link._type==df.histfig_hf_link_loverst then count=count+1 end
            end
          end
        end
      end
      if count<2 and retries<45 and not df.global.pause_state then
        retries=retries+1
        idx=idx-1
        delay=150
      else
        log('QA partner links '..count..' after '..retries..' observations')
        retries=0
      end
    elseif op=='residentinfo' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local f=report_file(t[2])
      for _,k in ipairs({'profession','emotion_type','unit_thought_type'}) do
        local enum=df[k]
        for j=0,enum._last_item do
          if enum[j] then
            local caption=''
            if k=='profession' then
              caption=assert(enum.attrs[j].caption)
            end
            f:write(k,'\t',j,'\t',enum[j],'\t',caption,'\n')
          end
        end
      end
      for id=828,834 do
        local u=assert(df.unit.find(id))
        assert(dfhack.units.isCitizen(u) and u.status.current_soul)
        local e=u.status.current_soul.personality.emotions
        f:write('unit\t',id,'\t',u.sex,'\t',#e,'\n')
        for i,k in ipairs(e) do
          f:write('feeling\t',id,'\t',i,'\t',df.emotion_type[k.type] or '?','\t',df.unit_thought_type[k.thought] or '?','\t',k.subthought,'\t',k.year,'\t',k.year_tick,'\n')
        end
      end
      f:close()
    elseif op=='residentemotions' then
      -- Substitute only the identifiers in the paused, temporary rain
      -- record. Never append, delete or advance the clock during a test.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      assert(df.global.pause_state and not df.global.game.main_interface.view_sheets.open)
      local saved=opened.resident_emotions
      if saved then
        local e=saved.item
        e.type,e.thought=saved.kind,saved.reason
        assert(e.type==saved.kind and e.thought==saved.reason and e.subthought==-1)
        opened.resident_emotions=nil
      end
      if t[2]=='restore' then
        assert(saved)
        log('QA resident emotion restored')
      else
        local id=assert(tonumber(t[2]))
        assert(id==828 or id==834)
        local unit=assert(df.unit.find(id))
        assert(dfhack.units.isCitizen(unit) and unit.status.current_soul)
        local list=unit.status.current_soul.personality.emotions
        assert(#list==1)
        local e=list[0]
        assert(e.type==df.emotion_type.ANNOYANCE and e.thought==df.unit_thought_type.Rain and e.subthought==-1)
        local kind=assert(df.emotion_type[t[3]])
        local reason=assert(df.unit_thought_type[t[4]])
        opened.resident_emotions={item=e,kind=e.type,reason=e.thought}
        e.type,e.thought=kind,reason
        local f=report_file('residentEmotions')
        f:write(t[5],'\t',id,'\t',unit.sex,'\t',t[3],'\t',df.emotion_type[e.type],'\t',t[4],'\t',df.unit_thought_type[e.thought],'\n')
        f:close()
      end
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
    elseif op=='siteindex' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_game_type',s) or dfhack.gui.matchFocusString('choose_start_site',s))
      local f=report_file(t[2])
      for _,z in ipairs(df.global.world.world_data.sites) do
        if z.name and z.name.has_name then
          f:write(z.id,'\t',z.pos.x,'\t',z.pos.y,'\t',dfhack.translation.translateName(z.name,false),'\t',
            dfhack.translation.translateName(z.name,true),'\n')
        end
      end
      f:close()
    elseif op=='siteoverlay' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',s))
      assert(t[2]=='enable' or t[2]=='disable')
      dfhack.run_command('overlay',t[2],'ru-view.labels')
      log('QA site labels '..t[2])
      delay=20
    elseif op=='siteatlas' then
      -- Inspect real map cards before and after the normal label pass. This
      -- temporary camera move never submits an embark or creates a party.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',s))
      assert(not s.zoomed_in and not s.choosing_embark and not s.doing_site_finder)
      local wd=df.global.world.world_data
      local w,h=dfhack.screen.getWindowSize()
      assert((w==160 and h==66 or w==192 and h==67) and wd.world_width<=33 and wd.world_height<=33)
      local g,e=df.global.gps,df.global.enabler
      local rx,ry=s.region_cent_x,s.region_cent_y
      local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
      local tracking,focus=e.tracking_on,e.mouse_focus
      local function column()
        local a={}
        for y=1,h-9 do
          local b={}
          for x=w-39,w-1 do
            local pen=dfhack.screen.readTile(x,y,false)
            local ch=pen and pen.ch or 0
            b[#b+1]=string.char(ch>=32 and ch<256 and ch or 32)
          end
          a[y]=table.concat(b):gsub(' +$','')
        end
        return a
      end
      local f=report_file(t[2])
      if retries==0 then
        f:write('SIZE\t',w,'\t',h,'\t',wd.world_width,'\t',wd.world_height,'\n')
      end
      local function row()
        aim(math.floor(w/2)*g.tile_pixel_x+3,34*g.tile_pixel_y+3)
        e.mouse_focus=true
        for x=0,wd.world_width-1 do
          s.region_cent_x,s.region_cent_y=x,retries
          s:render(dfhack.getTickCount())
          local shown=column()
          assert(s.region_cent_x==x and s.region_cent_y==retries)
          for y=1,#shown do
            if shown[y]~='' then
              f:write(x,'\t',retries,'\t',y,'\t',shown[y],'\n')
            end
          end
        end
      end
      local success,msg=pcall(row)
      f:close()
      g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
      e.tracking_on,e.mouse_focus=tracking,focus
      s.region_cent_x,s.region_cent_y=rx,ry
      assert(success,msg)
      retries=retries+1
      if retries<wd.world_height then idx=idx-1;delay=1
      else retries=0;log('site atlas complete '..t[2]) end
    elseif op=='sitecard' then
      -- SDL dummy drops mouse focus between frames. Capture the native hover
      -- card on the same render that receives the map-centre pointer.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('choose_start_site',s) and t[2]:match('^%w+$'))
      local g,e=df.global.gps,df.global.enabler
      local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
      local tracking,focus=e.tracking_on,e.mouse_focus
      local ok,msg=pcall(function()
        if t[3] then
          -- Use the same pixel inside the requested cell as sitepoint.
          local x,y=tonumber(t[3]),tonumber(t[4])
          assert(x and y and x>=0 and x<g.dimx and y>=0 and y<g.dimy)
          aim(x*g.tile_pixel_x+4,y*g.tile_pixel_y+4)
        else
          aim(math.floor(g.dimx/2)*g.tile_pixel_x+3,34*g.tile_pixel_y+3)
        end
        e.mouse_focus=true
        if t[5] then
          -- The native selection screen updates neighbour and size fields
          -- in its own frame. Keep the synthetic mouse in place until the
          -- screen has processed it and the resulting card has been drawn.
          assert(s.zoomed_in and s.choosing_embark and tonumber(t[5]) and tonumber(t[6]))
          gui.simulateInput(s,{})
          s:logic()
          assert(dfhack.gui.getCurViewscreen(true)==s and s.zoomed_in and s.choosing_embark)
        end
        s:render(dfhack.getTickCount())
        if t[5] and (s.neighbor_hover_mm_sx~=tonumber(t[5]) or s.neighbor_hover_mm_sy~=tonumber(t[6])
            or s.neighbor_hover_mm_ex~=tonumber(t[5])+3 or s.neighbor_hover_mm_ey~=tonumber(t[6])+3) then
          return false
        end
        snap(t[2])
        return true
      end)
      g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
      e.tracking_on,e.mouse_focus=tracking,focus
      assert(ok,msg)
      if not msg then
        retries=retries+1
        if retries>36 then
          log('ERROR site hover '..t[2]..' got '..s.neighbor_hover_mm_sx..','..s.neighbor_hover_mm_sy)
          dfhack.run_command('die')
          return
        end
        idx=idx-1
        delay=6
      else retries=0 end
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
    elseif op=='guidepage' or op=='firstpage' or op=='firstsnap' then
      -- Walk only the open help panel. The page lengths and thus the
      -- position of the Next button differ between language packs.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local page=assert(tonumber(t[3]))
      local help=df.global.game.main_interface.help
      assert(t[2]:match('^lesson%d+$') and page>=0 and page<20)
      local w,h=dfhack.screen.getWindowSize()
      -- Button captions use the DF-RU byte alphabet (Next and OK).
      local next_button,last
      -- A tutorial can reveal further tasks in the same box.
      local active=op=='guidepage' and page or 0
      if help.open and help.text[active].current_width==57 then
        for y=13,h-2 do
          local row={}
          for x=w-68,w-50 do
            local pen=dfhack.screen.readTile(x,y,false)
            local ch=pen and pen.ch or 0
            row[#row+1]=string.char(ch>=32 and ch<256 and ch or 32)
          end
          local value=table.concat(row)
          if value:find(string.char(132,160,171,165,165),1,true) then next_button=y end
          if value:find(string.char(149,244,224,244,232,244),1,true) then last=y end
        end
      end
      if not next_button and not last and retries<15 then
        idx=idx-1;delay=3;retries=retries+1
        return
      end
      retries=0
      if not (next_button or last) then snap(t[2]..'error'..page) end
      assert(help.open and (next_button or last),'guide page not shown '..t[2]..' '..page)
      local tag=t[2]..'p'..page
      snap(tag)
      local f=report_file('guideSteps')
      f:write(tag,'\t',help.context,'\t',page,'\t',help.header,'\t',last or next_button,'\t',last and 'end' or 'next','\n')
      f:close()
      local after={'popupinfo guideRows '..tag}
      if not last and op~='firstsnap' then
        after[2]='click '..(w-62)..' '..next_button
        after[3]='wait 23'
        after[4]=op..' '..t[2]..' '..(page+1)
      end
      for i=#after,1,-1 do table.insert(seq,idx+1,after[i]) end
      delay=1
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
        f:write('PLANT\t',plant.id,'\t',plant.name,'\t',plant.name_plural,'\n')
        if plant.seed_plural~='' then
          f:write('SEEDS\t',plant.id,'\t',plant.seed_singular,'\t',plant.seed_plural,'\n')
        end
        for j,g in ipairs(get(plant,'growths') or {}) do
          dump('growth',g)
          f:write('PLANT_GROWTH\t',plant.id,'/',j,'\t',g.name,'\t',g.name_plural,'\n')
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
    elseif op=='fortmigrants' then
      -- Exercise the game's report renderer with the built catalogue. No
      -- population changes or forced migration waves in the test fortress.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local input=assert(io.open('df-ru/exe_dict.txt','rb'))
      local f=report_file(t[2])
      local i=0
      for line in input:lines() do
        local k,v=line:gsub('\r$',''):match('^([^\t]+)\t([^\t]+)$')
        if k and (k:match('^Some migrants ') or k:match('^A migrant ') or k:match('^Migrants were ')
            or k:match('^Migrants refused ') or k:match('^The fortress attracted ')) then
          if i>=tonumber(t[3]) and i<tonumber(t[4]) then
            f:write(i,'\t',k,'\t',v,'\n')
            dfhack.gui.showAnnouncement(v,7,true)
          end
          i=i+1
        end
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
    elseif op=='fortbulk' then
      -- Walk only the open test selector. Preserve every native lookup key
      -- alongside the rendered rows so a translated label cannot mask a skip.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^bulk%w+$'))
      local p=df.global.game.main_interface.info.work_orders.conditions
      assert(p.open and p.change_type>=0 and p.filter=='')
      local w,h=dfhack.screen.getWindowSize()
      local count,first=#p.compare_master,p.scroll_position_change
      local page=1+math.floor((h-22)/3)
      assert(w>=150 and page>=1 and first>=0 and first<count)
      local metadata,labels={},{}
      for a=0,math.min(page-1,count-1-first) do
        local row={}
        for x=6,w-41 do
          local tile=dfhack.screen.readTile(x,15+a*3,false)
          local ch=tile and tile.ch or 0
          row[#row+1]=string.char(ch>=32 and ch<256 and ch or 32)
        end
        local i=first+a
        local meta=p.compare_master[i].value
        if p.change_type==0 then
          meta=meta..'|'..p.item_type_master[i]..'|'..p.item_subtype_master[i]
        elseif p.change_type==1 then
          meta=meta..'|'..p.item_material_master[i]..'|'..p.item_matgloss_master[i]..'|'..p.item_matstate_master[i]
        end
        metadata[a+1]=meta
        labels[a+1]=table.concat(row):gsub(' +$','')
      end
      -- The simulation can advance while readTile still shows the last frame.
      local stamp=table.concat(labels,'\t')
      local key='previous'..t[2]
      if opened[key]==stamp and retries<5 then
        retries=retries+1
        delay=4
        idx=idx-1
        return
      end
      assert(opened[key]~=stamp,'stale page '..t[2]..' '..first)
      retries=0
      opened[key]=stamp
      local f=report_file(t[2])
      for i,label in ipairs(labels) do
        f:write(first+i-1,'\t',metadata[i],'\t',label,'\n')
      end
      f:close()
      if first+page<count then
        p.scroll_position_change=math.min(first+page,count-page)
        idx=idx-1
        delay=5
      else
        log('checked '..t[2]..' '..count)
        p.scroll_position_change=0
      end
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
    elseif op=='actionsubjects' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.gui.matchFocusString('legends',dfhack.gui.getCurViewscreen(true)))
      local f=assert(io.open('qa/actionSubjects.txt','wb'))
      local w=df.global.world
      local function dump(kind,a,index)
        local n=a.name
        if not n or not n.has_name or n.nickname~='' or n.words[6]<0 or n.parts_of_speech[6]~=8 then return end
        local tags={}
        for i=0,6 do tags[#tags+1]=n.words[i]..':'..n.parts_of_speech[i] end
        f:write(kind,'\t',index or a.id,'\t',dfhack.translation.translateName(n,false),'\t',
            dfhack.translation.translateName(n,true),'\t',n.first_name,'\t',n.nickname,'\t',n.language,'\t',
            n.type,'\t-1\t',table.concat(tags,','),'\n')
      end
      for _,a in ipairs(w.entities.all) do dump('entity',a) end
      for _,a in ipairs(w.world_data.sites) do
        dump('site',a)
        for _,b in ipairs(a.buildings) do dump('building',b) end
      end
      for i,a in ipairs(w.world_data.regions) do dump('region',a,i) end
      for _,kind in ipairs({'poetic_forms','musical_forms','dance_forms'}) do
        for _,a in ipairs(w[kind].all) do dump(kind,a) end
      end
      f:close()
    elseif op=='briefworks' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^[%w_]+$'))
      assert(dfhack.gui.matchFocusString('legends',dfhack.gui.getCurViewscreen(true)))
      local world,first=df.global.world,assert(tonumber(t[3]))
      local events,books,authors,places={},{},{},{}
      for _,e in ipairs(world.history.events) do
        if e.year>=first and df.history_event_type[e:getType()]=='WRITTEN_CONTENT_COMPOSED' then
          events[#events+1]=e
          books[e.content],authors[e.histfig],places[e.site]=true,true,true
        end
      end
      for _,w in ipairs(world.written_contents.all) do
        if books[w.id] then books[w.id]=w.title end
      end
      local function names(records,wanted)
        for _,r in ipairs(records) do
          if wanted[r.id] and r.name and r.name.has_name then
            wanted[r.id]=dfhack.translation.translateName(r.name,false)..' / '..
                         dfhack.translation.translateName(r.name,true)
          end
        end
      end
      names(world.history.figures,authors)
      names(world.world_data.sites,places)
      local f=report_file(t[2])
      for _,e in ipairs(events) do
        f:write(e.year,'\t',e.seconds,'\t',e.content,'\t',tostring(books[e.content]),'\t',
                e.histfig,'\t',tostring(authors[e.histfig]),'\t',e.site,'\t',tostring(places[e.site]),'\n')
      end
      f:close()
      log('written events recorded '..#events)
    elseif op=='books' then
      assert(t[2]:match('^[%w_]+$'))
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      local wc=df.global.world.written_contents.all
      for i,w in ipairs(wc) do
        if w and w.title then f:write(w.id,'\t',w.title,'\n') end
      end
      f:close()
      log('books recorded '..#wc)
    elseif op=='bestiaryids' then
      -- Snapshot the current world's own combined caste index. The rows
      -- are neither the arena chooser order nor the bestiary sort order.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^[%w_]+$'))
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('adventure_log',scr))
      local species=df.global.world.raws.creatures
      local races,castes=species.list_creature,species.list_caste
      assert(#races==#castes and #races==species.num_caste)
      local f=assert(io.open('qa/'..t[2]..'.txt','wb'))
      f:write('counts\t',#species.all,'\t',#races,'\t',#scr.bestiary_entry,'\n')
      for id=0,#races-1 do
        local r,c=races[id],castes[id]
        assert(r>=0 and r<#species.all)
        local raw=species.all[r]
        assert(c>=0 and c<#raw.caste)
        local caste=raw.caste[c]
        f:write('raw\t',id,'\t',r,'\t',c,'\t',raw.creature_id,'\t',caste.caste_id,
                '\t',caste.sex,'\t',raw.name[0],'\t',caste.caste_name[0],'\n')
      end
      for i,entry in ipairs(scr.bestiary_entry) do
        local id=entry.ck and entry.ck.combined_caste_id or -1
        f:write('entry\t',i,'\t',id,'\t',entry.list_name,'\t',entry.p_list_name,'\n')
      end
      f:close()
      log('bestiary read '..#scr.bestiary_entry..' entries and '..#races..' castes')
    elseif op=='bestiarycaption' then
      -- Only the temporary p_list_name in a disposable journal. Keep the
      -- original name, sex glyph, creature and knowledge record untouched.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('adventure_log',scr) and scr.scroll_position_bestiary==0)
      local row=assert(scr.bestiary_entry[0])
      local id=assert(row.ck.combined_caste_id)
      local saved=opened.bestiary_probe
      local phase=t[2]
      if phase=='mark' then
        assert(not saved and row.list_name==row.p_list_name)
        local label=row.list_name
        assert(#label>=4 and label:sub(-3,-2)==', ' and (label:byte(-1)==11 or label:byte(-1)==12))
        saved={native=label,probe=label:sub(1,-4)..' *'..label:sub(-3),id=id}
        opened.bestiary_probe=saved
      else
        assert(saved and id==saved.id and (phase=='restore' or phase=='verify'))
      end
      local f=report_file('kindTitle')
      local old=dfhack.screen.readTile(#saved.native,2,false)
      local shifted=dfhack.screen.readTile(#saved.probe,2,false)
      f:write(phase,'\t',id,'\t',row.list_name,'\t',row.p_list_name,'\t',
              old and old.ch or -1,'\t',shifted and shifted.ch or -1,'\n')
      f:close()
      if phase=='mark' then
        row.p_list_name=saved.probe
      elseif phase=='restore' then
        row.p_list_name=saved.native
      else
        assert(row.p_list_name==saved.native and row.list_name==saved.native)
        opened.bestiary_probe=nil
      end
      delay=20
    elseif op=='speciesgrid' then
      -- Isolated replay of original and older localized descriptions. Only
      -- the twelve visible text boxes are replaced, never creatures or saves.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('adventure_log',scr) and scr.scroll_position_bestiary==0)
      local offset=assert(tonumber(t[2]))
      if not oldCaptions then
        oldCaptions={}
        local f=assert(io.open('df-ru/phrases.txt','rb'))
        for line in f:lines() do
          local original=line:match('^D\tspecies_intro\t([^\t]+)\t')
          if original then oldCaptions[#oldCaptions+1]=original end
        end
        f:close()
        assert(#oldCaptions==1257)
      end
      assert(offset>=0 and offset<#oldCaptions)
      for j=0,math.min(11,#oldCaptions-1-offset) do
        local v=scr.bestiary_entry[j].main_text_box.text
        assert(#v>=1)
        v[0].value=oldCaptions[offset+j+1]
        for k=1,#v-1 do v[k].value='' end
      end
      delay=16
    elseif op=='adlogpage' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('adventure_log',scr))
      local groups={people='histfig_entry',events='adventure_log_event',entities='entity_entry',
                    sites='site_entry',subregions='subregion_entry',bestiary='bestiary_entry'}
      local v=scr[assert(groups[t[2]])]
      local field='scroll_position_'..t[2]
      scr[field]=math.max(0,math.min(tonumber(t[3]),#v-12))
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
    elseif op=='petcheck' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(scr))
      local a=scr.csheet[scr.active_sheet_index]
      assert(a.sub_mode==11 and t[2]:match('^[%w_]+$'))
      snap(t[2])
      delay=2
      local w,h=dfhack.screen.getWindowSize()
      local mid=math.floor(w/2)
      local f=report_file('companions')
      f:write(t[2],'\tP\t',scr.active_sheet_index,'\t',a.eqpet_points,'\t',#a.pet,'\t',#a.etl.race,
              '\t',a.selected_pet_l,'\t',a.selected_pet_r,'\n')
      local function row(side,i,race,caste,kind,x,y,last)
        local r=df.global.world.raws.creatures.all[race]
        local c=r.caste[caste]
        local marks={}
        for j=x,last do
          local p=dfhack.screen.readTile(j,y,false)
          if p and (p.ch==11 or p.ch==12) then
            marks[#marks+1]=j..':'..p.ch..':'..p.fg..':'..p.bg
          end
        end
        f:write(t[2],'\t',side,'\t',i,'\t',r.creature_id,'\t',c.sex,'\t',df.profession[kind],
                '\t',x,'\t',y,'\t',table.concat(marks,','),'\n')
      end
      for j=0,math.floor((h-24)/3) do
        local k=math.max(a.selected_pet_l,0)+j
        if k<#a.pet then
          local p=a.pet[k]
          row('L',k,p.race,p.caste,p.type,10,18+3*j,mid-11)
        end
        local i=math.max(a.selected_pet_r,0)+j
        local e=a.etl
        if i<#e.race then row('R',i,e.race[i],e.caste[i],e.profession[i],mid+8,17+3*j,w-19) end
      end
      f:close()
    elseif op=='picklocal' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^region%d+$'))
      local name=t[2]
      local root='save/'..name..'/'
      local present=io.open(root..'world.dat','rb') or io.open(root..'world.sav','rb')
      if present then present:close() else
        log('ERROR test copy missing: '..name)
        dfhack.run_command('die')
        return
      end
      local s=dfhack.gui.getCurViewscreen(true)
      local w,h=dfhack.screen.getWindowSize()
      local found={}
      local target
      if dfhack.gui.matchFocusString('title',s) and s.mode==1 then
        -- The menu can mix portable and nonportable entries, in any
        -- order. Require a unique header for this QA copy and the
        -- exact folder on a visible row before issuing a click.
        local expected=(dfhack.getDFPath()..'/save/'..name):gsub('\\','/'):lower()
        local copies=0
        for i,v in ipairs(s.region_choice) do
          if v.filename_noext==name then
            copies=copies+1
            if v.is_portable and v.full_path:gsub('\\','/'):lower()==expected then target=i end
          end
        end
        if copies~=1 then target=nil end
        for y=0,h-1 do
          local row={}
          for x=math.max(0,math.floor(w/2)-48),math.min(w-1,math.floor(w/2)+55) do
            local pen=dfhack.screen.readTile(x,y,false)
            local c=pen and pen.ch or 0
            row[#row+1]=string.char(c>=32 and c<256 and c or 32)
          end
          if table.concat(row):match('%f[%w]'..name..'%s*$') then
            found[#found+1]=y
          end
        end
        if target and #found==0 and retries>=4 and s.scroll_position_region_choice~=target then
          s.scroll_position_region_choice=target
        end
      end
      if target and #found==1 then
        local y=found[1]-1
        retries=0
        log('selected local '..name..' row '..y)
        table.insert(seq,idx+1,'click '..(math.floor(w/2)-21)..' '..y)
      elseif #found==0 and retries<45 then
        retries=retries+1
        idx=idx-1
        delay=8
      else
        log('ERROR test world missing or ambiguous: '..name)
        dfhack.run_command('die')
        return
      end
    elseif op=='population' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local flag=assert(io.open('qa/population-test','rb'))
      local count=tonumber(flag:read('*a'))
      flag:close()
      assert(count==7 or count==150)
      local g=df.global
      if t[2]=='setup' then
        assert(dfhack.gui.matchFocusString('choose_start_site',dfhack.gui.getCurViewscreen(true)))
        dfhack.run_script('startdwarf',tostring(count))
        assert(g.start_dwarf_count==count)
      else
        assert(dfhack.world.isFortressMode() and #dfhack.units.getCitizens()==count)
        assert(t[2]=='play' or t[2]=='start' or t[2]=='finish')
        log(('residents %s %d %d %d %d'):format(t[2],count,#g.world.units.active,
            g.cur_year_tick,dfhack.getTickCount()))
        g.pause_state=t[2]=='finish'
        delay=t[2]=='play' and 240 or 1
      end
    elseif op=='crossseason' then
      -- Only the disposable year-50 fortress. Move close to the boundary
      -- without firing the save command. DF itself must rotate the slot.
      local g=df.global
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local flag=assert(io.open('qa/seasonal-test','rb'))
      assert(flag:read('*a')=='region1 50')
      flag:close()
      local season=g.cur_season
      local tick=g.cur_year_tick%100800
      local slot=g.world.cur_savegame.save_dir
      assert(slot=='region1' or slot:match('^autosave [123]$'))
      assert(g.cur_year==50 and season==tonumber(t[2]) and tick>0 and tick<100700)
      assert(g.pause_state and math.abs(g.cur_season_tick*10-tick)<=10)
      log('boundary '..season..' '..g.cur_season_tick..' '..g.cur_year..' '..g.cur_year_tick)
      g.cur_year_tick=(season+1)*100800-100
      g.cur_season_tick=10070
      g.pause_state=false
      delay=720
    elseif op=='forttick' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local save=df.global.world.cur_savegame.save_dir
      assert(save=='region1' or save=='DFRU123' or save:match('^autosave [123]$'))
      log('forttick '..save..' '..df.global.cur_year..' '..df.global.cur_year_tick)
      if t[2]=='go' then df.global.pause_state=false
      elseif t[2]=='pause' then df.global.pause_state=true
      elseif t[2]=='quick' then
        df.global.pause_state=true
        dfhack.run_script('quicksave')
      else assert(t[2]=='read') end
      delay=tonumber(t[3]) or 16
    elseif op=='savecheck' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and (t[2]:match('^region%d+$') or t[2]=='DFRU123'))
      local save=df.global.world.cur_savegame.save_dir
      local year=df.global.cur_year
      local sites=#df.global.world.world_data.sites
      local ok=save==t[2] and (not t[3] or year==tonumber(t[3]))
      local expected='save/'..t[2]..'/world.dat'
      local f=io.open(expected,'rb') or io.open('save/'..t[2]..'/world.sav','rb')
      if f then f:close() else ok=false end
      if not ok then
        log('ERROR test world mismatch: '..save..' year '..year..' sites '..sites)
        dfhack.run_command('die')
        return
      end
      log('verified '..save..' year '..year..' sites '..sites)
      delay=1
    elseif op=='lenditem' then
      -- A paused copy of QA fortress region1. Keep ownership while a
      -- different citizen carries this garment. The trial exits unsaved.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      assert(df.global.world.cur_savegame.save_dir=='region1' and df.global.cur_year==50)
      local view=df.global.game.main_interface.view_sheets
      assert(view.open and #view.viewing_itid==1 and view.viewing_itid[0]==34)
      local item=assert(df.item.find(34))
      local target=assert(df.unit.find(tonumber(t[2])))
      assert(dfhack.items.getOwner(item).id==828 and dfhack.items.getHolderUnit(item).id~=target.id)
      assert(target.id>=828 and target.id<=834 and dfhack.units.isCitizen(target))
      previousCarrier=carrierRow()
      assert(dfhack.items.moveToInventory(item,target,0,0))
      assert(dfhack.items.getOwner(item).id==828 and dfhack.items.getHolderUnit(item).id==target.id)
      log('loan '..item.id..' owner 828 carrier '..target.id)
      delay=1
    elseif op=='loanredraw' then
      -- DFHack frame timeouts can elapse without any graphics updates.
      -- Only compare with the previous carrier here. The expected name
      -- and identity are checked independently after the trial.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and previousCarrier)
      if carrierRow()==previousCarrier and retries<30 then
        retries=retries+1
        idx=idx-1
        delay=2
        return
      end
      assert(retries<30,'carrier did not change')
      log('loan redraw after '..retries..' retries')
      retries=0
      previousCarrier=nil
      delay=1
    elseif op=='itempeople' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%a+%d+$'))
      local v=df.global.game.main_interface.view_sheets
      assert(v.open and #v.viewing_itid==1)
      local item=assert(df.item.find(v.viewing_itid[0]))
      snap(t[2])
      -- Record all three representations at the same tick. The item sheet
      -- can be rebuilt after a translation, leaving a suffix outside it.
      if t[2]:match('^cardd%d+$') then
        local w=dfhack.screen.getWindowSize()
        local trace=report_file('itemTail')
        trace:write(t[2],'\t',item.id,'\t',w,'\t',v.description_width,'\t',v.scroll_position_description,
          '\t',#v.description.text,'\t',(v.raw_description:gsub('[\t\r\n]',' ')))
        for i=0,math.min(3,#v.description.text-1) do
          trace:write('\t',(v.description.text[i].value:gsub('[\t\r\n]',' ')))
        end
        for y=10,12 do
          trace:write('\t')
          for x=w-98,w-31 do
            local tile=dfhack.screen.readTile(x,y,false)
            trace:write(('%02x'):format(tile and tile.ch or 0))
          end
        end
        trace:write('\n')
        trace:close()
      end
      local f=report_file('itemPeople')
      f:write(t[2],'\t',item.id)
      local function person(u)
        if not u then f:write('\t-1\t\t\t') return end
        f:write('\t',u.id,'\t',dfhack.translation.translateName(u.name,false),'\t',
            dfhack.units.getProfessionName(u) or '','\t',u.custom_profession)
      end
      person(dfhack.items.getOwner(item))
      person(dfhack.items.getHolderUnit(item))
      f:write('\n')
      f:close()
      delay=1
    elseif op=='unitgloss' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^%a+%d+$'))
      local v=df.global.game.main_interface.view_sheets
      assert(v.open and #v.viewing_unid>0)
      local id=v.viewing_unid[#v.viewing_unid-1]
      local u=assert(df.unit.find(id))
      snap(t[2])
      local n=u.name
      local f=report_file('unitNames')
      f:write(t[2],'\t',id,'\t',v.active_id,'\t',df.global.world.raws.creatures.all[u.race].creature_id,
        '\t',u.sex,'\t',n.type,'\t',n.first_name,'\t',n.nickname,'\t',dfhack.translation.translateName(n,false),'\n')
      f:close()
      delay=1
    elseif op=='glosspeek' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s))
      local a=s.csheet[s.active_sheet_index]
      local c=df.global.world.raws.creatures.all[a.race].caste[a.caste]
      snap(t[2])
      local f=report_file('heroNames')
      f:write(t[2],'\t',s.active_sheet_index,'\t',a.race,'\t',a.caste,'\t',c.sex,'\t',
        a.sub_mode,'\t',tostring(a.entering_name),'\t',a.name.first_name,'\t',a.name.nickname,
        '\t',dfhack.translation.translateName(a.name,false),'\t',dfhack.translation.translateName(a.name,true),'\n')
      f:close()
      delay=1
    elseif op=='hintcheck' then
      -- A dummy SDL window has no mouse focus. Render the native help in
      -- this frame, before SDL clears the test pointer at the next tick.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s))
      local a=s.csheet[s.active_sheet_index]
      assert(a.sub_mode==6 and a.customizing_skills and t[2]:match('^[%w_]+$'))
      local w,h=dfhack.screen.getWindowSize()
      local g,e=df.global.gps,df.global.enabler
      local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
      local tracking,focus=e.tracking_on,e.mouse_focus
      local j=tonumber(t[4])
      assert((t[3]=='att' or t[3]=='skill') and j>=0 and 17+3*j<=h-7)
      local att=t[3]=='att'
      local x,y=att and 3 or math.floor(w/2)+4,17+3*j
      local id=att and a.selected_att+j or a.posskill[a.selected_skill+j]
      aim(x*g.tile_pixel_x+3,y*g.tile_pixel_y+3)
      e.mouse_focus=true
      s:render(dfhack.getTickCount())
      g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
      e.tracking_on,e.mouse_focus=tracking,focus
      local box,index
      if not att then box,index=s.tooltip_skill_box,s.tooltip_skill_box_index
      elseif id<6 then box,index=s.tooltip_phys_att_box,s.tooltip_phys_att_box_index
      else box,index=s.tooltip_ment_att_box,s.tooltip_ment_att_box_index+6 end
      assert(index==id and #box.text>0)
      local f=report_file('hints')
      f:write(t[2],'\t',t[3],'\t',att and id or df.job_skill[id],'\t',x,'\t',y)
      for _,line in ipairs(box.text) do f:write('\t',line.value) end
      f:write('\n')
      f:close()
      snap(t[2])
      delay=2
    elseif op=='lifecheck' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s))
      assert(t[2]:match('^[%w_]+$'))
      local function data(box)
        local lines={}
        for i,k in ipairs(box.text) do lines[#lines+1]=k.value end
        return table.concat(lines,'|')
      end
      if t[3] then
        local g,e=df.global.gps,df.global.enabler
        local w,h=dfhack.screen.getWindowSize()
        local x,y=tonumber(t[3]),tonumber(t[4])
        assert(x>0 and y>0 and x<w and y<h)
        local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
        local tracking,focus=e.tracking_on,e.mouse_focus
        aim(x*g.tile_pixel_x+3,y*g.tile_pixel_y+3)
        e.mouse_focus=true
        s:render(dfhack.getTickCount())
        g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
        e.tracking_on,e.mouse_focus=tracking,focus
      end
      snap(t[2])
      if s.mode==4 then
        local f=report_file('origins')
        local y=tonumber(t[4])
        local id=s.valid_civ_id[(y-15)//3+s.scroll_position_civ_id]
        f:write(t[2],'\t',y,'\t',id,'\t',s.civ_desc_id,'\t',data(s.civ_desc),'\n')
        f:close()
        return
      end
      local a=s.csheet[s.active_sheet_index]
      assert(a.sub_mode==9)
      local r=df.global.world.raws.creatures.all[a.race]
      local sex=r.caste[a.caste].sex
      local f=report_file('backgrounds')
      f:write(t[2],'\t',r.creature_id,'\t',sex,'\t',a.active_column,'\t',a.start_site_id,
              '\t',df.profession[a.background_unit] or a.background_unit,'\t',a.scroll_bo,
              '\t',a.worship_hfid,'\t',a.worship_enid,'\t',a.worship_strength,
              '\t',data(a.background_text),'\t',data(a.background_desc),'\n')
      f:close()
      -- When requested, exercise all strengths on a real force as soon
      -- as its native tooltip is found. Some towns offer no worship.
      if opened.watch_force and t[2]:match('^lore%d+x%d+$') and a.worship_hfid>=0 then
        local pervades=string.char(245,224,244,173,168,167,235,162,160,165,226)
        if data(a.background_desc):find(pervades,1,true) then
          opened.watch_force=nil
          log('selected force from '..t[2]..' id '..a.worship_hfid)
          local _,h=dfhack.screen.getWindowSize()
          local steps={'lifecheck chosen'}
          for i=1,8 do
            steps[#steps+1]='click '..(i<=4 and 4 or 18)..' '..(h-7)
            steps[#steps+1]='wait 8'
            if i>=4 then steps[#steps+1]='lifecheck zeal'..(i-4) end
          end
          for i=#steps,1,-1 do table.insert(seq,idx+1,steps[i]) end
        end
      end
      if t[2]=='roles' then
        local fo=report_file('occupations')
        for k,job in ipairs(a.background_option_unit) do
          fo:write(k,'\t',a.background_option[k],'\t',df.profession[job] or job,
                   '\t',a.background_option_squad_epp_id[k],'\n')
        end
        fo:close()
      end
    elseif op=='wildcheck' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s))
      local _,h=dfhack.screen.getWindowSize()
      local count=#s.valid_subrace
      local function queue(list)
        for i=#list,1,-1 do table.insert(seq,idx+1,list[i]) end
      end
      if t[2]=='civ' then
        if s.mode~=4 and retries<45 then
          retries=retries+1
          idx=idx-1
          delay=6
          return
        end
        retries=0
        assert(s.mode==4 and #s.valid_civ_id>0)
        -- The subrace list and the origin page have the same focus
        -- string. Draw the new page before sampling the unhovered grid.
        s:render(dfhack.getTickCount())
        snap('civ0')
        return
      end
      if t[2]=='emptycard' then
        -- Recreate a preselected tooltip id on an empty civilization
        -- page. No character, origin selection or world data is changed.
        assert(s.mode==4 and #s.valid_civ_id>1 and s.valid_civ_id[0]>=0)
        assert(#s.civ_desc.text==0)
        s.civ_desc_id=s.valid_civ_id[0]
        delay=15
        return
      end
      if t[2]=='jobs' or t[2]=='change' then
        assert(s.mode==5)
        local a=s.csheet[s.active_sheet_index]
        assert(a.sub_mode==9 and a.active_column==1)
        if t[2]=='jobs' then
          a.scroll_bo=0
          delay=10
          return
        end
        assert(a.scroll_bo==0)
        for i,k in ipairs(a.background_option_unit) do
          local y=26+3*i
          assert(y<h-7)
          if k~=a.background_unit then
            local f=report_file('jobChange')
            f:write(i,'\t',y,'\t',df.profession[a.background_unit],'\t',df.profession[k],'\n')
            f:close()
            queue({'click 5 '..y,'wait 16'})
            return
          end
        end
        error('No different occupation found')
      end
      if t[2]=='badge' then
        assert(s.mode==5 and t[3]:match('^[%w_]+$'))
        local a=s.csheet[s.active_sheet_index]
        local r=df.global.world.raws.creatures.all[a.race]
        local c=r.caste[a.caste]
        local marker={}
        for x=53,102 do
          local p=dfhack.screen.readTile(x,10,false)
          if p and (p.ch==11 or p.ch==12) then
            marker[#marker+1]=x..':'..p.ch..':'..p.fg..':'..p.bg
          end
        end
        local f=report_file('wildBadges')
        f:write(t[3],'\t',r.creature_id,'\t',c.sex,'\t',c.caste_name[0],'\t',a.sub_mode,
                '\t',table.concat(marker,','),'\n')
        f:close()
        return
      end
      if t[2]=='open' then
        assert(s.mode==1 and s.chosen_destiny==2)
        local row
        for i,k in ipairs(s.valid_race) do if k==-1 then row=13+3*i end end
        assert(row and row<h-3)
        queue({'click 12 '..row,'wait 14'})
        return
      end
      assert(s.mode==2)
      if t[2]=='choose' then
        local seats=math.floor((h-20)/3)+1
        for i,k in ipairs(s.valid_subrace) do
          if df.global.world.raws.creatures.all[k].creature_id==t[3] then
            queue({'wildcheck page '..math.max(0,math.min(i,count-seats)),'wildcheck pick '..i})
            return
          end
        end
        error('Species is not available in the test world: '..t[3])
      end
      if t[2]=='all' then
        local seats=math.floor((h-20)/3)+1
        assert(seats>=8 and count>0 and count<=1024)
        local list={}
        for i=0,count-1 do
          if i%seats==0 then
            list[#list+1]='wildcheck page '..math.max(0,math.min(i,count-seats))
          end
          list[#list+1]='wildcheck pick '..i
        end
        queue(list)
        return
      end
      local i=tonumber(t[3])
      assert(i>=0 and i<count)
      if t[2]=='page' then
        s.scroll_position_subrace=i
        delay=9
        return
      end
      -- Native drawing clamps its offset without changing this field.
      -- Set the final page start explicitly and verify the picked race.
      local y=13+3*(i-s.scroll_position_subrace)
      assert(y>=13 and y<h-3,'Species row outside viewport '..i..' '..y)
      if t[2]=='pick' then
        queue({'click 12 '..y,'wait 10','wildcheck capture '..i})
        return
      end
      assert(t[2]=='capture')
      local g,e=df.global.gps,df.global.enabler
      local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
      local tracking,focus=e.tracking_on,e.mouse_focus
      aim(12*g.tile_pixel_x+3,y*g.tile_pixel_y+3)
      e.tracking_on=1
      e.mouse_focus=true
      s:render(dfhack.getTickCount())
      g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
      e.tracking_on,e.mouse_focus=tracking,focus
      local race=s.valid_subrace[i]
      local r=df.global.world.raws.creatures.all[race]
      local desc={}
      for _,line in ipairs(s.race_desc.text) do desc[#desc+1]=line.value end
      snap('species'..i)
      local f=report_file('wild')
      f:write(i,'\t',count,'\t',y,'\t',s.selected_subrace,'\t',race,'\t',s.race_desc_index,
              '\t',r.creature_id,'\t',r.name[0],'\t',r.name[1],'\t',table.concat(desc,'|'),'\n')
      f:close()
    elseif op=='pickhero' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and t[2]:match('^[A-Z_]+$'))
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s) and s.mode==1)
      local _,h=dfhack.screen.getWindowSize()
      local found
      for i,k in ipairs(s.valid_race) do
        if k>=0 and df.global.world.raws.creatures.all[k].creature_id==t[2] then found=i break end
      end
      if not found or (t[3]=='check' and s.selected_race~=found) then
        log('ERROR test race missing or not selected: '..t[2])
        dfhack.run_command('die')
        return
      end
      if t[3]=='check' then
        log('verified race '..t[2]..' slot '..found)
        return
      end
      local y=13+3*(found-s.scroll_position_race)
      if y<13 or y>=h-4 then
        log('ERROR race outside test grid: '..t[2])
        dfhack.run_command('die')
        return
      end
      table.insert(seq,idx+1,'pickhero '..t[2]..' check')
      table.insert(seq,idx+1,'wait 8')
      table.insert(seq,idx+1,'click 12 '..y)
    elseif op=='lifecareers' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s) and s.mode==5)
      local a=s.csheet[s.active_sheet_index]
      assert(a.sub_mode==9 and a.active_column==1)
      local count=#a.background_option_unit
      local _,h=dfhack.screen.getWindowSize()
      local slots=math.floor((h-33)/3)+1
      assert(count>0 and count<=256 and slots>0)
      if t[2]=='page' then
        local offset=tonumber(t[3])
        assert(offset>=0 and offset<=math.max(0,count-slots))
        a.scroll_bo=offset
        delay=8
        return
      end
      assert(t[2]=='all')
      local list={}
      for i=0,count-1 do
        local offset=math.max(0,math.min(math.floor(i/slots)*slots,count-slots))
        if i%slots==0 then list[#list+1]='lifecareers page '..offset end
        local y=26+3*(i-offset)
        assert(y<=h-7)
        list[#list+1]='click 5 '..y
        list[#list+1]='wait 8'
        list[#list+1]='lifecheck profession'..i
      end
      for i=#list,1,-1 do table.insert(seq,idx+1,list[i]) end
    elseif op=='lifelist' then
      -- A world continues to develop when it is loaded. Enumerate the
      -- current sites and religions, including the last partial page.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s))
      if t[2]=='origins' then
        assert(s.mode==4 and #s.valid_civ_id>0)
        local _,h=dfhack.screen.getWindowSize()
        local last=math.min(#s.valid_civ_id-1,math.floor((h-21)/3))
        for i=last,0,-1 do
          table.insert(seq,idx+1,'lifecheck origin'..i..' 5 '..(15+3*i))
        end
        return
      end
      local a=s.csheet[s.active_sheet_index]
      assert(a.sub_mode==9)
      local _,h=dfhack.screen.getWindowSize()
      local home=a.active_column==0
      assert(home or a.active_column==2)
      local count=home and #a.goodsite or #a.religious_practice_option
      if t[2]=='page' then
        local offset=tonumber(t[3])
        assert(offset>=0 and offset<count)
        if home then a.scroll_st=offset else a.scroll_rp=offset end
        table.insert(seq,idx+1,'lifelist verify '..offset)
        delay=8
        return
      end
      if t[2]=='verify' then
        local actual=home and a.scroll_st or a.scroll_rp
        assert(actual==tonumber(t[3]),'Unexpected page offset: '..actual..' instead of '..t[3])
        return
      end
      assert(t[2]==(home and 'homes' or 'faith'))
      if home and t[3]=='zeal' then opened.watch_force=true end
      -- At 67 rows the faith list has an extra choice on row 56.
      -- Its final page therefore scrolls one row less than at 66.
      local slots=math.floor((h-(home and 33 or 37))/3)+1
      assert(count>0 and count<=128 and slots>0)
      local steps={}
      local function add(line) steps[#steps+1]=line end
      local function click(x,y) add('click '..x..' '..y) add('wait 13') end
      local f=report_file('places')
      for i=0,count-1 do
        local offset=math.max(0,math.min(math.floor(i/slots)*slots,count-slots))
        if i%slots==0 then add('lifelist page '..offset) end
        local y=26+3*(i-offset)
        if home then
          f:write(i,'\tS\t',a.goodsite[i].id,'\t',y,'\n')
          click(4,y)
          add('lifecheck site'..i)
          add('lifecheck place'..i..' 4 '..y)
          click(25,23)
          add('lifecheck belief'..i)
          add('lifelist faith '..i)
          click(2,23)
        else
          local id=assert(tonumber(t[3]))
          f:write(id,'\tF\t',i,'\t',y,'\t',a.religious_practice_option[i],'\n')
          click(4,y)
          local tag=id..'x'..i
          add('lifecheck pray'..tag)
          add('lifecheck lore'..tag..' 4 '..y)
        end
      end
      f:close()
      for i=#steps,1,-1 do table.insert(seq,idx+1,steps[i]) end
    elseif op=='fields' or op=='game' or op=='world' or op=='gps' or op=='plot' or op=='itemschema' then
      assert(t[2]:match('^[%w_]+$'))
      if op=='itemschema' then
        -- A card may invalidate its description between two harness ticks.
        -- Record the grid and live metadata together on a laid-out frame.
        assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
        assert(dfhack.gui.matchFocusString('dwarfmode/ViewSheets/ITEM',dfhack.gui.getCurViewscreen(true)))
        local card=df.global.game.main_interface.view_sheets
        assert(card.open and #card.viewing_itid==1 and t[3]=='view_sheets' and t[4]:match('^image%d%d$'))
        local id=card.viewing_itid[0]
        if opened.card_id then assert(opened.card_id==id) end
        if card.description_width==0 or #card.description.text==0 then
          opened.card_id=id
          retries=retries+1
          -- Use different intervals to avoid sampling the same redraw phase.
          if retries==1 or retries%12==0 then
            log('stock item refresh '..id..' '..retries..' '..card.description_width..' '..#card.description.text)
          end
          if retries>60 then
            opened.card_id=nil;retries=0
            snap(t[4]..'error')
            error('item description did not become available')
          end
          idx=idx-1;delay=1+retries%5
          return
        end
        assert(card.description_width==54)
        retries=0
        opened.card_id=nil
        snap(t[4])
        t[4]=nil
        op='game'
      end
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
    elseif op=='farmmeta' then
      -- World 91. A citizen or pet can be in front of the completed plot.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and opened.farm_test)
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',scr))
      local b=assert(df.building.find(tonumber(t[2])))
      assert(b:getType()==df.building_type.FarmPlot and b.x1==91 and b.x2==91)
      assert(b.y1==122 and b.y2==123 and b.z==180)
      local a=assert(clearPlots[3])
      local function occupied(p)
        for _,u in ipairs(df.global.world.units.active) do
          if u.pos.x==p.x and u.pos.y==p.y and u.pos.z==p.z then return true end
        end
      end
      for dy=0,1 do
        for dx=1,2 do
          local p=aim(a.px+16-48*dx,a.py+16+48*dy)
          if b:getBuildStage()==b:getMaxBuildStage() and p and p.z==b.z
              and p.x>=b.x1 and p.x<=b.x2 and p.y>=b.y1 and p.y<=b.y2 and not occupied(p) then
            if not df.global.pause_state then
              gui.simulateInput(scr,'D_PAUSE')
              idx=idx-1;delay=6
              return
            end
            retries=0
            gui.simulateInput(scr,'_MOUSE_L')
            assert(df.global.game.main_interface.view_sheets.viewing_bldid==b.id)
            return
          end
        end
      end
      assert(not df.global.pause_state and retries<200,'waiting for the farm or its occupants')
      idx=idx-1;delay=14;retries=retries+1
    elseif op=='farmrecord' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local v=df.global.game.main_interface.view_sheets
      local b=assert(df.building.find(v.viewing_bldid))
      assert(v.open and b:getType()==df.building_type.FarmPlot)
      local f=report_file(t[2])
      f:write(t[3],'\t',b.id,'\t',b:getBuildStage(),'\t',b:getMaxBuildStage(),'\t',
              b.current_fertilization,'\t',b.max_fertilization)
      for j=0,3 do
        local id=b.plant_id[j]
        local raw=id>=0 and df.global.world.raws.plants.all[id]
        f:write('\t',raw and raw.id or '-','\t',raw and raw.name_plural or '-')
      end
      for i,x in pairs(b.farm_flags) do
        if x==true then f:write('\t',tostring(i)) end
      end
      f:write('\n')
      f:close()
    elseif op=='farmratio' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(opened.farm_test)
      local v=df.global.game.main_interface.view_sheets
      local b=assert(df.building.find(v.viewing_bldid))
      assert(v.open and b:getType()==df.building_type.FarmPlot and b.id==1)
      if t[2]=='restore' then
        local values=assert(opened.fertilizerBaseline)
        b.current_fertilization,b.max_fertilization=values[1],values[2]
        opened.fertilizerBaseline=nil
      else
        local n,m=tonumber(t[2]),tonumber(t[3])
        assert(n>=0 and m>=n and m<=125)
        if not opened.fertilizerBaseline then
          assert(b.current_fertilization==0 and b.max_fertilization==1)
          opened.fertilizerBaseline={b.current_fertilization,b.max_fertilization}
        end
        b.current_fertilization,b.max_fertilization=n,m
        assert(b.current_fertilization==n and b.max_fertilization==m)
      end
    elseif op=='farmseeds' then
      -- Explicit food and fibre test stocks in a paused disposable copy.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(not opened.farm_test)
      opened.farm_test=true
      local who=assert(dfhack.units.getCitizens()[1])
      local f=report_file(t[2])
      local function stock(token,n)
        local mat=assert(dfhack.matinfo.find('PLANT:'..token..':SEED'),token)
        for i=1,n do
          local created=dfhack.items.createItem(who,df.item_type.SEEDS,-1,mat.type,mat.index,false)
          assert(#created==1)
          local it=created[1]
          f:write(token,'\t',it.id,'\t',dfhack.items.getDescription(it,0),'\n')
        end
      end
      stock('WHITE_MILLET',4)
      stock('REED_ROPE',3)
      stock('BLUEBERRY',2)
      f:close()
    elseif op=='gemsample' then
      -- Paused QA save. Test all shapes on temporary items in memory only.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(not opened.gem_test and (t[3]=='series' or t[3]=='shape' or t[3]=='pile'))
      opened.gem_test={}
      local who=assert(dfhack.units.getCitizens()[1])
      local f=report_file(t[2])
      local cuts=report_file(t[2]..'Cuts')
      local shapes=df.global.world.raws.descriptors.shapes
      local function stock(token)
        local mat=assert(dfhack.matinfo.find(token),token)
        for _,kind in ipairs{'ROUGH','SMALLGEM','GEM'} do
          local created=dfhack.items.createItem(who,df.item_type[kind],-1,mat.type,mat.index,false)
          assert(#created==1)
          local it=created[1]
          local idx=math.floor(#opened.gem_test/3)
          if kind~='ROUGH' then
            local old=it.shape
            for i=13,34 do
              assert(shapes[i])
              it.shape=i
              cuts:write(token,'\t',kind,'\t',i,'\t',dfhack.items.getDescription(it,0),'\n')
            end
            it.shape=old
            -- One loose ruby has a material but no specific cut.
            if t[3]=='shape' and not (kind=='SMALLGEM' and idx==0) then
              it.shape=({13,20,16,24,26,31,15,22,32})[idx+1]
            end
            if t[3]=='series' then it.shape=13+idx%22 end
          end
          if kind=='GEM' then it.quality=idx%6 end
          if t[3]=='pile' and kind~='GEM' then
            it.stack_size=({2,5,1,3,1,7})[idx+1]
            if kind=='SMALLGEM' then it.shape=({13,20,16,24,26,31})[idx+1] end
          end
          opened.gem_test[#opened.gem_test+1]=it.id
          f:write(token,'\t',kind,'\t',it.id,'\t',it:getStackSize(),'\t',it:getQuality(),'\t',
            dfhack.items.getDescription(it,0),'\t',dfhack.items.getDescription(it,0,true),'\t',
            dfhack.items.getReadableDescription(it),'\n')
        end
      end
      if t[3]=='pile' then
        for _,id in ipairs{'INORGANIC:RUBY','INORGANIC:RUBY','INORGANIC:SPINEL_RED','INORGANIC:SPINEL_RED','GLASS_CLEAR','GLASS_CLEAR'} do stock(id) end
      elseif t[3]=='series' then
        for _,rock in ipairs(df.global.world.raws.inorganics.all) do
          if rock.material.gem_name1~='' then stock('INORGANIC:'..rock.id) end
        end
      else
        for _,token in ipairs{'RUBY','SPINEL_RED','QUARTZ_ROSE','LACE AGATE','EMERALD','TURQUOISE'} do
          stock('INORGANIC:'..token)
        end
      end
      if t[3]~='pile' then
        for _,m in ipairs{'GLASS_GREEN','GLASS_CLEAR','GLASS_CRYSTAL'} do stock(m) end
      end
      f:close()
      cuts:close()
    elseif op=='gemtab' then
      assert(opened.gem_test and os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      local m=df.global.game.main_interface.stocks
      assert(m.open)
      local found
      for i,n in ipairs(m.filtered_type_list) do
        if df.item_type[n]==t[2] then found=i break end
      end
      m.scroll_position_type=assert(found)
    elseif op=='gemrows' then
      assert(opened.gem_test and os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      local m=df.global.game.main_interface.stocks
      assert(m.open and df.item_type[m.current_type]==t[3])
      local target=tonumber(t[4])
      if t[5] then
        local w=dfhack.screen.getWindowSize()
        local x=w//3-3
        local function stamp()
          local data={}
          for y=10,28,3 do
            for col=x,x+49 do
              local p=dfhack.screen.readTile(col,y,false)
              data[#data+1]=p and p.ch or 0
            end
          end
          return table.concat(data,',')
        end
        local page=opened.gem_page
        if not page then
          opened.gem_page={tag=t[2],prev=m.scroll_position_item~=target and stamp(),tries=0}
          m.scroll_position_item=target
          idx=idx-1
          delay=9
          return
        end
        assert(page.tag==t[2] and m.scroll_position_item==target)
        if page.prev and page.prev==stamp() then
          page.tries=page.tries+1
          assert(page.tries<24,'stock page stayed unchanged')
          idx=idx-1
          delay=4
          return
        end
        opened.gem_page=nil
        snap(t[5])
      else
        m.scroll_position_item=target
      end
      local f=report_file(t[2])
      local k=0
      for i,count in ipairs(m.current_type_a_amount) do
        assert(count==1)
        local it=m.current_type_i_list[k]
        f:write(i,'\t',count,'\t',m.current_type_a_expanded[i] and 1 or 0,'\t',it.id,'\n')
        k=k+1
      end
      f:close()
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
    elseif op=='bagslot' or op=='bagaction' or op=='gather' or op=='qainspectunit' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local mi=df.global.game.main_interface
      local inv=mi.adventure.inventory
      local ground=mi.adventure.option_list
      local scr=dfhack.gui.getCurViewscreen(true)
      local w,h=dfhack.screen.getWindowSize()
      local max=math.floor((h-32)/3)
      local click
      if op=='qainspectunit' then
        assert(ground.open and ground.context==7 and not ground.doing_pickup_amount)
        local choices=ground.option
        for i,v in ipairs(choices) do
          if df.adventure_option_view_unitst:is_instance(v) then
            click={math.floor(w/2)-23,h-8-3*(math.min(#choices,max)-1-i+ground.scroll_position)}
            break
          end
        end
      elseif op=='gather' then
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
          put='adventure_environment_place_in_it_containerst',wear='adventure_option_wear_itemst',
          consume='adventure_option_eat_drink_itemst'}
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
      if (op=='bagaction' or op=='gather') and t[3]=='trace' then delay=1 end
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
    elseif op=='gearwalk' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local s=dfhack.gui.getCurViewscreen(true)
      assert(df.viewscreen_setupadventurest:is_instance(s) and s.mode==5)
      local a=s.csheet[s.active_sheet_index]
      assert(a.sub_mode==10 and (a.item_filter=='' or t[2]=='matches' or t[2]=='query'))
      local w,h=dfhack.screen.getWindowSize()
      local slots=math.floor((h-28)/3)
      assert(slots>=8 and w>=138)
      local race=df.global.world.raws.creatures.all[a.race].creature_id
      local function count()
        local n=0
        for k=0,#a.s_item-1 do n=n+#a.s_item[k] end
        return n
      end
      local function frame_stamp()
        local visible={}
        for y=22,22+3*(slots-1),3 do
          for x=math.floor(w/2)+22,w-11 do
            local p=dfhack.screen.readTile(x,y,false)
            visible[#visible+1]=string.char((p and p.ch or 0)%256)
          end
        end
        return table.concat(visible)
      end
      if t[2]=='open' or t[2]=='close' then
        if t[2]=='open' then
          opened.gear_frame=frame_stamp()
          opened.gear_position=a.current_category..'_'..a.scroll_position_category_item
          opened.gear_retry=0
        end
        local f=report_file('gearState')
        f:write(t[2],'\t',race,'\t',a.start_site_id,'\t',a.eqpet_points,'\t',count(),'\t',w,'\t',h,'\n')
        f:close()
        return
      end
      if t[2]=='query' then
        -- DF updates the result vector before repainting the search field.
        -- Wait for the short query itself, even if the two result sets match.
        local tag=assert(t[3]:match('^[%w_]+$'))
        local first=math.floor(w/2)+17
        local query=a.item_filter
        assert(first+#query<w-2)
        local shown=true
        for i=0,#query do
          local pen=dfhack.screen.readTile(first+i,19,false)
          local code=(pen and pen.ch or 0)%256
          if i<#query then
            if code~=query:byte(i+1) then shown=false end
          elseif code~=0 and code~=32 and code~=95 then shown=false end
        end
        if not shown then
          opened.query_retries=(opened.query_retries or 0)+1
          assert(opened.query_retries<=30,'stale equipment search '..tag)
          if opened.query_retries==1 then log('waiting for search '..tag) end
          delay=5
          idx=idx-1
          return
        end
        opened.query_retries=0
        snap(tag)
        return
      end
      if t[2]=='matches' then
        local f=report_file('gearMatches')
        f:write(t[3],'\tP\t',a.item_filter,'\t',a.current_category,'\t',a.scroll_position_category_item,'\n')
        for _,k in ipairs(s.item_tab_order) do
          if k>=0 and k<#a.etl.list then
            for j,item in ipairs(a.etl.list[k]) do
              if item.on~=0 then f:write(t[3],'\tI\t',k,'\t',j,'\n') end
            end
          end
        end
        f:close()
        snap(t[3])
        return
      end
      if t[2]=='capture' then
        local k,start=tonumber(t[3]),tonumber(t[4])
        assert(a.current_category==k and a.scroll_position_category_item==start)
        -- The original supplies test uses a fixed twelve-row stride
        -- and the m prefix at both resolutions.
        assert(not t[5] or t[5]=='m')
        local tag=(t[5] or 'offer')..k..'_'..start
        -- A changed scroll index can precede the next displayed frame.
        -- Wait for the new contents without discarding legitimate repeats.
        local frame=frame_stamp()
        local pos=k..'_'..start
        if opened.gear_position~=pos and opened.gear_frame==frame and (opened.gear_retry or 0)<30 then
          opened.gear_retry=(opened.gear_retry or 0)+1
          if opened.gear_retry==1 then log('waiting for page '..tag) end
          delay=5
          idx=idx-1
          return
        end
        if opened.gear_retry and opened.gear_retry>0 then
          log('page '..tag..' retried '..opened.gear_retry..' times')
        end
        opened.gear_retry,opened.gear_frame,opened.gear_position=0,frame,pos
        local report=report_file('gearPages')
        report:write(tag,'\t',k,'\t',start,'\t',#a.etl.list[k],'\t',slots,'\n')
        report:close()
        -- Text snapshots omit control characters, including the two
        -- sex symbols after fish names. Save those cells separately.
        for j=start,math.min(start+slots,#a.etl.list[k])-1 do
          local item=a.etl.list[k][j]
          if df.item_type[item.item_type]=='FISH' then
            local raw=df.global.world.raws.creatures.all[item.mattype]
            local sex=raw.caste[item.matindex].sex
            local y=22+3*(j-start)
            local marks={}
            for x=math.floor(w/2)+22,w-20 do
              local pen=dfhack.screen.readTile(x,y,false)
              if pen and (pen.ch==11 or pen.ch==12) then
                marks[#marks+1]=x..':'..pen.ch
              end
            end
            local fish=report_file('gearMarks')
            fish:write(tag,'\t',k,'\t',j,'\t',raw.creature_id,'\t',sex,'\t',table.concat(marks,','),'\n')
            fish:close()
          end
        end
        snap(tag)
        delay=1
        return
      end
      local steps={}
      local selected={}
      local fixed=t[2]=='supplies12'
      local tabs={}
      for _,k in ipairs(s.item_tab_order) do tabs[#tabs+1]=k end
      -- collect_pack reads blocks of 12 in numeric category order.
      if fixed then
        assert(slots>=12)
        table.sort(tabs)
      end
      for _,k in ipairs(tabs) do
        if k>=0 and k<#a.etl.list and #a.etl.list[k]>0 then
          assert(not selected[k])
          selected[k]=true
          local n=#a.etl.list[k]
          for start=0,n-1,fixed and 12 or slots do
            local target=false
            if t[2]=='targets' and (k==3 or k==20) then
              for j=start,math.min(start+slots,n)-1 do
                local v=a.etl.list[k][j]
                if k==3 then
                  local info=dfhack.matinfo.decode(v.mattype,v.matindex)
                  local name=info and info:getToken()
                  target=target or name=='AMBER' or name=='CORAL'
                elseif v.item_subtype>=0 then
                  local def=dfhack.items.getSubtypeDef(v.item_type,v.item_subtype)
                  target=target or (def and def.id:match('^ITEM_PANTS_SKIRT'))
                end
                if target then break end
              end
            end
            if fixed or target or t[2]=='all' or (t[2]=='edges' and (start==0 or start+slots>=n)) or tonumber(t[2])==k then
              steps[#steps+1]='supplypos '..k..' '..start..' 0'
              steps[#steps+1]='wait 12'
              steps[#steps+1]='gearwalk capture '..k..' '..start..(fixed and ' m' or '')
            end
          end
        end
      end
      assert(#steps>0)
      for i=#steps,1,-1 do table.insert(seq,idx+1,steps[i]) end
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
    elseif op=='fortmarks' then
      local m=df.global.game.main_interface.hotkey
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and m.open)
      assert(not m.entering_name and m.confirming_slot<0)
      local pos=tonumber(t[2])
      assert(pos>=0 and pos+7<=#df.global.plotinfo.main.hotkeys)
      m.scroll_position=pos
    elseif op=='opttree' then
      local a=df.global.game.main_interface.arena_tree
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and a.open)
      if t[2]=='age' then
        local n=tonumber(t[3])
        assert(n>0 and n<=500)
        a.age=n
      elseif t[2]=='page' then
        local i=tonumber(t[3])
        assert(i>=0 and i<#a.tree_types_filtered)
        a.scroll_position_tree=i
      else
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',a.scroll_position_tree,'\t',a.age,'\t',a.selected_tree.id,'\t',#a.tree_types_filtered,'\t',a.filter,'\n')
        for i,k in ipairs(a.tree_types_filtered) do
          f:write(t[3],'\tR\t',i,'\t',k.index,'\t',k.id,'\t',k.name,'\n')
        end
        f:close()
      end
    elseif op=='optunitscan' then
      local a=df.global.game.main_interface.arena_unit
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and a.open and a.context==0 and a.filter=='')
      local w,h=dfhack.screen.getWindowSize()
      local slots=1+(h-23)//3
      local count=#a.races_filtered
      assert(slots>=15 and count>=slots and count==#a.castes_filtered)
      local state=seq.arena_species
      if not state then
        state={index=0,retries=0}
        seq.arena_species=state
        a.scroll_position_creature=0
        delay=8
        idx=idx-1
        return
      end
      assert(a.scroll_position_creature==state.index)
      local rows={}
      for n=0,slots-1 do
        local letters={}
        local gender,position=-1,-1
        for x=13,math.min(w-34,90) do
          local p=dfhack.screen.readTile(x,16+3*n,false)
          local ch=p and p.ch or 0
          if ch==11 or ch==12 then
            assert(gender==-1)
            gender,position=ch,x-13
          end
          letters[#letters+1]=string.char(ch>=32 and ch<=255 and ch or 32)
        end
        local line=table.concat(letters):gsub(' +$','')
        rows[#rows+1]=table.concat({line,gender,position},'\t')
      end
      local stamp=table.concat(rows,'|')
      if stamp==state.last then
        state.retries=state.retries+1
        assert(state.retries<=64,'stale creature page')
        delay=4
        idx=idx-1
        return
      end
      local f=report_file('creatureRows')
      for i,s in ipairs(rows) do f:write(state.index+i-1,'\t',s,'\n') end
      f:close()
      if state.index+slots>=count then
        log('arena creatures '..count)
        seq.arena_species=nil
        a.scroll_position_creature=0
        return
      end
      state.index=math.min(state.index+slots,count-slots)
      state.last=stamp
      state.retries=0
      a.scroll_position_creature=state.index
      delay=6
      idx=idx-1
    elseif op=='optcreature' then
      local a=df.global.game.main_interface.arena_unit
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and a.open)
      if t[2]=='page' then
        local i=tonumber(t[3])
        assert(i>=0 and i<#a.races_filtered)
        a.scroll_position_creature=i
      else
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',a.scroll_position_creature,'\t',a.race,'\t',a.caste,'\t',a.team,'\t',a.interaction,'\t',a.tame and 1 or 0,'\t',#a.races_filtered,'\t',a.filter,'\n')
        for i,k in ipairs(a.interactions) do f:write(t[3],'\tC\t',i,'\t',k.index,'\t',k.interaction_id,'\t',k.arena_name,'\n') end
        f:close()
      end
    elseif op=='arenaobs' then
      -- Read the tile under the native arena brush. Only the regular click
      -- command can change water levels. Do not write to the terrain here.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/DWARF_ARENA/Paint',scr))
      local mode=assert(table.concat(dfhack.gui.getFocusStrings(scr),'|'):match('/(ARENA_%u+_PAINT)'))
      local p=assert(dfhack.gui.getMousePos())
      local b=assert(dfhack.maps.getTileBlock(p))
      local x,y=p.x%16,p.y%16
      local d=b.designation[x][y]
      local f=report_file(t[2])
      f:write(t[3],'\t',p.x,'\t',p.y,'\t',p.z,'\t',df.tiletype[b.tiletype[x][y]],'\t',d.flow_size,
          '\t',d.flow_size==0 and 'dry' or d.liquid_type and 'magma' or 'water',
          '\t',tostring(df.global.pause_state),'\t',mode,'\n')
      f:close()
    elseif op=='optenvwait' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.game.main_interface.arena_weather.open)
      local index=tonumber(t[2])
      local x=({5,26,46})[1+index//13]
      local tile=dfhack.screen.readTile(x,11+index%13,false)
      if not tile or tile.fg~=2 or tile.bg~=0 or not tile.bold then
        retries=retries+1
        if retries>70 then error('stale weather cell '..index) end
        idx=idx-1
        delay=6
      else
        retries=0
      end
    elseif op=='optenv' then
      local a=df.global.world.arena
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.game.main_interface.arena_weather.open)
      local f=report_file(t[2])
      f:write(t[3],'\t',a.temperature,'\t',a.time)
      for _,x in ipairs({5,26,46}) do
        for y=11,23 do
          local p=dfhack.screen.readTile(x,y,false)
          f:write('\t',p.fg,',',p.bg,',',p.bold and 1 or 0)
        end
      end
      f:write('\n')
      f:close()
    elseif op=='optfocus' then
      local a=df.global.game.main_interface.arena_unit
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and a.open and a.context==0)
      if not a.editing_filter then
        df.global.gps.mouse_x=15
        df.global.gps.mouse_y=13
        df.global.enabler.tracking_on=1
        gui.simulateInput(dfhack.gui.getCurViewscreen(true),'_MOUSE_L')
        delay=8
      end
    elseif op=='optfilter' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local mi=df.global.game.main_interface
      local a=t[2]=='tree' and mi.arena_tree or mi.arena_unit
      assert(a.open and a.editing_filter)
      local letters={}
      for i=3,#t do letters[#letters+1]=string.char(tonumber(t[i])) end
      a.filter=table.concat(letters)..'X'
      gui.simulateInput(dfhack.gui.getCurViewscreen(true),assert(dfhack.screen.charToKey(0)))
    elseif op=='optdata' then
      local s=df.global.game.main_interface.settings
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and s.open)
      assert(dfhack.gui.matchFocusString('title/Settings',dfhack.gui.getCurViewscreen(true)))
      if t[2]=='scroll' then
        local n=tonumber(t[3])
        assert(s.current_mode==2 and n>=0 and n<#s.member)
        s.scroll_position_params=n
      else
        local f=report_file(t[2])
        f:write(t[3],'\tP\t',s.scroll_position_params,'\t',#s.member,'\t',s.current_mode,'\n')
        f:close()
      end
    elseif op=='optmark' or op=='optwait' then
      -- A settings scroll changes its index before the graphics catch up.
      local s=df.global.game.main_interface.settings
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and s.open)
      assert(dfhack.gui.matchFocusString('title/Settings',dfhack.gui.getCurViewscreen(true)))
      local glyphs={}
      for y=7,10,3 do
        for x=4,108 do
          local pen=dfhack.screen.readTile(x,y,false)
          local ch=pen and pen.ch or 0
          glyphs[#glyphs+1]=string.char(ch>=32 and ch<256 and ch or 32)
        end
      end
      local now=table.concat(glyphs)
      if op=='optmark' then
        seq.options_before=now
      elseif now==assert(seq.options_before) then
        retries=retries+1
        if retries>70 then error('stale settings page') end
        idx=idx-1
        delay=5
      else
        retries=0
        seq.options_before=nil
      end
    elseif op=='fortkeys' or op=='optkeys' then
      local s=df.global.game.main_interface.settings
      local cat=s.keybinding_selected_category
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and s.open and s.current_mode==3)
      assert(dfhack.gui.matchFocusString('title/Settings',dfhack.gui.getCurViewscreen(true)))
      assert((op=='fortkeys' and (cat==1 or cat==2)) or (op=='optkeys' and (cat==0 or cat==3)))
      local labels,keys,bindings=s.keybinding_name[cat],s.keybinding_key[cat],s.keybinding_binding_name[cat]
      assert(#labels==#keys and #labels==#bindings)
      if t[2]=='scroll' then
        local pos=tonumber(t[3])
        assert(pos>=0 and pos<#labels)
        s.keybinding_scroll_position_key=pos
      else
        local f=report_file(t[2])
        for i,k in ipairs(keys) do
          local label,binding=labels[i],bindings[i]
          f:write(i,'\t',k,'\t',df.interface_key[k] or '', '\t',label and label.value or '', '\t',binding and binding.value or '', '\n')
        end
        f:close()
      end
    elseif op=='fortalerts' then
      local s=df.global.game.main_interface.settings
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and s.open and s.current_mode==4)
      assert(dfhack.gui.matchFocusString('title/Settings',dfhack.gui.getCurViewscreen(true)))
      local f=report_file(t[2])
      if t[3]=='values' then
        local flags=df.global.d_init.announcements.flags
        for i=0,df.announcement_type._last_item do
          f:write(i,'\t',df.announcement_type[i] or '-', '\t',flags[i].whole,'\n')
        end
      else
        local list=assert(dfhack.gui.getWidget(s.container_widget,0,4,0,1))
        for i,row in ipairs(dfhack.gui.getWidgetChildren(list)) do
          if row.flag.whole==7 then
            local label=assert(dfhack.gui.getWidget(row,0))
            assert(df.widget_text:is_instance(label))
            f:write(i-1,'\t',label.rect.x1,'\t',label.rect.y1,'\t',label.str,'\n')
          end
        end
      end
      f:close()
    elseif op=='fortplacement' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode())
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/Building',scr))
      local b=df.global.buildreq
      local plate=b.building_type==df.building_type.Trap and b.building_subtype==df.trap_type.PressurePlate
      if t[2]=='scroll' then
        local pos=tonumber(t[3])
        assert(plate and b.plate_info.flags.units and pos>=0 and pos+15<=#b.trigger_race_example)
        b.scroll_position_race=pos
      else
        local f=report_file(t[2])
        if t[3]=='examples' then
          assert(plate and #b.trigger_race_example==#b.trigger_race_size)
          for i,id in ipairs(b.trigger_race_example) do
            local raw=id>=0 and df.global.world.raws.creatures.all[id]
            f:write(i,'\t',id,'\t',b.trigger_race_size[i],'\t',raw and raw.name[0] or '', '\n')
          end
        else
          local function output(k,v) f:write(k,'\t',tostring(v),'\n') end
          for _,k in ipairs({'building_type','building_subtype','stage','direction','speed','total_sq',
                  'req_index','use_closest_material','use_last_material','build_after_placement'}) do
            output(k,b[k])
          end
          if plate then
            local p=b.plate_info
            for _,k in ipairs({'units','water','magma','citizens','resets','track'}) do output(k,p.flags[k]) end
            for _,k in ipairs({'unit_min','unit_max','water_min','water_max','magma_min','magma_max','track_min','track_max'}) do
              output(k,p[k])
            end
          end
          for i,s in ipairs(b.errors) do output('error'..i,s.value) end
          for i,s in ipairs(b.warnings) do output('warning'..i,s.value) end
        end
        f:close()
      end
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
    elseif op=='fortfurniture' then
      -- Loose items only. Their selection, placement and removal use the
      -- ordinary UI and jobs in a paused, disposable copy of world 91.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',dfhack.gui.getCurViewscreen(true)))
      assert(#clearPlots==4 and not opened.furniture_set)
      opened.furniture_set=true
      local who=assert(dfhack.units.getCitizens()[1])
      local f=report_file(t[2])
      local function make(source,items,quality)
        local mat=assert(dfhack.matinfo.find(source))
        for _,id in ipairs(items) do
          local kind,sub=df.item_type[id],-1
          if id:match('^ITEM_TOOL_') then
            kind=df.item_type.TOOL
            for n,def in ipairs(df.global.world.raws.itemdefs.tools) do
              if def.id==id then sub=n break end
            end
            assert(sub>=0,id)
          end
          local added=dfhack.items.createItem(who,assert(kind,id),sub,mat.type,mat.index,false)
          assert(#added==1,id)
          local it=added[1]
          if quality then
            assert(id=='TRAPPARTS' and quality>=0 and quality<=5)
            it.quality=quality
            assert(it:getQuality()==quality)
          end
          f:write(id,'\t',source,'\t',it.id,'\t',it:getType(),'\t',it:getSubtype(),'\t',dfhack.items.getDescription(it,0),'\n')
        end
      end
      if t[3]=='gallery' then
        local group={}
        for i=1,42 do group[i]='STATUE' end
        make('INORGANIC:GRANITE',group)
      elseif t[3]=='materials' then
        make('INORGANIC:GRANITE',{'BOULDER','BLOCKS'})
        make('INORGANIC:IRON',{'BAR'})
        make('INORGANIC:COPPER',{'BAR'})
        make('INORGANIC:GOLD',{'BAR'})
        make('INORGANIC:RUBY',{'ROUGH','SMALLGEM'})
      elseif t[3]=='oak' then
        -- World 91 already has three ropes. Offer an iron chain in the
        -- same picker so this plan exercises the second choice.
        make('INORGANIC:IRON',{'CHAIN'})
        make('PLANT_MAT:OAK:WOOD',{'BOX','CABINET','TABLE'})
      else
        local other=t[3]=='pedestal'
        assert(other or t[3]=='standard' or t[3]=='mixed' or t[3]=='showroom' or t[3]=='gears')
        local stone={'TABLE','BOX','CABINET','COFFIN','SLAB','STATUE','WEAPONRACK','ARMORSTAND',
                     'TRACTION_BENCH','FLOODGATE','GRATE'}
        local wood={'BED','ITEM_TOOL_BOOKCASE',other and 'ITEM_TOOL_PEDESTAL' or 'ITEM_TOOL_DISPLAY_CASE',
                    'ITEM_TOOL_ALTAR','ITEM_TOOL_HIVE','ITEM_TOOL_NEST_BOX'}
        table.insert(other and wood or stone,1,'CHAIR')
        make('INORGANIC:GRANITE',stone)
        make('INORGANIC:IRON',{'CAGE','CHAIN','ANIMALTRAP'})
        make('PLANT_MAT:OAK:WOOD',wood)
        if t[3]=='mixed' then
          make('PLANT_MAT:BIRCH:WOOD',{'BED','TABLE','ITEM_TOOL_DISPLAY_CASE'})
          make('PLANT_MAT:ASH:WOOD',{'BED','TABLE','ITEM_TOOL_DISPLAY_CASE'})
          make('INORGANIC:IRON',{'ANIMALTRAP'})
        elseif t[3]=='showroom' then
          local extra={}
          for i=1,13 do extra[i]='STATUE' end
          make('INORGANIC:GRANITE',extra)
        elseif t[3]=='gears' and t[4]=='rated' then
          for grade=0,5 do make('INORGANIC:GRANITE',{'TRAPPARTS'},grade) end
        elseif t[3]=='gears' then
          local mechanisms={}
          local count=t[4] and tonumber(t[4]) or 10
          assert(count==3 or count==10)
          for i=1,count do mechanisms[i]='TRAPPARTS' end
          make('INORGANIC:GRANITE',mechanisms)
        end
      end
      f:close()
    elseif op=='fortroom' then
      -- Save and restore the lighting and outside flags on just four
      -- test squares. Beds, chairs and tables cannot be placed outside.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(opened.furniture_set and #clearPlots==4)
      local f=report_file(t[2])
      for i,a in ipairs(clearPlots) do
        local block=assert(dfhack.maps.getTileBlock(a.x,a.y,a.z))
        local des=block.designation[a.x%16][a.y%16]
        if t[3]=='inside' then
          assert(not a.previous and des.outside)
          a.previous={outside=des.outside,light=des.light}
          des.outside=false
          des.light=false
        else
          assert(t[3]=='restore' and a.previous)
          des.outside=a.previous.outside
          des.light=a.previous.light
        end
        f:write(i,'\t',t[3],'\t',tostring(des.outside),'\t',tostring(des.light),
                '\t',tostring(a.previous.outside),'\t',tostring(a.previous.light),'\n')
      end
      f:close()
    elseif op=='fortroomready' then
      -- Wait for the last fitting and for any dwarf on it to walk away.
      -- A click would otherwise open the dwarf's sheet instead.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and opened.furniture_set)
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',scr))
      local ready,occupied=0,0
      for i,b in ipairs(df.global.world.buildings.all) do
        if i>0 and b:getBuildStage()==b:getMaxBuildStage() then
          ready=ready+1
          for _,u in ipairs(df.global.world.units.active) do
            if u.pos.z==b.z and u.pos.x==b.centerx and u.pos.y==b.centery then occupied=occupied+1 end
          end
        end
      end
      local waiting=false
      if t[2] then
        local b=assert(df.building.find(tonumber(t[2])))
        assert(b:getType()==df.building_type.DisplayFurniture and #b.displayed_items>0)
        waiting=#b.contained_items<#b.displayed_items+1
      end
      if ready~=4 or occupied>0 or waiting then
        assert(not df.global.pause_state and retries<265,'furniture or occupants still pending')
        idx=idx-1;delay=15;retries=retries+1
        return
      end
      if not df.global.pause_state then gui.simulateInput(scr,'D_PAUSE') end
      retries=0
    elseif op=='fortdisplay' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local m=df.global.game.main_interface.assign_display_item
      assert(m.open and m.display_bld)
      local f=report_file(t[2])
      if t[3] then m.scroll_position_type=tonumber(t[3]) end
      f:write('building','\t',m.display_bld.id,'\n')
      for i,n in ipairs(m.filtered_type_list) do
        f:write('category','\t',i,'\t',n,'\t',df.item_type[n],'\t',m.storeamount[n],'\t',m.badamount[n],'\n')
      end
      for i,item in ipairs(m.current_type_i_list) do
        f:write('item','\t',i,'\t',item.id,'\t',dfhack.items.getDescription(item,0,true),'\n')
      end
      for i,id in ipairs(m.new_display_itid) do f:write('selected','\t',i,'\t',id,'\n') end
      f:close()
    elseif op=='fortexhibitjob' then
      -- A short route may finish entirely between two fixed-time samples.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and opened.furniture_set)
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',scr) and not df.global.pause_state)
      for _,u in ipairs(dfhack.units.getCitizens()) do
        local job=u.job.current_job
        if job and job.job_type==df.job_type.PutItemOnDisplay then
          local b=assert(dfhack.job.getHolder(job))
          assert(b:getType()==df.building_type.DisplayFurniture)
          local f=report_file(t[2])
          f:write('building\t',b.id,'\nworker\t',u.id,'\njob\t',job.id,'\n')
          f:close()
          gui.simulateInput(scr,'D_PAUSE')
          retries=0
          return
        end
      end
      assert(retries<480,'no active exhibit transport in this test')
      idx=idx-1;delay=2;retries=retries+1
      return
    elseif op=='fortexhibits' then
      -- Record both lists. A requested exhibit can still be in transit.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local v=df.global.game.main_interface.view_sheets
      local b=assert(df.building.find(v.viewing_bldid))
      assert(v.open and v.active_id==b.id and b:getType()==df.building_type.DisplayFurniture)
      if t[3] then
        local upper,lower=tonumber(t[3]),tonumber(t[4])
        assert(upper>=0 and upper<#b.displayed_items and lower>=0 and lower<3*#b.contained_items)
        v.scroll_position_displayed_items=upper
        v.scroll_position_item=lower
      end
      local f=report_file(t[2])
      f:write('building\t',b.id,'\t',v.scroll_position_displayed_items,'\t',v.scroll_position_item,'\n')
      local function output(group,i,it)
        f:write(group,'\t',i,'\t',it.id,'\t',df.item_type[it:getType()],'\t',
                dfhack.items.getDescription(it,0,true),'\n')
      end
      for i,id in ipairs(b.displayed_items) do output('assigned',i,assert(df.item.find(id))) end
      for i,slot in ipairs(b.contained_items) do output('inside',i,slot.item) end
      f:close()
    elseif op=='fortuses' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local v=df.global.game.main_interface.view_sheets
      assert(v.open and #v.viewing_itid==1 and v.active_id==v.viewing_itid[0])
      assert(#v.item_use==#v.item_use_reaction_index)
      local reactions=df.global.world.raws.reactions.reactions
      local f=report_file(t[2])
      f:write('item\t',v.active_id,'\n')
      for i,label in ipairs(v.item_use) do
        local n=v.item_use_reaction_index[i]
        local r=n>=0 and n<#reactions and reactions[n]
        f:write(i,'\t',n,'\t',label.value,'\t',r and r.code or '-', '\t',r and r.name or '-','\n')
      end
      f:close()
    elseif op=='fortparent' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local v=df.global.game.main_interface.view_sheets
      assert(v.open and #v.viewing_itid==1 and v.active_id==v.viewing_itid[0])
      local it=assert(df.item.find(v.active_id))
      local box=assert(dfhack.items.getContainer(it))
      local f=report_file(t[2])
      f:write('item\t',it.id,'\nparent\t',box.id,'\ntype\t',df.item_type[box:getType()],
              '\ndescription\t',dfhack.items.getDescription(box,0),'\n')
      f:close()
    elseif op=='fortstockrows' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local m=df.global.game.main_interface.stocks
      assert(m.open and m.current_type==df.item_type[t[3]])
      local offset=tonumber(t[4])
      assert(offset>=0 and offset<=math.max(0,m.i_height-48))
      m.scroll_position_item=offset
      local f=report_file(t[2])
      local id,y=0,10-offset
      for i,n in ipairs(m.current_type_a_amount) do
        assert(m.current_type_a_expanded[i])
        y=y+3
        -- Group totals count units. Each stack still occupies just one row.
        local remaining=n
        while remaining>0 do
          assert(id<#m.current_type_i_list)
          local it=assert(m.current_type_i_list[id])
          local size=it:getStackSize()
          assert(size>0 and size<=remaining)
          f:write(id,'\t',it.id,'\t',y,'\t',dfhack.items.getDescription(it,0,true),'\n')
          remaining=remaining-size
          id=id+1
          y=y+3
        end
      end
      assert(id==#m.current_type_i_list)
      f:close()
    elseif op=='fortgallery' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local m=df.global.game.main_interface.stocks
      assert(m.open and m.current_type==df.item_type.STATUE and #m.current_type_i_list==42)
      local f=report_file(t[2])
      m.scroll_position_item=tonumber(t[3])
      for i,item in ipairs(m.current_type_i_list) do
        f:write(i,'\t',item.id,'\t',dfhack.items.getDescription(item,0,true),'\n')
      end
      f:close()
    elseif op=='fortmenu' then
      -- Record native construction choices separately from rendered labels.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Building',dfhack.gui.getCurViewscreen(true)))
      local m=df.global.game.main_interface.construction
      local f=report_file(t[2])
      for i,page in ipairs(m.page) do
        f:write('page\t',i,'\t',page.category,'\t',page.page_status,'\t',page.number_of_columns,'\t',page.column_height,
                '\t',page.column_width,'\t',page.scroll_position,'\t',page.last_main_sy,'\t',m.total_width,'\n')
        for j,b in ipairs(page.bb_button) do
          f:write('button\t',i,'\t',j,'\t',b.category,'\t',b.type,'\t',b.subtype,'\t',b.custom_building_id,
                  '\t',b.hotkey,'\t',df.interface_key[b.hotkey] or '-', '\t',b.str,'\n')
        end
      end
      f:close()
    elseif op=='fortjobs' then
      -- Match each row to its original job, building and assigned citizen.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Info/JOBS',dfhack.gui.getCurViewscreen(true)))
      local f=report_file(t[2])
      for i,row in ipairs(df.global.game.main_interface.info.jobs.cri_job) do
        local job=row.jb
        if job then
          local b=dfhack.job.getHolder(job)
          local worker=dfhack.job.getWorker(job)
          f:write(i,'\t',job.id,'\t',df.job_type[job.job_type],'\t',b and b.id or -1,'\t',worker and worker.id or -1,
                  '\t',dfhack.job.getName(job) or '', '\t',row.job_sort_name,'\n')
        end
      end
      f:close()
    elseif op=='fortbookmark' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',dfhack.gui.getCurViewscreen(true)))
      opened.portal_view={x=df.global.window_x,y=df.global.window_y,z=df.global.window_z}
    elseif op=='fortreturn' then
      -- Looking at the assigned worker also moves the camera to the worker.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',dfhack.gui.getCurViewscreen(true)))
      local v=assert(opened.portal_view)
      df.global.window_x,df.global.window_y,df.global.window_z=v.x,v.y,v.z
    elseif op=='fortportals' then
      -- Two loose items for the placement test. The wall, door and hatch
      -- must still be ordered through the UI and built by the residents.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      opened.portal_view={x=df.global.window_x,y=df.global.window_y,z=df.global.window_z}
      local who=assert(dfhack.units.getCitizens()[1])
      local material=assert(dfhack.matinfo.find('INORGANIC:GRANITE'))
      local f=report_file(t[2])
      for _,kind in ipairs({'DOOR','HATCH_COVER'}) do
        local items=dfhack.items.createItem(who,df.item_type[kind],-1,material.type,material.index,false)
        assert(#items==1)
        f:write(kind,'\t',items[1].id,'\n')
      end
      f:close()
    elseif op=='fortgrade' then
      -- Only the door or statue made by the test mason in the paused, disposable
      -- world 91 fixture. Reopen its native card after each grade, then
      -- restore the rolled grade before leaving the scenario.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',dfhack.gui.getCurViewscreen(true)))
      local kind=t[3] or 'DOOR'
      assert(kind=='DOOR' or kind=='STATUE')
      local products=df.global.world.items.other[kind]
      assert(#products==1)
      local item=products[0]
      assert(item.maker==1426 and item.mat_type==0 and item.mat_index==172)
      local test=opened.stoneProduct or {id=item.id,quality=item.quality}
      assert(item.id==test.id)
      if t[2]=='original' then
        assert(opened.stoneProduct)
        item.quality=test.quality
        opened.stoneProduct=nil
      else
        local grade=assert(tonumber(t[2]))
        assert(grade>=0 and grade<=5 and grade%1==0)
        opened.stoneProduct=test
        item.quality=grade
      end
    elseif op=='fortshop' then
      -- World 91. A citizen or pet can be standing on the workshop's
      -- centre tile. Click a vacant cell of the same completed building.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(dfhack.gui.matchFocusString('dwarfmode/Default',scr))
      local b=assert(df.building.find(tonumber(t[2])))
      assert(b:getType()==df.building_type.Workshop and b:getBuildStage()==b:getMaxBuildStage())
      local a=assert(clearPlots[1])
      assert(a.x==b.x1 and a.y==b.y1 and a.z==b.z and b.x2-b.x1==2 and b.y2-b.y1==2)
      local function occupied(p)
        for _,u in ipairs(df.global.world.units.active) do
          if u.pos.x==p.x and u.pos.y==p.y and u.pos.z==p.z then return true end
        end
      end
      for i=0,8 do
        local p=aim(a.px+15+48*(i%3),a.py+15+48*(i//3))
        if p and p.z==b.z and p.x>=b.x1 and p.x<=b.x2 and p.y>=b.y1 and p.y<=b.y2 and not occupied(p) then
          gui.simulateInput(scr,'_MOUSE_L')
          assert(df.global.game.main_interface.view_sheets.viewing_bldid==b.id)
          return
        end
      end
      error('No free cell on the test workshop')
    elseif op=='fortshopjob' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and dfhack.world.isFortressMode() and df.global.pause_state)
      local mi=df.global.game.main_interface
      local v=mi.view_sheets
      local scr=dfhack.gui.getCurViewscreen(true)
      assert(v.open and dfhack.gui.matchFocusString('dwarfmode/ViewSheets/BUILDING/Workshop/Masons/Tasks',scr))
      local index
      for i,b in ipairs(mi.building.filtered_button) do
        local ok,code=pcall(function() return b.jobtype end)
        if ok and code==tonumber(t[2]) then
          assert(not index)
          index=i
        end
      end
      local w,h=dfhack.screen.getWindowSize()
      local y=15+3*(assert(index)-v.scroll_position_building_job)
      assert(y>=15 and y<h-5)
      df.global.gps.mouse_x,df.global.gps.mouse_y=w-90,y
      df.global.enabler.tracking_on=1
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
    elseif op=='squadhover' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and df.global.pause_state)
      local scr=dfhack.gui.getCurViewscreen(true)
      local mi=df.global.game.main_interface
      assert(dfhack.gui.matchFocusString('dwarfmode/Squads/Default',scr) and mi.squads.open)
      local g,e=df.global.gps,df.global.enabler
      local mx,my,px,py=g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y
      local tracking,focus=e.tracking_on,e.mouse_focus
      local w,h=dfhack.screen.getWindowSize()
      local f=report_file(t[2])
      local function probe()
        for y=tonumber(t[3]),tonumber(t[4]) do
          local last
          for x=w-39,w-3 do
            aim(x*g.tile_pixel_x+3,y*g.tile_pixel_y+3)
            e.mouse_focus=true
            scr:render(dfhack.getTickCount())
            local value=tostring(mi.current_hover)
            if value~=last then
              f:write(x,'\t',y,'\t',value,'\n')
              last=value
            end
          end
        end
      end
      local success,msg=pcall(probe)
      f:close()
      g.mouse_x,g.mouse_y,g.precise_mouse_x,g.precise_mouse_y=mx,my,px,py
      e.tracking_on,e.mouse_focus=tracking,focus
      assert(success,msg)
      delay=8
    elseif op=='squadfixture' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local pane=df.global.game.main_interface.squad_selector
      assert(pane.open and #pane.squad_id>=1)
      local id=pane.squad_id[0]
      local squad=assert(df.squad.find(id))
      if t[3]=='roots' then
        -- Reproduce the long generated name seen in the original UI,
        -- distinct from an arbitrary alias with the same spelling.
        assert(squad.alias=='' and squad.name.has_name)
        for i=0,6 do squad.name.words[i]=-1 end
        squad.name.words[2],squad.name.parts_of_speech[2]=tonumber(t[4]),2
        squad.name.words[5],squad.name.parts_of_speech[5]=tonumber(t[5]),1
      elseif #t>2 then
        local letters={}
        for i=3,#t do letters[#letters+1]=string.char(tonumber(t[i])) end
        squad.alias=table.concat(letters)
      end
      local f=report_file(t[2])
      f:write(id,'\t',squad.alias,'\t',dfhack.military.getSquadName(id),'\n')
      f:close()
    elseif op=='siegefixture' then
      -- Replay the captured rare prologue in an isolated tutorial, without
      -- creating an army or changing the world. Keep the separate controls.
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
      local h=df.global.game.main_interface.help
      assert(h.open and dfhack.gui.matchFocusString('dungeonmode',dfhack.gui.getCurViewscreen(true)))
      local b=h.text[0]
      local words={}
      for i=2,#t do words[#words+1]=string.char(tonumber(t[i])) end
      local body=table.concat(words)
      local slots={}
      for i,v in ipairs(b.word) do
        if v.px<0 or v.py<0 or (i>0 and (v.flags.BLANK_LINE or v.flags.NEW_LINE)) then break end
        assert(v.link_index<0)
        slots[#slots+1]=i
      end
      local tokens={}
      for word in body:gmatch('[^ ]+') do tokens[#tokens+1]=word end
      assert(#tokens>16 and #tokens<=#slots,'prologue slots '..#slots)
      for j,i in ipairs(slots) do b.word[i].str=tokens[j] or '' end
      b.current_width=0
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
      elseif t[2]=='ordercondition' then
        local p=mi.info.work_orders.conditions
        assert(p.open and p.change_type>=0)
        p.filter=val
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
