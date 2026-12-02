# Facebook Home toolbar movement recurrence

Recorded revision: `f49d6635c1bc77007c53978475e30c769a4ce78f`; production remains `8ff70361e09c6872d5c44affd41958717b4eb82b`.
The user authorized continued diagnosis, repair, bounded native checks, and the three-hour validation loop.
Preserve the unrelated X edit; publication and merge remain separate.
Never open screenshots or run concurrent phone operations.

## Failed soak and native evidence

Session `70154` completed and was polled: `Cannot verify movement toward the Home toolbar.`
Output: `soak-follow-exclusion-1795894267396891475`.
The last saved progress checkpoint was 1830.116 seconds after 42 Reel advances, not exact failure duration.
The run also verified 42 opaque links, caption expansion, comments, profile, video, and Save/Follow/Like restoration.
No mutation is pending.
All 50 recorded-commit/current hashes, runner hash, 1,814 pin checks, cleanup, and Gboard passed.
No screenshot was unavailable; all 56 PNGs remain unopened.
The public Home transition failed before account revalidation finished; no Home or three-hour credit is claimed.
No phone operation is active.

Full/minimal `replay_home_toolbar.py` reproduces twice through public Browser and real Phone/backend with simulated account startup and transport.
Native Reel frames 5031/5035 precede one Home tab tap, native feed frame 5039 precedes one downward gesture, and frame 5043 follows it.
The minimized version begins with 5035; the earlier Reel sample is unnecessary.
Both require the exact refusal, one tab tap, one gesture, and invalid browsing.

The first feed frame has overlapping card boundaries and several unexposed controls.
The first card's author and metadata move 243 pixels, while its card boundary moves 229 pixels.
The next card's author moves 285 pixels while its metadata and caption move 293 pixels.
These unequal native shifts correctly fail the existing movement guard.
No threshold or identity rule has been relaxed.
This resembles the earlier [Home toolbar return transient](2026-11-27-facebook-home-toolbar-return.md), whose short diagnostics did not capture the transient settling.

## Next diagnostic

Ranked hypotheses are initial feed settlement, lost matching movement evidence, or actual inconsistent movement/source change.
Native geometry supports the first and third explanations; no consistent displacement is currently evidenced.
Only one frame after the gesture exists, so the immediate no-input settlement remains unknown.

`home_return_settlement_probe.py` derives from the previously reviewed `home_return_advance_probe.py`.
It reproduces the thirty-minute public Reel/link prefix, with a maximum of 120 verified advances, before one guarded Home tap and eight read-only native samples.
No feed gesture, screenshot, social mutation, or production override occurs after the tap.
It retains canonical account startup, reservations, locks, pin/foreground guards, cancellation, a 1,980-second operation deadline inside 2,100-second ownership, checked cleanup, and Gboard restoration.
All diagnostic coverage remains uncredited regardless of completion.
Both review axes must clear the new runner before physical use.
No production change is proposed without further native evidence.

Both review axes cleared the diagnostic at SHA256 `a774fbd6308ce6a196220da6835eed5cada9d3358828e4ed9af263a116995b8d`.
Spec independently passed 22 extracted offline scenarios; Standards passed 16, including duration/advance bounds, stale source refusal, target guards, lifecycle interruption, uncertain input without retry, cleanup, and Gboard failures.
All three existing Home-return refusal regressions pass on unchanged production.
The reviewed diagnostic can now run; it never grants native correction or three-hour coverage credit.

## Timed diagnostic result and launch comparison

Session `50910` completed and was polled: 63 verified Reel advances and link/source returns, then one Home tap and eight read-only samples, in 1828.137 seconds.
Output: `home-return-settlement-probe-1795896530535550882`, recorded revision `ae3a45b657a92f37fa34f37e856f91627d519109`.
All 50 recorded/current hashes, runner hash, 1,741 pin checks, cleanup, and Gboard passed without screenshots or social mutations.
All eight post-tap samples were identical Home screens immediately; the transient was absent and receives no clearance or correction credit.
The only post-tap input was checked session cleanup to Android Home.

Comparing the native traces identified a causal-test difference: the failed public transition relaunched Facebook before selecting Home, while this diagnostic did not.
`home_return_launch_settlement_probe.py` preserves the same thirty-minute prefix, bounds, target checks, sampling, and cleanup, and adds one checked `launch` plus the production 0.5-second readiness wait before the existing Home-target samples.
This isolates relaunch as the next experimental variable; no production correction is proposed.
Both review axes must clear the new runner before physical use.

Both independent review axes cleared the launch variant at SHA256 `7fba9a04acd26353ed95a0799255b288a1a2de34e2dc28e2c959fd4d6663f1ce`.
Spec passed 32 extracted offline scenarios and Standards passed 23, including checked launch failure/uncertainty without retry, version/foreground refusal, cancellation/deadlines, target guards, and cleanup/Gboard failures.
Compilation and whitespace checks pass.
Three guarded pre-tap samples and extra version checks still differ from production timing; an absent transient cannot establish that relaunch has no effect.
The reviewed launch diagnostic is ready for physical execution with no acceptance credit.

## Launch diagnostic result and next mixed soak

Session `84635` completed and was polled: 64 verified Reel advances and link/source returns, checked relaunch, one Home tap, and eight read-only samples in 1824.944 seconds.
Output: `home-return-launch-settlement-probe-1795898701650002604`, recorded revision `04312d673f6ae08f89095d7e5683d3e8d37389ea`.
All 50 recorded/current source hashes, runner hash, 1,766 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
All eight post-tap screens were identical Home immediately, with a status-bar overlay above the feed viewport.
The only input after the Home tap was checked cleanup to Android Home.
The transient was absent and receives no correction or acceptance credit.
Extra guarded pre-tap samples remain a timing difference from production.

The next full soak uses `soak_home_settlement_diagnostic.py`, SHA256 `d60713c88c8a7c60bc05a6151d6b23df56acdb4bd6ab7f2032146a160e262564`.
Both reviews cleared: 19 Spec and 18 Standards extracted offline scenarios passed; compilation passed.
Compared with the previously reviewed `soak_follow_exclusion.py`, the only execution change is up to eight guarded read-only samples after the exact failed Home movement error, recorded separately under `after_home_movement_refusal` before the original error is re-raised.
There is no retry, gesture, recovery, or coverage credit in this diagnostic branch.
Existing rejected-Back sampling, uncertain Follow creator exclusion, every duration/coverage requirement, locks, reservations, version/foreground guards, cancellation, deadlines, cleanup, and keyboard restoration are unchanged.
Production remains `8ff70361`; no repair for the Home movement transient is claimed.
