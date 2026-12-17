import unittest
from dataclasses import replace

from examples.gateway_resume import Cause, Decision, GatewayState, Intent, decide

BLOCKED = GatewayState(
    intent=Intent.BLOCKED,
    cause=Cause.NETWORK,
    closed_at=0,
    attempts=0,
    last_attempt_at=None,
    maintenance_active=False,
    worker_running=False,
)


class DecideTest(unittest.TestCase):
    def test_owner_decisions_are_left_alone(self):
        for intent in (Intent.OPEN, Intent.PAUSED, Intent.SHUTDOWN):
            self.assertIs(decide(replace(BLOCKED, intent=intent), 1000), Decision.LEAVE)

    def test_maintenance_and_running_worker_are_left_alone(self):
        self.assertIs(decide(replace(BLOCKED, maintenance_active=True), 1000), Decision.LEAVE)
        self.assertIs(decide(replace(BLOCKED, worker_running=True), 1000), Decision.LEAVE)

    def test_integrity_and_unknown_causes_wait_for_a_person(self):
        for cause in (Cause.INTEGRITY, Cause.UNKNOWN, None):
            self.assertIs(decide(replace(BLOCKED, cause=cause), 1000), Decision.REFUSE)

    def test_backoff(self):
        self.assertIs(decide(BLOCKED, 4), Decision.WAIT)
        self.assertIs(decide(BLOCKED, 5), Decision.RESUME)
        second = replace(BLOCKED, attempts=1, last_attempt_at=5)
        self.assertIs(decide(second, 19), Decision.WAIT)
        self.assertIs(decide(second, 20), Decision.RESUME)
        later = replace(BLOCKED, attempts=6, last_attempt_at=200)
        self.assertIs(decide(later, 259), Decision.WAIT)
        self.assertIs(decide(later, 260), Decision.RESUME)

    def test_known_drift_is_repaired_first(self):
        self.assertIs(decide(replace(BLOCKED, cause=Cause.KNOWN_DRIFT), 5), Decision.REPAIR_THEN_RESUME)

    def test_transient_causes_resume(self):
        for cause in (Cause.NETWORK, Cause.HOST_RESTART, Cause.SLOW_HOST):
            self.assertIs(decide(replace(BLOCKED, cause=cause), 5), Decision.RESUME)


if __name__ == "__main__":
    unittest.main()
