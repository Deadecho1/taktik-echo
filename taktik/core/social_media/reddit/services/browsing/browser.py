"""Read-only Reddit Home observations, guarded by content comparison."""

from datetime import datetime
from uuid import uuid4

from taktik.core.shared.browsing import PLATFORM_ACTIONS, ActionResult, PostObservation
from taktik.core.shared.platform_browser import PlatformBrowser
from taktik.core.shared.ui.post_time import UTC, post_time_utc
from taktik.core.social_media.reddit.services.browsing.navigation import Reddit
from taktik.core.social_media.reddit.services.browsing.version import RedditError


class RedditBrowser(PlatformBrowser):
    name = "reddit"
    display_name = "Reddit"
    unavailable_workflows = "Reddit supports Home only."
    error_type = RedditError

    def __init__(self, phone, enabled_workflows):
        super().__init__(phone, enabled_workflows)
        self.browser = Reddit(phone)
        self.workflow = None
        self._occurrence = 0
        self._session_id = uuid4().hex

    @property
    def browsing_valid(self):
        return self.browser.browsing_valid

    def start(self, account, workflow, target=""):
        """Start as the account's username, with or without its `u/` prefix."""
        if workflow not in self.enabled:
            raise ValueError("Reddit workflow is not enabled.")
        self.browser.start(account, workflow, target)
        self.workflow = workflow
        self._occurrence += 1

    def _started_workflow(self):
        if self.workflow is None:
            raise RedditError("Start Reddit and verify its account first.")
        return self.workflow

    def transition(self, workflow, target=""):
        if not self.browsing_valid:
            raise RedditError("Recover Reddit before transitioning.")
        if (workflow, target) != (self.workflow, ""):
            raise ValueError(self.unavailable_workflows)

    def recover(self):
        self.browser.recover()
        self._occurrence += 1

    def advance(self):
        self.browser.advance()
        self._occurrence += 1

    def observe(self, frame_count=1, interval=1.0, previous=None):
        """The selected post; media frames come with the inspection milestone."""
        workflow = self._started_workflow()
        post = self.browser.observe()
        captured_at = datetime.now(UTC)
        self._require_same_post_while_gathering(previous, post.key)
        return PostObservation(
            username="",
            caption=post.body,
            identity=f"reddit:{self._session_id}:{self._occurrence}:{post.key}",
            workflow=workflow,
            like_count=post.score,
            post_time=post_time_utc(post.age, captured_at),
            platform=self.name,
            media_type=post.media_type,
            source_key=post.key,
            date_label=post.age,
            caption_type=post.caption_type,
            post_context=self._context(post),
            title=post.title,
            community=post.community,
        )

    def _context(self, post):
        context = {
            "score_label": post.score_label,
            "comment_count": post.comment_count,
            "repost_count": post.repost_count,
            "translation_available": post.translation_available,
            "available_actions": list(PLATFORM_ACTIONS[self.name]),
        }
        if passed := self.browser.passed_before(post.key):
            context["navigation_gaps"] = [
                {"basis": "skipped", "item": kind} for kind in passed
            ]
        if post.split_ambiguous:
            context["title_split"] = "ambiguous"
        return context

    def act(self, action, observation):
        """Skip and watch on the observed post; neither sends input."""
        self._require_action(action)
        self._current(observation)
        return ActionResult()
