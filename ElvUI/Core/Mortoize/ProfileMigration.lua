-- Mortoize original-WotLK profile migration, API1. Pure Stage never writes live data.
local E,L,V,P,G=unpack(ElvUI)
local M={schema=1,legacyInputAdapters=1}
local inputAdapters,inputAdapterOrder={},{}
local function copy(v,seen,budget,depth)
 depth=depth or 0;if depth>128 then error('depth-budget')end
 local t=type(v)
 if t=='nil'or t=='string'or t=='boolean'then return v end
 if t=='number'then if v~=v or v==math.huge or v==-math.huge then error('nonfinite-value')end;return v end
 if t~='table'then error('unsupported-value:'..t)end
 seen=seen or{};budget=budget or{n=0};if seen[v]then return seen[v]end
 budget.n=budget.n+1;if budget.n>100000 then error('node-budget')end
 local out={};seen[v]=out;for k,x in pairs(v)do out[copy(k,seen,budget,depth+1)]=copy(x,seen,budget,depth+1)end;return out
end
local function equal(a,b,seen)
 if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
 seen=seen or{};if seen[a]==b then return true end;seen[a]=b
 for k,v in pairs(a)do if not equal(v,b[k],seen)then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end;return true
end
local function fill(t,d)
 for k,v in pairs(d or{})do if t[k]==nil then t[k]=copy(v)elseif type(t[k])=='table'and type(v)=='table'then fill(t[k],v)end end
 return t
end
local barMap={[2]=5,[3]=6,[5]=3,[6]=2}
local moverMap={WatchFrameMover='ObjectiveFrameMover',ElvBar_Totem='TotemBarMover',TotemBarMover='TotemTrackerMover'}
local miniFlags={LeftMiniPanel='minimapPanels',RightMiniPanel='minimapPanels',BottomMiniPanel='minimapBottom',BottomLeftMiniPanel='minimapBottomLeft',BottomRightMiniPanel='minimapBottomRight',TopMiniPanel='minimapTop',TopLeftMiniPanel='minimapTopLeft',TopRightMiniPanel='minimapTopRight'}
local slotOrder={{'left'},{'left','right'},{'left','middle','right'},{'farleft','left','right','farright'},{'farleft','left','middle','right','farright'}}
local function anchor(value)
 if type(value)~='string'then return value end
 value=value:gsub('ElvUI_Bar(%d+)',function(n)return'ElvUI_Bar'..(barMap[tonumber(n)]or n)end)
 return(value:gsub('WatchFrameHolder','ObjectiveFrameHolder'))
end
local function setIf(target,key,value)if value~=nil then target[key]=copy(value)end end
local function move(target,new,source,old)if source[old]~=nil then target[new]=copy(source[old])end end
function M.command(command)
 local n=command:match('^ELVUIBAR6BUTTON(%d+)$');if n then return'ELVUIBAR2BUTTON'..n end
 local extra,key=command:match('^EXTRABAR([789])BUTTON(%d+)$')
 if not extra then extra,key=command:match('^EXTRABAR(10)BUTTON(%d+)$')end
 if extra then return'ELVUIBAR'..extra..'BUTTON'..key end
 local bar,button=command:match('^CLICK ElvUI_Bar(%d+)Button(%d+):LeftButton$')
 if bar then return'CLICK ElvUI_Bar'..(barMap[tonumber(bar)]or bar)..'Button'..button..':LeftButton'end
 return command
end
local function bindings(value,legacy,registry)
 if value==nil then return nil end
 if type(value.commands)~='table'then error('invalid-bindings')end
 local out=copy(value);out.commands={};local used={};out.count=0
 for name,keys in pairs(value.commands)do
  if type(name)~='string'or type(keys)~='table'then error('invalid-binding-entry')end
  local mapped=legacy and M.command(name)or name
  if registry and not registry[mapped]then error('missing-native-command:'..mapped)end
  if out.commands[mapped]then error('ambiguous-binding-command:'..mapped)end
  local list={};local count=0
  for k,key in pairs(keys)do
   if type(k)~='number'or k%1~=0 or k<1 or type(key)~='string'or used[key]then error('invalid-or-duplicate-key')end
   count=count+1;used[key]=true
  end
  for i=1,count do if keys[i]==nil then error('sparse-binding-keys')end;list[i]=keys[i]end
  out.commands[mapped]=list;out.count=out.count+count
 end
 if out.keymap then for key,name in pairs(out.keymap)do out.keymap[key]=legacy and M.command(name)or name end end
 return out
end
local function legacyProfile(source,p,g,compat,targetGlobal)
 local a,s= p.actionbar,source.actionbar or{}
 for _,name in ipairs({'hotkeytext','hotkeyTextXOffset','hotkeyTextYOffset','macrotext'})do
  if s[name]~=nil then
   for i=1,10 do local old='bar'..i;local dest='bar'..(barMap[i]or i);if a[dest]and not(s[old]and s[old][name]~=nil)then a[dest][name]=copy(s[name])end end
   for _,bar in ipairs({'barPet','stanceBar'})do if a[bar]and not(s[bar]and s[bar][name]~=nil)then a[bar][name]=copy(s[name])end end
  end
 end
 compat.actionbar={};setIf(compat.actionbar,'transparentButtons',s.transparentButtons);setIf(compat.actionbar,'transparentBackdrops',s.transparentBackdrops)
 compat.microbar=copy(s.microbar or{})
 if s.barTotem then
  local old=s.barTotem;local t=a.totemBar
  for _,name in ipairs({'alpha','mouseover','visibility','flyoutDirection','flyoutSpacing'})do setIf(t,name,old[name])end
  move(t,'enable',old,'enabled');move(t,'buttonSize',old,'buttonsize');move(t,'spacing',old,'buttonspacing')
  if old.buttonsize then t.buttonHeight=old.buttonsize;t.keepSizeRatio=true;compat.totemFlyoutLegacy=true end
 end
 local oldAuras=source.auras or{}
 compat.auraGeometry={}
 for _,kind in ipairs({'buffs','debuffs'})do
  local t=p.auras[kind];local own=oldAuras[kind]or{}
  for _,key in ipairs({'barColor','barColorGradient','barNoDuration','barPosition','barShow','barSpacing','barTexture','countXOffset','countYOffset','timeXOffset','timeYOffset','fadeThreshold','showDuration'})do setIf(t,key,oldAuras[key])end
  setIf(t,'countFont',oldAuras.font);setIf(t,'timeFont',oldAuras.font);setIf(t,'countFontOutline',oldAuras.fontOutline);setIf(t,'timeFontOutline',oldAuras.fontOutline)
  move(t,'countFontSize',own,'countFontsize');setIf(t,'countFontSize',own.countFontSize);move(t,'timeFontSize',own,'durationFontSize')
  if oldAuras.countXOffset then t.countXOffset=oldAuras.countXOffset-1 end
  if oldAuras.timeXOffset then t.timeXOffset=oldAuras.timeXOffset+1 end
  local horizontal=oldAuras.barPosition=='TOP'or oldAuras.barPosition=='BOTTOM'
  setIf(t,'barSize',horizontal and oldAuras.barHeight or oldAuras.barWidth)
 end
 for name,info in pairs(g.dtbars or{})do
  p.datatexts.panels[name]=p.datatexts.panels[name]or{}
  local old=(source.dtbars or{})[name]or{}
  p.datatexts.panels[name].enable=old.enable~=false
  for i=1,info.slots do p.datatexts.panels[name][i]=p.datatexts.panels[name][i]or''end
  local oldMover='DTPanel'..name..'Mover'
  p.movers=p.movers or{}
  if not p.movers[name..'_Mover']and not p.movers[oldMover]then
   p.movers[oldMover]=(info.anchor or'CENTER')..',ElvUIParent,'..(info.point or'CENTER')..','..(info.x or 0)..','..(info.y or 0)
  end
 end
 setIf(compat.auraGeometry,'barWidth',oldAuras.barWidth);setIf(compat.auraGeometry,'barHeight',oldAuras.barHeight)
 compat.bagColors={};for _,key in ipairs({'professionBagColors','questItemColors'})do setIf(compat.bagColors,key,(source.bags or{})[key])end
 setIf(p.bags,'specialtyColors',(source.bags or{}).professionBagColors)
 compat.chat={};setIf(compat.chat,'lockPositions',(source.chat or{}).lockPositions)
 for _,tableName in ipairs({'channelAlerts','showHistory'})do
  p.chat[tableName]=p.chat[tableName]or{}
  for _,key in ipairs({'BATTLEGROUND','OFFICER'})do setIf(p.chat[tableName],key,((source.chat or{})[tableName]or{})[key])end
 end
 compat.databars={}
 for _,kind in ipairs({'experience','reputation','petExperience'})do
  local old=(source.databars or{})[kind]or{};local t=p.databars[kind]
  move(t,'fontSize',old,'textSize');compat.databars[kind]={};setIf(compat.databars[kind],'hideInVehicle',old.hideInVehicle)
  if kind=='experience'and old.questXP then
   for _,key in ipairs({'questCompletedOnly','questCurrentZoneOnly'})do setIf(t,key,old.questXP[key])end
   setIf(p.databars.colors,'quest',old.questXP.color);setIf(compat.databars[kind],'questTooltip',old.questXP.tooltip)
  end
 end
 local d=source.datatexts or{};compat.datatexts={settings={},miniPanels={}}
 for _,name in ipairs({'goldFormat','goldCoins','realmTime','timeFormat','dateFormat','friends'})do setIf(compat.datatexts.settings,name,d[name])end
 for _,name in ipairs({'panelBackdrop','panelTransparency','battleground'})do setIf(compat.datatexts,name,d[name])end
 for name,selection in pairs(d.panels or{})do
  if miniFlags[name]then
   local enabled=d[miniFlags[name]]==true
   compat.datatexts.miniPanels[name]={text=copy(selection),enabled=enabled};p.datatexts.panels[name]=nil
   local newName='Mortoize'..name
   local corner=name:gsub('MiniPanel',''):upper()
   local point=corner=='LEFT'and'TOPLEFT'or corner=='RIGHT'and'TOPRIGHT'or corner
   local relative=(corner=='LEFT'and'BOTTOMLEFT')or(corner=='RIGHT'and'BOTTOMRIGHT')or point
   local width=(corner=='LEFT'or corner=='RIGHT')and((p.general.minimap.size or 146)/2)or(corner=='TOP'or corner=='BOTTOM')and 120 or 75
   local def=targetGlobal.datatexts.customPanels[newName]
   if def and not def.mortoizeLegacyMini then error('panel-name-collision:'..newName)end
   targetGlobal.datatexts.customPanels[newName]=def or{mortoizeLegacyMini=true,numPoints=1,frameStrata='LOW',frameLevel=5,
    tooltipAnchor='ANCHOR_BOTTOM',tooltipXOffset=0,tooltipYOffset=-10,width=width,height=20,growth='HORIZONTAL',visibility='show',
    backdrop=(corner=='LEFT'or corner=='RIGHT')and d.panelBackdrop~=false or false,panelTransparency=d.panelTransparency==true}
   p.datatexts.panels[newName]={[1]=selection,enable=enabled}
   p.movers=p.movers or{};local mover='DTPanel'..newName..'Mover'
   p.movers[mover]=p.movers[mover]or(point..',Minimap,'..relative..',0,'..((corner=='LEFT'or corner=='RIGHT')and -3 or 0))
  else
   local out=p.datatexts.panels[name]or{};p.datatexts.panels[name]=out
   if type(selection)=='string'then out[1]=selection
   elseif type(selection)=='table'then
    local info=(g.dtbars or{})[name];local n=info and info.slots or 3
    if not slotOrder[n]then error('unsupported-legacy-slot-count')end
    for i,key in ipairs(slotOrder[n])do out[i]=selection[key]or''end
   else error('invalid-panel-selection')end
   if name=='LeftChatDataPanel'or name=='RightChatDataPanel'then
    setIf(out,'enable',d[name=='LeftChatDataPanel'and'leftChatPanel'or'rightChatPanel'])
    setIf(out,'battleground',d.battleground);setIf(out,'backdrop',d.panelBackdrop);setIf(out,'panelTransparency',d.panelTransparency)
   end
  end
 end
 for _,panel in pairs(compat.datatexts.miniPanels)do if panel.enabled then p.datatexts.panels.MinimapPanel.enable=false;break end end
 local general=source.general or{}
 compat.legacyFeatures={};for _,key in ipairs({'autoRoll','reminder','kittys'})do setIf(compat.legacyFeatures,key,general[key])end
 setIf(compat.legacyFeatures,'farmSize',source.farmSize)
 compat.vehicleLeave=copy((general.minimap or{}).icons and general.minimap.icons.vehicleLeave)
 if compat.vehicleLeave then
  local old=compat.vehicleLeave;local size=26*(old.scale or 1)
  if size<=0 then error('invalid-vehicle-geometry')end
  a.vehicleExitButton.enable=not old.hide;a.vehicleExitButton.size=size
  p.movers=p.movers or{};p.movers.VehicleLeaveButton=(old.position or'BOTTOMLEFT')..',Minimap,'..(old.position or'BOTTOMLEFT')..','..(old.xOffset or 0)..','..(old.yOffset or 0)
 end
 if general.threat then
  move(p.databars.threat,'enable',general.threat,'enable');move(p.databars.threat,'fontSize',general.threat,'textSize');move(p.databars.threat,'fontOutline',general.threat,'textOutline')
  setIf(compat.legacyFeatures,'threatPosition',general.threat.position)
 end
 setIf(compat.legacyFeatures,'totemTrackerEnabled',(general.totems or{}).enable)
 move(p.general,'objectiveFrameHeight',general,'watchFrameHeight');move(p.general,'objectiveFrameAutoHide',general,'watchFrameAutoHide')
 move(p.tooltip,'inspectDataEnable',source.tooltip or{},'inspectInfo')
 compat.tooltipIDs={};for _,key in ipairs({'npcID','spellID'})do setIf(compat.tooltipIDs,key,(source.tooltip or{})[key])end
 local click=(source.CustomTweaks or{}).ClickThroughActionBars
 if click then
  local converted=copy(click);for i=1,10 do converted['bar'..(barMap[i]or i)]=click['bar'..i]end
  p.CustomTweaks.ClickThroughActionBars=converted
 end
 for name,unit in pairs(source.unitframe.units)do
  if unit.castbar and unit.castbar.hidetext~=nil and p.unitframe.units[name]then
   p.unitframe.units[name].castbar.hideName=unit.castbar.hidetext
   p.unitframe.units[name].castbar.hideTime=unit.castbar.hidetext
   p.unitframe.units[name].castbar.hidetext=nil
  end
 end
end
local function legacyPrivate(source,v,compat)
 local s=source.skins or{}
 move(v.skins,'ace3Enable',s.ace3 or{},'enable');move(v.skins,'checkBoxSkin',s,'dropdownCheckBoxSkin');move(v.skins,'parchmentRemoverEnable',s.parchmentRemover or{},'enable')
 move(v.skins.blizzard,'blizzardOptions',s.blizzard or{},'BlizzardOptions');move(v.skins.blizzard,'worldState',s.blizzard or{},'WorldStateFrame')
 compat.skinProviders={actionbarLBF=copy((source.actionbar or{}).lbf),auraLBF=copy((source.auras or{}).lbf)}
end
local function legacyGlobal(source,g)
 if source.unitframe and source.unitframe.spellRangeCheck then g.unitframe.rangeCheck=copy(source.unitframe.spellRangeCheck)end
 g.datatexts=g.datatexts or{};g.datatexts.customPanels=g.datatexts.customPanels or{}
 for name,info in pairs(source.dtbars or{})do
  if type(name)~='string'or type(info)~='table'or not slotOrder[info.slots]then error('invalid-global-panel')end
  if g.datatexts.customPanels[name]and not g.datatexts.customPanels[name].mortoizeLegacyDTBars then error('panel-name-collision:'..name)end
  local def={numPoints=info.slots,frameStrata=info.strata or'LOW',frameLevel=1,tooltipAnchor='ANCHOR_BOTTOM',tooltipXOffset=0,tooltipYOffset=-4,
   width=300,height=22,growth='HORIZONTAL',visibility='show',backdrop=info.hide~=true,mortoizeLegacyDTBars=true}
  g.datatexts.customPanels[name]=g.datatexts.customPanels[name]or def
 end
end

function M.stage(input,ctx)
 if type(input)~='table'or(input.family~='elvui6'and input.family~='elvui7')then error('source-family-required')end
 if input.schema~=1 then error('future-input-schema')end
 local selected=input.selected or{profile=true,private=true,global=true,bindings=true}
 local out=copy(input);local sourceFamilies=input.scopeFamilies or{}
 for _,family in pairs(sourceFamilies)do if family~='elvui6'and family~='elvui7'then error('unknown-scope-family')end end
 for _,family in pairs({ctx.privateFamily,ctx.globalFamily})do if family~='elvui6'and family~='elvui7'then error('unknown-scope-family')end end
 local legacy=input.family=='elvui6'
 local oldPrivate=(sourceFamilies.private or ctx.privateFamily or input.family)=='elvui6'
 local oldGlobal=(sourceFamilies.global or ctx.globalFamily or input.family)=='elvui6'
 for _,scope in ipairs({'profile','private','global'})do
  out[scope]=copy(selected[scope]and(input[scope]or ctx.current[scope])or ctx.current[scope])
 end
 local original=copy(ctx.current)
 if legacy and selected.profile then fill(out.profile,ctx.old.profile)end
 if oldPrivate and selected.private then fill(out.private,ctx.old.private)end
 if oldGlobal and selected.global then fill(out.global,ctx.old.global)end
 local source,private,global=copy(out.profile),copy(out.private),copy(out.global)
 fill(out.profile,ctx.new.profile);fill(out.private,ctx.new.private);fill(out.global,ctx.new.global)
 for _,scope in ipairs({'profile','private'})do
  local c=out[scope].mortoizeCompat
  if c~=nil and(type(c)~='table'or c.schema~=1 or c.profileFamily and c.profileFamily~='elvui7' or c.transformer and c.transformer~=1)then error('future-compat-schema:'..scope)end
 end
 local gm=out.global.mortoizeMigration
 if gm~=nil and(type(gm)~='table'or gm.schema~=1 or gm.profileFamily and gm.profileFamily~='elvui7' or gm.transformer and gm.transformer~=1)then error('future-global-migration-schema')end
 if not legacy then out.profile.convertPages=true end
 if legacy or oldPrivate or oldGlobal then ctx.native(out,ctx.new)end
 if legacy and selected.profile then
  local compat={schema=1,sourceFamily='elvui6',profileFamily='elvui7',transformer=1}
  legacyProfile(source,out.profile,global,compat,out.global)
  local movers={}
  for key,value in pairs(out.profile.movers or{})do
   local nextKey=moverMap[key]or(key:match('^DTB2_.*_Mover$')and'DTPanel'..key:sub(1,-7)..'Mover')or key
   if movers[nextKey]~=nil then error('mover-name-collision:'..nextKey)end
   movers[nextKey]=anchor(value)
  end
  out.profile.movers=movers;out.profile.mortoizeCompat=compat
 elseif selected.profile then
  out.profile.mortoizeCompat=out.profile.mortoizeCompat or{schema=1,sourceFamily='elvui7',profileFamily='elvui7',transformer=1}
 end
 if oldPrivate and selected.private then
  out.private.mortoizeCompat={schema=1,profileFamily='elvui7',transformer=1}
  legacyPrivate(private,out.private,out.private.mortoizeCompat)
 elseif selected.private then
  out.private.mortoizeCompat=out.private.mortoizeCompat or{schema=1,profileFamily='elvui7',transformer=1}
 end
 if oldGlobal and selected.global then legacyGlobal(global,out.global)end
 if selected.global then out.global.mortoizeMigration={schema=1,profileFamily='elvui7',transformer=1}end
 if ctx.dev then ctx.dev(out)end
 if selected.profile then out.profile.convertPages=true;out.profile.dbConverted=ctx.version or 7.01 end
 for name,selection in pairs(out.profile.datatexts.panels)do
  if type(selection)~='table'then error('invalid-native-panel:'..name)end
  if not ctx.new.profile.datatexts.panels[name]and not out.global.datatexts.customPanels[name]then error('missing-panel-definition:'..name)end
 end
 out.bindings=selected.bindings and bindings(input.bindings,legacy,ctx.bindingRegistry)or nil
 out.effects={}
 for _,scope in ipairs({'profile','private','global'})do
  local changed=not equal(out[scope],original[scope])
  if not selected[scope]and changed then error('unselected-scope-effect:'..scope)end
  if selected[scope]and changed then out.effects[scope]=true end
 end
 out.effects.bindings=out.bindings~=nil
 out.family='elvui7';out.schema=1;out.provenance=out.provenance or{source=input.family,target='elvui7',transformer=1}
 return out
end

function M.dataTextSettings(name,global,profile,private)
 local settings=copy((global.datatexts.settings or{})[name]or{})
 local old=(((profile.mortoizeCompat or{}).datatexts or{}).settings or{})
 if name=='Gold'then setIf(settings,'goldFormat',old.goldFormat);setIf(settings,'goldCoins',old.goldCoins)
 elseif name=='Time'then
  if old.realmTime~=nil then settings.localTime=not old.realmTime end
  setIf(settings,'legacyTimeFormat',old.timeFormat);setIf(settings,'legacyDateFormat',old.dateFormat)
 elseif name=='Friends'then for k,v in pairs(old.friends or{})do settings[k]=copy(v)end
 elseif name=='Bags'and((private or{}).CustomTweaks or{}).BagsTextFormat then
  setIf(settings,'textFormat',((profile.CustomTweaks or{}).BagsTextFormat or{}).textFormat)
 end
 return settings
end
function M.panelView(global,profile)
 local view=copy(global);profile=profile or{}
 view.width=profile.width or view.width;view.growth=profile.growth or view.growth
 view.height=(profile.height or 22)*(view.growth=='VERTICAL'and view.numPoints or 1)
 view.mouseover=profile.mouseover==true;view.panelTransparency=profile.transparent==true;view.border=profile.border~=false
 view.visibility=(profile.combatHide and'[combat] hide; 'or'')..(profile.vehicleHide and'[vehicleui] hide; 'or'')..'show'
 return view
end
M.copy=copy;M.equal=equal;M.fill=fill
function M:Family(profile)
 if type(profile)~='table'then return nil end
 local meta=profile.mortoizeCompat
 if type(meta)=='table'and meta.schema==1 and meta.profileFamily=='elvui7'then return'elvui7'end
 local converted=tonumber(profile.dbConverted)
 if converted then return converted<7 and'elvui6'or'elvui7'end
 local a=profile.actionbar
 if a and a.bar1 and rawget(a.bar1,'buttonsize')~=nil then return'elvui6'end
 if profile.datatexts and profile.datatexts.panels then
  for _,panel in pairs(profile.datatexts.panels)do
   if type(panel)=='string'or type(panel)=='table'and(panel.left~=nil or panel.middle~=nil or panel.right~=nil)then return'elvui6'end
  end
 end
 return nil
end
function M:Context()
 local native=E.MortoizeNativeConvert or E.DBConvert
 local function facade(bundle)return setmetatable({db=bundle.profile,private=bundle.private,global=bundle.global},{__index=E})end
 local old=E.Mortoize.LegacyDefaults
 old.profile.unitframe.filters=old.profile.unitframe.filters or copy(P.unitframe.filters or{})
 old.global.unitframe.AuraBarColors=old.global.unitframe.AuraBarColors or{}
 return {old=old,new={profile=P,private=V,global=G},version=E.version,
  current={profile=E.db,private=E.private,global=E.global},
  privateFamily=E.private.mortoizeCompat and E.private.mortoizeCompat.profileFamily,
  globalFamily=E.global.mortoizeMigration and E.global.mortoizeMigration.profileFamily,
  native=function(bundle)native(E,facade(bundle))end,
  dev=function(bundle)E:DBConvertDev(facade(bundle),true)end}
end
-- A provider may recognize and normalize ONLY its own detached legacy profile.
-- Registration happens while addons load, before native DB initialization.
-- Shared scopes and the original archive are never exposed to the adapter.
function M:RegisterLegacyInputAdapter(owner,version,normalize)
 if type(owner)~='string'or owner==''or type(version)~='number'or version<1 or type(normalize)~='function'then error('invalid-legacy-input-adapter',0)end
 local existing=inputAdapters[owner]
 if existing and existing.version~=version then error('legacy-input-adapter-version-conflict:'..owner,0)end
 if not existing then inputAdapterOrder[#inputAdapterOrder+1]=owner end
 inputAdapters[owner]={version=version,normalize=normalize}
 return true
end
function M:Stage(input,context)
 context=context or self:Context()
 if type(input)=='table'and input.schema==1 and input.family=='elvui6'and type(input.profile)=='table'and #inputAdapterOrder>0 then
  local detached=copy(input);detached.profile=copy(input.profile)
  local name=context.profileName or(E.data and E.data:GetCurrentProfile())
  for _,owner in ipairs(inputAdapterOrder)do inputAdapters[owner].normalize(detached.profile,{profileName=name,version=context.version})end
  input=detached
 end
 return self.stage(input,context)
end
-- In-place owner commit, retaining existing live subtree identities. Input
-- tables are detached; aliases/cycles in the staged graph remain aliases.
function M:Replace(target,source,seen)
 seen=seen or{};seen[source]=target
 for key in pairs(target)do if source[key]==nil then target[key]=nil end end
 for key,value in pairs(source)do
  if type(value)=='table'then
   if seen[value]then target[key]=seen[value]
   else local child=type(target[key])=='table'and target[key]or{};target[key]=child;self:Replace(child,value,seen)end
  else target[key]=value end
 end
 return target
end
function M:EnsureCurrent()
 if self.busy then error('ElvUI profile migration is already running.',0)end
 local bindingMarker=ElvDB.mortoizeBindingMigration
 if bindingMarker and(type(bindingMarker)~='table'or bindingMarker.schema~=1)then error('Unknown binding migration schema.',0)end
 local bindingSet=GetCurrentBindingSet()
 if bindingSet~=1 and bindingSet~=2 then error('Invalid binding set.',0)end
 local bindingsDone=bindingSet==1 and bindingMarker and bindingMarker.account or bindingSet==2 and ElvCharacterDB.mortoizeBindingMigration
 local pm,vm,gm=E.db.mortoizeCompat,E.private.mortoizeCompat,E.global.mortoizeMigration
 if pm and pm.schema==1 and pm.profileFamily=='elvui7'and E.db.dbConverted==E.version
  and pm.transformer==1 and vm and vm.schema==1 and vm.profileFamily=='elvui7'and vm.transformer==1
  and gm and gm.schema==1 and gm.profileFamily=='elvui7'and gm.transformer==1 and bindingsDone then return end
 local family=self:Family(E.db)or'elvui7'
 local ctx=self:Context()
 -- The raw saved version identifies existing profiles. A fresh profile uses
 -- native7 defaults; shared scopes still follow their own first-upgrade markers.
 local hasLegacy=family=='elvui6'
 if not hasLegacy and not gm then
  for _,profile in pairs(ElvDB.profiles or{})do if self:Family(profile)=='elvui6'then hasLegacy=true;break end end
 end
 ctx.privateFamily=vm and vm.profileFamily or(hasLegacy and'elvui6'or'elvui7')
 ctx.globalFamily=gm and gm.profileFamily or(hasLegacy and'elvui6'or'elvui7')
 local staged=self:Stage({schema=1,family=family,profile=E.db,private=E.private,global=E.global},ctx)
 local before=copy(ctx.current)
 local originalBindings=hasLegacy or pm and pm.sourceFamily=='elvui6'
 local priorNativeConversion=ElvCharacterDB.ConvertKeybindings and not bindingMarker and not ElvCharacterDB.mortoizeBindingMigration
 local bindPlan=not bindingsDone and self:PlanNativeBindings(originalBindings and not priorNativeConversion)or nil
 if hasLegacy then
  ElvDB.mortoizeMigration=ElvDB.mortoizeMigration or{schema=1,profiles={},private={}}
  local archive=ElvDB.mortoizeMigration
  if archive.schema~=1 then error('Unknown ElvUI migration archive schema.',0)end
  local name=E.data:GetCurrentProfile();local privateName=E.charSettings:GetCurrentProfile()
  archive.profiles[name]=archive.profiles[name]or{family=family,profile=copy(before.profile)}
  archive.private[privateName]=archive.private[privateName]or copy(before.private)
  archive.global=archive.global or copy(before.global)
  if bindPlan and #bindPlan.changes>0 then archive.bindings=archive.bindings or{};local key=bindPlan.set==1 and'account'or privateName;archive.bindings[key]=archive.bindings[key]or copy(bindPlan)end
 end
 self.busy=true
 local ok,why=pcall(function()
  local marker=staged.profile.dbConverted;staged.profile.dbConverted=before.profile.dbConverted
  self:Replace(E.db,staged.profile);self:Replace(E.private,staged.private);self:Replace(E.global,staged.global)
  if bindPlan then self:ApplyNativeBindings(bindPlan)end
  E.db.dbConverted=marker
  if bindingSet==1 then ElvDB.mortoizeBindingMigration={schema=1,account=true}
  elseif bindingSet==2 then ElvCharacterDB.mortoizeBindingMigration=true end
  ElvCharacterDB.ConvertKeybindings=true
 end)
 if not ok then
  local restored,problem=pcall(function()
   self:Replace(E.db,before.profile);self:Replace(E.private,before.private);self:Replace(E.global,before.global)
  end)
  self.busy=nil
  if not restored then self.recoveryRequired=true;error(tostring(why)..'; profile restore failed: '..tostring(problem),0)end
  error(why,0)
 end
 self.busy=nil
end
E.Mortoize.ProfileMigration=M
