"""Actual core search index and result callback -> native options reader."""
from pathlib import Path
import unittest
from test_options_navigation import load,Lua51,LuaJIT
ROOT=Path(__file__).resolve().parents[1]
class SearchNavigation(unittest.TestCase):
 def test_actual_search_results_keep_tree_and_tabs_without_running_actions(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine);v.execute('''
    C={SearchCache={},SearchText='tips'};E.Config={C,setmetatable({},{__index=function(_,k)return k end})}
    E.Libs.ACH={Group=function(_,name,_,order,childGroups)return{type='group',name=name,order=order,childGroups=childGroups,args={}}end}
    gsub=string.gsub;gmatch=string.gmatch;strfind=string.find;strlower=string.lower;strmatch=string.match;tinsert=table.insert
    function strjoin(sep,...)return table.concat({...},sep)end
    function E:StripString(s)return s end
    local original=GUI.Create
    function GUI:Create(kind)local w=original(self,kind);w.text={GetWidth=function()return 100 end};return w end
   ''')
   v.execute((ROOT/'ElvUI_Options/Core/Search.lua').read_text('utf-8-sig'))
   v.execute('''
    C:Search_Config();assert(C.SearchCache['product,workshop,tips'])
    local actions=0
    E.Options.args.product.args.workshop.args.tips.args.action={type='execute',name='Action',func=function()actions=actions+1 end}
    for _,path in ipairs({'product,help,start','product,workshop,tips'})do
     C.Search_ButtonFunc({option={location=path}});RenderOptions()
     assert(Created('TreeGroup','product'))
     assert(Created('Label',path..',text'))
    end
    assert(actions==0)
    local owner=E.Mortoize;E.Mortoize=nil
    C.Search_ButtonFunc({option={location='product,workshop,tips'}});RenderOptions()
    assert(Created('Label','product,workshop,tips,text'))
    E.Mortoize=owner;C.Search_ButtonFunc({}) -- missing result is harmless
   ''')
if __name__=='__main__':unittest.main()
