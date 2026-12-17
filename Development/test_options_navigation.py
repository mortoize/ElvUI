"""Actual packaged option reader and owned navigation adapter; no native pixels."""
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT
ROOT=Path(__file__).resolve().parents[1]

def load(engine):
 v=engine(unpack_returned_tuples=True)
 v.execute((ROOT/'Development/Fixtures/options_reader.lua').read_text('utf-8-sig'))
 for n in ['AceConfigRegistry','AceConfigDialog']:
  p=ROOT/f'ElvUI_Libraries/Core/Ace3/AceConfig-3.0/{n}-3.0/{n}-3.0.lua'
  v.execute(p.read_text('utf-8-sig'))
 for n in ['Base','OptionsNavigation']:
  v.execute((ROOT/f'ElvUI/Core/Mortoize/{n}.lua').read_text('utf-8-sig'))
 v.execute('''
  local function leaf(name)return{type='group',name=name,args={text={type='description',name=name}}}end
  local root={type='group',name='Product',childGroups='tree',args={general=leaf('General'),help={type='group',name='Help',args={start=leaf('Start')}},
   workshop={type='group',name='Workshop',childGroups='tab',args={tips=leaf('Tips'),appearance=leaf('Appearance')}}}}
  E.Options.args.product=root
  REG:RegisterOptionsTable('ElvUI',E.Options)
  function E:ToggleOptions()DIALOG.OpenFrames.ElvUI=DIALOG.OpenFrames.ElvUI or GUI:Create('Frame')end
 ''')
 return v

class OptionsNavigation(unittest.TestCase):
 def test_actual_hidden_tree_deep_routes_keep_product_navigation(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine)
   v.execute('''
    DIALOG:SelectGroup('ElvUI','product','help','start');RenderOptions()
    assert(Created('Label','product,help,start,text'))
    assert(not Created('TreeGroup','product')) -- actual old route reproduces the defect
    for _,path in ipairs({{'product','general'},{'product','help','start'},{'product','workshop','tips'}})do
     assert(E:MortoizeOpenOptions(path));RenderOptions()
     assert(Created('TreeGroup','product'))
     assert(Created('Label',table.concat(path,',')..',text'))
    end
    assert(E.Mortoize:GetCapabilities().optionsNavigation==1)
   ''')

 def test_native_tabs_select_plugins_and_legacy_tree_remain_native(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine)
   v.execute('''
    local product=E.Options.args.product
    product.plugins={peer={extra={type='group',name='Extra',args={text={type='description',name='Plugin'}}}}}
    assert(E.Mortoize:SelectOptionsPath('product','extra'));RenderOptions()
    assert(Created('TreeGroup','product')and Created('Label','product,extra,text'))
    for _,kind in ipairs({'tab','select'})do
     product.childGroups=kind
     assert(E.Mortoize:SelectOptionsPath('product','general'));RenderOptions()
     assert(Created(kind=='tab'and'TabGroup'or'DropdownGroup','product'))
     assert(Created('Label','product,general,text'))
    end
    product.childGroups='tree';E.Options.childGroups='tree'
    assert(E.Mortoize:SelectOptionsPath('product','help','start'));RenderOptions()
    assert(Created('Label','product,help,start,text'))
   ''')

 def test_invalid_route_and_rebuild_preserve_state_without_action_callbacks(self):
  for engine in [Lua51,LuaJIT]:
   v=load(engine)
   v.execute('''
    local count=0
    E.Options.args.product.args.general.args.danger={type='execute',name='Action',func=function()count=count+1 end}
    assert(E:MortoizeOpenOptions('product,general'));RenderOptions()
    local status=DIALOG:GetStatusTable('ElvUI',{'product'}).groups
    status.groups.help=true
    local previous=DIALOG:GetStatusTable('ElvUI',{}).groups.selected
    local ok,why=E.Mortoize:SelectOptionsPath('product','missing')
    assert(not ok and why=='unknown-path')
    assert(DIALOG:GetStatusTable('ElvUI',{}).groups.selected==previous)
    assert(not E.Mortoize:SelectOptionsPath('product','general','danger'))
    assert(not E.Mortoize:SelectOptionsPath('product','bad\001key'))
    REG:NotifyChange('ElvUI');RenderOptions();assert(count==0 and status.groups.help)
    assert(E:MortoizeOpenOptions('product,help,start'));RenderOptions()
    assert(Created('TreeGroup','product')and Created('Label','product,help,start,text'))
   ''')

if __name__=='__main__':unittest.main()
