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
