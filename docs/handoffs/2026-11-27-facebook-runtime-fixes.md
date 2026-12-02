# Facebook runtime refusal corrections

Baseline: `2c4fb92170cab0ab08c52a242ed19c6933cc02e0`, production `f8a69cdd`.
Committed correction: `be8a5dfb5fab0caffa2a39823886c530c4e6803b`.
The user requested continued validation and repairs until milestone 7 is complete.
Publication and merge remain separate.
The unrelated X validation edit remains unchanged with SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Do not load saved screenshots into the conversation.

## Reproduction and correction

Both failures in [the runtime-refusal record](2026-11-27-facebook-soak-runtime-refusals.md) reproduced through public Browser and real Phone/backend with captured transport and synthetic account startup.
The first targeted regression run reported ten failures and 38 passes.
Changing only the `14h` header back to `13h` restored native expansion recognition.
Removing only the full-screen external cover restored interpretation of the unchanged Reel.

Inline caption inspection now permits one forward adjacent hour change within the captured `1h` through `23h` label form.
Author, audience, caption-prefix, unique source, geometry, and native return checks remain mandatory.
Other header changes, jumps, unit changes, and backward ticks refuse.
Traversal and collapse compare with the latest expanded header as well as the original source, preventing a refresh from reversing to the original timestamp.
The exception is local to inline inspection; global navigation identity remains unchanged.

The Reel reader retains a uniquely evidenced author identity when an external overlay hides an otherwise valid native author control.
The retained post stays unobservable and exposes no covered author control, text, or media.
The existing eight-read observation limit waits without input for the overlay to clear.
A persistent cover, missing or ambiguous author, changed source, cancellation, expired deadline, or lost foreground still refuses and invalidates browsing.
No unknown overlay is dismissed or treated as transparent.

Five anonymized native fixtures retain the original structure, geometry, and non-text attributes.
The raw caption replay now reaches bounded traversal after its native expansion tap, with replay execution stopped before any uncaptured scroll.
The raw persistent-cover replay now waits for eight reads and refuses as obscured with zero inputs.
Neither replay establishes physical caption return or overlay clearance.

## Validation checkpoint

The targeted selection passes 74 tests, including backward refresh during traversal/collapse and source changes while covered or after clearance.
All 287 fixture hashes, lint, formatting, layout, and whitespace pass.
Before the monotonic follow-up, both full compatibility suites passed 5,313 tests with six skips: Python 3.10 in 670.60 seconds and Python 3.14 in 545.57 seconds.
Both final compatibility suites completed and were polled against the monotonic correction: Python 3.10 session `29853` passed 5,315 tests with six skips in 918.54 seconds; Python 3.14 session `95815` passed 5,315 tests with six skips in 746.50 seconds.
Both sequential builds passed with 72 wheel and 76 source-distribution files verified per runtime.
Build session `51174` completed and was polled.
Both final production reviews cleared after correcting the backward-refresh gap.
Each reviewer independently passed the 99-test related selection and additional adverse header, author, overlay, and lifecycle cases.
Logs remain in ignored `tests/smoke/facebook/release-gates-runtime-refusals/`.

The bounded native runner is `tests/smoke/facebook/runtime_validation.py`.
SHA256: `cfc47c4b2df6f15baf8eb4d210f40766527b53d79c8ec7c7fead1f412c019ecd`.
Both runner reviews cleared, including 19 Standards and 24 Spec operation/lifecycle scenarios.
It requires at least one supported Home caption expansion/return, six Home advances within a maximum of twelve, six Reel advances, and Copy link/source return.
It preserves account/device locks, reservations, pin/foreground guards, cancellation, a 480-second operation deadline within a 600-second owned session, checked cleanup, and both Gboard checks.
It takes no screenshots and performs no social mutations.
Its ordinary-path success is separate from exact failure-layout evidence, which is explicitly uncredited.
The full-width caption-link target remains mandatory and may be handled if encountered during the user-authorized mixed soak.

## Bounded native result and mixed soak

Session `38493` completed and was polled: passed on `be8a5dfb`.
Output: `runtime-validation-1795805547352856467`.
Operations completed in 270.749 seconds with two caption expansions/returns, six Home advances, six Reel advances, and one Copy link/source return.
All 45 source hashes, runner hash, 238 pin checks, checked cleanup, and both Gboard checks passed.
No screenshots or social mutations occurred.
Ordinary native inspection/navigation coverage passed; physical hour refresh and full-screen cover clearance remain uncredited.
The saved `audit.json` records the completed integrity and restoration audit.

The authorized mixed soak in session `70725` completed and was polled: failed on unchanged `be8a5dfb`.
Output: `soak-1795805891610359065`.
Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak.py --seconds 10800`.
Runner SHA256 remains `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`.
It verified 42 Reel, 30 Home, and 143 search advances before refusing a newly captured verified-creator label on the return to dedicated Reels.
Last progress was 5568.697 seconds, not exact failure duration.
All 45 recorded-commit source hashes, runner hash, 4,712 pin checks, cleanup, Gboard restoration, and initial-off engagement restoration passed; no mutation remains pending.
Home image capture, 69 opaque links, and three caption inspections received verified coverage.
Three SECURE captures were unavailable and 104 PNGs remain unreviewed.
The full-width-link target did not occur, and three-hour completion remains uncredited.
No phone run remains active.
Do not load saved screenshots into the conversation.
The verified-creator refusal has a separate public replay and repair in progress.
