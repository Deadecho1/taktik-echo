"""The contract every platform browser shares: its operations, capability checks and action guard."""

from abc import ABC, abstractmethod

from taktik.core.shared.browsing import (
    PLATFORM_ACTIONS,
    PLATFORM_WORKFLOWS,
    PlatformError,
)
from taktik.core.shared.phone_interaction._session import Phone, Result, Status


class PlatformBrowser(ABC):
    """Browsing of one registered platform, with actions guarded by content comparison.

    An action runs while the post on screen has the content of the observation it was decided on,
    however the feed got there. Otherwise that one action is discarded and browsing continues.

    By default the post on screen is a fresh observation, and it is the observed post when both
    carry the same platform and content key. A browser whose screen reads are cheaper, or whose
    content keys change while the post stays selected, overrides the guard hooks.
    """

    name: str
    display_name: str
    unavailable_workflows: str
    error_type = PlatformError
    post_changed_error_type = PlatformError

    @classmethod
    def connect(cls, serial, enabled_workflows):
        enabled = cls.checked_workflows(enabled_workflows)
        return cls(Phone.connect(serial), enabled)

    @classmethod
    def checked_workflows(cls, requested):
        enabled = set(requested)
        if not cls._workflows_available(enabled):
            raise ValueError(cls.unavailable_workflows)
        return enabled

    @classmethod
    def _workflows_available(cls, enabled):
        return bool(enabled) and enabled <= set(PLATFORM_WORKFLOWS[cls.name])

    def _require_action(self, action):
        if action not in PLATFORM_ACTIONS[self.name]:
            raise self._unsupported_action_error(action)

    def _unsupported_action_error(self, action):
        message = f"Unsupported {self.display_name} action: {action}."
        return self.error_type(
            message, result=Result(Status.UNSUPPORTED, detail=message)
        )

    def _current(self, observation, *, expanded=False):
        """The post on screen, once it is known to be the observed one."""
        view = self._view()
        if not self._same_post(view, observation, expanded=expanded):
            raise self._post_changed_error()
        return view

    def _view(self):
        """Read the post the screen currently selects."""
        return self.observe()

    def _same_post(self, view, observation, *, expanded):
        """Whether the view is the observed post; `expanded` accepts a caption opened since then."""
        # The default needs no `expanded` allowance: a browser whose expansion changes the
        # content key keeps the earlier key in `_accepted_keys`.
        return self._refers_to(observation, view.source_key)

    def _refers_to(self, observation, source_key):
        """Whether the observation names the post whose current content key is `source_key`."""
        return (
            observation.platform == self.name
            and observation.source_key in self._accepted_keys(source_key)
        )

    def _accepted_keys(self, source_key):
        """The observed content keys that still name the post shown under `source_key`."""
        return {source_key}

    def _post_changed_error(self):
        """The platform's error for an action whose post is no longer on screen."""
        return self.post_changed_error_type(
            f"The {self.display_name} decision does not refer to the current post."
        )

    @abstractmethod
    def start(self, account, workflow, target=""):
        """Verify the account, then open the workflow."""

    @abstractmethod
    def transition(self, workflow, target=""):
        """Move the verified session to another enabled workflow."""

    @abstractmethod
    def observe(self, frame_count=1, interval=1.0, previous=None):
        """Describe the selected post as a PostObservation."""

    @abstractmethod
    def act(self, action, observation):
        """Perform a registered action on the observed post."""

    @abstractmethod
    def advance(self):
        """Select the next post of the workflow."""
