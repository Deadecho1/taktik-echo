# Full-width caption link has no safe native collapse target

Base revision: `5df5bbfef9be8adfd74f9da5d7faf47f70d1ffc7`; preceding production repair: `e6c1da11`.
Facebook pin: `587.0.0.39.55` / `707414324`.
Device: Pixel 4a, `0A031JEC221805`.
Milestone 7 remains incomplete; publication and merge remain separate.
Preserve the unrelated X edit and do not load screenshots into the conversation.
No phone session is active and no social mutation remains pending.

## Native failure

Mixed soak `soak-1795789161729678299` stopped after 42 Reel advances, the Reels-to-Home transition, Home image capture, and two Home advances.
Error: `No safe native expanded-caption collapse target.`
The last successful progress checkpoint was 2064.325 seconds, not exact failure duration.
All 45 source hashes, runner SHA256 `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`, 1,925 pin checks, checked cleanup, and Gboard restoration passed.
Save, Follow, and Like returned to their original off states; no mutation remains pending.
Two native SECURE captures were unavailable; sixty PNGs remain unreviewed.
No three-hour completion or native Reel Photo coverage is claimed.

## Reproduction and diagnosis

Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak-1795789161729678299/replay_collapse.py`.
Before correction it reproduced the exact error twice in under one second after one expansion tap and one verified reading scroll, without attempting collapse.
The replay uses public Browser and real Phone/backend with simulated transport; only account/startup chrome is synthetic.
Native source frame 5399, post-expansion frame 5403, and post-scroll frame 5407 are the minimal sequence.
The source has an explicit More control but no link child; expansion reveals a 133-character full-width link.
The final readable caption spans `(33, 1781, 1047, 2133)` and the native link spans `(33, 1891, 1047, 1999)`.
The link occupies every horizontal column in the permitted leading caption band.
Removing overlays leaves no target; synthetically narrowing only the link to x=343 exposes a safe column.
This confirms a native capability limit rather than a faulty geometry refusal.
The previously captured link-hit behavior forbids relaxing the full-width exclusion or inventing a successful collapse.

## Candidate and acceptance

The candidate changes only the unavailable-target error classification to `Status.UNSUPPORTED` after unchanged expanded-source verification.
It preserves every target guard and makes no collapse input, retry, automatic recovery, or success claim.
Browsing remains invalid and no report is retained; explicit account-verified recovery begins a new occurrence.
Changed expanded sources and a computed collapse region outside its target remain failures.
Stable layouts with unknown descendant geometry can also lack a safe region and remain unsupported.
The existing mixed runner already records unsupported inspection as unavailable and calls public recovery; its coverage requirements and source-return assertions are unchanged.
Three anonymized fixtures preserve native structure, geometry, and non-text attributes with fixture/raw hashes; caption/link lengths and substring relationships are preserved.
Three public regression seeds failed on the old FAILED status before correction.
The tests also verify no collapse tap, bounded traversal, no caption coverage, explicit recovery, new occurrence identity, and stale-observation refusal.
Three changed-source variants must remain FAILED.
Native refusal and recovery validation is required before another mixed soak; a recovered occurrence is not an original-source return.

## Completed automated and review gates

Python 3.10 passed 5,279 tests with six skips in 659.52 seconds; Python 3.14 passed 5,279 tests with six skips in 552.77 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
All 282 fixture hashes, lint, formatting, layout, and whitespace checks passed.
Both production review axes cleared; Spec independently passed 53 related tests, eight adversarial lifecycle/status cases, and four stable unavailable layouts; Standards passed 53 related tests and six additional refusal cases.
Both runner reviews cleared SHA256 `7374d6b57b29b3037424640ecd3253f4d802e2942bc35a03f57128c2bf8b6411` after correcting pre-tap native link absence and final-frame pairing.
Spec passed the native baseline, 31 adversarial evidence cases, 16 operation cases, and 13 lifecycle cases; Standards passed the baseline, 15 adversarial evidence cases, 15 operation cases, and ten lifecycle cases.
The bounded runner requires a newly revealed full-width link, unchanged-source unsupported refusal, no collapse tap or caption credit, explicit account-verified recovery to a new occurrence, link/source return, a successor, checked cleanup, and both final Gboard checks.
It permits twelve seeking Home advances and one recovered successor within 480-second operations and a 600-second owned session, without screenshots, social mutations, or runtime overrides.
Bounded native acceptance remains pending.

## First bounded acceptance attempt

The candidate is committed as `f8a69cdd44f75b2dedfb27607a599ac8aa80203d`.
Run `unavailable-collapse-validation-1795794744007267465` failed before the target with `Cannot verify native post text.`
Two Home advances and one supported caption inspection passed; last progress was 45.346 seconds, not exact duration.
All 45 source hashes, runner hash, 66 pin checks, checked cleanup, and Gboard passed; no screenshots or social mutations occurred.
`replay_expansion.py` in the run directory reproduces the separate refusal twice through public Browser and real Phone/backend using native frames 177 and 181.
The native header changes from `7h•Shared with: Public` to `8h•Shared with: Public` across the More tap.
Restoring only the original timestamp in a synthetic probe makes expanded-source recognition succeed.
This is the existing strict source-continuity refusal, not evidence that the unavailable-collapse status correction failed.
No identity guard is relaxed and no correction for timestamp changes is claimed.
A separate bounded attempt is allowed after this completed cleanup; the first run remains failed with no target coverage.

Second bounded run `unavailable-collapse-validation-1795794925871641552` exhausted twelve verified Home advances without the target.
It completed one supported caption inspection but receives no unavailable-collapse/recovery coverage.
The final advancement checkpoint was 301.546 seconds.
All 45 source hashes, runner hash, 228 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
This is missing target coverage, with no new production failure.
A third bounded scan uses the unchanged reviewed runner and `f8a69cdd` production.

Third bounded run `unavailable-collapse-validation-1795795288473911541` exhausted twelve verified Home advances without the target in 237.657 seconds of recorded progress.
Two supported caption inspections passed; no unavailable-collapse/recovery coverage is credited.
All 45 source hashes, runner hash, 221 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
The second and third scans each exposed fourteen observable native Home sources and shared only one source key.
They therefore reached substantially different content; a fourth bounded scan retains the same reviewed requirements and unchanged production.

Fourth bounded run `unavailable-collapse-validation-1795795608576237335` exhausted twelve verified Home advances without the target at a 278.986-second final advancement checkpoint.
One supported caption inspection passed; no unavailable-collapse/recovery coverage is credited.
All 45 source hashes, runner hash, 221 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
The three complete scans total 36 verified Home advances and four supported caption inspections without the required full-width-link target.
The first attempt remains a separate timestamp-change refusal after two advances and one supported caption inspection.
No phone, test, build, or review remains active.
Native acceptance for `f8a69cdd` is incomplete; the three-hour mixed soak has not restarted after this correction.
The remaining gate requires an actual newly revealed full-width link, unsupported refusal without collapse input or caption credit, explicit account-verified recovery, new-occurrence link/source return, a successor, checked cleanup, and Gboard restoration.
Publication and merge have not occurred, and the unrelated X edit remains unchanged.
