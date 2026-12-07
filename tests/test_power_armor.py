"""Tests power armor: the right ramp's fusion core (modes/power_armor)."""

from tests.test_vault_multiball import BallHelpers

HELMET = ['power1', 'powers', 'power3', 'power4', 'power5', 'power6',
          'power7', 'power8', 'power9']
CYAN = '(0, 221, 255)'


class TestPowerArmor(BallHelpers):

    def player(self):
        return self.machine.game.player

    def core(self):
        return self.machine.state_machines.fusion_core.state

    def right_ramp(self, n=1):
        for _ in range(n):
            self.hit_and_release_switch('s_right_ramp')
            self.advance_time_and_run(.5)

    def cyan(self):
        return [l for l in HELMET
                if str(self.machine.lights[l].get_color()) == CYAN]

    def engage(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        # charge it directly: real ramps would also count toward a Radstorm
        for _ in range(3):
            self.post_event('power_armor_charge')
            self.advance_time_and_run(.1)
        self.assertEqual('armor', self.core())

    def test_right_ramps_charge_the_core_on_the_helmet(self):
        self.start_game_and_plunge()
        self.assertEqual([], self.cyan())
        for n, lit in enumerate([3, 6], 1):
            self.right_ramp()
            self.assertEqual('core{}'.format(n), self.core())
            self.assertEqual(n, self.player().fusion_charge)
            self.assertEqual(HELMET[:lit], self.cyan())

    def test_third_core_engages_power_armor(self):
        self.engage()
        self.assertEqual(3, self.player().fusion_charge)
        self.assertEqual(1, self.player().power_armors)
        self.assertEqual(1, self.player().armor_boost_ready)
        self.assertTrue(self.machine.ball_saves.power_armor_save.enabled)
        self.assertLightColor('shoot_again', 'lime')
        self.assertTrue(self.player().armor_time >= 29)

    def test_third_right_ramp_engages_it(self):
        self.start_game_and_plunge()
        self.right_ramp(2)
        self.assertEqual('core2', self.core())
        self.right_ramp()
        self.assertEqual('armor', self.core())
        self.assertModeNotRunning('radstorm')   # right ramps don't count
        # 5 left ramps start a Radstorm, which takes the 2X
        for _ in range(5):
            self.hit_and_release_switch('s_left_ramp')
            self.advance_time_and_run(.5)
        self.assertModeRunning('radstorm')
        self.assertEqual('RADSTORM', self.player().armor_boost)

    def test_armor_saves_drains_then_wears_off(self):
        self.engage()
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(1, self.player().ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(26)     # 30 seconds up
        self.assertEqual('core0', self.core())
        self.assertEqual(0, self.player().fusion_charge)
        self.assertFalse(self.machine.ball_saves.power_armor_save.enabled)
        self.assertLightColor('shoot_again', 'off')
        self.assertEqual([], self.cyan())
        self.assertEqual(0, self.player().armor_boost_ready, "2X gone too")

    def test_ramps_dont_charge_while_the_armor_is_on(self):
        self.engage()
        self.advance_time_and_run(10)
        self.right_ramp(2)                # no charge, but +3 seconds each
        self.assertEqual('armor', self.core())
        self.advance_time_and_run(27)
        self.assertEqual('core0', self.core())
        self.right_ramp()
        self.assertEqual('core1', self.core())

    def test_ramps_dont_charge_during_a_multiball(self):
        self.start_game_and_plunge()
        self.machine.modes.mutation_jackpot.start()
        self.advance_time_and_run(.1)
        self.right_ramp(2)
        self.assertEqual('core0', self.core())

    def test_charge_carries_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.right_ramp(2)
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual('core2', self.core())
        self.assertEqual(HELMET[:6], self.cyan())

    def test_next_mode_scores_double(self):
        self.engage()
        self.machine.modes.vats.start()   # the center spinner is never its target
        self.advance_time_and_run(.1)
        self.assertEqual('VATS', self.player().armor_boost)
        self.assertEqual(0, self.player().armor_boost_ready)
        before = self.player().score
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 200, self.player().score)
        self.machine.modes.vats.stop()
        self.advance_time_and_run(.1)
        self.assertEqual('', self.player().armor_boost)
        before = self.player().score
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 100, self.player().score)

    def test_waiting_double_ends_when_the_core_runs_out(self):
        self.engage()
        self.advance_time_and_run(31)
        self.assertEqual('core0', self.core())
        self.assertEqual(0, self.player().armor_boost_ready)
        self.machine.modes.radstorm.start()
        self.advance_time_and_run(.1)
        self.assertEqual('', self.player().armor_boost)

    def test_double_ends_mid_mode_when_the_core_runs_out(self):
        self.engage()
        self.advance_time_and_run(20)     # 10 seconds of core left
        self.machine.modes.vats.start()
        self.advance_time_and_run(.1)
        self.assertEqual('VATS', self.player().armor_boost)
        self.advance_time_and_run(11)
        self.assertEqual('core0', self.core())
        self.assertModeRunning('vats')
        self.assertEqual('', self.player().armor_boost)
        before = self.player().score
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 100, self.player().score)

    def test_double_ends_when_the_armor_comes_off_with_the_ball(self):
        self.engage()
        self.machine.ball_saves.power_armor_save.disable()
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(0, self.player().armor_boost_ready)
        self.assertEqual('', self.player().armor_boost)

    def test_with_bloody_mess_it_triples(self):
        self.engage()
        self.machine.modes.vats.start()
        self.post_event('perk_bloody_mess')
        self.advance_time_and_run(.1)
        before = self.player().score
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 300, self.player().score)

    def test_armor_comes_off_with_the_ball(self):
        self.engage()
        self.machine.ball_saves.power_armor_save.disable()
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual('core0', self.core())
        self.assertEqual(0, self.player().fusion_charge)

    # suit-up clip and the dashboard (first engage only)

    def test_first_engage_plays_the_suit_up_clip_then_suits_up(self):
        self.start_game_and_plunge()
        self.mock_event('power_armor_suit_up')
        self.advance_time_and_run(15)
        for _ in range(3):
            self.post_event('power_armor_charge')
            self.advance_time_and_run(.1)
        self.assertEventCalled('power_armor_suit_up')
        self.assertEqual(0, self.player().power_armor_suited, "clip playing")
        self.advance_time_and_run(3.5)
        self.assertEqual(1, self.player().power_armor_suited)

    def test_later_engages_skip_the_clip(self):
        self.engage()
        self.advance_time_and_run(35)      # first armor over
        self.assertEqual(1, self.player().power_armor_suited)
        self.mock_event('power_armor_suit_up')
        for _ in range(3):
            self.post_event('power_armor_charge')
            self.advance_time_and_run(.1)
        self.assertEqual('armor', self.core())
        self.assertEventNotCalled('power_armor_suit_up')

    def test_suited_holds_across_balls(self):
        self.engage()
        self.advance_time_and_run(4)
        self.assertEqual(1, self.player().power_armor_suited)
        self.advance_time_and_run(30)
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(1, self.player().power_armor_suited)

    def test_cores_dont_drain(self):
        self.start_game_and_plunge()
        self.right_ramp(2)
        self.advance_time_and_run(60)
        self.assertEqual('core2', self.core())
        self.assertEqual(2, self.player().fusion_charge)

    # the armor runs the core down on the helmet

    def test_helmet_shows_the_armor_time_left(self):
        self.engage()
        self.assertEqual(HELMET, self.cyan())          # full core, 30 s
        self.advance_time_and_run(15)                  # about 15 s left
        self.assertEqual(HELMET[:5], self.cyan())
        self.right_ramp(2)                             # +6 s
        self.assertIn(len(self.cyan()), (6, 7))
        self.assertEqual(self.cyan(), HELMET[:len(self.cyan())])

    def test_helmet_runs_down_to_dark(self):
        self.engage()
        self.advance_time_and_run(28.5)                # about 1 s left
        self.assertEqual(HELMET[:1], self.cyan())
        self.advance_time_and_run(2)
        self.assertEqual('core0', self.core())
        self.assertEqual([], self.cyan())
