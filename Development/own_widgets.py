"""Actual own input adapters with the native7 AceGUI registry and pool.
Frame and skin boundaries are explicit offline fixtures; no rendered acceptance.
"""
from pathlib import Path
import re,json
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
CORE=Path(__file__).resolve().parents[1]
F=CORE/'Development/Fixtures'
def load(rt):
    vm=rt(unpack_returned_tuples=True)
    vm.execute((F/'native335.lua').read_text('utf-8-sig'))
    vm.execute((F/'widget_host.lua').read_text('utf-8-sig'))
    vm.execute('LibStub=nil')
    vm.execute(next(CORE.rglob('LibStub.lua')).read_text('utf-8-sig'))
    gui=next(CORE.rglob('AceGUI-3.0.xml'))
    # Actual AceGUI plus only classes needed by input wrappers. Skin functions
    # and frame geometry are host boundaries, not claims of rendered fidelity.
    for rel in re.findall(r'<Script\s+file=["\x27]([^"\x27]+)',gui.read_text('utf-8-sig')):
        if rel=='AceGUI-3.0.lua'or any(rel.endswith('AceGUIWidget-'+name+'.lua')for name in ['EditBox-ElvUI','MultiLineEditBox-ElvUI','Slider-ElvUI','Label','CheckBox','DropDown']):
            vm.execute((gui.parent/rel.replace('\\','/')).read_text('utf-8-sig'))
    vm.execute('''E.Libs.AceGUI=LibStub('AceGUI-3.0');GUI=E.Libs.AceGUI
      checks={};function Check(name,condition)checks[#checks+1]={name=name,passed=condition==true};if not condition then error(name)end end
      function Exercise(kind)
       local nativeEdit=GUI.WidgetRegistry['EditBox-ElvUI'];local nativeMulti=GUI.WidgetRegistry['MultiLineEditBox-ElvUI'];local nativeRange=GUI.WidgetRegistry['Slider-ElvUI']
       local w=assert(GUI:Create(kind),'nil widget '..kind);Check(kind..' complete wrapper',w.frame~=nil and w.type==kind)
       local edit=w.editbox or w.editBox
       if edit then
        w:SetWidth(291);if w.SetText then w:SetText('alpha')end
        edit:SetFocus();w:SetDisabled(true);Check(kind..' disable focus',not edit:HasFocus());w:SetDisabled(false)
        local event=w.slider and'OnValueChanged'or'OnTextChanged';local called=0
        w:SetCallback(event,function()called=called+1 end)
        if w.slider then w:SetSliderValues(0,100,1);w.slider:SetValue(7);w.slider:GetScript('OnMouseUp')(w.slider)
        else edit:SetText('beta');local callback=edit:GetScript('OnTextChanged');if callback then callback(edit,true)end end
        Check(kind..' native callback',called>0)
        local frame=w.frame;GUI:Release(w);Check(kind..' release focus',not edit:HasFocus())
        local again=GUI:Create(kind);Check(kind..' own pool reused',again==w and again.frame==frame);GUI:Release(again)
       else GUI:Release(w)end
       Check(kind..' native registry unchanged',nativeEdit==GUI.WidgetRegistry['EditBox-ElvUI']and nativeMulti==GUI.WidgetRegistry['MultiLineEditBox-ElvUI']and nativeRange==GUI.WidgetRegistry['Slider-ElvUI'])
      end
      A={E=E,blue={.2,.4,.8,1},uiColors={blue={.2,.4,.8,1}},ConfigLimits={encoded=400000},Text=function(a,b)return b or a end}
      function A.StyleFont()end
      function A:Font()end;function A:UIFont()end;function A:BindFocus()end
      function A.StyleControl(edit)if edit and not edit.backdrop then nativeSkins:HandleEditBox(edit)end end
      function A:StyleEditBox(edit)nativeSkins:HandleEditBox(edit)end
      function A.SyncEditBackdrop()end
      function A:StyleInput()end;function A:ReleaseInput(edit)edit:ClearFocus()end
      function A:InputGeometry()end;function A:InputFocus()end
      E.InspectData=A;E.DeathRollMate=A
      GRM335={Enabled=true,Style=A};MortoizesAuctions=A;MortoizesRaidCooldowns=A;MortoizesRaidFails=A;MortoizesRaidHelper=A;MortoizesAutoFlood=A;MortoizesWhisperHelper=A
      MortoizeCarboniteRevisited={E=E};NS={RT=A}
      Nx={Win={Cre=function()return{}end,CrB=function()end},But={Cre=function()return{}end},Fon={Upd=function()end}}
    ''')
    return vm

CALLS={
'ElvUI_InspectData':'A:ConfigInputControl()',
'ElvUI_GearLens':'A:InputControl()',
'ElvUI_GRM':'A:RegisterInputWidgets()',
'ElvUI_GuildDKP':'A.RegisterProfileWidgets();A.RegisterConfigTextWidget()',
'ElvUI_CarboniteRevisited':'MortoizeCarboniteRevisited.UI:RegisterInputWidgets()',
'Mortoizes_RaidCooldowns':"for _,kind in ipairs({'input','multiline','range'})do A:InputWidgetControl(kind)end",
'Mortoizes_Auctions':'A:RegisterInputWidgets()',
'Mortoizes_RaidFails':'A:DesignWidgets()',
'Mortoizes_RaidHelper':'A:WidgetGUI()',
'DeathRollMate':'A:InputControl()',
'ElvUI_PlayerAlias':'A:ConfigInputControl()',
'Mortoizes_AutoFlood':'A:DesignWidgets()',
'Mortoizes_WhisperHelper':'A:Widgets()',
'Mortoizes_RealmTools':'A:OptionWidgets()'}

PATHS={'ElvUI_InspectData': ['Source/ElvUI_InspectData/HelpWindow.lua'], 'ElvUI_GearLens': ['Source/ElvUI_GearLens/InputStyle.lua'], 'ElvUI_GRM': ['Source/ElvUI_GRM/Modules/InputStyle.lua'], 'ElvUI_GuildDKP': ['Source/ElvUI_GuildDKP/ConfigSharingUI.lua', 'Source/ElvUI_GuildDKP/ProfileWidgets.lua'], 'ElvUI_CarboniteRevisited': ['Source/ElvUI_CarboniteRevisited/UIStyle.lua'], 'Mortoizes_RaidCooldowns': ['Source/Mortoizes_RaidCooldowns/InputFocus.lua'], 'Mortoizes_Auctions': ['Source/Mortoizes_Auctions/InputStyle.lua'], 'Mortoizes_RaidFails': ['Source/Mortoizes_RaidFails/Options.lua'], 'Mortoizes_RaidHelper': ['Source/Mortoizes_RaidHelper/UI/Widgets.lua'], 'DeathRollMate': ['Source/DeathRollMate/InputStyle.lua'], 'ElvUI_PlayerAlias': ['Source/ElvUI_PlayerAlias/HelpWindow.lua'], 'Mortoizes_AutoFlood': ['Source/Mortoizes_AutoFlood/Options.lua'], 'Mortoizes_WhisperHelper': ['Source/Mortoizes_WhisperHelper/Options.lua'], 'Mortoizes_RealmTools': ['Source/Mortoizes_RealmTools/UI/Options.lua']}

def probe(rt,name,read):
 vm=load(rt);before=set(vm.eval('GUI.WidgetRegistry').keys())
 for path in PATHS[name]:vm.execute(read(path),name,vm.globals().NS if name=='Mortoizes_RealmTools'else vm.globals().A)
 vm.execute(CALLS[name])
 kinds=sorted(k for k in set(vm.eval('GUI.WidgetRegistry').keys())-before if not any(t in k.lower()for t in ['section','stage','consumable','color']))
 if name=='Mortoizes_RaidHelper':
  vm.execute("""local calls=0;local edit=A:MultiInput(UIParent,'Text',0,0,300,120,function()calls=calls+1 end)
    local w=edit.mrhWidget;Check('RaidHelper native multiline acquired',w~=nil and w.scrollFrame~=nil)
    edit:SetText('changed');edit:GetScript('OnTextChanged')(edit,true);Check('RaidHelper callback preserved',calls>0)
    GUI:Release(w);Check('RaidHelper release clears focus',not edit:HasFocus())""")
 else:
  assert kinds,'No own input widgets registered'
  for kind in kinds:vm.globals().Exercise(kind)
 return len(vm.globals().checks)
