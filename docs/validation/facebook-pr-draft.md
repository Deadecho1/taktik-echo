# Add pinned native Facebook browsing and verified inspection

Facebook has no native browsing extension in the maintained baseline.
This change adds Home, explicit Posts/Reels search, and dedicated Reels through one owned Phone, pinned to `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Native own-profile verification, permanent refusal after build drift or unreadable metadata, and source-occurrence checks protect navigation and actions.
Unknown attribution, completeness, reaction state, and mutation outcomes remain unknown.

The extension includes Like, Save, Follow/Unfollow, exact recommendation feedback with Undo verification, native Copy link receipts, and bounded text/profile/comment/media inspection.
Captions use native accessibility and visible geometry; accessibility text alone does not establish complete visible reading.
Single native Photo cards in Reels report image media separately from video, while ambiguous galleries and mixed ownership remain unavailable.
Native text and geometry must independently prove movement; successful input injection alone receives no advancement credit.

Menu actions require three stable uncovered samples within an eight-read budget and preserve strict final geometry and state checks.
Notifications may clear over an already identified menu without discarding its last uncovered reference; observed contradictions still refuse before input.
Home caption expansion preflights competing controls, including before explicit More.
Linked inline captions collapse through a verified nonblank leading strip outside native link columns and overlays, then verify return to the original occurrence.
Full-width links or insufficient uncovered columns leave no safe collapse target.
A unique, header-compatible empty native detail remains Unsupported, invalidates browsing, and receives no reading or source-return credit.
Public recovery rechecks account/context and starts a new occurrence.

## Candidate validation

Branch: `feature/facebook-platform`, based on maintained `origin/main` at `698696ab`.
Current production revision: `8c918a47`.
Both final review axes cleared the caption-column repair and bounded runner.

- Python 3.10: 5,244 compatibility tests passed, six skipped, 531.93 seconds.
- Python 3.14: 5,244 compatibility tests passed, six skipped, 441.37 seconds.
- Both sequential builds passed; archive verification checked 72 wheel and 76 source-distribution files per runtime.
- All 274 fixture hashes, fixture privacy/provenance, lint, formatting, layout, and whitespace checks passed.
- The original caption failure is reproduced through public Browser and real Phone/backend with simulated transport.
  Corrected geometry and captured-return replays pass; replay evidence remains separate from physical validation.

Bounded native run `caption-column-validation-1795772015387692705` passed on `8c918a47`, with operations completed in 80.408 seconds before checked cleanup.
It verified a narrowed linked-caption collapse and original-source return, one Copy link/source return, and a target successor (two advances total).
All 45 source hashes, runner hash, 77 version checks, cleanup, and Gboard restoration passed without screenshots or social mutations.
A preceding scan found no eligible caption within twelve advances and remains uncredited.
An earlier diagnostic recorded native return frames but was interrupted during finalization; separate cleanup recovery passed, and the diagnostic is not a passing production run.

Historical bounded runs passed ten uninterrupted minutes of Home, dedicated Reels, and Reels search.
Known-off Like, Save, and Follow round trips restored their initial states.
Home Save, opaque links, author-profile visits, visible image crops, Reel frames, comments, and caption expansion have separate physical evidence.
The keyboard interruption check verified partial query entry, no submission, browsing invalidation, Gboard restoration, and lock release.

## Remaining release evidence

Milestone 7 remains incomplete, and no passing three-hour mixed result is claimed.
The broader Home check reached its deadline after 23 advances, six links, two caption returns, and one linked collapse (697.566-second last advancement checkpoint).
Cleanup/Gboard passed; native promotion traversal and the exact Save reel / Report post Copy-link path remain uncredited.
Those coverage gaps remain separate from the completed caption-repair regression and bounded phone prerequisites for restarting the authorized soak.
The soak retains all explicit requirements, including native Reel Photo advancement and source-bound image capture.
Duration alone cannot satisfy the evaluator.

Posts search is absent for the enrolled account and remains unsupported and uncredited.
Native no-results behavior, feedback Undo, shared-post attribution, full gallery traversal, advertising disclosures, repeated-creator transitions, direct links, and multi-viewport long-caption reading need additional physical evidence.
The intermittent search-focus cause remains unresolved; unchanged native query-entry/replacement passed, and exact-readback/no-submission refusal remains covered without a production typing change.
Protected-content screenshots remain unavailable where Android's SECURE policy is evidenced.
Saved images remain unreviewed under the instruction to continue without loading screenshots into the conversation.
These limits prevent a release-readiness claim.

The latest mixed soak on `f8497178` stopped after three Reel advances because translated short-caption expansion could not be verified.
Its last successful checkpoint was 484.428 seconds; all source hashes, 488 pin checks, cleanup, and Gboard restoration passed without a pending mutation.
The captured frame revealed a date beside an unchanged Meta AI translation control that the caption metadata reader did not recognize.
The scoped parser candidate preserves strict source/geometry checks and unknown text completeness; both production reviews and the original public replay pass.
Full compatibility passed 5,273 tests with six skips per runtime; both distributions and final runner reviews passed.
The repair is committed as `e6c1da11`; the first bounded native run exhausted twelve advances without an eligible target.
The second bounded run passed in 118.550 seconds with the repaired native expansion, Copy link/source return, and target successor.
All 45 source hashes, runner hash, 178 pin checks, cleanup, and Gboard passed without screenshots or social mutations.
The repaired-action gate is complete; the three-hour mixed soak remains pending.
The previous Home-return transient remains unresolved despite a later passing bounded check on unchanged production.

The restarted mixed soak on `5df5bbfe` stopped after 42 Reel advances and two Home advances because an expanded full-width link left no safe collapse column.
All hashes, 1,925 pin checks, cleanup, and Gboard passed; no mutation remains pending.
Two native SECURE captures were unavailable; sixty images remain unreviewed.
The new candidate classifies the unchanged source's unavailable collapse as unsupported, preserving invalidation and requiring explicit account-verified recovery with no caption credit.
Both compatibility runtimes passed 5,279 tests with six skips; builds, fixture integrity, repository checks, and both production/runner review axes passed.
The correction is committed as `f8a69cdd`; native acceptance remains incomplete after a separate timestamp-change refusal and three complete scans totaling 36 Home advances without the target.
All four bounded runs passed source/runner integrity, pin checks, cleanup, and Gboard restoration without screenshots or social mutations.
No run is active; the mixed soak has not restarted after this correction.

At the user's direction, two further three-hour attempts ran on `4bd226d7` without waiting for the separate full-width-link target.
They stopped at 400.377-second and 2410.176-second last progress checkpoints, first on a full-screen System UI notification transition and then on a `13h` to `14h` header change during caption expansion.
Both passed integrity, exact-pin checks, cleanup, Gboard, and engagement restoration; neither encountered the full-width-link layout.
The longer attempt verified forty Reel and seven Home advances plus Home image capture, but neither completed three hours.
The native failures have public Browser/real Phone replays; no production correction is claimed.
No run is active, and milestone 7 remains incomplete.

This is an unpublished local draft.
Publication and merge remain separate actions.
See [validation](2026-11-23-facebook.md), [operations](../facebook-operations.md), [the checklist](../facebook-checklist.md), and [the caption repair handoff](../handoffs/2026-11-27-facebook-caption-link-columns.md).
