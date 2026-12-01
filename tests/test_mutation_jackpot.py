"""Tests the mutation jackpot that runs during mutation multiball."""

from tests import test_mutation_multiball


class TestMutationJackpot(test_mutation_multiball.TestMutationMultiball):

    # don't rerun the inherited mutation multiball tests here
    test_ten_spins_fill_one_rad = None
    test_full_meter_starts_mutation_multiball = None
    test_mutation_multiball_uses_trough_before_vault = None
    test_mutation_multiball_releases_vault_when_trough_empty = None
    test_vault_lock_back_on_after_mutation_multiball = None

    def jackpot(self):
        return self.machine.game.player.mutation_jackpot

    def spin(self, times):
        for _ in range(times):
            self.hit_and_release_switch('s_rspinner')
            self.advance_time_and_run(.1)

    def start_mutation_multiball(self):
        self.start_game_and_plunge()
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()
        self.assertModeRunning('mutation_jackpot')

    def test_not_running_outside_multiball(self):
        self.start_game_and_plunge()
        self.assertModeNotRunning('mutation_jackpot')
        self.assertLightColor('cross4', 'off')

    def cross4_colors(self):
        seen = set()
        for _ in range(8):
            self.advance_time_and_run(.1)
            seen.add(str(self.machine.lights['cross4'].get_color()))
        return seen

    def test_crosshair_flashes_only_with_a_jackpot(self):
        self.start_mutation_multiball()
        # nothing built yet: dark
        self.assertEqual({'(0, 0, 0)'}, self.cross4_colors())
        self.spin(1)
        self.assertEqual({'(255, 0, 0)', '(0, 0, 0)'}, self.cross4_colors())
        # keeps flashing as it builds
        self.spin(3)
        self.assertEqual({'(255, 0, 0)', '(0, 0, 0)'}, self.cross4_colors())
        # collected: dark until the spinner builds it again
        self.hit_and_release_switch('s_center_ramp')
        self.assertEqual({'(0, 0, 0)'}, self.cross4_colors())
        self.spin(1)
        self.assertEqual({'(255, 0, 0)', '(0, 0, 0)'}, self.cross4_colors())
        for light in ('cross1', 'cross2', 'cross3', 'cross5', 'cross6',
                      'cross7'):
            self.assertLightColor(light, 'off')

    def test_spins_build_jackpot(self):
        self.start_mutation_multiball()
        self.assertEqual(0, self.jackpot())
        self.spin(5)
        self.assertEqual(2500, self.jackpot())

    def ramp(self, switch):
        score = self.machine.game.player.score
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)
        return self.machine.game.player.score - score

    def test_center_ramp_collects_and_resets(self):
        self.start_mutation_multiball()
        self.spin(3)
        self.assertGreaterEqual(self.ramp('s_center_ramp'), 1500)
        self.assertEqual(0, self.jackpot())
        self.assertEqual(1, self.machine.game.player.mutation_jackpots_collected)
        # the JACKPOT! burst shows what was collected
        self.assertEqual(1500, self.machine.game.player.last_mutation_jackpot)

    def test_side_ramps_do_not_collect(self):
        self.start_mutation_multiball()
        self.spin(3)
        for ramp in ('s_left_ramp', 's_right_ramp'):
            self.ramp(ramp)
            self.assertEqual(1500, self.jackpot(), ramp)
        self.assertEqual(0, self.machine.game.player.mutation_jackpots_collected)

    def test_must_rebuild_before_collecting_again(self):
        self.start_mutation_multiball()
        self.spin(2)
        self.ramp('s_center_ramp')
        # nothing built since: the center ramp pays no jackpot
        self.assertLess(self.ramp('s_center_ramp'), 1000)
        self.assertEqual(1, self.machine.game.player.mutation_jackpots_collected)
        self.spin(4)
        self.assertGreaterEqual(self.ramp('s_center_ramp'), 2000)
        self.assertEqual(2, self.machine.game.player.mutation_jackpots_collected)

    def test_ramp_without_multiball_collects_nothing(self):
        self.start_game_and_plunge()
        self.spin(3)
        self.hit_and_release_switch('s_center_ramp')
        self.advance_time_and_run(.1)
        self.assertEqual(0, self.machine.game.player.mutation_jackpots_collected)

    def test_ends_with_multiball(self):
        self.start_mutation_multiball()
        self.advance_time_and_run(15)   # shoot again over
        self.drain_ball()
        self.assertEqual(1, self.machine.game.balls_in_play)
        self.assertModeNotRunning('mutation_jackpot')
        self.assertLightColor('cross4', 'off')
