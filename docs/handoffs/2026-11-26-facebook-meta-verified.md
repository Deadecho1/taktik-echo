# Facebook Home advancement across a Meta Verified promotion

Base and current production revision: `8d1dfd09`.
Exact pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge are separate.

## Native failure and reproduction

Bounded production run `inline-collapse-validation-1795673131729042915` failed with `Cannot verify a successor within the Facebook advance limit.`
One opaque link/source return and one plain caption expansion/collapse passed before the first advance failed.
No linked-caption collapse or completed advance was recorded, and no successful loop-duration checkpoint exists.
All 44 source hashes, the runner hash, and 69 version checks matched.
Cleanup and Gboard restoration passed; no social mutation or screenshot was taken.
The top32 caption correction did not fail in this run, but still lacks its complete bounded native gate.

`replay_home_advance.py` in that run reproduces the exact refusal through public Browser and real Phone/backend with captured transport in under one second.
It uses native Home frame `read-00189-hierarchy.xml` and fifteen ordered movement frames through `read-00249-hierarchy.xml`.
The original selected post leaves the viewport, then a native `Get a verified badge` promotion appears before a `People you may know` tray.
The native trial control remains excluded from gestures.

## Diagnosis

The ranked hypotheses were missing navigation evidence for the promotion, rejection of valid existing movement evidence, and insufficient native scrolling.
`probe_module_motion.py` adds only the captured promotion title and its scoped option/Hide controls as diagnostic navigation anchors.
That restores six previously missing movement measurements of 53 to 54 pixels without changing motion checks or granting post attribution.
The original native frames clearly move; the promotion lacks a recognized navigation module.
The existing eight no-progress attempts and 32-gesture limit remain required.

A bounded local `meta_verified_probe.py` is prepared to capture the continuation to an observable successor.
It requires the exact original promotion signature, one owned Phone, account/device locks, reservations, exact pin, cancellation, a 240-second deadline, at most sixteen scrolls, and checked cleanup/Gboard restoration.
Every native clickable control is excluded except surfaces already authorized by the existing suggestion reader.
The final refresh compares the complete native Facebook window as well as the parsed screen so unlabeled controls cannot evade freshness checks.
It allows no taps, screenshots, social mutations, or production advancement credit.
Both review axes cleared the complete-window freshness guard.
Exact-source probe `meta-verified-probe-1795682196085875332` refused before scrolling because the original promotion was no longer present.
All 44 source hashes, runner hash, and four version checks matched; cleanup/Gboard passed without screenshots or social mutations.
A separately reviewed `--seek` branch now starts through public canonical-account verification and permits at most twelve advancement attempts under a 360-second Phone deadline, inside a 600-second overall deadline.
It accepts only the same promotion subtree classes, package, text, and control attributes as the native reference; geometric displacement is allowed during seeking.
The exact discovered signature is frozen before entering the existing scrolling-only continuation.
Only the known advance-limit refusal is caught during seeking, and continuation requires the expected native promotion immediately afterward.
Account verification uses navigation taps; the diagnostic continuation remains tap-free.
Both final reviews cleared the phase deadline and evidence guards.
Bounded scan `meta-verified-probe-1795682425328462902` completed twelve public advances without finding the same native promotion layout.
All 44 source hashes, runner hash, and 204 exact-version checks matched; cleanup/Gboard passed without screenshots or social mutations.
Neither probe captured the promotion-to-successor continuation.


## Correction and validation

The candidate recognizes the captured Meta Verified subscription promotion as a navigation module only.
It requires the visible native title, captured disclosure, ordered header/details/offer geometry, scoped options and Hide, and native noninteractive containers through the feed row.
The displayed account name, disclosure, and offer remain part of its local navigation key.
Changed identity or offer evidence breaks continuity.
No post attribution, action target, or gesture surface is introduced; existing movement proof and all gesture/attempt limits remain unchanged.

Sixteen anonymized native fixtures preserve the original ordered frames and raw source hashes.
Seven regressions failed before correction, while eight refusal cases passed.
Further malformed-layout checks exposed interactive account-name, Hide, container, and row variants; each was made red before its guard was added.
All 29 final focused tests pass, and the related selection passed 169 checks before the final two container regressions were added.
Both final review axes cleared production behavior and fixture privacy/provenance, including the final ancestor guard.
The public replay now retains all fifteen captured movements, then deliberately cancels at the uncaptured successor boundary.
This is partial traversal evidence and receives no completed-advance credit.

Python 3.10 passed 5,095 tests with six skips in 546.30 seconds; Python 3.14 passed 5,095 tests with six skips in 446.94 seconds.
Both sequential distribution builds passed, each verifying 71 wheel files and 75 sdist files.
All 240 fixture hashes, lint, formatting, layout, and whitespace checks passed.
Both final review axes cleared the combined bounded production runner, `home_release_validation.py`.
It requires at least 240 seconds, six Home advances with links/source returns, two caption expansions, one top32 linked-caption collapse, and an actual Meta Verified traversal followed by a distinct verified successor.
Promotion credit requires captured native module movement associated with an actual advance gesture, continuous movement from a fully visible native row, and a successor below that row.
The tracked position must agree with any still-present promotion row and its own movement; unknown or conflicting movement clears the proof.
Credit is recorded only after the public advance succeeds.
Review reproduced two false-credit cases, missing successor ordering and a stationary promotion with other moving content; both were fixed and independently tested before phone execution.
Post-startup operations have a hard 720-second Phone deadline inside the 900-second session deadline, retaining ownership, reservations, canonical account startup, pin, cancellation, checked cleanup/Gboard, and no social mutations or screenshots.
No production native run or three-hour soak can receive credit from the unavailable-target probes or partial replay.

## Home feedback-boundary failure after verified linked collapse

Combined production run `home-release-validation-1795683727971500397` on `19327311` failed with `Facebook browsing context was lost.`
The last successful loop checkpoint was 370.894 seconds, not the exact failure duration.
Seven Home advances, eight links/source returns, and one expanded linked-caption top32 collapse/source return passed; no promotion traversal was recorded.
The native expanded frame is `read-01069-hierarchy.xml`; the collapse tap was `(596, 1791)` in region `(33, 1778, 1047, 1810)`, above hashtag controls beginning at y=1951.
All 44 source hashes, runner hash, and 322 exact-version checks matched.
Cleanup/Gboard passed with no screenshots, social mutations, or pending mutation.
The full combined native gate and three-hour soak remain incomplete.

The subsequent public advance failed after nine drags.
Its captured public Browser/real Phone replay, `replay_home_advance.py`, reproduces the exact refusal in under one second.
Between frames 1121 and 1125 the caption clips at the top edge, so its geometry correctly stops proving motion.
Only the photo anchor remains; the visible native feedback prompt and shopping label each move by -32 pixels but currently supply no navigation evidence.
The next diagnosis tests strictly scoped feedback evidence while preserving clipping safeguards, movement predicates, attribution boundaries, and attempt limits.
The [feedback-motion follow-up](2026-11-26-facebook-feedback-motion.md) now records the reviewed correction; no phone run is active.
