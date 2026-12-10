-- Actual LootRoll.lua, isolated native recorders. Run from repository root in Lua 5.1.
local path = arg and arg[1] or "ElvUI/Modules/Misc/LootRoll.lua"
local file = assert(io.open(path, "rb")); local source = file:read("*a"); file:close()
local function boot()
   local s = {now=100,left=60000,quality=2,bop=false,name="Equipment",rolls={},popups={},order={}}
   local methods = {}
   for _,name in ipairs({"Size","Point","SetTemplate","SetFrameStrata","CreateBackdrop","SetTexture","SetTexCoord","SetBlendMode","SetGradientAlpha","SetInside","SetStatusBarTexture","SetStatusBarColor","SetAlpha","SetFrameLevel","SetAllPoints","FontTemplate","SetNormalTexture","SetPushedTexture","SetHighlightTexture","SetMotionScriptsWhileDisabled","SetHitRectInsets","SetJustifyH","SetVertexColor","SetMinMaxValues","SetValue","SetFont"}) do
      methods[name] = function() end
   end
   function methods:SetScript(event,fn) self.scripts[event]=fn end
   function methods:GetFrameLevel() return 5 end
   function methods:GetWidth() return 328 end
   function methods:GetNormalTexture() return {} end
   function methods:SetText(text) self.text=text end
   function methods:GetText() return self.text or "" end
   function methods:SetFormattedText(format,...) self.text=string.format(format,...) end
   function methods:Show() self.shown=true end
   function methods:Hide() self.shown=false end
   function methods:Enable() self.enabled=true end
   function methods:Disable() self.enabled=false end
   function methods:CreateTexture() return CreateFrame("Texture") end
   function methods:CreateFontString() return CreateFrame("FontString") end
   CreateFrame = function() return setmetatable({scripts={}},{__index=methods}) end
   UIParent=CreateFrame("Frame");MAX_PLAYER_LEVEL=80
   GetLocale=function() return "enUS" end
   GetTime=function() return s.now end
   GetLootRollTimeLeft=function() return s.left end
   GetLootRollItemLink=function(id) return "item:"..id end
   GetLootRollItemInfo=function() return "icon",s.name,1,s.quality,s.bop,true,true,true end
   RollOnLoot=function(id,kind) s.rolls[#s.rolls+1]={id=id,kind=kind};s.order[#s.order+1]="NATIVE" end
   IsAddOnLoaded=function() return s.dkpLoaded end
   SetDesaturation=function() end;AlertFrame_FixAnchors=function() end
   ITEM_QUALITY_COLORS={[2]={r=0,g=1,b=0},[4]={r=1,g=0,b=1}}
   table.wipe=function(t) for k in pairs(t) do t[k]=nil end end
   local misc={numFrames=0}
   local e={UIParent=UIParent,Border=1,Spacing=1,TexCoords={0,1,0,1},media={normTex="texture"},mylevel=80,db={general={autoRoll=true}}}
   function e:GetModule() return misc end
   function e:RegisterStatusBar() end
   function e:StaticPopup_Hide(which,id) s.popups[#s.popups+1]={which=which,id=id} end
   ElvUI={e};MortoizeGuildDKPRaidLootAPI=nil
   assert(loadstring(source,"@"..path))("ElvUI",{e,{},{},{},{}})
   s.misc=misc
   function s:provider(state)
      MortoizeGuildDKPRaidLootAPI={GetCapabilities=function() return {api=1,nativeRollOwner=1,manualRollNotice=1} end,
         GetNativeRollHandling=function() return {state=state} end,
         NotifyManualRoll=function(id,kind) self.manual={id=id,kind=kind};self.order[#self.order+1]="MANUAL" end}
   end
   return s
end
local passed,failed=0,0
local function test(name,fn)
   local ok,why=pcall(fn)
   if ok then passed=passed+1;print("PASS "..name)
   else failed=failed+1;print("FAIL "..name..": "..tostring(why)) end
end
test("standalone_auto_roll_and_explicit_none_keep_native_choice",function()
   local s=boot();s.misc:START_LOOT_ROLL(nil,1,60000)
   assert(#s.rolls==1 and s.rolls[1].id==1 and s.rolls[1].kind==3)
   s:provider("NONE");s.misc:START_LOOT_ROLL(nil,2,60000)
   assert(#s.rolls==2 and s.rolls[2].id==2 and s.rolls[2].kind==3)
end)
test("dkp_manual_legacy_and_failed_providers_never_compete",function()
   local s=boot();assert(s.misc.nativeRollOwnerBridge==1);s:provider("DKP");s.misc:START_LOOT_ROLL(nil,1,60000)
   s:provider("MANUAL");s.misc:START_LOOT_ROLL(nil,2,60000)
   MortoizeGuildDKPRaidLootAPI=nil;s.dkpLoaded=true;s.misc:START_LOOT_ROLL(nil,3,60000)
   MortoizeGuildDKPRaidLootAPI={GetCapabilities=function() error("provider unavailable") end};s.misc:START_LOOT_ROLL(nil,4,60000)
   assert(#s.rolls==0 and #s.misc.RollBars==4)
   for _,frame in ipairs(s.misc.RollBars) do assert(frame.shown) end
end)
test("manual_notice_precedes_exact_native_roll",function()
   local s=boot();s:provider("DKP");s.misc:START_LOOT_ROLL(nil,71,60000)
   local b=s.misc.RollBars[1].passButton;b.scripts.OnClick(b)
   assert(#s.order==2 and s.order[1]=="MANUAL" and s.order[2]=="NATIVE")
   assert(s.manual.id==71 and s.manual.kind==0 and #s.rolls==1 and s.rolls[1].id==71 and s.rolls[1].kind==0)
end)
test("duplicate_and_late_start_do_not_resurrect_cancelled_roll",function()
   local s=boot();s:provider("DKP");s.misc:START_LOOT_ROLL(nil,41,60000);s.misc:START_LOOT_ROLL(nil,41,60000)
   assert(#s.misc.RollBars==1)
   s.misc:CANCEL_LOOT_ROLL(nil,41);local frame=s.misc.RollBars[1]
   assert(not frame.rollID and not frame.shown and s.popups[#s.popups].id==41)
   s.misc:START_LOOT_ROLL(nil,41,60000);assert(not frame.rollID and #s.misc.RollBars==1)
   s.misc:CANCEL_LOOT_ROLL(nil,42);s.misc:START_LOOT_ROLL(nil,42,60000);assert(not frame.rollID)
end)
test("expiry_releases_and_reuse_clears_previous_result_state",function()
   local s=boot();s:provider("DKP");s.misc:START_LOOT_ROLL(nil,81,60000);local frame=s.misc.RollBars[1]
   frame.rollResults.Peer={1,"MAGE"};frame.needButton.text:SetText("4")
   s.left=0;frame.status.scripts.OnUpdate(frame.status)
   assert(not frame.rollID and not frame.shown and next(frame.rollResults)==nil and frame.needButton.text:GetText()=="")
   assert(s.popups[#s.popups].id==81)
   s.left=60000;s.misc:START_LOOT_ROLL(nil,82,60000)
   assert(#s.misc.RollBars==1 and frame.rollID==82 and frame.itemButton.rollID==82 and frame.itemButton.link=="item:82")
end)
test("unknown_metadata_and_expired_rolls_do_not_allocate_bars",function()
   local s=boot();s.name=nil;s.misc:START_LOOT_ROLL(nil,1,60000);assert(#s.misc.RollBars==0)
   s.name="Equipment";s.left=0;s.misc:START_LOOT_ROLL(nil,2,60000)
   assert(#s.misc.RollBars==0 and #s.rolls==0)
end)
print("ElvUI loot roll tests: "..passed.." passed, "..failed.." failed")
assert(failed==0,"ElvUI loot roll regression failure")
