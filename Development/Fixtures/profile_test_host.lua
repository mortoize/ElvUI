
function CopyTable(t,seen)
 if type(t)~='table'then return t end
 seen=seen or{};if seen[t]then return seen[t]end
 local out={};seen[t]=out;for k,v in pairs(t)do out[CopyTable(k,seen)]=CopyTable(v,seen)end;return out
end
function Fill(t,d)
 for k,v in pairs(d)do
  if t[k]==nil then t[k]=CopyTable(v)
  elseif type(t[k])=='table'and type(v)=='table'then Fill(t[k],v)end
 end;return t
end
function Equal(a,b)
 if type(a)~=type(b)then return false end
 if type(a)~='table'then return a==b end
 for k,v in pairs(a)do if not Equal(v,b[k])then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end;return true
end
DEFAULT_CHAT_FRAME={GetName=function()return 'ChatFrame1'end}
HostFrames={}
function CreateFrame()
 local frame={events={},scripts={}}
 function frame:RegisterEvent(event)self.events[event]=true end
 function frame:SetScript(event,fn)self.scripts[event]=fn end
 HostFrames[#HostFrames+1]=frame;return frame
end
GetCVar=function(name)return name=='portal'and'eu'or'1'end
E={GetLocale=function()return'enUS'end}
function E:CopyTable(dest,src)for k,v in pairs(src)do dest[k]=CopyTable(v)end;return dest end
function E:GetModule(name)return {barDefaults={bar2={position='NEW_BAR2_DEFAULT'}}}end
function E:GetSpellInfo()return nil end
ElvUI={E,{},{},{},{}};V=ElvUI[3];P=ElvUI[4];G=ElvUI[5]
