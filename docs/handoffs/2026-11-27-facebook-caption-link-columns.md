# Linked caption collapse opens hashtag Search from its leading strip

Production revision: `5c575e38`.
Pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; no new mixed soak has started.

## Failure and public reproduction

Combined Home run `home-release-validation-1795768545959564270` failed with `Cannot verify original collapsed caption.`
Its last successful checkpoint was 227.728 seconds, with five advances and six Copy links/source returns.
No caption return, linked collapse, or promotion traversal passed.
All 45 source hashes, runner hash, and 221 pin checks matched; cleanup/Gboard passed without screenshots, social mutations, or pending restoration.

`replay_caption_return.py` in that run reproduces the error through public Browser and real Phone/backend with simulated transport.
A captured advance selects the actual source, followed by explicit More, one verified reading gesture, and the attempted collapse.
Native frames 757 through 785 show the resulting hashtag Search.
Startup chrome is synthetic; source, expansion, readable caption, and Search frames are captured.

The actual collapse point was `(290, 1769)` in the top-32 region `(33, 1752, 1047, 1784)`.
The first hashtag's native bounds were `(33, 1799, 343, 1858)`.
The point was 30 pixels above those bounds and inside the hashtag's horizontal span.
The final expanded-source comparison passed, but the tap opened that hashtag's Search.
The point and region are recorded in the capture's geometry event.

## Diagnosis and evidence limits

The ranked hypotheses were selection of an incorrect collapse region, native link hit areas extending beyond their declared bounds, and a layout change after the final read.
The recorded region rules out selection of a lower caption strip.
The two captured readable samples agree on the expanded post; movement after the final read remains unobserved rather than disproved.

Both reviewers cleared `caption_column_probe.py` for an exact-source diagnostic.
It required the exact hashtag Search before one Back, four stable expanded-window samples, and one leading-line tap outside all native link-column projections.
Probe `caption-column-probe-1795769311848298323` found Home instead and refused before Back or a caption tap.
All 45 source hashes, runner hash, four pin checks, and cleanup/Gboard passed without screenshots or social mutations.
The column hypothesis therefore remains unconfirmed on the original source.

A temporary offline whole-row vertical-clearance calculation rejected the new failure but also rejected earlier successful native evidence.
It was not applied to production.
Historical probe `caption-plain-line-probe-1795644675919146174` successfully tapped `(682, 1295)`, only eight pixels above the first hashtag but outside its horizontal span `(33, 343)`.
The earlier top-row probe succeeded at `(903, 1811)`, outside both captured link columns.
Those cases motivate testing a narrower horizontal region; they do not prove general caption safety.

## Next bounded diagnostic

`caption_column_seek_probe.py` cleared both independent review axes.
Spec passed twelve extracted override scenarios; Standards passed the native baseline, nineteen refusal/error cases, and five bounded-loop scenarios.
It uses public account-verified Home browsing to seek a linked caption with a nearby link row and allowed production expansion geometry.
It permits at most twelve seeking advances under a 480-second operation deadline inside a 600-second owned session.
The diagnostic override only narrows the existing production top-32 collapse region outside all native link-column projections.
It requires four identical guarded native windows/screens and the unchanged readable expanded source before one tap.
The public caption evaluator must verify return to the original occurrence.
All failures propagate without retry; ownership, reservations, version/foreground, cancellation, checked cleanup, and Gboard guards remain.
There are no social mutations or screenshots, and diagnostic success receives no production repaired-action credit.
No production correction has been made for this failure.

Two bounded alternate-source scans found no eligible near-link caption and made no diagnostic tap.
`caption-column-seek-probe-1795769827921911894` completed twelve advances in 309.797 seconds; all 45 source hashes, runner hash, 220 pin checks, and cleanup/Gboard passed.
`caption-column-seek-probe-1795770218885987987` completed twelve advances in 231.208 seconds; its 45 source hashes, runner hash, 191 pin checks, and cleanup/Gboard passed.
Each scan exposed thirteen observable content keys, with only two shared, so they covered substantially different content.
Both results remain missing diagnostic coverage, not passing production validation.
The third bounded scan reached an eligible alternate source after five advances; its last advancement checkpoint was 101.428 seconds.

Five anonymized native fixtures now preserve the preceding source, collapsed source, clipped expansion, readable expansion, and Search outcome.
The new reader regression fails because the allowed collapse region still includes the actual failed point `(290, 1769)`.
At that stage no production repair or successful column diagnostic was claimed.

## Recovered diagnostic and production candidate

The third scan, `caption-column-seek-probe-1795770638813375721`, recorded one diagnostic tap at `(942, 2081)` in `(856, 2058, 1047, 2090)`.
All five native link columns ended before that region.
Frames 285, 289, and 293 show the original collapsed source again, with unchanged header geometry.
The process ended during finalization; its saved result still says running and has no final cleanup result or evaluator report.
That original record is preserved, and `recovery-audit.json` records the interruption without granting passing-run or production credit.
All 45 recorded source hashes match `5c575e38`; runner hash and 120 successful pin checks match.
A host process check found no surviving phone run.
Owned recovery `cleanup-recovery-1795770852655615937` passed checked cleanup and Gboard verification.
No social mutation or screenshot occurred.

The candidate narrows the existing top-32 caption strip outside every competing control's horizontal projection.
It retains all existing caption validity, visibility, containment, input, source-return, pin, cancellation, and deadline checks.
Overlays are excluded, and a remaining column must be at least 32 pixels wide and preserve the complete top strip.
The same target calculation protects parent-caption expansion; the explicit owned More exception remains unchanged.
A full-width link now correctly leaves no safe collapse target; the older successful replay for that case used synthetic restoration.

Eight anonymized native fixtures preserve geometry and all non-text attributes: five from the failure and three from the interrupted alternate-source diagnostic.
The new regression selection produces seven failures and one pass against the original reader, then eight passes against the candidate.
The 68-test caption/inspection selection passes.
The corrected public replay of the original failure, `replay_caption_columns.py`, reaches `(740, 1771)` outside all native link columns and stops before simulating an unobserved return.
The captured alternate-source replay separately verifies source return; neither replay is repaired physical-action evidence.
Standards independently passed those 68 checks plus 300 geometry variants and fixture privacy/provenance checks.
Spec independently passed 92 checks and 1,000 geometry variants.
Neither review reported a material production finding.
Python 3.10 passed 5,244 tests with six skips in 531.93 seconds; Python 3.14 passed 5,244 tests with six skips in 441.37 seconds.
Sequential builds and archive verification passed for both runtimes (72 wheel and 76 source-distribution files each).
All 274 fixture hashes, lint, formatting, layout, and whitespace checks pass.
No repaired production phone action has run yet.

The proposed `caption_column_validation.py` uses production caption inspection without a runtime override.
It requires paired native XML/dimensions proving a narrowed near-link collapse, verified caption/source return, Copy link/source return, and a verified successor.
It permits at most twelve seeking advances plus the target successor within a 480-second operation deadline and 600-second owned session.
The reviewed ownership, reservation, exact pin, foreground, cancellation, checked cleanup, and Gboard guards remain.
A runner review found and corrected premature coverage credit if the final keyboard check failed; final credit is now derived after all final checks.
Both final runner reviews cleared after the correction.
Each axis passed the native classifier baseline plus twelve refusal cases; Spec passed nine extracted orchestration scenarios and Standards passed six, including operation bounds and final cleanup failures.

## First bounded production scan

The repair is committed as `8c918a47`.
Run `caption-column-validation-1795771658311759746` completed twelve verified Home advances, with a 286.472-second last advancement checkpoint.
It found no eligible near-link caption, so no repaired caption, Copy link, or target-successor coverage is credited.
All 45 source hashes, runner hash, and 211 pin checks matched.
Checked cleanup and Gboard restoration passed without screenshots or social mutations.
The result is missing native coverage, not evidence of a production failure.
A second bounded scan uses the same reviewed production commit and runner.

## Bounded production action passed

Run `caption-column-validation-1795772015387692705` passed on `8c918a47`, with operations completed in 80.408 seconds before checked cleanup.
It found a linked caption after one seeking advance, completed one reading gesture, and collapsed from `(648, 1806)` inside the narrowed region `(343, 1791, 1047, 1823)`.
The native link columns ended at x=343 or earlier.
Production inspection verified complete readable text and original-source return, then one Copy link/source return and a verified target successor (two advances total).
Checked cleanup and Gboard restoration passed; all 45 source hashes, runner hash, and 77 pin checks matched.
No screenshot or social mutation occurred.
This closes bounded native action validation for the caption-column repair.
Its menu contained Save reel / Report reel, so it does not close the separate Save reel / Report post target coverage.
The complete Home gate and three-hour mixed soak remain open.

## Soak execution order and finalization

Final Spec review distinguishes missing native coverage from the prerequisites to starting the mixed soak.
The approved plan requires a captured regression and bounded phone check after a repair; those gates pass for the committed caption-column repair.
Native promotion traversal and the exact Save reel / Report post path remain explicit gaps, with no success credit.
They are additional internal validation criteria, not explicit pre-soak requirements in the approved plan.
After the current bounded Home run finishes checked cleanup, the authorized three-hour soak may proceed with every existing coverage requirement intact.
Milestone 7 remains incomplete regardless of execution order.

The local soak runner had evaluated success before its final unguarded keyboard reads.
Its finalizer now checks cleanup and one final keyboard read before evaluating duration and coverage, saves failures, and exits nonzero unless the full evaluation passes.
Both review axes cleared this tail-only change; Spec passed thirteen extracted scenarios and Standards fourteen, including cleanup, keyboard, duration, Photo coverage, and protected-capture failures.
Main orchestration and all coverage requirements are unchanged.
Reviewed runner SHA256: `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`.

## Broader Home result before soak restart

Run `home-release-validation-1795772225344341966` on `8c918a47` reached its 720-second operation deadline.
The last successful advancement checkpoint was 697.566 seconds, with 23 advances, six links/source returns, two caption returns, and one linked collapse.
Native promotion traversal did not occur, so the runner's broader coverage gate remains incomplete.
No preceding production failure was recorded.
All 45 source hashes, runner hash, and 570 successful pin checks matched; checked cleanup and Gboard restoration passed without screenshots or social mutations.
The separate caption-repair bounded action gate remains passed.
Promotion and the exact Report post menu remain uncredited while the authorized mixed soak proceeds under unchanged feature requirements.
