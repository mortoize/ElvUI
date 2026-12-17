from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]
ENV='''
E={Mortoize={},commands={}};ElvUI={E};frames={};now=0;reads=0;hooks={}
function E:RegisterChatCommand(k,fn)self.commands[k]=fn end
function E:GetModule()return nil end
function GetTime()return now end
function CreateFrame()local f={scripts={}};function f:SetScript(k,v)self.scripts[k]=v end;frames[#frames+1]=f;return f end
GameTooltip={scripts={}};local t=GameTooltip
function t:GetName()return 'GameTooltip'end;function t:IsShown()return true end
function t:HookScript(k,fn)self.scripts[k]=fn end
function t:GetLeft()reads=reads+1;return 100 end;function t:GetRight()return 400 end
function t:GetTop()return 500 end;function t:GetBottom()return 200 end
function t:GetWidth()return 300 end;function t:GetHeight()return 300 end;function t:GetEffectiveScale()return 1 end
function t:GetUnit()return 'PRIVATE_PLAYER','player'end
function t:NumLines()return 2 end;function t:GetMinimumWidth()return 100 end
function hooksecurefunc(object,key,callback)hooks[key]=callback end
local r={};GameTooltipTextLeft1=r
function r:IsShown()return true end;function r:GetFont()return 'font.ttf',14,''end
function r:GetNumPoints()return 1 end;function r:GetPoint()return 'TOPLEFT',t,'TOPLEFT',10,-10 end
function r:GetText()error('Private text must not be read')end
'''
def load(engine):
 v=engine(unpack_returned_tuples=True);v.execute(ENV)
 v.execute((ROOT/'ElvUI/Core/Mortoize/TooltipDiagnostics.lua').read_text('utf-8-sig'))
 return v
class TooltipDiagnostics(unittest.TestCase):
 def test_export_constructs_named_template_and_runs_actual_scroll_range_callback(self):
  for engine in [Lua51,LuaJIT]:
   v=engine(unpack_returned_tuples=True)
   for name in ['native335.lua','widget_host.lua','scroll_range335.lua']:
    v.execute((ROOT/'Development/Fixtures'/name).read_text('utf-8-sig'))
   v.execute('''
    floor=math.floor;E.Mortoize={};E.RegisterChatCommand=nil
    local original=CreateFrame
    function CreateFrame(kind,name,parent,template)
     local f=original(kind,name,parent,template)
     if template=='UIPanelScrollFrameTemplate' then
      -- A native anonymous template reaches the same failing callback.
      f.rangeCallback=ScrollFrame_OnScrollRangeChanged
      if name then
       f.ScrollBar=original('Slider',name..'ScrollBar',f)
       f.ScrollBar:SetMinMaxValues(0,0);f.ScrollBar:SetValue(0)
       for _,suffix in ipairs({'ScrollDownButton','ScrollUpButton','ThumbTexture'})do original('Button',name..'ScrollBar'..suffix,f)end
      end
     end
     return f
    end
    function E:GetModule()return nil end
    local methods=getmetatable(UIParent).__index
    function methods:GetVerticalScrollRange()return 480 end
    local originalChild=methods.SetScrollChild
    function methods:SetScrollChild(child)
     originalChild(self,child)
     if self.rangeCallback then self.rangeCallback(self,0,480)end
    end
    local anonymous={GetName=function()return nil end}
    assert(not pcall(ScrollFrame_OnScrollRangeChanged,anonymous,0,480))
   ''')
   v.execute((ROOT/'ElvUI/Core/Mortoize/TooltipDiagnostics.lua').read_text('utf-8-sig'))
   v.execute('''
    E.Mortoize.TooltipDiagnostics:Export()
    local scroll=assert(MortoizeTooltipGeometryScroll)
    for _,range in ipairs({0,80,480,0})do ScrollFrame_OnScrollRangeChanged(scroll,0,range)end
    assert(scroll.ScrollBar:GetName()=='MortoizeTooltipGeometryScrollScrollBar')
    assert(scroll.ScrollBar.minimum==0 and scroll.ScrollBar.maximum==0)
    E.Mortoize.TooltipDiagnostics:Export() -- reuse, no duplicate named frame
   ''')
 def test_disabled_has_no_geometry_reads_and_capture_is_bounded_transient(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    local D=E.Mortoize.TooltipDiagnostics
    E.Mortoize:TraceTooltip('disabled',GameTooltip);assert(reads==0 and #D.samples==0)
    D:Start();for i=1,100 do E.Mortoize:TraceTooltip('provider',GameTooltip)end
    assert(#D.samples==24 and D.samples[1].lines[1].left.font=='font.ttf')
    assert(D.samples[1].lines[1].left.anchors[1].x==10)
    local before=reads;frames[1].scripts.OnUpdate();assert(not D.untilTime)
    E.Mortoize:TraceTooltip('off',GameTooltip);assert(reads==before)
    D:Start();now=31;frames[1].scripts.OnUpdate();assert(not D.untilTime and #D.samples==0)
   ''')
 def test_clear_hide_epoch_next_frame_export_and_no_personal_text(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    local D=E.Mortoize.TooltipDiagnostics;D:Start()
    GameTooltip.scripts.OnTooltipSetUnit(GameTooltip);frames[1].scripts.OnUpdate()
    assert(#D.samples==2 and D.samples[2].stage=='next-frame')
    local generation=D.generation;GameTooltip.scripts.OnTooltipCleared(GameTooltip)
    assert(D.generation==generation+1 and not D.pending)
    GameTooltip.scripts.OnHide(GameTooltip);assert(D.generation==generation+2)
    local exported
    D.window={edit={SetText=function(_,s)exported=s end,SetFocus=function()end,HighlightText=function()end},Show=function()end}
    D:Export();assert(exported:find('MortoizeTooltipGeometry1',1,true))
    assert(not exported:find('PRIVATE_PLAYER',1,true) and not D.untilTime)
   ''')
if __name__=='__main__':unittest.main()
