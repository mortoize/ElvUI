# ElvUI7 candidate compatibility

Core feature candidate: **2026.12.17-Mortoize-RC3**, build **2026.12.17-Mortoize-ElvUI7-RC3**.
It targets original WotLK 3.3.5a (12340 / Interface 30300), Lua 5.1 and LuaJIT.

When using ElvUI, install all three directories from the same Mortoize ElvUI
package: `ElvUI`, `ElvUI_Libraries`, `ElvUI_Options`. Remove the obsolete
`ElvUI_OptionsUI` directory after a complete backup. Required Mortoize API: **1**.
Standalone products retain their standalone behavior.

Pinned source family:

- [ElvUI 7.01, BigTerrick 4f7e28a5](https://github.com/BigTerrick/ElvUI/commit/4f7e28a5a26c5f462e64d339c493cc5fa8229e87)
- [AddOnSkins 1.07, BigTerrick 9e11ca10](https://github.com/BigTerrick/ElvUI_AddOnSkins/commit/9e11ca1097472a1ae058306b474bd3e2505aad6c)
- [Enhanced 1.06, BigTerrick 973e3cd1](https://github.com/BigTerrick/ElvUI_Enhanced/commit/973e3cd1c3f84494aa4feb3265db6369bff98fb7)

The three core roots must have the same build. The reviewed companion RC1
packages remain compatible; their release labels need not match this core candidate.
Compatibility depends on API/schema capabilities. Legacy profile providers may
register a pure `RegisterLegacyInputAdapter(owner, version, normalize)` callback
when `ProfileMigration.legacyInputAdapters == 1`. It receives a detached legacy
profile plus scalar hints before conversion; private/global scopes and the
original raw migration archive remain owned by the core. Unrecognized alias
collisions still reject before writes. Register during addon load, before native
DB initialization. This optional extension keeps the existing Stage schema1.

RC3 fixes two startup regressions found with RC2. Older tag plugins may use
`ElvUI.oUF`; this load-time export now points to the same native framework and
tag registry as `E.oUF`. Binding migration validates the named commands declared
in `ElvUI/Bindings.xml`, before ActionBars creates their display labels. Existing
binding freshness checks, save validation and transactional rollback remain in
place. No plugin replacement or manual SavedVariables edit is required for these
two fixes. Tests cover the early exports, all 60 named command targets, late
native labels and rejection of an unknown command even with a display label.

Exact installer and file SHA256 values are recorded in the
deployment receipt. Native upstream Version fields are retained in forks;
`X-Mortoize-Release` identifies the maintained fork candidate.

Profile conversion retains the first original ElvUI6 snapshot. RoleUISync
retains original templates/states and derives apply views. Its new export payload
uses schema2 (RUI1 transport and Graph1 storage remain unchanged). Older binaries
cannot read those new exports. Before any downgrade, restore the complete matching
addon package and its pre-upgrade WTF backup while the game is closed.

Offline source/installer verification and ingame acceptance are separate.
This is a feature-branch test candidate, not an accepted stable release.

RC4 fixes the native FrameXML load failures recorded for the ten Mortoize Lua
scripts in RC3. The two loader XML files now use WotLK backslash separators.
The installer gate rejects forward slashes in TOC/Script/Include references
before normalizing paths, and checks their ordered dependency graph. A cold
namespace regression loads all ten actual provider scripts in that order and
registers the actual nameplate/chat-bubble consumers on both Lua engines.
No pre-created Mortoize table masks a missing provider. API/schema versions are
unchanged; reviewed DTBars2 RC2, MerfinUI RC2, MerfinPlus RC1 and other companion
RC1 packages remain compatible. Install all three core directories from RC4.

## Configuration navigation and tooltip diagnostics

`E:MortoizeOpenOptions(path)` accepts the existing comma-separated string or an
array of group keys. Mortoize API1 now advertises additive `optionsNavigation=1`.
Deep links retain the product tree under ElvUI7's hidden root; native tabs,
select groups, plugin contributions and legacy tree hosts retain their behavior.
Unknown/non-group paths reject before selection. The global Dialog is unchanged.

The optional `/mtip start` command records at most 24 geometry-only samples over
30 seconds. Hover a unit/item, then use `/mtip export` to copy the transient
report. `/mtip stop` cancels capture. It exports no tooltip text, player names,
GUIDs, item links, Notes or SavedVariables and changes no tooltip geometry.
It is disabled by default; native geometry/root-cause acceptance is pending.


## EC and tooltip presentation candidate (2026-12-17)

`optionsNavigation=1` keeps the native product tree visible when opening a deep page through `E:MortoizeOpenOptions(path)`. `tooltipLayout=1` provides `E.Mortoize:QueueTooltipLayout(tooltip, force)` for bounded, read-only native geometry finalization. Missing capabilities retain the consumer's normal ElvUI route. Compatibility uses APIs and schemas, not matching RC labels.

The tooltip adapter coalesces one deferred refresh per tooltip and cancels stale work on clear/hide. It reads geometry only; no text, GUID, Note, score, anchor or font is changed. Native rendering acceptance remains pending. `/mtip layoutoff` and `/mtip layouton` permit a RAM-only A/B; a reload restores the default. `/mtip start` is a separate bounded diagnostic and itself affects native layout, so final visual checks must run with capture stopped. The export window uses a named native ScrollFrame.

Mortoize compatibility settings now use five tree pages with English/Hungarian captions. Their existing leaf callbacks and profile/private setting owners are retained. The presentation language selector belongs to this compatibility page only.


RC5 also routes native EC search results through optionsNavigation, preserving the product menu. The RC4 tooltip implementation and API1 remain unchanged; its first native user check without capture was positive. Product CI pins to RC4 are reproducible reviewed inputs, not an upper runtime version limit. Full configuration/font/combat acceptance is still pending.
