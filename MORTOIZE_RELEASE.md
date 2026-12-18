# ElvUI 2026.12.18-Mortoize-RC1

Fix the invalid fontHeight raised when Enhanced creates a chat-bubble FontString
without an initialized font and the core inherits its tiny positive GetFont size.
FontTemplate rejects subpixel, non-numeric and non-finite sizes; it uses a valid
profile size or the original default without changing saved settings. Valid native
and explicit fractional fonts, replacement styling and profile refresh are kept.

Actual Enhanced chat-event -> core SkinBubble -> FontTemplate regressions cover
the reported tuple, font replacement on/off, pool reuse, skin modes and refresh.
Source and actual ZIP gates run on Lua5.1 and LuaJIT. The user accepted this
candidate for own-base integration on 2026-12-18; exhaustive native render, raid
and performance verification is not claimed. Install all three roots together. Enhanced does not
need a new package. See COMPATIBILITY.md.
