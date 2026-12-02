# Facebook inline-caption collapse opens hashtag Search

Base: `34421fb8`, with production source matching the validated notification-menu repair `5cd44cb3`.
Exact pin: `587.0.0.39.55` / `707414324`.
The user authorized continued repairs, bounded native checks, and the three-hour mixed soak.

## Failed run and reproduction

Mixed run `soak-1795641082551240143` failed with `Cannot verify original collapsed caption.`
Last saved successful progress was 2,951.182 seconds, not the exact failure duration.
It verified 42 Reel and 16 Home advances, 59 opaque links, four caption expansions, and separate Save/Follow/Like restoration, comments, profile return, and video capture.
All 44 source hashes, the saved runner hash, and 2,589 version checks match.
Cleanup and Gboard restoration passed with no pending mutation.
No protected capture was unavailable; 79 PNGs remain unreviewed and no images were opened.
This failed run does not satisfy three hours or search coverage.

The local `replay_caption_collapse.py` runs through public Browser and real Phone/backend with simulated native transport in under one second.
Synthetic Home chrome is used only for startup/account navigation, then the original native frames drive caption inspection.
The selected source is `read-07448-hierarchy.xml`; expansion is `read-07456-hierarchy.xml`, and one verified scroll reaches `read-07460-hierarchy.xml` / `read-07464-hierarchy.xml`.
The collapse tap opens captured Search entry/results in `read-07468-hierarchy.xml` / `read-07472-hierarchy.xml`.
Two runs reproduced the exact error and browser invalidation.

The recorded tap was `(520, 1904)`, in a native caption parent at `(33, 1659, 1047, 1960)`.
All four embedded hashtag controls were excluded by their native bounds.
Only the caption parent contains that point in the raw clickable hierarchy, yet the resulting query is `#trendingreels`.
The native hashtag bounds alone therefore did not establish a safe collapse target.

## Diagnosis and native probes

Ranked hypotheses are expanded native text hit areas, an omitted competing control, and broader caption click behavior.
The raw hierarchy rules out an omitted clickable target at the tap point in this capture.
A reviewed bounded probe will return from the exact hashtag Search to the original expanded source, require three stable samples, and try one tap in the plain leading line above the first embedded control.
Its proposed native band is `(33, 1659, 1047, 1706)`, derived from fresh caption/control bounds.
Account/device locks, reservations, foreground, exact pin around every snapshot, cancellation, a 180-second deadline, checked cleanup, and Gboard verification are required.
The probe permits no social mutations or screenshots and receives no public repaired-action coverage credit.
A production correction is now under independent review; details follow.

Original-source probe `caption-collapse-probe-1795644433691654703` refused before the caption tap.
One Back restored the exact expanded source in the first sample, then Facebook replaced the Home feed before the next sample.
All 44 source hashes, runner hash, and nine version checks match; cleanup and Gboard restoration passed without a social mutation or screenshot.
This result does not test the proposed plain-line tap.
A separate bounded diagnostic will use public Home browsing to find another caption with embedded controls, then override only its inline collapse tap to the native plain leading line.
The runtime override is diagnostic evidence only and cannot establish validation of a production repair.

The alternate diagnostic `caption-plain-line-probe-1795644675919146174` passed public expansion, collapse, and original-source return over 15.247 seconds.
It changed only the collapse tap to the fresh native leading band `(33, 1249, 1047, 1303)`, above both embedded hashtags.
All 44 source hashes, runner hash, and 38 version checks match; cleanup and Gboard restoration passed with no social mutations or screenshots.
This proves the alternate source's plain-line collapse, not the unavailable original source or a completed production validation.

## Candidate and regression evidence

The pure reader derives an inline collapse target from the visible caption geometry and all competing clickable native controls in the Facebook window.
When controls overlap the caption, only a nonblank leading text region above every competing control is eligible.
Whitespace beside or below embedded links is excluded even when their native bounds do not contain the tap.
Unknown geometry, unmatched or unlabeled competing controls, links beginning at the first character, and a leading region under 32 pixels refuse the collapse tap.
The selected region must remain within the original caption target and viewport.
Plain captions without competing controls retain their visible collapse area.
The stateful operation preserves exact expanded-post equality during final refresh, foreground/version checks, cancellation, deadlines, single-attempt input, and verified original-source return.
A refusal after expansion establishes no restored-source or successful inspection credit.

Six anonymized native fixtures preserve geometry and raw source hashes across the failure and successful diagnostic.
The initial 14 public regressions failed 12 cases on unchanged production code.
Additional regressions cover blank padding, competing controls outside the card, unknown geometry, final-refresh changes, lifecycle interruption, and uncertain-input refusal.
The original-capture continuation replay now taps the leading line and passes, with the original source's restoration explicitly synthetic because it was unavailable to native probing.
The alternate-layout expansion/restoration frames are captured native evidence from the diagnostic override.
The final review and automated results below supersede the initial candidate results.

Spec review reproduced stale caption-descendant boxes outside their parent: the first candidate treated them as noncompeting and permitted a full-caption tap.
The added public regression failed before correction.
Clickable caption descendants now require contained, exposed, enabled native geometry and participate in target derivation even outside the visible viewport.
Normal-bounds hidden/disabled descendant regressions also failed before their guards were added.
Final Standards and Spec reviews cleared the corrected production candidate.
There are 23 new public regressions, and the final combined suite passes 92 checks; the captured continuation replay passes.
All six new fixture content/source hashes and privacy/provenance checks passed independently.

The reviewed local production-only runner is `inline_collapse_validation.py`.
It requires at least four minutes, six Home advances, two caption expansions, and one source-verified inline collapse with embedded native controls, inside a 480-second loop limit and 600-second Phone deadline.
Copy links must retain their original source.
Linked-collapse credit is tied to the native expanded XML and screen size immediately before the collapse tap, with active contained descendant controls and the actual touch region/point inside the leading band.
A valid detail-page visit or an expanded caption whose links disappear receives no linked-collapse credit.
Both review axes and an offline captured-event replay confirmed those distinctions after two initial runner evidence findings were fixed.
No production candidate phone run has started.

Final corrected-candidate compatibility selections passed on Python 3.10 (5,061 passed, six skipped in 523.04 seconds) and Python 3.14 (5,061 passed, six skipped in 434.91 seconds).
Both sequential builds produced an sdist and a wheel built from it; each verified 71 wheel files and 75 sdist files.
All 219 fixture hashes, lint, formatting, layout, and whitespace gates passed.
No production source changed during these final gates.
Bounded production validation is the next gate before restarting the three-hour mixed soak.

Bounded production run `inline-collapse-validation-1795646270735163652` on `a3f66db1` failed with `Cannot verify original collapsed caption.`
Last saved successful progress was 117.623 seconds, not the exact failure duration; two Home advances and three links/source returns were verified.
The collapse tap `(623, 1848)` was inside the leading band `(33, 1789, 1047, 1892)` yet opened hashtag Search.
All 44 source hashes, runner hash, and 128 version checks matched; cleanup and Gboard restoration passed without a social mutation or screenshot.
The new public Browser/real Phone replay reproduces this failure in under one second; the repair has not passed its native gate and the soak was not restarted.
A diagnostic restriction to the top 32 pixels of the exact expanded source is under review, with no new production change yet.


## Top-row follow-up

The original leading band was 103 pixels high and included multiple text rows.
The bounded native tap `(623, 1848)` lay above the declared hashtag rectangles but opened the second hashtag's Search.
A public Browser/real Phone continuation replay reproduces the exact error; the historical failing sequence is saved as `replay_caption_collapse_original.py` in that failed run.
Synthetic startup chrome is confined to account/Home startup; the selected source and action frames are captured native hierarchies.

The ranked explanations were a native link hit area extending upward into lower text rows, temporarily displaced hit targets after scrolling, and broad caption click delegation.
Reviewed diagnostic `caption-top-line-probe-1795646714849668964` returned from exact hashtag Search to the original expanded source, required three stable samples, then narrowed the existing production collapse region to its top 32 pixels.
The probe tapped `(903, 1811)` inside `(33, 1789, 1047, 1821)` and verified the original collapsed source.
All 44 source hashes, runner hash, and 15 exact-version checks matched; cleanup/Gboard passed without mutations or screenshots.
It establishes one successful native top-row tap on the exact failed source, not general safety for every linked caption or production validation.
A possible timing contribution remains unisolated because the probe returned via Back; the production check must exercise expansion and scrolling again.

The follow-up candidate caps linked collapse at the top 32 pixels of the already validated leading region.
It refuses blank first text lines and clipped caption tops, preserving all competing-control checks and final expanded-source equality.
The height is the same minimum usable region already required, now also the maximum vertical range for linked collapse on the captured pin.
Five new anonymized native fixtures preserve the original source, expansion, readable state, Search failure, and exact-source restoration, with raw source hashes.
Three public regressions and two reader safety regressions failed before correction; all 28 combined collapse checks now pass.
The updated continuation replay passes with the actual native restored source, without synthetic restoration.
The bounded runner now requires its actual collapse tap region and point to lie within the native top-32-pixel region before awarding linked-collapse credit.
Final review and compatibility/build gates are in progress; no new production native check or soak has started.

Final top32 candidate gates passed: Python 3.10 reported 5,066 passed, six skipped in 510.65 seconds; Python 3.14 reported 5,066 passed, six skipped in 426.70 seconds.
Both sequential distribution builds passed, each verifying 71 wheel files and 75 sdist files.
Standards and Spec reviews cleared production code, runner evidence guards, and fixture privacy/provenance after two remaining creator labels were anonymized.
The Standards selection passed 97 focused checks; Spec independently passed 80 focused checks and 29 checks after anonymization.
All 224 fixture hashes, lint, formatting, layout, and whitespace gates passed.
The exact-source native continuation replay passed; production-only bounded validation remains the next gate before restarting the soak.

Bounded production run `inline-collapse-validation-1795673131729042915` on `8d1dfd09` failed with `Cannot verify a successor within the Facebook advance limit.`
It verified one opaque link/source return and one plain caption expansion/collapse, but no linked collapse or completed Home advance.
No successful loop-duration checkpoint was saved.
All 44 source hashes, runner hash, and 69 version checks matched; cleanup/Gboard passed without social mutations or screenshots.
The captured public replay reproduces the advancement refusal in fifteen drags.
The selected post gives way to an unrecognized Meta Verified promotion; adding only its captured title and scoped option/Hide anchors in an offline diagnostic restores six missing movement measurements of 53 to 54 pixels.
No production navigation change has been made; a bounded continuation probe is under review.
The top32 correction remains pending complete bounded native validation, and the three-hour soak has not restarted.

## Subsequent production linked-collapse evidence

Combined production run `home-release-validation-1795683727971500397` on `19327311` verified one linked-caption expansion and top32 collapse/source return.
Native expanded frame `read-01069-hierarchy.xml` precedes the tap `(596, 1791)` in region `(33, 1778, 1047, 1810)`; embedded hashtag controls begin at y=1951.
The run later failed during the next Home advance with `Facebook browsing context was lost.`, after seven verified advances and eight links/source returns.
Its last successful loop checkpoint was 370.894 seconds, not the exact failure duration.
All 44 source hashes, runner hash, and 322 version checks matched; cleanup/Gboard passed with no screenshots or social mutations.
This establishes native production evidence for the linked collapse, while the complete combined bounded gate and promotion-to-successor requirement remain open.
The [feedback-motion follow-up](2026-11-26-facebook-feedback-motion.md) records the later advancement diagnosis and candidate.
No new three-hour soak has started.
