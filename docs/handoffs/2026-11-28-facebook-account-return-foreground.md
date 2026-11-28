# Facebook account-return foreground loss

Production revision: `94711dd3efbf0a5666a6a35912c26f210f682deb`.
Documentation checkpoint: `92dc6af62ac78c8ce4837674379be9dedcc1760e`.
The user authorized continuing repair, bounded validation, and three-hour soak attempts.
Preserve the unrelated X edit; publication and merge remain separate.
Never load saved screenshots into the conversation.

## Completed soak and audit

Session `98571` completed and was polled: failed with `Facebook is not foreground.`
Output: `soak-1795861121493734843`.
The last saved progress checkpoint was 3699.317 seconds, not exact failure duration.
The run verified 42 Reel advances, 30 Home advances, 68 opaque links, four caption expansions, profile/comments, video, and a source-bound Home image capture.
Like, Save, and Follow restored their initial states; no mutation remains pending.
All 48 recorded-commit/current source hashes, unchanged runner hash, 3,071 version checks, checked cleanup, and both Gboard checks passed.
All 91 PNGs remain unopened.
There was no three-hour completion or search-transition credit.
Its duration cannot contribute to a later soak.

## Native evidence and reproduction

The failure occurred during account revalidation for the Home-to-search transition, before global Search opened.
Native Home frames `read-08940-hierarchy.xml` through `read-08948-hierarchy.xml` were followed by own profile `read-08952-hierarchy.xml`.
Profile Settings frames 8956, 8960, 8964, and 8968 preserve the three native scrolls leading to the canonical account reference.
The subsequent Back succeeded, but the next foreground read reported `com.google.android.apps.nexuslauncher`.
No post-Back hierarchy was captured before checked cleanup.
Whether foreground loss was brief or persistent remains unknown.

The local `replay_account_return.py` reproduced the exact refusal twice through public Browser and real Phone/backend with simulated transport.
It uses synthetic initial enrollment, unchanged native Home/profile/settings frames, the local enrolled account, the recorded three settings scrolls, one successful Back, and recorded launcher foreground.
Simulated taps bind to the native selected control bounds rather than hidden raw descendants.
The replay confirms invalid browsing, no Search tap or query submission, and no continued operation after foreground loss.
It establishes the refusal path, not a physical cause or clearance.
No production correction is claimed.

## Next bounded diagnostic

Runner: `tests/smoke/facebook/search_transition_validation.py`.
SHA256: `2d1b609012cf289296604039f53ab6716c1b792f5bddd08b41ee14d1d4995fc9`.
Normal mode requires Home-to-search, query replacement from `astronomy` to `space science`, exact query/Reels category, and one distinct successor for each query.
The optional `--diagnostic` mode takes at most eight guarded no-input foreground samples after the exact failure; hierarchy is read only while Facebook is foreground.
It rethrows the original failure and never grants diagnostic coverage credit.
Both modes preserve locks, reservations, canonical account verification, exact pin checks, 480/600-second deadlines, cancellation, source/runner hashes, checked cleanup, and both Gboard checks.
No screenshot, social mutation, recovery override, or production change is introduced.
Both Standards and Spec reviews cleared the unchanged runner.
Diagnostic session `93178` completed and was polled: failed during the second query with `Text focus changed; nothing submitted.`
Output: `search-account-return-diagnostic-1795865088625223518`.
The first exact query/category and successor passed in 45.923 seconds; no foreground-loss branch executed.
All 48 recorded-commit hashes, runner hash, 47 pin checks, checked cleanup, and both Gboard checks passed without screenshots or mutations.
No foreground-loss repair or diagnostic acceptance credit is granted.
The previously reviewed ordinary search-field probe is next to capture the recurrent focus loss without typing overrides.

The unavailable caption in this soak was audited separately in `unavailable-caption-audit.json`.
Frames 5243/5247/5251 show three non-URL native caption descendants and no unique full-width HTTPS link; the requested exact target was absent.
The existing unsupported refusal and explicit recovery received no caption-return credit.
The source-bound Home image crop was `[0,1370,1080,2186]`.
