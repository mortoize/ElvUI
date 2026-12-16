"""Provider-owned detached normalization; no external addon payload in core."""
import unittest
from test_migration_transaction import game,Lua51,LuaJIT
class LegacyInputAdapters(unittest.TestCase):
 def test_registered_provider_runs_before_native_migration_and_archive_is_raw(self):
  for rt in [Lua51,LuaJIT]:
   v=game(rt);v.execute('''
    E.db.movers={WatchFrameMover='LEFT,UIParent,LEFT,1,2',ObjectiveFrameMover='RIGHT,UIParent,RIGHT,3,4'}
    E.db.providerOwned=true;local before=M.copy(E.db);local private=M.copy(E.private)
    local calls=0
    M:RegisterLegacyInputAdapter('fixture',1,function(profile,hints)
     calls=calls+1;assert(hints.profileName=='Legacy')
     if profile.providerOwned then profile.movers.ObjectiveFrameMover=nil end
    end)
    M:EnsureCurrent();assert(calls==1 and E.db.movers.ObjectiveFrameMover=='LEFT,UIParent,LEFT,1,2')
    assert(M.equal(ElvDB.mortoizeMigration.profiles.Legacy.profile,before))
    local snapshot=M.copy(E.db);M:EnsureCurrent();assert(calls==1 and M.equal(snapshot,E.db))
   ''')
 def test_unrecognized_collision_and_adapter_failure_are_rejected_without_writes(self):
  for rt in [Lua51,LuaJIT]:
   v=game(rt);v.execute('''
    E.db.movers={WatchFrameMover='LEFT,UIParent,LEFT,1,2',ObjectiveFrameMover='RIGHT,UIParent,RIGHT,3,4'}
    local before=M.copy({profile=E.db,private=E.private,global=E.global})
    M:RegisterLegacyInputAdapter('fixture',1,function(profile)if profile.providerOwned then profile.movers.ObjectiveFrameMover=nil end end)
    local ok,why=pcall(M.EnsureCurrent,M);assert(not ok and tostring(why):find('mover-name-collision',1,true))
    assert(M.equal(before,{profile=E.db,private=E.private,global=E.global}))
    M:RegisterLegacyInputAdapter('failure',1,function(profile)profile.test='detached';error('adapter-failure')end)
    ok,why=pcall(M.EnsureCurrent,M);assert(not ok and tostring(why):find('adapter-failure',1,true))
    assert(M.equal(before,{profile=E.db,private=E.private,global=E.global}))
   ''')
if __name__=='__main__':unittest.main()
