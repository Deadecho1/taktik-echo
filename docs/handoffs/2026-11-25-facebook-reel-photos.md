# Native Photo cards in the dedicated Reels tab

Base: `68ae79a2`, the reviewed caption-target correction.
The exact Facebook pin remains `587.0.0.39.55` / `707414324`.
The repair is committed locally as `3814a571`; all 43 source hashes from both bounded checks match the commit.
Mixed run `soak-1795611151547931192` subsequently failed after 39 Reels and ten Home advances at a separate menu-row reflow boundary.
Its source hashes match, cleanup passed, Gboard was restored, and no mutation remains pending.
No Photo appeared and no three-hour credit is claimed.
The [menu and caption-evidence follow-up](2026-11-25-facebook-menu-rows-caption-evidence.md) also records invalid long-caption credit found during that run.

## Reproduction and diagnosis

Bounded run `caption-target-validation-1795608056690967014` refused startup with `Cannot verify dedicated Reels`.
Eight consecutive native samples show a full-size Photo ImageView, a named creator, native Reel action rail, and `New for you • 1 of 1`.
The video reader's `Reels tab details` and `Tap to show video controls` markers are absent.
The run's `replay_startup.py` reproduces that exact failure through public Browser and real Phone/backend with simulated transport.
Cleanup and Gboard restoration passed.

A fresh run reached supported video Reels and verified six caption expansions and seven advances before recovery encountered a second Photo card with a different creator.
That run, `caption-target-validation-1795608214083991567`, also refused after eight samples and completed cleanup and Gboard restoration.
The original alternatives were a distinct photo layout, a temporary loading placeholder, and incomplete accessibility data.
Two stable native sequences on separate sources establish a recurring layout outside the video reader's existing recognition path.
No photo browsing or inspection success is inferred from those failed runs.

## Scoped candidate

A pure layout reader preserves video recognition and separately recognizes the captured Photo surface, native pager ancestry, author/avatar ownership, scoped caption, one-item counter, and action rail.
The Photo and its anonymous native image child must retain matching geometry and valid ancestry.
Competing photo/video ownership, galleries, missing or ambiguous attribution/captions, hidden or foreign evidence, and unknown overlays remain untrusted.
The browser reports image media for the Photo layout, with identity separate from a video sharing the same author and caption.
Caption completeness stays unknown.
Photo-specific caption expansion remains unavailable until native behavior is evidenced; no hashtag or guessed expansion target is tapped.
Existing public version/account, source, paging, capture, and engagement guards remain in place.

Two anonymized fixtures preserve the native source hashes.
The first public regression run failed eight tests and passed sixteen before implementation.
The original raw startup replay now establishes the captured author.

The first combined Facebook suite passed 702 tests before the review follow-ups.
Independent review reproduced an ambiguous Photo/video combination falling back to video when Photo metadata was unsupported.
Four public regressions failed for gallery metadata, missing captions, duplicate Photos, and unknown geometry; a cropped-Photo variant exposed and removed a size-threshold gap.
A final Standards probe found reversed and zero-area numeric bounds being treated as absent.
Four additional public regressions failed before non-positive rectangles were classified as unknown geometry.
The final guard checks visible competing Photo evidence before metadata recognition and refuses malformed geometry.
All 62 final focused Photo/readiness checks pass, including 37 new Photo regressions.

Both final independent rechecks cleared the candidate after the numeric-geometry fix.
Standards independently passed 62 Photo/readiness tests and malformed/offscreen/hidden probes.
Specification independently passed the four new malformed-numeric public regressions and confirmed the remaining boundaries.
Both final builds verify 70 wheel and 74 source-distribution files.
All 205 fixture hashes, lint, format, repository layout, and whitespace checks pass.

Native run `reel-photo-validation-1795610007554532463` completed 33 video advances and 99 stationary observations over 480.355 seconds.
It encountered no Photo and correctly failed its explicit Photo/image evidence requirement.
All source hashes match the final candidate; cleanup and Gboard restoration passed without social mutations or screenshots.
This supplies bounded video regression evidence, not native Photo support.
Native run `reel-photo-entry-validation-1795610571601875971` then completed three recoveries and twelve advances over 172.219 seconds.
No Photo appeared, so it correctly failed its explicit eligibility requirement.
All source hashes match the candidate; 177 version checks, cleanup, and Gboard restoration passed without social mutations or screenshots.
The ordinary paging run passed 577 version checks.
Python 3.10 and Python 3.14 each pass 4,969 compatibility tests with six skips, in 743.95 and 644.15 seconds respectively.
All final automated gates pass; native Photo evidence remains pending.
The next three-hour mixed soak explicitly requires both verified advancement from a native dedicated-Reels Photo and a source-bound image capture there, in addition to every existing duration and coverage requirement.
Captured replay success and video-only native checks do not satisfy those Photo requirements.
Saved screenshots remain unreviewed; no images were opened during this follow-up.

The ignored mixed runner records its exact bytes and hash with each native run.
Review reproduced false Photo capture credit from a stale scheduled image operation after recovery onto video.
Fresh source-type checks and compatible native-media filtering now reject that stale opportunity while retaining ordinary Reel video capture.
Isolated runner probes cover dedicated-Reels Photo credit, no Photo credit for Home images/albums, stale video refusal, native media mismatch, and ordinary Reel/video capture.
The evaluator still requires every original category, both Photo categories, and at least 10,800 seconds.
These isolated checks are harness verification, not physical Photo evidence.
Both final independent runner rechecks cleared the corrected media-type filtering.
