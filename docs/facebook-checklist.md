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
- [ ] Physical interruption during scoped keyboard entry and independently recorded keyboard restoration.

## Browsing and inspection

- [x] Pure readers and public Home/search/Reels browser interface.
- [x] Native Home startup and stationary observation.
- [x] Captured collapsed-Home and real-backend Reel gesture regressions.
- [ ] Ten uninterrupted minutes of Home with verified successors.
- [ ] Ten uninterrupted minutes of Reels with verified successors.
- [x] Native global search entry, exact readback, query replacement, and Reels result layouts captured.
- [ ] Captured public typing replay and completed physical search-browser runs.
- [ ] Posts search: unavailable in the inspected account's native category list, uncredited.
- [ ] Recognized native no-results state: the unusual test query returned suggestions, uncredited.
- [x] Native expanded detail, author profile, and comments captured with separate attribution.
- [ ] Complete public visit/return physical checks for every inspection family.
- [ ] Verified long-caption coverage beyond one detail viewport.
- [ ] Shared posts, albums, captionless/repeated-creator transitions, paid partnerships, and native advertising disclosures need additional layouts.
- [ ] Reading a collapsed Reel's full accessibility caption does not establish visible-text completeness.

## Engagement and release

- [x] Conservative single-attempt Like/Save/Follow setters and native-link interface.
- [ ] Captured positive engagement, fresh clipboard receipt, and source-return replays.
- [ ] Physical known-state Like/Save/Follow restoration round trips.
- [ ] Exact feedback receipt and evidenced Undo round trip.
- [x] Maintained coverage evaluator that requires evidence and records missing categories.
- [x] Python 3.10 baseline: 4,221 passed, six skipped before later Facebook test additions.
- [x] Python 3.14 baseline: 4,214 passed, six skipped, plus the corrected catalog test passing separately.
- [x] Repository layout audit.
- [ ] Final lint, format, fixture checks, both Python versions, source distribution, wheel-from-source, and archive verification.
- [ ] Separate standards and specification review with material findings resolved.
- [ ] Complete native screenshot review; screenshots are not replaced by XML tests.
- [ ] Three-hour mixed soak with explicit feature coverage.
- [ ] Reviewable PR description and exact tested revision.

Publication, merge, consumer dependency changes, and Persona Engine adoption are subsequent actions.
