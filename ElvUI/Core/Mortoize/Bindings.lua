local E=unpack(ElvUI)
local M=E.Mortoize.ProfileMigration
-- Named commands declared in ElvUI/Bindings.xml. Their display labels are
-- created later by ActionBars:Initialize, after profile migration has run.
local nativeCommands={}
for _,bar in ipairs({2,7,8,9,10})do
 for button=1,12 do nativeCommands['ELVUIBAR'..bar..'BUTTON'..button]=true end
end
-- A complete before-image is built before changing any binding. Standard
-- Blizzard MULTIACTIONBAR commands deliberately keep their original meaning.
function M:PlanNativeBindings(legacy)
 local plan={changes={}}
 if not legacy then return plan end
 if type(GetBindingKey)~='function'or type(GetBindingAction)~='function'
  or type(SetBinding)~='function'or type(SaveBindings)~='function' then error('Binding API unavailable.',0)end
 plan.set=GetCurrentBindingSet()
 if plan.set~=1 and plan.set~=2 then error('Invalid binding set.',0)end
 local commands,seen={},{}
 for button=1,12 do
  commands[#commands+1]='ELVUIBAR6BUTTON'..button
  for bar=7,10 do commands[#commands+1]='EXTRABAR'..bar..'BUTTON'..button end
  for _,bar in ipairs({2,3,5,6})do commands[#commands+1]='CLICK ElvUI_Bar'..bar..'Button'..button..':LeftButton'end
 end
 for _,old in ipairs(commands)do
  local target=self.command(old)
  -- CLICK commands refer to buttons created after DB conversion. Named
  -- commands must belong to our XML declarations, independently of labels.
  if not target:match('^CLICK ')and not nativeCommands[target]then error('Missing native command: '..target,0)end
  local keys={GetBindingKey(old)}
  for _,key in ipairs(keys)do
   if type(key)~='string'or key==''or seen[key]then error('Ambiguous binding key.',0)end
   if GetBindingAction(key)~=old then error('Binding changed during preflight.',0)end
   seen[key]=true;plan.changes[#plan.changes+1]={key=key,before=old,after=target}
  end
 end
 return plan
end
function M:ApplyNativeBindings(plan)
 if not plan or #plan.changes==0 then return end
 for _,entry in ipairs(plan.changes)do
  if GetBindingAction(entry.key)~=entry.before then error('Binding changed after preflight.',0)end
 end
 local function write(key,command)
  if not SetBinding(key,command)then error('Cannot set binding: '..key,0)end
 end
 local ok,why=pcall(function()
  for _,entry in ipairs(plan.changes)do write(entry.key,entry.after)end
  if SaveBindings(plan.set)==false then error('Cannot save bindings.',0)end
 end)
 if ok then return end
 local restored,problem=pcall(function()
  for _,entry in ipairs(plan.changes)do write(entry.key,entry.before)end
  if SaveBindings(plan.set)==false then error('Cannot save restored bindings.',0)end
 end)
 if not restored then self.recoveryRequired=true;error(tostring(why)..'; binding restore failed: '..tostring(problem),0)end
 error(why,0)
end
local changes=CreateFrame('Frame');changes:RegisterEvent('UPDATE_BINDINGS')
changes:SetScript('OnEvent',function()
 if M.busy then return end
 changes:SetScript('OnUpdate',function(frame)
  if InCombatLockdown()or not(E.db and E.private and E.global and E.data)then return end
  frame:SetScript('OnUpdate',nil)
  local ok,why=pcall(M.EnsureCurrent,M)
  if not ok then E:Print(tostring(why))end
 end)
end)
