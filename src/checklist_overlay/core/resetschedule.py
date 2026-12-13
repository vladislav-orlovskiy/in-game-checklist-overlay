"""Interface for deciding when checklists reset."""

from abc import ABC, abstractmethod
from datetime import datetime

from checklist_overlay.models import Checklist, ResetPeriod


class ResetSchedule(ABC):
    """Knows when daily and weekly resets happen.

    Subclass it to follow a specific game's reset times instead.
    """

    @abstractmethod
    def last_boundary(self, period: ResetPeriod, now: datetime) -> datetime | None:
        """The most recent reset moment at or before ``now``; ``None`` for no reset."""

    @abstractmethod
    def next_boundary(self, period: ResetPeriod, now: datetime) -> datetime | None:
        """The next reset moment after ``now``; ``None`` for no reset."""

    def is_due(self, checklist: Checklist, now: datetime) -> bool:
        """``True`` when a reset moment has passed since the checklist last reset."""
        boundary = self.last_boundary(checklist.reset_period, now)
        never_reset = checklist.last_reset is None
        if boundary is None or never_reset:
            return False
        return checklist.last_reset < boundary
