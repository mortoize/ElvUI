"""Exercise the actual dropdown hooks, preserving the template-owned click."""
from pathlib import Path
import unittest
from lupa import lua51, luajit21


class SecureRoles(unittest.TestCase):
    def test_role_actions(self):
        src = Path(__file__).resolve().parents[1] / 'ElvUI/Core/General/Dropdown.lua'
        for runtime in (lua51, luajit21):
            with self.subTest(runtime=runtime.__name__):
                vm = runtime.LuaRuntime()
                vm.execute("""
                    ElvUI={{}}; hooks={}; leader=true; combat=false; clicks=0; closes=0
                    function hooksecurefunc(name,fn) hooks[name]=fn end
                    function InCombatLockdown() return combat end
                    function IsPartyLeader() return leader end
                    function IsRaidOfficer() return false end
                    function UnitExists(u) return u=='raid3' or u=='raid5' end
                    UIDROPDOWNMENU_MENU_LEVEL=1; UIDROPDOWNMENU_MAXBUTTONS=2
                    DropDownList1={HookScript=function(_,name,fn) hooks[name]=fn end}
                    function CloseDropDownMenus() closes=closes+1;hooks.OnHide() end
                    function RegisterStateDriver(b,k,v)
                        assert(k=='combat' and v=='[combat] 1; 0')
                        b.enter=assert(loadstring('return function(self,newstate) '..b['_onstate-combat']..' end'))()
                    end
                    function CreateFrame(_,name,parent,template)
                        assert(template:find('SecureActionButtonTemplate') and template:find('SecureHandlerStateTemplate'))
                        local b={};_G[name]=b
                        function b:SetFrameStrata() end
                        function b:Hide() assert(not combat or secure);self.visible=false end
                        function b:Show() assert(not combat);self.visible=true end
                        function b:SetAttribute(k,v) assert(not combat);self[k]=v end
                        function b:SetScript(k,v) assert(k~='OnClick');self[k]=v end
                        function b:ClearAllPoints() self.anchor=nil end
                        function b:SetAllPoints(a) assert(not self.anchor);self.anchor=a end
                        function b:OnClick()
                            assert(self.visible and self.action=='toggle')
                            clicks=clicks+1;self:PostClick()
                        end
                        return b
                    end
                    for i,value in ipairs({'RAID_MAINTANK','RAID_MAINASSIST'}) do
                        local row={value=value,enabled=1}
                        function row:IsShown() return true end
                        function row:IsEnabled() return self.enabled end
                        function row:GetScript(k)
                            if k=='OnClick' then return function() error('unsafe replay') end end
                            return function(owner,...) assert(owner==row and select('#',...)==0); hover=k end
                        end
                        _G['DropDownList1Button'..i]=row
                    end
                """)
                vm.execute(src.read_text('utf-8-sig'))
                vm.execute("""
                    local show=hooks.UnitPopup_ShowMenu
                    local t,a=ElvUI_SecureTankButton,ElvUI_SecureAssistButton
                    show({},'RAID',nil);assert(not t.visible and not a.visible)
                    show({which='RAID',userData=3},'RAID',nil)
                    assert(t.type=='maintank' and t.unit=='raid3' and a.type=='mainassist')
                    t:OnEnter();assert(hover=='OnEnter');t:OnLeave();assert(hover=='OnLeave')
                    t:OnClick();assert(clicks==1 and closes==1 and not a.visible and not t.visible)
                    show({},'RAID','raid5');assert(a.unit=='raid5');a:OnClick()
                    assert(clicks==2 and closes==2)
                    leader=false;show({},'RAID','raid3');assert(not t.visible and not a.visible)
                    leader=true;DropDownList1Button1.enabled=0;show({},'RAID','raid3')
                    assert(not t.visible and a.visible)
                    combat=true;secure=true;t:enter('1');a:enter('1');secure=false
                    hooks.OnHide();show({},'RAID','raid5');assert(not t.visible and not a.visible)
                    combat=false;DropDownList1Button1.enabled=true;show({},'RAID','raid5')
                    assert(t.visible and a.visible and t.unit=='raid5')
                """)


if __name__ == '__main__':
    unittest.main()
