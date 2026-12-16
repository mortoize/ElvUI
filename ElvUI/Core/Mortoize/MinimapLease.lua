local E=unpack(ElvUI)
local L={records=setmetatable({},{__mode='k'}),revision=0}
E.Mortoize.MinimapLease=L
local methods={'SetParent','SetFrameStrata','SetFrameLevel','ClearAllPoints','SetPoint','SetScale','SetSize','SetWidth','SetHeight'}
local scripts={'OnDragStart','OnDragStop','OnEnter','OnLeave'}
local fields={'isSkinned','__hidden','backdrop','iborder','oborder'}
local function equal(a,b,seen)
 if a==b then return true end
 if type(a)~='table'or type(b)~='table'or getmetatable(a)or getmetatable(b)then return false end
 seen=seen or{};if seen[a]==b then return true end;seen[a]=b
 for k,v in pairs(a)do if not equal(v,b[k],seen)then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end;return true
end
local function points(frame)
 local out={};for i=1,frame:GetNumPoints()do out[i]={frame:GetPoint(i)}end;return out
end
local function capture(f,regions)
 local s={parent=f:GetParent(),points=points(f),size={f:GetWidth(),f:GetHeight()},scale=f:GetScale(),strata=f:GetFrameStrata(),level=f:GetFrameLevel(),shown=f:IsShown(),methods={},scripts={},fields={},regions={}}
 for _,name in ipairs(methods)do s.methods[name]=rawget(f,name)end
 for _,name in ipairs(scripts)do s.scripts[name]=f:GetScript(name)end
 for _,name in ipairs(fields)do s.fields[name]=rawget(f,name)end
 for _,pair in ipairs({{'pushed','GetPushedTexture'},{'highlight','GetHighlightTexture'},{'disabled','GetDisabledTexture'}})do if f[pair[2]]then s[pair[1]]=f[pair[2]](f)end end
 if f.GetBackdrop then s.backdrop=f:GetBackdrop();s.background={f:GetBackdropColor()};s.border={f:GetBackdropBorderColor()}end
 local list=regions or{f:GetRegions()}
 for _,region in pairs(list)do
  if region:GetObjectType()=='Texture'then
   s.regions[region]={texture=region:GetTexture(),coordinates={region:GetTexCoord()},layer={region:GetDrawLayer()},
    pointMethod=rawget(region,'SetPoint'),points=points(region),alpha=region:GetAlpha(),color={region:GetVertexColor()}}
  end
 end
 return s
end
local function setPoints(frame,values)frame:ClearAllPoints();for _,point in ipairs(values)do frame:SetPoint(unpack(point))end end
function L:Acquire(frame,owner,priority,onRelease)
 if InCombatLockdown()then return nil,'combat'end
 local old=self.records[frame]
 if old then
  if old.owner==owner then return old end
  if old.priority>=priority then return nil,'owned'end
  local ok,why=self:Release(old);if not ok then return nil,why end
 end
 local token={frame=frame,owner=owner,priority=priority,active=true,before=capture(frame),onRelease=onRelease}
 self.records[frame]=token;return token
end
function L:Hook(token,frame,event,callback)
 frame:HookScript(event,function(...)if token.active then return callback(...)end end)
end
function L:Commit(token)
 if token and token.active then token.after=capture(token.frame)end
end
function L:Release(token)
 if not token or not token.active then return false,'inactive'end
 if InCombatLockdown()then token.pending=true;return false,'combat'end
 local f,b,a=token.frame,token.before,token.after or token.before
 local regionList={};for region in pairs(b.regions)do regionList[#regionList+1]=region end
 local c=capture(f,regionList);token.active=false
 -- Restore each property only while it still equals our last written value.
 -- Foreign edits survive handoff, including foreign method replacements.
 for _,key in ipairs(methods)do if c.methods[key]==a.methods[key]then rawset(f,key,b.methods[key])end end
 local function own(key,fn)if equal(c[key],a[key])then fn(b[key])end end
 own('parent',function(v)f:SetParent(v)end);own('points',function(v)setPoints(f,v)end)
 own('size',function(v)f:SetSize(unpack(v))end);own('scale',function(v)f:SetScale(v)end)
 own('strata',function(v)f:SetFrameStrata(v)end);own('level',function(v)f:SetFrameLevel(v)end)
 for _,key in ipairs(scripts)do if c.scripts[key]==a.scripts[key]then f:SetScript(key,b.scripts[key])end end
 for _,key in ipairs(fields)do
  if c.fields[key]==a.fields[key]then
   local current=c.fields[key];if current and current~=b.fields[key]and type(current)=='table'and current.Hide then current:Hide()end
   rawset(f,key,b.fields[key])
  end
 end
 own('pushed',function(v)if f.SetPushedTexture then f:SetPushedTexture(v)end end)
 own('highlight',function(v)if f.SetHighlightTexture then f:SetHighlightTexture(v)end end)
 own('disabled',function(v)if f.SetDisabledTexture then f:SetDisabledTexture(v)end end)
 if f.SetBackdrop then
  own('backdrop',function(v)f:SetBackdrop(v)end);own('background',function(v)f:SetBackdropColor(unpack(v))end);own('border',function(v)f:SetBackdropBorderColor(unpack(v))end)
 end
 for region,original in pairs(b.regions)do
  local current,written=c.regions[region],a.regions[region]
  if current and written then
   if current.pointMethod==written.pointMethod then rawset(region,'SetPoint',original.pointMethod)end
   if equal(current.points,written.points)then setPoints(region,original.points)end
   if current.texture==written.texture then region:SetTexture(original.texture)end
   if equal(current.coordinates,written.coordinates)then region:SetTexCoord(unpack(original.coordinates))end
   if equal(current.layer,written.layer)then region:SetDrawLayer(unpack(original.layer))end
   if current.alpha==written.alpha then region:SetAlpha(original.alpha)end
   if equal(current.color,written.color)then region:SetVertexColor(unpack(original.color))end
  end
 end
 self.records[f]=nil;self.revision=self.revision+1
 if token.onRelease then token.onRelease(token)end
 return true
end
local event=CreateFrame('Frame');event:RegisterEvent('PLAYER_REGEN_ENABLED')
event:SetScript('OnEvent',function()local pending={};for _,token in pairs(L.records)do if token.pending then pending[#pending+1]=token end end;for _,token in ipairs(pending)do L:Release(token)end end)
