local E,L,V,P,G=unpack(ElvUI)
local M=E.Mortoize
function M:CompatFlag(section,key,fallback)
 local values=E.db.mortoizeCompat and E.db.mortoizeCompat[section]
 if values and values[key]~=nil then return values[key]end
 return fallback
end
function M:CompatNestedFlag(section,group,key,fallback)
 local values=E.db.mortoizeCompat and E.db.mortoizeCompat[section]
 values=values and values[group]
 if values and values[key]~=nil then return values[key]end
 return fallback
end
function M:AuraBarSize(db)
 local geometry=E.db.mortoizeCompat and E.db.mortoizeCompat.auraGeometry
 local horizontal=db.barPosition=='TOP'or db.barPosition=='BOTTOM'
 return geometry and(horizontal and geometry.barHeight or geometry.barWidth)or db.barSize
end
function M:DataBarVehicle(bar)
 local db=E:GetModule('DataBars')
 for _,name in ipairs({'experience','reputation','petExperience'})do
  if bar.db==db.db[name]then return self:CompatNestedFlag('databars',name,'hideInVehicle',bar.db.hideInVehicle)end
 end
 return bar.db.hideInVehicle
end
function M:DataTextSettings(name)
 return self.ProfileMigration.dataTextSettings(name,E.global,E.db,E.private)
end
function M:LegacyDate(format,localTime)
 local ok,value=pcall(date,format,E:GetDateTime(localTime,true))
 return ok and value or ''
end
function M:ThreatPosition(bar)
 local position=self:CompatFlag('legacyFeatures','threatPosition')
 if not bar then return end
 if not position or E.db.movers and E.db.movers.ThreatBarMover then
  if bar.holder.mortoizeLegacyThreat then
   bar.holder.mortoizeLegacyThreat=nil;bar.holder:SetParent(E.UIParent)
   E:SetMoverPoints('ThreatBarMover',bar.holder)
  end
  return
 end
 local parent=_G[position=='RIGHTCHAT'and'RightChatDataPanel'or'LeftChatDataPanel']
 if parent then
  bar.holder.mortoizeLegacyThreat=true
  bar.holder:SetParent(parent);bar.holder:ClearAllPoints();bar.holder:SetAllPoints(parent)
  bar:ClearAllPoints();bar:SetInside(bar.holder)
 end
end
function M:PanelSettings(name,db)
 if db and db.mortoizeLegacyDTBars then
  return self.ProfileMigration.panelView(db,(E.db.dtbars or{})[name])
 end
 if db and db.mortoizeLegacyMini then
  local view=self.ProfileMigration.copy(db)
  if name=='MortoizeLeftMiniPanel'or name=='MortoizeRightMiniPanel'then
   view.width=(E.db.general.minimap.size or 146)/2
   view.backdrop=self:CompatFlag('datatexts','panelBackdrop',true)
   view.panelTransparency=self:CompatFlag('datatexts','panelTransparency',false)
  end
  return view
 end
 return db
end
function M:IsCaster()
 return E.myrole=='HEALER'or E.myclass=='MAGE'or E.myclass=='WARLOCK'or E.myclass=='PRIEST'
  or E.myclass=='DRUID'and E.myspecID==102 or E.myclass=='SHAMAN'and E.myspecID==262
end
function M:ReminderSize()return math.max(12,(Minimap:GetHeight()-20)/6)end
P.general.reminder=M.ProfileMigration.copy(M.LegacyDefaults.profile.general.reminder)
-- Historical skin-provider choices remain an explicit per-character choice.
-- Libraries missing from this package are never replaced with an unrelated API.
function M:SkinProvider(kind,fallback)
 local values=E.private.mortoizeCompat and E.private.mortoizeCompat.skinProviders
 local wanted=values and values[kind]
 if type(wanted)=='table'then
  if E.Libs.LBF and wanted.enable then return false end
  return wanted.enable==true
 end
 return fallback
end
