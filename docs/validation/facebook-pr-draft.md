# Add pinned native Facebook browsing and verified inspection

Facebook has no native browsing extension in the maintained baseline.
This change adds Home, explicit Posts/Reels search, and dedicated Reels through one owned Phone, pinned to `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Native own-profile verification, permanent refusal after build drift or unreadable metadata, and source-occurrence checks protect navigation and actions.
Unknown attribution, text completeness, reaction state, and mutation outcomes remain unknown.

The extension includes Like, Save, Follow/Unfollow, exact recommendation feedback with Undo verification, native Copy link receipts, and bounded text/profile/comment/media inspection.
Captions use native accessibility and visible geometry; full accessibility text alone does not establish complete visible reading.
Short captions repositioned into view receive no multi-viewport long-caption credit.
Single native Photo cards in Reels report image media separately from video, while ambiguous galleries and mixed ownership remain unsupported.
Independent native text/geometry evidence proves movement, with source ownership, control exclusion, foreground checks, eight no-progress attempts, and a 32-gesture limit.
Shared Phone capture rejects generated fallback images and bounds read-only native retries.

Menu actions wait for three stable uncovered samples and retain strict final geometry and state checks.
Initial child-label readiness handles clipping using separately validated native wrapper geometry while preserving the label's clipped visibility.
Unexplained text, state, ownership, or geometry changes refuse before input.
Persistent clipping exhausts the existing eight-read budget without a menu action.
Notifications can clear over an already identified menu without discarding its last uncovered reference.

Home caption expansion preflights native competing controls and safe expansion geometry.
Known blocked clickable captions refuse before explicit More controls as well as parent fallback.
Collapse and source return are verified afterward.
Linked inline captions collapse only through the top 32 pixels of a verified nonblank leading region, outside competing controls and their horizontal columns.
Full-width links or insufficient uncovered columns leave no safe collapse target and receive no reading credit.
Native 360-photo quick menus can reach their regular Copy link options without adding 360-photo Save-state or capture support.
Home navigation retains verified movement through captured subscription promotions and clipped feedback boundaries without treating those modules as authored posts.

Native detail captions without readable body evidence remain unavailable.
The detail-caption reader classifies only a unique, header-compatible, non-shared empty detail as Unsupported, invalidates browsing, and grants no reading or source-return credit.
Conflicting text or identity evidence retains a hard failure.
A subsequent public recovery rechecks the account/context and starts a new occurrence.

## Candidate and automated validation

Branch: `feature/facebook-platform`, based on maintained `origin/main` at `698696ab`.
The menu-label readiness repair is committed as `c000fa7a`, following parent-caption repair `f11a9aa6`.
The committed menu-label correction cleared both review axes and automated gates.
The explicit More preflight repair is committed as `07260fd3` and cleared both final reviews.
Both final reviews cleared production and the bounded runner.
The related selection passed 101 checks; independent Spec and Standards reviews passed 105 and 97 checks.
Python 3.10 passed 5,210 tests with six skips in 600.77 seconds; Python 3.14 passed 5,210 tests with six skips in 487.20 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
All 262 fixture hashes, lint, formatting, layout, and whitespace checks pass.
The empty-detail classification is committed as `b842d386`.
A bounded run verified 22 advances, six links/source returns, and one linked caption return before its deadline.
A second caption return and native promotion traversal remain missing, so the complete bounded gate and three-hour mixed soak remain incomplete.
All 45 source hashes, runner hash, 546 pin checks, and cleanup/Gboard passed without screenshots or social mutations.
A later run verified one link and the empty-detail Unsupported classification, then account recovery stopped on an uncertain Back acknowledgement.
A reviewed read-only probe found a different Home source after launch, leaving that Back outcome unknown.
All hashes, pin checks, and cleanup/Gboard passed for both runs.
The next run exercised successful empty-detail recovery and reached three advances/four links before refusing a newly captured Save reel / Report post quick menu.
The [menu follow-up](../handoffs/2026-11-27-facebook-reel-report-post-menu.md) preserves the public reproduction; the bounded gate remains incomplete.
The [recovery handoff](../handoffs/2026-11-27-facebook-recovery-back.md) records the evidence limits; recovery behavior remains unchanged.
The quick-menu repair adds the captured Report post alternative while preserving all Copy link, source-return, mutation-state, and lifecycle checks.
Both final reviews cleared this repair and the bounded runners; all 266 fixture hashes and static checks pass.
Python 3.10 passed 5,238 tests with six skips in 535.22 seconds; Python 3.14 passed 5,238 tests with six skips in 443.85 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
A targeted scan verified nine links/source returns and eight advances but did not encounter the repaired menu variant.
The next Home run found a [caption-return failure](../handoffs/2026-11-27-facebook-caption-link-columns.md) after five advances and six links.
All hashes and cleanup/Gboard checks passed; diagnosis is active and no new soak has started.
All 137 related checks and both full compatibility suites pass: 5,198 tests with six skips on each runtime.
All 260 fixture hashes, lint, formatting, layout, and whitespace checks pass.
Both sequential builds verify 72 wheel and 76 source-distribution files per runtime.
The following 5,197-test results belong to the preceding menu-label repair.
All 35 new focused checks and 103 combined menu checks pass.
The captured public Browser/real Phone replay passes with explicitly synthetic expanded-menu, clipboard-receipt, and source-return continuation.
It is not physical repaired-action evidence.
The three extracted-window fixtures are explicitly labeled synthetic variants with captured-source hashes and their SystemUI-window omission documented.

Python 3.10 passed 5,197 compatibility tests with six skips in 735.06 seconds.
Python 3.14 passed 5,197 compatibility tests with six skips in 614.81 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files against checkout contents.
All 258 fixture hashes, lint, formatting, repository layout, and whitespace checks pass.
The bounded run exercised 13 advances, 13 links/source returns, and two linked caption returns before its deadline, but no promotion opportunity appeared.
The combined native gate and three-hour mixed soak remain incomplete.

## Native evidence and remaining gates

Historical bounded runs passed ten uninterrupted minutes of Home, dedicated Reels, and Reels search.
Known-off Like, Save, and Follow round trips restored their initial states.
Home Save, opaque links, author-profile visits, visible image crops, Reel frames, comments, and caption expansion have separate physical source-return evidence.
A keyboard interruption check verified partial query entry, no submission, browser invalidation, Gboard restoration, and lock release.

The earlier bounded Home run on `c000fa7a` verified 13 advances, 13 Copy links/source returns, and two linked top32 caption returns before the 720-second operations deadline.
Its last successful checkpoint was 711.508 seconds, not exact failure duration.
No promotion title appeared in the captured XML, so promotion traversal receives no credit.
All 45 source hashes and runner hash matched; 541 pin checks succeeded and one was cancelled at the deadline.
Cleanup/Gboard passed without screenshots, social mutations, or pending restoration.
All 107 menu samples were clear, so the clipping transition retains replay-only evidence.
The failed result remains distinct from a complete bounded pass.

The latest mixed soak failed during Home caption collapse after 42 Reel and 16 Home advances and 59 verified links.
Its last successful checkpoint was 2,951.182 seconds; cleanup/Gboard passed without a pending mutation.
That failed result remains separate from subsequent repairs and bounded checks.
No three-hour mixed result is claimed.

The complete bounded production gate, native promotion traversal, and three-hour mixed soak remain incomplete.
Native Reel Photo advancement and source-bound image capture are explicit soak requirements.
Posts search is absent for the enrolled account and remains unsupported and uncredited.
Native no-results behavior, feedback Undo, shared-post attribution, full gallery traversal, advertising disclosures, repeated-creator transitions, direct links, and multi-viewport long-caption reading need additional physical evidence.
The intermittent search-focus cause remains unresolved; unchanged native query-entry/replacement passed, and exact-readback/no-submission refusal remains covered without a production typing change.
Protected-content screenshots remain unavailable where Android's SECURE policy is evidenced.
Saved images remain unreviewed under the instruction to continue without loading screenshots into the conversation.
Duration alone cannot satisfy the evaluator, and these gaps prevent a release-readiness claim.

This is an unpublished local draft at milestone 7.
The unrelated X validation edit and X plan remain preserved.
Publication and merge remain separate actions.
The following bounded attempt on unchanged menu-label production stopped after six advances, six links/source returns, and one linked caption return when explicit More bypassed a known unsafe parent-caption preflight.
Its 45 source hashes, runner hash, 250 pin checks, and cleanup/Gboard passed.
The new public replay verifies preflight refusal without input; it earns no caption-success credit.
See [validation](2026-11-23-facebook.md), [operations](../facebook-operations.md), [the checklist](../facebook-checklist.md), and [the current repair handoff](../handoffs/2026-11-26-facebook-detail-caption-readiness.md).

The later caption-column candidate addresses a native leading-strip tap that opened hashtag Search above its declared link bounds.
Both production reviews cleared, 68 related regressions and the independent 92-test Spec selection pass, and all 274 fixture hashes match.
Both distribution builds and archive checks pass.
Python 3.10 and 3.14 each pass 5,244 compatibility tests with six skips (531.93 and 441.37 seconds respectively).
A diagnostic captured native return after a narrowed-column tap but was interrupted before finalization; it remains uncredited, with separate successful owned cleanup/Gboard recovery.
The production runner cleared both review axes after a final coverage-accounting correction.
Bounded native validation, repaired Report post menu coverage, promotion traversal, and the three-hour mixed soak remain open.
