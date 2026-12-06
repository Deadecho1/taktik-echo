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

Not started.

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
- [x] `passing` A discarded decision about another post keeps the link copied for the selected post.

### Behavior that must not change (these tests pass before and after)

- [x] `passing` With an inline source binding, the observation made before `read_more` still names the post.
- [x] `passing` With an inline source binding, every failed operation except a discarded decision, an unsupported action included, discards the binding and requires recovery.
- [x] `passing` A changed bound native source is refused before the next input.
- [x] `passing` An action outside the registry is unsupported and not attempted.
- [x] `passing` No workflow, or one outside the registry, is refused.
- [x] `passing` `connect` refuses unavailable workflows before it reaches the device.
- [x] `passing` Every other Facebook test, unedited.

### Device run

- [ ] `pending` One bounded run on Facebook: start, observe, a Like that is then restored, advance, clean close.

### Documents to update with the implementation

- `docs/facebook-operations.md`, where it says observations from earlier occurrences remain stale or unusable.
- `docs/verified-browsing.md`, where it says X and Facebook still gate actions by occurrence identity.

### Known limits accepted with this guard

Two posts with the same content key cannot be told apart, so a decision about one applies to the other.
An inspection that ends on another post still invalidates browsing, because that is a failed return and not a decision about another post.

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
