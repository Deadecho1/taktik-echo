"""Selectors for media content on TikTok video pages."""

from dataclasses import dataclass, field
from typing import List

from taktik.core.social_media.tiktok.ui.selectors.surfaces.video._shared import resource_ids, resource_ids_with
from taktik.core.social_media.tiktok.ui.selectors.locales import L


@dataclass
class VideoMediaSelectors:
    """Selectors for playable media and descriptive metadata."""

    _sound_button_base: List[str] = field(default_factory=lambda: [
        *resource_ids("nhe"),
    ])

    @property
    def sound_button(self) -> List[str]:
        return self._sound_button_base + L("video_media.sound_button")

    caption_collapse: List[str] = field(default_factory=lambda: [
        '//*[contains(@resource-id, ":id/tv_toggle")][@text="less"]',
    ])

    #: The caption toggle, whichever way it reads: `more` collapsed, `less` expanded.
    caption_toggle: List[str] = field(default_factory=lambda: [
        '//*[@resource-id="com.zhiliaoapp.musically:id/tv_toggle"]',
    ])

    #: The expanded photo caption sheet: its author, its description and its title.
    photo_caption_sheet: List[str] = field(default_factory=lambda: [
        '//*[@resource-id="com.zhiliaoapp.musically:id/snd"]',
    ])
    photo_caption_author: List[str] = field(default_factory=lambda: [
        '//*[@resource-id="com.zhiliaoapp.musically:id/k35"]',
    ])
    photo_caption_title: List[str] = field(default_factory=lambda: [
        '//*[@resource-id="com.zhiliaoapp.musically:id/sob"]',
    ])

    #: The publication date, exactly as the screen writes it: `· 06-12`, `· Il y a 7 h`. A
    #: LABEL, not a date — parsing it into one would invent a precision TikTok does not give.
    #: Measured on four captured video screens, one match each, on a readable id.
    #: It is one third of a post's stable identity (`database/tiktok_post_identity.py`), the
    #: link being useless for that: TikTok mints a new short link on every copy.
    post_time: List[str] = field(default_factory=lambda: [
        '//*[contains(@resource-id, ":id/tv_post_time")]',
    ])

    video_description: List[str] = field(default_factory=lambda: [*resource_ids("desc")])

    @property
    def description_more_labels(self) -> List[str]:
        """The word after the ellipsis that ends a truncated caption ("…more", "…plus")."""
        return L("video_media.description_more_labels")

    @property
    def description_expand_labels(self) -> List[str]:
        """Those of the words above whose caption the bot taps open. The tap lands on the caption's
        centre, which can be a hashtag: a language is added here only once a run has proven it."""
        return L("video_media.description_expand_labels")

    video_container: List[str] = field(default_factory=lambda: [
        *resource_ids_with("long_press_layout", xpath_filter='[@content-desc="Video"]'),
        *resource_ids_with("long_press_layout", xpath_filter='[@content-desc="Vid\u00e9o"]'),
        *resource_ids("gy_"),
        '//android.view.View[@content-desc="Video"]',
        '//android.view.View[@content-desc="Vid\u00e9o"]',
    ])

    player_view: List[str] = field(default_factory=lambda: [*resource_ids("player_view")])


VIDEO_MEDIA_SELECTORS = VideoMediaSelectors()
