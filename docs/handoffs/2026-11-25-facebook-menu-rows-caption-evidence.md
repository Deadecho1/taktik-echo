# Menu row readiness and caption coverage evidence

Base: documentation checkpoint `50fba174`, with production source matching single-photo repair `3814a571`.
The exact Facebook pin remains `587.0.0.39.55` / `707414324`.
The bounded native checks are complete.
Mixed run `soak-1795621817862922808` is active on documentation checkpoint `a89a0f06`, with production source matching `ec0857f1`.
No completed-duration, final-cleanup, or complete-coverage credit is claimed for the active run.

## Failed mixed run

Mixed run `soak-1795611151547931192` completed 39 Reels advances and ten Home advances before refusing a changed post menu during Copy link.
Its last saved successful progress was 2,533.702 seconds; this is not the exact failure duration.
All 43 recorded source hashes match `3814a571`, all 2,162 version checks passed, cleanup succeeded, and Gboard was restored.
No social mutation remains pending.
One screenshot was unavailable under an evidenced native protected-content policy, and 66 saved PNGs remain unreviewed.
No images were opened.
No dedicated-Reels Photo appeared, and no three-hour result is claimed.

The run recorded apparent `long_caption` success for a short caption that was moved into view from the bottom of Home.
That credit is invalid and does not close the long-caption release gap.
The raw failed result remains unchanged; this audit preserves the distinction between recorded credit and accepted release evidence.

## Menu reproduction and scoped correction

The run's `replay_menu_groups.py` reproduces the refusal through public startup, Home advance, and Copy link over real Phone/backend with simulated transport.
Raw frames `read-06151-hierarchy.xml` and `read-06155-hierarchy.xml` show the close handle and feedback rows moving upward by one pixel while lower rows remain fixed.
Labels, selected states, text visibility, control sizes, horizontal geometry, and row order remain unchanged.
The prior readiness predicate allowed only one common translation for the entire menu.

Read-only native probe `post-menu-readiness-1795613893869322768` returned eight identical samples at the final captured geometry.
Cleanup and Gboard restoration passed without a menu action, social mutation, or screenshot.
This establishes settled geometry on the unchanged base, not a repaired native Copy link completion.

The candidate additionally permits vertical movement of ordered, disjoint menu rows when every text span belongs to exactly one control and moves with that control.
Unowned text prevents this additional reflow path.
Horizontal movement, resizing, overlaps, reordering, detached text, changed labels or selected states, visibility changes, overlays, and stale clipboard evidence still refuse.
Three stable samples within eight reads and a strict final refresh remain required before input.
The captured replay now completes with an explicitly synthetic expanded-menu/clipboard continuation and returns to its original source.
Two native menu fixtures retain raw-source integrity hashes.

## Caption reproduction and scoped correction

The run's `replay_caption_coverage.py` reproduces the false credit through public startup, advance, caption expansion, and source return.
The raw caption frames are `read-05687-hierarchy.xml`, `read-05691-hierarchy.xml`, `read-05695-hierarchy.xml`, and `read-05703-hierarchy.xml`.
Synthetic startup chrome is removed before the captured traversal; the caption geometry itself is unchanged.
The native report correctly contains 73 characters, complete text, one scroll, and restored source identity.
The evaluator incorrectly treated that scroll as proof of long text.
An existing captured inline-caption regression also failed after adding the missing coverage assertion.

Caption reports now separate scroll count from the minimum number of observed viewports needed to read all native text spans.
A complete inline caption fits one observed viewport even when scrolling was needed to position it.
Detail reading aligns fully visible native spans using verified movement offsets.
Long-caption credit additionally requires consistent span/viewport geometry and a reconstructed text extent larger than the native viewport.
Unknown, incomplete, inconsistent, or merely repositioned text receives no long-caption credit.
Public synthetic detail tests reproduce a shorter caption sampled across two views and a genuinely larger text extent; only the latter receives credit.
These synthetic cases are not physical long-caption evidence.

## Validation state

All 88 focused menu, inspection, caption-reading, and evaluator checks pass.
All 207 fixture hashes, lint, format, repository layout, and whitespace checks pass.
Both final independent reviews cleared the candidate and independently passed all 88 focused checks and the public reproductions.
Python 3.10 and Python 3.14 each pass 5,001 compatibility tests with six skips, in 672.05 and 567.28 seconds respectively.
Both builds verify 71 wheel files and 75 source-distribution files byte-for-byte.
Bounded native validation is next through `menu_caption_validation.py`, which requires verified public Copy link and caption expansion/source return and refuses a failed keyboard restoration.
The three-hour mixed soak must be restarted after those gates; earlier failed results remain separate.

The repair is committed locally as `ec0857f1`.
Bounded native run `menu-caption-validation-1795621247548709104` verified one Copy link and one Home advance, then lost the device transport with `device '0A031JEC221805' not found`.
Its last saved successful progress was 65.539 seconds; no caption expansion or complete bounded run is credited.
All 44 source hashes match the repair.
Cleanup was uncertain and the disconnected final keyboard read could not verify restoration; those failed outcomes remain unchanged.
The Pixel was present again in a subsequent device enumeration.
Separate owned recovery `cleanup-recovery-1795621424674456985` passed eight fresh device checks, verified the original Gboard state, and completed checked Home cleanup without launching Facebook, social mutations, or screenshots.
The unchanged bounded validation is being retried after that recovery.

Retry `menu-caption-validation-1795621471089912563` passed five Copy link/source returns, five Home advances, and two caption expansions over 262.978 seconds.
Both captions required one positioning scroll but fit one reading viewport, and neither received long-caption credit.
All 44 source hashes match `ec0857f1`, all 214 version checks passed, cleanup succeeded, and Gboard was restored.
No social mutation or screenshot occurred.
The XML audit records four uniform menu translations that settled successfully; independent row movement did not recur and retains captured replay evidence only.
All automated gates and the bounded native recheck pass; a new three-hour mixed soak is next.
