# Facebook Reel caption taps entering hashtag Search

Base: `ac7f7e0f`, with production source matching the validated menu-readiness repair `39a701a5`.
Mixed run `soak-1795606967500216081` failed after one Reel advance during caption inspection.
Last saved successful progress was 369.070 seconds, not the exact failure duration.
The exact build remains `587.0.0.39.55` / `707414324` on Nir's Pixel 4a.
All source hashes match `39a701a5`, all 400 version checks succeeded, cleanup passed, and Gboard was restored.
Save, Follow, and Like were restored with no pending mutation.
Eleven saved PNGs remain unreviewed; no protected-capture failure occurred.
This run does not satisfy three hours.

## Reproduction and diagnosis

The local `replay_caption_link.py` uses public Browser and real Phone/backend with simulated native transport.
Raw source `read-01108-hierarchy.xml` supplies the selected Reel, and `read-01112-hierarchy.xml` supplies the resulting hashtag Search page.
With a deterministic seed, the public `read_more` call originally reproduced `Facebook browsing context was lost` in under one second with exactly one hashtag tap and no gesture.
The native tap at `(580, 2061)` fell within an embedded hashtag button at `(428, 2041, 730, 2087)`.
The chosen parent caption covered `(33, 2041, 904, 2087)` and contained two independently clickable hashtags.
Repeated pre-action frames preserve the same caption and link geometry.

The ranked hypotheses were missing nested-control exclusion, wrong caption identification, and layout movement before input.
Native ancestry confirms the caption parent and its nested hashtag controls; the unchanged geometry rules out movement in this capture.
A diagnostic exclusion-only replay prevented the hashtag tap but the shared touch planner refused the remaining narrow strip.
The safe behavior for this source is unavailable caption expansion before input.
No heuristic hash-prefix matching or Search-page recovery substitutes for correct target selection.

## Candidate

The pure reader retains caption input exclusions separately from text completeness and publication metadata.
All competing clickable native bounds in the current Facebook window are excluded, including unlabeled and narrow descendants and overlapping siblings outside the Reel card.
The known full-size leaf video-control surface is the only background exception.
Unknown target/control geometry prevents caption input.
The public operation uses fresh source geometry and the existing shared touch planner before input.
An unusable target returns unsupported without tapping; a usable target excludes competing controls during the single attempt.
No input retry, social mutation, or shared touch-margin relaxation is introduced.

The initial six public regressions failed four cases and passed two before the fix.
Synthetic link-width and expansion variants verify usable caption areas separately from physical coverage.
The exact captured replay now reports unavailable without a tap or gesture.
Final review, compatibility, and native outcomes are recorded below.

Both independent reviews reproduced a remaining case where a clickable sibling outside the Reel subtree overlapped the caption.
Two new public regressions failed before the correction, including an unlabeled outside-card control.
The exclusion scan now spans the native window, and its playback exception remains scoped to the selected Reel card.
The first bounded phone check, `caption-target-validation-1795607882385241411`, was cancelled before any caption result while that finding was addressed.
Its source hashes match that earlier candidate, cleanup passed, and Gboard was restored; it receives no repaired-caption validation credit.
The earlier full matrices and builds also predate the window-scope correction and cannot validate the final source.

Both final independent rechecks cleared the candidate with no remaining material findings.
Standards passed 52 focused tests; Specification passed 40 focused tests, the raw replay, and three additional boundary probes.
The combined focused suite passes 131 tests, both final distribution builds verify 69 wheel and 73 source-distribution files, and all 203 fixture hashes match.
Final compatibility and native outcomes are recorded below.

Final-candidate native run `caption-target-validation-1795608056690967014` refused before caption testing with `Cannot verify dedicated Reels`.
Eight native Reels samples expose a Photo card with no Reel-details or native video-control marker; its public `replay_startup.py` reproduces the same refusal.
Cleanup and Gboard restoration passed, with no caption result or social mutation.
This separate layout remains unsupported; one fresh owned startup will check whether it persists without relaxing the reader.

Fresh run `caption-target-validation-1795608214083991567` verified six caption expansions and seven Reel advances before recovery reached a second unsupported Photo card.
Last successful progress was 150.094 seconds; the four-minute bounded run remains failed.
Two unavailable captions, including one with no safe expansion target, caused no input and retained their native source.
The original failing source did not recur.
All source hashes match the final candidate, all 218 version checks succeeded, cleanup passed, and Gboard was restored without social mutations or screenshots.
These individual caption results remain separate from the failed run and do not establish Photo-card support.

The native XML audit confirms two of the six verified caption expansions had embedded controls, with usable free areas beside them.
Four other verified expansions had no competing caption controls.
Python 3.10 and Python 3.14 each passed 4,932 compatibility tests with six skips in 788.94 and 668.23 seconds respectively.
Lint, format, repository layout, fixture integrity, and whitespace checks passed.
The six native expansions and two verified no-input refusals validate the caption correction independently of the later failed Photo-card recovery.
A completed bounded browsing run and three-hour mixed soak remain outstanding while the Photo layout is investigated.
