# Verified native Reel author correction

Baseline HEAD: `1a0d258e`; production: `be8a5dfb5fab0caffa2a39823886c530c4e6803b`.
Committed correction: `99a88b4f77e681168b3bed261cde2979d5f7e27a`.
The user requested a continuing validation/fix loop until validation is complete.
Publication and merge remain separate.
The unrelated X edit retains SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Do not load saved screenshots into the conversation.

## Completed mixed soak

Output: `soak-1795805891610359065`.
Session `70725` completed and was polled: failed on unchanged production `be8a5dfb`.
The run verified 42 Reel, 30 Home, and 143 search advances.
Last progress was 5568.697 seconds, not exact failure duration.
Returning from search to dedicated Reels failed with `Cannot verify dedicated Reels.`
The preceding Home transition and image capture passed, as did 69 opaque links and three caption inspections.
The image crop was `[0, 1996, 1080, 2274]`, a source-bound partial crop 278 pixels high.
No native full-width-link refusal or dedicated Reel Photo occurred.
Three SECURE screenshots were unavailable, and 104 saved PNGs remain unreviewed.

All 45 source hashes match the recorded commit, and the runner hash matches its saved copy.
All 4,712 pin checks passed.
Checked cleanup, Gboard restoration, and initial-off Save/Follow/Like restoration passed.
No mutation remains pending.
The completed integrity and lifecycle audit is saved as `audit.json` in the output directory.

## Reproduction and correction

The native Reel has a creator control ending in `, Verified. View profile`, with no privacy-setting label.
The previous reader recognized only `, Privacy setting ... . View profile`, so it exposed no post despite a valid native Reel surface.
The final eight native frames, 12101 through 12129, contain this layout.
There are two raw XML hashes across those frames, but the missing creator-role recognition persists.

`replay_reels_return.py` in the output directory reproduces the refusal twice through public Browser and real Phone/backend with synthetic account startup and all eight native frames.
One Reels-tab tap is followed by eight failed reads and invalid browsing.
Changing only the profile label to the already recognized privacy form restores one observable Reel in a synthetic probe.
This isolates creator-role recognition from media layout and readiness.

The correction shares native creator interpretation across video, Photo, clipped-author, and external-occlusion readers.
The new verified role requires a native profile button with a matching avatar sibling and the captured ownership geometry.
Caption lookalikes, missing or conflicting avatars, malformed roles, and unknown label forms remain unavailable.
Verification is exposed as `author_verified=True`; audience, username, author profile URL, and native identifiers remain unknown unless separately evidenced.
The captured role does not imply public audience or stable account identity.
Existing privacy-labelled creators retain their audience evidence.
Verified creators with clipped author geometry remain unsupported; the previously supported privacy-label clipping behavior remains unchanged.

Two anonymized native fixtures preserve structure, geometry, and non-text attributes while replacing creator, authored caption, and SystemUI notification text.
The original raw transition replay now passes.
The focused selection passes 148 tests, including six startup/transition seed cases and verified-role ownership, caption-spoofing, and overlay refusals.
Tests reside under `tests/unit/social_media/facebook/ui/` to match the production module and retain the repository file-count ceiling.
Fixture integrity, lint, formatting, layout, and whitespace pass.

## Automated gates and native recheck

Full Python 3.10 session `9908` completed and was polled: 5,342 passed, six skipped, 528.09 seconds.
Full Python 3.14 session `31731` completed and was polled: 5,342 passed, six skipped, 441.17 seconds.
Sequential build session `24743` completed and was polled: 73 wheel and 77 source-distribution files verified per runtime.
All 289 fixture hashes and repository checks passed.
Both final production reviews cleared without remaining material findings.
Bounded phone session `2069` completed and was polled on unchanged `99a88b4f`, output `verified-author-validation-1795816620869417299`: 36 advances without the target.
Last progress was 334.121 seconds; all 46 recorded-commit source hashes, runner hash, 493 pin checks, checked cleanup, and Gboard restoration passed.
No screenshots or social mutations occurred and no target credit was granted.
Session `27470` also completed and was polled on the same revision and runner, output `verified-author-validation-1795817016333896435`: 36 advances without the target.
Last progress was 350.014 seconds; all 46 recorded-commit source hashes, runner hash, 496 pin checks, cleanup, and Gboard restoration passed without screenshots or social mutations.
The three scans total 84 verified advances but no exact verified-creator native coverage.
No phone run is active.
Resume the user-directed mixed soak loop with the exact target still uncredited.
Logs are under ignored `tests/smoke/facebook/release-gates-verified-author/`.

The bounded runner is `tests/smoke/facebook/verified_author_validation.py`.
Original SHA256: `2ddb53046e9a74de32b06d90e9d5277b6edfbcd883e517c355a520e82771874b`.
It requires a native Home-to-Reels transition, a verified creator, profile/source return, link/source return, and one target successor.
It retains ownership, reservation, version, foreground, deadline, cancellation, checked cleanup, and both Gboard checks without screenshots or social mutations.
Both runner reviews cleared, including 27 Standards and 29 Spec operation/lifecycle scenarios.
Session `44463` completed and was polled on `99a88b4f`: twelve seeking advances without the target, so no target credit.
Output: `verified-author-validation-1795816218607109563`.
Last progress was 134.168 seconds; all 46 source hashes, runner hash, 186 pin checks, checked cleanup, and Gboard restoration passed without screenshots or social mutations.
The revised runner extends the seeking limit to 36 plus one target successor within the same 480-second operation and 600-second ownership limits.
Revised SHA256: `d61756acae34879cd262128cc9a2ef121d6627de327080c2838e4a7d4d9f4e6f`.
Spec cleared all 32 revised boundary, deadline, and lifecycle scenarios; Standards also cleared the revised runner hash.
Do not claim physical repaired-transition coverage from the captured replay or synthetic verified-Photo cases.

## Separate prepared image check

`image_coverage_validation.py` is ready at SHA256 `cd175defbf1acf2f5df196ce2081a2d0ddf98c67bbf3c62d481e6381deaa7315`.
Both review axes cleared after correcting a preflight-only crop check that could credit a later 19-pixel crop.
It now binds the actual captured crop to its eligible geometry and threshold before saving the image or granting durable coverage.
It has not run and carries no native coverage credit.
Home image coverage subsequently passed in the failed mixed soak; dedicated Reel Photo advancement/capture remains missing.
