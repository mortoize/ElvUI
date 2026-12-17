"""Actual popup skin and oUF producer/consumer regressions for Swatter101/102."""
from pathlib import Path
import re
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]
ENGINES=[Lua51,LuaJIT]

def source(path):return (ROOT/path).read_text('utf-8-sig')
def chunk(text,start,end):return text[text.index(start):text.index(end,text.index(start))]

def popup_host(engine):
 v=engine(unpack_returned_tuples=True)
 v.execute('''
 E={Mortoize={},private={skins={blizzard={enable=true,tooltip=true}}}};ElvUI={E};S={};TT={db={colorAlpha=1}};frames={}
 function E:GetModule(name)if name=='Skins'then return S elseif name=='Tooltip'then return TT end end
 function S:AddCallback()end
 function CreateFrame()local f={scripts={}};function f:SetScript(k,v)self.scripts[k]=v end;frames[#frames+1]=f;return f end
 function Frame(name,isTooltip)
  local f={name=name,scripts={},styleCount=0,hookCount=0,supported={OnShow=true,OnHide=true,OnSizeChanged=true}}
  if isTooltip then for _,k in ipairs({'OnTooltipCleared','OnTooltipSetUnit','OnTooltipSetItem'})do f.supported[k]=true end end
  function f:GetName()return self.name end
  function f:HasScript(k)return self.supported[k]==true end
  function f:HookScript(k,fn)
   if not self:HasScript(k)then error(self.name..' does not support '..k)end
   self.hookCount=self.hookCount+1
   local old=self.scripts[k];self.scripts[k]=function(...)if old then old(...)end;return fn(...)end
  end
  function f:Show()if self.scripts.OnShow then self.scripts.OnShow(self)end end
  function f:SetTemplate()self.styleCount=self.styleCount+1 end
  return f
 end
 function TT:IsHooked()return false end
 function TT:SecureHookScript(object,event,method)object:HookScript(event,function(frame)self[method](self,frame)end)end
 AutoCompleteBox=Frame('AutoCompleteBox',false)
 FriendsTooltip=Frame('FriendsTooltip',false)
 ConsolidatedBuffsTooltip=Frame('ConsolidatedBuffsTooltip',false)
 ''')
 v.execute(source('ElvUI/Core/Mortoize/TooltipLayout.lua'))
 v.execute(chunk(source('ElvUI/Core/Modules/Tooltip/Tooltip.lua'),'function TT:SetStyle(tt)','function TT:MODIFIER_STATE_CHANGED'))
 v.execute(source('ElvUI/Core/Modules/Skins/Blizzard/Tooltip.lua'))
 return v

def threat_host(engine):
 v=engine(unpack_returned_tuples=True)
 v.execute('''
 CUSTOM_CLASS_COLORS=nil;RAID_CLASS_COLORS={};DebuffTypeColor={};PowerBarColor={};FACTION_BAR_COLORS={}
 for i=1,8 do FACTION_BAR_COLORS[i]={r=1,g=1,b=0}end
 function CreateFrame()return{RegisterEvent=function()end,SetScript=function()end}end
 NS={oUF={objects={},Private={frame_metatable={__index={}}}}}
 ''')
 # The real oUF producer deliberately has no .r/.g/.b fields before UF runs.
 v.execute(source('ElvUI_Libraries/Core/oUF/colors.lua'),'regression',v.globals().NS)
 v.execute('''
 DB={StatusBars={Threat={list={},db={tankStatus=true,displayText=true},text={}}}}
 E={oUF=NS.oUF,Libs={Compat={}},GroupRoles={},GroupUnitsByRole={},IsInGroup=true,myrole='TANK',private={unitframe={enable=false}}}
 ElvUF=E.oUF;ElvUI={E,{ABOVE_THREAT_FORMAT='%s: %.0f%% (+%.0f%% above |cff%02x%02x%02x%s|r)'},{},{},{}}
 REACTION=4;PET=true;PLAYER_PERCENT=100;OTHER_PERCENT=40;IS_PLAYER=false;CLASS_COLOR={r=0.2,g=0.4,b=0.6}
 function E:GetModule()return DB end
 function E:GetThreatStatusColor(status)self.lastStatus=status;return 1,0.5,0 end
 function E:ClassColor()return CLASS_COLOR end
 function DB:SetVisibility(bar)bar.visibilityUpdated=true;bar.visible=bar.showBar end
 local bar=DB.StatusBars.Threat
 function bar:SetValue(v)self.value=v end;function bar:SetStatusBarColor(r,g,b,a)self.statusColor={r,g,b,a}end
 function bar.text:SetShown(v)self.shown=v end
 function bar.text:SetFormattedText(fmt,...)self.value=string.format(fmt,...)end
 function UnitExists(u)return u=='pet'and PET or u=='player'or u=='target'end
 function UnitAffectingCombat()return true end
 function UnitDetailedThreatSituation(u)if u=='player'then return true,2,PLAYER_PERCENT else return false,1,OTHER_PERCENT end end
 function UnitClass()return'synthetic','MAGE'end
 function UnitIsPlayer()return IS_PLAYER end
 function UnitReaction()return REACTION end
 function UnitIsUnit(a,b)return a==b end
 function UnitName(u)return u end
 function wipe(t)for k in pairs(t)do t[k]=nil end end
 function Snapshot(t)local out={};for k,v in pairs(t)do out[#out+1]=tostring(k)..'='..tostring(v)end;table.sort(out);return table.concat(out,';')end
 UNKNOWN='unknown'
 ''')
 v.execute(source('ElvUI/Core/Modules/DataBars/Threat.lua'))
 # Actual palette enrichment used by UnitFrames, without starting that module.
 core=source('ElvUI/Core/General/Core.lua')
 v.execute(chunk(core,'function E:SetColorTable(t, data)','function E:UpdateMedia(mediaType)'))
 # Actual tag callback plus the actual oUF Hex helper (not an invented formatter).
 tags=source('ElvUI/Core/General/Tags.lua')
 start='local function ValidReactionRGB' if 'local function ValidReactionRGB' in tags else 'E:AddTag("reactioncolor"'
 hexfn=re.search(r'Hex = (function\(r, g, b\).*?\n\tend),',source('ElvUI_Libraries/Core/oUF/elements/tags.lua'),re.S).group(1)
 v.execute('format=string.format;Hex='+hexfn+';function E:AddTag(name,events,fn)reactionTag=fn;reactionEvents=events end')
 v.execute(chunk(tags,start,'E:AddTag("smartlevel"'))
 return v

class SwatterRegressions(unittest.TestCase):
 def test_generic_popup_skin_callbacks_remain_operational(self):
  for engine in ENGINES:
   v=popup_host(engine);v.execute('''
    S:StyleTooltips()
    for _,f in ipairs({AutoCompleteBox,FriendsTooltip,ConsolidatedBuffsTooltip})do
     f:Show();f:Show();assert(f.styleCount==2 and f.hookCount==1)
     E.Mortoize:QueueTooltipLayout(f,true)
     assert(not E.Mortoize.TooltipLayout.states[f]and not E.Mortoize.TooltipLayout.pending[f])
    end
    assert(not frames[1].scripts.OnUpdate)
    local real=Frame('GameTooltip',true);E.Mortoize:AttachTooltipLayout(real)
    assert(E.Mortoize.TooltipLayout.states[real]and real.hookCount==5)
   ''')

 def test_partial_or_broken_script_capability_is_rejected_before_hooks(self):
  for engine in ENGINES:
   v=popup_host(engine);v.execute('''
    local M=E.Mortoize;local T=M.TooltipLayout
    local partial=Frame('PartialTooltip',true);partial.supported.OnTooltipSetItem=nil
    local broken=Frame('BrokenTooltip',true);broken.HasScript=function()error('Unavailable capability')end
    local incompatible=Frame('WrongSignature',true);incompatible.HasScript=function()return'yes'end
    local missing=Frame('MissingCapability',true);missing.HasScript=nil
    for _,f in ipairs({partial,broken,incompatible,missing})do
     M:AttachTooltipLayout(f);M:QueueTooltipLayout(f,true)
     assert(not T.states[f]and not T.pending[f]and f.hookCount==0)
    end
    M:AttachTooltipLayout(nil);M:AttachTooltipLayout(42);M:AttachTooltipLayout(false);M:QueueTooltipLayout({},true)
    assert(not next(T.states)and not next(T.pending)and not frames[1].scripts.OnUpdate)
   ''')

 def test_cold_oUF_palette_updates_pet_and_group_threat_leads(self):
  for engine in ENGINES:
   v=threat_host(engine);v.execute('''
    local colors=E.oUF.colors.reaction;local original=Snapshot(colors[4])
    assert(not E.private.unitframe.enable and not colors[4].r)
    DB:ThreatBar_Update();assert(DB.StatusBars.Threat.value==60 and DB.StatusBars.Threat.visible)
    assert(DB.StatusBars.Threat.text.value:find('|cffffff00pet',1,true)and not next(DB.StatusBars.Threat.list))
    PET=false;E.GroupRoles={synthetic='TANK'};E.GroupUnitsByRole={TANK={synthetic='raid1'}}
    DB:ThreatBar_Update();assert(DB.StatusBars.Threat.value==60 and DB.StatusBars.Threat.text.value:find('|cffffff00raid1',1,true))
    assert(Snapshot(colors[4])==original and not colors[4].r and not E.private.unitframe.enable)
   ''')

 def test_custom_named_and_hybrid_colors_are_preserved_without_mutation(self):
  for engine in ENGINES:
   v=threat_host(engine);v.execute('''
    local colors=E.oUF.colors.reaction;local settings={r=0.2,g=0.4,b=0.6,a=1};E.private.unitframe.enable=true
    colors[4]=E:SetColorTable(colors[4],settings)
    for _,color in ipairs({colors[4],{r=0.2,g=0.4,b=0.6},{1,1,0,r=0.2,g=0.4,b=0.6},{0.2,0.4,0.6,r='bad'}})do
     colors[4]=color;local before=Snapshot(color);local configured=Snapshot(settings)
     local r,g,b=DB:ThreatBar_GetColor('pet');assert(r==51 and g==102 and b==153)
     DB:ThreatBar_Update();assert(DB.StatusBars.Threat.text.value:find('|cff336699pet',1,true))
     assert(reactionTag('pet')=='|cff336699'and Snapshot(color)==before and Snapshot(settings)==configured)
    end
   ''')

 def test_missing_invalid_reaction_and_class_colors_have_neutral_fallback(self):
  for engine in ENGINES:
   v=threat_host(engine);v.execute('''
    local colors=E.oUF.colors.reaction
    local function neutral()
     local r,g,b=DB:ThreatBar_GetColor('pet');assert(r==194 and g==194 and b==194)
     assert(reactionTag('pet')=='|cFFc2c2c2');DB:ThreatBar_Update();assert(not next(DB.StatusBars.Threat.list))
    end
    colors[4]=nil;neutral();REACTION=nil;neutral();REACTION=99;neutral();REACTION=4
    for _,bad in ipairs({false,'bad',{}, {r=1}, {1,1}, {r='1',g=1,b=1}, {r=0/0,g=1,b=1}, {r=math.huge,g=1,b=1},{r=-1,g=0,b=0},{2,0,0}})do colors[4]=bad;neutral()end
    IS_PLAYER=true;CLASS_COLOR=nil;local r,g,b=DB:ThreatBar_GetColor('raid1');assert(r==194 and g==194 and b==194)
    CLASS_COLOR={r=0,g=0,b=0};r,g,b=DB:ThreatBar_GetColor('raid1');assert(r==0 and g==0 and b==0)
    colors[4]={0,0,0};IS_PLAYER=false;r,g,b=DB:ThreatBar_GetColor('pet');assert(r==0 and g==0 and b==0 and reactionTag('pet')=='|cff000000')
   ''')

 def test_threat_values_roles_status_and_disappearing_units_keep_native_behavior(self):
  for engine in ENGINES:
   v=threat_host(engine);v.execute('''
    local bar=DB.StatusBars.Threat
    for _,role in ipairs({'TANK','DAMAGER'})do
     E.myrole=role
     for _,percent in ipairs({0,50,100})do
      PLAYER_PERCENT=percent;DB:ThreatBar_Update()
      assert(bar.value==(role=='TANK'and percent==100 and 60 or percent))
      assert(E.lastStatus==(role=='TANK'and 1 or 2)and bar.text.shown and bar.visible)
      assert(not next(bar.list))
     end
    end
    PLAYER_PERCENT=nil;PET=false;DB:ThreatBar_Update();assert(not bar.visible and not bar.showBar and not next(bar.list))
   ''')

 def test_reaction_tag_uses_cold_palette_and_tracks_reconfigured_colors(self):
  for engine in ENGINES:
   v=threat_host(engine);v.execute('''
    assert(reactionEvents=='UNIT_NAME_UPDATE UNIT_FACTION')
    local c=E.oUF.colors.reaction[4];local before=Snapshot(c)
    assert(reactionTag('pet')=='|cffffff00'and Snapshot(c)==before and not c.r)
    E:SetColorTable(c,{r=0.2,g=0.4,b=0.6});assert(reactionTag('pet')=='|cff336699')
    c[1],c[2],c[3],c.r,c.g,c.b=0,0,0,0,0,0;assert(reactionTag('pet')=='|cff000000')
   ''')

if __name__=='__main__':unittest.main()
