"""Shared observations with local occurrence identity and explicit inspection."""

from uuid import uuid4

from taktik.core.shared.browsing import (
    PLATFORM_ACTIONS,
    PLATFORM_WORKFLOWS,
    ActionResult,
    FeedEmpty,
    PostObservation,
)
from taktik.core.social_media.facebook.services.browsing.version import FacebookError

from .navigation import Facebook, unsupported


class FacebookBrowser:
    name = "facebook"

    def __init__(self, phone, enabled_workflows):
        self.enabled = set(enabled_workflows)
        if not self.enabled or not self.enabled <= set(PLATFORM_WORKFLOWS[self.name]):
            raise ValueError("Facebook supports Home, search and Reels.")
        self.phone = phone
        self.browser = Facebook(phone)
        self.workflow = None
        self.target = ""
        self.search_tab = "posts"
        self._occurrence = 0
        self._session_id = uuid4().hex
        self._account = None
        self._retained = {}

    @property
    def browsing_valid(self):
        return self.browser.browsing_valid

    def _new_occurrence(self):
        self._occurrence += 1
        self._retained.clear()

    def _record_verified_context(self):
        self._account = self.browser.verified_account
        self.workflow = self.browser.workflow
        self.target = self.browser.query
        self.search_tab = self.browser.search_tab
        self._new_occurrence()

    def start(self, account, workflow, target="", *, search_tab="posts"):
        if workflow not in self.enabled:
            raise ValueError("Facebook workflow is not enabled.")
        self._retained.clear()
        self.browser.start(account, workflow, query=target, search_tab=search_tab)
        self._record_verified_context()

    def transition(self, workflow, target="", *, search_tab="posts"):
        with self.browser._operation():
            if not self.browsing_valid:
                raise FacebookError("Recover Facebook before transitioning.")
            if (workflow, target, search_tab) != (
                self.workflow,
                self.target,
                self.search_tab,
            ):
                self.start(self._account, workflow, target, search_tab=search_tab)

    def recover(self):
        self._retained.clear()
        self.browser.recover()
        self._record_verified_context()

    def observe(self, frame_count=1, interval=1.0, previous=None):
        try:
            post = self.browser.observe()
        except BaseException:
            self._retained.clear()
            raise
        if post is None:
            raise FeedEmpty("Facebook has a recognized empty result.")
        identity = f"facebook:{self._session_id}:{self._occurrence}:{post.content_key}"
        if previous is not None and previous.identity != identity:
            self.browser.verified_account = None
            self._retained.clear()
            raise FacebookError("Facebook changed while gathering observations.")
        context = {
            **post.context,
            "caption_complete": post.caption_complete,
            "available_actions": [c.label for c in post.controls if c.label],
            "media": [
                {
                    "index": m.index if m.index is not None else i,
                    "kind": m.kind,
                    "bounds": m.bounds,
                    "total": m.total,
                }
                for i, m in enumerate(post.media)
            ],
        }
        retained = (
            self._retained
            if self._retained.get("source_key") == post.content_key
            else {}
        )
        context.update(retained.get("reports", {}))
        link = retained.get("link")
        if self.workflow == "search":
            context.update(search_query=self.target, search_tab=self.search_tab)
        return PostObservation(
            username="",
            caption=post.caption or "",
            identity=identity,
            workflow=self.workflow,
            platform=self.name,
            source_key=post.content_key,
            author_display_name=post.author_display_name,
            caption_type="full"
            if post.caption_complete is True
            else "truncated"
            if post.caption_complete is False
            else "unknown",
            media_type="album"
            if post.context.get("album_count")
            else post.media[0].kind
            if len(post.media) == 1
            else "album"
            if post.media
            else "text",
            post_context=context,
            frames=retained.get("frames", []),
            post_url=link.url if link else None,
            native_post_id=link.native_post_id if link else None,
        )

    def _selected(self, observation):
        current = self.observe()
        if (
            observation.platform != self.name
            or observation.identity != current.identity
        ):
            self.browser.verified_account = None
            self._retained.clear()
            raise FacebookError("The Facebook action refers to a stale occurrence.")
        return current

    def advance(self):
        self.browser.advance()
        self._new_occurrence()

    def act(self, action, observation):
        if action not in PLATFORM_ACTIONS[self.name]:
            raise unsupported("Unsupported Facebook action: " + action)
        self._selected(observation)
        actions = {
            "like": self.set_liked,
            "save": self.set_saved,
            "follow": self.follow,
            "unfollow": self.unfollow,
            "not_interested": self.not_interested,
            "read_more": self.read_more,
            "inspect": self.inspect,
            "inspect_profile": self.visit_profile,
            "inspect_thread": self.inspect_thread,
        }
        if action in actions:
            result = actions[action](observation)
            return result if isinstance(result, ActionResult) else ActionResult()
        return ActionResult()

    def set_liked(self, observation, selected=True):
        self._selected(observation)
        return self.browser.set_liked(selected)

    def set_saved(self, observation, selected=True):
        self._selected(observation)
        return self.browser.set_saved(selected)

    def saved_state(self, observation):
        self._selected(observation)
        return self.browser.saved_state()

    def follow(self, observation):
        self._selected(observation)
        return self.browser.set_following(True)

    def following_state(self, observation):
        self._selected(observation)
        return self.browser.following_state()

    def unfollow(self, observation):
        self._selected(observation)
        return self.browser.set_following(False)

    def not_interested(self, observation):
        self._selected(observation)
        result = self.browser.not_interested()
        if result.advanced:
            self._new_occurrence()
        return result

    def undo_feedback(self, observation):
        self._selected(observation)
        result = self.browser.undo_feedback()
        self._new_occurrence()
        return result

    def read_more(self, observation, *, max_scrolls=4):
        self._selected(observation)
        result = self.browser.read_more(max_scrolls=max_scrolls)
        self._retained.clear()
        self._retain(observation, "text_inspection", result)
        return result

    def _retain(self, observation, name, report):
        current = self.observe()
        if current.source_key != observation.source_key:
            raise FacebookError(
                "Inspection source changed before retaining its evidence."
            )
        self._retained["source_key"] = current.source_key
        self._retained.setdefault("reports", {})[name] = report

    def copy_link(self, observation):
        self._selected(observation)
        link = self.browser.copy_link()
        self._retained.update(source_key=observation.source_key, link=link)
        return link

    def inspect(self, observation, *, index=0, frame_count=1, interval=1.0):
        self._selected(observation)
        report = self.browser.inspect_media(
            index=index, frame_count=frame_count, interval=interval
        )
        self._retain(
            observation,
            "media_inspection",
            {k: v for k, v in report.items() if k != "frames"},
        )
        self._retained["frames"] = report["frames"]
        return report

    def visit_profile(self, observation):
        self._selected(observation)
        report = self.browser.visit_profile()
        self._retain(observation, "profile_inspection", report)
        return report

    def inspect_thread(self, observation, *, max_posts=10, max_scrolls=4):
        self._selected(observation)
        report = self.browser.inspect_thread(
            max_posts=max_posts, max_scrolls=max_scrolls
        )
        self._retain(observation, "thread_inspection", report)
        return report
