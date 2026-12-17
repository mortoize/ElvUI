-- Recording boundary for the actual Registry/Dialog, not a font/geometry model.
E={Options={type='group',name='ElvUI',childGroups='ElvUI_HiddenTree',args={}},Libs={}}
ElvUI={E};UIParent={};combat=false
function InCombatLockdown()return combat end
function GetAddOnMetadata()return 'test-build'end
function CreateFrame()
 local f={scripts={}}
 function f:RegisterEvent()end
 function f:SetScript(k,v)self.scripts[k]=v end
 function f:GetScript(k)return self.scripts[k]end
 return f
end
function geterrorhandler()return function(message)error(message)end end
function wipe(t)for k in pairs(t)do t[k]=nil end;return t end
table.wipe=wipe
function string.split(delimiter,value)
 local out={};local start=1
 while true do local a,b=value:find(delimiter,start,true)
  if not a then out[#out+1]=value:sub(start);break end
  out[#out+1]=value:sub(start,a-1);start=b+1
 end
 return unpack(out)
end
strsplit=string.split
NORMAL_FONT_COLOR={r=1,g=1,b=1};StaticPopupDialogs={};ACCEPT='Accept';CANCEL='Cancel'
local function nop()end
local widget={}
function widget:SetUserData(k,v)self.userdata[k]=v end
function widget:GetUserData(k)return self.userdata[k]end
function widget:GetUserDataTable()return self.userdata end
function widget:SetCallback(k,v)self.callbacks[k]=v end
function widget:AddChild(c)self.children[#self.children+1]=c;c.parent=self end
function widget:ReleaseChildren()self.children={}end
function widget:SetText(t)self.recordedText=t end
function widget:SetTree(t)self.tree=t end
function widget:SetStatusTable(s)self.status=s end
function widget:SelectByValue(v)self.value=v;self.callbacks.OnGroupSelected(self,'OnGroupSelected',v)end
function widget:SetTabs(t)self.tabs=t end
function widget:SelectTab(v)self.callbacks.OnGroupSelected(self,'OnGroupSelected',v)end
function widget:SetGroupList(t,order)self.grouplist=t;self.orderlist=order end
function widget:SetGroup(v)self.callbacks.OnGroupSelected(self,'OnGroupSelected',v)end
function widget:GetWidth()return 800 end
function widget:GetHeight()return 600 end
GUI={widgets={}}
function GUI:Create(kind)
 local w=setmetatable({type=kind,userdata={},callbacks={},children={},frame=CreateFrame(),content=CreateFrame()},{__index=function(_,k)return widget[k]or nop end})
 self.widgets[#self.widgets+1]=w;return w
end
function GUI:GetWidgetVersion()return 999 end
function GUI:Release()end
REG={RegisterCallback=nop};DIALOG={popup=CreateFrame()}
LibStub=setmetatable({NewLibrary=function(_,name)
 if name=='AceConfigRegistry-3.0-ElvUI'then return REG,24 end
 return DIALOG,89
end},{__call=function(_,name)
 if name=='AceGUI-3.0'then return GUI end
 if name=='AceConfigRegistry-3.0-ElvUI'then return REG end
 if name=='CallbackHandler-1.0'then return{New=function()return{Fire=nop}end}end
end})
E.Libs.AceConfigRegistry=REG;E.Libs.AceConfigDialog=DIALOG
function RenderOptions()
 GUI.widgets={};local frame=GUI:Create('Frame');DIALOG.OpenFrames.ElvUI=frame
 DIALOG:FeedGroup('ElvUI',E.Options,frame,frame,{},true)
end
function Created(kind,path)
 for _,w in ipairs(GUI.widgets)do
  local p=w.userdata.path or{};local key=table.concat(p,',')
  if w.type==kind and (path==nil or path==key)then return true end
 end
 return false
end
