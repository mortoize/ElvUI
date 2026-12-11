# ElvUI 2026.12.11-RC1

RC maintenance release for original WoW 3.3.5a/build12340/Interface30300/Lua5.1.

Adds optional AceSerializer iteratorDeserializeVersion1/owner capability so caller-owned coroutines can bound decoding work. The original parser and escape grammar are reused; default protected Deserialize and Embed behavior remain intact. AceSerializer minor4, original wire revision1. GuildDKP uses the optional capability and keeps its synchronous fallback for older providers.

Original upstream addon version metadata, APIs, saved-data names and licenses are preserved. X-Mortoize-Release identifies the fork package. Previous fork fixes remain intact. The user reports testing the installed candidate without errors; quantitative performance/full raid/combat coverage is separate. No upstream PR is created.

Install both ElvUI and ElvUI_OptionsUI with WoW closed; preserve WTF/SavedVariables.
