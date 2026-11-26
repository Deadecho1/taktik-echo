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

The current correction refuses unsafe Home parent-caption expansion before input and confines safe fallback taps to native geometry.
Expansion permits only a sole direct native more control sharing the intended action; competing links and final collapse guards remain strict.
The preceding correction recognizes the captured 360-photo quick menu so Copy link can reach its regular options level using existing freshness and source-return checks.
It adds no 360-photo Save state or image-capture capability.
The preceding correction preserves movement evidence when a native post caption clips at the status-bar edge.
It recognizes the complete flat feedback prompt but adds only its title to the existing post-body evidence, requiring an independent moving anchor and preserving source identity.
The preceding correction preserves Home navigation through the captured Meta Verified subscription promotion while keeping it separate from posts and engagement.
Recognition requires native noninteractive containers, visible title, captured disclosure, scoped controls, and ordered offer geometry; it adds no touch surface.
The preceding repair prevents a collapse tap beside or below an embedded hashtag from opening Search.
Linked inline captions collapse only through the top 32 pixels of a verified nonblank leading region above competing native controls, with contained, exposed, enabled descendant geometry and strict final source equality.
Blank first lines and clipped caption tops refuse collapse input.
The preceding notification-menu repair waits without input while an Android notification covers a previously identified menu and requires three stable uncovered samples within bounded readiness.
Other observed menu changes refuse immediately; an initially obscured menu without an uncovered reference remains unsupported.

## Candidate and automated validation

Branch: `feature/facebook-platform`, based on maintained `origin/main` at `698696ab`.
The parent-caption preflight candidate follows `96df185d`, 360-photo menus; `55547bb7`, feedback movement; `19327311`, Meta Verified navigation; `8d1dfd09`, top-row inline-caption collapse; and `5cd44cb3`, notification-menu readiness.
Both preflight and runner reviews pass, with 13 new and 124 related checks.
Python 3.10 passed 5,162 tests with six skips in 596.59 seconds; Python 3.14 passed 5,162 tests with six skips in 475.88 seconds.
Both sequential builds verified 71 wheel and 75 sdist files per runtime.
All 255 fixture hashes, lint, formatting, layout, and whitespace checks passed.

The following completed menu gates belong to `96df185d`.
Both menu reviews pass, with 28 regressions and 218 related tests.
Python 3.10 passed 5,149 tests with six skips in 438.78 seconds; Python 3.14 passed 5,149 tests with six skips in 375.35 seconds.
Both sequential builds verify 71 wheel and 75 sdist files per runtime.
All 253 fixture hashes, lint, formatting, layout, and whitespace checks passed.

The following full gate results belong to committed feedback-motion repair `55547bb7`.
Its final reviews, 26 focused checks, and 216 related checks pass.
Python 3.10 passed 5,121 tests with six skips in 446.20 seconds; Python 3.14 passed 5,121 tests with six skips in 370.61 seconds.
Both sequential distribution builds verified 71 wheel and 75 sdist files per runtime.
All 250 fixture hashes, lint, formatting, layout, and whitespace checks passed.

This is an unpublished local draft at milestone 7, release validation.
Unrelated X validation edits and the X plan remain preserved.

Final Standards and Spec reviews cleared the corrected production candidate and its bounded native runner.
Both final review axes cleared the promotion reader and all 29 focused regressions pass.
The related navigation selection passed 169 checks before the final two container guards, which also passed independently.
The public replay retains all fifteen native movements, then cancels at the uncaptured successor boundary without completed-advance credit.
Python 3.10 and Python 3.14 each passed 5,095 compatibility tests with six skips, in 546.30 and 446.94 seconds respectively.
Both sequential source-to-wheel builds verify 71 wheel and 75 source-distribution files byte-for-byte.
All 240 fixture hashes, lint, formatting, layout, and whitespace checks pass.
These final corrected-candidate results supersede the preceding 5,066-test checkpoint.
The preceding caption replay uses captured restoration of the exact native source from a bounded diagnostic; its earlier failure retains the explicitly synthetic continuation separately.
The production bounded caption check failed on `a3f66db1`: a tap inside the leading region still opened hashtag Search.
The 32-pixel minimum-height rule did not guarantee a safe collapse target.
A bounded native diagnostic then restored that exact source with a top32 tap.
Production subsequently verified one linked top32 collapse and source return in the combined Home run, which later failed during advancement.

## Native evidence and limits

Historical runs separately passed ten uninterrupted minutes of Home, dedicated Reels, and Reels search.
Known-off Like, Save, and Follow round trips restored their initial states.
Home Save, opaque links, author-profile visits, visible image crops, Reel frames, comments, and caption expansion have separate physical source-return evidence.
A keyboard interruption check verified partial query entry, no submission, browser invalidation, Gboard restoration, and lock release.

Bounded native run `reels-link-validation-1795640715011913151` passed nine Copy link/source returns and nine Reel advances over 261.084 seconds on `5cd44cb3`.
All 44 source hashes, the saved runner hash, and 276 version checks match; cleanup and Gboard restoration passed without social mutations or screenshots.
Its 37 menu samples were uncovered, so notification clearance retains captured-replay evidence.
The earlier failed notification soak retains its 980.095-second last-progress checkpoint, two unavailable protected captures, and 28 unreviewed PNGs.

Mixed soak `soak-1795641082551240143` failed during Home caption collapse with `Cannot verify original collapsed caption.`
Last saved successful progress was 2,951.182 seconds, not exact failure duration; 42 Reel and 16 Home advances plus 59 native links were verified.
All 44 source hashes, the runner hash, and 2,589 version checks match; cleanup and Gboard restoration passed with no pending mutation.
No protected capture was unavailable; 79 PNGs remain unreviewed.
A separate native plain-line diagnostic passed expansion/collapse/source return but does not count as production-candidate validation.

The earlier intermittent search-focus cause remains unresolved.
A successful unchanged native query-entry/replacement check and captured refusal regressions preserve exact-readback/no-submission behavior without claiming a typing fix.
Every failed run remains separate from later successful checks.
Posts search is absent for the enrolled account and remains unsupported and uncredited.
Native no-results behavior, feedback Undo, shared-post attribution, full gallery traversal, advertising disclosures, repeated-creator transitions, direct links, and multi-viewport long-caption reading need additional physical evidence.
Native Reel Photo observation, advancement, and source-bound image capture remain explicit requirements for the next mixed soak.
Protected-content screenshots remain unavailable under the observed Android SECURE policy.
Saved screenshots remain unreviewed under the instruction to continue without loading images into the conversation.
Bounded production run `inline-collapse-validation-1795646270735163652` failed after two verified advances and three links/source returns.
All 44 source hashes, the runner hash, and 128 version checks matched; cleanup/Gboard passed without social mutations or screenshots.
The next bounded run on `8d1dfd09` verified a plain-caption collapse and one link, then refused Home advancement across an unrecognized Meta Verified promotion.
Cleanup/Gboard and all source/version checks passed.
Both reviews cleared the navigation correction and 29 focused regressions pass; the captured replay ends explicitly at an uncaptured successor boundary.
The exact promotion was unavailable to a direct probe and a bounded twelve-advance scan, so no production traversal credit is claimed.
Combined run `home-release-validation-1795683727971500397` on `19327311` verified seven advances, eight links/source returns, and one linked top32 collapse before failing at a clipped-caption feedback boundary.
Its last successful checkpoint was 370.894 seconds; all source/runner hashes and 322 pin checks matched, and cleanup/Gboard passed with no screenshots or social mutations.
The new public replay retains nine captured movements and explicitly stops at its uncaptured successor boundary.
The reviewed exact-source continuation diagnostic found that Facebook had replaced the source and refused before scrolling; cleanup/Gboard passed.
The next bounded run, `home-release-validation-1795685598322793179`, verified four advances, four links/source returns, and one plain-caption return before refusing an unrecognized 360-photo quick menu.
Its last successful checkpoint was 239.635 seconds; all 44 source hashes, runner hash, and 192 pin checks matched, and cleanup/Gboard passed.
A reviewed native diagnostic then opened the regular Copy link menu in one More options tap and captured four stable XML samples, with all hashes, 20 pin checks, cleanup/Gboard passing.
The public replay combines those native menus with an explicitly synthetic clipboard receipt and source-return ordering.
The reviewed targeted 360-photo scan completed twelve public advances without finding an eligible source; all hashes, 177 pin checks, and cleanup/Gboard passed.
The following combined Home run verified two advances and three links/source returns, then stopped on a known unsafe inline-caption collapse target.
Its last successful checkpoint was 95.816 seconds; all source/runner hashes and 115 pin checks matched, with clean cleanup/Gboard.
Captured collapsed geometry already exposed the unsafe parent fallback; the current public replay now verifies unsupported refusal before any tap.
No caption-success credit is claimed for that refused layout.
The complete bounded production gate, promotion traversal, and three-hour mixed soak remain incomplete.
Duration alone cannot satisfy the coverage evaluator, and these gaps prevent a release-readiness claim.

See [validation](2026-11-23-facebook.md), [operations](../facebook-operations.md), [the checklist](../facebook-checklist.md), and [the current repair handoff](../handoffs/2026-11-26-facebook-parent-caption-preflight.md).
Publication, merge, consumer dependency updates, and Persona Engine adoption remain subsequent actions.
