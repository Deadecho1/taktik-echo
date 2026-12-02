# Facebook Reel author geometry during a comment preview

Base: `463d40d8`, with production source matching `cfdeb1e4`.
The pinned build remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Mixed run `soak-1795600439002464381` stopped after 27 verified Reel advances with `The selected Facebook occurrence changed outside navigation`.
Cleanup succeeded, Gboard was restored, and no social mutation remained pending.
Last saved successful progress was 1,305.038 seconds; this is not the exact failure duration.
All recorded source hashes match `c6e41e3a`, and 1,211 version checks succeeded.
One protected native screenshot is unavailable and receives no capture credit; 38 PNGs remain unreviewed.
The failed run remains separate from later validation and does not satisfy three hours.

## Reproduction and cause

`/tmp/facebook-py310/bin/python tests/smoke/facebook/soak-1795600439002464381/replay_stationary.py` originally reproduced the exact failure in less than one second through the public Browser and real Phone/backend with simulated transport.
The minimal sequence is raw frame `read-03205-hierarchy.xml` followed by `read-03209-hierarchy.xml`, without a tap or gesture between observations.
A native comment preview shifts the author row upward by 96 pixels, while two anonymous ViewGroup ancestors retain their old bounds.
The standard ancestor-containment check correctly excludes the clipped author control, so the ordinary Reel reader returns no post.
Changing only the two stale parent bounds in a diagnostic copy restores the original content key.
Removing the comment preview or changing its text does not restore recognition; no overlay is present.
The cause is inconsistent native layout geometry, not a new source or comment attribution.

Read-only probe `reel-author-readiness-1795601908420280298` reopened the original Reel and recorded 24 fully exposed samples of the same content key.
It completed cleanup and Gboard restoration without social mutations, screenshots, or browsing success credit.
Because reopening preceded those samples, it does not prove the exact uninterrupted clipping transition cleared.

## Scoped repair

The reader recognizes the captured pair of stale anonymous wrappers only as pending source evidence.
The native author must be unique, enabled, visible, within the Reel and viewport, and surrounded by otherwise valid native ancestry.
A matching caption control, unchanged content identity, and unchanged Reel bounds bind the pending state to its source.
The clipped author supplies no control, observable-post credit, or permitted gesture.
Stationary observation, initial framing, and a paged successor may perform at most eight read-only samples to obtain fully exposed author geometry for that same source.
Changed identity, changed bounds, ambiguity, overlays, foreground loss, version drift, cancellation, and deadline expiry still refuse the operation.
The general ancestor-containment rule is unchanged.

Two anonymized native fixtures retain integrity and raw-source hashes.
The initial focused regression run failed seven tests and passed eight before the fix.
The raw replay now distinguishes persistent clipping, which refuses after eight samples, from an explicitly synthetic settling sequence, which retains the original occurrence without touch.
Neither result is claimed as a physical uninterrupted recovery.
Independent reviews, complete compatibility/build checks, and bounded native validation remain required before another mixed soak.

The final focused suite passes 91 checks, including 25 new readiness regressions.
Independent Standards and Specification reviews cleared the repair with 25 and 97 focused tests respectively, plus malformed-wrapper and public action/inspection refusal probes.
Both Python distribution builds verify 69 wheel files and 73 source-distribution files byte-for-byte.
All 196 fixture hashes and both new raw-source hashes match; lint, format, layout, and whitespace checks pass.
Python 3.10 and Python 3.14 each pass 4,894 compatibility tests with six skips, in 526.00 and 434.26 seconds respectively.
Bounded native run `reel-readiness-validation-1795602457203271634` passed 15 verified Reel advances and 60 stationary observations over 247.627 seconds.
All source hashes match, 301 version checks passed, cleanup succeeded, and Gboard was restored without social mutations or new screenshots.
Neither the original source nor the clipped layout recurred, so this establishes bounded browsing only; native settling remains unverified.

The completed repair is committed locally as `d34a8703`; the bounded native run's source hashes match that commit.
All automated and bounded native gates are complete before restarting the authorized three-hour mixed soak.
