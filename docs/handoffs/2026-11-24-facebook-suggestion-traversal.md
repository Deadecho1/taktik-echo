# Facebook Home recommendation traversal

Candidate base: `28e8cf49`.
App pin: `com.facebook.katana` `587.0.0.39.55` / `707414324` on the approved Pixel 4a.
The startup repair is complete; this is a separate Home traversal defect in phase 7.

Native run `home-guard-validation-1795551823100967310` passed app restart and canonical account verification, then failed its first advance with `Cannot verify a successor within the Facebook advance limit`.
Its local `replay_pages.py` reproduces through the public Browser and real Phone/backend with simulated transport in twelve drags.
The reproduction was rerun before this repair.
Cleanup and Gboard restoration passed, without social mutations.

Diagnostic `suggested-pages-1795552484552111005` captured the Suggested Pages header moving until the previous post left the hierarchy and the reader lost Home context.
Diagnostic `suggested-pages-1795552771480941432` continued through Suggested Pages and People you may know to an observable successor.
Both retained cleanup and keyboard restoration.
The latter diagnostic receives no production advancement credit.
Its thirty anonymized fixtures retain native geometry and hierarchy, including repeated reads at the original boundary.
The replay injects those ordered frames after simulated gestures; its startup chrome/account sequence is synthetic, and it does not establish native success for the repaired gesture selection.

The reader previously lacked navigation evidence for these recommendation headers.
The candidate recognizes scoped titles, options, Hide controls, and nested card grids as navigation modules without attributing them as posts.
Two independently moving physical anchors remain necessary; neither the movement predicate nor the eight pending-attempt and 32-gesture limits change.
Anonymous card controls remain gesture exclusions after the Pages header clips.
Only scoped, native, large People-card portraits can supply additional gesture surfaces; their profile-name and action controls remain excluded.
Nested-card controls retain separate screen-level touch exclusions even when identifying titles or action labels disappear.
These exclusions never supply startup or movement evidence.

The first focused regression run had 21 failures and one pass.
The initial expanded suite passed 51 tests, covering public traversal, every diagnostic header transition, ambiguous/foreign/hidden/misplaced headers, stationary refusal, portrait eligibility, and actual touch paths avoiding recommendation controls.
Independent review found two missed boundaries: a title-only overlay left generic controls supplying movement proof, and missing card labels dropped anonymous control exclusions.
Six added regressions reproduced these findings before correction.
The final candidate requires visible identifying titles and keeps touch exclusions independent of semantic recognition.
All 57 suggestion regressions pass; the combined Home/startup/module recheck passes 136 tests.
The earlier candidate passed 4,727 compatibility tests with six skips on each Python version and both builds.
Final independent Standards and Specification rechecks are clear, with 72 and 121 focused tests respectively and independent occlusion/gesture probes.
Python 3.10 and 3.14 each pass 4,733 compatibility tests with six skips, in 443.23 and 375.69 seconds respectively.
Both final source-to-wheel builds verify 68 wheel files and 72 source-distribution files byte-for-byte.
Lint, format, fixture integrity, repository layout, and whitespace checks pass.
Run `/tmp/facebook-py310/bin/python -m pytest tests/unit/social_media/facebook/test_suggestion_trays.py -q` for the maintained feedback loop.

The repair is committed locally as `270adf0a`.
Native run `home-guard-validation-1795590263731273288` crossed both recommendation sections and completed eight advances before a separate context-loss failure.
Its last successful advance was at 286.834 seconds; that is not the failure duration.
All production source hashes match, the audit records 88 verified movements and four anchor transfers, and cleanup/Gboard restoration passed.
Two screenshots remain unreviewed, and no social mutation occurred.
The [wrapped interest-prompt repair](2026-11-25-facebook-wrapped-interest-prompt.md) tracks the new one-drag reproduction, where native prompt text contaminates an authored caption.
This run does not satisfy the ten-minute Home gate.
Audit source hashes, movement, account verification, cleanup, and Gboard before resuming the authorized three-hour mixed soak.
Preserve any new failure separately and repair its reproduced cause without loosening verification.
The older native photo-boundary stall, unreviewed screenshots, and incomplete feature coverage remain separate limits.
Publication and merge remain subsequent actions.
