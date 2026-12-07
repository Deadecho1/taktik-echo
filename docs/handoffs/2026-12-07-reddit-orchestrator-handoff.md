# Reddit plan: handoff to the next orchestrator

Written on 2026-12-07 for the orchestrator who takes over the implementation of `docs/reddit-plan.md`.
Read this note, then `docs/reddit-checklist.md`, then the open issues of the GitHub milestone "Reddit platform".

## Where the plan stands

- Milestone 0a (`PlatformBrowser` base class) is merged.
- Milestone 0b (X content comparison guard) is merged, with its device run.
- Milestone 0c (Facebook content comparison guard) is pull request #31, which also carries this note.
  It is ready for review and not merged.
  Its device result is described under "Milestone 0c" below.
- Milestones 1 to 6 (issues #20 to #25) are not started.
  No Reddit code exists yet.

## Merged since the previous handoff

Each of these was found by a device run, filed, fixed test-first in its own pull request, and merged into `main`.

- #29: device-independent pixel margins (issue #27).
- #30: milestone 0b.
- #36, #40: Taktik Keyboard is selected before a search field is focused, and the session waits until Android has bound it (issues #32, #38).
- #41, #42, #48: X frames its first post and advances when the top bar is collapsed and the only anchor is about to leave the screen (issues #33, #44, #45).
  An image is a tail anchor for scrolling and is never tapped.
  When no anchored scroll fits, X scrolls unanchored, records a navigation gap, and stops at the first observable post with different content.
- #47: X no longer refuses an advance over tall media posts as ambiguous (issue #34).
- #37: X waits for a blank search results page to load (issue #35).
- #46: closing a session whose phone is already on the launcher succeeds (issue #39).

## Milestone 0c

The device run is `scripts/eval/guard_validation.py --platform facebook`, added next to the X entry.
The checklist section "Milestone 0c" in `docs/reddit-checklist.md` lists what was shown on the device and every run that failed.

Run 04, on the Reels workflow, passed every step: start, observe, recovery, a Like that was then removed, advance, a discarded decision about another post, a decision about the selected post, clean close, keyboard given back.
It ends as `incomplete`, because Reels did not show the observed reel again after recovery.
Runs 10 and 13, on the Galaxy A06 with another test account, repeated it with the same result; run 13 ran after the latest #50 commits were merged in.
So one path has replay tests only and is recorded as `not encountered`: a decision made before `recover()` applied to the same post after it.
Showing it needs a Facebook workflow that returns to the same post, and search could not provide one on the test account (runs 05 and 06, see the checklist).

The first three device runs could not start.
Run 01 was started with a display name, and Facebook accepts only a canonical profile URL as the account.
Runs 02 and 03 stopped with `Facebook is not foreground.` although Facebook had focus.
The cause was in the shared phone layer and is fixed by #50: the library call that names the foreground app follows task order on Android 13 and 16.

Runs 07 to 13 were on the Galaxy A06.
Runs 07 and 08 could not start while the phone was set to English (United Kingdom), and the user approved switching it to English (United States).
Runs 09 (Home), 11 (Search) and 12 (Reels) failed for reasons listed under "Found on devices and not filed".

The user has not yet looked at the run 04, 10 and 13 screenshots.
The plan asks the user to confirm a sample, so point them to `tests/smoke/reddit-plan/0c-facebook-guard/run-04/`, `run-10/` and `run-13/` in the main checkout.

## Open pull requests and issues

- #50: the foreground app is read from the focused activity (issue #49).
  It is open and not merged.
  #31 carries its commits, because no Facebook start passes on a device without it; merge #50 first and the diff of #31 shrinks to the guard.
- #2 to #9: a stacked chain of X fixture reductions opened on 2026-11-22, before this plan.
  They were not part of this work and were left untouched.
  Their CI results are older than the X changes listed above, so they need a fresh run against `main` before anyone merges them.
- #28: the import layers audit is red on `main` and is not in CI.
- #43: the screen fixture audit is red on `main` with 15 findings and is not in CI.
- #12, #13: older issues outside the plan.

## Found on devices and not filed

The user paused new work, so these were written down here and not filed or fixed.
File each one before working on it.

- Facebook search on the test account shows the result tabs All, Reels, People, Groups, Pages and Events, with no Posts tab on screen.
  A search start with the default `search_tab="posts"` stops with `Missing or ambiguous native control: Posts`.
- Facebook search on the Reels result tab opens a grid of cards that show a Like count and no reaction state, so the run script finds no post it can like and restore there.
- Facebook start cannot verify the account on a phone set to English (United Kingdom): Profile Settings is titled "Profile settings" there (run 08).
- On the Galaxy A06 the splash screen of a freshly started Facebook can outlast the startup wait of 8 short reads (run 07).
- On the Galaxy A06, Home showed no post with a readable Like state within 8 posts (run 09).
- Facebook Search entry with a Recent list and People you may know is not recognized, and start stops with `Cannot verify global Search.` (run 11).
- A Reels reel posted in a group, with a Join button, is not recognized as dedicated Reels, and recovery onto it stops with `Cannot verify dedicated Reels.` (run 12).
- X: under heavy load of the controlling machine a scroll gesture was delivered as a tap once.
- X: a heads-up notification that arrives during Copy link ends browsing with `Expected one Android clipboard receipt; found 0.`
- A phone with auto-rotate on can rotate during a start, which breaks text entry.
- X: a captionless image without alt text in a `from:` search is still refused, and the reader rejects captionless posts that carry a media tag.
- X: on the smaller test phone about one gesture in five falls back to a native-text gap.
- X: `_advance_snapshot` has a path that returns `None`.
- X: the collapsed viewport top is conservative by the overhang of the tab indicator.
- Callers of `ensure_taktik_keyboard` still pay the binding wait that `select_taktik_keyboard` avoids.
- `BaseDeviceFacade.press_home` logs a failure and does not raise.
- `taktik/core/social_media/x/services/browsing/navigation.py` is not `ruff format` clean; X is outside the format check in CI.
- TikTok reads the Like state from English text only; whether that is acceptable is an open decision for the user.

## Rules the user set

- One pull request per milestone into `main`, opened as a draft that holds the acceptance list and failing tests only.
  The user reviews that draft before any production code is pushed.
- A bug found on a device gets an issue, a reproduction, a test-first fix in its own pull request, and a device check.
- Logic that recognizes a layout from the screen must be general.
  It must not depend on the size or model of the phone it was tested on.
- Device screenshots and hierarchies show real feeds and stay local under `tests/smoke/reddit-plan/`, which git ignores.
  A pull request names the local path of each file so the user knows what to look at.
- Public text (code, documents, issues, pull requests) carries no device serial, no personal name and no account name.
  Account references are passed at run time only.
- Phones are read-only, except a Like that is removed again, which the user approved per platform.
  No phone setting is changed, except one the user approved: the Galaxy A06 system language was switched from English (United Kingdom) to English (United States) for the 0c run.
- Ask the user which phones are authorized and which account each one holds before any device run.
- Commits carry no agent co-author line.

## Environment

- Each branch has its own git worktree next to the main checkout.
  The main checkout holds the user's own uncommitted work and must not be edited; only the ignored evidence folder is written there.
- Interpreters: `~/.cache/taktik-echo-venvs/py314` and `py310`.
  Tests run as `<python> -m pytest -o addopts='' -q -p no:cacheprovider <paths>` from the worktree root.
  Scripts need `PYTHONPATH=$PWD`.
- The machine has 15 GB of memory.
  Several full test runs at once got a process killed by the kernel, so run one full list at a time or take the full list from GitHub CI.
  Stop a process by its PID only, never by a name pattern.
- CI is `.github/workflows/browsing.yml`: every pull request and every push to `main`, on Python 3.10 and 3.14, about ten minutes.
- `docs/` is ignored by git, so new documents are added with `git add -f`.
- Test folders hold at most 40 Python files; `scripts/audits/audit_tree_layout.py` checks it.
- The Facebook version guard accepts one pinned build.
  Both test phones have it now: the Pixel 4a (Android 13, 1080 x 2340) and the Galaxy A06 (Android 16, 720 x 1600).
  Each holds a different Facebook account; ask the user which one a run may use.
- The Facebook reader recognizes US English text only.
  On a phone set to English (United Kingdom), Profile Settings reads as "Profile settings", and start cannot verify the account.
  Neither phone has the Reddit app installed yet.

## Next steps

1. Ask the user to confirm the run 04, 10 and 13 screenshots of milestone 0c.
2. Fix #28 and #43 and add both audits to CI, so the Reddit code starts under them.
3. Start milestone 1 (issue #20) with the capture and test design phase of the plan.
   The Reddit app must be installed and logged in on a test phone first, which is the user's step.
4. Propose these additions in the milestone 1 acceptance list, which follow from the rule about general layout logic:
   a transform that rescales captured fixtures to other screen sizes, replay tests at three screen sizes, a check that readers and navigators hold no hard-coded screen dimension, and a CI timeout.
   The user reviews them with the milestone 1 draft.
