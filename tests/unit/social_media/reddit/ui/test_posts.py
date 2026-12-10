"""Feed items that browsing passes are named by the module they belong to."""

from lxml import etree
from unit.social_media.reddit.replay import xml

from taktik.core.social_media.reddit.ui.posts import read_item


def test_the_suggested_communities_header_alone_belongs_to_its_module():
    """Home holds the header inside the module; a community feed shows it as an item of its own
    above the module (run 06 of milestone 3), as read here from the Home capture."""
    root = etree.fromstring(xml("feed-communities").encode("utf-8"))
    (header,) = root.xpath('//node[@resource-id="communities_grid_header"]')

    item = read_item(header, community="fixture_sub_27")

    assert item.kind == "communities"
