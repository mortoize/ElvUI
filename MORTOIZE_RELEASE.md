# ElvUI 2026.12.17-Mortoize-RC7

Accepted fix for the two Swatter regressions observed after the ElvUI7 migration:
ordinary popup Frames no longer receive tooltip-only scripts, and threat colors
work with the native numeric oUF palette when UnitFrames is disabled. The related
reactioncolor tag preserves the same palette and configured colors. Missing or
invalid colors fall back to neutral without changing profiles or palette owners.

Native threat values, role/status rules and the accepted tooltip geometry
finalization are retained. The generic popup skin remains operational.
Source and actual ZIP gates cover both Lua5.1 and LuaJIT. The user accepted the
installed fixes on 2026-12-17. This numbered RC does not claim exhaustive raid,
combat or performance acceptance. Install all three core roots from this package.
See COMPATIBILITY.md.
