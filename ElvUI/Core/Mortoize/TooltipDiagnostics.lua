local E = unpack(ElvUI)
local M = E.Mortoize
local D = {samples = {}, limit = 24, generation = 0}
M.TooltipDiagnostics = D
local frame = CreateFrame('Frame')
local function read(object, method, ...)
 local fn = object and object[method]
 if type(fn) ~= 'function' then return end
 local ok, a, b, c, d, e = pcall(fn, object, ...)
 if ok then return a, b, c, d, e end
end
local function rectangle(object)
 return {left=read(object,'GetLeft'),right=read(object,'GetRight'),top=read(object,'GetTop'),bottom=read(object,'GetBottom'),
  width=read(object,'GetWidth'),height=read(object,'GetHeight'),scale=read(object,'GetEffectiveScale')}
end
local function region(object)
 if not object or not read(object,'IsShown') then return end
 local out = rectangle(object)
 out.font,out.size,out.flags = read(object,'GetFont')
 out.stringWidth = read(object,'GetStringWidth')
 out.anchors = {}
 local count = read(object,'GetNumPoints') or 0
 for i=1,math.min(count,16) do
  local point,relative,to,x,y = read(object,'GetPoint',i)
  out.anchors[i] = {point=point,relative=read(relative,'GetName') or '<anonymous>',to=to,x=x,y=y}
 end
 out.anchorsTruncated = count > 16 or nil
 return out
end
function D:Capture(stage, tooltip)
 if not self.untilTime or GetTime() > self.untilTime or #self.samples >= self.limit then return end
 tooltip = tooltip or GameTooltip
 if not tooltip or not read(tooltip,'IsShown') then return end
 local name = read(tooltip,'GetName')
 if not name then return end
 local out = {stage=stage,generation=self.generation,elapsed=GetTime()-self.started,tooltip=name,rect=rectangle(tooltip),
  minimumWidth=read(tooltip,'GetMinimumWidth'),strata=read(tooltip,'GetFrameStrata'),level=read(tooltip,'GetFrameLevel'),lines={},
  owner=read(read(tooltip,'GetOwner'),'GetName') or '<anonymous>'}
 -- No names, item links, text, Notes, GUIDs or SavedVariables are exported.
 local _,unit = read(tooltip,'GetUnit')
 out.kind = unit and 'unit' or 'other'
 local count = read(tooltip,'NumLines') or 0
 out.lineCount = count;out.linesTruncated = count > 80 or nil
 for i=1,math.min(count,80) do
  out.lines[i] = {left=region(_G[name..'TextLeft'..i]),right=region(_G[name..'TextRight'..i])}
 end
 out.healthbar = rectangle(tooltip.StatusBar or _G[name..'StatusBar'])
 local bags = E:GetModule('Bags',true)
 local bagFrame = bags and bags.BagFrame
 if bagFrame and read(bagFrame,'IsShown') then
  out.bags=rectangle(bagFrame);out.bags.strata=read(bagFrame,'GetFrameStrata');out.bags.level=read(bagFrame,'GetFrameLevel')
 end
 self.samples[#self.samples+1] = out
end
function M:TraceTooltip(stage, tooltip)
 if D.untilTime then D:Capture(stage,tooltip) end
end
function D:Stop()
 self.untilTime=nil;self.pending=nil;frame:SetScript('OnUpdate',nil)
end
function D:Start()
 self:Stop();self.samples={};self.started=GetTime();self.untilTime=self.started+30
 if not self.hooked then
  self.hooked=true
  for _,event in ipairs({'OnTooltipSetUnit','OnTooltipSetItem'}) do
   GameTooltip:HookScript(event,function(tooltip)
    if D.untilTime then D:Capture(event,tooltip);D.pending=true end
   end)
  end
  GameTooltip:HookScript('OnTooltipCleared',function()D.generation=D.generation+1;D.pending=nil end)
  GameTooltip:HookScript('OnHide',function()D.generation=D.generation+1;D.pending=nil end)
  if hooksecurefunc then hooksecurefunc(GameTooltip,'Show',function(tooltip)
   if D.untilTime then D:Capture('after-show',tooltip);D.pending=true end
  end) end
 end
 frame:SetScript('OnUpdate',function()
  if not D.untilTime or GetTime()>D.untilTime or #D.samples>=D.limit then D:Stop()
  elseif D.pending then D.pending=nil;D:Capture('next-frame',GameTooltip) end
 end)
end
local function serialize(value, depth)
 depth=depth or 0
 if type(value)=='string' then return string.format('%q',value)
 elseif type(value)=='number' or type(value)=='boolean' then return tostring(value)
 elseif type(value)~='table' then return 'nil' end
 local keys={};for k in pairs(value)do keys[#keys+1]=k end
 table.sort(keys,function(a,b)return tostring(a)<tostring(b)end)
 local out={'{'}
 for _,k in ipairs(keys)do out[#out+1]=string.rep(' ',depth+1)..'['..serialize(k)..']='..serialize(value[k],depth+1)..',' end
 out[#out+1]=string.rep(' ',depth)..'}'
 return table.concat(out,'\n')
end
function D:Export()
 self:Stop()
 local window=self.window
 if not window then
  window=CreateFrame('Frame',nil,UIParent);self.window=window
  window:SetSize(680,480);window:SetPoint('CENTER');window:SetFrameStrata('DIALOG');window:SetTemplate('Transparent')
  local close=CreateFrame('Button',nil,window,'UIPanelCloseButton');close:SetPoint('TOPRIGHT');close:SetScript('OnClick',function()window:Hide()end)
  local scroll=CreateFrame('ScrollFrame','MortoizeTooltipGeometryScroll',window,'UIPanelScrollFrameTemplate')
  scroll:SetPoint('TOPLEFT',16,-32);scroll:SetPoint('BOTTOMRIGHT',-34,16)
  local edit=CreateFrame('EditBox',nil,scroll);edit:SetMultiLine(true);edit:SetAutoFocus(false);edit:SetFontObject(GameFontHighlightSmall)
  edit:SetWidth(620);edit:SetScript('OnEscapePressed',function(self)self:ClearFocus();window:Hide()end)
  scroll:SetScrollChild(edit);window.edit=edit
 end
 window.edit:SetText('MortoizeTooltipGeometry1\n'..serialize(self.samples));window:Show();window.edit:SetFocus();window.edit:HighlightText()
end
if E.RegisterChatCommand then
 E:RegisterChatCommand('mtip',function(message)
  if message=='start' then D:Start();E:Print('Tooltip geometry: 30s capture armed. Hover a unit or item, then /mtip export.')
  elseif message=='export' then D:Export()
  elseif message=='stop' then D:Stop()
  elseif message=='layoutoff' and M.TooltipLayout then D:Stop();M.TooltipLayout:SetEnabled(false);E:Print('Tooltip layout diagnostic: off until /mtip layouton or reload.')
  elseif message=='layouton' and M.TooltipLayout then M.TooltipLayout:SetEnabled(true);E:Print('Tooltip layout diagnostic: on.')
  else E:Print('/mtip start | /mtip export | /mtip stop') end
 end)
end
