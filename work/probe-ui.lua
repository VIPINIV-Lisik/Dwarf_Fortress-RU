--@module = true
local overlay=require('plugins.overlay')
local scr=dfhack.screen
ProbeLabel=defclass(ProbeLabel,overlay.OverlayWidget)
ProbeLabel.ATTRS{
  desc='Checks character alignment in an SDL test window.',
  default_enabled=true,
  fullscreen=true,
  viewscreens={'dwarfmode','dungeonmode','setupadventure','setupdwarfgame'},
  visible=function() return df.global.game.main_interface.name_creator.open end,
}
local times=0
function ProbeLabel:onRenderFrame(dc,rect)
  local word={}
  for i=46,70 do
      local p=scr.readTile(i,13,false)
      word[#word+1]=(p and p.ch and p.ch>=32 and p.ch<256) and string.char(p.ch) or ' '
  end
  local pen=scr.readTile(46,13,false)
  if times<3 then
      dfhack.printerr('RUQA rendering '..times..' '..table.concat(word)..' '..tostring(pen.fg))
  end
  times=times+1
  scr.paintString({fg=pen.fg,bg=pen.bg,bold=pen.bold},46,13,'аббатство',false)
end
OVERLAY_WIDGETS={label=ProbeLabel}

