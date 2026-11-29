from datetime import datetime

from checklist_overlay.core.localmidnightresetschedule import LocalMidnightResetSchedule
from checklist_overlay.core.timeformat import format_remaining
from checklist_overlay.models import Checklist, ResetPeriod

SCHEDULE = LocalMidnightResetSchedule()
THURSDAY_NOON = datetime(2026, 11, 26, 12, 0)


def test_daily_boundaries_are_local_midnight():
    assert SCHEDULE.last_boundary(ResetPeriod.DAILY, THURSDAY_NOON) == datetime(2026, 11, 26)
    assert SCHEDULE.next_boundary(ResetPeriod.DAILY, THURSDAY_NOON) == datetime(2026, 11, 27)


def test_weekly_boundaries_are_monday_midnight():
    assert SCHEDULE.last_boundary(ResetPeriod.WEEKLY, THURSDAY_NOON) == datetime(2026, 11, 23)
    assert SCHEDULE.next_boundary(ResetPeriod.WEEKLY, THURSDAY_NOON) == datetime(2026, 11, 30)


def test_no_reset_period_has_no_boundary():
    assert SCHEDULE.next_boundary(ResetPeriod.NONE, THURSDAY_NOON) is None


def test_due_only_after_a_boundary_passed():
    checklist = Checklist(
        name="Daily", reset_period=ResetPeriod.DAILY, last_reset=datetime(2026, 11, 25, 23, 0)
    )
    assert SCHEDULE.is_due(checklist, THURSDAY_NOON)
    checklist.last_reset = datetime(2026, 11, 26, 0, 30)
    assert not SCHEDULE.is_due(checklist, THURSDAY_NOON)


def test_format_remaining():
    assert format_remaining(datetime(2026, 11, 27) - THURSDAY_NOON) == "12h 0m"
    assert format_remaining(datetime(2026, 11, 30, 7) - THURSDAY_NOON) == "3d 19h"
    assert format_remaining(datetime(2026, 11, 26, 12, 0, 20) - THURSDAY_NOON) == "1m"
