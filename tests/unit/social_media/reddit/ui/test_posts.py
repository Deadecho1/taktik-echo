"""Feed items that browsing passes are named by the module they belong to."""

from lxml import etree

from taktik.core.social_media.reddit.ui.posts import read_item

# The header of the Suggested communities module as a community feed shows it, an item of its own
# above the module (run 06 of milestone 3).
COMMUNITIES_HEADER = """
<node resource-id="communities_grid_header" clickable="true" bounds="[30,1281][690,1360]">
  <node text="Suggested communities" resource-id="communities_grid_title" bounds="[30,1307][667,1345]"/>
</node>
"""


def test_the_suggested_communities_header_of_a_community_feed_belongs_to_its_module():
    item = read_item(etree.fromstring(COMMUNITIES_HEADER), community="fixture_sub_27")

    assert (item.kind, item.bounds) == ("communities", (30, 1281, 690, 1360))
