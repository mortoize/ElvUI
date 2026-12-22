# ElvUI 2026.12.22-Mortoize-RC1

Fix the nil item-quality comparison when opening the native Inspect paper doll
before GetItemInfo has cached an equipped item. Unknown items use the default
border. A single pending retry per slot, limited to ten delayed reads, applies
quality once available; native later updates still recover after the budget.
Unit/GUID/slot/item identity and window/tab hide checks invalidate stale work.
No extra inspect requests, shared inspect queue or saved settings are introduced.

Tests exercise the actual original 3.3.5a paper-doll callbacks, the complete core
skin callback and the real E:Delay queue on Lua5.1/LuaJIT. Native verification
remains separate. The user accepted the existing fix for own-fork integration
and versioned release on 2026-12-22. Install all three roots
together; companion updates are not required. See COMPATIBILITY.md.
