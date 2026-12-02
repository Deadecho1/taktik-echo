# First Reels-to-Home return lacks stable movement anchors

Production revision: `8c918a47`; soak documentation checkpoint: `26009069`.
Facebook pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete.
No phone run is active and no social mutation remains pending.
Do not load saved screenshots into the conversation.

## Failure and public reproduction

Mixed soak `soak-1795773097426280264` stopped at the first Reels-to-Home transition with `Cannot verify movement toward the Home toolbar.`
Its last successful checkpoint was 1,804.070 seconds after 41 Reel advances, not the exact failure duration.
Save, Follow, and Like round trips restored their original off states.
Comments, profile/source return, opaque links, caption expansion, and video capture had verified coverage.
Native Reel Photo coverage was absent.
All 45 source hashes and runner hash matched; 1,735 version checks passed.
Checked cleanup and Gboard restoration passed; the pending-mutation field is null.
One screenshot was unavailable under an evidenced native SECURE window policy; 53 saved PNGs remain unreviewed.

The local `replay_home_return.py` reproduces the exact refusal through public Browser and real Phone/backend with simulated transport.
It uses captured Reel frames 4774 and 4790 for a verified advance, then native Home frames 4794 and 4798.
The account-startup sequence is synthetic; the failing transition and movement frames are native.
The replay makes one Home tab tap and one downward Home gesture, refuses the same movement check, and invalidates browsing.
It reproduced twice before any production correction.

## Ranked hypotheses and observations

1. The first Home frame had not settled before the gesture.
   Three unchanged read-only samples before input should remove transient layout differences while preserving the movement requirement.
2. Movement occurred but the anchor model lost matching evidence at a card boundary.
   Native text and rectangle comparisons would show consistent displacement despite the rejected match.
3. The gesture produced no verifiable movement or the source changed during return.
   The refusal should remain, with no movement credit or retry based only on successful input injection.

Frame 4794 has overlapping card boundaries, a missing exposed main author, and only one usable main metadata anchor.
Frame 4798 exposes that author and caption, while the following card is clipped.
The recorded main card displacement is 167 pixels, its metadata displacement is 207 pixels, and the following author displacement is 263 pixels.
These unequal shifts do not establish rigid native movement; `motion()` correctly refuses them.
No anchor threshold or movement check has been relaxed.
Only one post-gesture frame was captured, so continued settling remains unobserved.

## Next bounded diagnostic

`home_return_readiness_probe.py` cleared both independent review axes.
Each axis passed seventeen extracted safety/lifecycle scenarios using the native Reels baseline.
The minimized three-frame public replay also reproduces the failure; the earlier Reel advance is not required to trigger it.
A bounded diagnostic is starting on unchanged production.
It uses unchanged public account-verified Reels startup, three guarded samples of the same unique unselected Home tab, one navigation tap, and eight subsequent read-only samples.
It performs no feed gesture after the Home tap, no social mutation, and no screenshot.
The 240-second owned session retains account/device locks, reservation checks, exact pin, foreground checks, cancellation, checked cleanup, and Gboard verification.
The diagnostic grants no production coverage credit.
No production correction has been made for this failure.


The first readiness probe, `home-return-readiness-probe-1795775254816175878`, passed with all eight post-tap samples already recognized as Home.
All 45 source hashes, runner hash, 35 pin checks, and cleanup/Gboard passed without screenshots or social mutations.
It does not reproduce the transient condition or prove a production repair.
Its initial launch read retained the earlier failed source at the post-gesture geometry but now with Home chrome; the next read refreshed to another source.
That delayed observation does not establish the immediate post-gesture outcome in the failed soak.

Both reviews cleared `home_return_advance_probe.py`, which adds exactly eight public verified Reel advances before the same Home tap and read-only sampling.
Spec passed twenty-one extracted scenarios; Standards passed thirty-three bounded-loop scenarios.
All existing guards, the 240-second session deadline, and diagnostic-only coverage remain unchanged.
The second diagnostic, `home-return-advance-probe-1795775490595445345`, completed eight verified Reel advances and eight post-tap Home samples.
All 45 source hashes, runner hash, 123 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
It did not reproduce the transient condition and receives no production coverage credit.

## Regression and bounded validation

Three anonymized native fixtures preserve the failing geometry and non-text attributes.
The public regression covers three gesture seeds, verifies the original movement refusal, and prevents further navigation input until recovery.
Both final review axes cleared the regression and `home_return_validation.py`.
Spec passed fifteen Home/refusal tests and sixteen extracted runner scenarios; Standards passed twenty-eight public-browser/refusal tests and fifteen runner scenarios.
Runner SHA256: `a5a233c6396ddda2b0f2b5f773734e2cfbfdda0e6230e38545bed0c3c1ac12b2`.
The runner requires eight verified Reel advances, public account-verified Home transition, a verified Copy link/source return, and one Home successor.
It retains a 480-second operation deadline, 600-second owned session, reservation checks, exact pin, cancellation, checked cleanup, and Gboard verification.
It takes no screenshots and performs no social mutations.
Native success would establish the unchanged path's behavior; it would not resolve the earlier transient or validate a production repair.
Python 3.10 passed 5,247 tests with six skips in 537.97 seconds; Python 3.14 passed 5,247 tests with six skips in 446.19 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
All 277 fixture hashes, lint, formatting, layout, and whitespace checks passed.
The reviewed regression and records are committed as `b415aa66`.

Bounded native `home-return-validation-1795776495762633835` passed on `b415aa66` with unchanged production `8c918a47`.
It completed eight Reel advances, public account-verified Home return, one Copy link/source return, and one Home successor in 137.454 seconds.
All 45 source hashes, runner hash, 149 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
This validates the unchanged path and does not resolve the earlier transient or establish a production repair.
The authorized three-hour mixed soak can restart with every explicit coverage requirement retained.
