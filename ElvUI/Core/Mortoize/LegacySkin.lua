local E=unpack(ElvUI)
local M=E.Mortoize
local groups={}
function M:LegacySkinGroup(kind,name)
 local providers=E.private.mortoizeCompat and E.private.mortoizeCompat.skinProviders
 local config=providers and providers[kind]
 local library=E.Libs.LBF
 if not(library and type(config)=='table'and config.enable)then return end
 local entry=groups[name]
 if not entry or entry.library~=library then entry={library=library,group=library:Group('ElvUI',name)};groups[name]=entry end
 if entry.skin~=config.skin then entry.group:Skin(config.skin);entry.skin=config.skin end
 return entry.group,config
end
-- The original facade is optional and keeps its own API and registry identity.
-- It is never registered as Masque or substituted into LibActionButton.
local AB=E:GetModule('ActionBars')
hooksecurefunc(AB,'StyleButton',function(_,button)
 local name=button and button:GetName()
 if name and name:match('^ElvUI_Bar%d+Button%d+$')then
  local group=M:LegacySkinGroup('actionbarLBF','ActionBars')
  if group then group:AddButton(button)end
 end
end)
