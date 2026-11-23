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
- [x] Ten uninterrupted minutes of Reels: 31 advances over 615 seconds, cleanup and Gboard restoration verified.
- [x] Native global search entry, exact readback, query replacement, and Reels result layouts captured.
- [x] Public Phone/backend search replay: Unicode, query replacement, exact readback, category selection, multiple advances, and keyboard restoration.
- [ ] Completed physical search-browser run.
- [ ] Posts search: unavailable in the inspected account's native category list, uncredited.
- [ ] Recognized native no-results state: the unusual test query returned suggestions, uncredited.
- [x] Native expanded detail, author profile, and comments captured with separate attribution.
- [ ] Complete public visit/return physical checks for every inspection family.
- [ ] Verified long-caption coverage beyond one detail viewport.
- [ ] Shared posts, albums, captionless/repeated-creator transitions, paid partnerships, and native advertising disclosures need additional layouts.
- [ ] Reading a collapsed Reel's full accessibility caption does not establish visible-text completeness.

## Engagement and release

- [x] Conservative single-attempt Like/Save/Follow setters and native-link interface.
- [x] Positive Like/Save/Follow and Undo replays, fresh clipboard receipt, profile/detail/comment returns, and explicit frame capture.
- [x] Reproduced and fixed uncertain social outcomes, false feedback advancement, generic/hidden movement anchors, obscured receipts, and suggested-person Follow ownership.
- [x] Physical known-off Like and Save restoration round trips.
- [ ] Physical public Follow restoration round trip after delayed native-state synchronization fix.
- [ ] Exact feedback receipt and evidenced Undo round trip.
- [x] Maintained coverage evaluator that requires evidence and records missing categories.
- [x] Python 3.10 broader regression: 4,326 passed, six skipped before the latest Facebook additions.
- [x] Python 3.14 broader regression: 4,326 passed, six skipped before the latest Facebook additions.
- [x] Repository layout audit.
- [ ] Final lint, format, fixture checks, both Python versions, source distribution, wheel-from-source, and archive verification.
- [ ] Separate standards and specification review with material findings resolved.
- [ ] Complete native screenshot review; screenshots are not replaced by XML tests.
- [ ] Three-hour mixed soak with explicit feature coverage.
- [ ] Reviewable PR description and exact tested revision.

Publication, merge, consumer dependency changes, and Persona Engine adoption are subsequent actions.
