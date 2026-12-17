"""Automatic reopening of a fail-closed public entrance.

A simplified example written for this case study. The production job works
from the gateway worker's own closure records. Reopening always repeats the
full set of readiness checks, so this policy only decides whether to try.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Intent(Enum):
    OPEN = "open"
    BLOCKED = "blocked"
    """Closed by a fault."""
    PAUSED = "paused"
    """Closed by the owner."""
    SHUTDOWN = "shutdown"
    """Closed by the owner."""


class Cause(Enum):
    NETWORK = "network"
    HOST_RESTART = "host-restart"
    SLOW_HOST = "slow-host"
    KNOWN_DRIFT = "known-drift"
    """A setting the platform is known to reset, which can be checked and put back."""
    INTEGRITY = "integrity"
    """Identity, release, admission or firewall state no longer matches."""
    UNKNOWN = "unknown"


class Decision(Enum):
    LEAVE = "leave"
    WAIT = "wait"
    RESUME = "resume"
    REPAIR_THEN_RESUME = "repair-then-resume"
    REFUSE = "refuse"


NEVER_RETRY = frozenset({Cause.INTEGRITY, Cause.UNKNOWN})
BACKOFF_MINUTES = (5, 15, 60)
"""Wait before the first, second and every later attempt."""


@dataclass(frozen=True)
class GatewayState:
    intent: Intent
    cause: Cause | None
    closed_at: float
    attempts: int
    last_attempt_at: float | None
    maintenance_active: bool
    worker_running: bool


def next_attempt_due(state: GatewayState) -> float:
    delay = BACKOFF_MINUTES[min(state.attempts, len(BACKOFF_MINUTES) - 1)]
    start = state.closed_at if state.last_attempt_at is None else state.last_attempt_at
    return start + delay


def decide(state: GatewayState, now_minutes: float) -> Decision:
    # Owner decisions and planned work are never overridden.
    if state.intent is not Intent.BLOCKED:
        return Decision.LEAVE
    if state.maintenance_active or state.worker_running:
        return Decision.LEAVE

    # Waiting cannot fix a changed identity or configuration. A person looks
    # at those. An unrecognised cause is treated the same way.
    if state.cause is None or state.cause in NEVER_RETRY:
        return Decision.REFUSE

    if now_minutes < next_attempt_due(state):
        return Decision.WAIT
    if state.cause is Cause.KNOWN_DRIFT:
        return Decision.REPAIR_THEN_RESUME
    return Decision.RESUME
