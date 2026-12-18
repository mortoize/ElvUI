"""Actual Enhanced event -> core skin -> Toolkit font boundary, both Lua engines.

The host models the reported uninitialized GetFont tuple and rejects subpixel or
non-finite SetFont heights. It does not emulate C rendering or claim native UI
acceptance. The unmodified accepted peer fixture is pinned by content hash.
"""
import hashlib
import json
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime as Lua51
from lupa.luajit21 import LuaRuntime as LuaJIT

ROOT = Path(__file__).resolve().parents[1]
ENGINES = [Lua51, LuaJIT]


def source(name):
    return (ROOT / name).read_text('utf-8-sig')


def section(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]


def host(engine):
    vm = engine(unpack_returned_tuples=True)
    vm.execute('''
    strsub=string.sub;strmatch=string.match;strlower=string.lower;gmatch=string.gmatch;gsub=string.gsub
    function wipe(t)for k in pairs(t)do t[k]=nil end end
    INITIAL_FONT=nil;INITIAL_HEIGHT=4.481676e-38;INITIAL_STYLE=''
    frames={};fontCalls={};M={};CH={};NP={VisiblePlates={}}
    E={texts={},media={normFont='ProfileFont',blankTex='blank',backdropfadecolor={0,0,0,0.5}},
      db={general={fontSize=14,fontStyle='OUTLINE'}},private={general={chatBubbles='disabled'},chat={enable=false}},
      Libs={LSM={Fetch=function(_,kind,key)assert(kind=='font');return key end}},mult=1,PixelMode=true,Mortoize={}}
    P={general={fontSize=12,fontStyle='NONE'}};ElvUI={E,{}, {},P,{}}
    RAID_CLASS_COLORS={PRIEST={colorStr='ffffffff',r=1,g=1,b=1}}
    function E:GetModule(name)if name=='Misc'then return M elseif name=='Chat'then return CH elseif name=='NamePlates'then return NP end end
    function E:NewModule(name)ENP={};function ENP:GetName()return name end;return ENP end
    function E:RegisterModule(name,fn)self.moduleCallback=fn end
    function E:UpdateBlizzardFonts()error('must not change native font objects')end
    function E:UIFrameFadeIn(f,_,_,alpha)f.alpha=alpha;f.fadeInfo={mode='IN'}end
    function E:UIFrameFadeRemoveFrame(f)f.fadeInfo=nil end
    function E:UIFrameFadeOut(f)f.fadeInfo={mode='OUT'};f.FadeObject.finishedFunc(f)end
    function E.Mortoize:NewWorldScan(_,process,provider)self.process=process;self.provider=provider;return{Step=function()error('discovery not needed')end}end
    function UnitName(unit)assert(unit=='player');return 'Self' end
    ChatTypeInfo={SAY={r=0.3,g=0.7,b=0.9}}
    local proto={};local mt={__index=proto}
    function CreateFrame(kind,name,parent)
      assert(kind=='Frame');local f=setmetatable({kind=kind,regions={},scripts={},points={},alpha=1},mt)
      frames[#frames+1]=f;return f
    end
    function proto:CreateFontString()
      local f=setmetatable({kind='FontString',points={},scripts={},fontFile=INITIAL_FONT,fontHeight=INITIAL_HEIGHT,fontFlags=INITIAL_STYLE},mt)
      self.regions[#self.regions+1]=f;return f
    end
    function proto:CreateTexture()
      local f=setmetatable({kind='Texture',points={}},mt);self.regions[#self.regions+1]=f;return f
    end
    function proto:IsObjectType(kind)return self.kind==kind end
    function proto:GetRegions()return unpack(self.regions)end
    function proto:GetNumRegions()return #self.regions end
    function proto:GetFont()return self.fontFile,self.fontHeight,self.fontFlags end
    function proto:SetFont(file,height,flags)
      assert(type(file)=='string'and file~='','missing font file')
      assert(type(height)=='number'and height>=1 and height<math.huge,'invalid fontHeight')
      fontCalls[#fontCalls+1]={file,height,flags};self.fontFile,self.fontHeight,self.fontFlags=file,height,flags;return true
    end
    function proto:SetFontObject(name)
      assert(name=='GameFontNormal');self.fontObject=name;self.fontFile,self.fontHeight,self.fontFlags='GameFont',13,''
    end
    function proto:FontTemplate(...)return NativeFontTemplate(self,...)end
    function proto:SetShadowColor(...)self.shadowColor={...}end
    function proto:SetShadowOffset(...)self.shadowOffset={...}end
    function proto:SetPoint(...)self.points[#self.points+1]={...}end
    proto.Point=proto.SetPoint
    function proto:ClearAllPoints()self.points={}end
    function proto:Height(height)self.height=height end
    function proto:SetWidth(width)self.width=width end
    function proto:GetWidth()return self.width or 200 end
    function proto:SetSize(width,height)self.width,self.height=width,height end
    function proto:SetJustifyH(value)self.justifyH=value end
    function proto:SetJustifyV(value)self.justifyV=value end
    function proto:SetWordWrap(value)self.wordWrap=value end
    function proto:SetNonSpaceWrap(value)self.nonSpaceWrap=value end
    function proto:SetText(value)self.textValue=value end
    function proto:GetText()return self.textValue end
    function proto:GetStringWidth()return #(self.textValue or '')*8 end
    function proto:SetTextColor(...)self.color={...}end
    function proto:GetTextColor()return unpack(self.color or {1,1,1})end
    function proto:SetFrameStrata(value)self.strata=value end
    function proto:GetAlpha()return self.alpha end
    function proto:SetScript(key,fn)self.scripts[key]=fn end
    function proto:HookScript(key,fn)local old=self.scripts[key];self.scripts[key]=function(...)if old then old(...)end;fn(...)end end
    function proto:Show()self.shown=true;if self.scripts.OnShow then self.scripts.OnShow(self)end end
    function proto:Hide()self.shown=false end
    function proto:SetBackdrop(value)self.backdrop=value end
    function proto:SetBackdropColor(...)self.backdropColor={...}end
    function proto:SetBackdropBorderColor(...)self.borderColor={...}end
    function proto:SetClampedToScreen(value)self.clamped=value end
    function proto:SetTexture(...)self.texture={...}end
    function proto:SetAllPoints(frame)self.allPoints=frame end
    function proto:SetInside(...)self.inside={...}end
    UIParent=CreateFrame('Frame');function UIParent:GetScale()return 1 end
    WorldFrame=CreateFrame('Frame');function WorldFrame:GetChildren()return end;function WorldFrame:GetNumChildren()return 0 end
    function Emit(message,author)ENP:FindNameplateByChatMsg('CHAT_MSG_SAY',message,author or 'Speaker')end
    function Plate()local p=CreateFrame('Frame');p.UnitName='Speaker';NP.VisiblePlates[p]=true;return p end
    function NativeBubble()
      local frame=CreateFrame('Frame');frame.text=frame:CreateFontString();return frame
    end
    ''')
    toolkit = section(source('ElvUI/Core/General/Toolkit.lua'), 'local function StripTexts(', '\nlocal function StyleButton(')
    vm.execute(toolkit + '\nNativeFontTemplate=FontTemplate')
    core = source('ElvUI/Core/General/Core.lua')
    vm.execute(section(core, 'function E:UpdateFontTemplates()', '\nfunction E:RegisterStatusBar('))
    vm.execute(source('ElvUI/Core/Modules/Misc/ChatBubbles.lua'))
    peer = ROOT / 'Development/Fixtures/enhanced_nameplates.lua'
    pin = json.loads(source('Development/Fixtures/enhanced_nameplates.json'))
    assert hashlib.sha256(peer.read_bytes()).hexdigest() == pin['sha256']
    vm.execute(peer.read_text('utf-8-sig'))
    return vm


class BubbleFonts(unittest.TestCase):
    def test_enhanced_event_with_reported_uninitialized_height(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                local p=Plate();Emit('First message')
                local b=assert(p.bubbleFrame);assert(b.isSkinnedElvUI and b.shown)
                assert(b.text.fontFile=='ProfileFont'and b.text.fontHeight==14)
                assert(b.Name.fontFile=='GameFont'and b.Name.fontHeight==13)
                assert(b.text:GetText()=='First message'and b.text.justifyH=='CENTER')
                assert(b.text.wordWrap and b.text.nonSpaceWrap and b.text.color[2]==0.7)
                assert(E.private.general.replaceBubbleFont==nil)
                ''')

    def test_valid_native_and_configured_bubble_fonts_are_retained(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                INITIAL_FONT='NativeBubbleFont';INITIAL_HEIGHT=11.5;INITIAL_STYLE='OUTLINE'
                local b=NativeBubble();M:SkinBubble(b)
                assert(b.text.fontFile=='NativeBubbleFont'and b.text.fontHeight==11.5 and b.text.fontFlags=='OUTLINE')
                E.private.general.replaceBubbleFont=true;E.private.general.chatBubbleFont='CustomFont'
                E.private.general.chatBubbleFontSize=20;E.private.general.chatBubbleFontOutline='SHADOWOUTLINE'
                local c=NativeBubble();M:SkinBubble(c)
                assert(c.text.fontFile=='CustomFont'and c.text.fontHeight==17 and c.text.fontFlags=='OUTLINE')
                assert(c.Name.fontHeight==17 and c.text.shadowOffset[1]==1)
                assert(E.private.general.chatBubbleFontSize==20 and b.text.fontHeight==11.5)
                ''')

    def test_invalid_sizes_use_valid_profile_then_default_without_saved_writes(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                local invalid={4.481676e-38,0,-1,0/0,math.huge,-math.huge,'12',false,{}}
                local f=NativeBubble().text
                for _,size in ipairs(invalid)do
                  E.db.general.fontSize=16;f:FontTemplate(nil,size,'NONE');assert(f.fontHeight==16)
                  for _,badProfile in ipairs(invalid)do
                    E.db.general.fontSize=badProfile;f:FontTemplate(nil,size,'NONE');assert(f.fontHeight==12)
                    assert(E.db.general.fontSize==badProfile or (E.db.general.fontSize~=E.db.general.fontSize and badProfile~=badProfile))
                  end
                end
                E.db.general.fontSize=nil;f:FontTemplate();assert(f.fontHeight==12)
                assert(P.general.fontSize==12 and E.private.general.replaceBubbleFont==nil)
                ''')

    def test_refresh_revalidates_implicit_height_and_preserves_explicit_fonts(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                local a=NativeBubble().text;local b=NativeBubble().text
                a:FontTemplate(nil,4.481676e-38,'SHADOW');b:FontTemplate('Fixed',9.5,'NONE')
                assert(a.fontHeight==14 and b.fontHeight==9.5)
                E.db.general.fontSize=18;E:UpdateFontTemplates()
                assert(a.fontHeight==18 and b.fontHeight==9.5 and b.fontFile=='Fixed')
                assert(a.fontSize==4.481676e-38 and b.fontSize==9.5 and a.shadowOffset[2]==-1)
                E.db.general.fontSize=0/0;E:UpdateFontTemplates();assert(a.fontHeight==12 and b.fontHeight==9.5)
                ''')

    def test_enhanced_reuses_bubble_and_pool_without_reapplying_font(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                local p=Plate();Emit('one');local b=p.bubbleFrame;local n=#fontCalls
                Emit('two');assert(p.bubbleFrame==b and b.text:GetText()=='two'and #fontCalls==n)
                local delayFrame=frames[#frames-2]
                -- Locate the peer's actual delay handler, expire its message and
                -- invoke the actual FadeClosure/ReleaseBubble/AcquireBubble path.
                for _,frame in ipairs(frames)do
                  if frame~=M.BubbleFrame and frame.scripts.OnUpdate then delayFrame=frame end
                end
                assert(delayFrame.scripts.OnUpdate);delayFrame.scripts.OnUpdate(delayFrame,100)
                assert(p.bubbleFrame==nil and not b.shown)
                Emit('three');assert(p.bubbleFrame==b and b.text:GetText()=='three'and #fontCalls==n)
                Emit('self','Self');assert(b.text:GetText()=='three')
                ''')

    def test_skin_modes_and_fractional_explicit_sizes_remain_operational(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                for _,mode in ipairs({'disabled','backdrop','backdrop_noborder'})do
                  for _,pixel in ipairs({true,false})do
                    E.private.general.chatBubbles=mode;E.PixelMode=pixel
                    local b=NativeBubble();M:SkinBubble(b)
                    assert(b.isSkinnedElvUI and b.text.fontHeight==14 and b.strata=='BACKGROUND')
                  end
                end
                local f=NativeBubble().text
                for _,size in ipairs({1,1.25,8.5,12,24,64,200})do
                  f:FontTemplate('Explicit',size,'NONE');assert(f.fontHeight==size and f.fontFile=='Explicit')
                end
                ''')


if __name__ == '__main__':
    unittest.main()
