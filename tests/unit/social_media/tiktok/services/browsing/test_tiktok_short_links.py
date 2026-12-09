"""A copied TikTok link is a direct post URL or a short link that redirects to one."""

from unittest.mock import Mock

import pytest
import requests

from taktik.core.shared.browsing import PlatformError
from taktik.core.social_media.tiktok.services.browsing import short_links
from taktik.core.social_media.tiktok.services.browsing.browser import TikTok

POST = "https://www.tiktok.com/@creator/video/123"


class Redirects:
    """Stands in for requests.Session over a table of link -> (status, location)."""

    def __init__(self, table, requested):
        self.table = table
        self.requested = requested

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get(self, link, **options):
        assert options["allow_redirects"] is False
        self.requested.append(link)
        if isinstance(self.table[link], Exception):
            raise self.table[link]
        status, location = self.table[link]
        return Response(status, location)


class Response:
    def __init__(self, status_code, location):
        self.status_code = status_code
        self.headers = {"location": location} if location else {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Web:
    def __init__(self):
        self.table = {}
        self.requested = []

    def __setitem__(self, link, outcome):
        self.table[link] = outcome


@pytest.fixture
def web(monkeypatch):
    web = Web()
    monkeypatch.setattr(
        short_links.requests, "Session", lambda: Redirects(web.table, web.requested)
    )
    return web


def test_a_direct_link_resolves_without_touching_the_network(web):
    assert short_links.resolve_copied_link(f"{POST}?is_copy_url=1") == POST
    assert web.requested == []


def test_a_short_link_follows_its_redirects_to_the_post(web):
    web["https://vm.tiktok.com/ZN1/"] = (302, "https://www.tiktok.com/t/ZN1")
    web["https://www.tiktok.com/t/ZN1"] = (301, f"{POST}?_r=1")
    assert short_links.resolve_copied_link("see https://vm.tiktok.com/ZN1/") == POST


def test_a_redirect_off_tiktok_is_not_followed(web):
    web["https://vm.tiktok.com/ZN1/"] = (302, "https://evil.test/@a/video/1")
    assert short_links.resolve_copied_link("https://vm.tiktok.com/ZN1/") is None
    assert web.requested == ["https://vm.tiktok.com/ZN1/"]


def test_a_short_link_that_does_not_redirect_names_no_post(web):
    web["https://vt.tiktok.com/ZN1/"] = (200, None)
    assert short_links.resolve_copied_link("https://vt.tiktok.com/ZN1/") is None


def test_a_redirect_loop_gives_up_after_the_limit(web):
    web["https://vm.tiktok.com/a"] = (302, "https://vm.tiktok.com/a")
    assert short_links.resolve_copied_link("https://vm.tiktok.com/a") is None
    assert len(web.requested) == short_links.MAX_REDIRECTS


def test_text_with_no_tiktok_link_names_no_post(web):
    assert short_links.resolve_copied_link("https://example.com/x") is None
    assert short_links.resolve_copied_link(None) is None
    assert web.requested == []


def test_a_network_failure_is_a_platform_error(web):
    web["https://vm.tiktok.com/ZN1/"] = requests.ConnectionError("down")
    with pytest.raises(PlatformError, match="Could not resolve the copied post URL."):
        short_links.resolve_copied_link("https://vm.tiktok.com/ZN1/")


def test_a_short_link_followed_by_prose_punctuation_is_requested_without_it(web):
    web["https://vm.tiktok.com/ZN1/"] = (302, POST)
    assert short_links.resolve_copied_link("see https://vm.tiktok.com/ZN1/.") == POST
    assert web.requested == ["https://vm.tiktok.com/ZN1/"]


def test_the_tiktok_browser_resolves_a_copied_link_through_its_short_links(web):
    web["https://vm.tiktok.com/ZN1/"] = (302, POST)
    phone = Mock(read=lambda what: (1080, 2400), selector_platforms=("tiktok",))
    browser = TikTok(phone, set())
    assert browser.resolve_copied_link("https://vm.tiktok.com/ZN1/") == POST
