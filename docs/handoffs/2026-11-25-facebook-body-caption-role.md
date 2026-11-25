# Facebook body caption role after header loss

Base: `d417b503`, completed empty feedback-slot repair.
The pinned app remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Home run `home-guard-validation-1795596375243183541` stopped after eleven verified advances with `Facebook browsing context was lost`.
Last successful progress was 249.198 seconds; this is not the failure duration.
Its audit confirms matching source hashes, 77 verified movements, fourteen anchor transfers, successful cleanup, and Gboard restoration.
No social mutation occurred; three screenshots remain unreviewed.

The run's `replay_motion.py` reproduces through public Browser/real Phone in four drags from raw frame 506 through frames 510, 514, 518, and 522.
The wrapped prompt remains correctly separated from authored text.
The source loses its author header before the successor is observable.
Its short caption and photo both move by 52 pixels, but native audience metadata also falls within the caption reader's 128-pixel proximity range.
Treating both labels as possible captions prevents the body module from carrying movement evidence.
Changing only that metadata's class in a diagnostic copy restores the body module and verified movement.
All fifteen previously recognized body-caption occurrences in the fixture corpus have the native interactive ViewGroup role; the competing metadata is noninteractive.

The candidate adds the explicit native clickable-role check to caption selection, retaining existing text, ownership, exposure, media/footer, geometry, and uniqueness requirements.
It changes neither the movement predicate nor gesture/attempt limits.
Five anonymized fixtures preserve the original replay sequence and raw-source hashes.
The initial regression command is `/tmp/facebook-py310/bin/python -m pytest -o addopts='' -q tests/unit/social_media/facebook/test_metadata_caption.py`.
It failed four tests and passed seven before the fix; an empty-caption refusal was subsequently added.
Authored metadata/feedback wording remains a caption when its native role matches, while an additional interactive candidate still makes the body ambiguous.
The original captured boundary must stop after twelve drags when its last frame repeats, with no invented successor or feedback tap.

The correction also exposes valid independent body anchors in the existing group-tray fixture, whose short native text is `....`.
The group-header refusal tests now check both facts separately: that body can still prove movement, while the damaged group module supplies none.
No group card, gesture surface, post attribution, or action is added.

All 180 focused checks pass, including twelve new regressions.
Independent Standards and Specification reviews cleared the repair with 85 and 180 focused tests respectively.
Extra probes confirmed that the short-caption body still requires both caption and photo anchors when group evidence is invalid.
Both builds verify 68 wheel and 72 source-distribution files byte-for-byte.
All 194 fixture hashes and the five new raw-source hashes match; lint, format, layout, and whitespace checks pass.
Python 3.10 and 3.14 each pass 4,869 compatibility tests with six skips, in 491.70 and 407.09 seconds respectively.
Fresh ten-minute native Home validation is next.
The three-hour mixed soak remains gated on successful bounded Home validation.
Publication, merge, consumer adoption, and screenshot review remain separate.

The repair is committed locally as `cfdeb1e4`.
Native Home run `home-guard-validation-1795597572503757627` passed with 26 verified advances over 604.133 seconds.
The audit confirms matching source hashes, 167 verified movements, 36 anchor transfers, successful cleanup, and Gboard restoration.
All 391 recorded version checks succeeded; recorded app metadata matches the exact pin.
No social mutation occurred, and six screenshots remain unreviewed.
The original failing post did not appear in this run, so the original occurrence retains replay-only repair evidence.
The ten-minute Home gate is complete; the authorized three-hour mixed soak is next.
