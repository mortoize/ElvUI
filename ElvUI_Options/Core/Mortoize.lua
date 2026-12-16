local E=unpack(ElvUI)
local M=E.Mortoize
local args={}
local function flag(order,name,section,key,default)
 args[section..key]={type='toggle',order=order,name=name,
  get=function()return M:CompatFlag(section,key,default)end,
  set=function(_,value)
   E.db.mortoizeCompat=E.db.mortoizeCompat or{schema=1,profileFamily='elvui7'}
   local c=E.db.mortoizeCompat;c[section]=c[section]or{};c[section][key]=value;E:UpdateAll(true)
  end}
end
args.description={type='description',order=1,name='ElvUI 6 profile preferences retained in this profile. Native ElvUI 7 settings remain available in their usual pages. Install Core, Libraries and Options from the same Mortoize package.'}
flag(2,'Transparent action buttons','actionbar','transparentButtons',false)
flag(3,'Transparent action bar backdrops','actionbar','transparentBackdrops',false)
flag(4,'Quest item border colors','bagColors','questItemColors',true)
flag(5,'NPC ID','tooltipIDs','npcID',false)
flag(6,'Spell ID','tooltipIDs','spellID',false)
flag(7,'Totem tracker in this profile','legacyFeatures','totemTrackerEnabled',true)
flag(8,'Automatic green BoE rolls','legacyFeatures','autoRoll',false)
flag(9,'Lock chat positions','chat','lockPositions',true)
for i,key in ipairs({'timeFormat','dateFormat'})do
 args[key]={type='input',order=10+i,name=key=='timeFormat'and'Time format (strftime)'or'Date format (strftime)',
  get=function()local c=E.db.mortoizeCompat;return c and c.datatexts and c.datatexts.settings[key]or''end,
  set=function(_,value)
   if #value>128 then return end
   local c=E.db.mortoizeCompat;c.datatexts=c.datatexts or{};c.datatexts.settings=c.datatexts.settings or{}
   c.datatexts.settings[key]=value~=''and value or nil;E:UpdateDataTexts()
  end}
end
args.reminder={type='group',order=20,name='Raid buff reminder',inline=true,args={}}
for i,key in ipairs({'enable','durations','reverse'})do
 args.reminder.args[key]={type='toggle',order=i,name=key,get=function()return E.db.general.reminder[key]end,
  set=function(_,value)E.db.general.reminder[key]=value;E:UpdateMisc()end}
end
args.nativeDataTexts={type='execute',order=30,name='Use native shared datatext preferences',
 func=function()local c=E.db.mortoizeCompat;if c and c.datatexts then c.datatexts.settings={}end;E:UpdateDataTexts()end}
args.threatPosition={type='select',order=31,name='Threat bar position',values={LEFTCHAT='Left chat datatext panel',RIGHTCHAT='Right chat datatext panel',NATIVE='Native mover'},
 get=function()return M:CompatFlag('legacyFeatures','threatPosition','NATIVE')end,
 set=function(_,value)local c=E.db.mortoizeCompat;c.legacyFeatures=c.legacyFeatures or{};c.legacyFeatures.threatPosition=value~='NATIVE'and value or nil;E:UpdateDataBars()end}
args.nativeAura={type='execute',order=32,name='Use native aura bar dimensions',func=function()local c=E.db.mortoizeCompat;if c then c.auraGeometry=nil end;E:UpdateAuras()end}
args.nativeSkin={type='execute',order=33,name='Use native button skin settings',func=function()local c=E.private.mortoizeCompat;if c then c.skinProviders=nil end;E:StaticPopup_Show('PRIVATE_RL')end}
args.reminder.args.position={type='select',order=4,name='Position',values={LEFT='Left',RIGHT='Right'},get=function()return E.db.general.reminder.position end,set=function(_,value)E.db.general.reminder.position=value;E:UpdateMisc()end}
args.reminder.args.font={type='select',order=5,name='Font',dialogControl='LSM30_Font',values=AceGUIWidgetLSMlists.font,get=function()return E.db.general.reminder.font end,set=function(_,value)E.db.general.reminder.font=value;E:UpdateMisc()end}
args.reminder.args.fontSize={type='range',order=6,name='Font size',min=5,max=40,step=1,get=function()return E.db.general.reminder.fontSize end,set=function(_,value)E.db.general.reminder.fontSize=value;E:UpdateMisc()end}
args.reminder.args.fontOutline={type='select',order=7,name='Font outline',values={NONE='None',OUTLINE='Outline',THICKOUTLINE='Thick outline',MONOCHROMEOUTLINE='Monochrome outline'},get=function()return E.db.general.reminder.fontOutline end,set=function(_,value)E.db.general.reminder.fontOutline=value;E:UpdateMisc()end}
E.Options.args.mortoizeCompatibility={type='group',name='Mortoize compatibility',order=98,args=args}
