# Facebook post-menu geometry before Copy link

Base: `91469314`, with production source matching the validated Reel readiness repair `d34a8703`.
The pinned build remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Mixed run `soak-1795602942472439830` stopped after 46 Reel advances and four Home advances with `The selected post menu changed before the action`.
Last saved successful progress was 2,126.071 seconds; this is not the exact failure duration.
Cleanup and Gboard restoration succeeded with no pending mutation.
All recorded source hashes match the recorded revision `0cf4eae8`; the later candidate changes the current source hashes.
The Home audit records 32 verified movements and five anchor transfers.
All 66 saved PNGs remain unreviewed; no protected screenshot failure occurred in this run.
The failed run remains historical evidence and does not satisfy three hours.

## Reproduction and cause

The run's `replay_menu_readiness.py` reproduces the native failure through public Browser and real Phone/backend with simulated transport.
A captured Home traversal selects the source before opening its menu.
The failure occurs between menu frames `read-05509-hierarchy.xml` and `read-05513-hierarchy.xml`, before More options or Copy link is tapped.
All seven native controls keep their labels, selected states, sizes, and relative spacing while moving upward by five pixels.
Every interpreted text span has the same native translation and visibility.
The shift is present in the raw XML, ruling out a reader-generated displacement.

Read-only native probe `post-menu-readiness-1795605298111945761` reopened the existing menu and recorded eight identical settled samples at the second captured frame's geometry.
It completed cleanup and Gboard restoration without a menu action or social mutation.
Those samples establish native settled geometry, not a complete repaired Copy link round trip.

## Scoped correction and review findings

Both the initial post menu and the expanded Copy link menu require three stable samples within at most eight reads.
Only a common vertical translation is permitted while settling.
Control labels and selected states, span text and visibility, relative control/text geometry, viewport, size, and overlays must remain unchanged.
Clipboard evidence prevents readiness.
Actions use the final settled bounds and still require an immediate strict refresh before input.
A late translation or semantic change refuses the action.
No social mutation or Copy link tap is retried.

The first regression run failed three tests and passed six before the repair.
Additional late text/overlay regressions exposed missing checks in the old final refresh and were fixed through the shared menu verifier.
Independent Standards review then reproduced a disclosure visibility change being accepted after stabilization.
Four public regressions failed for hidden or independently moving disclosure text, both during settlement and after three stable samples.
The correction includes visibility and text geometry in the shared translation predicate; all 21 readiness tests now pass.
Both final independent rechecks cleared the candidate with no remaining material findings.
The Standards recheck passed 31 focused tests; the Specification recheck passed all 21 readiness tests.
The earlier Specification review also exercised public action and uncertain-transport paths.
Both final distribution builds verify 69 wheel files and 73 source-distribution files byte-for-byte.
All 201 fixture hashes match, and lint, format, repository layout, and whitespace checks pass.
Python 3.10 and Python 3.14 each pass 4,915 compatibility tests with six skips, in 669.23 and 569.96 seconds respectively.
These final runs and builds include the disclosure visibility and text-geometry correction; earlier results are not substituted for them.

Five anonymized native fixtures preserve their integrity and raw-source hashes.
The raw replay now completes the captured menu transition using explicitly synthetic expanded-menu/clipboard evidence and returns to the original source.
A synthetic persistent alternation between the two captured geometries refuses after eight reads with only the original source-menu tap.
These composite replays are separate from physical validation.
The architectural lesson is to separate menu recognition from stable action geometry while preserving strict semantic continuity.

## Bounded physical validation

Native run `menu-readiness-validation-1795606268069961825` passed four Copy link/source-return checks and four Home advances over 270.877 seconds.
One Save-state read returned its original source; three other source menus correctly reported unavailable Save state.
No social mutation occurred.
All recorded source hashes match the candidate, all 214 version checks succeeded, cleanup passed, and Gboard was restored.
The independent XML audit records seven verified movements and two anchor transfers.
The menu audit records 49 menu frames, 35 stable adjacent pairs, and two uniform upward translations of 39 and one pixels during successful link/source-return checks.
These establish native settling on other sources; they do not reproduce the original five-pixel transition.
No screenshot was captured or viewed.
The original source did not recur, so the exact five-pixel transition retains captured replay evidence only.

The validated repair is committed locally as `39a701a5`; all bounded native source hashes match it.
Mixed run `soak-1795606967500216081` has started on that revision using the existing owned harness.
Final duration, cleanup, keyboard restoration, source hashes, and explicit coverage remain to be evaluated.

Mixed run `soak-1795606967500216081` subsequently failed during caption expansion after one Reel advance; its last saved successful progress was 369.070 seconds.
The native caption tap activated a nested hashtag and opened Search; a public Browser/real Phone replay reproduces the exact context-loss error.
Cleanup and Gboard restoration passed, all source hashes match `39a701a5`, and no social mutation remains pending.
The menu repair remains validated; a separate caption-target correction is now required before another mixed soak.
