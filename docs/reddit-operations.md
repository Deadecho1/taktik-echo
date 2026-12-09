# Native Reddit browsing

This guide states what the Reddit platform supports today and how its evidence is captured.
The [Reddit plan](reddit-plan.md) is the specification, and the [Reddit checklist](reddit-checklist.md) holds the state of each acceptance item.

Milestone 1 (foundation) is in place: the pinned build, its version guard, the app catalog entry, the capture script, the device-run driver, the fixtures and their replay.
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
Use case flow: the device-run driver (`scripts/eval/reddit_validation.py`, see [Device runs](#device-runs)) passes its account lock paths and the shared reservation check of `scripts/lab/controller_reservations.py` to `capture_session`, which takes the account locks and the device lock, runs the reservation check, connects one `Phone` with a deadline, and checks the build before it hands over the session.
The driver does not take those locks itself, because a second take of the same lock in one process is refused.
Each `snapshot(label)` checks the build again, then stores the hierarchy and the screenshot and records the label, the screen size and the build.
The record also names the Git revision and the hash of every Python file under `taktik/core/social_media/reddit` and `taktik/core/shared`, of `scripts/lab/reddit_capture.py`, `scripts/eval/reddit_validation.py`, `scripts/eval/device_run.py`, `scripts/lab/pinned_capture.py` and `scripts/lab/controller_reservations.py`, and ends with the checked cleanup result.
A refused build, an interruption or a failed cleanup is recorded, and the locks are released only after cleanup.

Raw captures and screenshots stay in ignored local storage under `tests/smoke/`, because this repository is public.
Fixtures under `tests/unit/social_media/reddit/fixtures/` are anonymized copies with a `manifest.json` that pins the build and screen size and holds the hash of each raw capture and each fixture.
The fixture README lists the anonymization rules.

## Device runs

`scripts/eval/reddit_validation.py` is the one driver of every Reddit device run; each milestone adds its workflow to it instead of writing its own.
Use case flow, for the foundation run of milestone 1:

1. The driver reads the ignored local configuration through `LocalConfig` of `scripts/lab/controller_reservations.py`: the serial, the account lock paths and the controller reservation databases.
2. It opens one capture session, which takes the locks, refuses a phone that a controller has enabled a persona or queued a job for, connects, and checks the build.
3. It stops Reddit and checks that another app is in front.
4. It launches the catalog entry `reddit`, which names the package and its launcher activity.
5. It waits until that activity is in front and the Home feed shows a post; when the wait runs out, the run ends as failed and nothing more runs, the snapshot included.
6. It takes the Home snapshot.
7. After the session, it checks that the cleanup succeeded, that the phone has its own keyboard back and that the locks are free, and writes `run.json`.

Every step is logged in `run.json` with its outcome, its detail and a screenshot `step-<n>-<name>.png`.
A step's operation returns the detail the log keeps, and `expect(condition, message, **detail)` raises `StepFailed` with the detail of a failure.
That step log and the keyboard check live in `scripts/eval/device_run.py`, which the guard run `scripts/eval/guard_validation.py` shares.
A workflow that enters text starts with `select_keyboard(run)`, which selects Taktik Keyboard as its first step, and the session's cleanup gives the phone its own keyboard back.
The first failure ends the run, and `run.json` and the capture record both name it.
The log names no account and holds no post text; the screenshots and hierarchies next to it show real posts and stay in ignored local storage.

The local configuration is a JSON file under ignored storage, such as `tests/smoke/reddit-plan/reddit-validation.json` in the main checkout:

```json
{"serial": "<adb serial>", "account_locks": ["<lock file>"], "reservation_databases": ["<control.sqlite3>"]}
```

`LocalConfig` refuses a configuration without a reservation database, so a run never skips the controller check.
The check reads the controller's `personas` and `jobs` tables read-only, and a driver of any platform passes it to its capture session as `partial(check_reservations, databases=config.reservation_databases)`.
The foundation run needs no account reference beyond its lock paths; the first workflow that needs one adds it to this file.

Run it from the repository root into a new run folder:

```sh
python -m scripts.eval.reddit_validation --config tests/smoke/reddit-plan/reddit-validation.json --output tests/smoke/reddit-plan/1-foundation/run-05
```

## Screen sizes

Reader and driver code must work on any phone, not only on the capture phone.
`tests/unit/social_media/reddit/replay.py` plays the captures through the real `Phone`, at the captured size or rescaled to another size by `tests/unit/shared/rescaled_screens.py`.
Replay tests use 540 x 1170 and 1440 x 3120 besides the captured 720 x 1600.
A rescaled capture changes geometry only; it cannot show a layout that another phone would arrange differently.
`tests/unit/social_media/reddit/test_device_independence.py` fails when production Reddit code holds the captured width or height, as a number or inside text.

## Checks

- The browsing workflow in `.github/workflows/browsing.yml` runs the Reddit tests on Python 3.10 and 3.14, and lints and formats the Reddit code, the capture scripts and the Reddit tests.
- `scripts/build/verify_browsing_distribution.py` requires the Reddit package in both distributions.
