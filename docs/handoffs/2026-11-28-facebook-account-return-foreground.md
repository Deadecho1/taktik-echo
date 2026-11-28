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

## Recurrence after Search and comments exit corrections

Documentation checkpoint: `d085281e3af13bf441b6f431b01712c9e6b9ce8f`; production correction: `87cc2949cdbf57f73b1ce16f4369d7b326dc5ee8`.
Session `2485` completed and was polled: failed with Facebook not foreground during account revalidation before Search.
Output: `soak-back-diagnostic-1795878646322446853`.
Last saved progress was 3680.039 seconds, not exact failure duration.
The run verified 38 Reel advances, 26 Home advances, 64 opaque links, eight caption checks, comments/profile, video, and a source-bound Home image.
Like, Save, and Follow restored their initial states; no mutation remains pending.
All 49 recorded-commit/current hashes, runner hash, 3,019 pin checks, checked cleanup, and both Gboard checks passed.
Two captures were unavailable under native SECURE policies; 88 PNGs remain unopened.
No three-hour or Search-transition completion is claimed.

Native Home frames 8809/8813/8817 led to own profile 8821 and Profile Settings 8825/8829/8833/8837.
Settings ran in `com.facebook.timeline.actionbar.ProfileDynamicActionBarOverflowActivity`, with unchanged Facebook process ID.
After three verified settings scrolls revealed the canonical account reference, Android Back succeeded and the next app read reported the Android launcher.
No further navigation input occurred before checked cleanup; no post-Back hierarchy establishes duration or cause of foreground loss.
The fresh public `replay_account_return.py` reproduced twice, and its `--minimal` variant reproduced twice with the already-scrolled settings frame.
Both preserve foreground refusal, invalid browsing, and no Search tap or query submission.

Ranked possibilities are activity-stack unwinding, transient foreground change, and app-driven navigation.
The captured settings screen retains a unique native Back at `[28,147,127,246]`.
The proposed `settings_native_back_diagnostic.py` tests that semantic control while keeping foreground checks strict.
SHA256: `d5566ab03ce38f5b6537842d3532ee5c391a2c7bde501fe96aa1ab5e11eabf74`.
It requires two canonical account checks, bounded verified settings scrolls, one native Back per visit, bounded own-profile return with display-name agreement, and stable Home.
The existing 480/600-second bounds, guards, ownership/reservations, cleanup, and Gboard checks remain intact.
No screenshots, social mutations, uncertain-input retries, production override, or acceptance credit are used.
Both Spec and Standards reviews cleared the runner.
Six offline helper cases passed through the real Phone/backend: successful return, missing Back, uncertain applied/unapplied tap, foreground loss, and canonical account mismatch.
Native diagnostic session `28018` completed and was polled: passed in 41.360 seconds.
Output: `settings-native-back-diagnostic-1795882641865447768`.
Both native Back taps returned to the matching own profile and stable Home: settings 85 to profile 89 to Home 105, then settings 137 to profile 141 to Home 157.
All 49 source hashes, runner hash, 32 pin checks, checked cleanup, and both Gboard checks passed.
No screenshots or social mutations occurred; diagnostic coverage remains false.

The separate `unavailable-expansion-audit.json` records a caption refusal before input.
The selected caption had an explicit More but competing native controls blocked expansion; no expanded-caption or exact full-width-collapse credit is claimed.
This expected refusal recovered explicitly and did not terminate the soak.

## Candidate settings-exit correction

The original 14 public-browser regressions produced 13 failures and one version-refusal pass.
Replacing Android Back with a checked native tap exposed a second failure: a transient own-profile return could reverse to Settings and make ordinary Home recovery send another Android Back.
The corrected return requires one unique usable native Back, a bounded own-profile observation, expected display-name agreement, and stable Home before committing account verification.
The profile-to-Home path refuses Settings or unrelated contexts before input and checks the profile name again on fresh snapshots.
Missing, disabled, clipped, or duplicate controls, uncertain applied/unapplied taps, timeout, reversal, identity mismatch, version drift, cancellation, deadline, and foreground loss invalidate browsing without retry.
Ordinary Home recovery for other callers remains unchanged.

Two anonymized native fixtures preserve tree structure, geometry, and non-text attributes.
Their pairing is synthetic because the failed soak supplied Settings and the successful diagnostic supplied the returned profile.
The shared replay transport now recognizes the explicit native Settings Back control.
The captured profile replay resolves Home from the interpreted native tab because offscreen descendants share its geometry.
The original raw reproduction is retained as `replay_account_return_historical.py`.
The new `--verify-native-exit` mode exercises public Home startup through the same account-return path using unchanged raw native XML.
It verifies one native Back and stable Home twice for both full and minimal variants; cross-run pairing remains synthetic and grants no physical acceptance.

The underlying cause or duration of the Android Back foreground loss is still unproven.
This correction follows the native control demonstrated by the diagnostic and retains strict foreground refusal.
Compatibility suites, both review axes, fixture checks, and release builds passed as recorded below.
Ordinary native acceptance and a fresh three-hour soak remain pending.

The added fresh-snapshot name-drift case brings the new settings suite to 15 tests.
The new startup tap exposed one incomplete hour-refresh replay mapping: its legitimate nested more button lacked the expansion transition.
The transport now accepts either the caption parent or its nested more button while still requiring exactly one tap and preserving bounded traversal checks.
All 54 settings/inspection targeted checks passed.
Both Spec and Standards reviews cleared production SHA256 `6f6dcf15f55a4274bc10090d1711e7a847f4aede2ce0a3dd6768a46cfe89796b` and the incremental replay correction without remaining findings.
All 310 fixture hashes and both new raw provenance hashes, lint, format, layout, and whitespace checks passed.
Superseded sessions `39100` and `85857` were interrupted and polled after the replay correction.
Final compatibility sessions `40236` (Python 3.10) and `86941` (Python 3.14) completed and were polled: 5,541 passed and six skipped each, in 579.22 and 487.41 seconds respectively.
Sequential build session `28208` completed and was polled: 76 wheel and 80 sdist source/asset files verified per runtime.
No phone operation is active.
The unchanged reviewed ordinary `search_exit_validation.py` runner will exercise five public canonical account checks, two exact Search queries/exits, and four Search/Reel successors.
Its runner SHA256 is `33aee207a92a136a0b7005822e00da69e666061ae31c16bb88005020a384deaf`.
The offline native-settings audit requires checked Back, matching own profile before Home input, and stable Home for each settings exit.
Logs: `tests/smoke/facebook/release-gates-settings-exit/`.

## Ordinary acceptance on the committed correction

Production correction: `06aa1e257e3ce762b3cfa685c237a6153d67f966`.
Ordinary acceptance session `32999` completed and was polled: passed in 162.415 seconds.
Output: `search-exit-validation-1795883824824840699`.
Both exact queries, two public Search exits, and four Search/Reel successors passed.
All 49 recorded-commit/current source hashes, unchanged runner hash, 112 pin checks, checked cleanup, and both Gboard checks passed.
No screenshot or social mutation occurred.

The native XML/event audit confirms five unique checked Settings Back taps, matching own-profile return before Home input, and stable Home afterward.
The settings/profile/final-Home frame triples were 37/41/61, 93/97/117, 193/197/217, 281/285/305, and 381/385/405.
Both native Search Back returns also passed their independent saved-evidence audit.
No Android Back was used in the five canonical Settings returns.
This supplies ordinary physical acceptance for the correction; the native cause of the prior Android Back foreground loss remains unknown.

A fresh 10,800-second mixed soak is next using the unchanged reviewed `soak_back_diagnostic.py`, SHA256 `1b07f6d13f0b7cc3ca832bf8b39086e9e352d5b62ac886a4744db9f2b528db63`.
Failed prior durations cannot contribute, and duration alone cannot satisfy coverage.
Exact comments Close acceptance and the existing named coverage gaps remain pending.
No phone operation is active at this checkpoint.
