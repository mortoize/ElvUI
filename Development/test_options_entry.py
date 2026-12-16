from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]
ENV="\nloaded=false;combat=false;reason=nil;loadFail=false;versionMismatch=false;pending=nil;loads=0;selected={};warnings=0\nE={version=7.01,Libs={},private={skins={ace3Enable=true}},Options={args={}},noop=function()end};ACD={OpenFrames={}}\nfunction ACD:Open(name)self.OpenFrames[name]=self.OpenFrames[name]or{frame={bottomHolder=true}}end\nfunction ACD:Close(name)self.OpenFrames[name]=nil end\nfunction ACD:SelectGroup(name,...)selected={...}end\nfunction IsAddOnLoaded()return loaded end\nfunction GetAddOnInfo()return nil,nil,nil,nil,nil,reason end\nfunction EnableAddOn()end\nfunction LoadAddOn()loads=loads+1;if loadFail then return nil,'FAIL'end;loaded=true;E.Config={{version=versionMismatch and 0 or 7.01}};E.Libs.AceConfigDialog=ACD;return true end\nfunction E:AlertCombat()return combat end\nfunction E:Print()warnings=warnings+1 end;function E:StaticPopup_Show()warnings=warnings+1 end\nfunction E:Config_GetWindow()return ACD.OpenFrames.ElvUI and ACD.OpenFrames.ElvUI.frame end\nfunction E:EscapeString(s)return s end\nfunction E.Config_DialogOpened()end\nfunction hooksecurefunc(object,key,callback)local old=object[key];object[key]=function(...)local result=old(...);callback(...);return result end end\nfunction strsplit(sep,value)local out={};for part in value:gmatch('[^'..sep..']+')do out[#out+1]=part end;return unpack(out)end\ngsub=string.gsub;wipe=function(t)for k in pairs(t)do t[k]=nil end end\nchecks={};function Check(name,condition)checks[#checks+1]={name=name,passed=condition==true};if not condition then error(name)end end\n"
class OptionsEntry(unittest.TestCase):
 def test_actual_native_toggle_and_public_idempotent_combat_entry(self):
  for rt in [Lua51,LuaJIT]:
   v=rt(unpack_returned_tuples=True);v.execute(ENV)
   v.execute("""ElvUI={E};Frames={};stamp='cohort'
    function GetAddOnMetadata(name)return name=='ElvUI_Options'and stamp or'cohort'end
    function InCombatLockdown()return combat end
    function CreateFrame()local f={};function f:RegisterEvent()end;function f:SetScript(_,fn)self.callback=fn end;Frames[#Frames+1]=f;return f end
   """)
   text=(ROOT/'ElvUI/Core/General/Config.lua').read_text('utf-8-sig')
   a=text.index('function E:Config_GetToggleMode(')
   v.execute('local E=_G.E;local pageNodes={}\n'+text[a:])
   v.execute((ROOT/'ElvUI/Core/Mortoize/Base.lua').read_text('utf-8-sig'))
   v.execute("""
    assert(E:MortoizeOpenOptions('gearlens,help')and loads==1 and selected[1]=='gearlens')
    local current=ACD.OpenFrames.ElvUI
    assert(E:MortoizeOpenOptions('inspectData,help')and ACD.OpenFrames.ElvUI==current and loads==1)
    ACD:Close('ElvUI');combat=true
    assert(not E:MortoizeOpenOptions('guilddkp,profiles')and loads==1)
    E:MortoizeOpenOptions('realmTools,help');combat=false;Frames[1].callback(nil,'PLAYER_REGEN_ENABLED')
    assert(selected[1]=='realmTools'and selected[2]=='help')
    current=ACD.OpenFrames.ElvUI;stamp='wrong';assert(not E:MortoizeOpenOptions('gearlens')and ACD.OpenFrames.ElvUI==current)
    stamp='cohort';ACD:Close('ElvUI');loaded=false;E.Config=nil;E.Libs.AceConfigDialog=nil;reason='MISSING'
    local before=loads;assert(not E:MortoizeOpenOptions('gearlens')and loads==before and warnings>0)
    reason=nil;loadFail=true;assert(not E:MortoizeOpenOptions('gearlens'))
    loadFail=false;versionMismatch=true;assert(not E:MortoizeOpenOptions('gearlens'))
   """)
if __name__=='__main__':unittest.main()
