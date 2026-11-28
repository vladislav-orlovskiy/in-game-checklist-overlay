"""Closed sets of values used by the models."""

from enum import StrEnum


class ListStyle(StrEnum):
    """How a checklist tab draws its item markers. Switched from the overlay."""

    NUMBERED = "numbered"
    BULLET = "bullet"


class ResetPeriod(StrEnum):
    """When a checklist tab unticks all its items automatically."""

    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
