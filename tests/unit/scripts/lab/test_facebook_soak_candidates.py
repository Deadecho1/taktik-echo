"""Raw discovery keeps native controls distinct from authored text and acceptance."""

import json
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import pytest
from unit.social_media.facebook.replay import xml as captured_xml

from scripts.lab.facebook_soak_candidates import CandidateStore, inventory, sha256
from scripts.lab.facebook_soak_registry import CaseRegistry

PACKAGE = "com.facebook.katana"


def node(
    parent,
    *,
    label="",
    kind="android.view.ViewGroup",
    rect="[0,136][1080,2274]",
    clickable=False,
    **extra,
):
    attributes = {
        "class": kind,
        "package": PACKAGE,
        "bounds": rect,
        "clickable": str(clickable).lower(),
        "enabled": "true",
        "visible-to-user": "true",
        "text": label,
    }
    return ET.SubElement(parent, "node", {**attributes, **extra})


def screen():
    root = ET.Element("hierarchy")
    window = node(root, kind="android.widget.FrameLayout", rect="[0,0][1080,2340]")
    content = node(window, **{"resource-id": "android:id/content"})
    node(root, rect="[0,0][1080,136]", package="com.android.systemui")
    node(root, rect="[0,2274][1080,2340]", package="com.android.systemui")
    return root, content


def card(content):
    scroll = node(content, scrollable="true")
    owner = node(scroll, rect="[0,400][1080,1900]")
    node(
        owner,
        label="More options for Astronomer's post",
        kind="android.widget.Button",
        rect="[950,400][1080,480]",
        clickable=True,
    )
    return owner


def xml(root):
    return ET.tostring(root, encoding="unicode")


def cases(root):
    return [item["case"] for item in inventory(xml(root))["candidates"]]


def search(content, tabs=("All", "Reels"), query="astronomy", selected="All"):
    node(
        content,
        label=query,
        kind="android.widget.EditText",
        rect="[100,136][900,250]",
        clickable=True,
    )
    for index, label in enumerate(tabs):
        node(
            content,
            kind="android.widget.TabWidget",
            rect=f"[{index * 140},260][{index * 140 + 130},350]",
            clickable=True,
            **{
                "content-desc": f"{label} search results, {index + 1} of {len(tabs)}",
                "selected": str(selected == label).lower(),
            },
        )


@pytest.mark.parametrize(
    "label",
    ["Photo 1 of 4, expand photo", "Photo 10 of 12, expand photo", "View all photos"],
)
def test_new_actionable_owned_gallery_is_tentative(label):
    root, content = screen()
    owner = card(content)
    node(
        owner,
        label=label,
        kind="android.widget.Button",
        rect="[0,500][540,1000]",
        clickable=True,
        actions="[16, 64]",
    )
    found = inventory(xml(root))["candidates"]
    assert [item["case"] for item in found] == ["gallery"]
    assert found[0]["tentative"] and not found[0]["input_authority"]
    assert found[0]["owner"]["menu"]["text"].startswith("More options for")


@pytest.mark.parametrize(
    "clickable,actions,label",
    [
        (False, "[64]", "Photo 1 of 4, expand photo"),
        (True, "[64]", "Photo 1 of 4, expand photo"),
        (True, "[16]", "Photo 0 of 4, expand photo"),
        (True, "[16]", "Photo 5 of 4, expand photo"),
        (True, "[16]", "Photo 1 of 1, expand photo"),
    ],
)
def test_non_actionable_and_invalid_album_tiles_do_not_offer(clickable, actions, label):
    root, content = screen()
    owner = card(content)
    node(
        owner,
        label=label,
        kind="android.widget.Button",
        rect="[0,500][540,1000]",
        clickable=clickable,
        actions=actions,
    )
    assert cases(root) == []


def test_unowned_control_does_not_borrow_another_card_menu():
    root, content = screen()
    card(content)
    node(content, label="View all photos", rect="[0,200][500,300]", clickable=True)
    assert cases(root) == []


@pytest.mark.parametrize(
    "label",
    [
        "Sponsored",
        "Paid partnership",
        "Why am I seeing this ad?",
        "My Sponsored Photo 1 of 4 is here",
    ],
)
def test_authored_labels_and_paid_partnership_are_not_ad_controls(label):
    root, content = screen()
    owner = card(content)
    node(owner, label=label, kind="android.widget.TextView", rect="[0,500][1000,600]")
    assert cases(root) == []


def test_source_owned_native_ad_control_is_tentative():
    root, content = screen()
    owner = card(content)
    node(
        owner,
        label="Why am I seeing this ad?",
        kind="android.widget.Button",
        rect="[0,500][1000,600]",
        clickable=True,
    )
    assert cases(root) == ["sponsored"]


def test_search_inventory_ignores_normal_system_insets_and_requires_actual_posts():
    root, content = screen()
    search(
        content, tabs=("All", "People", "Groups", "Events", "Pages", "Reels", "Places")
    )
    found = inventory(xml(root))
    assert found["search"]["query"] == "astronomy"
    assert found["search"]["category"] == "all"
    assert found["search"]["available_tabs"] == [
        "all",
        "people",
        "groups",
        "events",
        "pages",
        "reels",
        "places",
    ]
    assert found["candidates"] == []
    node(
        content, label="Posts", kind="android.widget.TextView", rect="[0,500][300,600]"
    )
    assert cases(root) == []


def test_real_posts_tab_is_discovery_without_renaming_selected_all():
    root, content = screen()
    search(content, tabs=("All", "Posts", "Reels"))
    found = inventory(xml(root))["candidates"]
    assert found[0]["case"] == "search_posts"
    assert found[0]["search"]["category"] == "all"
    assert found[0]["tentative"]


@pytest.mark.parametrize(
    "label",
    [
        "No results found",
        "We didn't find any results",
        "No results for astronomy",
        "We couldn’t find anything",
    ],
)
@pytest.mark.parametrize("kind", ["android.widget.TextView", "android.view.ViewGroup"])
def test_actual_empty_label_with_query_category_and_absence_is_only_tentative(
    label, kind
):
    root, content = screen()
    search(content)
    node(content, label=label, kind=kind, rect="[100,600][980,700]")
    found = inventory(xml(root))["candidates"]
    assert [item["case"] for item in found] == ["no_results"]
    assert found[0]["search"]["query"] == "astronomy"
    assert found[0]["search"]["category"] == "all"
    assert found[0]["result_controls"] == []
    assert found[0]["tentative"]


@pytest.mark.parametrize(
    "obstacle",
    ["result", "suggestion", "missing_label", "missing_query", "keyboard", "shade"],
)
def test_parser_absence_or_suggestions_or_occlusion_are_not_empty(obstacle):
    root, content = screen()
    search(content, query="" if obstacle == "missing_query" else "astronomy")
    if obstacle != "missing_label":
        node(
            content,
            label="No results found",
            kind="android.widget.TextView",
            rect="[100,600][980,700]",
        )
    if obstacle == "result":
        node(
            content,
            label="A Reel",
            kind="android.widget.Button",
            rect="[100,800][980,1600]",
            clickable=True,
        )
    if obstacle == "suggestion":
        node(
            content,
            label="Suggested for you",
            kind="android.widget.TextView",
            rect="[100,800][980,900]",
        )
    if obstacle in {"keyboard", "shade"}:
        node(
            root,
            rect="[0,1400][1080,2340]"
            if obstacle == "keyboard"
            else "[0,0][1080,2340]",
            package="com.google.android.inputmethod.latin"
            if obstacle == "keyboard"
            else "com.android.systemui",
        )
    assert "no_results" not in cases(root)


def test_bundle_is_immutable_deduplicated_and_never_auto_validates(tmp_path):
    root, content = screen()
    search(content, tabs=("All", "Posts"))
    raw = xml(root)
    output = tmp_path / "run"
    output.mkdir()
    registry = CaseRegistry(tmp_path / "campaign")
    store = CandidateStore(
        SimpleNamespace(output=output), registry, {"source": "binding"}
    )
    for index in range(2):
        name = f"read-{index}.xml"
        (output / name).write_text(raw)
        store.raw(raw, {"file": name, "kind": "hierarchy"})
    assert store.count == 1
    record = registry.snapshot()["search_posts"]
    assert record["status"] == "found"
    assert record["owner"] is None
    evidence = record["evidence"][0]
    assert sha256(evidence["path"]) == evidence["sha256"]
    bundle = json.loads(Path(evidence["path"]).read_text())
    (output / "read-0.xml").write_text("changed original")
    copied = Path(evidence["path"]).parent / "read-0.xml"
    assert copied.read_text() == raw
    assert bundle["files"][copied.name] == sha256(copied)
    assert bundle["coverage_credit"] is False


def test_native_shared_inventory_precedes_browser_adoption_and_preserves_attribution():
    found = inventory(captured_xml("home-shared-321"))
    shared = [item for item in found["candidates"] if item["case"] == "shared_post"]
    assert len(shared) == 1
    candidate = shared[0]
    assert candidate["outer"]["author_display_name"] == "Fixture Outer Author"
    assert candidate["outer"]["caption"] == "Outer"
    assert candidate["outer"]["destination_display_name"] == "Fixture Outer Destination"
    assert candidate["outer"]["metadata"] == "3h•Shared with: Public"
    assert candidate["shared_post"]["author_display_name"] == "Fixture Embedded Author"
    assert (
        candidate["shared_post"]["destination_display_name"]
        == "Fixture Embedded Destination"
    )
    assert candidate["shared_post"]["metadata"] == "AI content•5d•Shared with: Public"
    assert candidate["shared_post"]["caption_complete"] is False
    assert candidate["outer_controls"]
    assert candidate["embedded_bounds"]
    assert candidate["public_adoption"] is False
    assert candidate["input_authority"] is False
    assert candidate["tentative"] is True


def test_nested_native_content_uses_inset_for_discovery_without_ignoring_covers():
    root, content = screen()
    content.set("bounds", "[0,0][1080,2340]")
    inset = node(content, **{"resource-id": "android:id/content"})
    search(inset, tabs=("All", "Posts"))
    assert cases(root) == ["search_posts"]
    node(root, rect="[0,0][1080,2340]", package="com.android.systemui")
    assert cases(root) == []


@pytest.mark.parametrize(
    "change",
    [
        "profile_owner",
        "inner_control",
        "metadata",
        "wrapper",
        "outer_owner",
        "authored_arrow",
    ],
)
def test_unverified_shared_attribution_and_authored_arrows_never_offer(change):
    root = ET.fromstring(captured_xml("home-shared-321"))
    parents = {child: parent for parent in root.iter() for child in parent}
    menu = next(
        item
        for item in root.iter("node")
        if item.get("content-desc", "").startswith("More options for Fixture Outer")
    )
    header = parents[menu]
    outer = parents[header]
    inset = outer[2][0]
    inner_header = inset[0]
    if change == "profile_owner":
        inner_header[0].set("content-desc", "Different Person profile picture")
    elif change == "inner_control":
        inner_header[1][0].set("class", "android.widget.TextView")
    elif change == "metadata":
        inner_header.remove(inner_header[2])
    elif change == "wrapper":
        outer[2].remove(inset)
        outer.append(inset)
    elif change == "outer_owner":
        menu.set("content-desc", "More options for Different Person's post")
    elif change == "authored_arrow":
        outer.remove(outer[2])
        for attribute in ("text", "content-desc"):
            outer[1][0][0].set(
                attribute,
                "Fixture Embedded Author ▶︎ Fixture Embedded Destination shared a post",
            )
    assert "shared_post" not in cases(root)


def test_new_shared_evidence_preserves_the_already_running_owner(tmp_path):
    output = tmp_path / "run"
    output.mkdir()
    registry = CaseRegistry(tmp_path / "campaign")
    registry.offer("shared_post", {"path": "prior-parent-evidence"})
    registry.claim("shared_post", "m7_case_shared_post")
    store = CandidateStore(
        SimpleNamespace(output=output), registry, {"source": "binding"}
    )
    name = "read-shared.xml"
    data = captured_xml("home-shared-321")
    (output / name).write_text(data)
    store.raw(data, {"file": name, "kind": "hierarchy"})
    record = registry.snapshot()["shared_post"]
    assert record["status"] == "in_progress"
    assert record["owner"] == "m7_case_shared_post"
    assert len(record["evidence"]) == 2
    evidence = json.loads(Path(record["evidence"][-1]["path"]).read_text())
    assert evidence["detail"]["public_adoption"] is False
    assert evidence["coverage_credit"] is False
