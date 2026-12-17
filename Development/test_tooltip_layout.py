"""Lifecycle/read-only finalization contract; native glyph rendering needs ingame A/B."""
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]
ENV='''
E={Mortoize={}};ElvUI={E};frames={};callbacks={};rows=0;metrics=0
function wipe(t)for k in pairs(t)do t[k]=nil end end
function CreateFrame()local f={scripts={}};function f:SetScript(k,v)self.scripts[k]=v end;frames[#frames+1]=f;return f end
function Tick()local f=frames[1];if f.scripts.OnUpdate then f.scripts.OnUpdate()end end
function Tooltip(name)
 local t={shown=true,scripts={},width=200,left=100,count=2}
 function t:HasScript(k)return k=='OnShow'or k=='OnHide'or k=='OnTooltipCleared'or k=='OnTooltipSetItem'or k=='OnTooltipSetUnit'end
 function t:HookScript(k,fn)assert(self:HasScript(k),'Unsupported native tooltip script');local old=self.scripts[k];self.scripts[k]=function(...)if old then old(...)end;fn(...)end end
 function t:GetName()return name end
 function t:IsShown()return self.shown end
 function t:GetLeft()metrics=metrics+1;return self.left end
 function t:GetRight()return self.left+self.width end
 function t:GetTop()return 500 end;function t:GetBottom()return 200 end
 function t:GetWidth()return self.width end;function t:GetHeight()return 300 end
 function t:NumLines()return self.count end
 function t:Show()self.shown=true end
 for i=1,140 do
  local row={shown=true}
  function row:IsShown()return self.shown end
  function row:GetLeft()rows=rows+1;self.resolved=t.left;return t.left+10 end
  function row:GetWidth()return 90 end
  function row:GetText()error('Private text must not be read')end
  function row:SetText()error('No text mutation')end
  function row:SetPoint()error('No anchor mutation')end
  function row:SetWidth()error('No width mutation')end
  _G[name..'TextLeft'..i]=row
 end
 return t
end
function hooksecurefunc(object,key,callback)
 local old=object[key];assert(type(old)=='function');object[key]=function(...)local result=old(...);callback(...);return result end
end
GameTooltip=Tooltip('GameTooltip')
'''
def load(engine):
 v=engine(unpack_returned_tuples=True);v.execute(ENV)
 v.execute((ROOT/'ElvUI/Core/Mortoize/TooltipLayout.lua').read_text('utf-8-sig'))
 return v
class TooltipLayout(unittest.TestCase):
 def test_late_provider_resize_finalizes_rows_without_diagnostics_or_writes(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    GameTooltip:Show();assert(rows==2)
    -- Later provider widens/reanchors the same right-anchored tooltip.
    GameTooltip.width=240;GameTooltip.left=60;GameTooltip.count=3
    assert(GameTooltipTextLeft1.resolved==100) -- stale until geometry is resolved
    Tick();assert(GameTooltipTextLeft1.resolved==60 and rows==5)
    assert(not E.Mortoize.TooltipDiagnostics and not frames[1].scripts.OnUpdate)
    GameTooltip:Show();Tick();assert(rows==5) -- stable tooltip does not reread rows
   ''')
 def test_requests_coalesce_force_and_cancel_on_clear_hide(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    local M=E.Mortoize
    for i=1,20 do M:QueueTooltipLayout(GameTooltip,i==1)end
    assert(rows==0);Tick();assert(rows==2 and not frames[1].scripts.OnUpdate)
    M:QueueTooltipLayout(GameTooltip,true);GameTooltip.scripts.OnTooltipCleared();Tick();assert(rows==2)
    M:QueueTooltipLayout(GameTooltip,true);GameTooltip.shown=false;GameTooltip.scripts.OnHide();Tick();assert(rows==2)
    GameTooltip:Show();Tick();assert(rows==4)
    GameTooltip.scripts.OnTooltipSetItem();Tick();assert(rows==6)
    GameTooltip.scripts.OnTooltipSetUnit();Tick();assert(rows==8)
   ''')
 def test_disabled_partial_reentrant_and_custom_tooltip_lifecycle(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    local M=E.Mortoize;local T=M.TooltipLayout
    T:SetEnabled(false);GameTooltip:Show();Tick();assert(rows==0 and metrics==0)
    T:SetEnabled(true);Tick();assert(rows==2)
    local custom=Tooltip('AtlasTooltip');M:AttachTooltipLayout(custom);M:AttachTooltipLayout(custom)
    custom.GetWidth=function()error('Unavailable geometry')end
    custom.NumLines=function()return 'unknown'end
    custom:Show();Tick() -- partial capability is harmless
    custom.NumLines=function()return 140 end;custom.left=50
    AtlasTooltipTextLeft1.GetLeft=function()rows=rows+1;T:Refresh(custom,true);return 60 end
    local before=rows;custom:Show();Tick();assert(rows==before+128)
    local foreignCount=0;local other=Tooltip('OtherTooltip')
    other:HookScript('OnHide',function()foreignCount=foreignCount+1 end)
    M:AttachTooltipLayout(other);other.scripts.OnHide();assert(foreignCount==1)
    M:AttachTooltipLayout({}) -- incomplete optional partner
   ''')
if __name__=='__main__':unittest.main()
