# Reddit platform checklist

This file holds the current state of the [Reddit plan](reddit-plan.md), one section per milestone.
History stays in git and in the pull requests.

Each item has one status.

| Status | Meaning |
| --- | --- |
| `pending` | No test exists yet. |
| `test written` | A test exists and fails because the behavior is missing. |
| `passing` | The test passes on Python 3.10 and 3.14. |
| `validated on device` | A physical run on the pinned build showed the behavior. |
| `not encountered` | The search budget ran out; replay evidence only. |

A box is ticked in the commit that brings the item to its final status for the milestone.

## Milestone 0a: `PlatformBrowser` base class

This milestone has no device behavior, so `passing` is its final status.

Tests:

- `tests/unit/shared/test_platform_browser.py`
- `tests/unit/social_media/instagram/services/browsing/test_instagram_browser_contract.py`
- `tests/unit/social_media/tiktok/services/browsing/test_tiktok_browser_contract.py`

### Base class

- [x] `passing` A browser that lacks `start`, `transition`, `observe`, `act` or `advance` cannot be built.
- [x] `passing` Enabled workflows are kept as a set.
- [x] `passing` An empty workflow set, or a workflow outside the registry, is refused with the platform's message.
- [x] `passing` `connect` opens the phone and enables the requested workflows.
- [x] `passing` `connect` refuses unavailable workflows before it opens the phone.
- [x] `passing` An action on the observed post runs.
- [x] `passing` An action outside the registry is unsupported and is not performed.
- [x] `passing` An action on another post is discarded with the platform's error.
- [x] `passing` A discarded action leaves browsing usable.
- [x] `passing` An earlier decision applies once its post is back on screen.
- [x] `passing` The expanded-caption allowance reaches the platform comparison.

### Instagram adopts the base class

New behavior:

- [x] `passing` `Instagram` is a `PlatformBrowser`.
- [x] `passing` An action outside the registry is refused before the screen is read, with its message and status unchanged.
- [x] `passing` An action outside the registry leaves an open caption open.

Behavior that did not change (these tests passed before and after):

- [x] `passing` Like taps the observed post once and is confirmed.
- [x] `passing` Like on an already liked post sends nothing.
- [x] `passing` An earlier decision applies once its post is back on screen.
- [x] `passing` An action on another post is discarded without input.
- [x] `passing` A discarded action leaves browsing usable.
- [x] `passing` `skip` and `watch` return without reading the screen.
- [x] `passing` A disabled workflow is refused at `transition`.
- [x] `passing` No workflow is needed to build the browser.
- [x] `passing` Workflows outside the registry are not checked at construction.
- [x] `passing` `connect` opens the phone with the requested workflows.

### TikTok adopts the base class

New behavior:

- [x] `passing` `TikTok` is a `PlatformBrowser`.
- [x] `passing` An action outside the registry is refused before the screen is read, with its message and status unchanged.
- [x] `passing` `connect` refuses unavailable workflows before it opens the phone.

Behavior that did not change (these tests passed before and after):

- [x] `passing` An action on the observed post passes the guard.
- [x] `passing` An earlier decision applies once its post is back on screen.
- [x] `passing` An action on another post is discarded without input.
- [x] `passing` A discarded action leaves browsing usable.
- [x] `passing` An excluded observation authorizes no action.
- [x] `passing` A disabled workflow is refused at `transition`.
- [x] `passing` No workflow is needed to build the browser.
- [x] `passing` A workflow outside the registry is refused at construction.

### Known gaps left as they are

These exist today and are outside this milestone.

- The registry lists `inspect` and `read_more` for Instagram and TikTok, but `act` refuses both; `read_more` is only reachable as its own method.
- `Instagram.act` returns `None` where the other browsers return an `ActionResult`.
- The TikTok captures are French, and the browser reads engagement state from English labels only, so no completed TikTok like is covered.

## Milestone 0b: X content comparison

`XBrowser` adopts `PlatformBrowser`.
An action is gated by the content of the post on screen, and no longer by the occurrence in its identity.
The `identity` string keeps its format.

Tests:

- `tests/unit/social_media/x/services/browsing/test_engagement.py`
- `tests/unit/social_media/x/services/browsing/test_expansion.py`
- `tests/unit/social_media/x/services/browsing/test_links.py`
- `tests/unit/social_media/x/services/browsing/test_inspection_visits.py`
- `tests/unit/scripts/eval/test_x_link_validation.py`
- `tests/unit/scripts/eval/test_x_media_validation.py`

### New behavior

- [x] `passing` `XBrowser` is a `PlatformBrowser`.
- [x] `passing` A decision from an earlier occurrence applies to the same content.
- [x] `passing` A decision about another post, or for another platform, is discarded and browsing stays valid.
- [x] `passing` After an action advanced the feed, the old decision is discarded and browsing stays valid.
- [x] `passing` After `resume()`, the decision made before the refusal is still usable.
- [x] `passing` `observe(previous=...)` compares content, and a mismatch leaves browsing valid.
- [x] `passing` `read_more` for another post is discarded before any input.
- [x] `passing` `copy_link` for another post is discarded before Share opens.
- [x] `passing` `copy_link` works for a decision from an earlier occurrence.
- [x] `passing` `visit_profile` for another post is discarded and browsing stays valid.
- [x] `passing` The media check of the evaluation script is not selected for another post, and browsing stays valid.
- [x] `passing` The link check of the evaluation script discards a decision about another post.

### Behavior that must not change (these tests pass before and after)

- [x] `passing` The observation made before `read_more` still names the expanded post.
- [x] `passing` An action outside the registry is unsupported and not attempted.
- [x] `passing` No workflow, or one outside the registry, is refused.
- [x] `passing` `connect` refuses unavailable workflows before it opens the phone.
- [x] `passing` Every other X test, unedited.

### Device run

The run is `scripts/eval/guard_validation.py`, covered by `tests/unit/scripts/eval/test_guard_validation.py`.
It ran on a Galaxy A06 (SM-A065F), Android 16, 720 x 1600, X `12.42.0-prod.01`, search workflow.
Screenshots and the run log are local, under `tests/smoke/reddit-plan/0b-x-guard/run-06/`; runs 01 to 10 are kept next to it, failed ones included.

- [x] `validated on device` Start verifies the account and opens the search results.
- [x] `validated on device` After `recover()`, the decision made before it likes the same post once.
- [x] `validated on device` The Like is removed again and the post shows no Like.
- [x] `validated on device` After `advance()`, a decision about the earlier post is discarded, no Like appears, and browsing stays valid.
- [x] `validated on device` A decision about the selected post still runs.
- [x] `validated on device` The session closes clean and the phone gets its own keyboard back.

### Documents updated

- `docs/verified-browsing.md` and `docs/x-operations.md` state the content comparison rule.

### Known limit accepted with this guard

Two posts with the same author and text have the same content key, so a decision about one applies to the other.

### Found on the device, outside this milestone

Each has its own issue and a fix in progress in its own pull request.

- #32: X search taps the query field before Taktik Keyboard is selected, so on a phone whose own keyboard is active the start is refused.
  The run selects Taktik Keyboard before the session.
- #33: X cannot frame its first post when the app resumes in the middle of Home with a collapsed top bar on this screen size.
  The run can start from a freshly started app (`--fresh-app`).
- #34: An advance after recovery was refused once as ambiguous, over tall media posts (run 07).
- #35: A search start was refused once while the results page was still blank (run 10).

The Top results change order between a search and its repeat.
When the observed post is not found again after recovery, the run ends as `incomplete`: every step passed, but only the discard path was shown (runs 05 and 08).
Run 06 found the post again and shows the accepted path.

## Milestone 0c: Facebook content comparison

`FacebookBrowser` adopts `PlatformBrowser`.
An action is gated by the content of the post on screen, and no longer by the occurrence in its identity.
The `identity` string keeps its format.

Tests:

- `tests/unit/social_media/facebook/services/browsing/test_content_guard.py` (new)
- `tests/unit/social_media/facebook/services/browsing/test_lifecycle.py`
- `tests/unit/social_media/facebook/services/browsing/test_recovery_context.py`
- `tests/unit/social_media/facebook/services/browsing/test_resume.py`
- `tests/unit/social_media/facebook/services/browsing/test_detail_close.py`
- `tests/unit/social_media/facebook/test_caption_columns.py`
- `tests/unit/social_media/facebook/test_inline_media_return.py`
- `tests/unit/social_media/facebook/test_links.py`

### New behavior

- [x] `passing` `FacebookBrowser` is a `PlatformBrowser`.
- [x] `passing` A decision from an earlier occurrence applies to the same content: a Like decided before `recover()` runs once after it.
- [x] `passing` A decision about another post, or for another platform, is discarded without input and browsing stays valid.
- [x] `passing` After `advance()`, the old decision is discarded and a new one runs.
- [x] `passing` `observe(previous=...)` compares content, and a mismatch leaves browsing valid.
- [x] `passing` An observation made by another browser session applies to the same content.
- [x] `passing` After recovery onto the same post, the earlier decision is usable.
- [x] `passing` After recovery onto another workflow, the earlier decision is discarded without input and browsing stays valid.
- [x] `passing` After `resume()`, the decision made before the refusal is usable.
- [x] `passing` After Close recovery from a post detail, a decision about the abandoned post is discarded and browsing stays valid.
- [x] `passing` After recovery from an abandoned expanded caption, `read_more` for the abandoned post is discarded and browsing stays valid.
- [x] `passing` With an inline source binding, a decision about another post is discarded and the binding survives.
- [x] `passing` With an inline source binding, an `observe(previous=...)` mismatch keeps the binding and browsing stays valid.
- [x] `passing` A dispatched action reads the selected post once before its input.
- [x] `passing` A discarded decision about another post keeps the link copied for the selected post.

### Behavior that must not change (these tests pass before and after)

- [x] `passing` With an inline source binding, the observation made before `read_more` still names the post.
- [x] `passing` With an inline source binding, any failed operation other than a refusal about another post, an unsupported action included, discards the binding and requires recovery.
- [x] `passing` A changed bound native source is refused before the next input.
- [x] `passing` An action outside the registry is unsupported and not attempted.
- [x] `passing` No workflow, or one outside the registry, is refused.
- [x] `passing` `connect` refuses unavailable workflows before it reaches the device.
- [x] `passing` Every other Facebook test, unedited.

### Device run

The run is `scripts/eval/guard_validation.py --platform facebook`, covered by `tests/unit/scripts/eval/test_guard_validation.py`.
It ran on two phones with Facebook `587.0.0.39.55`, each on the Reels workflow from a freshly started app, each on its own test account:

- Run 04 on a Pixel 4a, Android 13, 1080 x 2340.
- Runs 10 and 13 on a Galaxy A06, Android 16, 720 x 1600, system language English (United States); run 13 after the latest #50 commits were merged in.

Screenshots and the run logs are local, under `tests/smoke/reddit-plan/0c-facebook-guard/run-04/`, `run-10/` and `run-13/`; runs 01 to 13 are kept next to them, failed ones included.
All three runs passed every step below and show the same result.

- [x] `validated on device` One bounded run on Facebook: start, observe, a Like that is then restored, advance, clean close.
- [x] `validated on device` Start verifies the account and opens Reels.
- [x] `validated on device` After `recover()` onto another reel, the decision made before it is discarded, no Like appears, and browsing stays valid.
- [x] `validated on device` A Like on the selected reel shows, is removed again, and the reel shows no Like.
- [x] `validated on device` After `advance()`, a decision about the earlier reel is discarded, no Like appears, and browsing stays valid.
- [x] `validated on device` A decision about the selected reel still runs.
- [x] `validated on device` The session closes clean and the phone gets its own keyboard back.
- [ ] `not encountered` After `recover()` onto the same post, the decision made before it likes that post once.
  Replay tests cover it.
  Search budget: `--seek 4` advances after `recover()`, on Reels.
  In runs 04, 10 and 13 Reels never showed the observed reel again within that budget, so they end as `incomplete`: every step passed, but only the discard path after recovery was shown.
  The Home and Search runs stopped at start or observe and never reached recovery.

Runs that did not pass, kept as failed:

- Run 01 was started with a display name; Facebook accepts only a canonical profile URL as the account, and no device input was sent.
- Runs 02 and 03 stopped at start with `Facebook is not foreground.` while Facebook had focus (#49, fixed by #50).
- Run 05 (search, Posts tab) stopped at start with `Missing or ambiguous native control: Posts`: the results screen of this account shows the tabs All, Reels, People, Groups, Pages and Events.
- Run 06 (search, Reels tab) started, then found no post with a readable Like state within 8 posts: the result cards show a Like count and no reaction state.
- Runs 07 and 08 (Galaxy A06, Home) stopped at start: the phone was set to English (United Kingdom), where Facebook titles Profile Settings "Profile settings", and the reader accepts US English only.
  Run 07 also outlasted the startup wait on the splash screen of a freshly started app.
  The user approved switching the phone to English (United States) for the later runs.
- Run 09 (Galaxy A06, Home) started, then found no Home post with a readable Like state within 8 posts.
- Run 11 (Galaxy A06, search, Posts tab) stopped at start with `Cannot verify global Search.`: the Search entry screen showed a Recent list and People you may know.
- Run 12 (Galaxy A06, Reels) stopped at `recover()` with `Cannot verify dedicated Reels.`: recovery landed on a reel posted in a group, shown with a Join button and an anonymous participant.

No Like was left behind by any run, and each run gave the phone its own keyboard back.

### Documents updated

- `docs/facebook-operations.md` and `docs/verified-browsing.md` state the content comparison rule.

### Found on the device, outside this milestone

- #49: the foreground app read followed task order and not focus on Android 13 and 16, so Facebook startup stopped after account verification.
  Fixed by #50.
- Not filed yet: Facebook search with the default Posts tab cannot start on an account whose results screen shows no Posts tab (run 05).
- Not filed yet: Facebook start cannot verify the account on a phone set to English (United Kingdom) (run 08).
- Not filed yet: on the Galaxy A06 the splash screen of a freshly started app can outlast the startup wait (run 07); run 09 started only through a retry after a start interrupted at the own profile, which the run script no longer makes, and run 10 started without one.
- Not filed yet: on the Galaxy A06 Home showed no post with a readable Like state within 8 posts (run 09).
- Not filed yet: Facebook Search entry with a Recent list and People you may know is not recognized (run 11).
- Not filed yet: a Reels reel posted in a group, with a Join button, is not recognized as dedicated Reels (run 12).

### Known limits accepted with this guard

Two posts with the same content key cannot be told apart, so a decision about one applies to the other.
An inspection that ends on another post still invalidates browsing, because that is a failed return and not a decision about another post.

## Milestone 1: Foundation

The pinned build is Reddit `2026.48.2` (`2648040`), read on 2026-12-07 from the Galaxy A06 (SM-A065F), Android 16, 720 x 1600, three-button navigation, English (United States).
The phone reports the launcher entry `launcher.default`, an alias of `com.reddit.launch.main.MainActivity`, both when it resolves the launcher and as the focused activity while Reddit runs.
No item of this milestone depends on rare content, so none needs a search budget.

Tests:

- `tests/unit/social_media/reddit/test_fixtures.py`
- `tests/unit/social_media/reddit/test_replay.py`
- `tests/unit/social_media/reddit/test_rescaling.py`
- `tests/unit/social_media/reddit/ui/test_constants.py`
- `tests/unit/social_media/reddit/services/browsing/test_version.py`
- `tests/unit/social_media/reddit/test_app_catalog.py`
- `tests/unit/shared/device/test_app_primitives.py`
- `tests/unit/scripts/lab/test_reddit_capture.py`
- `tests/unit/social_media/reddit/test_device_independence.py`
- `tests/unit/scripts/build/test_verify_browsing_distribution.py`
- `tests/unit/social_media/reddit/test_ci_wiring.py`
- `tests/unit/scripts/eval/test_reddit_validation.py`
- `tests/unit/shared/test_phone_interaction_session.py`

Only the device run below needs the phone; every other item has no device behavior of its own, so `passing` is its final status.

### Fixtures and their manifest

- [x] `passing` The manifest pins the package, the launcher activity, the build and the screen size read from the capture phone.
- [x] `passing` The manifest lists exactly the fixture files, and each file matches its SHA-256.
- [x] `passing` Each fixture records the hash of its raw capture in local storage and is marked anonymized and not synthetic.
- [x] `passing` Each fixture shows only Reddit and the system bars, and spans the captured screen.
- [x] `passing` The account name and every community name are fixture values.
- [x] `passing` The status bar shows no notification and no real time.
- [x] `passing` The two Home captures show posts, and the loading capture of a freshly started app shows none.

### Replay harness

The harness is test code: `tests/unit/social_media/reddit/replay.py`.

- [x] `passing` At the captured size, a capture is read through the real `Phone` unchanged.
- [x] `passing` The foreground app is the captured package and launcher activity.
- [x] `passing` The installed build is the captured build, read without launching anything.
- [x] `passing` Another version name, another version code, or a missing app is answered as such.
- [x] `passing` A scroll over the feed plays the capture it leads to, at every replayed size.
- [x] `passing` Every read reports the replayed screen size: the hierarchy, the size and the screenshot.
- [x] `passing` Closing the session sends only the Home key.
- [x] `passing` A stop puts the launcher in front, and a launch brings Reddit back.
- [x] `passing` After a launch, the loading capture shows for the replayed loading time, then Home.

### Rescaling transform

The transform is test code: `tests/unit/shared/rescaled_screens.py`.
The replayed sizes are the captured 720 x 1600 (20:9), a smaller 540 x 1170 and a larger 1440 x 3120 (both 19.5:9).

- [x] `passing` Rescaling to the captured size changes nothing.
- [x] `passing` Text, classes, resource IDs, flags and nesting stay as captured.
- [x] `passing` Every bound is scaled on its own axis, to the nearest pixel.
- [x] `passing` The full screen and the system bars stay on the screen edges.
- [x] `passing` Shared edges stay shared, and no two edges swap order.

### Pinned build and version guard

- [x] `passing` `ui/constants.py` pins the package, the launcher activity and the build of the fixtures.
- [x] `passing` `RedditError` is an `InteractionError`.
- [x] `passing` The pinned build is accepted, and the check sends no input.
- [x] `passing` Another version name, another version code, or a missing app is refused with an error that names the required build, and the check sends no input.
- [x] `passing` After a refusal, every later check of that guard is refused with "close the session", even when the pinned build is back.
- [x] `passing` An interrupted check also ends verification for that guard.
- [x] `passing` A new guard checks the build again.

### App catalog

- [x] `passing` The catalog entry `reddit` names the captured package and launcher activity, with the launch and stop waits of Facebook.
- [x] `passing` Reddit has one package and no variant, and the catalog lists it after Facebook.

### Capture script

`scripts/lab/reddit_capture.py`, on the capture session `scripts/lab/pinned_capture.py` that it shares with `scripts/lab/facebook_capture.py`.

- [x] `passing` A session checks the reservation, records its cleanup, and releases the account and device locks, also after an interruption.
- [x] `passing` A cleanup failure does not hide the interruption that ended the session.
- [x] `passing` A snapshot stores the hierarchy and the screenshot, and records the label, the size and the build.
- [x] `passing` The record names the Git revision and hashes the Reddit sources and the capture script.
- [x] `passing` A wrong build is refused before the session is handed over, and nothing is stored.
- [x] `passing` A build change mid-capture refuses the snapshot, stores nothing, and refuses every later snapshot.
- [x] `passing` A label that is not a plain file stem is refused.
- [x] `passing` A session without a finite deadline or an account lock is refused before it connects.

### Run driver

`scripts/eval/reddit_validation.py` is the one driver of every Reddit device run.
It plays one workflow on a capture session, logs every step with its outcome and a screenshot, and checks the cleanup, the phone's keyboard and the released locks after the session.
Milestone 2 adds its Home workflow to it.

- [x] `passing` The foundation run stops Reddit, launches the catalog entry, waits for Home and snapshots it, with every step logged and pictured.
- [x] `passing` `Phone.command("launch", (package, activity))` starts that activity; a launch with a package alone is unchanged.
- [x] `passing` A Home that never loads, or a Reddit that does not come to the front, fails the run at the wait, and no snapshot is taken.
- [x] `passing` Reddit still in front after the stop fails the run before the launch.
- [x] `passing` A wrong build, a phone reserved by a controller or a busy account lock refuses the session, and the log names why.
- [x] `passing` A session that ends mid-run still leaves its log.
- [x] `passing` A cleanup that did not succeed, a keyboard not given back or a lock still held fails the run, even when every step passed.
- [x] `passing` A workflow that enters text selects Taktik Keyboard as its first step.
- [x] `passing` The log names no account and holds no post text, and an earlier run folder is never overwritten.
- [x] `passing` The serial, the lock paths and the reservation databases come from an ignored local file that holds exactly those values.

### Device independence

- [x] `passing` The check finds a captured dimension written as a number or inside text.
- [x] `passing` The foundation modules exist, so the check never passes on missing code.
- [x] `passing` No production Reddit code holds the captured width or height.

### Distribution and CI

- [x] `passing` Both distributions carry the Reddit code, and a missing or stale Reddit file fails the distribution gate.
- [x] `passing` The browsing workflow runs the Reddit tests on Python 3.10 and 3.14.
- [x] `passing` Ruff checks and formats the Reddit code, the capture script, the Reddit tests and the rescaling transform.

### Device run

The run is `scripts/eval/reddit_validation.py`, workflow `foundation`, covered by `tests/unit/scripts/eval/test_reddit_validation.py`.
It is one capture session on the Galaxy A06: it stops Reddit, launches it through the catalog entry `launcher.default`, waits until Reddit's launcher activity is in front and the Home feed shows a post, and takes one snapshot.
It sends no tap and no gesture.
It enters no text, so it never selects Taktik Keyboard, and the cleanup still restores the phone's own keyboard (the `keyboard_restore` event in `result.json`).
Screenshots and run logs are local, under `tests/smoke/reddit-plan/1-foundation/run-05/`; runs 01 to 04 are kept next to it.

- [x] `validated on device` The session accepts the pinned build, records Home, closes clean and releases its locks.
  Run 05, on 2026-12-08, commit a040f777, through the committed driver: the build check passed, the stop put the launcher in front, Reddit opened through `launcher.default`, Home showed 2 posts on the second poll, the snapshot was taken, cleanup succeeded, its keyboard restore included, the phone kept its own keyboard, and both locks were free afterwards; 15.2 s.
  Run 04, on 2026-12-08, commit 87a42396, showed the same through a local script that is not in the repository.

Runs that did not pass, kept as failed:

- Runs 01 and 03: the phone had no internet, so Home never loaded within the wait.
  The local script of runs 01 to 04 still took the snapshot, which shows the loading screen; the committed driver ends such a run at the wait instead.
  Every other step passed.
- Run 02: the phone was being connected to Wi-Fi while the run waited, so Settings was in front and the snapshot shows the Wi-Fi password screen.
  The run sent no input there; its cleanup pressed Home.

### What the captures showed

- Reddit is Jetpack Compose, and the plain hierarchy exposes its test tags as resource IDs, such as `post_unit`, `post_header`, `post_join_button`, `post_overflow`, `feed_lazy_column` and `bottom_nav_button`.
- The visible title, body, score and comment count of a post are not separate text nodes; they are merged into one content description on the post.
- The screen-reader hierarchy of Home holds the same nodes and values as the plain one, in another window order.
- When the feed scrolls, the top bar and the bottom navigation scroll away, and the navigation bar covers the bottom of the feed.
- On 2026-12-08 the same build and account showed Home with For You and Following tabs and a Suggested communities carousel, which the 2026-12-07 captures did not have; milestone 2 captures need both layouts.
- The clipboard format of "Copy link" (full comments URL or short `/s/` link), a risk the plan gives to this milestone, is still open: no capture used Share, so it moves to milestone 4, where `copy_link` is captured and tested.

## Milestone 2: Home read-only

Not started.

## Milestone 3: Subreddit and search

Not started.

## Milestone 4: Inspection

Not started.

## Milestone 5: Engagement

Not started.

## Milestone 6: Release gates

Not started.
