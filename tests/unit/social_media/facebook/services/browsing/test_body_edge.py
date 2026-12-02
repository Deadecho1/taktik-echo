"""Clipped caption movement needs its native edge and independent media proof."""

from dataclasses import replace

import pytest
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running

from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def frames():
    return [
        read_screen(xml(f"home-body-edge-{index:02}"), (1080, 2340)) for index in (3, 4)
    ]


def test_native_caption_clipping_preserves_independent_media_movement():
    before, after = frames()
    assert before.posts == after.posts == ()
    assert motion(before, after) == -53


def test_public_advance_reaches_captured_tray_boundary_without_inventing_successor(
    monkeypatch,
):
    replay, browser, _ = running(monkeypatch, xml("home-body-edge-00"))
    taps = list(replay.taps)

    def scroll(points, duration):
        if len(replay.gestures) == 11:
            raise KeyboardInterrupt("end of native evidence")
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(
            f"home-body-edge-{len(replay.gestures):02}"
        )

    replay.swipe_points = scroll
    try:
        with pytest.raises(KeyboardInterrupt, match="end of native evidence"):
            browser.advance()
        assert len(replay.gestures) == 11 and replay.taps == taps
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize(
    "problem",
    [
        "hidden_caption",
        "hidden_media",
        "missing_media",
        "media_reflow",
        "caption_reflow",
        "away_from_edge",
        "already_clipped",
        "changed_caption",
        "changed_owner",
        "duplicate_body",
        "viewport_drift",
        "overlay_drift",
        "short_caption",
    ],
)
def test_clipped_caption_refuses_incomplete_or_conflicting_evidence(problem):
    before, after = frames()
    old = next(m for m in before.navigation_modules if m.key[0] == "post_body")
    body = next(m for m in after.navigation_modules if m.key[0] == "post_body")
    caption, media = body.spans
    if problem == "hidden_caption":
        caption = replace(caption, visible=False)
    elif problem == "hidden_media":
        media = replace(media, visible=False)
    elif problem == "missing_media":
        body = replace(body, spans=(caption,))
    elif problem == "media_reflow":
        l, t, r, b = media.bounds
        media = replace(media, bounds=(l, t, r, b - 15))
    elif problem == "caption_reflow":
        l, t, r, b = caption.bounds
        caption = replace(caption, bounds=(l, t, r, b + 15))
    elif problem == "away_from_edge":
        l, t, r, b = caption.bounds
        caption = replace(caption, bounds=(l, t + 1, r, b))
    elif problem == "already_clipped":
        l, _, r, b = old.spans[0].bounds
        old = replace(
            old, spans=(replace(old.spans[0], bounds=(l, 136, r, b)), old.spans[1])
        )
    elif problem == "changed_caption":
        body = replace(body, key=("post_body", "Different native caption", "Reel"))
    elif problem == "changed_owner":
        old = replace(old, owner=("Fixture Source", ("19h•Shared with: Public",)))
        body = replace(body, owner=("Different Creator", ("19h•Shared with: Public",)))
    elif problem == "viewport_drift":
        after = replace(after, viewport=(0, 0, 1080, 2273))
    elif problem == "overlay_drift":
        after = replace(after, overlays=((0, 0, 1080, 135),))
    elif problem == "short_caption":
        old = replace(
            old,
            key=("post_body", "Short", "Reel"),
            spans=(replace(old.spans[0], text="Short"), old.spans[1]),
            text_anchors=("Short",),
        )
        body = replace(body, key=old.key, text_anchors=old.text_anchors)
        caption = replace(caption, text="Short")
    if problem != "missing_media":
        body = replace(body, spans=(caption, media))
    before = replace(before, navigation_modules=(old,))
    after = replace(
        after,
        navigation_modules=(body, body) if problem == "duplicate_body" else (body,),
    )
    assert motion(before, after) is None
