"""Tests Radstorm, the ramp hurry-up (modes/radstorm)."""

from tests.test_vault_multiball import BallHelpers


class TestRadstorm(BallHelpers):

    RAMPS = ('s_left_ramp', 's_center_ramp', 's_right_ramp')
    RAMP_CROSSHAIRS = ('cross2', 'cross4', 'cross6')

    def player(self):
        return self.machine.game.player

    def ramp(self, n=1, switch='s_left_ramp'):
        for _ in range(n):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.5)

    def rads(self):
        return self.machine.state_machines.rad_meter_status.state

    def start_storm(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        self.ramp(5)
        self.assertModeRunning('radstorm')

    def colors_over(self, light, seconds=1.0):
        seen = set()
        for _ in range(int(seconds / .05)):
            self.advance_time_and_run(.05)
            seen.add(str(self.machine.lights[light].get_color()))
        return seen

    def test_five_left_ramps_start_a_storm(self):
        self.start_game_and_plunge()
        for n in range(1, 5):
            self.ramp()
            self.assertEqual(n, self.player().radstorm_ramps)
        self.assertModeNotRunning('radstorm')
        self.ramp()
        self.assertModeRunning('radstorm')
        self.assertEqual(0, self.player().radstorm_ramps)
        self.assertTrue(self.player().radstorm_value >= 490000)

    def test_center_and_right_ramps_dont_count(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.ramp(5, 's_center_ramp')
        self.ramp(2, 's_right_ramp')
        self.assertEqual(0, self.player().radstorm_ramps)
        self.assertModeNotRunning('radstorm')

    def test_ramps_flash_during_the_storm(self):
        self.start_storm()
        for c in self.RAMP_CROSSHAIRS:
            seen = self.colors_over(c, .8)
            self.assertIn('(170, 255, 0)', seen, c)
            self.assertIn('(0, 0, 0)', seen, c)

    def test_any_ramp_collects_the_falling_value(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for n, switch in enumerate(self.RAMPS, 1):
            with self.subTest(ramp=switch):
                self.ramp(5)
                self.assertModeRunning('radstorm')
                self.advance_time_and_run(10)
                value = self.player().radstorm_value
                # 500,000 falling by 16,000 a second
                self.assertTrue(320000 <= value <= 360000, value)
                before = self.player().score
                self.hit_and_release_switch(switch)
                self.advance_time_and_run(.1)
                self.assertModeNotRunning('radstorm')
                self.assertEqual(value, self.player().radstorm_last_collect)
                self.assertEqual(n, self.player().radstorms_collected)
                # the storm's value plus the ramp's own base scoring
                self.assertTrue(self.player().score - before >= value)
                self.assertEqual(0, self.player().radstorm_ramps,
                                 "the collecting ramp doesn't count")
                self.advance_time_and_run(3)

    def test_storm_blows_over_with_no_award(self):
        self.start_storm()
        self.advance_time_and_run(20)
        self.assertModeRunning('radstorm')
        # 5 seconds left: 100,000 + 5 x 16,000
        self.assertEqual(180000, self.player().radstorm_value)
        before = self.player().score
        self.advance_time_and_run(6)
        self.assertModeNotRunning('radstorm')
        self.assertEqual(before, self.player().score)
        self.assertEqual(0, self.player().radstorms_collected)

    def test_storm_doses_the_rad_meter(self):
        self.start_storm()
        self.assertEqual('rads0', self.rads())
        self.advance_time_and_run(5.5)
        self.assertEqual('rads1', self.rads())
        self.advance_time_and_run(20)    # blows over: 4 doses + 1 at the end
        self.assertModeNotRunning('radstorm')
        self.assertEqual('rads5', self.rads())

    def test_quick_collect_takes_no_rads(self):
        self.start_storm()
        self.advance_time_and_run(3)
        self.ramp()
        self.assertModeNotRunning('radstorm')
        self.advance_time_and_run(30)
        self.assertEqual('rads0', self.rads())

    def test_storm_can_fill_the_meter_for_mutation_multiball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for _ in range(8):
            self.post_event('logicblock_rad_level_counter_complete')
            self.advance_time_and_run(.1)
        self.assertEqual('rads8', self.rads())
        self.ramp(5)
        self.assertModeRunning('radstorm')
        self.advance_time_and_run(11)     # two doses: rads10
        self.assertModeRunning('mutation_jackpot')
        self.assertModeNotRunning('radstorm')   # multiball ends the storm

    def test_ramps_dont_count_during_a_storm(self):
        self.start_storm()
        self.post_event('radstorm_over')   # end it without collecting
        self.advance_time_and_run(.1)
        self.assertModeNotRunning('radstorm')
        self.assertEqual(0, self.player().radstorm_ramps)
        self.machine.modes.radstorm.start()
        self.advance_time_and_run(.1)
        self.post_event('left_ramp_hit')   # a ramp the storm doesn't see
        self.advance_time_and_run(.1)
        self.assertEqual(0, self.player().radstorm_ramps)

    def test_ramps_dont_count_during_vats(self):
        self.start_game_and_plunge()
        self.machine.modes.vats.start()
        self.advance_time_and_run(.1)
        self.ramp(5)
        self.assertEqual(0, self.player().radstorm_ramps)
        self.assertModeNotRunning('radstorm')

    def test_ramp_progress_carries_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.ramp(3)
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(1)
        self.assertEqual(3, self.player().radstorm_ramps)
        self.ramp(2)
        self.assertModeRunning('radstorm')

    def test_storm_ends_with_the_ball(self):
        self.start_storm()
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertModeNotRunning('radstorm')
