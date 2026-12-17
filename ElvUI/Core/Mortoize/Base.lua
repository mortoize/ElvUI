local E = unpack(ElvUI)
local M = E.Mortoize or {}
E.Mortoize = M
M.apiVersion = 1
M.profileFamily = 'elvui7'
M.scans = setmetatable({}, { __mode = 'k' })

function M:Begin(phase)
 local monitor = _G.MortoizeStabilityMonitor
 if monitor and monitor.running and type(monitor.Begin) == 'function' then
  local ok, token = pcall(monitor.Begin, monitor, phase)
  if ok then return monitor, token end
 end
end
function M:Finish(monitor, token)
 if monitor and token and type(monitor.Finish) == 'function' then pcall(monitor.Finish, monitor, token) end
end
function M:Measure(phase, fn, ...)
 local monitor, token = self:Begin(phase)
 local ok, why = pcall(fn, ...)
 self:Finish(monitor, token)
 if not ok then error(why, 0) end
end
function M:CheckOptionsRoot()
 local expected = GetAddOnMetadata('ElvUI', 'X-Mortoize-Build')
 if expected and GetAddOnMetadata('ElvUI_Options', 'X-Mortoize-Build') ~= expected then
  E:Print('ElvUI Options belongs to a different or incomplete Mortoize build. Install all three folders from the same package.')
  return false
 end
 return true
end
function M:OpenOptions(path)
 if path ~= nil and type(path) ~= 'string' and type(path) ~= 'table' then return false, 'invalid-path' end
 if type(path) == 'table' then
  local copy = {}; for i, key in ipairs(path) do copy[i] = key end; path = copy
 end
 if InCombatLockdown() then self.pendingOptions = path or ''; return false, 'combat' end
 if not self:CheckOptionsRoot() then return false, 'mixed-build' end
 local dialog = E.Libs.AceConfigDialog
 if not (dialog and dialog.OpenFrames and dialog.OpenFrames.ElvUI) then
  E:ToggleOptions()
  dialog = E.Libs.AceConfigDialog
 end
 if not (dialog and dialog.OpenFrames and dialog.OpenFrames.ElvUI) then return false, 'unavailable' end
 if path and path ~= '' then
  local nodes = type(path) == 'table' and path or {strsplit(',', path)}
  if self.SelectOptionsPath then return self:SelectOptionsPath(unpack(nodes)) end
  dialog:SelectGroup('ElvUI', unpack(nodes))
 end
 return true
end
function E:MortoizeOpenOptions(path) return M:OpenOptions(path) end
-- Retained for old optional consumers; current own products select the new API.
function E:ToggleOptionsUI(...) return E:ToggleOptions(...) end
function M:GetCapabilities()
 local out = { api = 1, profileFamily = self.profileFamily }
 if type(E.MortoizeOpenOptions) == 'function' then out.optionsOpen = 1 end
 if type(self.SelectOptionsPath) == 'function' then out.optionsNavigation = 1 end
 if type(self.QueueTooltipLayout) == 'function' then out.tooltipLayout = 1 end
 local gui = E.Libs and E.Libs.AceGUI
 if gui and gui:GetWidgetVersion('EditBox-ElvUI') and gui:GetWidgetVersion('MultiLineEditBox-ElvUI') and gui:GetWidgetVersion('Slider-ElvUI') then out.nativeWidgets = 1 end
 if self.ProfileMigration and self.ProfileMigration.Stage then out.profileMigration = 1 end
 if self.MinimapLease and self.MinimapLease.Release then out.minimapHandoff = 1 end
 return out
end

local events = CreateFrame('Frame')
events:RegisterEvent('PLAYER_ENTERING_WORLD')
events:RegisterEvent('PLAYER_REGEN_ENABLED')
events:SetScript('OnEvent', function(_, event)
 if event == 'PLAYER_ENTERING_WORLD' then
  for scan in pairs(M.scans) do scan:Reset() end
 elseif M.pendingOptions ~= nil then
  local path = M.pendingOptions; M.pendingOptions = nil; M:OpenOptions(path)
 end
end)
