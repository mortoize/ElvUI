# ElvUI7 compatibility — secure raid assignment release

Original WotLK 3.3.5a / build 12340 / Interface 30300; Lua 5.1 and LuaJIT.

Current maintenance release: **2027.01.01-Mortoize-RC1**. The RC6 release table below
records the accepted base; its companion packages remain API-compatible.
The upstream core version remains **7.01**. Maintained core package:
**2027.01.01-Mortoize-RC1**; Mortoize API **1**, optional
`optionsNavigation=1` and `tooltipLayout=1`.

Install `ElvUI`, `ElvUI_Libraries` and `ElvUI_Options` together from the same
core ZIP. Back up the entire existing addons and WTF before upgrading; remove
the obsolete `ElvUI_OptionsUI` folder only after that backup. Keep SavedVariables.
Profile conversion retains the original ElvUI6 snapshot. RoleUISync keeps its
original templates and derives apply views; its schema2 exports are unreadable
by older binaries. Downgrading requires the matching old packages and WTF backup.

The following own releases form the reviewed set. Matching release labels are
not a runtime requirement: API/capability/data schemas decide compatibility.
CI dependency commit pins identify reproducible reviewed inputs, not upper
runtime version limits. Standalone products keep their standalone behavior.

| Package | Own release |
| --- | --- |
| ElvUI_InspectData | [0.4.18-RC1](https://github.com/mortoize/InspectData-WOTLK/releases/tag/v0.4.18-RC1) |
| ElvUI_GearLens | [0.18.11-RC1](https://github.com/mortoize/GearLens-WOTLK/releases/tag/v0.18.11-RC1) |
| ElvUI_GRM | [2.9.8-RC1](https://github.com/mortoize/GRM-WOTLK/releases/tag/v2.9.8-RC1) |
| ElvUI_GuildDKP | [0.16.7-RC1](https://github.com/mortoize/GuildDKP-WOTLK/releases/tag/v0.16.7-RC1) |
| RoleUISync | [0.4.27-RC1](https://github.com/mortoize/RoleUISync-WOTLK/releases/tag/v0.4.27-RC1) |
| ElvUI_CarboniteRevisited | [0.4.13-RC1](https://github.com/mortoize/CarboniteRevisited-WOTLK/releases/tag/v0.4.13-RC1) |
| Mortoizes_RaidCooldowns | [0.1.13-RC1](https://github.com/mortoize/RaidCooldowns-WOTLK/releases/tag/v0.1.13-RC1) |
| Mortoizes_Auctions | [0.2.8-RC1](https://github.com/mortoize/Auctions-WOTLK/releases/tag/v0.2.8-RC1) |
| Mortoizes_RaidFails | [0.10.7-RC1](https://github.com/mortoize/RaidFails-WOTLK/releases/tag/v0.10.7-RC1) |
| Mortoizes_RaidHelper | [0.1.8-RC1](https://github.com/mortoize/RaidHelper-WOTLK/releases/tag/v0.1.8-RC1) |
| DeathRollMate | [2.2.4-RC1](https://github.com/mortoize/DeathRollMate-WOTLK/releases/tag/v2.2.4-RC1) |
| ElvUI_PlayerAlias | [0.3.12-RC3](https://github.com/mortoize/PlayerAlias-WOTLK/releases/tag/v0.3.12-RC3) |
| Mortoizes_AutoFlood | [0.2.4-RC1](https://github.com/mortoize/AutoFlood-WOTLK/releases/tag/v0.2.4-RC1) |
| Mortoizes_WhisperHelper | [0.2.4-RC1](https://github.com/mortoize/WhisperHelper-WOTLK/releases/tag/v0.2.4-RC1) |
| MortoizeStabilityMonitor | [0.3.4-RC1](https://github.com/mortoize/StabilityMonitor-WOTLK/releases/tag/v0.3.4-RC1) |
| DataStore-WOTLK | [0.2.5-RC1](https://github.com/mortoize/DataStore-WOTLK/releases/tag/v0.2.5-RC1) |
| Mortoizes_RealmTools | [0.6.3-RC1](https://github.com/mortoize/RealmTools-WOTLK/releases/tag/v0.6.3-RC1) |
| ElvUI | [2026.12.17-Mortoize-RC6](https://github.com/mortoize/ElvUI/releases/tag/v2026.12.17-Mortoize-RC6) |
| ElvUI_AddOnSkins | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_AddOnSkins/releases/tag/v2026.12.17-Mortoize-RC1) |
| ElvUI_ProjectZidras | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_ProjectZidras/releases/tag/v2026.12.17-Mortoize-RC1) |
| ElvUI_Enhanced | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_Enhanced/releases/tag/v2026.12.17-Mortoize-RC1) |
| ElvUI_CustomTweaks | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_CustomTweaks/releases/tag/v2026.12.17-Mortoize-RC1) |
| ElvUI_DTBars2 | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_DTBars2/releases/tag/v2026.12.17-Mortoize-RC1) |
| ElvUI_MicrobarEnhancement | [2026.12.17-Mortoize-RC1](https://github.com/mortoize/ElvUI_MicrobarEnhancement/releases/tag/v2026.12.17-Mortoize-RC1) |

Upstream source provenance is retained in Git history and native credits:
[BigTerrick core 4f7e28a5](https://github.com/BigTerrick/ElvUI/commit/4f7e28a5a26c5f462e64d339c493cc5fa8229e87),
[AddOnSkins 9e11ca10](https://github.com/BigTerrick/ElvUI_AddOnSkins/commit/9e11ca1097472a1ae058306b474bd3e2505aad6c),
[Enhanced 973e3cd1](https://github.com/BigTerrick/ElvUI_Enhanced/commit/973e3cd1c3f84494aa4feb3265db6369bff98fb7).
Native addon versions remain unchanged; `X-Mortoize-Release` identifies our package.

`E:MortoizeOpenOptions(path)` accepts group-key arrays or comma-separated paths.
Deep links and native EC search keep the product's inner navigation visible.
No shared AceConfig widget prototype is patched. Profile, Note, inspect, score,
SavedVariables and protocol owners remain unchanged.

Tooltip finalization reads bounded geometry immediately and once on the next
frame, cancelling stale work on hide/clear. It does not change content, fonts,
anchors, scores or player data. Normal operation requires no diagnostic capture.
`/mtip start` is an optional bounded geometry-only diagnostic; `/mtip export`
copies transient geometry without text, names, GUIDs or item links. Capture itself
can finalize layout, so visual acceptance must run with capture stopped.
`/mtip layoutoff` and `/mtip layouton` are RAM-only A/B controls; reload restores
the default. The export ScrollFrame uses the native named-frame contract.

The user accepted the migrated configuration/tooltip behavior and the final
PlayerAlias viewport fix on 2026-12-17 and authorized own-base integration and
closure. This RC records that observed acceptance; it does not claim exhaustive
raid/combat/locale/performance or every third-party addon acceptance. Source and
actual installer tests run on both Lua engines. The core RC6 changes release
metadata/documentation only relative to the accepted RC5 Lua implementation.
Exact source commits, file hashes and test evidence accompany each release.


## RC7: accepted native popup and threat-color fixes

The tooltip layout adapter checks every required native script before adding
state or hooks. Ordinary Frames such as AutoCompleteBox keep their existing
ElvUI skin and receive no tooltip-only callbacks. Real native/custom tooltips
retain the same read-only layout finalization, generation and hide/clear rules.

Threat colors accept numeric, named and hybrid RGB tables, with a neutral
fallback for absent or invalid values. The threat bar and reactioncolor tag
work with UnitFrames disabled. Existing configured colors and the native threat
values remain unchanged; no module is enabled and no palette/profile is rewritten.

Both recorded failures reproduce against RC6. Source and actual-ZIP regressions
exercise strict native script capability, the actual popup skin callbacks and
the actual oUF color producer on Lua5.1 and LuaJIT. The user accepted the installed RC7 fixes on 2026-12-17. This numbered RC
does not claim exhaustive raid/combat/performance acceptance. Install the three
RC7 core directories together.


## 2026.12.18 RC1: uninitialized chat-bubble font height

Enhanced can create a FontString without a font object before calling the core
SkinBubble. With Replace Font off, its GetFont height can be an uninitialized
tiny positive number, which passed the old non-positive/NaN guard and reached
native SetFont. The core FontTemplate now accepts numeric, finite heights of at
least one UI unit, otherwise using a valid profile size or the default size.
Valid explicit fractional sizes, inherited native fonts, replacement font/style
and later UpdateFontTemplates refresh behavior are retained. Profile and private
settings are not rewritten. Existing Enhanced packages need no companion update;
the actual accepted Enhanced event, creation and pool paths are regression-tested
against the new core. The read-only peer fixture is test-only, not an installer
payload. The user accepted this candidate for own-base integration on
2026-12-18. Native C/render and exhaustive raid/combat/performance verification
are not claimed.

Install all three core directories from this candidate together; native version
7.01, Mortoize API1 and optional capability versions remain unchanged.


## 2026.12.18 RC2: uncached item quality in the native Inspect skin

Missing GetItemInfo quality is no longer compared with a number. The slot uses
the existing default border until quality is cached, then retains the original
quality > 1 color rule. Native updates coalesce into one pending retry per slot;
a maximum of ten delayed reads at nominal 0.1-second intervals prevents endless
polling. Exhausted slots can still color on a later native inventory update.
Each retry checks the inspect unit, GUID, slot and item identity. Closing Inspect
or hiding the paper-doll tab invalidates pending requests; old callbacks cannot
write over a new request. No new NotifyInspect/ClearInspectPlayer calls, shared
inspect queues, stored data or protocols are introduced.

Actual original 3.3.5a paper-doll show/update/inventory-event callbacks, the whole
skin initialization and the real core Delay queue are regression-tested on both
Lua engines. Cache arrival, empty/low-quality slots, bounded retries, duplicate
updates, target/GUID/item/slot changes, hide/reopen and independent slots are
covered. The native UI reference fixture is development-only. This is an offline
regression result. The user accepted this fix for own-base integration and
versioned release on 2026-12-22. Native render and exhaustive raid/combat
verification remain separate.
Install all three core roots together. Native 7.01, API1 and optional capability
versions remain unchanged; InspectData and other companions need no new package.
