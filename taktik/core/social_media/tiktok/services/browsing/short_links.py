"""Resolve a copied TikTok share link, which is often a short link, to its direct post URL."""

import re
from urllib.parse import urljoin, urlsplit

import requests

from taktik.core.shared.browsing import PlatformError
from taktik.core.shared.post_urls import post_link_in

SHORT_LINK_HOSTS = {"vm.tiktok.com", "vt.tiktok.com", "www.tiktok.com"}
TIKTOK_HOSTS = SHORT_LINK_HOSTS | {"m.tiktok.com", "tiktok.com"}
REDIRECT_STATUSES = (301, 302, 303, 307, 308)
MAX_REDIRECTS = 6
TIMEOUT_SECONDS = 15


def resolve_copied_link(value):
    direct = post_link_in("tiktok", value)
    if direct:
        return direct
    try:
        return _follow_short_links(value)
    except requests.RequestException as error:
        raise PlatformError("Could not resolve the copied post URL.") from error


def _follow_short_links(value):
    for candidate in re.findall(r"https://[^\s<>\"']+", value or ""):
        if urlsplit(candidate).hostname in SHORT_LINK_HOSTS:
            direct = _follow_redirects(candidate)
            if direct:
                return direct
    return None


def _follow_redirects(link):
    with requests.Session() as client:
        for _ in range(MAX_REDIRECTS):
            if not _is_plain_tiktok_link(link):
                return None
            direct = post_link_in("tiktok", link)
            if direct:
                return direct
            link = _redirect_target(client, link)
            if link is None:
                return None
    return None


def _redirect_target(client, link):
    with client.get(
        link, timeout=TIMEOUT_SECONDS, allow_redirects=False, stream=True
    ) as response:
        location = response.headers.get("location")
        if response.status_code not in REDIRECT_STATUSES or not location:
            return None
        return urljoin(link, location)


def _is_plain_tiktok_link(link):
    parts = urlsplit(link)
    return (
        parts.scheme == "https"
        and parts.hostname in TIKTOK_HOSTS
        and not (parts.username or parts.password or parts.port)
    )
