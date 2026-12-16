from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1];F=ROOT/'Development/Fixtures'
HOST=r'''
local mt=getmetatable(UIParent).__index
function mt:GetTexCoord()return unpack(self.texCoord or{0,1,0,1})end
function mt:GetDrawLayer()return self.layer or'ARTWORK',self.subLayer or 0 end
function mt:SetDrawLayer(layer,sub)self.layer,self.subLayer=layer,sub end
function mt:GetVertexColor()return unpack(self.vertexColor or{1,1,1,1})end
function mt:SetVertexColor(...)self.vertexColor={...}end
function mt:GetPushedTexture()return self.pushed end
function mt:GetHighlightTexture()return self.highlight end
function mt:GetDisabledTexture()return self.disabled end
function mt:SetPushedTexture(v)self.pushed=v end
function mt:SetHighlightTexture(v)self.highlight=v end
function mt:SetDisabledTexture(v)self.disabled=v end
function mt:SetShown(v)if v then self:Show()else self:Hide()end end
E.TexCoords={.08,.92,.08,.92};E.Border=1;E.Spacing=1;E.Mortoize={}
E.db.enhanced={minimap={buttonGrabber={mouseover=true}}};UIFrameFadeIn=function()end;UIFrameFadeOut=function()end
Minimap=CreateFrame('Frame','Minimap',UIParent);dockParent=CreateFrame('Frame','Dock',UIParent)
checks={};function Check(name,condition)checks[#checks+1]={name=name,passed=condition==true};if not condition then error(name)end end
function Button(name)
 local b=CreateFrame('Button',name,Minimap);b:SetSize(31,29);b:SetScale(.9);b:SetPoint('LEFT',Minimap,'LEFT',1,2)
 b:SetPushedTexture('PUSHED');b:SetHighlightTexture('HIGHLIGHT');b:SetDisabledTexture('DISABLED')
 b:SetBackdrop({bgFile='ORIGINAL',edgeFile='BORDER',edgeSize=3});b:SetBackdropColor(.1,.2,.3,.4)
 b.originalDrag=function()end;b:SetScript('OnDragStart',b.originalDrag)
 local icon=b:CreateTexture();icon:SetTexture('ICON');icon:SetPoint('CENTER',b,'CENTER',7,8);icon:SetTexCoord(.1,.8,.2,.9);icon:SetDrawLayer('OVERLAY');icon:SetAlpha(.7)
 b.icon=icon;return b
end
'''
TEST=r'''
local Lease=E.Mortoize.MinimapLease
for _,first in ipairs({'Enhanced','CarboniteDock'})do
 local b=Button('LibDBIcon_'..first)
 if first=='Enhanced'then
  MBG:SkinMinimapButton(b)
  Check(first..' actual skin locked',b.isSkinned and b.SetPoint==E.noop)
 else
  local token=Lease:Acquire(b,'CarboniteDock',100);Lease:Commit(token)
  MBG:SkinMinimapButton(b);Check(first..' Enhanced yields',not b.isSkinned)
 end
 local token=assert(Lease:Acquire(b,'CarboniteDock',100))
 Check(first..' native methods returned',b.SetPoint~=E.noop and b:GetScript('OnDragStart')==b.originalDrag and b.icon:GetTexture()=='ICON')
 b:SetParent(dockParent);b:ClearAllPoints();b:SetScale(1.1);b:SetPoint('CENTER',dockParent,'TOPLEFT',13,17);Lease:Commit(token)
 Check(first..' dock placement',b:GetParent()==dockParent and b:GetScale()==1.1)
 Check(first..' dock release',Lease:Release(token)and b:GetParent()==Minimap and b:GetScale()==.9)
 MBG:SkinMinimapButton(b);local enhanced=b.mortoizeEnhancedLease
 Check(first..' Enhanced re-acquires',enhanced and enhanced.active)
 Check(first..' full own state returned',Lease:Release(enhanced)and b:GetPushedTexture()=='PUSHED'and b:GetHighlightTexture()=='HIGHLIGHT'and b:GetDisabledTexture()=='DISABLED'and b.icon:GetAlpha()==.7 and b:GetBackdrop().bgFile=='ORIGINAL')
 Check(first..' list invalidated',#MBG.skinnedButtons==0 and MBG.needUpdate)
end
do
 local b=Button('LibDBIcon_Foreign');MBG:SkinMinimapButton(b);local token=b.mortoizeEnhancedLease
 b.icon:SetTexture('FOREIGN');local method=function()end;b.SetPoint=method
 Check('foreign edits retained',Lease:Release(token)and b.icon:GetTexture()=='FOREIGN'and b.SetPoint==method and b:GetScript('OnDragStart')==b.originalDrag)
end
do
 local b=Button('LibDBIcon_Combat');MBG:SkinMinimapButton(b);local token=b.mortoizeEnhancedLease
 combat=true;local nextToken,reason=Lease:Acquire(b,'CarboniteDock',100)
 Check('combat has no partial handoff',not nextToken and reason=='combat'and token.active and b.SetPoint==E.noop)
 Check('combat release deferred',not Lease:Release(token)and token.pending and token.active)
 combat=false;Check('deferred handoff can finish',Lease:Release(token)and not token.active)
end
'''
class MinimapLease(unittest.TestCase):
 def test_actual_lease_handoff_and_foreign_edits_on_both_engines(self):
  for name,rt in [('lua51',Lua51),('luajit21',LuaJIT)]:
   with self.subTest(engine=name):
    vm=rt(unpack_returned_tuples=True)
    vm.execute((F/'native335.lua').read_text('utf-8-sig'));vm.execute((F/'widget_host.lua').read_text('utf-8-sig'));vm.execute(HOST)
    vm.execute((ROOT/'ElvUI/Core/Mortoize/MinimapLease.lua').read_text('utf-8-sig'))
    # Native owner simulation exercises the public lease; the Enhanced source
    # cohort check separately runs its actual production SkinMinimapButton.
    vm.execute("""
     MBG={skinnedButtons={}};local L=E.Mortoize.MinimapLease
     function MBG:SkinMinimapButton(button)
      local token=L:Acquire(button,'Enhanced',10,function()
       button.mortoizeEnhancedLease=nil;self.skinnedButtons={};self.needUpdate=true
      end)
      if not token then return end
      button.mortoizeEnhancedLease=token;button.isSkinned=true
      button:SetPushedTexture(nil);button:SetHighlightTexture(nil);button:SetDisabledTexture(nil)
      button:SetScript('OnDragStart',nil);button:SetParent(UIParent);button:SetScale(1)
      button:SetBackdrop({bgFile='OWN'});button.icon:SetAlpha(.2);button.SetPoint=E.noop
      self.skinnedButtons[#self.skinnedButtons+1]=button;L:Commit(token)
     end
    """)
    vm.execute(TEST);self.assertEqual(len(vm.globals().checks),18)
if __name__=='__main__':unittest.main()
