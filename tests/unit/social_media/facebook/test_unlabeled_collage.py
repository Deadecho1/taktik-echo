"""Unlabeled collage counters must not replace retained caption identity."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml

from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def captured(name):
    return read_screen(xml("home-unlabeled-collage-" + name), (1080, 2340))


def test_collage_overlay_preserves_caption_owner_and_motion():
    before, after = captured("before"), captured("after")
    old, new = before.posts[0], after.posts[0]
    assert old.content_key == new.content_key
    assert old.navigation_key == new.navigation_key
    assert new.navigation_key[2] == (old.caption + "… more",)
    assert all(span.text != "+11" for span in new.navigation_spans)
    assert motion(before, after) == -311
    assert new.context["album_count"] is None


@pytest.mark.parametrize(
    "change",
    [
        "missing_image",
        "labeled_image",
        "image_geometry",
        "tile_geometry",
        "extra_child",
        "nested_overlay",
        "overlay_clickable",
        "tile_not_clickable",
        "tile_label",
        "tile_wrong_class",
        "image_clickable",
        "image_wrong_class",
        "collage_label",
        "collage_clickable",
        "collage_wrong_class",
        "absent_other_images",
        "only_one_other_image",
        "other_image_not_clickable",
        "other_image_label",
        "other_image_nested",
        "overlapping_other_image",
        "extra_collage_child",
        "detached_tile",
    ],
)
def test_ambiguous_collage_structure_preserves_authored_plus_number(change):
    root = etree.fromstring(xml("home-unlabeled-collage-after").encode())
    counter = root.xpath('.//*[@text="+11"]')[0]
    tile, image = counter.getparent(), counter.getparent()[0]
    collage = tile.getparent()
    if change == "missing_image":
        tile.remove(image)
    elif change == "labeled_image":
        image.set("content-desc", "Unidentified image")
    elif change == "image_geometry":
        image.set("bounds", "[677,2054][1036,2340]")
    elif change == "tile_geometry":
        tile.set("bounds", "[675,2054][1036,2340]")
    elif change == "extra_child":
        tile.append(deepcopy(image))
    elif change == "nested_overlay":
        wrapper = deepcopy(tile)
        wrapper[:] = []
        wrapper.append(counter)
        tile.append(wrapper)
    elif change == "overlay_clickable":
        counter.set("clickable", "true")
    elif change == "tile_not_clickable":
        tile.set("clickable", "false")
    elif change == "tile_label":
        tile.set("content-desc", "Authored image caption")
    elif change == "tile_wrong_class":
        tile.set("class", "android.view.View")
    elif change == "image_clickable":
        image.set("clickable", "true")
    elif change == "image_wrong_class":
        image.set("class", "android.view.View")
    elif change == "collage_label":
        collage.set("content-desc", "Authored gallery")
    elif change == "collage_clickable":
        collage.set("clickable", "true")
    elif change == "collage_wrong_class":
        collage.set("class", "android.view.View")
    elif change == "absent_other_images":
        collage[:] = [tile]
    elif change == "only_one_other_image":
        collage[:] = [collage[0], tile]
    elif change == "other_image_not_clickable":
        collage[0].set("clickable", "false")
    elif change == "other_image_label":
        collage[0].set("content-desc", "Authored neighboring image")
    elif change == "other_image_nested":
        collage[0].append(deepcopy(image))
    elif change == "overlapping_other_image":
        collage[0].set("bounds", collage[1].get("bounds"))
    elif change == "extra_collage_child":
        collage.append(deepcopy(counter))
    elif change == "detached_tile":
        collage.getparent().append(tile)
    post = read_screen(etree.tostring(root), (1080, 2340)).posts[0]
    assert "+11" in post.navigation_key[2]
    assert (
        motion(captured("before"), read_screen(etree.tostring(root), (1080, 2340)))
        is None
    )


@pytest.mark.parametrize(
    "owner", ["overlay", "image", "tile", "collage", "other_image"]
)
@pytest.mark.parametrize(
    "attribute,value", [("package", "other.app"), ("enabled", "false")]
)
def test_collage_requires_native_enabled_ownership(owner, attribute, value):
    root = etree.fromstring(xml("home-unlabeled-collage-after").encode())
    counter = root.xpath('.//*[@text="+11"]')[0]
    tile = counter.getparent()
    scopes = {
        "overlay": counter,
        "image": tile[0],
        "tile": tile,
        "collage": tile.getparent(),
        "other_image": tile.getparent()[0],
    }
    scopes[owner].set(attribute, value)
    post = read_screen(etree.tostring(root), (1080, 2340)).posts[0]
    assert "+11" in post.navigation_key[2]


@pytest.mark.parametrize(
    "change", ["caption", "metadata", "author", "conflicting_motion"]
)
def test_recognized_overlay_does_not_weaken_source_or_motion_checks(change):
    root = etree.fromstring(xml("home-unlabeled-collage-after").encode())
    if change == "caption":
        node = root.xpath(
            './/*[starts-with(@text,"Captured fixture collage caption")]'
        )[0]
        for attribute in ("text", "content-desc"):
            node.set(attribute, "A different authored caption… more")
    elif change == "metadata":
        node = root.xpath('.//*[contains(@content-desc,"Shared with:")]')[0]
        for attribute in ("text", "content-desc"):
            if node.get(attribute):
                node.set(attribute, node.get(attribute).replace("10h", "11h"))
    elif change == "author":
        for node in root.iter():
            for attribute in ("text", "content-desc"):
                if node.get(attribute):
                    node.set(
                        attribute,
                        node.get(attribute).replace(
                            "Fixture Collage Author", "Different Author"
                        ),
                    )
    else:
        node = root.xpath(
            './/*[starts-with(@text,"Captured fixture collage caption")]'
        )[0]
        for descendant in node.getparent().getparent().iter():
            left, top, right, bottom = bounds(descendant)
            descendant.set("bounds", f"[{left},{top + 10}][{right},{bottom + 10}]")
    after = read_screen(etree.tostring(root), (1080, 2340))
    assert "+11" not in after.posts[0].navigation_key[2]
    assert motion(captured("before"), after) is None
