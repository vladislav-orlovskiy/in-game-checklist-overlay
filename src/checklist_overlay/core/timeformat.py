"""Short human-readable durations for the progress line."""

from datetime import timedelta


def format_remaining(remaining: timedelta) -> str:
    """``7h 12m`` under a day, ``3d 7h`` from a day up; never less than ``1m``."""
    total_minutes = max(1, int(remaining.total_seconds() // 60))
    days, minutes_left = divmod(total_minutes, 24 * 60)
    hours, minutes = divmod(minutes_left, 60)
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"
