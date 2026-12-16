from pathlib import Path
import unittest
from test_profile_migration import runtime,Lua51,LuaJIT,ROOT

HOST=r'''
strmatch=string.match
function UnitName()return'Tester'end
function UnitClass()return'Paladin','PALADIN'end
function UnitRace()return'Human','Human'end
function UnitFactionGroup()return'Alliance'end
function GetRealmName()return'Test Realm'end
function GetLocale()return'enUS'end
function GetCVar()return'eu'end
function InCombatLockdown()return false end
keySet=1;KeyMaps={[1]={F1='ELVUIBAR6BUTTON1',F2='CLICK ElvUI_Bar2Button5:LeftButton',F3='MULTIACTIONBAR1BUTTON2'},[2]={C1='ELVUIBAR6BUTTON2'}}
SetCalls,SaveCalls=0,0
function GetCurrentBindingSet()return keySet end
function GetBindingKey(command)
 local keys={};for key,value in pairs(KeyMaps[keySet])do if value==command then keys[#keys+1]=key end end;table.sort(keys);return unpack(keys)
end
function GetBindingAction(key)return KeyMaps[keySet][key]or''end
function SetBinding(key,command)
 SetCalls=SetCalls+1
 if failSet and SetCalls==failSet then failSet=nil;return nil end
 KeyMaps[keySet][key]=command;return true
end
function SaveBindings(set)
 assert(set==keySet);SaveCalls=SaveCalls+1
 if failSave then failSave=nil;return false end
end
for button=1,12 do
 _G['BINDING_NAME_ELVUIBAR2BUTTON'..button]='Bar2'
 for bar=7,10 do _G['BINDING_NAME_ELVUIBAR'..bar..'BUTTON'..button]='Extra'end
end
'''

def game(rt):
    vm=runtime(rt);vm.execute(HOST)
    lib=ROOT/'ElvUI_Libraries/Core'
    for name in ['LibStub/LibStub.lua','CallbackHandler-1.0/CallbackHandler-1.0.lua','Ace3/AceDB-3.0/AceDB-3.0.lua']:
        vm.execute((lib/name).read_text('utf-8-sig'))
    vm.execute('''
      local input=Input();input.profile.dbConverted=6.09
      ElvDB={profiles={Legacy=input.profile},global=input.global,profileKeys={['Tester - Test Realm']='Legacy'}}
      ElvPrivateDB={profiles={Legacy=input.private},profileKeys={['Tester - Test Realm']='Legacy'}};ElvCharacterDB={}
      E.data=LibStub('AceDB-3.0'):New('ElvDB',{profile=P,global=G},'Legacy')
      E.charSettings=LibStub('AceDB-3.0'):New('ElvPrivateDB',{profile=V},'Legacy')
      E.db,E.global,E.private=E.data.profile,E.data.global,E.charSettings.profile
      Child=E.data:RegisterNamespace('Peer',{profile={untouched=17}});Child.profile.marker='peer'
      Before={profile=M.copy(E.db),private=M.copy(E.private),global=M.copy(E.global),keys=M.copy(KeyMaps)}
      Identity={profile=E.db,actionbar=E.db.actionbar,private=E.private,global=E.global,child=Child.profile}
    ''')
    return vm

class MigrationTransaction(unittest.TestCase):
    def test_native_acedb_commit_identity_archive_and_both_binding_sets(self):
        for engine in [Lua51,LuaJIT]:
            with self.subTest(engine=engine):
                vm=game(engine)
                vm.execute('''
                  M:EnsureCurrent()
                  assert(E.db==Identity.profile and E.db.actionbar==Identity.actionbar and E.private==Identity.private and E.global==Identity.global)
                  assert(Child.profile==Identity.child and Child.profile.marker=='peer')
                  assert(KeyMaps[1].F1=='ELVUIBAR2BUTTON1'and KeyMaps[1].F2=='CLICK ElvUI_Bar5Button5:LeftButton'and KeyMaps[1].F3=='MULTIACTIONBAR1BUTTON2')
                  assert(E.db.mortoizeCompat.profileFamily=='elvui7'and E.db.dbConverted==7.01 and SaveCalls==1)
                  assert(M.equal(ElvDB.mortoizeMigration.profiles.Legacy.profile,Before.profile))
                  local saved=M.copy(E.db);M:EnsureCurrent();assert(SaveCalls==1 and M.equal(saved,E.db))
                  keySet=2;M:EnsureCurrent();assert(KeyMaps[2].C1=='ELVUIBAR2BUTTON2'and SaveCalls==2)
                  keySet=1;M:EnsureCurrent();assert(KeyMaps[1].F2=='CLICK ElvUI_Bar5Button5:LeftButton'and SaveCalls==2)
                ''')

    def test_binding_write_or_save_failure_restores_native_scopes_and_keys(self):
        for engine in [Lua51,LuaJIT]:
            for failure in ['failSet=2','failSave=true']:
                with self.subTest(engine=engine,failure=failure):
                    vm=game(engine);vm.execute(failure)
                    vm.execute('''
                      local ok,why=pcall(M.EnsureCurrent,M);assert(not ok and why)
                      assert(M.equal(E.db,Before.profile)and M.equal(E.private,Before.private)and M.equal(E.global,Before.global))
                      assert(M.equal(KeyMaps,Before.keys)and not ElvCharacterDB.ConvertKeybindings and not ElvDB.mortoizeBindingMigration)
                      assert(E.db==Identity.profile and Child.profile==Identity.child and not M.busy)
                      M:EnsureCurrent();assert(E.db.dbConverted==7.01 and KeyMaps[1].F1=='ELVUIBAR2BUTTON1')
                    ''')

    def test_newer_markers_and_invalid_binding_scope_are_rejected_before_writes(self):
        for engine in [Lua51,LuaJIT]:
            for mutate in ["E.private.mortoizeCompat={schema=2}","E.global.mortoizeMigration={schema=1,profileFamily='elvui8'}",'keySet=3']:
                with self.subTest(engine=engine,mutate=mutate):
                    vm=game(engine);vm.execute(mutate)
                    vm.execute('''
                      local before=M.copy({profile=E.db,private=E.private,global=E.global})
                      assert(not pcall(M.EnsureCurrent,M))
                      assert(M.equal(before,{profile=E.db,private=E.private,global=E.global})and SetCalls==0 and SaveCalls==0)
                    ''')

if __name__=='__main__':unittest.main()
