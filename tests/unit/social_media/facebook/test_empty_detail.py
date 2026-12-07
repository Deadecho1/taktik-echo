"""Unavailable native detail text must never earn source or reading credit."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running, startup

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)


@pytest.fixture
def selected(monkeypatch):
    replay, browser, source = running(monkeypatch, xml("home-empty-detail-source"))
    assert source.author_display_name == "Fixture Detail Creator"
    replay.transitions["captured-home", "more"] = "home-empty-detail"
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, source


def test_native_detail_without_text_is_unsupported_and_invalidates(selected):
    replay, browser, source = selected
    coverage = Coverage()
    with pytest.raises(
        InteractionError, match="Native detail caption is unavailable"
    ) as error:
        check_caption(browser, source, coverage=coverage)
    assert error.value.result.status == Status.UNSUPPORTED
    assert replay.taps == ["more"]
    assert not replay.gestures
    assert replay.screen == "home-empty-detail"
    assert not browser.browsing_valid
    assert coverage.missing({"read_more", "long_caption"}) == [
        "long_caption",
        "read_more",
    ]


@pytest.mark.parametrize(
    "change", ["author", "audience", "body", "ambiguous", "shared"]
)
def test_unavailable_text_does_not_hide_changed_or_ambiguous_source(selected, change):
    from copy import deepcopy

    replay, browser, source = selected
    root = etree.fromstring(xml("home-empty-detail").encode())
    options = root.xpath(
        './/*[@content-desc="More options for Fixture Detail Creator’s post"]'
    )[0]
    if change == "author":
        for node in root.iter("node"):
            for attr in ("text", "content-desc"):
                node.set(
                    attr,
                    node.get(attr, "").replace(
                        "Fixture Detail Creator", "Different Creator"
                    ),
                )
    elif change == "audience":
        for node in root.iter("node"):
            for attr in ("text", "content-desc"):
                node.set(
                    attr,
                    node.get(attr, "").replace(
                        "1d•Shared with: Public", "2d•Shared with: Friends"
                    ),
                )
    elif change == "ambiguous":
        card = options.getparent()
        card.addnext(deepcopy(card))
    elif change == "shared":
        region = root.xpath('.//*[@bounds="[33,468][1014,1544]"]')[0]
        control = deepcopy(options)
        control.set("content-desc", "More options for Fixture Shared’s post")
        control.set("bounds", "[900,500][1014,600]")
        region.append(control)
    else:
        region = root.xpath('.//*[@bounds="[33,468][1014,1544]"]')[0]
        label = "Different native detail caption"
        etree.SubElement(
            region,
            "node",
            **{
                "class": "android.view.ViewGroup",
                "package": "com.facebook.katana",
                "text": label,
                "content-desc": label,
                "bounds": "[33,468][1014,800]",
                "visible-to-user": "true",
                "clickable": "false",
                "enabled": "true",
            },
        )
    replay.screens["home-empty-detail"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError) as error:
        browser.read_more(source)
    assert error.value.result.status != Status.UNSUPPORTED
    assert replay.taps == ["more"]
    assert not browser.browsing_valid


def test_recovery_after_unavailable_caption_creates_a_new_occurrence(selected):
    replay, browser, source = selected
    deadline = replay.now + 100
    replay.phone.configure(deadline=deadline)
    coverage = Coverage()
    with pytest.raises(InteractionError) as error:
        check_caption(browser, source, coverage=coverage)
    assert error.value.result.status == Status.UNSUPPORTED
    assert replay.taps == ["more"]
    replay.transitions["home-empty-detail", "Close"] = "captured-home"
    replay.screens["captured-home"] = startup(xml("home-empty-detail-source"))
    browser.recover()
    recovered = browser.observe()
    assert browser.browsing_valid
    assert recovered.source_key == source.source_key
    assert recovered.identity != source.identity
    assert replay.phone._deadline == deadline
    assert coverage.missing({"read_more", "long_caption"}) == [
        "long_caption",
        "read_more",
    ]


@pytest.mark.parametrize(
    "failure", ["account", "cancel", "deadline", "foreground", "version"]
)
def test_failed_recovery_does_not_validate_the_unavailable_caption(selected, failure):
    replay, browser, source = selected
    with pytest.raises(InteractionError) as error:
        browser.read_more(source)
    assert error.value.result.status == Status.UNSUPPORTED
    replay.transitions["home-empty-detail", "Close"] = "captured-home"
    replay.screens["captured-home"] = startup(xml("home-empty-detail-source"))
    if failure == "account":
        replay.screens["own-settings-link"] = xml("own-settings-link").replace(
            "100000000000001", "100000000000002"
        )
    elif failure == "cancel":
        replay.phone.configure(cancelled=lambda: True)
    elif failure == "deadline":
        replay.phone.configure(deadline=replay.now)
    elif failure == "foreground":
        replay.app_current = lambda: {
            "package": "com.example.other",
            "activity": ".MainActivity",
        }
    else:
        replay.version_code += 1
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        failure, InteractionError
    )
    with pytest.raises(expected):
        browser.recover()
    assert not browser.browsing_valid
