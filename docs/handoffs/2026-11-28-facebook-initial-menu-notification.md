# Facebook initial expanded-menu notification

Baseline: `aec40d0e155374469e539d5c5465c0dc52f4c5ea`; production baseline: `c4cb66c8e772ebd86d2657f9b3405448f9bfbc2c`.
The user authorized the continuing repair, bounded validation, and three-hour soak loop.
Preserve the unrelated X edit; publication and merge remain separate.
Never open screenshots or run concurrent phone operations.

## Failed soak and reproduction

`soak-follow-exclusion-1795889049650965273` stopped during Home Copy link with `An uncovered post menu is required before waiting.`
Host PID `812519` exited; its inherited execution session ID was unavailable on continuation.
The final result, successful cleanup, and restored Gboard were read and audited.
No phone operation remains active.
The last saved progress checkpoint was 3660.339 seconds, not exact failure duration.
The run verified 42 Reel advances, 28 Home advances, 67 opaque links, five caption checks, video, comments, profile, and Save/Follow/Like restoration.
No mutation is pending.
All 49 recorded-commit source hashes, runner hash, 3,045 version checks, checked cleanup, and both Gboard checks passed.
All current source hashes also matched before candidate edits.
No screenshot was unavailable; all 89 PNGs remain unopened.
Search had not begun; no three-hour completion or image credit is claimed.

`replay_menu_notification_original.py` reproduces the exact failure through the public Browser and real Phone/backend with simulated startup/transport.
Full and minimized variants reproduced twice in under a second.
Native source-selection frames are 8758, 8762, 8766, 8770, and 8774; the last pre-menu source is 8808.
Frames 8812/8816/8820/8824 establish the quick menu before the More options tap.
Frame 8828 is the first expanded menu, with notification bounds `(44, 0, 1036, 484)` and the complete native sheet at `(0, 1546, 1080, 2274)`.
The notification intersects neither the sheet nor any native menu control/text.
Exactly two menu-navigation taps occurred; Copy link and social actions did not occur after the failure boundary.
Removing only the external notification makes both public replays pass with an explicitly synthetic clipboard/return continuation.
The rejection comes from the blanket initial-overlay guard, not changed or hidden menu evidence.

## Candidate and validation

The reader records the complete native sheet bounds only for the captured Close/content/shell hierarchy with intact ownership, visibility, geometry, and ancestry.
An initially disjoint notification may seed the existing bounded menu wait from that complete native evidence.
The notification must clear, three unchanged clear samples must pass, and the final target refresh must pass before any menu action.
The eight-read limit, cancellation/deadline checks, foreground/version guards, source return, and stale-receipt refusals remain unchanged.
Initial overlapping or unproven menu geometry still refuses.
Menu-surface changes during this initial wait refuse even if surviving action labels remain unchanged.
The new fixture preserves native structure and non-text attributes; only notification creator/body are anonymized.
Clearance, clipboard, and return sequences in tests are synthetic and receive no physical acceptance credit.

The initial six new failures reproduced before correction; the first related selection passed 153 tests.
All 26 expanded refusal/lifecycle regressions and all 171 related checks passed.
Both independent review axes cleared production and the unchanged ordinary runner without material findings.
All 323 fixture hashes and native provenance, lint, formatting, repository layout, and whitespace checks passed.
Both sequential builds completed and were polled: 77 wheel and 81 source-distribution files verified per runtime.
Full compatibility sessions `84875` (Python 3.10) and `79446` (Python 3.14) completed and were polled: 5,582 passed and six skipped each, in 582.84 and 497.88 seconds respectively.
Build session `62544` completed and was polled.
Logs: `tests/smoke/facebook/release-gates-initial-menu-notification/`.
Final source hashes: menu surface `ce4454cf8ec192c0cf027af1704389ab7483c80ab44041e986060c0f2fcde675`; engagement `03a803548fb6200a250016446713fa46a6640abe4482f5fe3fd7ce56513e6784`.
All required local gates passed; no phone operation is active, and the scoped commit and bounded native validation are next.
Current raw `replay_menu_notification.py --verify` requires eight unchanged covered-frame reads, bounded refusal, no Copy link/social action, and invalid browsing.
Both full and minimal verification variants pass without inventing a native clearing frame.
After final offline gates, use the unchanged reviewed `menu_tail_validation.py` for four ordinary Home link/source returns and successors.
Exact notification-clearance acceptance remains uncredited unless the actual target is captured.

## Passed ordinary native acceptance

Correction committed as `8ff70361e09c6872d5c44affd41958717b4eb82b`.
Session `98428` completed and was polled: four public Home link/source returns and four successors passed in 202.863 seconds.
Output: `menu-tail-validation-1795893967027719802`.
All 50 recorded-commit/current source hashes, runner hash, 158 version checks, checked cleanup, and both Gboard checks passed.
No screenshot or social mutation occurred.
The native notification audit found no disjoint initial-notification candidate, so exact clearance acceptance remains uncredited.
Ordinary acceptance passed; the reviewed fresh 10,800-second `soak_follow_exclusion.py` is next with all coverage requirements intact.
