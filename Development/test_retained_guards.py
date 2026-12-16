import re,unittest
from test_profile_migration import Lua51,LuaJIT,ROOT
class RetainedGuards(unittest.TestCase):
 def test_original_spell_tuple_optional_native_and_aurabar_color_conversion(self):
  source=(ROOT/'ElvUI/Core/General/API.lua').read_text('utf-8-sig')
  source=source[source.index('do\n\tfunction E:GetSpellInfo('):source.index('\nend',source.index('do\n\tfunction E:GetSpellInfo('))+4]
  from test_profile_migration import runtime
  for rt in [Lua51,LuaJIT]:
   v=runtime(rt);v.execute('''
    LegacyCalls=0
    function GetSpellInfo(id)LegacyCalls=LegacyCalls+1;if id=='missing'then return end;return 'Frostbolt','Rank 1','ICON',50,false,0,2500,0,30 end
    function GetSpellLink()return '|Hspell:116|h[Frostbolt]|h'end
   ''');v.execute('local E=_G.E;local GetSpellInfo=GetSpellInfo;local type,tonumber=type,tonumber\n'+source)
   v.execute('''
    local info=E:GetSpellInfo(116);assert(info.castTime==2500 and info.minRange==0 and info.maxRange==30 and info.spellID==116)
    assert(E:GetSpellInfo('Frostbolt').spellID==116 and E:GetSpellInfo('missing')==nil and E:GetSpellInfo(nil)==nil)
    local input=Input();input.global.unitframe.AuraBarColors.Frostbolt={r=.1,g=.2,b=.3}
    local result=M:Stage(input,Context());assert(result.global.unitframe.AuraBarColors[116].color.g==.2 and result.global.unitframe.AuraBarColors.Frostbolt==nil)
    local function fallback(fn)C_Spell={GetSpellInfo=fn};local before=LegacyCalls;assert(E:GetSpellInfo(116).castTime==2500 and LegacyCalls==before+1)end
    fallback(function()error('broken')end);fallback(function()return {name='wrong',castTime=0/0}end)
    C_Spell={GetSpellInfo=function()return nil end};local before=LegacyCalls;assert(E:GetSpellInfo(116)==nil and LegacyCalls==before)
    C_Spell.GetSpellInfo=function()return{name='Native',iconID='NATIVE',castTime=2000,minRange=0,maxRange=40,spellID=116}end
    local n=E:GetSpellInfo(116);assert(n.name=='Native'and n.castTime==2000 and n.maxRange==40 and LegacyCalls==before)
    C_Spell={};assert(E:GetSpellInfo(116).castTime==2500)
   ''')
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
