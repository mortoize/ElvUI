-- Explicit, stateful documented frame primitives for the real AceGUI widgets.
-- No catch-all dummy methods; missing APIs fail the probe.
local methods=getmetatable(UIParent).__index
function methods:SetBackdrop(value)self.backdropDefinition=value end
function methods:GetBackdrop()return self.backdropDefinition end
function methods:SetBackdropColor(...)self.backdropColor={...}end
function methods:GetBackdropColor()return unpack(self.backdropColor or{0,0,0,1})end
function methods:SetFontObject(value)self.fontObject=value end
function methods:SetCursorPosition(value)self.cursor=value end
function methods:GetCursorPosition()return self.cursor or 0 end
function methods:GetNumLetters()return #self.nativeText end
function methods:SetCountInvisibleLetters(value)self.countInvisible=value end
function methods:GetVerticalScroll()return self.scroll or 0 end
function methods:SetOrientation(value)self.orientation=value end
function methods:SetHitRectInsets(...)self.hitRect={...}end
function methods:SetThumbTexture(value)self.thumb=value end
function methods:SetMinMaxValues(a,b)self.minimum,self.maximum=a,b end
function methods:SetValueStep(value)self.step=value end
function methods:SetValue(value)self.value=value;if self.scripts.OnValueChanged then self.scripts.OnValueChanged(self,value)end end
function methods:GetValue()return self.value end
function methods:SetFormattedText(format,...)self:SetText(string.format(format,...))end
function methods:IsMouseEnabled()return self.mouseEnabled~=false end
function methods:IsKeyboardEnabled()return self.keyboardEnabled~=false end
function methods:EnableMouse(value)self.mouseEnabled=value end
function methods:EnableKeyboard(value)self.keyboardEnabled=value end
function methods:Insert(value)self:SetText(self.nativeText..value)end
function methods:SetAlpha(value)self.alpha=value end
function methods:GetAlpha()return self.alpha or 1 end
function methods:SetDrawLayer(value)self.layer=value end
function methods:SetFontObject(value)self.fontObject=value end
function methods:GetFont()return unpack(self.font or{'TestFont',12,''})end
function methods:FontTemplate(font,size,flags)self:SetFont(font or'TestFont',size or 12,flags or'')end
function methods:SetOutside(parent)self:SetAllPoints(parent)end
function methods:Point(...)self:SetPoint(...)end
function methods:Width(value)self:SetWidth(value)end
function methods:Height(value)self:SetHeight(value)end
function methods:SetNormalFontObject()end
function methods:SetPushedTextOffset()end
function methods:GetFontObject()return self.fontObject end
function methods:GetNumRegions()return select('#',self:GetRegions())end
function methods:GetObjectType()return self.kind end
local oldCreate=CreateFrame
function CreateFrame(kind,name,parent,template)
 local f=oldCreate(kind,name,parent,template)
 if template=='UIPanelButtonTemplate'then f:SetFontString(f:CreateFontString())end
 return f
end
local oldHook=hooksecurefunc
function hooksecurefunc(object,key,callback)
 if type(object)=='string'then local name=object;callback=key;local old=_G[name]or function()end;_G[name]=function(...)local result=old(...);callback(...);return result end
 else return oldHook(object,key,callback)end
end
function ChatEdit_InsertLink()end
function GetCursorInfo()return nil end
function GetSpellInfo()return nil end
function ClearCursor()end
function GetMouseFocus()return nil end
function PlaySound()end
function GetScreenWidth()return 1920 end
function GetScreenHeight()return 1080 end
geterrorhandler=function()return function(err)error(err)end end
wipe=function(t)for k in pairs(t)do t[k]=nil end;return t end;table.wipe=wipe
strmatch=string.match;strfind=string.find;strsub=string.sub;format=string.format
ChatFontNormal={};GameFontNormalSmall={};GameFontHighlightSmall={};GameFontHighlight={}
OKAY='Okay';ACCEPT='Accept';GameTooltip=CreateFrame('GameTooltip')
E=ElvUI[1];E.media.backdropcolor={0,0,0,1};E.media.rgbvaluecolor={.1,.2,.3};E.media.blankTex='Blank';E.media.normFont='TestFont';E.private.general={normTex='Test'}
E.noop=function()end;E.Scale=function(_,value)return value end;E.mult=1
function SelectWidget(kind)
 local map={EditBox='EditBox-ElvUI',MultiLineEditBox='MultiLineEditBox-ElvUI',Slider='Slider-ElvUI'}
 local gui=E.Libs.AceGUI
 return map[kind]and gui:GetWidgetVersion(map[kind])and map[kind]or kind
end
