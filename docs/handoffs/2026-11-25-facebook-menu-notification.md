# Facebook menu readiness during a native notification

Base: `643f3ae3`, with production source matching `ec0857f1`.
The exact Facebook pin remains `587.0.0.39.55` / `707414324`.
The user authorized continued repair and validation.

## Failed soak and reproduction

Mixed run `soak-1795631992377463132` stopped after twenty Reel advances with `The selected post menu changed before the action.`
Last saved successful progress was 980.095 seconds, not the exact failure duration.
All 44 source hashes match and all 1,030 version checks succeeded.
Cleanup and Gboard restoration passed with no pending mutation.
Two protected-content captures were unavailable and 28 PNGs remain unreviewed; no images were opened.
The run does not establish three-hour completion or Home/search coverage.

The run's `replay_menu_visibility.py` reproduces the exact failure through public Browser and real Phone/backend in 0.5 seconds.
The only tap is the source's More options control; no Copy link or notification action occurs.
Raw source is `read-02823-hierarchy.xml`, followed by menu samples `read-02831-hierarchy.xml` and `read-02835-hierarchy.xml`.
The second menu sample contains an Android notification that covers Interested and clips the visible Close target.
Removing only the external window in an isolated diagnostic produces identical native menu controls, spans, and viewport.
Stripped-overlay XML is never used for action decisions.

Read-only owned probe `post-menu-readiness-1795633165697466982` captured eight clear native menu samples identical to the original unobscured menu.
Cleanup and Gboard restoration passed without a menu action, social mutation, or screenshot.
The probe proves cleared menu geometry, not a completed public Copy link or source return.

## Repair constraints

Wait without input while a notification obscures an already identified menu.
Retain the last unobscured menu as the comparison reference.
After clearance, require three stable uncovered samples and unchanged menu labels, selected states, text/disclosures, viewport, and supported geometry.
Each readiness pass remains bounded to eight reads.
A notification in the final refresh may start a bounded clearance pass, but final action geometry must still match the previously selected menu.
Unknown screens, foreground loss, version drift, clipboard receipts, cancellation, deadline, persistent occlusion, and changed menu content must refuse before input.
No notification is dismissed or tapped, and no covered control is used.

Four anonymized native fixtures preserve source hashes; their combined clearance replay spans the failed run and separate read-only probe.
Synthetic clipboard completion remains separate from physical action evidence.
Run both review axes, focused regressions, Python 3.10/3.14 compatibility suites, fixture/lint/format/layout checks, and source-to-wheel verification.
Then verify bounded native Copy link/source return before another three-hour mixed soak.
Publication and merge remain subsequent actions.

The first candidate passed 135 focused checks, 5,024 compatibility tests with six skips per Python runtime, and both verified distributions.
Standards review then reproduced a visible control-state change that could be waited away while an unrelated notification obscured another part of the menu.
Those initial validation results predate the correction and are not final-candidate gates.
Fourteen public regressions cover observed state, label, text, removal, geometry, added-control, and hidden-text contradictions at both readiness stages; ten failed before the correction.
The corrected comparison permits only control clipping and span-visibility changes explained by the actual external overlay geometry.
All other observed controls and text must remain identical to the last uncovered menu, even while waiting.
All 35 overlay regressions and the captured continuation replay pass.
Final independent Spec review cleared with 68 overlay/readiness checks and the replay; final Standards review cleared with 149 combined focused checks and the replay.
The four fixtures retain matching content/source hashes and anonymize account, creator, caption, notification, and network text without geometry changes.
The operations guide now documents notification clearance.
Both review axes cleared the local `reels_link_validation.py` runner, requiring six verified links/source returns and six advances over at least 240 seconds, with a 480-second loop limit and 600-second Phone deadline.
It preserves locks, reservations, exact pin, cancellation, checked cleanup, and Gboard verification without social mutations or screenshots.
Python 3.10 and Python 3.14 each pass 5,038 compatibility tests with six skips, in 591.36 and 490.15 seconds respectively.
Both sequential source-to-wheel builds verify 71 wheel and 75 source-distribution files byte-for-byte.
All 213 fixture hashes, lint, formatting, layout, and whitespace checks pass.
Bounded native run `reels-link-validation-1795640715011913151` passed nine Copy link/source returns and nine Reel advances over 261.084 seconds on `5cd44cb3`.
All 44 source hashes, the saved runner hash, and 276 version checks match; cleanup and Gboard restoration passed without social mutations or screenshots.
All 37 menu samples were uncovered, so physical notification clearance remains unobserved and the specific repair retains captured-replay evidence.
The reviewed three-hour mixed soak is next.
