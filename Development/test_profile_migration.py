from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'ElvUI/Core';F=ROOT/'Development/Fixtures'
def runtime(rt):
 vm=rt(unpack_returned_tuples=True);vm.execute((F/'profile_test_host.lua').read_text('utf-8-sig'))
 for name in ['Profile','Private','Global']:vm.execute((R/'Defaults'/f'{name}.lua').read_text('utf-8-sig'),'ElvUI',vm.globals().ElvUI)
 vm.execute('E.Mortoize={};E.version=7.01')
 vm.execute((R/'Mortoize/LegacyDefaults.lua').read_text('utf-8-sig'))
 text=(R/'General/Core.lua').read_text('utf-8-sig');a=text.index('do\n\tlocal function ConvertAurawatch(');b=text.index('\nfunction E:UpdateDB()',a)
 vm.execute('local E,L,V,P,G=unpack(ElvUI);local ActionBars=E:GetModule("ActionBars");local strfind=string.find\n'+text[a:b])
 vm.execute((R/'Mortoize/ProfileMigration.lua').read_text('utf-8-sig'))
 vm.execute((R/'Mortoize/Bindings.lua').read_text('utf-8-sig'))
 vm.execute('''M=E.Mortoize.ProfileMigration;old=E.Mortoize.LegacyDefaults;new={profile=P,private=V,global=G}
 old.profile.unitframe.filters={buffwatch={}};new.profile.unitframe.filters={buffwatch={}}
 old.global.unitframe.AuraBarColors={};new.global.unitframe.AuraBarColors={}
 function Context()
  local current=M.copy(new);current.profile.convertPages=true;current.profile.dbConverted=7.01
  local function facade(bundle)return setmetatable({db=bundle.profile,private=bundle.private,global=bundle.global},{__index=E})end
  return {old=old,new=new,current=current,version=7.01,native=function(bundle)E:DBConvert(facade(bundle))end,dev=function(bundle)E:DBConvertDev(facade(bundle),true)end}
 end
 function Input()return {schema=1,family='elvui6',profile=M.copy(old.profile),private=M.copy(old.private),global=M.copy(old.global)}end
 checks={};function Check(name,condition)checks[#checks+1]={name=name,passed=condition==true};if not condition then error(name)end end
 ''')
 return vm
class ProfileMigration(unittest.TestCase):
 def test_actual_native_and_profile_transformer_on_both_engines(self):
  for name,rt in [('lua51',Lua51),('luajit21',LuaJIT)]:
   with self.subTest(engine=name):
    vm=runtime(rt);vm.execute((F/'migration_cases.lua').read_text('utf-8-sig'))
    self.assertEqual(len(vm.globals().checks),50)
    self.assertTrue(all(v['passed']for _,v in vm.globals().checks.items()))
if __name__=='__main__':unittest.main()
