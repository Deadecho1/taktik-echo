# Native Reddit browsing

This guide states what the Reddit platform supports today and how its evidence is captured.
The [Reddit plan](reddit-plan.md) is the specification, and the [Reddit checklist](reddit-checklist.md) holds the state of each acceptance item.

Milestone 1 (foundation) is in place: the pinned build, its version guard, the app catalog entry, the capture script, the fixtures and their replay.
No Reddit workflow or action is supported yet; Home, Search and Subreddit browsing come with milestones 2 to 5.

## Pinned build

`taktik/core/social_media/reddit/ui/constants.py` pins the one Android build the readers were captured from.

| Value | Pinned |
| --- | --- |
| Package | `com.reddit.frontpage` |
| Activity | `launcher.default` |
| Version name | `2026.48.2` |
| Version code | `2648040` |

The values were read on 2026-12-07 from a Galaxy A06 (SM-A065F), Android 16, 720 x 1600, English (United States).
`launcher.default` is the launcher alias of `com.reddit.launch.main.MainActivity`, and Android names the alias as the focused activity while Reddit runs.
The app catalog entry `reddit` in `taktik/core/shared/device/apps.py` launches the same alias.

`services/browsing/version.py` holds `VersionGuard` and `RedditError`, a kind of `InteractionError`.
`VersionGuard` only names Reddit, its pinned build and `RedditError`; the check and its refusal live in `PinnedBuildGuard` (`taktik/core/shared/phone_interaction/pinned_build.py`), which Facebook's guard shares.
`VersionGuard.check()` reads the installed package metadata without launching anything, and returns it when it is the pinned build.
Another version name, another version code or a missing app raises `RedditError` with the required build.
After one failed or interrupted check, every later check of that guard raises "Reddit version verification was lost; close the session.", even when the pinned build is back.
A new session builds a new guard, which checks again from the start.

## Captures and fixtures

`scripts/lab/reddit_capture.py` is the capture session for the pinned build, on the shared `scripts/lab/pinned_capture.py` that Facebook also uses.
Use case flow: a local script passes its account lock paths and its reservation check to `capture_session`, which takes the account locks and the device lock, runs the reservation check, connects one `Phone` with a deadline, and checks the build before it hands over the session.
The script does not take those locks itself, because a second take of the same lock in one process is refused.
Each `snapshot(label)` checks the build again, then stores the hierarchy and the screenshot and records the label, the screen size and the build.
The record also names the Git revision and the hash of every Python file under `taktik/core/social_media/reddit` and `taktik/core/shared`, of `scripts/lab/reddit_capture.py` and of `scripts/lab/pinned_capture.py`, and ends with the checked cleanup result.
A refused build, an interruption or a failed cleanup is recorded, and the locks are released only after cleanup.

Raw captures and screenshots stay in ignored local storage under `tests/smoke/`, because this repository is public.
Fixtures under `tests/unit/social_media/reddit/fixtures/` are anonymized copies with a `manifest.json` that pins the build and screen size and holds the hash of each raw capture and each fixture.
The fixture README lists the anonymization rules.

## Screen sizes

Reader and driver code must work on any phone, not only on the capture phone.
`tests/unit/social_media/reddit/replay.py` plays the captures through the real `Phone`, at the captured size or rescaled to another size by `tests/unit/shared/rescaled_screens.py`.
Replay tests use 540 x 1170 and 1440 x 3120 besides the captured 720 x 1600.
A rescaled capture changes geometry only; it cannot show a layout that another phone would arrange differently.
`tests/unit/social_media/reddit/test_device_independence.py` fails when production Reddit code holds the captured width or height, as a number or inside text.

## Checks

- The browsing workflow in `.github/workflows/browsing.yml` runs the Reddit tests on Python 3.10 and 3.14, and lints and formats the Reddit code, the capture scripts and the Reddit tests.
- `scripts/build/verify_browsing_distribution.py` requires the Reddit package in both distributions.
