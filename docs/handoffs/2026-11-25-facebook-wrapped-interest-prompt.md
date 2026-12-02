# Facebook wrapped interest prompt

Base: `270adf0a`, completed suggestion-traversal repair.
App pin: `com.facebook.katana` `587.0.0.39.55` / `707414324`.
Native run `home-guard-validation-1795590263731273288` passed eight advances, including Suggested Pages and People sections, then stopped with `Facebook browsing context was lost`.
Its source hashes match the committed production code; cleanup and Gboard restoration passed without social mutations.
The local continuation audit records 88 verified movements and four anchor transfers.
The run does not complete the ten-minute check, and no three-hour mixed soak has completed.

The run's `replay_prompt.py` reproduces the new failure through public Browser/real Phone in one drag from `read-00523-hierarchy.xml` to `read-00527-hierarchy.xml`.
The second frame adds the native `Are you interested in this post?` title to the selected post caption, changing its navigation/content identity and preventing movement proof.
Unlike the prior captured prompt, this layout uses wrapped clickable ViewGroups for Interested/Not interested and a nested Close button.
The current reader does not recognize that structure.

Changing only the two action roles to Button in a diagnostic copy restores equal caption/navigation identity and a verified 295-pixel movement.
The root cause is the reader's assumption that both feedback controls are Buttons.
Bounded probe `wrapped-prompt-1795590757184438418` captured the full wrapped prompt and a later observable successor in twelve frames, with cleanup/Gboard restoration and no social mutations.
Its two screenshots remain unreviewed; exploratory drags receive no production advancement credit.
Nine anonymized fixtures preserve the original failure pair and seven consecutive probe frames.

The candidate recognizes the native four-part prompt container, its title, nested Close Button, and ordered clickable Interested/Not interested ViewGroups.
Native ownership, enabled/visible nodes, containment, and relative control geometry are required.
Only text owned by that structure is excluded from authored captions; identical words outside it remain authored.
The original failure's one drag now preserves identity; repeating its last frame refuses at the unchanged successor limit after nine drags, without inventing a successor.
The separate public probe replay reaches its captured successor in five simulated drags without feedback taps or crossing feedback controls.
The first regression run had seven failures and one pass.
The combined focused suite passes 90 tests, including 41 wrapped-prompt regressions and malformed, foreign, hidden, disabled, duplicate, misplaced, and authored-lookalike cases.
Independent Standards and Specification reviews are clear, with 41 and 105 focused checks respectively and extra malformed-layout probes.
Both source-to-wheel builds verify 68 wheel files and 72 source-distribution files byte-for-byte.
Lint, formatting, fixture integrity, repository layout, and whitespace checks pass.
Python 3.10 and 3.14 each pass 4,774 compatibility tests with six skips, in 497.46 and 421.96 seconds respectively.
The next native runner will seek the original source through at most eight verified, control-excluding reverse drags, reverify the canonical account, and require the same source before starting ten minutes of Home browsing.

The reviewed repair is committed as `9f82eaf7`.
Targeted run `wrapped-prompt-validation-1795591606342832463` launched on a different Home source after native feed refresh.
One reverse movement was verified; the next gesture changed the first post and could not establish reverse continuity, so the diagnostic refused before public account startup or timed browsing.
Cleanup and Gboard restoration passed, with no social mutation.
The original source remains unavailable and receives no physical repair credit.
Fresh ordinary Home run `home-guard-validation-1795591722497459697` passed startup and two advances, then stopped on a separate [Suggested for you tray](2026-11-25-facebook-suggested-groups-tray.md).
Its source hashes match, cleanup and keyboard restoration passed, and one screenshot remains unreviewed.
That run does not complete the ten-minute gate or recapture the original wrapped prompt.
Keep recommendation text separate from authored captions only with native structure, roles, ancestry, and geometry evidence.
Authored lookalike wording must remain authored when that evidence is absent.
Preserve controls as touch exclusions, do not tap feedback, and do not change motion or attempt limits.
Add captured and synthetic regressions, complete both independent review axes and Python compatibility/build checks, then rerun ten-minute Home before the mixed soak.
