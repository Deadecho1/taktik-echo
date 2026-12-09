"""Platform-specific canonical public post identities, including photo posts."""

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING = {
    "igsh",
    "igshid",
    "fbclid",
    "share_app_id",
    "share_item_id",
    "share_link_id",
    "is_from_webapp",
    "sender_device",
    "web_id",
    "is_copy_url",
    "tt_from",
    "u_code",
    "timestamp",
    "_r",
    "_t",
    "lang",
    "refer",
    "referer_url",
    "referer_video_id",
    "enter_from",
}

# An Instagram link may carry the author before the kind; both spell the same post.
POST_PATHS = {
    "instagram": r"(?:/[A-Za-z0-9_.]+)?/(?P<kind>p|reel|reels|tv)/(?P<id>[A-Za-z0-9_-]+)/?",
    "tiktok": r"/@[A-Za-z0-9_.-]+/(?:video|photo)/(?P<id>\d+)/?",
}


def canonicalize(platform, value):
    if (
        not isinstance(value, str)
        or len(value) > 4096
        or re.search(r"[\s\\\x00-\x1f]", value)
    ):
        raise ValueError("Invalid public post URL.")
    parsed = urlsplit(value)
    if platform == "x":
        return _x_url(parsed)
    if platform == "facebook":
        return _facebook_url(parsed)
    host = (parsed.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or parsed.port
        or host != platform + ".com"
    ):
        raise ValueError("Post URL is outside the selected public platform.")
    pattern = POST_PATHS.get(platform)
    if pattern is None:
        raise ValueError("No public post URL rules for this platform.")
    found = re.fullmatch(pattern, parsed.path)
    if not found:
        raise ValueError("Expected a direct Instagram or TikTok post URL.")
    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key not in TRACKING and not key.startswith("utm_")
    ]
    path = (
        _instagram_path(found) if platform == "instagram" else parsed.path.rstrip("/")
    )
    return urlunsplit(("https", "www." + host, path, urlencode(query), "")), found["id"]


def post_link_in(platform, text):
    """The canonical post URL of the first direct post link inside free text, or None."""
    for candidate in re.findall(r"https://[^\s<>\"']+", text or ""):
        try:
            return canonicalize(platform, candidate.rstrip(".,)"))[0]
        except ValueError:
            continue
    return None


def _instagram_path(found):
    kind = "reel" if found["kind"] == "reels" else found["kind"]
    return f"/{kind}/{found['id']}/"


def _x_url(parsed):
    hosts = {
        "x.com",
        "www.x.com",
        "m.x.com",
        "twitter.com",
        "www.twitter.com",
        "mobile.twitter.com",
        "m.twitter.com",
    }
    if (
        parsed.scheme != "https"
        or parsed.hostname not in hosts
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port is not None
    ):
        raise ValueError("Post URL is outside the selected public platform.")
    found = re.fullmatch(
        r"/([A-Za-z0-9_]{1,15})/status/([1-9][0-9]{0,19})/?", parsed.path
    )
    if not found or int(found[2]) > 2**64 - 1:
        raise ValueError("Expected a direct X post URL with an author and native ID.")
    author, post_id = found.groups()
    if author.lower() == "i":
        raise ValueError("An authorless X status URL cannot identify a post author.")
    return f"https://x.com/{author}/status/{post_id}", post_id


def _facebook_url(parsed):
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {"facebook.com", "www.facebook.com", "m.facebook.com"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port is not None
    ):
        raise ValueError("Post URL is outside Facebook.")
    path = parsed.path.rstrip("/")
    query = parse_qsl(parsed.query, keep_blank_values=True)
    identity = {}
    for key, value in query:
        if key in {"id", "story_fbid", "fbid", "v", "set"}:
            if key in identity or not value:
                raise ValueError("Ambiguous Facebook link identity.")
            identity[key] = value
    native_id = None
    token = r"(?:[1-9][0-9]*|pfbid[A-Za-z0-9]+)"
    direct = re.fullmatch(r"/(?:reel|[A-Za-z0-9.]+/(?:posts|videos))/(" + token + r")", path)
    if direct:
        native_id = direct[1]
    elif re.fullmatch(r"/share/(?:[prv]/)?[A-Za-z0-9]+", path):
        pass
    elif path in {"/story.php", "/permalink.php"}:
        native_id = identity.get("story_fbid")
        if not re.fullmatch(r"[1-9][0-9]*", identity.get("id", "")):
            raise ValueError("Facebook story links require their owner ID.")
    elif path in {"/photo", "/photo.php"}:
        native_id = identity.get("fbid")
    elif path == "/watch":
        native_id = identity.get("v")
    else:
        raise ValueError("Unsupported Facebook post URL.")
    if not path.startswith("/share/") and (
        native_id is None or not re.fullmatch(token, native_id)
    ):
        raise ValueError("Facebook link has no valid native post identity.")
    query = [(k, v) for k, v in query if k not in TRACKING and not k.startswith("utm_")]
    return urlunsplit(("https", "www.facebook.com", path + ("/" if path.startswith("/share/") else ""), urlencode(query), "")), native_id
