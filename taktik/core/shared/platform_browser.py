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
    """

    name: str
    unavailable_workflows: str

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
        message = f"Unsupported {self.name} action: {action}."
        return PlatformError(message, result=Result(Status.UNSUPPORTED, detail=message))

    def _current(self, observation, *, expanded=False):
        """The post on screen, once it is known to be the observed one."""
        view = self._view()
        if not self._same_post(view, observation, expanded=expanded):
            raise self._post_changed_error()
        return view

    @abstractmethod
    def _view(self):
        """Read the post the screen currently selects."""

    @abstractmethod
    def _same_post(self, view, observation, *, expanded):
        """Whether the view is the observed post; `expanded` accepts a caption opened since then."""

    @abstractmethod
    def _post_changed_error(self):
        """The platform's error for an action whose post is no longer on screen."""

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
