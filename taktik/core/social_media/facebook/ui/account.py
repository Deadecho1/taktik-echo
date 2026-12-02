"""Account references are native profile URLs, never names or share tokens."""

import re
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlsplit


def canonical_profile(value):
    if not isinstance(value, str) or re.search(r"[\s\\\x00-\x1f]", value):
        raise ValueError("Invalid Facebook profile reference.")
    parsed = urlsplit(value)
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {"facebook.com", "www.facebook.com", "m.facebook.com"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port is not None
        or parsed.fragment
    ):
        raise ValueError("Expected a native Facebook profile reference.")
    path = parsed.path.strip("/")
    query = parse_qsl(parsed.query, keep_blank_values=True)
    if (
        path == "profile.php"
        and len(query) == 1
        and query[0][0] == "id"
        and re.fullmatch(r"[1-9][0-9]*", query[0][1])
    ):
        return "https://www.facebook.com/profile.php?id=" + query[0][1]
    reserved = {
        "share",
        "reel",
        "reels",
        "watch",
        "home.php",
        "profile.php",
        "groups",
        "pages",
        "people",
        "login",
        "search",
        "settings",
        "photo",
        "photo.php",
        "story.php",
        "permalink.php",
    }
    if query or path.lower() in reserved or not re.fullmatch(r"[A-Za-z0-9.]{5,}", path):
        raise ValueError("A share token or display name cannot identify an account.")
    return "https://www.facebook.com/" + path.lower()


@dataclass(frozen=True)
class FacebookAccount:
    profile_url: str
    display_name: str | None = None

    def __post_init__(self):
        object.__setattr__(self, "profile_url", canonical_profile(self.profile_url))
        if self.display_name is not None and not self.display_name.strip():
            raise ValueError("Expected display names must not be empty.")
