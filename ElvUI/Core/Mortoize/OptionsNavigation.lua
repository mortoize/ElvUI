local E = unpack(ElvUI)
local M = E.Mortoize
local separator = '\001'

local function child(group, key)
 if group.args and group.args[key] then return group.args[key] end
 for _, plugin in pairs(group.plugins or {}) do
  if plugin[key] then return plugin[key] end
 end
end

-- The hidden ElvUI root and a plugin tree are two separate TreeGroups.
-- Native SelectGroup joins their keys as though they belonged to one tree.
-- Keep the native tab/select status handling, then move only this tree's
-- selection/expansion into its actual container before selecting its root.
function M:SelectOptionsPath(...)
 local path = {...}
 if InCombatLockdown() then self.pendingOptions = path; return false, 'combat' end
 local options = E.Options
 local dialog = E.Libs.AceConfigDialog
 if not (options and dialog and type(dialog.SelectGroup) == 'function') then return false, 'unavailable' end
 local group, product = options
 for i, key in ipairs(path) do
  if type(key) ~= 'string' or key == '' or key:find(separator, 1, true) then return false, 'invalid-path' end
  group = child(group, key)
  if not group or group.type ~= 'group' then return false, 'unknown-path' end
  if i == 1 then product = group end
 end
 if #path == 0 then return true end
 dialog:SelectGroup('ElvUI', unpack(path))
 if #path > 1 and options.childGroups == 'ElvUI_HiddenTree'
  and product.childGroups ~= 'tab' and product.childGroups ~= 'select'
  and type(dialog.GetStatusTable) == 'function' then
  local rootStatus = dialog:GetStatusTable('ElvUI', {})
  local source = rootStatus.groups
  local prefix = path[1] .. separator
  if source and type(source.selected) == 'string' and source.selected:sub(1, #prefix) == prefix then
   local targetStatus = dialog:GetStatusTable('ElvUI', {path[1]})
   targetStatus.groups = targetStatus.groups or {}
   local target = targetStatus.groups
   target.selected = source.selected:sub(#prefix + 1)
   target.groups = target.groups or {}
   for key, expanded in pairs(source.groups or {}) do
    if type(key) == 'string' and key:sub(1, #prefix) == prefix then
     target.groups[key:sub(#prefix + 1)] = expanded
    end
   end
   dialog:SelectGroup('ElvUI', path[1])
  end
 end
 return true
end
