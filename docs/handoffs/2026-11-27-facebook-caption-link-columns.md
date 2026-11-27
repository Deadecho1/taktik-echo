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
