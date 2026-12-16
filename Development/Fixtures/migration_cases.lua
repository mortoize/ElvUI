
local input,ctx=Input(),Context()
local p,v,g=input.profile,input.private,input.global
for i=1,6 do p.actionbar['bar'..i].marker='bar'..i;p.actionbar['bar'..i].buttonsize=30+i end
p.actionbar.hotkeytext=false;p.actionbar.macrotext=false
p.actionbar.barTotem.enabled=false;p.actionbar.barTotem.buttonsize=39;p.actionbar.barTotem.buttonspacing=7
p.movers={WatchFrameMover='LEFT,WatchFrameHolder,RIGHT,3,4',ElvBar_Totem='TOP,UIParent,TOP,11,12',TotemBarMover='BOTTOM,UIParent,BOTTOM,13,14',Custom='LEFT,ElvUI_Bar2,RIGHT,17,19'}
p.auras.buffs.countFontsize=23;p.auras.buffs.countFontSize=24;p.auras.debuffs.durationFontSize=21;p.auras.barWidth=29;p.auras.barHeight=11
p.general.totems.enable=false;p.general.watchFrameHeight=517;p.tooltip.npcID=true;p.tooltip.spellID=false
p.unitframe.units.player.castbar.hidetext=true;p.tooltip.itemCount='BANK_ONLY'
p.chat.channelAlerts.OFFICER=false;p.chat.channelAlerts.BATTLEGROUND=true
p.databars.experience.textSize=17
p.databars.experience.questXP={questCompletedOnly=false,questCurrentZoneOnly=true,color={r=.1,g=.2,b=.3},tooltip=false}
v.cooldown={enable=false};v.general.gameMenuScale=.79
g.unitframe.spellRangeCheck={[123]=false,[456]=true}
g.dtbars={DTB2_Mortoize={slots=5,strata='HIGH',hide=true,anchor='TOP',point='TOP',x=7,y=-9},DTB2_Unconfigured={slots=2}}
p.dtbars={DTB2_Mortoize={enable=false,width=177,height=19,growth='VERTICAL',mouseover=true,border=false,transparent=true,combatHide=true,vehicleHide=true}}
p.CustomTweaks={ClickThroughActionBars={bar2=true,bar3=false,bar5=false,bar6=true},BagsTextFormat={textFormat='FREE'}}
p.general.minimap.icons.vehicleLeave={scale=1.5,position='BOTTOMRIGHT',xOffset=9,yOffset=11,hide=true}
p.datatexts.panels.DTB2_Mortoize={farleft='1',left='2',middle='3',right='4',farright='5'}
p.datatexts.minimapTop=true;p.datatexts.panels.TopMiniPanel='TopText'
p.diagnostic={nested={owner='local'}};p.diagnostic.alias=p.diagnostic.nested
input.bindings={commands={ELVUIBAR6BUTTON1={'SHIFT-1'},['CLICK ElvUI_Bar2Button5:LeftButton']={'CTRL-Q'},MULTIACTIONBAR1BUTTON2={'F2'},EXTRABAR10BUTTON12={}}}
ctx.bindingRegistry={ELVUIBAR2BUTTON1=true,['CLICK ElvUI_Bar5Button5:LeftButton']=true,MULTIACTIONBAR1BUTTON2=true,ELVUIBAR10BUTTON12=true}
local before=M.copy(input);local globalE=E
local out=M.stage(input,ctx)
Check('inputs and global engine untouched',M.equal(before,input)and E==globalE)
Check('bar permutation independent markers',out.profile.actionbar.bar2.marker=='bar6'and out.profile.actionbar.bar3.marker=='bar5'and out.profile.actionbar.bar5.marker=='bar2'and out.profile.actionbar.bar6.marker=='bar3')
Check('native geometry conversion',out.profile.actionbar.bar5.buttonSize==32 and out.profile.actionbar.bar2.buttonSize==36)
Check('global display flags fan out',out.profile.actionbar.bar5.hotkeytext==false and out.profile.actionbar.bar3.macrotext==false)
Check('totem dimensions and disable state',out.profile.actionbar.totemBar.enable==false and out.profile.actionbar.totemBar.buttonSize==39 and out.profile.actionbar.totemBar.spacing==7)
Check('simultaneous mover rename and relative remap',out.profile.movers.TotemBarMover=='TOP,UIParent,TOP,11,12'and out.profile.movers.TotemTrackerMover=='BOTTOM,UIParent,BOTTOM,13,14'and out.profile.movers.Custom=='LEFT,ElvUI_Bar5,RIGHT,17,19'and out.profile.movers.ObjectiveFrameMover=='LEFT,ObjectiveFrameHolder,RIGHT,3,4')
Check('aura explicit font and non-square geometry retained',out.profile.auras.buffs.countFontSize==24 and out.profile.auras.debuffs.timeFontSize==21 and out.profile.mortoizeCompat.auraGeometry.barHeight==11)
Check('aura steady-state anchor offsets',out.profile.auras.buffs.countXOffset==p.auras.countXOffset-1 and out.profile.auras.buffs.timeXOffset==p.auras.timeXOffset+1)
Check('private cross-scope moves explicit',out.profile.cooldown.enable==false and out.profile.general.gameMenuScale==.79 and out.private.cooldown==nil)
Check('profile-only totem gate retained',out.profile.mortoizeCompat.legacyFeatures.totemTrackerEnabled==false)
Check('ID independent mask',out.profile.mortoizeCompat.tooltipIDs.npcID==true and out.profile.mortoizeCompat.tooltipIDs.spellID==false)
Check('native item-count and dev castbar conversion',out.profile.tooltip.itemCount.bank==true and out.profile.tooltip.itemCount.bags==false and out.profile.unitframe.units.player.castbar.hideName==true and out.profile.unitframe.units.player.castbar.hideTime==true)
Check('chat and objective field policies',out.profile.chat.channelAlerts.OFFICER==false and out.profile.general.objectiveFrameHeight==517)
Check('XP formatting and options',out.profile.databars.experience.fontSize==17 and out.profile.databars.experience.questCurrentZoneOnly==true and out.profile.mortoizeCompat.databars.experience.questTooltip==false)
Check('range-check false entries retained',out.global.unitframe.rangeCheck[123]==false and out.global.unitframe.rangeCheck[456]==true)
Check('five-slot panel order',table.concat(out.profile.datatexts.panels.DTB2_Mortoize,',')=='1,2,3,4,5')
Check('panel global identity and profile view',out.global.datatexts.customPanels.DTB2_Mortoize.numPoints==5 and out.global.datatexts.customPanels.DTB2_Mortoize.frameStrata=='HIGH'and out.profile.dtbars.DTB2_Mortoize.height==19)
Check('custom panel enable and omitted profile defaults',out.profile.datatexts.panels.DTB2_Mortoize.enable==false and out.profile.datatexts.panels.DTB2_Unconfigured.enable==true and #out.profile.datatexts.panels.DTB2_Unconfigured==2)
Check('custom panel original anchor and background policy',out.profile.movers.DTPanelDTB2_MortoizeMover=='TOP,ElvUIParent,TOP,7,-9'and out.global.datatexts.customPanels.DTB2_Mortoize.backdrop==false)
Check('plugin click-through uses same bar permutation',out.profile.CustomTweaks.ClickThroughActionBars.bar5==true and out.profile.CustomTweaks.ClickThroughActionBars.bar6==false and out.profile.CustomTweaks.ClickThroughActionBars.bar2==true)
Check('vehicle legacy size hide and minimap anchor',out.profile.actionbar.vehicleExitButton.size==39 and out.profile.actionbar.vehicleExitButton.enable==false and out.profile.movers.VehicleLeaveButton=='BOTTOMRIGHT,Minimap,BOTTOMRIGHT,9,11')
Check('legacy mini-panels kept distinct',out.profile.mortoizeCompat.datatexts.miniPanels.TopMiniPanel.text=='TopText'and out.profile.datatexts.panels.MinimapPanel.enable==false)
Check('unknown settings and shared references retained',out.profile.diagnostic.nested==out.profile.diagnostic.alias and out.profile.diagnostic.nested.owner=='local')
Check('bindings command translation',out.bindings.commands.ELVUIBAR2BUTTON1[1]=='SHIFT-1'and out.bindings.commands['CLICK ElvUI_Bar5Button5:LeftButton'][1]=='CTRL-Q'and out.bindings.commands.MULTIACTIONBAR1BUTTON2[1]=='F2'and next(out.bindings.commands.ELVUIBAR10BUTTON12)==nil)
local out2=M.stage(out,ctx)
Check('second stage idempotent including provenance',M.equal(out,out2))
local a=M.panelView(out.global.datatexts.customPanels.DTB2_Mortoize,out.profile.dtbars.DTB2_Mortoize)
local b=M.panelView(out.global.datatexts.customPanels.DTB2_Mortoize,{width=303,height=27,growth='HORIZONTAL'})
Check('panel profile switching does not mutate global',a.height==95 and b.height==27 and a.width==177 and b.width==303 and out.global.datatexts.customPanels.DTB2_Mortoize.width==300)
do
 local global=M.copy(out.global);global.datatexts.settings={Time={localTime=false},Gold={goldCoins=false},Bags={textFormat='USED'}}
 local before=M.copy(global);local time=M.dataTextSettings('Time',global,out.profile);local gold=M.dataTextSettings('Gold',global,out.profile)
 Check('effective DataText preferences preserve scope and realm time inversion',time.localTime==true and time.legacyTimeFormat==p.datatexts.timeFormat and gold.goldCoins==p.datatexts.goldCoins and M.equal(global,before))
 Check('native Bags formats obey own feature gate',M.dataTextSettings('Bags',global,out.profile,{CustomTweaks={BagsTextFormat=true}}).textFormat=='FREE'and M.dataTextSettings('Bags',global,out.profile,{}).textFormat=='USED')
end
for n=1,5 do
 local x=Input();x.global.dtbars={DTB2_Test={slots=n}};x.profile.datatexts.panels.DTB2_Test={farleft='A',left='B',middle='C',right='D',farright='E'}
 local y=M.stage(x,Context());Check('slot shape '..n,#y.profile.datatexts.panels.DTB2_Test==n)
end
local function Reject(name,mutate,expected)
 local x,c=Input(),Context();mutate(x,c);local snapshot=M.copy(x)
 local ok,err=pcall(M.stage,x,c);Check(name,not ok and tostring(err):find(expected,1,true)~=nil and M.equal(snapshot,x))
end
Reject('unknown source rejected',function(x)x.family='unknown'end,'source-family-required')
Reject('future input schema rejected',function(x)x.schema=99 end,'future-input-schema')
Reject('future compatibility schema rejected',function(x)x.profile.mortoizeCompat={schema=99}end,'future-compat-schema')
do local x=Input();x.profile.foo=0/0;local ok,err=pcall(M.stage,x,Context());Check('nonfinite rejected before writes',not ok and tostring(err):find('nonfinite-value',1,true)~=nil and x.profile.foo~=x.profile.foo and x.profile.convertPages==nil)end
Reject('scope effect rejected before writes',function(x,c)x.selected={profile=true};c.current.private=M.copy(x.private);c.current.private.cooldown={enable=false};c.privateFamily='elvui6'end,'unselected-scope-effect:private')
Reject('profile-only missing panel definition rejected',function(x)x.selected={profile=true};x.profile.datatexts.panels.DTB2_Missing={left='Gold'}end,'missing-panel-definition:DTB2_Missing')
Reject('duplicate global panel name rejected',function(x)x.global.dtbars={DTB2_Test={slots=3}};x.global.datatexts={customPanels={DTB2_Test={}}}end,'panel-name-collision')
Reject('unsupported slot count rejected',function(x)x.global.dtbars={DTB2_Test={slots=6}}end,'invalid-global-panel')
Reject('invalid vehicle dimensions rejected',function(x)x.profile.general.minimap.icons.vehicleLeave.scale=0 end,'invalid-vehicle-geometry')
Reject('duplicate key binding rejected',function(x)x.bindings={commands={A={'F1'},B={'F1'}}}end,'invalid-or-duplicate-key')
Reject('unavailable native command rejected',function(x,c)x.bindings={commands={ELVUIBAR6BUTTON1={'F1'}}};c.bindingRegistry={}end,'missing-native-command')
Reject('sparse key list rejected',function(x)x.bindings={commands={A={[2]='F1'}}}end,'sparse-binding-keys')
Reject('ambiguous binding destinations rejected',function(x)x.bindings={commands={ELVUIBAR6BUTTON1={'F1'},ELVUIBAR2BUTTON1={'F2'}}}end,'ambiguous-binding-command')
-- Independent capability axes: transformer never invokes optional game API.
for _,mode in ipairs({'legacy','partial','broken','available'})do
 C_ChatBubbles=mode=='legacy'and nil or{GetAllChatBubbles=mode=='broken'and function()error('must not call')end or mode=='available'and function()return{}end or nil}
 local x=M.stage(Input(),Context());Check('optional API independent '..mode,x.profile.convertPages==true)
end
