"""The For You items the TikTok reader skips are named by the catalogues, not by the reader.

An ad, a LIVE preview and a people suggestion are each found by the catalogue list the legacy
workflows read too (`ad_label`, `live_preview`, `suggestion_page_indicator`), so the browser
routes them as an ad, a LIVE or a suggestion instead of stopping on an unknown screen.

The screens are real captures, anonymized: TikTok 46.9.3 in English (an organic For You video)
and TikTok 43.1.4 in French (an organic For You video, a « Personnes que tu pourrais connaître »
card of the For You feed, the new followers page). No capture shows the English labels: each
English screen is the organic English video with that label added (derived).
"""

import pytest
from lxml import etree
from unit.paths import CORE
from unit.shared.captured_screen_phone import CapturedScreenPhone

from taktik.core.shared.device.ui_dump import parse_ui_dump
from taktik.core.shared.ui.geometry import nodes
from taktik.core.social_media.tiktok.services.browsing.browser import TikTok
from taktik.core.social_media.tiktok.ui.posts import PACKAGE, excluded_content
from taktik.core.social_media.tiktok.ui.selectors.locales import set_active_locale
from taktik.core.social_media.tiktok.ui.selectors.shell.popups import POPUP_SELECTORS
from taktik.core.social_media.tiktok.ui.selectors.surfaces.video.state import (
    VIDEO_STATE_SELECTORS,
)

FIXTURES = CORE / "tests/unit/social_media/tiktok/fixtures"
WIDTH, HEIGHT = 1080, 2400


def capture(name):
    return (FIXTURES / f"{name}.xml").read_text(encoding="utf-8")


EN_VIDEO = capture("tt4693_en_for_you_video")
FR_VIDEO = capture("tt4314_fr_for_you_video")
FR_PEOPLE_CARD = capture("tt4314_fr_feed_people_card")
FR_NEW_FOLLOWERS = capture("tt4314_fr_new_followers")


def with_label(xml, **attributes):
    root = etree.fromstring(xml.encode("utf-8"))
    host = next(n for n in root.iter("node") if n.get("package") == PACKAGE)
    label = {
        "text": "",
        "content-desc": "",
        "resource-id": "",
        "class": "android.widget.TextView",
        "package": PACKAGE,
        "bounds": "[40,400][700,460]",
    }
    label.update({name.replace("_", "-"): value for name, value in attributes.items()})
    etree.SubElement(host, "node", label)
    return etree.tostring(root, encoding="unicode")


def root_of(xml):
    return etree.fromstring(xml.encode("utf-8"))


def answers(selectors, xml):
    return bool(nodes(root_of(xml), selectors, (0, 0, WIDTH, HEIGHT)))


@pytest.fixture
def english():
    set_active_locale("en")
    yield
    set_active_locale(None)


@pytest.fixture
def french():
    set_active_locale("fr")
    yield
    set_active_locale(None)


def ad_label():
    return VIDEO_STATE_SELECTORS.ad_label


def live_preview():
    return VIDEO_STATE_SELECTORS.live_preview


def suggestion_page():
    return POPUP_SELECTORS.suggestion_page_indicator


ENGLISH_LABELS = [
    (ad_label, {"text": "Sponsored"}, "ad"),
    (ad_label, {"text": "Shop now"}, "ad"),
    (ad_label, {"text": "TikTok Shop"}, "ad"),
    (live_preview, {"content_desc": "Watch LIVE, demo_host"}, "live"),
    (live_preview, {"text": "Tap to watch LIVE"}, "live"),
    (suggestion_page, {"text": "People you may know"}, "suggestion"),
    (suggestion_page, {"text": "Suggested accounts"}, "suggestion"),
]


def viewing_screen(xml):
    phone = CapturedScreenPhone(
        {"screen": xml},
        "screen",
        size=(WIDTH, HEIGHT),
        package=PACKAGE,
        selector_platforms=TikTok.selector_platforms,
    )
    return TikTok(phone.phone, {"for_you"}).viewing_screen()[0]


@pytest.mark.parametrize("catalogue, label, kind", ENGLISH_LABELS)
def test_an_english_label_is_found_by_its_catalogue(english, catalogue, label, kind):
    screen = with_label(EN_VIDEO, **label)
    assert answers(catalogue(), screen)
    assert excluded_content(root_of(screen), WIDTH, HEIGHT)
    assert viewing_screen(screen) == kind


def test_an_organic_english_video_is_none_of_them(english):
    for catalogue, _, _ in ENGLISH_LABELS:
        assert not answers(catalogue(), EN_VIDEO)
    assert viewing_screen(EN_VIDEO) == "post"


def test_the_french_people_card_of_the_feed_is_a_suggestion(french):
    assert answers(suggestion_page(), FR_PEOPLE_CARD)
    assert excluded_content(root_of(FR_PEOPLE_CARD), WIDTH, HEIGHT)
    assert viewing_screen(FR_PEOPLE_CARD) == "suggestion"


def test_the_french_suggestion_label_answers_on_the_feed_card_only(french):
    # The new followers page shows the same `rdt` id on its rows, under other names.
    assert not answers(suggestion_page(), FR_NEW_FOLLOWERS)
    assert not answers(suggestion_page(), FR_VIDEO)


def test_an_english_shop_now_button_is_not_an_ad_label(english):
    screen = with_label(EN_VIDEO, text="Shop now", **{"class": "android.widget.Button"})
    assert not nodes(parse_ui_dump(screen), ad_label(), (0, 0, WIDTH, HEIGHT))
    assert viewing_screen(screen) == "post"
