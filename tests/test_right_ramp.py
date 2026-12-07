"""Tests the right ramp: its base score, its streak, and adding power armor
time (modes/base, modes/power_armor)."""

from tests.test_vault_multiball import BallHelpers


class TestRightRamp(BallHelpers):

    def player(self):
        return self.machine.game.player

    def right_ramp(self, n=1, gap=.5):
        for _ in range(n):
            self.hit_and_release_switch('s_right_ramp')
            self.advance_time_and_run(gap)

    def scored(self, action):
        before = self.player().score
        action()
        return self.player().score - before

    def test_right_and_center_ramps_score(self):
        self.start_game_and_plunge()
        self.assertEqual(1000, self.scored(self.right_ramp))
        self.assertEqual(1000, self.scored(
            lambda: (self.hit_and_release_switch('s_center_ramp'),
                     self.advance_time_and_run(.5))))

    def test_second_right_ramp_in_five_seconds_starts_a_streak(self):
        self.start_game_and_plunge()
        self.mock_event('right_ramp_streak_award')
        self.right_ramp()
        self.assertEventNotCalled('right_ramp_streak_award')
        self.assertEqual(1, self.player().right_ramp_streak)
        self.advance_time_and_run(4)
        self.assertEqual(11000, self.scored(self.right_ramp))
        self.assertEventCalled('right_ramp_streak_award')
        self.assertEqual(2, self.player().right_ramp_streak)
        self.assertEqual(10000, self.player().right_ramp_streak_value)

    def test_streak_climbs_by_10000_up_to_100000(self):
        self.start_game_and_plunge()
        self.right_ramp(3)
        self.assertEqual(20000, self.player().right_ramp_streak_value)
        self.right_ramp(8)                  # 11 in a row
        self.assertEqual(100000, self.player().right_ramp_streak_value)
        self.right_ramp(2)                  # stays at the cap
        self.assertEqual(13, self.player().right_ramp_streak)
        self.assertEqual(100000, self.player().right_ramp_streak_value)

    def test_more_than_five_seconds_ends_the_streak(self):
        self.start_game_and_plunge()
        self.right_ramp(2)
        self.advance_time_and_run(6)
        self.assertEqual(0, self.player().right_ramp_streak)
        self.assertEqual(1000, self.scored(self.right_ramp))
        self.assertEqual(1, self.player().right_ramp_streak)

    def test_streak_does_not_carry_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)       # ball start save over
        self.right_ramp(2)
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(0, self.player().right_ramp_streak)


class TestRightRampArmor(BallHelpers):

    def player(self):
        return self.machine.game.player

    def engage(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)       # ball start save over
        for _ in range(3):
            self.post_event('power_armor_charge')
            self.advance_time_and_run(.1)
        self.assertEqual('armor', self.machine.state_machines.fusion_core.state)

    def timer(self):
        return self.machine.timers.power_armor_timer.ticks

    def test_right_ramp_adds_three_seconds_of_armor(self):
        self.engage()
        self.advance_time_and_run(5)
        before = self.timer()
        self.hit_and_release_switch('s_right_ramp')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 3, self.timer())
        self.assertEqual(self.timer(), self.player().armor_time)

    def test_armor_time_tops_out_at_30_seconds(self):
        self.engage()
        for _ in range(6):
            self.hit_and_release_switch('s_right_ramp')
            self.advance_time_and_run(.1)
        self.assertEqual(30, self.timer())

    def test_extended_armor_keeps_saving_drains(self):
        self.engage()
        self.advance_time_and_run(10)                 # 20 seconds left
        self.hit_and_release_switch('s_right_ramp')   # 23
        self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_right_ramp')   # 26
        self.advance_time_and_run(21)                 # past the old 20
        self.assertEqual('armor', self.machine.state_machines.fusion_core.state)
        self.assertTrue(self.machine.ball_saves.power_armor_save.enabled)
        self.advance_time_and_run(6)                  # time up
        self.assertEqual('core0', self.machine.state_machines.fusion_core.state)
        self.assertFalse(self.machine.ball_saves.power_armor_save.enabled)
