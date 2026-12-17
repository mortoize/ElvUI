local E = unpack(ElvUI)
local M = E.Mortoize
local T = {enabled=true,states=setmetatable({},{__mode='k'}),pending=setmetatable({},{__mode='k'})}
M.TooltipLayout=T
local tooltipScripts={'OnTooltipCleared','OnHide','OnTooltipSetUnit','OnTooltipSetItem','OnShow'}
local frame=CreateFrame('Frame')
local function read(object,key)
 local fn=object and object[key]
 if type(fn)=='function' then local ok,value=pcall(fn,object);if ok then return value end end
end
local function resolve(region)
 if not region or not read(region,'IsShown') then return end
 -- Native A/B: geometry capture resolves the delayed text layout on this client.
 -- No text/font/anchor/width setter and no private tooltip contents are read.
 for _,key in ipairs({'GetLeft','GetRight','GetTop','GetBottom','GetWidth','GetHeight','GetStringWidth'})do read(region,key)end
end
function T:Refresh(tooltip,force)
 local state=self.states[tooltip]
 if not self.enabled or not state or state.reading or not read(tooltip,'IsShown') then return end
 state.reading=true
 local geometry={read(tooltip,'GetLeft'),read(tooltip,'GetRight'),read(tooltip,'GetTop'),read(tooltip,'GetBottom'),read(tooltip,'GetWidth'),read(tooltip,'GetHeight'),read(tooltip,'NumLines')}
 local changed=force or not state.last
 if not changed then for i=1,7 do if geometry[i]~=state.last[i] then changed=true;break end end end
 local name=read(tooltip,'GetName')
 if changed and type(name)=='string' then
  local count=type(geometry[7])=='number' and geometry[7] or 0
  for i=1,math.min(count,128)do resolve(_G[name..'TextLeft'..i]);resolve(_G[name..'TextRight'..i])end
 end
 state.last=geometry;state.reading=nil
end
local function flush()
 for tooltip,request in pairs(T.pending)do
  T.pending[tooltip]=nil
  local state=T.states[tooltip]
  if state and state.generation==request.generation then T:Refresh(tooltip,request.force)end
 end
 if not next(T.pending)then frame:SetScript('OnUpdate',nil)end
end
function M:QueueTooltipLayout(tooltip,force)
 if not T.enabled then return end
 local state=T.states[tooltip]
 if not state then self:AttachTooltipLayout(tooltip);state=T.states[tooltip]end
 if not state then return end
 local request=T.pending[tooltip]
 T.pending[tooltip]={generation=state.generation,force=force or request and request.force}
 frame:SetScript('OnUpdate',flush)
end
function M:AttachTooltipLayout(tooltip)
 local kind=type(tooltip)
 if (kind~='table' and kind~='userdata') or T.states[tooltip] then return end
 if type(tooltip.HookScript)~='function' or type(tooltip.HasScript)~='function' then return end
 -- SetStyle also skins ordinary popup Frames (for example AutoCompleteBox).
 -- Check every native script before adding state or any tooltip-only hook.
 for _,event in ipairs(tooltipScripts)do
  local ok,supported=pcall(tooltip.HasScript,tooltip,event)
  if not ok or supported~=true then return end
 end
 local state={generation=0};T.states[tooltip]=state
 local function clear()state.generation=state.generation+1;state.last=nil;T.pending[tooltip]=nil end
 tooltip:HookScript('OnTooltipCleared',clear);tooltip:HookScript('OnHide',clear)
 for _,event in ipairs({'OnTooltipSetUnit','OnTooltipSetItem'})do
  tooltip:HookScript(event,function()M:QueueTooltipLayout(tooltip,true)end)
 end
 if hooksecurefunc then
  hooksecurefunc(tooltip,'Show',function()
   T:Refresh(tooltip,false);M:QueueTooltipLayout(tooltip,false)
  end)
 else tooltip:HookScript('OnShow',function()M:QueueTooltipLayout(tooltip,true)end)end
end
function T:SetEnabled(enabled)
 self.enabled=enabled==true
 if not self.enabled then wipe(self.pending);frame:SetScript('OnUpdate',nil)
 else for tooltip in pairs(self.states)do M:QueueTooltipLayout(tooltip,true)end end
end
for _,name in ipairs({'GameTooltip','ItemRefTooltip','ShoppingTooltip1','ShoppingTooltip2','ShoppingTooltip3'})do M:AttachTooltipLayout(_G[name])end
