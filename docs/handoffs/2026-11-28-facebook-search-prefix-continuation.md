# Facebook native Search prefix continuation diagnostic

Baseline production: `94711dd3efbf0a5666a6a35912c26f210f682deb`, documentation checkpoint `92dc6af62ac78c8ce4837674379be9dedcc1760e`.
The user authorized continued repair and native validation.
Preserve the unrelated X edit; publication and merge remain separate.
Do not load saved screenshots into the conversation.

## Fresh focus reproduction

After the completed [account-return foreground failure](2026-11-28-facebook-account-return-foreground.md), diagnostic session `93178` passed its first query/successor but failed replacement with `Text focus changed; nothing submitted.`
All 48 recorded-commit hashes, runner hash, 47 pin checks, cleanup, and Gboard passed; no foreground-loss branch executed.
The unchanged ordinary field probe session `32754` completed and was polled: failed with the same focus error.
Output: `search-focus-probe-1795865267703795976`.
All 48 recorded-commit/current hashes, saved runner hash, 21 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The runner retains SHA256 `54d59e3b3aa8ce1c8f7b06d0b2c8c6c027b5cdbee8f2c3f55adcd81b0331e791`.
Native field frames 003/004 show a focused empty Search before typing and unfocused `wastronom` after the requested eight-character `astronom` chunk.
The field width changed from 882 to 761 pixels.
The retained value is not an exact query prefix, so continuation is unjustified for this frame.
The fresh local `replay_focus.py` reproduced twice through public Browser and real Phone/backend, with one typing chunk and no submission.

## Exact-prefix diagnostic evidence

The previously reviewed `search_prefix_readiness_diagnostic.py`, SHA256 `3a53510ee25b6398edc9ad46d762b3ff16bc075373862f42902bd2c5c1385039`, was run unchanged in session `8555`.
The session completed and was polled: failed as designed after its diagnostic branch, with the original focus error.
Output: `search-prefix-readiness-1795865367664602792`.
All 48 recorded-commit/current source hashes, saved runner hash, 17 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
Simulated typos were disabled only in this diagnostic.
After the initial eight-character chunk, native text retained exactly `a` and lost focus.
One explicit guarded refocus was followed by three reads refusing a transient second Facebook window.
The fourth read resolved a unique focused field retaining exactly `a`.
One additional character produced focused `as`, retained through three further reads.
The original failure was then rethrown without submission or production acceptance credit.
This is the first captured native execution of the refocus/clearance/continuation branch.
It does not yet prove full-query completion or native submission.

## Next diagnostic

Candidate: `tests/smoke/facebook/search_prefix_completion_diagnostic.py`.
SHA256: `948836afadb3979b9813d8e2a8936a12558be24d16d2a159b10f40be764efc8f`.
Relative to the reviewed prefix diagnostic, it types the remaining fixed query suffix instead of one additional character after the same exact-prefix, focus, and ambiguity checks.
It requires the full expected focused text, then still rethrows the original failure without submission.
Ordinary successful query paths remain separate and all diagnostic output remains uncredited.
Locks, reservations, ownership deadline, cancellation, exact version/foreground checks, eight-read readiness, and keyboard restoration remain intact.
Both review axes cleared the unchanged suffix diagnostic.
All three suffix diagnostics completed and were polled without entering recovery.
Session `95945`, output `search-prefix-completion-1795865604261803169`: ordinary paths passed in 51.749 seconds with 47 pin checks.
Session `5995`, output `search-prefix-completion-1795865713248252698`: ordinary paths passed in 52.229 seconds with 49 pin checks.
Session `65217`, output `search-prefix-completion-1795865831215138712`: ordinary paths passed in 49.607 seconds with 50 pin checks.
Each passed all 48 recorded-commit/current source hashes, saved runner hash, checked cleanup, and both Gboard checks without screenshots or mutations.
They establish no full-suffix recovery or production acceptance credit.
No production correction is inferred from the diagnostic outcomes.

## Candidate correction

The captured one-character continuation supports a narrowly bounded candidate; native full-query recovery remains uncredited.
Shared `Phone.enter_text` adds explicit `expected_prefix` and `typos` options while preserving existing defaults.
Continuation requires a nonempty exact prefix and a scoped `TextField`, verifies retained text before preparation/tap and every remaining typing chunk, and never clears it.
After the single refocus, at most eight reads may wait for the missing/ambiguous-window condition; all other field errors refuse immediately.
Focus, foreground, geometry, scope, cancellation, deadline, and exact final readback remain mandatory.
Facebook Search opts out of simulated typos and attempts continuation only after the exact focus-loss refusal and a fresh native Search context with matching query prefix and a unique Clear text control.
It attempts recovery once, verifies native context/query and the exact app pin again before Enter, and never retries uncertain typing.
The unrelated X edit is preserved.
The shared package import ordering was corrected after lint exposed its existing ordering error.

Five new public regression cases failed before correction.
All 116 combined Phone/search checks now pass, including Unicode, changed prefixes/context, persistent ambiguity, repeated focus loss, lifecycle interruptions, and version drift before submission.
The raw `replay_prefix.py` passes for persistent native ambiguity with eight-read refusal and for a separately labelled synthetic full-query continuation.
Five anonymized native fixtures preserve the tree/geometry/non-text attributes and distinguish native one-character evidence from synthetic completion.
Both final production reviews and all complete compatibility/build gates passed.
No phone operation is active during candidate validation.

The first Standards review cleared the candidate; the Spec review found late focus/usability loss in the final native snapshot could still permit Enter.
Four new final-boundary cases failed before correction.
`Screen.query_input_ready` now uses the shared scoped-field resolver on the same native XML as the final context/query check; lost focus, malformed scope, clipping, disabled state, and overlays refuse Enter.
All 116 targeted checks and both raw replay modes pass on this correction.
The test moved to `tests/unit/social_media/facebook/services/browsing/test_search_input.py` to preserve the root-folder ceiling and mirror the production module.
All 302 fixture hashes and new source/tree/non-text comparisons pass; lint, formatting, and layout checks pass.
Both final review axes cleared the correction; Spec independently passed all five final-boundary refusals and three successful continuation cases.
Initial compatibility sessions `46454` and `44009` completed and were polled: collection failed because the relocated test basename matched an X test in an unqualified folder.
Two empty test-package markers fix collection without changing production; layout still passes.
Final compatibility sessions `54883` (Python 3.10) and `8343` (Python 3.14) completed and were polled: 5,491 passed and six skipped each, in 530.31 and 441.22 seconds respectively.
Sequential build session `34922` completed and was polled: each runtime verified 76 wheel and 80 source-distribution files.
Test files are excluded from the source distribution, so the test-package markers do not change the verified archives.
Gate logs: `tests/smoke/facebook/release-gates-search-prefix/`.
No phone operation is active during these gates.

Production correction committed as `2e247d6d05baba2de597b8d622c1fdd3dbd44b68`.
Ordinary native session `7279` completed and was polled: passed in 95.860 seconds before checked cleanup.
Output: `search-transition-validation-1795867692362362953`.
The unchanged reviewed runner verified Home-to-search and query replacement with exact `astronomy` and `space science` Reels queries, each followed by a verified successor.
All 49 recorded-commit/current source hashes, runner hash, 64 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The separate `search-input-audit.json` records two successful text-entry events and focused exact-query native snapshots before submission.
Neither query exercised prefix recovery, so native full-query recovery remains uncredited.
This ordinary native acceptance permits restarting the unchanged mixed soak; failed historical durations cannot be combined.
The runner SHA256 remains `2d1b609012cf289296604039f53ab6716c1b792f5bddd08b41ee14d1d4995fc9`.
