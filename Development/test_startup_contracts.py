"""Load-time plugin exports and pre-ActionBars migration, on both Lua engines."""
import unittest
import xml.etree.ElementTree as ET
from test_profile_migration import ROOT, Lua51, LuaJIT
from test_migration_transaction import game


def engine_export(rt):
    vm = rt(unpack_returned_tuples=True)
    # Explicit AceAddon constructor boundary: execute the real core export code,
    # without pretending that the later module initialization has happened.
    vm.execute('''
      function UnitClass()return 'Paladin','PALADIN'end
      function GetLocale()return 'enUS'end
      function GetBuildInfo()return '3.3.5','12340','',30300 end
      function GetAddOnMetadata()return nil end
      local ace={};function ace:NewAddon(name,...)return {name=name}end
      local callback={};function callback:New(owner)return {owner=owner}end
      function LibStub(name)
       if name=='AceAddon-3.0'then return ace,1 end
       assert(name=='CallbackHandler-1.0');return callback
      end
    ''')
    namespace = vm.table()
    vm.execute((ROOT/'ElvUI_Libraries/Core/oUF/init.lua').read_text('utf-8-sig'),
               'ElvUI_Libraries', namespace)
    # oUF's renderer exports this very instance under the TOC's X-oUF name.
    vm.globals().ElvUF = namespace.oUF
    text = (ROOT/'ElvUI/Core/Init.lua').read_text('utf-8-sig')
    vm.execute(text[:text.index('\nE.ActionBars = E:NewModule(')], 'ElvUI', vm.table())
    return vm


class StartupContracts(unittest.TestCase):
    def test_legacy_and_native_plugin_exports_share_framework_and_tags_during_load(self):
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                vm = engine_export(rt)
                vm.execute('''
                  local E=unpack(ElvUI)
                  assert(ElvUI.oUF==E.oUF and E.oUF==ElvUF)
                  assert(not E.ActionBars and not E.db)
                  E.oUF.Tags={Events={},Methods={}}
                  local old=assert(ElvUI.oUF,'ElvUI was unable to locate oUF.')
                  old.Tags.Events['legacy:probe']='UNIT_HEALTH'
                  old.Tags.Methods['legacy:probe']=function(unit)return unit end
                  assert(E.oUF.Tags.Events['legacy:probe']=='UNIT_HEALTH')
                  assert(E.oUF.Tags.Methods['legacy:probe']('player')=='player')
                ''')

    def test_migration_precedes_real_actionbar_display_labels(self):
        text = (ROOT/'ElvUI/Core/Modules/ActionBars/ActionBars.lua').read_text('utf-8-sig')
        start = text.index('function AB:Initialize()')
        end = text.index('\n\tif not E.private.actionbar.enable then', start)
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                vm = game(rt)
                vm.execute('''
                  assert(BINDING_NAME_ELVUIBAR2BUTTON1==nil)
                  M:EnsureCurrent()
                  assert(KeyMaps[1].F1=='ELVUIBAR2BUTTON1'and SaveCalls==1)
                  assert(BINDING_NAME_ELVUIBAR2BUTTON1==nil)
                  AB={};format=string.format
                ''')
                vm.execute(text[start:end]+'\nend;AB:Initialize()')
                vm.execute("assert(BINDING_NAME_ELVUIBAR2BUTTON1=='ActionBar 2 Button 1')")

    def test_all_named_targets_match_actual_binding_xml_without_labels(self):
        declared = {b.attrib['name'] for b in ET.parse(ROOT/'ElvUI/Bindings.xml').iter('Binding')
                    if b.attrib['name'].startswith('ELVUIBAR')}
        self.assertEqual(len(declared), 60)
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                vm = game(rt)
                vm.execute('''
                  KeyMaps[1]={}
                  for button=1,12 do
                   local name='ELVUIBAR6BUTTON'..button;KeyMaps[1][name]=name
                   for bar=7,10 do
                    name='EXTRABAR'..bar..'BUTTON'..button;KeyMaps[1][name]=name
                   end
                  end
                  plan=M:PlanNativeBindings(true);assert(SetCalls==0 and SaveCalls==0)
                ''')
                actual = {entry['after'] for _, entry in vm.globals().plan.changes.items()}
                self.assertEqual(actual, declared)
                vm.execute('''
                  M:ApplyNativeBindings(plan);assert(SetCalls==60 and SaveCalls==1)
                  for key in pairs(KeyMaps[1])do assert(KeyMaps[1][key]==M.command(key))end
                ''')

    def test_fake_display_label_cannot_authorize_unknown_command(self):
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                vm = game(rt)
                vm.execute('''
                  M.command=function()return 'ELVUIBAR99BUTTON1'end
                  BINDING_NAME_ELVUIBAR99BUTTON1='Misleading label'
                  local ok,why=pcall(M.PlanNativeBindings,M,true)
                  assert(not ok and why:find('Missing native command:',1,true))
                  assert(SetCalls==0 and SaveCalls==0 and M.equal(KeyMaps,Before.keys))
                ''')


if __name__ == '__main__':
    unittest.main()
