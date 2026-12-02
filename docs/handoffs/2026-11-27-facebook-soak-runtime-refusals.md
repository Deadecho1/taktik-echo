# User-directed Facebook soak runtime refusals

Revision: `4bd226d703afaae02d578712a24fe116b0ee29f0`; production: `f8a69cdd44f75b2dedfb27607a599ac8aa80203d`.
Pin: `587.0.0.39.55` / `707414324`; device: Pixel 4a, `0A031JEC221805`.
The user explicitly requested running the three-hour soak before separately finding the full-width caption-link layout and handling it if encountered.
That execution order supersedes earlier handoff instructions to wait for separate bounded native acceptance.
All explicit duration, coverage, source-return, ownership, pin, foreground, deadline, cancellation, cleanup, and keyboard requirements remain unchanged.
Preserve the unrelated X edit, do not load screenshots, and keep publication and merge separate.
No phone, test, build, or review remains active.
No production or runner changes were made during these attempts.

## First attempt: notification transition

Output: `tests/smoke/facebook/soak-1795799919544599095`.
Session `91152` completed and was polled: failed.
Error: `The selected Facebook occurrence changed outside navigation.`
Two Reel advances passed; last successful progress was 400.377 seconds, not exact failure duration.
All 45 source hashes, runner hash, 423 pin checks, cleanup, and Gboard passed.
Save, Follow, and Like restored their original off states; no mutation remains pending.
Twelve PNGs remain unreviewed; no protected screenshot was unavailable.
No full-width-link layout or native Reel Photo coverage occurred.

`replay_occurrence.py` in the output directory reproduces the error twice through public Browser and real Phone/backend with synthetic startup and zero operation input.
Source frame 1147 is observable; frames 1151 through 1163 show a notification; frame 1167 adds an inert empty full-screen System UI window.
The Facebook window is byte-for-byte identical across frames 1147, 1151, 1163, and 1167.
Its serialized SHA256 is `daa3158d63ccbf958be93362636aafedfa9c58356df9b89a32c3c60c4cb4b851`.
The reader exposes no Reel under the full overlay, so the source guard refuses.
Removing only that overlay in a synthetic probe restores the same observable content key.
This diagnoses an unhandled notification transition; it does not prove the physical screen was unobscured or establish a production correction.

## Second attempt: caption-header age refresh

Output: `tests/smoke/facebook/soak-1795800549505697987`.
Session `71552` completed and was polled: failed.
Error: `Cannot verify native post text.`
Forty Reel advances, the Home transition, and seven Home advances passed.
Last successful progress was 2410.176 seconds, not exact failure duration.
All 45 source hashes, runner hash, 2,142 pin checks, cleanup, and Gboard passed.
Save, Follow, and Like restored their original off states; no mutation remains pending.
Verified coverage includes comments, profile/source return, opaque links, caption expansion, video capture, Home browsing, and source-bound Home image capture.
One native SECURE screenshot was unavailable; 65 PNGs remain unreviewed.
No full-width-link layout or native Reel Photo coverage occurred.

`replay_expansion.py` in the output directory reproduces the error twice through public Browser and real Phone/backend using native source frame 6058 and expanded frame 6062, with synthetic startup.
The only operation input is one native parent-caption tap; no traversal or collapse input occurs.
The source header changes from `13h•Shared with: Public` to `14h•Shared with: Public` during expansion.
Changing only the timestamp back in a synthetic probe restores expanded-source recognition.
This repeats the earlier `7h` to `8h` bounded-run refusal recorded in the full-width-caption-link handoff.
The source-continuity guard remains unchanged; no correction or successful return is claimed.

## Resume

Both attempts failed and must remain separate historical results.
There is no active session to poll.
The reviewed soak command remains `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak.py --seconds 10800` with escalated host/device access.
Runner SHA256 remains `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`.
The new failures have fast public replays and raw native evidence; use them before considering any production change.
Do not relax source checks, ignore an unknown overlay, claim caption-return success, or combine failed runtimes into three-hour credit.
The full-width-link case may be handled during a future mixed soak under the user's explicit ordering; separate bounded acquisition is no longer a prerequisite.
Milestone 7 remains incomplete, and publication and merge have not occurred.
