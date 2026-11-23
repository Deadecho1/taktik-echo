"""Scoped native typing through Phone with simulated Android/IME transport."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.input import taktik_keyboard as keyboard
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


class SearchReplay(Replay):
    def __init__(self):
        super().__init__()
        self.query = "Search"
        self.submissions = []
        self.restored = False
        self.transitions["home", "Search Facebook"] = "search-entry"
        self.transitions["search-entry", "Search"] = lambda: None
        root = etree.fromstring(xml("search-all").encode())
        reel_tab = root.xpath(
            './/*[@class="android.widget.TabWidget" and starts-with(@content-desc,"Reels search results,")]'
        )[0].get("content-desc")
        self.transitions["search-all", reel_tab] = "search-reels"
        self.returns.update(
            {s: "home" for s in ["search-entry", "search-all", "search-reels"]}
        )

    def dump_hierarchy(self):
        value = super().dump_hierarchy()
        if self.screen.startswith("search"):
            root = etree.fromstring(value.encode())
            root.xpath('.//*[@class="android.widget.EditText"]')[0].set(
                "text", self.query
            )
            return etree.tostring(root, encoding="unicode")
        return value

    def press(self, key):
        if key == "enter":
            self.submissions.append(self.query)
            self.screen = "search-all"
        else:
            super().press(key)

    def click(self, x, y):
        if self.screen == "search-entry":
            self.transitions[self.screen, self.query or "Search"] = lambda: None
        super().click(x, y)


@pytest.fixture
def search(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = SearchReplay()
    monkeypatch.setattr(
        keyboard, "run_adb_shell", lambda *a: keyboard.TAKTIK_KEYBOARD_IME
    )
    monkeypatch.setattr(keyboard, "ensure_taktik_keyboard", lambda *a: True)

    def clear(*args):
        replay.query = ""
        return True

    def type_text(serial, value, **kwargs):
        replay.query += value
        return True

    def restore(*args):
        replay.restored = True
        return True

    monkeypatch.setattr(keyboard, "clear_text_with_taktik_keyboard", clear)
    monkeypatch.setattr(keyboard, "type_text_human", type_text)
    monkeypatch.setattr(keyboard, "restore_original_keyboard", restore)
    return replay, FacebookBrowser(replay.phone, {"home", "search"})


def test_search_unicode_replacement_category_and_multiple_observations(search):
    replay, browser = search
    for query in ["astronomy", "חלל and étoiles 🪐"]:
        if replay.submissions:
            browser.transition("search", query, search_tab="reels")
        else:
            browser.start(ACCOUNT, "search", query, search_tab="reels")
        source = browser.observe()
        assert source.post_context["search_query"] == query
        assert source.post_context["search_tab"] == "reels"
        for _ in range(3):
            browser.advance()
        assert browser.observe().identity != source.identity
    assert replay.submissions == ["astronomy", "חלל and étoiles 🪐"]
    replay.phone.close().require()
    assert replay.restored


def test_unavailable_posts_category_is_not_substituted_with_all(search):
    replay, browser = search
    with pytest.raises(InteractionError, match="Posts"):
        browser.start(ACCOUNT, "search", "astronomy")
    assert replay.screen == "search-all"
    assert not browser.browsing_valid
    replay.phone.close().require()
    assert replay.restored


def test_readback_mismatch_does_not_submit(search, monkeypatch):
    replay, browser = search
    monkeypatch.setattr(keyboard, "type_text_human", lambda *a, **kw: True)
    with pytest.raises(InteractionError, match="exact requested text"):
        browser.start(ACCOUNT, "search", "astronomy", search_tab="reels")
    assert not replay.submissions
    assert not browser.browsing_valid
    replay.phone.close().require()
    assert replay.restored
