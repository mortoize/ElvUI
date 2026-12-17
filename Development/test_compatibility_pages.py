from pathlib import Path
import unittest
from test_options_navigation import load,Lua51,LuaJIT
ROOT=Path(__file__).resolve().parents[1]
class CompatibilityPages(unittest.TestCase):
 def test_actual_reader_languages_routes_and_original_setting_owners(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    E.locale='enUS';updates=0;E.db={mortoizeCompat={schema=1,profileFamily='elvui7'},general={reminder={enable=true,durations=true,reverse=false,position='LEFT',font='TestFont',fontSize=12,fontOutline='NONE'}}}
    E.private={mortoizeCompat={skinProviders={}}};AceGUIWidgetLSMlists={font={TestFont='TestFont'}}
    local create=GUI.Create
    function GUI:Create(kind)local w=create(self,kind);w.text={GetWidth=function()return 100 end};return w end
    function E.Mortoize:CompatFlag(section,key,fallback)local c=E.db.mortoizeCompat[section];if c and c[key]~=nil then return c[key]end;return fallback end
    for _,key in ipairs({'UpdateAll','UpdateDataTexts','UpdateMisc','UpdateDataBars','UpdateAuras','StaticPopup_Show'})do E[key]=function()updates=updates+1 end end
   ''')
   v.execute((ROOT/'ElvUI_Options/Core/Mortoize.lua').read_text('utf-8-sig'))
   v.execute('''
    local root=E.Options.args.mortoizeCompatibility;local p=root.args
    for _,language in ipairs({'enUS','huHU'})do
     p.overview.args.language.set(nil,language)
     for key,page in pairs(p)do
      assert(page.type=='group'and not page.inline)
      assert(E:MortoizeOpenOptions({'mortoizeCompatibility',key}));RenderOptions()
      assert(Created('TreeGroup','mortoizeCompatibility'))
      assert(Created('ScrollFrame'))
     end
    end
    assert(updates==0 and root.name()=='Mortoize kompatibilitás')
    p.legacy.args.actionbartransparentButtons.set(nil,true)
    assert(E.db.mortoizeCompat.actionbar.transparentButtons==true)
    p.legacy.args.tooltipIDsspellID.set(nil,true)
    assert(E.db.mortoizeCompat.tooltipIDs.spellID)
    p.legacy.args.threatPosition.set(nil,'LEFTCHAT')
    assert(E.db.mortoizeCompat.legacyFeatures.threatPosition=='LEFTCHAT')
    p.datatexts.args.timeFormat.set(nil,'%H:%M');assert(p.datatexts.args.timeFormat.get()=='%H:%M')
    p.datatexts.args.dateFormat.set(nil,'%Y');p.datatexts.args.nativeDataTexts.func()
    assert(next(E.db.mortoizeCompat.datatexts.settings)==nil)
    p.reminder.args.reverse.set(nil,true);assert(E.db.general.reminder.reverse)
    assert(p.reminder.args.font.values().TestFont=='TestFont')
    E.db.mortoizeCompat.auraGeometry={};p.native.args.nativeAura.func();assert(not E.db.mortoizeCompat.auraGeometry)
    p.native.args.nativeSkin.func();assert(not E.private.mortoizeCompat.skinProviders)
    assert(E.db.mortoizeCompat.schema==1 and E.db.mortoizeCompat.profileFamily=='elvui7')
   ''')
if __name__=='__main__':unittest.main()
