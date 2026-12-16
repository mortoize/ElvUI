import re,unittest
from test_profile_migration import Lua51,LuaJIT,ROOT
class RetainedGuards(unittest.TestCase):
 def test_actual_option_conditions_preserve_class_and_timestamp_boundaries(self):
  action=(ROOT/'ElvUI_Options/Core/ActionBars.lua').read_text('utf-8-sig')
  expression=re.search(r'AB:PositionAndSizeTotemBar\(\)\s*end, function\(\)\s*return (.*?)\s*end\)',action,re.S)[1]
  chat=(ROOT/'ElvUI_Options/Core/Chat.lua').read_text('utf-8-sig')
  toggle=chat[chat.index('General.args.timestampGroup.args.useCustomTimeColor ='):chat.index('General.args.timestampGroup.args.customTimeColor =')]
  color=chat[chat.index('General.args.timestampGroup.args.customTimeColor ='):]
  toggle=re.search(r'function\(\)\s*return (.*?)\s*end',toggle,re.S)[1]
  color=re.search(r'function\(\)\s*return (.*?)\s*end',color,re.S)[1]
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=engine();v.execute('E={ActionBars={},db={chat={}}}')
    v.execute('function Totem()return '+expression+' end;function Toggle()return '+toggle+' end;function Color()return '+color+' end')
    v.execute('''
     for _,class in ipairs({'SHAMAN','MAGE','WARRIOR'})do
      E.myclass=class;E.ActionBars.Initialized=false;assert(Totem())
      E.ActionBars.Initialized=true;assert(Totem()==(class~='SHAMAN'))
     end
     for _,custom in ipairs({true,false})do E.db.chat.timeStampFormat='NONE';E.db.chat.useCustomTimeColor=custom;assert(Toggle()and Color())end
     E.db.chat.timeStampFormat='%H:%M';E.db.chat.useCustomTimeColor=false;assert(not Toggle()and Color())
     E.db.chat.useCustomTimeColor=true;assert(not Toggle()and not Color())
    ''')
 def test_actual_nameplate_geometry_guard_falls_back_without_rewriting_profile(self):
  source=(ROOT/'ElvUI/Core/Modules/Nameplates/Elements/HealthBar.lua').read_text('utf-8-sig')
  source=source[source.index('local function geometryNumber('):source.index('function NP:Configure_HealthBar(frame,')]
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=engine();v.execute('''
     NP={db={units={ENEMY_NPC={health={width=200,height=20}}}}};P={nameplates={units={ENEMY_NPC={health={width=180,height=18}}}}}
     frame={UnitType='ENEMY_NPC',Health={SetWidth=function(self,n)self.width=n end,SetHeight=function(self,n)self.height=n end}}
    ''');v.execute(source)
    v.execute('''
     NP:Configure_HealthBarScale(frame,1.5,true);assert(frame.Health.width==300 and frame.Health.height==30)
     NP.db.units.ENEMY_NPC.health.width='bad';NP.db.units.ENEMY_NPC.health.height=0/0
     NP:Configure_HealthBarScale(frame,1,true);assert(frame.Health.width==180 and frame.Health.height==18)
     assert(NP.db.units.ENEMY_NPC.health.width=='bad'and NP.db.units.ENEMY_NPC.health.height~=NP.db.units.ENEMY_NPC.health.height)
     for _,scale in ipairs({0,-1,math.huge,0/0})do assert(NP:Configure_HealthBarScale(frame,scale,true)==false)end
     assert(frame.Health.width==180 and frame.Health.height==18 and NP:Configure_HealthBarScale(nil,1,true)==false)
    ''')
if __name__=='__main__':unittest.main()
