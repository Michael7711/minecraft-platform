import unittest

from examples.on_demand import Action, IdlePolicy, IdleTracker, Observation, worlds_to_restore


def running(minutes_since_start=30, connections=0, listed_players=0, maintenance=False):
    return Observation(True, minutes_since_start, connections, listed_players, False, maintenance)


def asleep(wake_requested=False, maintenance=False):
    return Observation(False, 0, 0, 0, wake_requested, maintenance)


class IdleTrackerTest(unittest.TestCase):
    def setUp(self):
        self.tracker = IdleTracker(IdlePolicy(idle_minutes=15, start_grace_minutes=10))

    def test_sleeps_after_idle_period(self):
        self.assertIs(self.tracker.step(running(), 0), Action.NONE)
        self.assertIs(self.tracker.step(running(), 14), Action.NONE)
        self.assertIs(self.tracker.step(running(), 15), Action.SLEEP)

    def test_player_joining_resets_idle_time(self):
        self.tracker.step(running(), 0)
        self.tracker.step(running(connections=1, listed_players=1), 10)
        self.assertIs(self.tracker.step(running(), 11), Action.NONE)
        self.assertIs(self.tracker.step(running(), 25), Action.NONE)
        self.assertIs(self.tracker.step(running(), 26), Action.SLEEP)

    def test_bots_keep_world_awake(self):
        for minute in range(0, 120, 5):
            self.assertIs(self.tracker.step(running(listed_players=2), minute), Action.NONE)

    def test_start_grace_period(self):
        self.assertIs(self.tracker.step(running(minutes_since_start=2), 0), Action.NONE)
        self.assertIs(self.tracker.step(running(minutes_since_start=9), 20), Action.NONE)

    def test_no_sleep_during_maintenance(self):
        self.tracker.step(running(), 0)
        self.assertIs(self.tracker.step(running(maintenance=True), 30), Action.NONE)

    def test_wake_on_join_attempt(self):
        self.assertIs(self.tracker.step(asleep(wake_requested=True), 0), Action.WAKE)
        self.assertIs(self.tracker.step(asleep(), 0), Action.NONE)

    def test_wake_deferred_during_maintenance(self):
        self.assertIs(self.tracker.step(asleep(wake_requested=True, maintenance=True), 0), Action.DEFER_WAKE)

    def test_policy_bounds(self):
        with self.assertRaises(ValueError):
            IdlePolicy(idle_minutes=1)
        with self.assertRaises(ValueError):
            IdlePolicy(idle_minutes=500)


class RestoreTest(unittest.TestCase):
    def test_only_worlds_stopped_unexpectedly_come_back(self):
        self.assertEqual(worlds_to_restore({"survival", "creative"}, {"creative"}), {"survival"})
        self.assertEqual(worlds_to_restore(set(), set()), set())


if __name__ == "__main__":
    unittest.main()
