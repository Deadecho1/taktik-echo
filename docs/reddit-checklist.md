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

- [ ] `test written` A browser that lacks `start`, `transition`, `observe`, `act` or `advance` cannot be built.
- [ ] `test written` Enabled workflows are kept as a set.
- [ ] `test written` An empty workflow set, or a workflow outside the registry, is refused with the platform's message.
- [ ] `test written` `connect` opens the phone and enables the requested workflows.
- [ ] `test written` `connect` refuses unavailable workflows before it opens the phone.
- [ ] `test written` An action on the observed post runs.
- [ ] `test written` An action outside the registry is unsupported and is not performed.
- [ ] `test written` An action on another post is discarded with the platform's error.
- [ ] `test written` A discarded action leaves browsing usable.
- [ ] `test written` An earlier decision applies once its post is back on screen.
- [ ] `test written` The expanded-caption allowance reaches the platform comparison.

### Instagram adopts the base class

New behavior:

- [ ] `test written` `Instagram` is a `PlatformBrowser`.
- [ ] `test written` An action outside the registry is refused before the screen is read, with its message and status unchanged.

Behavior that must not change (these tests pass before and after):

- [ ] `passing` Like taps the observed post once and is confirmed.
- [ ] `passing` Like on an already liked post sends nothing.
- [ ] `passing` An earlier decision applies once its post is back on screen.
- [ ] `passing` An action on another post is discarded without input.
- [ ] `passing` A discarded action leaves browsing usable.
- [ ] `passing` `skip` and `watch` return without reading the screen.
- [ ] `passing` A disabled workflow is refused at `transition`.
- [ ] `passing` No workflow is needed to build the browser.
- [ ] `passing` Workflows outside the registry are not checked at construction.
- [ ] `passing` `connect` opens the phone with the requested workflows.

### TikTok adopts the base class

New behavior:

- [ ] `test written` `TikTok` is a `PlatformBrowser`.
- [ ] `test written` An action outside the registry is refused before the screen is read, with its message and status unchanged.
- [ ] `test written` `connect` refuses unavailable workflows before it opens the phone.

Behavior that must not change (these tests pass before and after):

- [ ] `passing` An action on the observed post passes the guard.
- [ ] `passing` An earlier decision applies once its post is back on screen.
- [ ] `passing` An action on another post is discarded without input.
- [ ] `passing` A discarded action leaves browsing usable.
- [ ] `passing` An excluded observation authorizes no action.
- [ ] `passing` A disabled workflow is refused at `transition`.
- [ ] `passing` No workflow is needed to build the browser.
- [ ] `passing` A workflow outside the registry is refused at construction.

### Known gaps left as they are

These exist today and are outside this milestone.

- The registry lists `inspect` and `read_more` for Instagram and TikTok, but `act` refuses both; `read_more` is only reachable as its own method.
- `Instagram.act` returns `None` where the other browsers return an `ActionResult`.
- The TikTok captures are French, and the browser reads engagement state from English labels only, so no completed TikTok like is covered.

## Milestone 0b: X content comparison

Not started.

## Milestone 0c: Facebook content comparison

Not started.

## Milestone 1: Foundation

Not started.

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
