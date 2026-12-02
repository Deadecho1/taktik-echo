# Facebook clipped empty feedback slots

Base: `e8e4015d`, completed two-part wrapped-prompt repair.
The pinned app remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Native Home run `home-guard-validation-1795594843356843194` stopped after nineteen verified advances with `Facebook browsing context was lost`.
Last successful progress was at 435.279 seconds; this is not the failure duration.
The audit confirms matching production hashes, 123 verified movements, 25 anchor transfers, successful cleanup, and Gboard restoration.
No social mutation occurred; four screenshots remain unreviewed.
The earlier failing post was not observed during this run, so it does not establish physical traversal of that original occurrence.

The run's `replay_motion.py` reproduces through public Browser/real Phone in one drag from raw frame 801 to 805.
The native prompt exposes its title and Close button plus two empty nested ViewGroup slots at the feed's lower boundary.
Neither feedback button has appeared yet.
The existing four-part recognizer requires both buttons and adds the prompt title to the source's navigation identity when they are absent.
Removing only the title in a diagnostic copy restores identity and a verified 340-pixel movement.
This is another captured reader-layout defect; movement and traversal limits remain unchanged.

Two anonymized native fixtures retain this failure pair and their source hashes.
The focused prompt regression command is `/tmp/facebook-py310/bin/python -m pytest -o addopts='' -q tests/unit/social_media/facebook/test_wrapped_prompt.py`.
Before the correction it reports two failures and 104 passes, including the original public caller failure.
The candidate recognizes the empty slots only with the validated native title/Close header and existing ownership, enabled-state, exposure, and containment checks.
Each slot must contain exactly one empty noninteractive ViewGroup leaf with matching bounds.
Both slots must align below the title and Close control, remain separated horizontally, and end at the enclosing native RecyclerView's bottom boundary with the module.
The two-part clipped header and full three-button prompt keep their existing checks.
Repeated final frames must still stop at the existing advance limit without successor, completeness, or feedback credit.

The candidate passes 168 combined prompt/Home-module/group checks, including 106 prompt tests and 39 new regressions.
Independent Standards and Specification reviews cleared the candidate with 106 and 168 focused checks respectively, plus malformed-slot/scroller probes.
Both source-to-wheel builds verify 68 wheel and 72 source-distribution files byte-for-byte.
All 189 fixture hashes and the two new raw-source hashes match; lint, format, repository layout, and whitespace checks pass.
Python 3.10 and 3.14 each pass 4,857 compatibility tests with six skips, in 486.52 and 407.14 seconds respectively.
Fresh ten-minute native Home validation is next.
Only after the Home gate passes, start the authorized three-hour mixed soak with feature coverage evaluation.
Preserve failure evidence and public replays if a further stop occurs.
Publication, merge, consumer adoption, and screenshot review remain separate.

The repair was committed locally as `d417b503`.
Run `home-guard-validation-1795596375243183541` completed eleven advances before the separate [body-caption role defect](2026-11-25-facebook-body-caption-role.md) lost context after header clipping.
Last successful progress was 249.198 seconds; source hashes, cleanup, and keyboard restoration pass.
The ten-minute gate remains incomplete.
