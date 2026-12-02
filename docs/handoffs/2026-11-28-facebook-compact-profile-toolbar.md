# Compact native Facebook profile toolbar

Baseline: `2670d8a0b54a8c39c60de40025caf9f028c1c936`.
Committed correction: `7056c5a0c5930ac57a876ccee45d8e7e800af32a`.
The user authorized continuing the native validation and repair loop.
Publication and merge remain separate.
The unrelated X edit retains SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Do not load saved screenshots into the conversation.

## Native refusal

Plain-author validation session `60326` completed and was polled: failed.
Output: `plain-author-validation-1795852598437888945`.
After nine seeking advances, the runner found a plain native creator with unknown audience and verification.
Profile inspection then failed with `Native profile header does not match the selected author.`
The last successful progress checkpoint was 105.025 seconds, not exact failure duration.
All 46 recorded-commit source hashes, saved runner hash, 154 pin checks, checked cleanup, and Gboard restoration passed.
No screenshots or social mutations occurred.
The target creator was observed, but profile/link original-source return and successor coverage did not complete.
No complete target credit is granted.
The raw directory contains the completed `audit.json`.

Native source frame `read-00345-hierarchy.xml` and profile frame `read-00353-hierarchy.xml` reproduce the refusal twice through public Browser and real Phone/backend using `replay_profile.py` in that directory.
One native author-control tap opens the profile, whose compact toolbar contains the exact expected name.
The title is fully exposed and has no external cover.
The old profile reader returns no name because it recognizes button-based body headings, while this title is a non-clickable ViewGroup inside the native toolbar.
A synthetic probe that changes the title to the existing button/parent-label heading shape restores recognition without changing its text or geometry.

## Correction

The new pure `ui/profile_headers.py` reader recognizes the captured toolbar's Back, title, Search, and More profile settings structure.
It requires native ownership, enabled and visible ancestry, non-interactive title containers, a unique title, matching title text and content description, and the captured horizontal partition geometry.
The toolbar must occupy the native viewport width near its top.
Missing, hidden, disabled, foreign, duplicated, overlapping, or conflicting header evidence remains unavailable.
The existing body-heading path remains available, but a qualified toolbar and body heading must agree when both are present.
The existing exact selected-author comparison and original-source-return checks are unchanged.
Unknown profile URLs and stable identifiers remain unknown.
Relationship controls still require the original body/action-row evidence; this correction does not enable Follow from toolbar evidence.

Two anonymized native fixtures retain tree structure, geometry, and all non-text attributes while replacing creator, caption, biography, and notification text.
The manifest records their original source hashes.
Three public visit/return regression cases failed before the correction.
All 24 compact-header cases now pass, including native visit/return, wrong-profile refusal, contradictory headings, ownership failures, and biography lookalikes.
The combined header, inspection, and engagement selection passes 110 tests.
The original raw replay now passes.
Its source return uses simulated transport and does not establish physical return coverage.

## Gates and bounded native check

All 293 fixture hashes, lint, format, layout, and whitespace checks pass.
Python 3.10 session `5337` completed and was polled: 5,389 passed, six skipped in 501.45 seconds.
Python 3.14 session `83118` completed and was polled: 5,389 passed, six skipped in 417.52 seconds.
Sequential build session `41199` completed and was polled: 74 wheel and 78 source-distribution files verified per runtime.
Logs are under `tests/smoke/facebook/release-gates-profile-toolbar/`.
Both independent production reviews cleared without material findings.
Bounded native session `59859` completed and was polled: passed on the committed correction in 85.772 seconds before checked cleanup.
Output: `plain-author-validation-1795853827045661890`.
The run used the unchanged reviewed `plain_author_validation.py` at SHA256 `d35887efdd74145b10a2700c7908c24be366e45c887253e2918695a18a85a9ff`.
It verified Home-to-Reels, a plain native creator after two seeking advances, profile and opaque-link original-source returns, and one successor.
Unknown audience, verification, username, profile URL, and stable identifiers remained unknown.
All 47 recorded-commit and current source hashes, saved runner hash, 100 pin checks, checked cleanup, and both final Gboard checks passed.
No screenshots or social mutations occurred.
The saved `audit.json` identifies profile frame `read-00185-hierarchy.xml`: the compact toolbar matches the selected author, but a recognized body heading also exists.
This validates the combined-heading path; the exact toolbar-only native layout remains uncredited.
The user-directed mixed soak loop follows bounded native validation; historical failed runs retain their own results.
