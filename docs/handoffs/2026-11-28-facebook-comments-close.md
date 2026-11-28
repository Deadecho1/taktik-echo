# Facebook comments Close after rejected Back

Production revision: `ad09cd5c31777a0ee9eefa54ef5cd3e2b47c5a79`.
Documentation checkpoint: `3b0b415ba8333ba2fadefebe8983ca273ac74c0c`.
The user authorized the continuing repair and three-hour validation loop.
Preserve the unrelated X edit; publication and merge remain separate.
Do not load screenshots into the conversation or run concurrent phone operations.

## Completed soak

Session `10729` completed and was polled: failed.
Output: `soak-back-diagnostic-1795876068597583193`.
Runner SHA256: `1b07f6d13f0b7cc3ca832bf8b39086e9e352d5b62ac886a4744db9f2b528db63`.
Last saved progress was 246.588 seconds, not exact failure duration; no advance completed.
Save and Follow restored their original off states; no mutation remains pending.
All 49 recorded-commit/current source hashes, runner hash, 262 pin checks, checked cleanup, and both Gboard checks passed.
Two saved PNGs remain unopened.
No three-hour completion is claimed.

The failure followed successful comment scrolling, during the Android Back returning to the selected Reel.
Frames 739, 747, and 751 retain the original Reel, attributed comments, and scrolled comments respectively.
The Back result was UNCERTAIN with `press: Device rejected the operation.`
Eight guarded snapshots 756 through 791 then showed the same original Reel and unchanged Facebook process, without further navigation input before cleanup.
No retry or comment report credit occurred.

## Reproduction and diagnostic

Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak-back-diagnostic-1795876068597583193/replay_comments_exit.py`.
The public Browser and real Phone/backend replay reproduced twice with native pre/post-Back XML and simulated startup/transport.
The `--minimal` variant reproduced twice with scrolling removed.
Both variants reject uncertain applied or unapplied input, invalidate browsing, and grant no report credit.
The applied variant uses the captured post-rejection Reel; the replay does not establish the physical cause of rejection.

Ranked possibilities are rejected key acknowledgement after closure, dismissal timing, and separate app navigation.
The native comments sheet exposes a unique Close control at `[485,630,595,663]`.
The diagnostic tests this semantic control before any rejected input, preserving checked tap results and original-source verification.
It does not reinterpret or retry an uncertain operation.

Runner: `tests/smoke/facebook/comments_close_diagnostic.py`.
SHA256: `d00110bb0fe5097fd539ad5376e4a4195c49bd4d950cbe25d9b657d26bc50060`.
Both Standards and Spec reviews cleared the runner without findings.
Offline helper checks passed successful closure, missing/ambiguous controls, and applied/unapplied uncertain taps through the real Phone/backend.
Each of two cycles opens comments from the selected Reel, requires attributed comments, scrolls once, taps the fresh unique native Close, verifies the same occurrence/source, then advances.
Version, foreground, source, 480-second operations, 600-second ownership, locks/reservations, cancellation, checked cleanup, and both Gboard checks remain enforced.
No screenshots, social mutations, production overrides, or retries are used; coverage credit remains false.
Session `37990` completed and was polled: no eligible Close target, no credit.
Output: `comments-close-diagnostic-1795876570958166365`.
Native frames 73/77 show comments without any Close node, matching an already supported captured layout.
All 49 hashes, runner hash, 19 pin checks, cleanup, and Gboard passed without screenshots or mutations.
The updated runner seeks at most eight candidates within the same deadlines and requires two actual native Close exits with successors.
Entirely absent Close uses the existing checked Back return with no Close credit; a present but unusable or ambiguous Close refuses.
Updated SHA256: `78015c43df6e02b17181f68b43c09d958a863e3d79ac6adc0dda019ebd7edc71`.
Both reviews cleared the updated runner and all six offline helper checks passed.
Session `52879` completed and was polled: eight ordinary comment returns/successors, but no native Close target, in 144.076 seconds.
Output: `comments-close-diagnostic-1795876713228866344`.
All 49 hashes, runner hash, 190 pin checks, cleanup, and Gboard passed without screenshots or mutations.
No diagnostic or production Close credit is claimed.
A separate probe adds only a public author-profile visit and verified return before each comments candidate, matching the relevant predecessor in the failed soak.
Runner: `comments_close_profile_diagnostic.py`, SHA256 `7c6012a3f2060817c62e46a18efb4b21e0c76e3a99adc58998cb8abf040d06f0`.
Both reviews cleared the profile-preceded probe.
Session `89651` completed and was polled: eight profile/comment returns and successors, but no Close target, in 236.391 seconds.
Output: `comments-close-profile-diagnostic-1795876943268880334`.
All 49 hashes, runner hash, 316 pin checks, cleanup, and Gboard passed without screenshots or mutations.
Profile visits did not produce the target in this run; no exact native Close credit is claimed.
No phone operation is active.
A candidate correction is being implemented from the captured native Close-bearing sheet.
Four anonymized fixtures preserve tree, geometry and all non-text attributes.
Fourteen new regression cases failed before correction; the version refusal case passed.
The native Close outcome remains synthetic in replays until an eligible physical target is encountered.
The candidate must retain the existing checked Back path for the separately captured layout without Close, refuse lost/ambiguous Close controls, and distinguish header Close from authored comment text.

## Candidate correction and gates

The candidate rechecks the comments context and uses native Close when its short header at the native viewport top has been observed.
It preserves header evidence through scrolling and the final refresh; an absent, unusable, or ambiguous expected Close refuses without key fallback.
Authored Close text below the header is excluded, including when the actual exit disappears.
The separate captured layout without a Close header retains checked Android Back.
Both paths use the existing original-source observation check before report credit; uncertain taps are neither retried nor resolved.
Twenty-one new cases and all 60 related checks pass on the final correction.
Full and minimal raw replays pass twice with `--verify-close`, asserting one native tap, no Android Back, and the original occurrence.
The first targeted run found two older replay mappings still expected Back from Close-bearing sheets; their explicit transport mappings now reflect the new native exit.
Four fixtures preserve raw tree, geometry, and all non-text attributes; the manifest now has 308 entries.
Lint and formatting passed.
The first Standards review cleared the candidate; Spec found that initial clipping could avoid header detection and fall through to Back.
A new regression reproduced that fallback before correction.
Header presence now comes from native Button/header ancestry and header geometry independently of target usability; the Screen records that evidence separately from usable controls.
Initial clipped, disabled, hidden, and duplicate header variants all refuse without Back.
Both raw replay variants pass twice again; all 60 related tests pass.
Initial compatibility sessions `88257` and `34589` were interrupted and polled as superseded.
Initial sequential build session `6236` completed and was polled successfully, with 76 wheel/80 sdist files per runtime; it must be refreshed for the final source.
Final Spec and Standards rechecks cleared the corrected source without remaining findings.
Browsing inspection SHA256: `e0abed82dcb9bae08858223c6bc71217f1f31510ac62fc7dc2355650ca49c5f8`.
Final compatibility sessions `8224` (Python 3.10) and `33021` (Python 3.14) completed and were polled: 5,526 passed and six skipped each, in 574.04 and 482.54 seconds respectively.
Final sequential build/verification session `5909` completed and was polled: both runtimes verified 76 wheel and 80 sdist files.
All 308 fixture hashes, fixture provenance, lint, format, layout, and whitespace checks passed.
Logs: `tests/smoke/facebook/release-gates-comments-close/`.
Exact native Close acceptance remains uncredited until an eligible physical target is encountered.

All offline gates passed; commit the scoped correction, run the reviewed ordinary comments-return check, audit its native exit path, then restart a fresh 10,800-second soak.
Ordinary runner SHA256: `2dfc1e694bb45a214fbc7e4e9ed842496175b40ec10e884bfe7f54ee2e8d0d47`.

## Ordinary native acceptance

Correction committed as `87cc2949cdbf57f73b1ce16f4369d7b326dc5ee8`.
Session `82959` completed and was polled: passed in 45.576 seconds.
Output: `comments-return-validation-1795878490757718079`.
Both attributed-comment inspections, original-source returns, and two successors passed.
All 49 recorded-commit/current source hashes, runner hash, 73 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The separate `comments-exit-audit.json` confirms both layouts lacked a native Close header and used successful Android Back returns with original-source evidence.
Ordinary production acceptance is credited; exact native Close acceptance remains uncredited.
A fresh 10,800-second soak is next, preserving every coverage requirement and post-rejection diagnostic.
