# Add pinned native Facebook browsing and verified inspection

Facebook has no native browsing extension in the maintained baseline.
This change adds Home, explicit Posts/Reels search, and dedicated Reels through one owned Phone, pinned to `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Native own-profile verification, permanent refusal after build drift or unreadable metadata, and source-occurrence checks protect navigation and actions.
Unknown attribution, text completeness, reaction state, and mutation outcomes remain unknown.

The extension includes Like, Save, Follow/Unfollow, exact recommendation feedback with Undo verification, native Copy link receipts, and bounded text/profile/comment/media inspection.
Captions use native accessibility and visible geometry; complete accessibility text alone does not establish complete visible reading.
A short caption repositioned into view receives no multi-viewport long-caption credit.
Single native Photo cards in Reels report image media separately from video, while ambiguous galleries and mixed ownership remain unsupported.
Independent native text/geometry evidence proves movement, with strict source ownership, control exclusion, foreground checks, eight no-progress attempts, and a 32-gesture limit.
Shared Phone capture rejects generated fallback images and bounds read-only native retries.

The latest repair handles an Android notification appearing over an already identified post menu.
Readiness waits without input, retaining the last uncovered menu and requiring three stable uncovered samples within each eight-read pass.
Only clipping and span visibility explained by the actual overlay geometry may differ while covered; other observed control/text changes refuse immediately.
An initially obscured menu without an uncovered reference remains unsupported.
The final action still requires matching geometry, source continuity, fresh clipboard evidence, the exact app build, foreground, cancellation, and deadline checks.

## Candidate and automated validation

Branch: `feature/facebook-platform`, based on maintained `origin/main` at `698696ab`.
Latest committed production revision: `5cd44cb3`, notification-menu readiness.
The correction has cleared final Standards and Spec reviews; earlier checkpoint `643f3ae3` added search-focus refusal regressions without changing typing.
This is an unpublished local draft at milestone 7, release validation.
Unrelated X validation edits and the X plan remain preserved.

Final Standards review passes 149 focused checks and the captured public Browser/real Phone continuation replay.
Final Spec review passes 68 overlay/readiness checks plus that replay.
All 213 anonymized fixture hashes, lint, format, repository layout, and whitespace checks pass.
Python 3.10 and Python 3.14 each pass 5,038 compatibility tests with six skips, in 591.36 and 490.15 seconds respectively.
Both sequential source-to-wheel builds verify 71 wheel and 75 source-distribution files byte-for-byte.
All 213 fixture hashes, lint, formatting, layout, and whitespace checks pass.
These results follow the review correction and supersede the earlier 5,024-test candidate results.
Both review axes cleared the local bounded Reels runner, requiring six verified Copy link/source returns and six advances over at least four minutes, with a 600-second Phone deadline.
Bounded native run `reels-link-validation-1795640715011913151` passed nine Copy link/source returns and nine Reel advances over 261.084 seconds on `5cd44cb3`.
All 44 source hashes, the saved runner hash, and 276 version checks match; cleanup and Gboard restoration passed without social mutations or screenshots.
All 37 menu samples were uncovered, so physical notification clearance remains unobserved and the specific repair retains captured-replay evidence.

## Native evidence and limits

Historical runs separately passed ten uninterrupted minutes of Home, dedicated Reels, and Reels search.
Known-off Like, Save, and Follow round trips restored their initial states.
Home Save, opaque links, author-profile visits, visible image crops, Reel frames, comments, and caption expansion have separate physical source-return evidence.
A keyboard interruption check verified partial query entry, no submission, browser invalidation, Gboard restoration, and lock release.
The latest successful Home menu/caption check verified five links/source returns, five advances, and two caption expansions over 262.978 seconds, with all source hashes, 214 version checks, cleanup, and Gboard restoration verified.
Both repositioned captions correctly received no long-caption credit.

The latest mixed run, `soak-1795631992377463132`, failed after twenty Reel advances when a notification obscured the source menu.
Last saved successful progress was 980.095 seconds, not exact failure duration.
All 44 source hashes and 1,030 version checks matched; cleanup and Gboard restoration passed without a pending mutation.
Two protected captures were unavailable and 28 PNGs remain unreviewed.
A separate read-only owned probe captured eight clear menus identical to the original menu, with successful cleanup and Gboard restoration.
The continuation replay combines that captured clearance with a synthetic clipboard receipt and source return; it is not physical repaired-action evidence.
Bounded native validation has passed; the three-hour mixed soak is next.

The earlier intermittent search-focus cause remains unresolved.
A successful unchanged native query-entry/replacement check and captured refusal regressions preserve exact-readback/no-submission behavior without claiming a typing fix.
Every failed run remains separate from later successful checks.

Posts search is absent for the enrolled account and remains unsupported and uncredited.
Native no-results behavior, feedback Undo, shared-post attribution, full gallery traversal, advertising disclosures, repeated-creator transitions, direct links, and multi-viewport long-caption reading need additional physical evidence.
Native Reel Photo observation, advancement, and source-bound image capture remain explicit requirements for the next mixed soak.
Protected-content screenshots remain unavailable under the observed Android SECURE policy.
Saved screenshots remain unreviewed under the instruction to continue without loading images into the conversation.
Duration alone cannot satisfy the coverage evaluator, and these gaps prevent a release-readiness claim.

See [validation](2026-11-23-facebook.md), [operations](../facebook-operations.md), [the checklist](../facebook-checklist.md), and [the current repair handoff](../handoffs/2026-11-25-facebook-menu-notification.md).
Publication, merge, consumer dependency updates, and Persona Engine adoption remain subsequent actions.
