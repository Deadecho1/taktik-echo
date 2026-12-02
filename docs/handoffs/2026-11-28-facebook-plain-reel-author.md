# Plain native Reel author correction

Baseline HEAD: `840a67ce9c06d7c4c286a704e1fec9d2544c0a39`.
Baseline production: `99a88b4f77e681168b3bed261cde2979d5f7e27a`.
Committed correction: `2670d8a0b54a8c39c60de40025caf9f028c1c936`.
The user requested a continuing native validation and repair loop.
Publication and merge remain separate.
Preserve the unrelated X edit with SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Do not load screenshots into the conversation.

## Captured failure

Mixed soak session `97941` completed and was polled: failed before timed browsing began.
Output: `soak-1795851656365480960`.
The error was `Cannot verify dedicated Reels.` during initial entry.
All 46 source hashes match the recorded commit; the saved runner hash matches the reviewed soak runner.
All 13 version checks, checked cleanup, and Gboard restoration passed.
No social mutation or screenshot occurred.
No duration or feature credit is granted.
The raw output contains the completed `audit.json`.

The native creator button ends in `. View profile`, without a privacy-setting or Verified marker.
Its native matching avatar and ownership geometry are present.
The eight final frames are `read-00065-hierarchy.xml` through `read-00093-hierarchy.xml`, at four-read intervals.
The public Browser and real Phone/backend replay `replay_reels_entry.py` reproduced the refusal twice after one Reels-tab tap and eight reads, with invalid browsing.
It uses synthetic account startup and captured native Reel frames.
Changing only the creator's native label, which appears in both text and content description, to either previously supported label form restores an observable Reel.
This isolates role recognition without changing layout, media, or ownership.

## Correction and regression

The shared native owner check now also accepts the evidenced plain-profile form.
The owner still requires a native button, a matching avatar sibling, and the captured geometry.
Audience, verification, username, profile URL, and native identifiers remain unknown unless separately evidenced.
Absence of a Verified marker does not establish `author_verified=False`.
Caption lookalikes, mismatched or duplicate ownership, disabled or hidden controls, and malformed labels remain unavailable.
Plain and verified creators with clipped author geometry remain unsupported.
No gallery-completeness or stable-account-identity claim follows from recognizing the active creator.

Two fixtures anonymize creator, caption, music, location, and notification text while preserving native structure, geometry, and all non-text attributes.
The manifest binds them to their original native source hashes.
Six public startup/transition cases failed before the correction.
All 50 author-role tests now pass, including unknown-field assertions, original-occurrence retention, successor verification, caption spoofing, and ownership refusals.
The original raw public replay now passes.
Both production review axes cleared without material findings.
Independent review also checked additional geometry refusals and fixture provenance.

## Release gates

All 291 fixture hashes, lint, format, repository layout, and whitespace checks pass.
Sequential build session `53438` completed and was polled: 73 wheel and 77 source-distribution files verified per runtime.
Python 3.10 session `90739` completed and was polled: 5,365 passed, six skipped in 556.76 seconds.
Python 3.14 session `84220` completed and was polled: 5,365 passed, six skipped in 459.50 seconds.
Logs are under `tests/smoke/facebook/release-gates-plain-author/`.
Bounded native session `60326` completed and was polled: failed after nine seeking advances when profile inspection could not read the compact native toolbar name.
The exact plain creator was observed, but profile/link/return coverage did not complete.
Last progress was 105.025 seconds; all 46 recorded-commit hashes, runner hash, 154 pin checks, cleanup, and Gboard restoration passed without screenshots or social mutations.
No complete target credit is granted.
Output: `plain-author-validation-1795852598437888945`.

The bounded native runner is `tests/smoke/facebook/plain_author_validation.py`.
SHA256: `d35887efdd74145b10a2700c7908c24be366e45c887253e2918695a18a85a9ff`.
It requires the exact plain creator, unknown metadata, profile and link returns to the original occurrence, and a verified successor.
It retains 36 seeking advances plus one successor, 480-second operation and 600-second ownership bounds, account/device locks, reservations, exact pin, foreground, cancellation, checked cleanup, and Gboard restoration.
It performs no screenshots or social mutations.
Both runner reviews cleared the exact hash without material findings.
The native profile failure is reproducible twice through `replay_profile.py` in its raw output; the compact-toolbar reader is the next correction.
