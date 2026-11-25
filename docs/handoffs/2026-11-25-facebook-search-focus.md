# Facebook search-entry focus loss

Base: documentation checkpoint `02952098`, with production source matching `ec0857f1`.
The exact Facebook pin remains `587.0.0.39.55` / `707414324`.
The user authorized continuing the repair and validation cycle.

## Failed mixed run

Mixed run `soak-1795621817862922808` stopped during entry to search after 43 Reels and 28 Home advances.
Its last saved successful progress was 3,696.429 seconds; this is not the exact failure duration.
The error was `InteractionError: Text focus changed; nothing submitted.`
All 44 source hashes match the validated production source, all 3,130 app-info checks succeeded, cleanup passed, and Gboard was restored.
No social mutation remained pending.
There were no unavailable captures; 95 saved PNGs remain unreviewed.
No images were opened during this investigation.
Three-hour completion, search coverage, native Photo coverage, and long-caption coverage remain uncredited.

## Reproduction

The existing bounded public-browser probe `search-focus-probe-1795625724030591592` reproduced the same failure on the unchanged source.
The unique Search EditText was focused before and after clearing.
After one eight-character typing chunk, the field contained only `a`, its width changed from 882 to 761 pixels, and it was no longer focused.
The guard refused further text and submission.
All 44 source hashes match, cleanup passed, and Gboard was restored without social mutations or screenshots.

Run the captured public-browser and real Phone/backend replay with:

```sh
/tmp/facebook-py314/bin/python tests/smoke/facebook/search-focus-probe-1795625724030591592/replay_focus.py
```

It reproduces the exact focus error in under a second, after one chunk and with no submission.
It uses captured native field geometry and simulated keyboard transport; it does not establish the cause of the native focus change.

## Diagnostic and acceptance constraints

Ranked hypotheses are first-character field replacement, delayed keyboard binding/settling, and typing-helper interference.
Bounded probes preserve field ownership, focus, exact readback, version, deadline, cancellation, locking, and checked-cleanup guards.
Do not retry uncertain text submission or continue typing into an unfocused or ambiguous field.
A repair requires a regression at the public caller, separate Standards and Specification reviews, compatibility checks on Python 3.10 and 3.14, lint/format/layout/fixture checks, and source-to-wheel verification.
Bounded native query entry and replacement with exact readback, category selection, verified advancement, and cleanup must pass before the next three-hour mixed soak.
Publication and merge remain subsequent actions.

Diagnostic `search-focus-diagnostic-1795625880219353736` disabled simulated typos and reproduced the same one-character/focus-loss failure.
Three later reads remained unfocused, and Android reported the keyboard hidden with a changed field input connection.
Diagnostic `search-focus-diagnostic-1795625987526954055` added three seconds of settling before normal typing and reproduced the same failure.
Both checks passed cleanup and Gboard restoration without submissions, social mutations, or screenshots.
An early keyboard-selection diagnostic is next to isolate selection before the auto-focused Search screen opens.

Early keyboard selection in `search-focus-diagnostic-1795626069420616733` and skipping the empty-field clear in `search-focus-diagnostic-1795626162198022069` both reproduced the same loss.
Both restored Gboard and completed cleanup.
Android's captured `SoftInputShowHideHistory` attributes the hide request to the Facebook client after the first text change.
A prefix probe stopped before typing on an unrelated rejected Back acknowledgement; cleanup and keyboard restoration passed.
Its retry captured a non-prefix partial value during simulated typo correction and refused the diagnostic refocus.
The next diagnostic disables typos, checks an exact retained query prefix and native Search ownership, then appends one character after explicit focus verification without submitting.
No production typing or submission guard has been changed.

Diagnostic `search-focus-diagnostic-1795626457624948911` passed native query entry, replacement, and advancement on unchanged production source, with typos disabled.
Its conditional prefix-refocus path was never entered.
Both `astronomy` and `space science` retained focus and passed exact readback.
Cleanup and Gboard restoration passed.
This shows the native failure is intermittent or depends on app state; it does not establish which earlier hypothesis caused it.
A fresh unchanged original-path check with ordinary typing is next before deciding whether a production repair is justified.

The original-path recheck `search-focus-probe-1795626586103221531` lost its device connection before typing; its raw cleanup remains uncertain and keyboard restoration unverified.
Separate owned recovery `cleanup-recovery-1795626710741295272` passed eight fresh device samples, verified the original Gboard state, and completed checked Home cleanup.
An unchanged original-path retry follows that recovery.
Two maintained captured regressions now verify refusal without further typing or submission for both partial multi-character input and complete single-character input when focus is lost.
All 103 focused Search, reader/fixture, and shared Phone checks pass on Python 3.14; source code remains unchanged.

The unchanged original-path retry `search-focus-probe-1795626771410419837` passed Home-to-Search entry, replacement from `astronomy` to `space science`, exact readback, category selection, and verified advancement over 88.990 seconds.
All 44 source hashes match `ec0857f1`, all 56 version checks succeeded, cleanup passed, and Gboard was restored without social mutations or screenshots.
The focus failure remains an intermittent native refusal with an unresolved underlying cause; no production repair is claimed.
The captured regression now preserves the refusal rather than relaxing focus or readback checks.
All 103 focused checks pass on each of Python 3.10 and 3.14, including fixture integrity; lint, format, and whitespace checks pass.
The final fixture privacy correction replaces a system-notification recipient while preserving native-source hashes and geometry.
A new unchanged three-hour mixed soak follows final review; earlier failed results remain unchanged.
