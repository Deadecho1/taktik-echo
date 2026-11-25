# Facebook metadata transport refusal during mixed soak

Run: `soak-1795598272583367544` on documentation checkpoint `2368acf9`, with production source identical to validated `cfdeb1e4`.
The pinned app remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.
The ten-minute Home gate had already passed with 26 advances over 604.133 seconds.
The mixed run stopped after 37 verified Reel advances; its last saved successful progress was 1,732.175 seconds, not the precise failure duration.
It did not reach the Home or search epochs or complete three hours.

The final package-list query returned `package:com.facebook.katana` without adbutils' `X4EXIT:` exit-status marker.
The ADB client raised `shell output invalid`; the public Phone preserved uncertainty and Facebook's version guard latched refusal.
There were 1,543 successful app-info checks before one uncertain app-info result.
The active dependency versions are adbutils `2.12.0` and uiautomator2 `3.3.3`.
uiautomator2 uses adbutils' legacy shell framing with an appended exit marker.
The evidence establishes a truncated transport response, but not why the marker was absent.
This is a transport failure with a correct guard refusal, not a demonstrated Facebook reader or metadata-parser defect.

The run's `replay_transport.py` reproduces the captured exception through public Browser/real Phone with simulated transport.
It verifies that Copy link receives no new touch, browsing is invalidated, and restoring healthy metadata cannot resume the refused session.
Session cleanup remains available.
Do not accept the partial package output, weaken the pin, retry a mutation, or silently resume the refused session.

All production source hashes match, cleanup succeeded, Gboard was restored, and no social mutation remained pending.
The run verified restored Save, Follow/Unfollow, and Like states, plus comments, profile return, caption expansion, opaque links, video capture, and Reel advancement.
One screenshot was unavailable with explicit native foreground `SECURE` policy evidence; XML and `protected-window-000.txt` were retained.
That limitation is separate from the later metadata failure and receives no screenshot credit.
Forty-nine saved PNGs remain unreviewed.
The Home-specific continuation audit checks hashes and cleanup but supplies no Reel movement count.

Next, run `tests/smoke/facebook/metadata_preflight.py` for fifty read-only app-info checks through a fresh owned Phone session under the existing reservation, locks, deadline, and cleanup harness.
If those checks confirm the exact build and cleanup succeeds, start a new mixed soak on the unchanged production source.
Keep this failed run and its incomplete coverage intact.
If truncation recurs, preserve its exact command, response, dependency versions, and public replay before diagnosing the transport further.
No production repair or repeated compatibility/build cycle is justified solely by this correctly rejected response.

Fresh preflight `metadata-preflight-1795600315386797349` passed all fifty explicit checks through the same backend, in addition to the capture context's initial guard check.
Every sample matches the exact build, source hashes match, and cleanup plus Gboard restoration passed without app launch, screenshots, or social mutations.
The missing-marker failure did not reproduce during that bounded probe; its underlying cause remains unknown.
A new mixed soak on the unchanged production source is next.
