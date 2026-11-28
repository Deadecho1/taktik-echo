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
An externally covered Reel retains only its evidenced identity for bounded no-input observation waits, while covered controls remain unavailable.
Verified creator profile labels are bound to a matching native avatar and geometry; verification remains separate from unknown audience and stable identity.
Verified creators with clipped author geometry remain unsupported.
Home caption expansion preflights competing controls, including before explicit More.
Inline inspection accepts one adjacent forward hour-label refresh while retaining author, audience, caption, geometry, and native return checks; backward refresh and other header changes refuse.
Linked inline captions collapse through a verified nonblank leading strip outside native link columns and overlays, then verify return to the original occurrence.
A stable expanded source with no safe collapse column remains Unsupported and receives no caption or original-source-return credit.
A unique, header-compatible empty native detail also remains Unsupported.
Public recovery rechecks account/context and starts a new occurrence.

## Candidate validation

Branch: `feature/facebook-platform`, based on maintained `origin/main` at `698696ab`.
Current production revision: `99a88b4f77e681168b3bed261cde2979d5f7e27a`.
Both final review axes cleared the verified-creator correction and the revised 36-advance bounded runner.

- Python 3.10: 5,342 compatibility tests passed, six skipped, 528.09 seconds.
- Python 3.14: 5,342 compatibility tests passed, six skipped, 441.17 seconds.
- Both sequential builds passed; archive verification checked 73 wheel and 77 source-distribution files per runtime.
- All 289 fixture hashes, fixture privacy/provenance, lint, formatting, layout, and whitespace checks passed.
- Native failures were reproduced through public Browser and real Phone/backend with simulated transport before correction.
  Replays verify bounded forward hour refresh and no-input waiting under a full external cover; physical clearance and return require separate evidence.

Bounded native run `runtime-validation-1795805547352856467` passed on `be8a5dfb` in 270.749 seconds before checked cleanup.
It verified two Home caption expansions/returns, six Home advances, six Reel advances, and one Copy link/source return.
All 45 source hashes, runner hash, 238 pin checks, cleanup, and both Gboard checks passed without screenshots or social mutations.
The run establishes ordinary inspection/navigation coverage; it does not establish a physical clock refresh or full-cover clearance.
Three verified-creator rechecks on `99a88b4f` completed twelve, 36, and 36 advances without an eligible target and remain uncredited.
All 46 source hashes, saved runner hashes, 186, 493, and 496 pin checks respectively, cleanup, and Gboard restoration passed without screenshots or social mutations.

Historical bounded runs passed ten uninterrupted minutes of Home, dedicated Reels, and Reels search.
Known-off Like, Save, and Follow round trips restored their initial states.
Home Save, opaque links, author-profile visits, visible image crops, Reel frames, comments, translated-caption date expansion, and linked-caption collapse have separate physical evidence.
The keyboard interruption check verified partial query entry, no submission, browsing invalidation, Gboard restoration, and lock release.

## Remaining release evidence

Milestone 7 remains incomplete, and no passing three-hour mixed result is claimed.
The latest mixed soak, output `soak-1795817441090258677`, failed entering search with `Text focus changed; nothing submitted.` on documentation checkpoint `aeb042b9` and production `99a88b4f`.
It verified 42 Reel and 28 Home advances, 69 opaque links, six caption inspections, and a source-bound Home image crop 286 pixels high.
Last progress was 3700.243 seconds, not exact failure duration.
All 46 recorded-commit hashes, runner hash, 3,062 pin checks, checked cleanup, Gboard restoration, and engagement restoration passed with no pending mutation.
One SECURE capture was unavailable; 93 saved PNGs remain unreviewed.
The full-width-link target was absent; another caption layout correctly reported Unsupported and recovered explicitly.
A bounded instrumented native probe reproduced the search focus loss, and a fresh public Browser/real Phone replay preserves the refusal without submission.
Two diagnostic checks passed with simulated typos disabled but never entered their refocus path, so they grant no repair credit.
The subsequent ordinary-typing probe passed entry, query replacement, category selection, and both advances in 92.934 seconds, with 58 pin checks, all hashes, cleanup, and Gboard restoration.
No repair for this intermittent native focus change is claimed; the user-directed soak loop continues.
The verified-creator correction still lacks exact native target coverage, and no three-hour completion is claimed.
The user authorized running the soak and handling the full-width-caption-link layout if encountered.
The soak retains every explicit coverage requirement, including native Reel Photo advancement and source-bound image capture.
Duration alone cannot satisfy the evaluator.
Prior interrupted or failed runs retain their separate results and cannot be combined into three-hour credit.

Posts search is absent for the enrolled account and remains unsupported and uncredited.
Native no-results behavior, feedback Undo, shared-post attribution, full gallery traversal, advertising disclosures, repeated-creator transitions, direct links, and multi-viewport long-caption reading need additional physical evidence.
Native Reel Photo advancement/capture, the exact Save reel / Report post Copy-link layout, and the unavailable full-width-caption-link recovery also retain coverage gaps.
The intermittent search-focus and Home-return transients remain unresolved despite later passing checks on unchanged paths.
Exact readback, no-submission refusal, foreground, version, source, cancellation, and deadline guards remain enforced.
Protected-content screenshots remain unavailable where Android's SECURE policy is evidenced.
Saved images remain unreviewed under the instruction to continue without loading screenshots into the conversation.
These limits prevent a release-readiness claim.

This is an unpublished local draft.
Publication and merge remain separate actions.
See [validation](2026-11-23-facebook.md), [operations](../facebook-operations.md), [the checklist](../facebook-checklist.md), and [the runtime repair handoff](../handoffs/2026-11-27-facebook-runtime-fixes.md), and [the latest focus recurrence](../handoffs/2026-11-28-facebook-search-focus-recurrence.md).
