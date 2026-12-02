"""Unparsed native Photo layouts remain discovery leads without input authority."""

import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import pytest
from unit.social_media.facebook.replay import xml

from scripts.lab.facebook_soak_candidates import CandidateStore, inventory


@pytest.mark.parametrize("kind", ["audio", "plain", "ai", "no-comments"])
def test_raw_native_photo_is_preserved_before_public_selection(tmp_path, kind):
    raw = xml(f"reel-photo-{kind}-metadata")
    offers = []
    (tmp_path / "native.xml").write_text(raw)
    store = CandidateStore(
        SimpleNamespace(output=tmp_path),
        SimpleNamespace(offer=lambda *args: offers.append(args)),
        {"audit_only": True},
    )
    store.raw(raw, {"kind": "hierarchy", "file": "native.xml"})
    assert len(offers) == 1 and offers[0][0] == "reels_photo"
    detail = json.loads(Path(offers[0][1]["path"]).read_text())
    candidate = detail["detail"]
    assert candidate["tentative"] and candidate["input_authority"] is False
    assert candidate["workflow"] == "reels"
    assert candidate["photo"]["bounds"] == "[0,136][1080,2120]"
    store.raw(raw, {"kind": "hierarchy", "file": "native.xml"})
    assert len(offers) == 1


@pytest.mark.parametrize(
    "variant",
    [
        "home_selected",
        "hidden_photo",
        "foreign_photo",
        "authored_photo",
        "interactive_photo",
        "duplicate_photo",
        "outside_card",
        "covered",
        "foreign_ancestor",
        "disabled_ancestor",
    ],
)
def test_photo_raw_lead_requires_native_reels_media_context(variant):
    root = ET.fromstring(xml("reel-photo-plain-metadata"))
    photo = next(n for n in root.iter("node") if n.get("content-desc") == "Photo")
    parents = {child: parent for parent in root.iter() for child in parent}
    if variant == "home_selected":
        for node in root.iter("node"):
            if node.get("content-desc", "").startswith(("Home, tab", "Reels, tab")):
                node.set(
                    "selected",
                    str(node.get("content-desc").startswith("Home, tab")).lower(),
                )
    elif variant == "hidden_photo":
        photo.set("visible-to-user", "false")
    elif variant == "foreign_photo":
        photo.set("package", "foreign.app")
    elif variant == "authored_photo":
        photo.set("class", "android.widget.TextView")
    elif variant == "interactive_photo":
        photo.set("clickable", "true")
    elif variant == "duplicate_photo":
        parents[photo].append(deepcopy(photo))
    elif variant in {"foreign_ancestor", "disabled_ancestor"}:
        parents[photo].set(
            "package" if variant == "foreign_ancestor" else "enabled",
            "foreign.app" if variant == "foreign_ancestor" else "false",
        )
    elif variant == "outside_card":
        parents[photo].remove(photo)
        root.append(photo)
    else:
        cover = deepcopy(root[0])
        cover.set("package", "foreign.overlay")
        cover.set("bounds", "[0,136][1080,2120]")
        root.append(cover)
    assert not any(
        c["case"] == "reels_photo"
        for c in inventory(ET.tostring(root, encoding="unicode"))["candidates"]
    )


def test_unknown_photo_metadata_is_a_lead_without_public_adoption():
    from taktik.core.social_media.facebook.ui.screen import read_screen

    root = ET.fromstring(xml("reel-photo-plain-metadata"))
    avatar = next(
        n
        for n in root.iter("node")
        if n.get("content-desc", "").startswith("View Fixture")
    )
    avatar.set("content-desc", "Unrecognized native avatar role")
    avatar.set("text", "")
    raw = ET.tostring(root, encoding="unicode")
    assert not read_screen(raw, (1080, 2340)).posts
    candidate = next(
        c for c in inventory(raw)["candidates"] if c["case"] == "reels_photo"
    )
    assert candidate["public_adoption"] is False
    assert candidate["input_authority"] is False
