"""Sleep and wake decisions for on-demand game worlds.

A simplified example written for this case study. It shows the decision rules,
not the production controller, which also manages locks, the stand-in server
and failure records.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Action(Enum):
    NONE = "none"
    SLEEP = "sleep"
    WAKE = "wake"
    DEFER_WAKE = "defer-wake"


@dataclass(frozen=True)
class Observation:
    """One look at a world, taken about once a minute."""

    running: bool
    minutes_since_start: float
    connections: int
    """Established game connections to the world."""
    listed_players: int
    """The server's own player list. Bots appear here but hold no connection."""
    wake_requested: bool
    """A stand-in recorded a join attempt while the world slept."""
    maintenance: bool
    """An update or storage operation holds the world."""


@dataclass(frozen=True)
class IdlePolicy:
    idle_minutes: int = 15
    start_grace_minutes: int = 10

    def __post_init__(self) -> None:
        if not 5 <= self.idle_minutes <= 240:
            raise ValueError("idle_minutes must be between 5 and 240")
        if self.start_grace_minutes < 0:
            raise ValueError("start_grace_minutes must not be negative")


class IdleTracker:
    """Tracks how long one world has been empty and decides what to do next."""

    def __init__(self, policy: IdlePolicy) -> None:
        self.policy = policy
        self._idle_since: float | None = None

    def step(self, observation: Observation, now_minutes: float) -> Action:
        if not observation.running:
            self._idle_since = None
            if not observation.wake_requested:
                return Action.NONE
            # Never start a world that maintenance is holding. The request
            # stays queued and the player is told to try again shortly.
            return Action.DEFER_WAKE if observation.maintenance else Action.WAKE

        if observation.maintenance or observation.minutes_since_start < self.policy.start_grace_minutes:
            self._idle_since = None
            return Action.NONE

        # Both signals must agree that nobody is there. Counting connections
        # alone would put a world to sleep while bots kept it busy.
        if observation.connections > 0 or observation.listed_players > 0:
            self._idle_since = None
            return Action.NONE

        if self._idle_since is None:
            self._idle_since = now_minutes
        if now_minutes - self._idle_since >= self.policy.idle_minutes:
            self._idle_since = None
            return Action.SLEEP
        return Action.NONE


def worlds_to_restore(awake_markers: set[str], running: set[str]) -> set[str]:
    """Return worlds to start again after a host or controller restart.

    The controller keeps an "awake" marker while a world runs and removes it
    only when it puts that world to sleep for being idle. A marker on a stopped
    world therefore means the world stopped for another reason, such as a
    reboot, and should come back. Worlds that were asleep stay asleep.
    """
    return awake_markers - running
