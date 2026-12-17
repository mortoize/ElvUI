# ElvUI 2026.12.17-Mortoize-RC3

Keeps product navigation visible when opening deep configuration links under the new hidden main tree. Adds optionsNavigation=1 without changing Mortoize API1 or profile/storage schemas. Supports existing string routes and array routes, native trees/tabs/selects, optional plugin pages and invalid-route rejection.

Includes an opt-in bounded, geometry-only tooltip capture (/mtip start, /mtip export) to diagnose the native unit/item display regression. No tooltip geometry fix or native UI acceptance is claimed by this candidate.

Retains the ElvUI7 migration and RC4 native-loader/startup fixes. Install all three core folders from this package. Companion version labels need not match; see COMPATIBILITY.md. Feature-branch candidate; user acceptance and base-branch release remain pending.

Fixes the anonymous UIPanelScrollFrameTemplate in the diagnostic export window. The named ScrollFrame and all scrollbar children satisfy the original 3.3.5 range callback. A new source/actual-installer regression reproduces the anonymous-frame failure, runs the actual FrameXML callback at zero/nonzero ranges and reuses the export window.
