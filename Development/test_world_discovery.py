from pathlib import Path
import unittest
from test_profile_migration import Lua51,LuaJIT,ROOT
F=ROOT/'Development/Fixtures'
HOST='''
E.Mortoize={};WorldFrame=CreateFrame('Frame','WorldFrame',UIParent)
function WorldFrame:GetNumChildren()return #self.children end
function EnumerateFrames(previous)
 if not previous then return frames[1]end
 for i,frame in ipairs(frames)do if frame==previous then return frames[i+1]end end
end
begins,finishes=0,0
MortoizeStabilityMonitor={running=true,Begin=function()begins=begins+1;return begins end,Finish=function()finishes=finishes+1 end}
'''
def game(rt):
 v=rt(unpack_returned_tuples=True)
 v.execute((F/'native335.lua').read_text('utf-8-sig'));v.execute((F/'widget_host.lua').read_text('utf-8-sig'));v.execute(HOST)
 for name in ['Base','WorldScan','TreeScan']:v.execute((ROOT/f'ElvUI/Core/Mortoize/{name}.lua').read_text('utf-8-sig'))
 return v
class WorldDiscovery(unittest.TestCase):
 def test_optional_api_empty_broken_malformed_and_replacement(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     local native,hit,calls=nil,{},0
     local plate=CreateFrame('Frame',nil,WorldFrame)
     local scan=E.Mortoize:NewWorldScan('test',function(f)hit[f]=(hit[f]or 0)+1;return f.ready==true end,function()return native end)
     scan:Step();assert(scan.mode=='legacy'and hit[plate]==1)
     clock=.2;native=function()calls=calls+1;error('broken')end;scan:Step();assert(calls==1 and scan.mode=='legacy')
     clock=.4;scan:Step();assert(calls==1)
     clock=.6;native=function()return{}end;scan:Step();assert(scan.mode=='wrath'and hit[plate]==1)
     clock=.8;native=function()return{[2]=plate}end;scan:Step();assert(scan.mode=='legacy'and hit[plate]==2)
     clock=2;plate.ready=true;native=function()return{plate}end;scan:Step();assert(scan.mode=='wrath'and hit[plate]==3)
     clock=3;scan:Step();assert(hit[plate]==3)
     assert(begins==finishes)
    ''')
 def test_large_legacy_enumeration_is_sliced_and_retries_failed_processing(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     for _=1,1300 do CreateFrame('Frame',nil,WorldFrame)end
     WorldFrame.GetChildren=function()error('C vararg overflow')end
     local calls=0;local scan=E.Mortoize:NewWorldScan('overflow',function()calls=calls+1;return true end)
     scan:Step();assert(calls>0 and calls<=128 and scan.enumerating)
     for _=1,20 do scan:Step()end;assert(calls==1300 and not scan.enumerating)
     local failed=true;local f=WorldFrame.children[1]
     local retry=E.Mortoize:NewWorldScan('retry',function()if failed then error('process failure')end;return true end,function()return function()return{f}end end)
     assert(not pcall(retry.Step,retry)and not retry.seen[f]);failed=false
     retry:Step();assert(retry.seen[f]and begins==finishes)
    ''')
 def test_tree_scanner_depth_and_snapshot_failure_close_monitor_phase(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     local direct=CreateFrame('Frame',nil,WorldFrame);local nested=CreateFrame('Frame',nil,direct);local deep=CreateFrame('Frame',nil,nested)
     local found={};local tree=E.Mortoize:NewTreeScan('tree',{WorldFrame},2,function(frame)found[frame]=true end)
     while not tree:Step()do end;assert(found[direct]and found[nested]and not found[deep])
     WorldFrame.GetNumChildren=function()error('snapshot failure')end
     local scan=E.Mortoize:NewWorldScan('failure',function()end)
     assert(not pcall(scan.Step,scan)and begins==finishes)
    ''')
if __name__=='__main__':unittest.main()
