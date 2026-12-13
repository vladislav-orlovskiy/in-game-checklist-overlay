"""Resets at local midnight: daily every day, weekly on Monday."""

from datetime import datetime, time, timedelta

from checklist_overlay.core.resetschedule import ResetSchedule
from checklist_overlay.models import ResetPeriod

_ONE_DAY = timedelta(days=1)
_ONE_WEEK = timedelta(days=7)


class LocalMidnightResetSchedule(ResetSchedule):
    """Daily lists reset at 00:00 local time, weekly lists at 00:00 on Monday."""

    def last_boundary(self, period: ResetPeriod, now: datetime) -> datetime | None:
        midnight = datetime.combine(now.date(), time())
        match period:
            case ResetPeriod.DAILY:
                return midnight
            case ResetPeriod.WEEKLY:
                return midnight - timedelta(days=now.weekday())
            case ResetPeriod.NONE:
                return None

    def next_boundary(self, period: ResetPeriod, now: datetime) -> datetime | None:
        last = self.last_boundary(period, now)
        if last is None:
            return None
        step = _ONE_DAY if period is ResetPeriod.DAILY else _ONE_WEEK
        return last + step
