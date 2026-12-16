"""Explicit offline frame boundary for actual native7 panel/widget adapters.
Does not claim client rendering, combat security or server acceptance.
"""
from pathlib import Path
from test_profile_migration import runtime,Lua51,LuaJIT,ROOT
CORE=ROOT/'ElvUI/Core';F=ROOT/'Development/Fixtures'
def between(source,start,end):return source[source.index(start):source.index(end,source.index(start))]
def load(rt):
    vm=runtime(rt);vm.execute('Defaults={profile=P,private=V,global=G};OriginalDefaults=old')
    vm.execute((F/'native335.lua').read_text('utf-8-sig'))
    vm.execute((F/'widget_host.lua').read_text('utf-8-sig'))
    vm.execute('''P,V,G=Defaults.profile,Defaults.private,Defaults.global
      ElvUI={E,{},V,P,G};E.db=M.copy(P);E.global=M.copy(G);E.private=M.copy(V);E.UIParent=UIParent
      function E:CopyTable(dest,src,protected)dest=dest or{};for k,v in pairs(src)do if not protected or dest[k]==nil then dest[k]=M.copy(v)end end;return dest end
      function E:UIFrameFadeIn(frame,_,_,alpha)frame:SetAlpha(alpha)end
      function E:StopFlash()end;function E:DisableMover(name)self.disabledMover=name end;function E:EnableMover(name)self.enabledMover=name end
      function E:GetMoverHolder(name)return self.moverHolders and self.moverHolders[name]end
      function E:CreateMover(frame,name)self.moverHolders=self.moverHolders or{};self.moverHolders[name]=frame;frame.mover=CreateFrame('Frame',name,UIParent)end
      function E:SetMoverPoints(name,frame)frame.moverRestored=name end
      function RegisterStateDriver(frame,key,value)frame.drivers=frame.drivers or{};frame.drivers[key]=value end
      function UnregisterStateDriver(frame,key)if frame.drivers then frame.drivers[key]=nil end end
      local mt=getmetatable(UIParent).__index
      function mt:UnregisterAllEvents()self.events={}end
      function mt:SetShown(value)if value then self:Show()else self:Hide()end end
      function mt:GetSize()return self:GetWidth(),self:GetHeight()end
      function mt:SetTexCoords(...)self:SetTexCoord(...)end
      DT={db=E.db.datatexts,PanelPool={InUse={},Free={},Count=0},RegisteredPanels={},FontStrings={},AssignedDatatexts={},RegisteredDataTexts={},LoadedInfo={font='TestFont',fontSize=12,fontOutline=''}}
      DT.OnEnter=function()end;DT.OnLeave=function()end
      checks={};function Check(name,condition)checks[#checks+1]={name=name,passed=condition==true};if not condition then error(name)end end
    ''')
    vm.execute('E.Mortoize={ProfileMigration=M,LegacyDefaults=OriginalDefaults};E.Libs.LSM={Fetch=function(_,_,font)return font end}')
    vm.execute((CORE/'Mortoize/Base.lua').read_text('utf-8-sig'))
    vm.execute((CORE/'Mortoize/ProfileCompat.lua').read_text('utf-8-sig'))
    text=(CORE/'Modules/DataTexts/DataTexts.lua').read_text('utf-8-sig')
    chunks=[between(text,'function DT:FetchFrame(', '\nfunction DT:BuildPanelFunctions('),
        between(text,'function DT:GetDataPanelPoint(', '\nfunction DT:SetupTooltip('),
        between(text,'function DT:RegisterPanel(', '\nfunction DT:AssignPanelToDataText('),
        between(text,'function DT:GetTextAttributes(', '\nfunction DT:LoadDataTexts('),
        between(text,'function DT:PanelSizeChanged(', '\nfunction DT:GetMenuListCategory(')]
    vm.execute('local E,P,G,DT=_G.E,_G.P,_G.G,_G.DT;local CreateFrame=CreateFrame;local min,max=math.min,math.max;local LSM={Fetch=function(_,_,font)return font end}\n'+'\n'.join(chunks))
    vm.execute("""
      AB={MICRO_CLASSIC={},MICRO_BUTTONS={}};local original=E.GetModule
      setmetatable(ElvUI[2],{__index=function(_,key)return key end})
      function E:GetModule(name)if name=='DataTexts'then return DT elseif name=='ActionBars'then return AB else return original(self,name)end end
    """)
    return vm
