"""Android's permission prompt is declined "Don't allow" by one shared step, whatever app asked.

The prompt is the captured Android 12 camera prompt (`permission_prompts.py`); the app under it is
a real dump of Instagram 410's reel editor, anonymized: Instagram is the caller here, not YouTube.
"""

import pytest
from unit.paths import CORE
from unit.shared.device.permission_prompts import (
    CAPTURED_DENY,
    CAPTURED_OWNER,
    CAPTURED_PROMPT,
    FIRST_ASK_DENY,
    PromptOverAppPhone,
    prompt_variant,
)

from taktik.core.shared.device import permissions
from taktik.core.shared.device.permissions import decline_permission_prompt

INSTAGRAM_REEL_EDITOR = (
    CORE / "tests/unit/social_media/instagram/fixtures/ig410_en_reel_editor.xml"
).read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def no_reaction_pause(monkeypatch):
    monkeypatch.setattr(permissions.time, "sleep", lambda *_: None)


def test_instagram_declines_the_camera_prompt_over_its_own_screen():
    phone = PromptOverAppPhone(CAPTURED_PROMPT, INSTAGRAM_REEL_EDITOR)
    said = []

    declined = decline_permission_prompt(phone, log=lambda level, message: said.append(message))

    assert declined is True
    assert phone.tapped == [f"{CAPTURED_OWNER}:id/{CAPTURED_DENY}"]
    assert phone.prompt is None
    question = "Autoriser Instagram à prendre des photos et enregistrer des vidéos\xa0?"
    assert said == [f"Permission prompt declined: {question}"]


@pytest.mark.parametrize(
    "owner, deny",
    [
        (CAPTURED_OWNER, FIRST_ASK_DENY),
        ("com.google.android.permissioncontroller", FIRST_ASK_DENY),
        ("com.google.android.permissioncontroller", CAPTURED_DENY),
        ("com.android.packageinstaller", FIRST_ASK_DENY),
    ],
    ids=["first_ask", "google_first_ask", "google_second_ask", "android_9_installer"],
)
def test_every_refusal_id_of_the_prompt_is_tapped(owner, deny):
    phone = PromptOverAppPhone(prompt_variant(owner=owner, deny=deny), INSTAGRAM_REEL_EDITOR)

    assert decline_permission_prompt(phone) is True
    assert phone.tapped == [f"{owner}:id/{deny}"]


def test_no_prompt_touches_nothing():
    phone = PromptOverAppPhone(None, INSTAGRAM_REEL_EDITOR)

    assert decline_permission_prompt(phone, wait_s=0.0) is False
    assert phone.tapped == []


def test_the_same_ids_under_an_app_package_are_not_a_prompt():
    foreign = prompt_variant(owner="com.instagram.android")
    phone = PromptOverAppPhone(foreign, INSTAGRAM_REEL_EDITOR)

    assert decline_permission_prompt(phone, wait_s=0.0) is False
    assert phone.tapped == []


def test_a_prompt_that_ignores_the_tap_is_tapped_once():
    phone = PromptOverAppPhone(CAPTURED_PROMPT, INSTAGRAM_REEL_EDITOR, stuck=True)

    assert decline_permission_prompt(phone, settle_s=0.0) is True
    assert phone.tapped == [f"{CAPTURED_OWNER}:id/{CAPTURED_DENY}"]


def test_a_person_reads_the_prompt_before_declining(monkeypatch):
    phone = PromptOverAppPhone(CAPTURED_PROMPT, INSTAGRAM_REEL_EDITOR)
    pauses = []
    monkeypatch.setattr(
        permissions.time, "sleep", lambda seconds: pauses.append((seconds, len(phone.tapped)))
    )

    decline_permission_prompt(phone)

    reading_pause, taps_before = pauses[0]
    assert 0.6 <= reading_pause <= 1.5
    assert taps_before == 0
