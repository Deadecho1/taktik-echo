# Native Reel playback confirmation

Baseline: `9a6de0859b45bda729ff5e5fae984af188167623`; preceding production: `8ff70361`.
Facebook build remains `587.0.0.39.55` / `707414324` on Pixel 4a `0A031JEC221805`.
The user authorized continued diagnosis, repair, bounded checks, and the three-hour validation loop.
Preserve the unrelated X edit; publication and merge remain separate.
Never open screenshots or run concurrent phone operations.

## Failed mixed soak

Session `66128` completed and was polled: `Cannot verify a successor within the Facebook advance limit.`
Output: `soak-home-settlement-diagnostic-1795900616457314014`.
Last saved progress was 7216.957 seconds, not exact failure duration.
The run verified 75 Reel, 29 Home, and 141 Search advances, 101 opaque links, three caption expansions, comments, profile return, and video capture.
Save, Like, and Follow restored; no mutation remains pending.
All 50 recorded/current source hashes, runner hash, 5,899 pin checks, cleanup, and Gboard restoration passed.
No capture was unavailable; all 141 PNGs remain unopened.
Both first Home and Search transitions passed, including Search-to-Reels return; neither failure diagnostic branch ran.
The two-hour failed result cannot combine with another run into three-hour credit.

## Reproduction and native cause

Full/minimal `replay_reel_advance.py` in the raw run directory reproduced twice through public Browser and real Phone/backend before correction.
Native source frame 15382 precedes eight gesture/frame pairs through frame 15414.
The replay verifies the exact advance-limit refusal, eight gestures, no tap, and invalid browsing.
Only startup/account transport is synthetic.

The native `Are you still watching?` prompt first appears in frame 15295 and remains through failure.
Its explicit `Continue watching` button sits in a blocking native layer above the Reel.
The reader missed that layer, exposed the covered source, and allowed Copy link before eight ineffective page gestures.
The native Reel identity and geometry remain unchanged across those gestures; successor verification correctly refused.
No movement threshold or identity rule is relaxed.

## Native diagnostic

Both reviews cleared `reel_continue_probe.py` at SHA256 `97e4b9801c52badfde824664eb454fb2199443627cc3383661ed4a67ea9c29b9` after fixing ancestor exposure and higher-sibling coverage checks.
Spec passed 27 extracted runner scenarios and 12 target cases; Standards passed 145 native-XML cases and 16 runner scenarios.
It deliberately samples before canonical account navigation, binding the current native source to the account-verified failed run, with no acceptance credit.
It allows only one guarded Continue tap after three stable native prompt/source samples, followed by eight read-only samples.

Session `29129` completed and was polled: source mismatch before any tap.
Output: `reel-continue-probe-1795940356627614981`.
Launch showed a different Reel with no playback prompt; no clearance is credited.
All 50 recorded/current source hashes, runner hash, four pin checks, cleanup, and Gboard restoration passed without screenshots or social mutations.
The only inputs were checked launch and cleanup to Android Home.

## Correction candidate

The pure reader recognizes only the captured native prompt composition with explicit ancestry, ownership, exposure, containment, and stacking evidence.
The covered post and media remain unobservable, its underlying controls are unavailable, and gestures through the prompt refuse.
Malformed, ambiguous, hidden, covered, or unowned prompt targets cannot authorize Continue.

Public startup, observation, and Reel advancement settle the prompt before observation or successor credit.
Three stable samples and a final fresh check precede exactly one Continue tap.
Afterward the unchanged Reel must become uncovered and observable for three stable samples plus a final refresh.
Version, foreground, source, geometry, cancellation, deadline, and uncertain-input refusals remain enforced; no uncertain tap is repeated.
Prompt clearance supplies no advancement credit by itself.

Four new regression cases failed before the candidate; all 82 current prompt checks pass.
Prompt removal and positive continuation in offline tests are explicitly synthetic until native clearance is captured.
No physical correction acceptance, three-hour completion, or release readiness is claimed.
Bounded native acceptance and a fresh soak remain pending.

## Final local gates

Both independent production review axes cleared the final candidate after correcting malformed RecyclerView ancestry and missing-geometry handling.
All 82 prompt tests pass; Spec also passed 19 independent ancestry/caption-collision probes.
The earlier related selection passed 323 checks before those final eighteen added regressions.
Python 3.10 passed 5,664 tests with six skips in 744.18 seconds; Python 3.14 passed the same counts in 622.01 seconds.
Sessions `80545` and `5764` completed and were polled.
Sequential build session `10333` completed and was polled; both runtimes verified 79 wheel files and 83 source-distribution files.
All 324 fixture hashes, new fixture native shape/provenance, lint, formatting, repository layout, and whitespace checks passed.
All 90 recorded candidate code/test/manifest hashes remained unchanged through the gates.
Logs: `tests/smoke/facebook/release-gates-continue-watching/`.
An extra whole-workspace fixture audit includes ignored device captures and pre-existing inline/fixture findings; it is outside the configured browsing workflow.
The scoped new test contains no literal screen markup, and its native fixture passes that audit's shape check.
No raw evidence or unrelated X file was changed to silence the whole-workspace audit.

Both reviews confirmed the unchanged `home_return_validation.py` runner at SHA256 `a5a233c6396ddda2b0f2b5f773734e2cfbfdda0e6230e38545bed0c3c1ac12b2` is suitable for ordinary bounded acceptance.
It requires canonical account startup, eight Reel advances, public Home/account return, Copy link/source return, a Home successor, and checked cleanup/Gboard restoration.
Exact prompt clearance remains uncredited unless native evidence captures it.
