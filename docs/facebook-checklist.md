# Facebook implementation checklist

This checklist records evidence, not a release approval.
The original X plan is unchanged.
The approved Facebook scope remains the target; unchecked items remain required work or explicit capability gaps.

## Foundation

- [x] Branch from refreshed maintained `origin/main`, preserving the unrelated X validation edit.
- [x] Exact Facebook package, observed LoginActivity, versionName, and versionCode.
- [x] Read-only Phone app metadata through the existing backend.
- [x] Lower-level production guard, prelaunch refusal, permanent session refusal after detected drift, and interruption-safe Phone cleanup.
- [x] Native own-profile canonical reference enrolled locally and reproduced through public startup.
- [x] Account/device locks, controller reservation check, capture deadline, cancellation, raw evidence storage, and checked cleanup.
- [x] Anonymized replay fixtures with integrity manifests.
- [x] Physical interruption after one native typing chunk: partial query, no submission, invalidation, cleanup, Gboard restoration, and lock release verified.

## Browsing and inspection

- [x] Pure readers and public Home/search/Reels browser interface.
- [x] Native Home startup and stationary observation.
- [x] Captured collapsed-Home and real-backend Reel gesture regressions.
- [x] Ten uninterrupted minutes of Home: 18 advances over 613 seconds, cleanup and Gboard restoration verified.
- [x] Final Home recheck at `b0883d81`: 18 advances over 617 seconds, cleanup, Gboard restoration, and all four screenshot reviews complete.
- [x] Ten uninterrupted minutes of Reels: 31 advances over 615 seconds, cleanup and Gboard restoration verified.
- [x] Native global search entry, exact readback, query replacement, and Reels result layouts captured.
- [x] Public Phone/backend search replay: Unicode, query replacement, exact readback, category selection, multiple advances, and keyboard restoration.
- [x] Ten uninterrupted minutes of Reels search: 36 advances over 619 seconds, cleanup and Gboard restoration verified, all eight screenshots reviewed.
- [ ] Posts search: unavailable in the inspected account's native category list, uncredited.
- [ ] Recognized native no-results state: the unusual test query returned suggestions, uncredited.
- [x] Native expanded detail, author profile, and comments captured with separate attribution.
- [x] Physical Home image capture, opaque link, profile return, and Save restoration with source continuity and separate screenshot review.
- [ ] Complete public visit/return physical checks for every inspection family.
- [ ] Verified long-caption coverage beyond one detail viewport.
- [ ] Shared posts, albums, captionless/repeated-creator transitions, paid partnerships, and native advertising disclosures need additional layouts.
- [ ] Reading a collapsed Reel's full accessibility caption does not establish visible-text completeness.

## Engagement and release

- [x] Conservative single-attempt Like/Save/Follow setters and native-link interface.
- [x] Positive Like/Save/Follow and Undo replays, fresh clipboard receipt, profile/detail/comment returns, and explicit frame capture.
- [x] Reproduced and fixed uncertain social outcomes, false feedback advancement, generic/hidden movement anchors, obscured receipts, and suggested-person Follow ownership.
- [x] Physical known-off Like and Save restoration round trips, including Home Save/Unsave with native menu evidence.
- [x] Physical public Follow restoration round trip after bounded profile-refresh fix, with the initial unfollowed state restored.
- [x] Physical opaque native link, profile visit/return, and explicit Reel frame capture.
- [x] Physical Reel comment inspection and caption expansion, with source return, explicit incomplete/unknown reading reports, cleanup, and screenshot review.
- [ ] Exact feedback receipt and evidenced Undo round trip.
- [x] Maintained coverage evaluator that requires evidence and records missing categories.
- [x] Python 3.10 broader regression at `abed066e`: 4,364 passed, six skipped.
- [x] Python 3.14 broader regression at `abed066e`: 4,364 passed, six skipped.
- [x] Repository layout audit.
- [x] Lint, format, fixture checks, 205 targeted tests on both Python versions, source distribution, wheel-from-source, and archive verification at `b0883d81`.
- [x] Separate standards and specification review with material findings resolved.
- [ ] Complete native screenshot review; screenshots are not replaced by XML tests.
- [ ] Three-hour mixed soak with explicit feature coverage.
- [ ] Reviewable PR description and exact tested revision.

Publication, merge, consumer dependency changes, and Persona Engine adoption are subsequent actions.
