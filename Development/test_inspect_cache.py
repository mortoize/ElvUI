"""Real native Inspect updates, complete core skin callback and actual E:Delay.

Frame and item-cache APIs are explicit stateful boundaries. This does not claim
native C rendering, server timing or InspectData queue acceptance.
"""
import hashlib
import json
from pathlib import Path
import unittest
from native_host import load, Lua51, LuaJIT

ROOT = Path(__file__).resolve().parents[1]
ENGINES = [Lua51, LuaJIT]


def source(name):
    return (ROOT / name).read_text('utf-8-sig')


def between(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]


def host(engine):
    vm = load(engine)
    vm.execute('''
    S={};skinCallbacks={};E.media={bordercolor={0.2,0.3,0.4,1}}
    E.private.skins={blizzard={enable=true,inspect=true}}
    local getModule=E.GetModule
    function E:GetModule(name)if name=='Skins'then return S end;return getModule(self,name)end
    function S:AddCallbackForAddon(addon,name,fn)assert(addon=='Blizzard_InspectUI');skinCallbacks[name]=fn end
    function S:SetUIPanelWindowInfo(frame,key)frame.panelKey=key end
    function S:SetBackdropHitRect(frame,relative)frame.hitRectOwner=relative or frame end
    function S:HandleCloseButton(frame)frame.closeSkinned=true end
    function S:HandleTab(frame)frame.tabSkinned=true end
    function S:HandleRotateButton(frame)frame.rotateSkinned=true end
    function S:HandleScrollBar(frame)frame.scrollSkinned=true end
    local W=getmetatable(UIParent).__index
    function W:StripTextures()self.stripped=true end
    function W:OffsetFrameLevel(amount)self:SetFrameLevel(self:GetFrameLevel()+amount)end
    function W:CreateBackdrop()self.backdrop=self.backdrop or CreateFrame('Frame',nil,self)end
    function W:StyleButton()self.styled=true end
    function W:GetID()return self.id end
    function W:SetID(id)self.id=id end
    function W:SetUnit(unit)self.modelUnit=unit end
    E.noop=function()end
    local names={'InspectFrame','InspectPVPFrame','InspectTalentFrame','InspectPVPFrameHonor','InspectPVPFrameArena',
      'InspectFrameCloseButton','InspectFrameTab1','InspectFrameTab2','InspectFrameTab3','InspectPaperDollFrame',
      'InspectModelRotateLeftButton','InspectModelRotateRightButton','InspectTalentFrameCloseButton','InspectModelFrame',
      'InspectTalentFrameScrollFrame','InspectTalentFramePointsBar','InspectTalentFrameBackgroundTopLeft',
      'InspectTalentFrameScrollFrameScrollBar'}
    for _,name in ipairs(names)do CreateFrame('Frame',name,UIParent)end
    CreateFrame('FontString','InspectLevelText',InspectFrame);PLAYER_LEVEL='%s %s %s'
    GameTooltip={IsOwned=function()return false end}
    slots={'HeadSlot','NeckSlot','ShoulderSlot','BackSlot','ChestSlot','ShirtSlot','TabardSlot','WristSlot','HandsSlot','WaistSlot',
      'LegsSlot','FeetSlot','Finger0Slot','Finger1Slot','Trinket0Slot','Trinket1Slot','MainHandSlot','SecondaryHandSlot','RangedSlot'}
    for id,name in ipairs(slots)do
      local b=CreateFrame('Button','Inspect'..name,InspectPaperDollFrame);b.id=id;b.backgroundTextureName='Empty'..id
      CreateFrame('Texture','Inspect'..name..'IconTexture',b)
    end
    MAX_ARENA_TEAMS=1;MAX_TALENT_TABS=3;MAX_NUM_TALENTS=1
    CreateFrame('Frame','InspectPVPTeam1',UIParent)
    for id=1,3 do CreateFrame('Button','InspectTalentFrameTab'..id,InspectTalentFrame)end
    CreateFrame('Button','InspectTalentFrameTalent1',InspectTalentFrame)
    CreateFrame('Texture','InspectTalentFrameTalent1IconTexture',InspectTalentFrameTalent1)
    CreateFrame('FontString','InspectTalentFrameTalent1Rank',InspectTalentFrameTalent1)
    E.LSM={Fetch=function()return 'TestFont'end}
    units={target={guid='0x0000000000000001',items={[1]=1001}},mouseover={guid='0x0000000000000002',items={[1]=1002}}}
    qualities={};queries={};inventoryReads=0;scheduled=0
    InspectFrame.unit='target'
    function UnitGUID(unit)return units[unit]and units[unit].guid end
    function GetInventoryItemID(unit,slot)assert(unit,'nil inventory unit');inventoryReads=inventoryReads+1;return units[unit]and units[unit].items[slot]end
    function GetInventoryItemTexture(unit,slot)local id=units[unit]and units[unit].items[slot];return id and ('Icon'..id)end
    function GetInventoryItemCount()return 1 end
    function GetItemInfo(id)queries[#queries+1]=id;local quality=qualities[id];if quality~=nil then return 'Item'..id,'Link'..id,quality end end
    function SetItemButtonTexture(button,texture)button.nativeTexture=texture end
    function SetItemButtonCount(button,count)button.nativeCount=count end
    function UnitHasRelicSlot()return false end
    ITEM_QUALITY_COLORS={}
    for i=0,7 do ITEM_QUALITY_COLORS[i]={r=i/8,g=0.5,b=1-i/8}end
    function NotifyInspect()error('skin must not request inspect')end
    function ClearInspectPlayer()error('skin must not clear inspect owner')end
    function hooksecurefunc(name,hook)
      local original=_G[name];assert(type(original)=='function');_G[name]=function(...)original(...);hook(...)end
    end
    function DefaultBorder(button)
      for i=1,4 do if button.backdrop.border[i]~=E.media.bordercolor[i]then return false end end;return true
    end
    function QualityBorder(button,quality)
      local c=ITEM_QUALITY_COLORS[quality];local b=button.backdrop.border;return b[1]==c.r and b[2]==c.g and b[3]==c.b
    end
    ''')
    # Actual native callback sets hasItem before the real skin's secure hook.
    fixture = ROOT / 'Development/Fixtures/inspect_paperdoll335.lua'
    pin = json.loads(source('Development/Fixtures/inspect_paperdoll335.json'))
    assert hashlib.sha256(fixture.read_bytes()).hexdigest() == pin['sha256']
    vm.execute(fixture.read_text('utf-8-sig'))
    math = source('ElvUI/Core/General/Math.lua')
    vm.execute('local E=E;local tremove,tinsert=table.remove,table.insert\n' + between(math, 'do\n\tlocal WaitTable = {}', '\nfunction E:StringTitle('))
    vm.execute('''
    timerFrame=frames[#frames];local delay=E.Delay
    function E:Delay(...)scheduled=scheduled+1;return delay(self,...)end
    function Tick()local callback=timerFrame:GetScript('OnUpdate');if callback then callback(timerFrame,0.11)end end
    function Drain()for _=1,50 do Tick()end;assert(timerFrame:GetScript('OnUpdate')==nil,'timer did not quiesce')end
    ''')
    api = source('ElvUI/Core/General/API.lua')
    vm.execute('local E=E\n' + between(api, 'function E:GetQualityColor(', '\nfunction E:InverseClassColor('))
    vm.execute(source('ElvUI/Core/Modules/Skins/Blizzard/Inspect.lua'))
    vm.execute("skinCallbacks.Skin_Blizzard_InspectUI();assert(InspectFrameCloseButton.closeSkinned and InspectHeadSlot.styled)")
    return vm


class InspectCache(unittest.TestCase):
    def test_native_first_show_cold_cache_then_quality_arrival(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                InspectPaperDollFrame_OnShow()
                assert(InspectHeadSlot.hasItem==1 and DefaultBorder(InspectHeadSlot)and scheduled==1)
                assert(InspectHeadSlot.nativeTexture=='Icon1001'and InspectHeadSlot.nativeCount==1)
                qualities[1001]=4;Tick();assert(QualityBorder(InspectHeadSlot,4));Drain()
                assert(#queries==2 and DefaultBorder(InspectNeckSlot))
                ''')

    def test_cached_quality_low_quality_and_empty_slot(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                for quality=0,7 do
                  qualities[1001]=quality;InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                  assert(quality>1 and QualityBorder(InspectHeadSlot,quality)or quality<=1 and DefaultBorder(InspectHeadSlot))
                end
                for _,quality in ipairs({'bad',false,{},0/0,math.huge})do
                  qualities[1001]=quality;InspectPaperDollItemSlotButton_Update(InspectHeadSlot);assert(DefaultBorder(InspectHeadSlot))
                end
                units.target.items[1]=nil;InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                assert(InspectHeadSlot.hasItem==nil and DefaultBorder(InspectHeadSlot)and scheduled==0)
                ''')

    def test_uncached_item_retries_are_bounded_and_duplicate_updates_coalesce(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                for _=1,100 do InspectPaperDollItemSlotButton_Update(InspectHeadSlot)end
                assert(scheduled==1);Drain();assert(scheduled==10 and DefaultBorder(InspectHeadSlot))
                for _=1,100 do InspectPaperDollItemSlotButton_Update(InspectHeadSlot)end
                assert(scheduled==10 and timerFrame:GetScript('OnUpdate')==nil)
                qualities[1001]=3;InspectPaperDollItemSlotButton_OnEvent(InspectHeadSlot,'UNIT_INVENTORY_CHANGED','target')
                assert(QualityBorder(InspectHeadSlot,3)and scheduled==10)
                ''')

    def test_stale_unit_guid_item_or_slot_callback_cannot_write(self):
        for engine in ENGINES:
            for change in ["InspectFrame.unit='mouseover'", "units.target.guid='0x0000000000000003'", "units.target.items[1]=1002", "InspectHeadSlot.id=2", "InspectFrame.unit=nil"]:
                with self.subTest(engine=engine, change=change):
                    vm = host(engine)
                    vm.execute('''InspectPaperDollItemSlotButton_Update(InspectHeadSlot);beforeQueries=#queries
                    InspectHeadSlot.backdrop:SetBackdropBorderColor(0.9,0.8,0.7,1)
                    ''' + change + '''
                    qualities[1001]=4;qualities[1002]=3;Drain()
                    local c=InspectHeadSlot.backdrop.border;assert(c[1]==0.9 and c[2]==0.8 and c[3]==0.7 and #queries==beforeQueries)
                    ''')

    def test_new_request_survives_old_timer_and_hide_reopen(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                units.target.items[1]=1002;InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                qualities[1001]=4;qualities[1002]=3;Tick();assert(QualityBorder(InspectHeadSlot,3));Drain()
                qualities[1002]=nil;InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                InspectFrame:Hide();InspectFrame:Show();InspectPaperDollItemSlotButton_Update(InspectHeadSlot)
                local n=#queries;qualities[1002]=2;Tick();assert(#queries==n+1 and QualityBorder(InspectHeadSlot,2));Drain()
                ''')

    def test_hidden_missing_guid_and_removed_item_cancel_without_queries(self):
        for engine in ENGINES:
            for change in ["InspectFrame:Hide()", "InspectPaperDollFrame:Hide()", "units.target.guid=nil", "units.target.items[1]=nil;InspectHeadSlot.hasItem=nil"]:
                with self.subTest(engine=engine, change=change):
                    vm = host(engine)
                    vm.execute("InspectPaperDollItemSlotButton_Update(InspectHeadSlot);local n=#queries;" + change + ";Drain();assert(#queries==n)")

    def test_two_slots_resolve_independently_on_native_inventory_event(self):
        for engine in ENGINES:
            with self.subTest(engine=engine):
                vm = host(engine)
                vm.execute('''
                units.target.items[2]=1002;InspectPaperDollFrame_OnShow();assert(scheduled==2)
                qualities[1001]=4;Tick();assert(QualityBorder(InspectHeadSlot,4)and DefaultBorder(InspectNeckSlot))
                qualities[1002]=2;InspectPaperDollItemSlotButton_OnEvent(InspectNeckSlot,'UNIT_INVENTORY_CHANGED','wrong')
                assert(DefaultBorder(InspectNeckSlot));InspectPaperDollItemSlotButton_OnEvent(InspectNeckSlot,'UNIT_INVENTORY_CHANGED','target')
                assert(QualityBorder(InspectNeckSlot,2));Drain();assert(QualityBorder(InspectHeadSlot,4)and QualityBorder(InspectNeckSlot,2))
                ''')


if __name__ == '__main__':
    unittest.main()
