"""Which snapshots an admin may roll a world back to.

A simplified example written for this case study.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Point:
    name: str
    taken_at: datetime
    saved: bool
    """True when the world confirmed a full save just before the snapshot."""


def rollback_choices(
    points: list[Point],
    now: datetime,
    window: timedelta,
    last_offsite_copy: datetime | None,
) -> list[Point]:
    """Return the points offered in game, newest first.

    Only recent points are offered. None may be older than the last off-site
    copy: rolling back past it would break the incremental chain that the
    off-site copy depends on, so going further back needs the owner.
    """
    oldest_allowed = now - window
    if last_offsite_copy is not None:
        oldest_allowed = max(oldest_allowed, last_offsite_copy)
    eligible = [p for p in points if oldest_allowed <= p.taken_at <= now]
    return sorted(eligible, key=lambda p: p.taken_at, reverse=True)


def describe(point: Point, now: datetime) -> str:
    minutes = int((now - point.taken_at).total_seconds() // 60)
    note = "" if point.saved else " (not saved: may miss the last few minutes)"
    return f"{minutes} min ago{note}"
