# ElvUI 2026.12.16-Mortoize-RC3

Fixes RC2 startup failures: legacy plugins can resolve `ElvUI.oUF` during addon load, and binding migration no longer mistakes the later-created actionbar labels for missing binding commands. Both oUF exports share the native framework/tag registry. Migration retains binding freshness, write/save validation and rollback. Source and actual-ZIP regressions exercise the pre-ActionBars startup phase and compare all 60 named migration targets with the actual Bindings.xml declarations.

Recognized legacy profile providers can now register a pure input adapter before native initialization. Normalization runs on a detached profile; the core archives the original saved input and keeps rejecting unrecognized alias collisions. Stage schema1 and existing companion APIs remain compatible. Source and actual-installer regressions include the adapter/archival and failure paths.

ElvUI7 compatibility cohort. Preserves native upstream versions and Mortoize fixes. See COMPATIBILITY.md for the pinned sources, required companion packages, upgrade and rollback instructions. Source and extracted-installer validation are required. Native acceptance is pending. This feature candidate is not an accepted stable release.
