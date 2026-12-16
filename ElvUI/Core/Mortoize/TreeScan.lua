local E=unpack(ElvUI)
local M=E.Mortoize
local Tree={};Tree.__index=Tree
-- EnumerateFrames is the original-client fallback for GetChildren vararg
-- overflow. Parent depth is bounded and work is shared across visible frames.
function Tree:Step()
 if self.done then return true end
 local monitor,token=M:Begin(self.phase)
 local start=debugprofilestop and debugprofilestop()
 local ok,why=pcall(function()
  for _=1,128 do
   self.cursor=EnumerateFrames(self.cursor)
   if not self.cursor then self.done=true;break end
   local parent=self.cursor:GetParent()
   for _=1,self.depth do
    if not parent then break end
    if self.roots[parent]then self.process(self.cursor);break end
    parent=parent:GetParent()
   end
   if start and debugprofilestop()-start>=.5 then break end
  end
 end)
 M:Finish(monitor,token)
 if not ok then self.done=true;error(why,0)end
 return self.done
end
function M:NewTreeScan(phase,roots,depth,process)
 assert(depth==1 or depth==2,'Invalid tree depth')
 local set={};for _,root in ipairs(roots)do set[root]=true end
 return setmetatable({phase=phase,roots=set,depth=depth,process=process},Tree)
end
