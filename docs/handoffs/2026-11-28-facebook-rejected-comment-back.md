# Facebook rejected Back during comment return

Production revision: `401ae3ab430bd0330f10dcea7f46af83b3cffdda`.
Documentation checkpoint: `0d3ca5e7320dbdf89d8dccf9b88e211eafda98dd`.
The user authorized the continuing native validation loop; publication and merge remain separate.
Preserve the unrelated X edit and do not load screenshots into the conversation.

## Completed soak

Session `9318` completed and was polled: failed.
Output: `soak-1795858929216093030`.
The public comment inspection opened the selected Reel's comments and completed one bounded scroll.
The native Back command returned false through the real transport, producing `InteractionError: press: Device rejected the operation.` with UNCERTAIN status.
No Back retry or comment-report/source-return credit occurred.
No post-Back native frame was captured, so whether the press took effect remains unknown.
The last saved progress checkpoint was 124.400 seconds, not exact failure duration.
No advance or link completed.
Save restored its initial off state; Follow was unavailable and no Follow mutation occurred.
No mutation remains pending.
All 48 recorded-commit/current source hashes, saved runner hash, 139 version checks, checked cleanup, and Gboard restoration passed.
One saved PNG remains unreviewed.
The saved `audit.json` records the completed audit.

## Reproduction and next check

`replay_rejected_back.py` in the raw output uses native source frame 416 and comment frames 424/428 through public Browser and real Phone/backend with synthetic account startup and transport.
It reproduced the exact refusal twice for both simulated applied and unapplied Back outcomes.
Both scenarios issue one comments tap, one scroll, and one rejected Back, grant no report, invalidate browsing, and perform checked cleanup.
This confirms the existing uncertainty guard; it does not establish a physical transport cause or post-Back state.
No production correction is claimed.

Candidate runner: `tests/smoke/facebook/comments_return_validation.py`.
SHA256: `2dfc1e694bb45a214fbc7e4e9ed842496175b40ec10e884bfe7f54ee2e8d0d47`.
It requires two native attributed-comment inspections, original-source returns, and two successors, with at most eight comments and one scroll per inspection.
It retains the reviewed 480-second operation deadline inside 600-second ownership, locks/reservations, pin checks, source/runner hashes, checked cleanup, and both final Gboard checks.
It uses no screenshots, social mutations, or production overrides.
Both runner review axes cleared the unchanged runner.
Bounded native session `26966` completed and was polled: failed with the same uncertain Back before any comment-return or successor credit.
Output: `comments-return-validation-1795859231158448286`.
All 48 recorded-commit/current source hashes, runner hash, 24 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The saved `audit.json` records this second native refusal.
The diagnostic candidate `comments_back_diagnostic.py`, SHA256 `b49636de5a27b14cfaa9849245fbfd8a2f9c4fc6b46ca41eed22566bb44a5c4f`, cleared both reviews.
Session `14529` completed and was polled: passed two comment returns and successors in 46.117 seconds without entering the rejection branch.
Output: `comments-back-diagnostic-1795859373189965528`.
All 48 hashes, runner hash, 73 pin checks, cleanup, and both Gboard checks passed without screenshots or mutations; coverage credit remains false.
The second diagnostic session `22113` completed and was polled: passed in 45.707 seconds without entering the rejection branch.
Output: `comments-back-diagnostic-1795859472250876772`; all 48 hashes, runner hash, 73 pin checks, cleanup, and Gboard passed without screenshots/mutations; no diagnostic or repair credit.
Ordinary session `87739` then completed and was polled: failed after a successful Back with `The selected Facebook occurrence changed outside navigation.`
Output: `comments-return-validation-1795859566531680496`; all 48 hashes, runner hash, 28 pin checks, cleanup, and both Gboard checks passed without screenshots/mutations.
The new raw `replay_return.py` reproduces twice: frame 89 exposes the original Reel, then frame 93 exposes no interpreted post.
A native inline comment preview shifts the author row above one passive ancestor at `[0,1877,948,2088]`; author bounds are `[155,1814,620,1862]`.
Expanding only that ancestor to `[0,1798,948,2088]` in a synthetic probe restores the exact source key; removing the preview alone does not.
The existing pending-author reader requires two adjacent equal clipping ancestors, while this native frame has one.
No production correction is claimed.
Both reviews cleared `reel_comment_geometry_probe.py` to read the current captured Reel geometry without input after launch.
Session `46044` completed and was polled: passed eight guarded snapshots after relaunch.
Output: `reel-comment-geometry-1795859822791663337`.
Probe SHA256: `d6be18424cd10485a1e772ef76f8f75dfca77f3ed218ffbc0a400425219dc23b`.
All 48 recorded-commit hashes, runner hash, 19 pin checks, checked cleanup, and both Gboard checks passed without screenshots, taps, gestures, or social mutations.
All eight post-relaunch samples exposed the same creator/caption and author row without the inline preview.
The relaunch prevents uninterrupted clearance or original-source-return credit.
The separate `comments_back_diagnostic.py` takes at most eight guarded snapshots after the exact rejected Back and before cleanup, then rethrows the original failure without coverage credit.
The single-parent correction and its acceptance limits are recorded in [single-parent readiness](2026-11-28-facebook-single-parent-readiness.md).
