"""The Instagram home feed capture that tests outside the Instagram folder read, with its screen size.

A test that reads this capture through `home_feed_xml()` and sizes its phone with `HOME_FEED_WINDOW`
stays true when the capture is re-captured or renamed: both change here, together.
"""

from pathlib import Path

HOME_FEED = Path(__file__).parent / "fixtures" / "ig447_fr_home_feed.xml"
"""Instagram 447 in French on a Pixel 6a: the framed post's button row sits below the screen."""

HOME_FEED_WINDOW = (1080, 2400)


def home_feed_xml() -> str:
    return HOME_FEED.read_text(encoding="utf-8")
