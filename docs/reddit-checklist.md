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

- [ ] `test written` `XBrowser` is a `PlatformBrowser`.
- [ ] `test written` A decision from an earlier occurrence applies to the same content.
- [ ] `test written` A decision about another post, or for another platform, is discarded and browsing stays valid.
- [ ] `test written` After an action advanced the feed, the old decision is discarded and browsing stays valid.
- [ ] `test written` After `resume()`, the decision made before the refusal is still usable.
- [ ] `test written` `observe(previous=...)` compares content, and a mismatch leaves browsing valid.
- [ ] `test written` `read_more` for another post is discarded before any input.
- [ ] `test written` `copy_link` for another post is discarded before Share opens.
- [ ] `test written` `copy_link` works for a decision from an earlier occurrence.
- [ ] `test written` `visit_profile` for another post is discarded and browsing stays valid.
- [ ] `test written` The media check of the evaluation script is not selected for another post, and browsing stays valid.
- [ ] `test written` The link check of the evaluation script discards a decision about another post.

### Behavior that must not change (these tests pass before and after)

- [ ] `passing` The observation made before `read_more` still names the expanded post.
- [ ] `passing` An action outside the registry is unsupported and not attempted.
- [ ] `passing` No workflow, or one outside the registry, is refused.
- [ ] `passing` `connect` refuses unavailable workflows before it opens the phone.
- [ ] `passing` Every other X test, unedited.

### Device run

- [ ] `pending` One bounded run on X: start, observe, a Like that is then restored, advance, clean close.

### Documents to update with the implementation

- `docs/verified-browsing.md`, where it says an observation from before recovery cannot be used.
- `docs/x-operations.md`, where it describes occurrences and `resume()`.

### Known limit accepted with this guard

Two posts with the same author and text have the same content key, so a decision about one applies to the other.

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
