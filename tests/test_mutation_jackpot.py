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
        # just the quests' white crosshairs (modes/quests)
        for light in ('cross2', 'cross4', 'cross6', 'cross7'):
            self.assertLightColor(light, 'white')

    def colors(self, light):
        seen = set()
        for _ in range(8):
            self.advance_time_and_run(.1)
            seen.add(str(self.machine.lights[light].get_color()))
        return seen

    ORANGE = {'(255, 102, 0)', '(0, 0, 0)'}
    CYAN = {'(0, 213, 255)', '(0, 0, 0)'}
    DARK = {'(0, 0, 0)'}
    RAMPS = ('cross2', 'cross4', 'cross6')

    def test_crosshairs_show_what_to_shoot(self):
        self.start_mutation_multiball()
        # nothing built yet: only the right spinner (build) flashes
        self.assertEqual(self.CYAN, self.colors('cross7'))
        for light in self.RAMPS:
            self.assertEqual(self.DARK, self.colors(light), light)
        # a jackpot to collect: all three ramps flash orange
        self.spin(1)
        for light in self.RAMPS:
            self.assertEqual(self.ORANGE, self.colors(light), light)
        self.assertEqual(self.CYAN, self.colors('cross7'))
        # collected: ramps dark until the spinner builds it again
        self.hit_and_release_switch('s_left_ramp')
        self.advance_time_and_run(.6)     # the hit burst on the ramp
        for light in self.RAMPS:
            self.assertEqual(self.DARK, self.colors(light), light)
        for light in ('cross1', 'cross3', 'cross5'):
            self.assertLightColor(light, 'off')

    def test_spins_build_jackpot(self):
        self.start_mutation_multiball()
        self.assertEqual(0, self.jackpot())
        self.spin(5)
        self.assertEqual(25000, self.jackpot())

    def ramp(self, switch):
        score = self.machine.game.player.score
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)
        return self.machine.game.player.score - score

    def test_center_ramp_collects_and_resets(self):
        self.start_mutation_multiball()
        self.spin(3)
        self.assertGreaterEqual(self.ramp('s_center_ramp'), 15000)
        self.assertEqual(0, self.jackpot())
        self.assertEqual(1, self.machine.game.player.mutation_jackpots_collected)
        # the JACKPOT! burst shows what was collected
        self.assertEqual(15000, self.machine.game.player.last_mutation_jackpot)

    def test_every_ramp_collects(self):
        for ramp in ('s_left_ramp', 's_center_ramp', 's_right_ramp'):
            self.start_mutation_multiball() if ramp == 's_left_ramp' else None
            self.spin(3)
            self.assertGreaterEqual(self.ramp(ramp), 15000, ramp)
            self.assertEqual(0, self.jackpot(), ramp)
        self.assertEqual(3, self.machine.game.player.mutation_jackpots_collected)

    def test_must_rebuild_before_collecting_again(self):
        self.start_mutation_multiball()
        self.spin(2)
        self.ramp('s_center_ramp')
        # nothing built since: the center ramp pays no jackpot, only its
        # own 1,000
        self.assertLessEqual(self.ramp('s_center_ramp'), 1000)
        self.assertEqual(1, self.machine.game.player.mutation_jackpots_collected)
        self.spin(4)
        self.assertGreaterEqual(self.ramp('s_center_ramp'), 30000)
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
        # back to the quests' white crosshairs (modes/quests)
        for light in ('cross2', 'cross4', 'cross6', 'cross7'):
            self.assertLightColor(light, 'white')

    # --- mutation levels -----------------------------------------------------

    def level(self):
        p = self.machine.game.player
        return p.mutation_level, p.mutation_level_name

    def collect(self, spins=2):
        self.spin(spins)
        return self.ramp('s_center_ramp')

    def test_starts_at_mutated(self):
        self.start_mutation_multiball()
        self.assertEqual((0, 'MUTATED'), self.level())

    def test_each_collect_mutates_and_spins_grow(self):
        self.start_mutation_multiball()
        for level, name, per_spin in ((1, 'GLOWING', 7500),
                                      (2, 'FERAL', 10000),
                                      (3, 'BEHEMOTH', 15000)):
            self.ramp('s_center_ramp') if level > 1 else self.collect()
            self.assertEqual((level, name), self.level())
            self.spin(2)
            self.assertEqual(2 * per_spin, self.jackpot(), name)
        self.ramp('s_center_ramp')
        # stays at BEHEMOTH
        self.assertEqual((3, 'BEHEMOTH'), self.level())

    def test_level_up_is_shown_after_the_jackpot_burst(self):
        self.start_mutation_multiball()
        self.mock_event('mutation_level_shown')
        self.collect()
        self.assertEventNotCalled('mutation_level_shown')
        self.advance_time_and_run(3)
        self.assertEventCalled('mutation_level_shown')

    def reach_behemoth(self):
        self.start_mutation_multiball()
        for _ in range(3):
            self.collect()
        self.assertEqual(3, self.level()[0])

    def test_scoop_does_nothing_before_behemoth(self):
        self.start_mutation_multiball()
        self.collect()
        self.assertFalse(self.machine.shots['mutation_super'].enabled)
        self.mock_event('mutation_super_collect')
        self.hit_and_release_switch('s_scoop')
        self.advance_time_and_run(1)
        self.assertEventNotCalled('mutation_super_collect')

    def test_collect_at_behemoth_lights_the_super_at_the_scoop(self):
        self.reach_behemoth()
        self.collect(spins=4)       # 4 x 15,000 = 60,000
        self.assertTrue(self.machine.shots['mutation_super'].enabled)
        self.assertEqual(180000, self.machine.game.player.mutation_super)
        seen = set()
        for _ in range(4):
            self.advance_time_and_run(.1)
            seen.add(str(self.machine.lights['cross5'].get_color()))
        self.assertIn('(255, 0, 255)', seen)
        before = self.machine.game.player.score
        self.hit_and_release_switch('s_scoop')
        self.advance_time_and_run(.1)
        self.assertGreaterEqual(self.machine.game.player.score - before, 180000)
        self.assertEqual(1, self.machine.game.player.mutation_supers_collected)
        self.assertFalse(self.machine.shots['mutation_super'].enabled)

    def test_super_goes_out_after_10_seconds(self):
        self.reach_behemoth()
        self.collect()
        self.assertTrue(self.machine.shots['mutation_super'].enabled)
        self.advance_time_and_run(11)
        self.assertFalse(self.machine.shots['mutation_super'].enabled)
        self.assertLightColor('cross5', 'off')
        self.mock_event('mutation_super_collect')
        self.hit_and_release_switch('s_scoop')
        self.advance_time_and_run(1)
        self.assertEventNotCalled('mutation_super_collect')

    def test_levels_start_over_next_multiball(self):
        self.reach_behemoth()
        self.advance_time_and_run(15)   # shoot again over
        self.drain_ball()
        self.assertModeNotRunning('mutation_jackpot')
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()
        self.assertEqual((0, 'MUTATED'), self.level())
