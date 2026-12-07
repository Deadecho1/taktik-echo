# Operating and validating the native X extension

The extension supplies Android browsing and verified interaction through an existing `Phone` session.
Its detailed observation and action contracts are in [verified-browsing.md](verified-browsing.md).
Consumer policy, model calls, retained persona state, and dependency adoption remain outside Taktik.

## Supported environment and remaining evidence

Direct validation covers English X `12.42.0-prod.01` on a Pixel 4a running Android 13 at 1080 × 2340.
Older captured reader fixtures also cover `12.41.0-prod.01`; this does not establish complete physical support on other versions or devices.
The native reader's minimum Android API 26 is a binary requirement, not a claim that X browsing has been validated on every Android version since 8.0.
Host execution requires ADB access to the authorized phone and the existing Taktik Keyboard setup.
Taktik Keyboard must be the selected keyboard before a search starts: the search flow focuses the query field before it types, and another keyboard on screen makes that start refuse.
The content comparison guard also ran on a Galaxy A06 (SM-A065F), Android 16, at 720 × 1600 with the same X version, through `scripts/eval/guard_validation.py` on the search workflow; no other operation is validated on that phone.
The shared session locks use `fcntl`; the browsing compatibility workflow runs on Linux.
Python compatibility is checked at the package's minimum 3.10 and the launcher's 3.14 runtime.

For you, Following, Top/Latest search, bounded profile/thread/media inspection, native detail text, engagement, and explicit native post-link capture have recorded physical evidence.
Paid partnership and media-tag labels remain separate from author and caption attribution.
Native promoted/ad recognition still lacks a captured source, and the absence of a disclosure does not establish organic content.
Inline `read_more` uses the existing optional local Tesseract locator; native detail reading provides the implemented path that reads content without OCR.
Long-caption completeness is reported separately from the visibility of the original detail snapshot.
Raw screenshots stay local for human review; XML and replay results do not replace that review.
See the [layout coverage record](validation/2026-11-20-x-layout-coverage.md) for the remaining ad evidence and [native detail record](validation/2026-11-17-x-detail-evidence.md) for caption limits.

## Session lifecycle

The consumer checks controller reservations and holds its account/persona lock together with `phone_interaction.locks.device_lock(serial)` before connecting.
Create one `Phone`, configure its deadline and cancellation callback, and pass that same object to the platform browser.
Close the phone and check its cleanup result before releasing those locks.
An uncertain cleanup requires operator attention; it is not evidence that the original keyboard or service was restored.

Within that already-owned session, a bounded read uses the public interface:

```python
from taktik.core.social_media.x.services.browsing import XBrowser

browser = XBrowser(phone, {"for_you", "following", "search"})
browser.start(account, "search", target="from:NASA -filter:replies")
observation = browser.observe()
# The consumer decides what to do with the structured observation.
browser.advance()
next_observation = browser.observe()
```

`start` verifies the account through the drawer and establishes a new browsing occurrence.
The reader supports the native "Bookmarks, Likes, and Offline videos moved here" drawer tip as a separately owned X window with narrowly validated structure and content.
The tip remains an exclusion for underlying visibility and tap geometry; unknown extra windows and conflicting overlays remain unsupported.
Startup verifies the unobscured account, uses the current native drawer-close target, and requires a verified return to Home before source selection.
A persistent tip or uncertain close outcome does not trigger another tap.
Home startup may reset its timeline once after exhausting four initial framing attempts, using only revealed native Home controls and independently reverified timeline/post evidence.
The second framing search has the same bound; failed or uncertain reset actions are not repeated.
The resulting `home_reset` navigation gap does not establish continuity through the abandoned content.
A verified scroll keeps one anchor of a read post on screen: it travels at most three quarters of the distance from the viewport top to the lowest anchor.
An anchor is the bottom edge of a text, or the bottom edge of a single video, GIF or image whose complete action row is inside the viewport.
After the scroll the same post is recognized from that media edge and its action row, which must have moved by the same amount, so a post with a one-line body above a tall image stays verified while its text leaves the screen.
The media label and its left and right edges must be unchanged, and the media must overlap its earlier position.
Two different posts that agree in all of this could not be told apart; the three-quarter limit keeps the first post's media on screen, so that position can only show the same post.
An album, an image grid, a quoted image, and an image whose bottom edge or action row is outside the viewport give no such anchor.
When no anchor allows the shared minimum controlled drag (3.2% of the screen height), no anchored scroll is requested from the phone.
Startup framing has no selected post at that point, so it sends one ordinary controlled scroll without an anchor and verifies the timeline again before it selects a post; this records no navigation gap.
The Home reset remains the last fallback, after the four framing attempts.
`advance()` in that remaining case also scrolls on without an anchor, for example past an image taller than the viewport once its text is about to leave.
It sends only upward scrolls until an observable post appears whose content key differs from the selected post and from every post above it, so it cannot select the post it left or an earlier one.
It then reveals the Home tabs, verifies the timeline, and requires that same post on the verified screen before it continues with verified scrolls and selects it.
The observation carries the navigation gap `{"basis": "unanchored_scroll", "post_continuity": "not_established"}`, because a post may have been passed unseen.
The walk is bounded by eight unanchored scrolls and the limit of one `advance()`; a missing timeline, a post that is not found again, or the limit ends it with an `XError`.
The image anchor and both unanchored paths are covered by replaying Galaxy A06 captures (Android 16, 720 × 1600) at three screen sizes.
Search selects Taktik Keyboard before it taps the query field, so the start works whatever keyboard the phone has selected.
Search query entry verifies exact text and context before submission; the lower-level `X` also accepts `result_tab="latest"`.
After submission, X can show the results page with the submitted query in its header but no tab row or list while the results load on a slow network.
The reader reports that page as unsupported with `waiting_for="search_results"` and the displayed query, never as search results.
The start rereads that page for the submitted query only, up to 15 times with one second between reads through the phone session's clock.
If the tabs and list never draw, the start fails with "X search results did not load within the waiting limit."
A loading page for another query, or any other unrecognized page, is refused by the ordinary bounded rereads as before.
Only a recognized native empty state produces `FeedEmpty`; a missing or unsupported post does not establish an empty feed.
Each action requires an observation of the selected post, and engagement may itself select a successor.
The browser rereads the screen and compares the post's content key with the observation's `source_key`; the occurrence in `identity` is not compared.
An observation of the same post from an earlier occurrence is accepted, and the key observed before `read_more` keeps naming the expanded post.
An observation of another post discards that one action without input, and browsing stays valid.
Two posts with the same author and text share a content key and cannot be told apart.
When `ActionResult.advanced` is true, observe that successor without advancing again; the old observation no longer names the selected post.
Native IDs/URLs remain unknown until explicit `copy_link` succeeds and never replace local occurrence/content keys.
Profile, detail, media, and Share visits return only after verifying their source context.

A recognized detail page can retain an incomplete main-author header without identifying its author.
At detail entry, missing name/handle text permits up to eight downward restoration drags through the existing safe scroll area, independently of handle visibility.
Each read must preserve thread context and show navigation continuity; an unrevealed header must also show movement before another attempt.
Restored identity and content must match the selected source before they count as verified evidence.
Forward thread reading retains previously verified identity and text coverage when header nodes disappear, without restoring the header on every read.
Startup can return from that same recognized detail context through Back and Home before verifying the configured drawer account.
Back restoration has the same continuity, progress, and attempt bounds, and missing author text grants no engagement permission.

Treat `Status.UNCERTAIN` as an unknown execution outcome, and do not replay the action automatically.
Recovery is explicit and rechecks account and browsing context; it starts a new position.
`InteractionCancelled` and `SessionExpired` escape retry loops and must still permit narrowly scoped cleanup.
The temporary native accessibility reader preserves these interruptions and prior transport uncertainty when restoration also fails.
Restoration still attempts removal of its temporary asset, and a new interruption during restoration remains an interruption.
The eight-attempt pending/no-progress bounds and 32-gesture advance limit also remain subject to the Phone deadline.

An advance credits a move only when ordered posts or unique native text verify it.
When the read after a gesture cannot align the posts, the advance rereads the screen within its three read attempts before it refuses; it never repeats the gesture.
A post that cannot be read is passed by measured list movement, and the next observation lists it in `navigation_gaps` with `basis` `native_timeline_text` and `post_continuity` `not_established`.
The description of an image counts as unique native text for that measurement.
This covers a captionless post that is one tall image: it is rejected once its tagged-account label enters the screen, and in a `from:` search its author row repeats in every result.
An image without a description gives no such anchor, so that advance is still refused with "Cannot uniquely verify X advancement from ordered posts and movement." and needs `recover()`.

## Caption validation

The maintained caption-validation workflow is `scripts/eval/x_caption_validation.py`.
Call `check_caption(browser, observation, features=features, covered=covered)` on an observable, unquoted Show more source within the already-owned Phone session.
The locator accepts a unique same-line label or a label wrapped from the right edge onto the next line's left edge near the caption bottom.
Wrapped pairs require nonoverlapping lines, a bottom-to-bottom distance between one and two word heights, and edge proximity measured from the recognized words.
Both layouts retain the confidence-70 threshold, native-body ownership, bounded lower OCR context, fresh source/exclusion checks, and post-tap completion verification.
The tap stays within the intersection of the recognized `more` word and the native body.
The `features` mapping holds successful evidence-event counts, and `covered(name, details)` increments that mapping and persists the supplied evidence.
The helper alternates inline attempts with bounded native-detail attempts until the corresponding coverage is established.
After a verified inline viewport limit it explicitly recovers, records both occurrence identities, and retains `original_text_complete=false` for the abandoned source.
It never marks that event as `read_more` or a successful native-text read.
Native-detail attempts use at most eight scrolls and award `native_main_text` or `native_long_caption` only from observed character coverage, independently of whether the initial detail snapshot fits the viewport.
Successful supported inline expansion remains a separate `read_more` requirement.
Other errors and interruptions propagate to the session owner's normal cleanup path.
The local all-feature soak calls this maintained helper and requires both `read_more` and `native_long_caption`; raw captures and device-specific orchestration remain local.
The [long-caption follow-up validation](validation/2026-11-20-x-long-caption-fix.md) records the replay evidence and remaining physical requirements.

## Reproducible compatibility checks

Run these commands from a clean checkout in a virtual environment using Python 3.10 or 3.14:

```bash
python -m pip install -c requirements.lock -r requirements-dev.txt build
python -m pytest -o addopts='' -q \
  tests/unit/shared tests/unit/social_media/x \
  tests/unit/social_media/instagram/services \
  tests/unit/social_media/tiktok/services tests/unit/scripts/build tests/unit/scripts/eval \
  tests/unit/test_package_metadata.py tests/unit/test_package_requirements.py
python scripts/audits/audit_tree_layout.py
python -m build --no-isolation
python scripts/build/verify_browsing_distribution.py dist/*.whl dist/*.tar.gz
```

The [Browsing compatibility workflow](../.github/workflows/browsing.yml) runs the same checks on pull requests and pushes to `main` or `feature/x-platform`.
These checks use fixtures and simulated device transports; they do not connect to a phone or call external models.
`python -m build` first creates the source distribution and then builds a wheel from that archive.
The archive therefore must include `requirements.txt`, which `setup.py` reads to declare runtime dependencies.
The artifact verifier checks exact browsing source bytes, the native Java/DEX/manifest files, package markers, and source-installation inputs against the checkout.
It rejects missing files, outdated archives, and native assets that disagree with their build manifest.

Before consumer adoption, publish the tested complete fork revision and pin that revision in the consumer's own plan.
The open native-ad and human-review requirements remain explicit merge/release considerations even when automated checks pass.
Preparing or publishing the extension branch does not update consumer pins or establish those missing evidence claims.

## No network connection

When the phone has no network, X lays its native "No connection" bar over the open screen.
The reader recognizes that visible `ConnectivityStatusBar` with its `No connection` label in the X window, and reads the screen as offline instead of trying to read its partly covered layout.
Every read through the session raises `XNetworkUnavailable` ("X has no network connection.") before any further input, so a start, an observe or an advance fails the same way.
Browsing does not stay valid: like every other failed operation, the failure invalidates the browsing context.
The failure is a known outcome, not an uncertain one, so once the network is back `resume()` can continue from the same selected post, and `recover()` remains available otherwise.
A start that fails this way left no verified context, so the caller simply starts again.

## Resuming after a refusal

`resume()` continues after a refusal without repeating account verification.
It is available only when the failed operation reported a known outcome, and it succeeds only by observing the same selected post, unmoved, on the verified timeline.
That observation proves the screen is where verified browsing left it, so the account stays verified and a new occurrence begins.
The observation made before the refusal still names that post and can be acted on.
An unknown outcome, a moved or missing post, or any other context refuses, and `recover()` remains the only way forward.
