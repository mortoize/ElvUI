local E = unpack(ElvUI)
local M = E.Mortoize
local Scan = {}
Scan.__index = Scan

local function frameLike(frame)
 local kind = type(frame)
 return (kind == 'table' or kind == 'userdata') and type(frame.GetRegions) == 'function'
end
local function validList(list, validate)
 if type(list) ~= 'table' then return false end
 local n = 0
 for key, frame in pairs(list) do
  if type(key) ~= 'number' or key < 1 or key % 1 ~= 0 or not frameLike(frame) then return false end
  if validate and not validate(frame) then return false end
  n = n + 1
 end
 for i = 1, n do if list[i] == nil then return false end end
 return true
end
function Scan:Reset()
 self.list, self.index, self.cursor, self.enumerating = nil, nil, nil, nil
 self.lastCount, self.lastSnapshot, self.nativeRetry = nil, nil, nil
 self.seen = setmetatable({}, { __mode = 'k' })
end
function Scan:Snapshot()
 local now = GetTime()
 if self.lastSnapshot and now - self.lastSnapshot < .1 then return false end
 local getterOK,native
 if self.native then getterOK,native=pcall(self.native)end
 if not getterOK then native=nil end
 if type(native) == 'function' and (native ~= self.lastNative or not self.nativeRetry or now >= self.nativeRetry) then
  self.lastNative = native
  local ok, list = pcall(native)
  if ok then
   local checked, valid = pcall(validList, list, self.validate)
   if checked and valid then
    self.list, self.index, self.mode, self.lastSnapshot = list, 1, 'wrath', now
    self.nativeRetry = nil
    return true
   end
  end
  self.nativeRetry = now + 2
 end
 -- A successful native snapshot must not suppress the legacy fallback after
 -- that capability disappears or starts returning invalid data.
 if self.mode=='wrath'then self.lastCount=nil end
 local count = WorldFrame:GetNumChildren()
 if self.lastCount == count and self.lastSnapshot and now - self.lastSnapshot < 1 then return false end
 self.lastCount, self.lastSnapshot, self.mode = count, now, 'legacy'
 -- GetChildren's C vararg return can overflow before a Lua loop starts.
 -- Dense scenes use a cursor rather than constructing that giant return list.
 if count <= 1024 then
  local ok, list = pcall(function() return { WorldFrame:GetChildren() } end)
  if ok then self.list, self.index = list, 1; return true end
 end
 self.cursor, self.enumerating = nil, true
 return true
end
function Scan:Step()
 if not self.list and not self.enumerating then
  local monitor,token=M:Begin(self.phase..'.snapshot')
  local ok,ready=pcall(self.Snapshot,self);M:Finish(monitor,token)
  if not ok then error(ready,0)end
  if not ready then return end
 end
 local started = debugprofilestop and debugprofilestop()
 local monitor, token = M:Begin(self.phase .. '.scan')
 local ok, why = pcall(function()
  local visited = 0
  while true do
   local frame
   if self.enumerating then
    self.cursor = EnumerateFrames(self.cursor)
    if not self.cursor then self.enumerating = nil; break end
    if self.cursor:GetParent() == WorldFrame then frame = self.cursor end
   else
    if self.index > #self.list then self.list, self.index = nil, nil; break end
    frame = self.list[self.index]; self.index = self.index + 1
   end
   visited = visited + 1
   if frame and not self.seen[frame] then
    -- Mark only after successful processing, so a failed callback is retryable.
    if self.process(frame) ~= false then self.seen[frame] = true end
   end
   if visited >= 128 or started and debugprofilestop() - started >= .5 then break end
  end
 end)
 M:Finish(monitor, token)
 if not ok then
  self.list, self.index, self.cursor, self.enumerating = nil, nil, nil, nil
  self.lastCount, self.lastSnapshot = nil, nil
  error(why, 0)
 end
end
function M:NewWorldScan(phase, process, native, validate)
 local scan = setmetatable({ phase = phase, process = process, native = native, validate = validate }, Scan)
 scan:Reset(); self.scans[scan] = true
 return scan
end
