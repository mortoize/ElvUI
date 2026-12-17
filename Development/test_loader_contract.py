"""Actual TOC/XML ordering with no pre-created Mortoize namespace."""
import unittest
from loader_contract import loader_order
from test_profile_migration import ROOT, Lua51, LuaJIT

ROOTS = ['ElvUI_Libraries', 'ElvUI', 'ElvUI_Options']


def payload():
    return {p.relative_to(ROOT).as_posix(): p.read_bytes()
            for root in ROOTS for p in (ROOT/root).rglob('*') if p.is_file()}


class LoaderContract(unittest.TestCase):
    def test_native_loader_paths_and_provider_order_precede_actual_consumers(self):
        order = loader_order(payload(), ROOTS)
        base = 'ElvUI/Core/Mortoize/'
        providers = ['Base', 'OptionsNavigation', 'TooltipDiagnostics', 'TooltipLayout', 'WorldScan', 'LegacyDefaults', 'ProfileMigration', 'Bindings',
                     'ProfileCompat', 'LegacySkin', 'MinimapLease', 'TreeScan', 'RaidBuffReminder']
        for name in providers:
            self.assertEqual(order.count(base + name + '.lua'), 1)
        for consumer in ['ElvUI/Core/Modules/Nameplates/Nameplates.lua',
                         'ElvUI/Core/Modules/Misc/ChatBubbles.lua']:
            self.assertLess(order.index(base+'Base.lua'), order.index(consumer))
            self.assertLess(order.index(base+'WorldScan.lua'), order.index(consumer))
        self.assertLess(order.index(base+'LegacyDefaults.lua'), order.index(base+'ProfileMigration.lua'))
        self.assertLess(order.index(base+'ProfileMigration.lua'), order.index(base+'ProfileCompat.lua'))

    def test_old_xml_paths_and_toc_posix_paths_reject_before_normalization(self):
        original = payload()
        for file, before, after in [
            ('ElvUI/Core/General/Load_General.xml', b'..\\Mortoize\\Base.lua', b'../Mortoize/Base.lua'),
            ('ElvUI/Core/Load.xml', b'Mortoize\\ProfileMigration.lua', b'Mortoize/ProfileMigration.lua'),
            ('ElvUI/ElvUI.toc', b'Core\\Load.xml', b'Core/Load.xml'),
        ]:
            with self.subTest(file=file):
                files = dict(original)
                self.assertIn(before, files[file])
                files[file] = files[file].replace(before, after)
                with self.assertRaisesRegex(AssertionError, 'requires backslashes'):
                    loader_order(files, ROOTS)

    def test_actual_mortoize_scripts_and_discovery_register_in_cold_loader_order(self):
        files = payload();order = loader_order(files, ROOTS)
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                v=rt(unpack_returned_tuples=True)
                f=ROOT/'Development/Fixtures'
                v.execute((f/'native335.lua').read_text('utf-8-sig'))
                v.execute((f/'widget_host.lua').read_text('utf-8-sig'))
                v.execute((f/'profile_test_host.lua').read_text('utf-8-sig'))
                # AceAddon module construction and frame drawing are boundaries;
                # the providers/defaults/discovery registrations below are real.
                v.execute('''
                  assert(E.Mortoize==nil)
                  ColdDiscoveries={}
                  E.Libs={};E.moduleMap={ActionBars={StyleButton=function()end}}
                  function E:NewModule(name)local m={GetName=function()return name end};self.moduleMap[name]=m;return m end
                  function E:GetModule(name)return assert(self.moduleMap[name])end
                  function E:RegisterModule()end
                ''')
                loaded=[]
                for name in order:
                    if name in ['ElvUI/Core/Defaults/Profile.lua','ElvUI/Core/Defaults/Private.lua','ElvUI/Core/Defaults/Global.lua']:
                        v.execute(files[name].decode('utf-8-sig'),'ElvUI',v.globals().ElvUI)
                    elif name.startswith('ElvUI/Core/Mortoize/') and name.endswith('.lua'):
                        v.execute(files[name].decode('utf-8-sig'),'ElvUI',v.globals().ElvUI);loaded.append(name)
                    elif name in ['ElvUI/Core/Modules/Nameplates/Nameplates.lua','ElvUI/Core/Modules/Misc/ChatBubbles.lua']:
                        text=files[name].decode('utf-8-sig');start=text.index('local discovery = E.Mortoize:NewWorldScan(')
                        end=text.index('\nlocal function ',start)
                        # The native module's OnUpdate closure retains discovery.
                        v.execute(text[start:end]+'\nColdDiscoveries[#ColdDiscoveries+1]=discovery')
                self.assertEqual(len(loaded),13)
                self.assertEqual(v.eval('E.Mortoize:GetCapabilities().optionsNavigation'),1)
                self.assertIsNone(v.eval('E.Mortoize.TooltipDiagnostics.untilTime'))
                v.execute('''
                  assert(E.Mortoize.apiVersion==1 and E.Mortoize.ProfileMigration.schema==1)
                  assert(type(E.Mortoize.MinimapLease.Release)=='function')
                  assert(type(E.Mortoize.ProfileMigration.EnsureCurrent)=='function')
                  local n=0;for _ in pairs(E.Mortoize.scans)do n=n+1 end;assert(n==2)
                ''')


if __name__=='__main__':unittest.main()
