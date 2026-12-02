# Facebook 360-photo quick menu

Base revision: `55547bb7`.
Exact pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate.

## Captured failure

Bounded Home run `home-release-validation-1795685598322793179` failed with `Cannot verify selected post menu.`
Its last successful loop checkpoint was 239.635 seconds, not the exact failure duration.
Four advances, four Copy links/source returns, and one plain-caption return passed.
All 44 source hashes, runner hash, and 192 pin checks matched; cleanup/Gboard passed with no screenshots or social mutations.
No linked collapse or promotion traversal was recorded.

The public Browser/real Phone replay `replay_photo_menu.py` in that directory reproduces the exact error in under one second with one source-menu tap.
Source frame `read-00633-hierarchy.xml` has the selected 360-photo post below the preceding post.
Eight subsequent native XML frames, 637 through 665, show the same quick menu.
Its native controls are Close, Interested, Not interested, Save 360 photo, Report photo, AI content, and More options.
Replacing only the Save/Report pair with the already supported inline-Reel pair makes the reader recognize the same native structure as a post menu.

The ranked explanations are an unrecognized native 360-photo quick-menu variant leading to a regular post menu, a menu without link capability, and a transient menu layout.
The stable eight-frame capture disfavors the transient explanation.
No production recognition change is made until the native continuation is captured.

## Reviewed diagnostic

`photo_menu_probe.py` permits one More options navigation tap only after the exact serialized Facebook window matches three settling reads and a final refreshed Screen/window check.
The target must be one exposed, enabled native Button; every other clickable control and external window is excluded.
Both review axes independently exercised the exact guard and rejected duplicate, overlapping-control, and covering-window variants.
The owned session retains locks, reservations, exact pin, foreground checks, cancellation, a 90-second deadline, and checked cleanup/Gboard restoration.
Four XML samples follow the tap, without screenshots, social mutations, or production coverage credit.

The first diagnostic `photo-menu-probe-1795686073103467464` refused before any tap because the native foreground was Android Launcher.
All 44 source hashes, runner hash, and two version checks matched; cleanup/Gboard passed.
The runner now performs the existing guarded Facebook launch before checking the exact captured menu; both reviews cleared that initialization change.
No source substitution or unsupported-menu tap is permitted.

The second diagnostic `photo-menu-probe-1795686168061400028` refused before any tap on an exact-window mismatch.
All 44 source hashes, runner hash, four version checks, cleanup, and Gboard restoration passed.
Offline comparison then proved all 41 native Facebook nodes and attributes were unchanged; only whitespace after the top-level Facebook window differed when Android reordered its windows.
The corrected comparison uses `with_tail=False`, preserving every native descendant, text value, and attribute while excluding whitespace outside the window.
This is a diagnostic harness correction; no production code has changed.

The corrected diagnostic `photo-menu-probe-1795686280298781898` passed.
One More options tap produced the existing native post-menu layout with Go back, Why am I seeing this post?, Turn on notifications, Copy link, and Manage your Feed, stable across four XML samples.
All 44 source hashes, runner hash, and 20 version checks matched; cleanup/Gboard passed without screenshots or social mutations.
This proves the menu continuation, not a physical Copy link/source return.

## Candidate and regression

The candidate adds only the captured Save 360 photo / Report photo pair to existing quick-menu recognition.
It retains required Close, Interested, Not interested, and More options controls and all existing native exposure, source, readiness, clipboard, geometry, and return checks.
No Save-state support, mutation eligibility, or image-capture capability is added.
Three anonymized native fixtures retain the original source, quick menu, and expanded menu with raw source hashes.
Four regressions failed and 24 refusal checks passed before the reader change.
The public Browser/real Phone replay now passes with native source/menu frames and an explicitly synthetic clipboard receipt and source-return ordering.
The historical failing replay is retained separately.
Both final review axes cleared the production correction, fixture privacy/provenance, and 28 new regressions; the related selection passed 218 checks.
Python 3.10 passed 5,149 tests with six skips in 438.78 seconds; Python 3.14 passed 5,149 tests with six skips in 375.35 seconds.
Both sequential builds verify 71 wheel and 75 sdist files per runtime.
All 253 fixture hashes, lint, formatting, layout, and whitespace checks passed.
Bounded production validation remains pending.

The separate targeted runner `photo_link_validation.py` starts through canonical-account verification and permits at most twelve public seeking advances plus one successor advance after the target Copy link.
It requires a native 360-photo source, successful public Copy link, the captured quick-menu signature during that operation, return to the same occurrence, and a distinct verified Home successor.
Its 480-second post-startup Phone deadline sits inside a 600-second owned session; all pin, foreground, reservation, lock, cancellation, and checked cleanup/Gboard guards remain active, with no screenshots or social mutations.
Review corrected its evidence helper to pair each native hierarchy with the recorded size, rejecting short viewports and missing size evidence.
Both final review axes clear the runner, which has not yet run.
The combined Home caption/promotion gate remains a separate requirement before the three-hour soak.

Targeted native scan `photo-link-validation-1795686996755421037` on `96df185d` completed twelve public Home advances in 249.621 seconds, then stopped because no eligible 360-photo source appeared.
All 44 source hashes, runner hash, and 177 exact-version checks matched; cleanup/Gboard passed without screenshots or social mutations.
This is missing target coverage, not a new production failure, and it grants no 360-photo Copy link credit.
The separate combined Home gate is starting on the same committed production revision.
