import unittest
from test_world_discovery import game as frame_game
from test_profile_migration import Lua51,LuaJIT,ROOT

HOST=r'''
M={RollBars={}};local W=getmetatable(UIParent).__index
function W:SetShown(v)if v then self:Show()else self:Hide()end end
function W:SetEnabled(v)self.enabled=v end
function W:SetVertexColor(...)self.vertex={...}end
function W:SetStatusBarColor(...)self.color={...}end
function W:GetFrameStrata()return'LOW'end
local function label(parent)return parent:CreateFontString()end
local function bar()
 local f=CreateFrame('Frame',nil,UIParent);f:Hide();f.rolls={}
 f.button=CreateFrame('Button',nil,f);f.button.icon=f.button:CreateTexture();f.button.stack=label(f.button);f.button.ilvl=label(f.button);f.button.questIcon=f.button:CreateTexture()
 for _,name in ipairs({'need','greed','pass','disenchant'})do f[name]=CreateFrame('Button',nil,f);f[name].text=label(f[name]);f[name].parent=f end
 f.name=label(f);f.bind=label(f);f.status=CreateFrame('StatusBar',nil,f);f.status.spark=f.status:CreateTexture();f.status.backdrop=CreateFrame('Frame',nil,f.status);f.status.parent=f
 M.RollBars[#M.RollBars+1]=f
end
for _=1,5 do bar()end
E.mylevel=80;MAX_PLAYER_LEVEL=80;E.db.general={autoRoll=true,lootRoll={qualityName=true,qualityItemLevel=true,qualityStatusBar=true,qualityStatusBarBackdrop=true}};E.media.backdropfadecolor={0,0,0,1}
function E:GetItemQualityColor()return 0,1,0 end
function E:StaticPopup_Hide(_,id)lastPopup=id end
B={BindText={BoE='BoE'},GetBindTypeText=function()return'BoE'end,IsItemEligibleForItemLevelDisplay=function()return true end,GetItemQuestInfo=function()return false end}
L={BoP='BoP'};ITEM_QUALITY_COLORS={[2]={}};left=60000;itemName='Item';quality=2;bop=false;actions={};loaded=false
function IsAddOnLoaded()return loaded end
function GetLootRollTimeLeft()return left end
function GetLootRollItemInfo()return'icon',itemName,1,quality,bop,true,true,true end
function GetLootRollItemLink(id)return'item:'..id end
function GetItemInfo()return'Item','link',2,200,80,'Armor','Plate',1,'INVTYPE_HEAD'end
function AlertFrame_FixAnchors()end
function RollOnLoot(id,kind)actions[#actions+1]={id=id,kind=kind}end
function provider(state)
 MortoizeGuildDKPRaidLootAPI={GetCapabilities=function()return{api=1,nativeRollOwner=1}end,GetNativeRollHandling=function()return{state=state}end}
end
'''
def game(rt):
 v=frame_game(rt);v.execute(HOST)
 text=(ROOT/'ElvUI/Core/Modules/Misc/LootRoll.lua').read_text('utf-8-sig')
 chunks=[text[text.index('M.nativeRollOwnerBridge'):text.index('local locale =')],
         text[text.index('local waitingRolls ='):text.index('local function SetTip(')],
         text[text.index('local function StatusUpdate('):text.index('local iconCoords =')],
         text[text.index('function M:LootRoll_GetFrame('):text.index('function M:ParseRollChoice(')]]
 v.execute('local E,M,B,L=_G.E,_G.M,_G.B,_G.L;local next,pairs,ipairs=next,pairs,ipairs;local wipe,tremove=table.wipe,table.remove;local unpack=unpack\n'+'\n'.join(chunks)+'\nManualClick=ClickRoll;Tick=StatusUpdate')
 return v
class LootOwner(unittest.TestCase):
 def test_optional_owner_never_competes_with_dkp_or_uncertain_provider(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     M:START_LOOT_ROLL('event',1,60000);assert(#actions==1 and actions[1].kind==3)
     provider('NONE');M:START_LOOT_ROLL('event',2,60000);assert(#actions==2)
     provider('DKP');M:START_LOOT_ROLL('event',3,60000)
     provider('MANUAL');M:START_LOOT_ROLL('event',4,60000)
     MortoizeGuildDKPRaidLootAPI=nil;loaded=true;M:START_LOOT_ROLL('event',5,60000)
     assert(#actions==2 and M.RollBars[5].rollID==5)
    ''')
 def test_manual_notice_keeps_original_roll_identity_during_callback(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     provider('DKP');M:START_LOOT_ROLL('event',71,60000);local button=M.RollBars[1].pass;button.rolltype=0
     MortoizeGuildDKPRaidLootAPI.NotifyManualRoll=function(id,kind)assert(id==71 and kind==0 and #actions==0);M.RollBars[1].rollID=999 end
     ManualClick(button);assert(#actions==1 and actions[1].id==71 and actions[1].kind==0)
    ''')
 def test_cancel_expiry_queue_and_reuse_clear_all_visible_result_state(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     provider('DKP');for id=1,7 do M:START_LOOT_ROLL('event',id,60000)end
     M:CANCEL_LOOT_ROLL('event',6);local f=M.RollBars[1];f.rolls.Peer='old';f.need.text:SetText('4')
     M:CANCEL_LOOT_ROLL('event',1);assert(f.rollID==7 and next(f.rolls)==nil and f.need.text:GetText()==''and f.button.rollID==7)
     M:CANCEL_LOOT_ROLL('event',7);assert(not f.rollID and not f:IsShown()and lastPopup==7)
     M:START_LOOT_ROLL('event',7,60000);assert(not f.rollID)
     M:START_LOOT_ROLL('event',8,60000);left=0;Tick(f.status,.2);assert(not f.rollID and not f:IsShown()and lastPopup==8)
    ''')
 def test_invalid_or_expired_metadata_never_allocates_or_rolls(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=game(engine);v.execute('''
     for _,duration in ipairs({0,-1,math.huge,0/0})do M:START_LOOT_ROLL('event',1,duration)end
     left=0;M:START_LOOT_ROLL('event',2,60000);left=0/0;M:START_LOOT_ROLL('event',3,60000)
     left=60000;itemName=nil;M:START_LOOT_ROLL('event',4,60000)
     assert(#actions==0);for _,frame in ipairs(M.RollBars)do assert(not frame.rollID and not frame:IsShown())end
    ''')
if __name__=='__main__':unittest.main()
