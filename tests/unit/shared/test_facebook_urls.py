"""Facebook direct IDs and opaque share references remain distinct."""

import pytest

from taktik.core.shared.post_urls import canonicalize


@pytest.mark.parametrize(
    "path,post_id",
    [
        ("reel/123", "123"),
        ("author/posts/pfbidAb12", "pfbidAb12"),
        ("author/videos/456", "456"),
        ("share/r/AbC123/", None),
        ("share/AbC123/", None),
        ("story.php?story_fbid=456&id=123", "456"),
        ("permalink.php?story_fbid=pfbidAbC&id=123", "pfbidAbC"),
        ("photo.php?fbid=123&set=a.456", "123"),
        ("watch/?v=123", "123"),
    ],
)
def test_supported_references_preserve_identity_queries(path, post_id):
    url, native_id = canonicalize("facebook", "https://m.facebook.com/" + path)
    assert native_id == post_id
    assert url.startswith("https://www.facebook.com/")
    if "?" in path:
        assert url.split("?", 1)[1] == path.split("?", 1)[1]


@pytest.mark.parametrize(
    "value",
    [
        "https://facebook.com.evil.test/reel/1",
        "https://@facebook.com/reel/1",
        "https://facebook.com:443/reel/1",
        "https://facebook.com/profile.php?id=1",
        "https://facebook.com/story.php?story_fbid=123",
        "https://facebook.com/story.php?story_fbid=123&id=1&id=2",
        "https://facebook.com/reel/0",
        "https://facebook.com/share/../1",
        "https://fb.watch/abc",
        "https://facebook.com/people/name/123",
        "https://facebook.com/reel/١٢٣",
    ],
)
def test_rejects_ambiguous_or_non_native_references(value):
    with pytest.raises(ValueError):
        canonicalize("facebook", value)
