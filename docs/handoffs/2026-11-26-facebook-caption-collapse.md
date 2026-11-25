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
