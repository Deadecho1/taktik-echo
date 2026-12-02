# Facebook Search exit rejected key acknowledgement

Production revision: `2e247d6d05baba2de597b8d622c1fdd3dbd44b68`.
Documentation checkpoint: `f4fbe293edaa14e414b928a6723db1caacc256b4`.
The user authorized the continuing repair and three-hour validation loop.
Preserve the unrelated X edit; publication and merge remain separate.
Do not load screenshots into the conversation or run concurrent phone operations.

## Completed diagnostic soak

Session `51504` completed and was polled: failed.
Output: `soak-back-diagnostic-1795868530321938157`.
Runner SHA256: `1b07f6d13f0b7cc3ca832bf8b39086e9e352d5b62ac886a4744db9f2b528db63`.
Last saved progress was 5555.499 seconds, not exact failure duration.
The run verified 39 Reel advances, 28 Home advances, 134 search advances, 66 opaque links, six caption checks, comments/profile visits, video, and a Home image crop.
Save, Like, and Follow restored their original off states; no mutation remains pending.
The first search query typed successfully without prefix recovery.
All 49 recorded-commit/current source hashes, runner hash, 4,592 pin checks, checked cleanup, and both Gboard checks passed.
One capture was unavailable with native SECURE evidence; 104 saved PNGs remain unopened.
No three-hour completion is claimed.

The unsupported caption collapse in frames 7257/7261/7265/7269 had three non-URL native descendants, including one full-width button, but no HTTPS target.
Its refusal and explicit recovery grant no exact full-width-link target credit.
The separate `unavailable-caption-audit.json` preserves the bounds and classification.

## New native evidence and reproduction

The failure occurred during search-to-Reels account revalidation.
Frame 11871 retains `astronomy` Reels results.
Successful Back inputs led to Search entry frames 11875 and 11879, followed by an UNCERTAIN Back with `press: Device rejected the operation.`
Before cleanup, the diagnostic captured eight guarded Home snapshots in frames 11884 through 11919 without further navigation input.
All eight show the same Home source in foreground Facebook.
The process ID remains unchanged across the final Search entry and Home samples.
This proves that Home was visible after rejection, without proving the physical cause of the acknowledgement mismatch.
No retry or transition credit occurred.

Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak-back-diagnostic-1795868530321938157/replay_search_exit.py`.
The public Browser and real Phone/backend replay reproduced twice with the native results, both entry frames, and captured Home; startup and transport are simulated.
The `--minimal` variant reproduced twice using only the final Search entry and Home transition.
Both variants preserve the uncertain result, invalidate browsing, and make no further navigation input.

The ranked diagnostic explanations are a rejected key acknowledgement after exit, keyboard-dismissal timing, and separate app navigation to Home.
The native Search entry has a unique visible Back control at `[28,147,127,246]` in both captured entry states.
The next probe tests that semantic control as the primary Search-entry exit, preserving checked tap results rather than resolving or retrying an uncertain key.

## Bounded native control probe

Candidate runner: `tests/smoke/facebook/search_native_back_diagnostic.py`.
SHA256: `550c597a8bf533947941525e7ea53de8f1cc675711a0e5d0bca20a1ec7770100`.
Each of two queries requires public search entry and a successor, a bounded exit through the native Search-entry Back control, public account-reverified Reels startup, and a Reel successor.
The exit helper permits at most eight checked steps through search results, then one native Back tap and a no-input Home wait.
Unknown context, ambiguous control, uncertain input, version/foreground drift, cancellation, or deadline stops the probe.
The 480-second operation deadline, 600-second ownership, locks, reservations, source/runner hashes, checked cleanup, and both Gboard checks remain intact.
No screenshots, social mutations, retries of uncertain input, or production overrides are used.
All production coverage credit remains false.
Standards: no findings; Spec: no findings, both at the recorded runner SHA256.
Independent offline helper checks verified input bounds, uncertain key/tap refusal, missing controls, persistent results, guard interruption, and failed Home return.
Session `33898` completed and was polled: passed in 174.753 seconds.
Output: `search-native-back-diagnostic-1795874463225736931`.
Both `astronomy` and `space science` searches, two native Back exits to Home, fresh account verification, and four search/Reel successors passed.
Exit traces are 157/161/165 and 345/349/353: Search results, Search entry with one native tap, then Home.
All 49 recorded-commit/current source hashes, runner hash, 116 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The probe establishes native control effectiveness; production acceptance remains separate.

## Candidate correction

The Home-return path now handles Search entry through one unique native Back tap, followed by at most eight no-input reads requiring Home.
Account revalidation and stable Home checks then proceed unchanged.
No missing-control fallback, uncertain-input resolution, or retry is introduced.
Results and other contexts retain their existing navigation paths.
This is scoped to Search entry; historical uncertain comment returns and unrelated foreground loss remain unresolved.

Two native fixtures preserve the captured keyboard-visible focused entry and unfocused entry, with names, clocks, and notifications anonymized.
All tree/non-text attributes are unchanged and raw/fixture hashes are recorded; the manifest now has 304 fixtures.
Twelve regression cases failed before correction and the version refusal remained passing.
All thirteen new cases and 48 related checks now pass, covering missing/disabled/clipped/duplicate controls, applied/unapplied uncertain taps, persistent non-Home results, version drift, cancellation, deadline, and foreground loss.
The first candidate test run stopped because its cancellation assertion caught the wrong base class; the assertion now expects `InteractionCancelled`/`SessionExpired` explicitly.
Both full and minimal raw replays pass twice with `--verify-native-back`, checking one native tap, no rejected key, fresh account verification, and dedicated Reels.
All offline release gates and ordinary native acceptance passed before the soak restart.
The initial Standards review cleared the candidate; Spec found transient Home followed by Search could trigger a second Back tap during settlement.
The added public regression reproduced that second tap before correction.
Home settlement now refuses any context reversal after the native exit, without further input.
All fourteen new cases, 49 related checks, and both raw replay variants pass on this correction.
Final Spec review cleared the correction; navigation SHA256 is `67f3cbc6ac2d4a97f291b1af3da2f0b38fb6c427c52e0f90b43cdb5291a0fe2f`.
Initial full-suite sessions `83950` and `19470` were interrupted and completed as superseded before validation of this correction.
Build session `40349` completed and was polled successfully on the earlier candidate; the final builds below supersede it.
Final compatibility sessions `79076` (Python 3.10) and `75767` (Python 3.14) completed and were polled: 5,505 passed and six skipped each, in 584.01 and 467.64 seconds respectively.
Refreshed sequential build session `55119` completed and was polled: both runtimes verified 76 wheel and 80 source-distribution files.
All 304 fixture hashes, raw-to-fixture provenance, lint, format, layout, and whitespace checks passed.
Logs are under `tests/smoke/facebook/release-gates-search-exit/`.
The ordinary `search_exit_validation.py` runner, SHA256 `33aee207a92a136a0b7005822e00da69e666061ae31c16bb88005020a384deaf`, cleared both Spec and Standards reviews.
After two rate-limited Standards recheck attempts, the fresh scoped Standards review cleared the final production correction and runner without findings.
It replaces direct diagnostic exit calls with public search-to-Reels transitions and requires two exact queries, two public exits, and four successors before checked cleanup/Gboard credit.
No phone operation is active.

## Ordinary production acceptance

Production correction: `ad09cd5c31777a0ee9eefa54ef5cd3e2b47c5a79`.
Session `71174` completed and was polled: passed in 162.968 seconds.
Output: `search-exit-validation-1795875818165923271`.
The reviewed ordinary runner verified both exact queries, two public Search-to-Reels exits with fresh account checks, and four search/Reel successors.
All 49 recorded-commit/current source hashes, runner hash, 111 pin checks, checked cleanup, and both Gboard checks passed.
No screenshots or social mutations occurred.
The separate `native-search-exit-audit.json` pairs each native Search-entry hierarchy with its unique Back target and successful tap.
The first tap follows frame 165 and precedes Home frames 169/173/177; the second follows frame 345 and precedes Home frames 349/353/357.
Neither sequence contains navigation input between the native exit and stable Home observations.
Ordinary production acceptance is credited for these Search-entry exits, independently of the earlier diagnostic probe.
A fresh 10,800-second mixed soak is next; previous failed durations cannot combine.
