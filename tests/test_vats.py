"""Tests the VATS drop targets and the VATS shot hunt mode."""

from mpf.core.rgb_color import RGBColor

from tests.test_vault_multiball import BallHelpers


class TestVats(BallHelpers):

    def drop(self, letter):
        self.hit_switch_and_run('s_{}'.format(letter), 1)

    def drop_bank(self):
        """Knock down all four V-A-T-S targets once."""
        for letter in 'vats':
            self.drop(letter)

    def drop_all(self):
        """Start VATS: drop the bank, and again after it resets if needed."""
        self.drop_bank()
        if not self.machine.modes.vats.active:
            self.advance_time_and_run(1.5)
            self.drop_bank()

    def past_first_vats(self):
        """As if VATS was played already: the next one takes two drops."""
        self.machine.game.player.vats_played = 1
        self.machine.game.player.vats_drops_needed = 2

    def score(self):
        return self.machine.game.player.score

    def vats_hits(self):
        return self.machine.game.player.vats_hits

    def bank(self):
        return self.machine.drop_target_banks.vats

    # crosshair insert number -> how to make that shot in the simulator
    SHOTS = {
        1: 's_lspinner',
        2: 's_left_ramp',
        3: 'bd_lock',
        4: 's_center_ramp',
        5: 'bd_scoop',
        6: 's_right_ramp',
        7: 's_rspinner',
    }

    def make_shot(self, switch_or_device):
        if switch_or_device.startswith('bd_'):
            self.machine.default_platform.add_ball_to_device(
                self.machine.ball_devices[switch_or_device])
            self.advance_time_and_run(3)
        else:
            self.hit_and_release_switch(switch_or_device)
            self.advance_time_and_run(.5)

    def lit(self):
        """Crosshair numbers whose insert is red."""
        red = RGBColor('FFAA00')      # the target is amber
        return [n for n in range(1, 8)
                if self.machine.lights['cross{}'.format(n)].get_color() == red]

    def lit_one(self):
        lit = self.lit()
        self.assertEqual(1, len(lit), "exactly one crosshair is lit")
        return lit[0]

    def hit_lit(self):
        """Hit the lit crosshair's shot directly (no base-mode scoring)."""
        n = self.lit_one()
        shot = [s for s in self.machine.shots
                if s.name.startswith('vats_') and s.enabled][0]
        shot.hit()
        self.advance_time_and_run(.1)
        return n

    def light_only(self, n):
        for shot in self.machine.shots:
            if shot.name.startswith('vats_'):
                shot.disable()
        self.post_event('vats_light_cross{}'.format(n))
        self.advance_time_and_run(.1)

    def colors_over(self, l, seconds=1.2):
        """The colors insert l shows, sampled every 50ms."""
        seen = set()
        for _ in range(int(seconds / .05)):
            self.advance_time_and_run(.05)
            seen.add(self.machine.lights[l].get_color().name)
        return seen

    def assertBlinking(self, l):
        self.assertEqual({'white', 'black'}, self.colors_over(l))

    def assertSolid(self, l, color):
        self.assertEqual({color}, self.colors_over(l))

    def letter(self, l):
        return self.machine.game.player['vats_letter_' + l]

    def test_vats_inserts_white_up_green_down(self):
        self.start_game_and_plunge()
        self.past_first_vats()
        for l in 'vats':
            self.assertLightColor(l, 'white')
            self.assertEqual('', self.letter(l) or '')
        self.drop('v')
        self.assertLightColor('v', 'green')
        self.assertEqual('V', self.letter('v'))
        for l in 'ats':
            self.assertLightColor(l, 'white')
        self.drop('a')
        self.drop('t')
        self.assertLightColor('a', 'green')
        self.assertLightColor('t', 'green')
        self.assertEqual('T', self.letter('t'))
        self.assertLightColor('s', 'white')
        self.drop('s')                    # first drop: bank resets after 1s
        self.assertModeNotRunning('vats')
        self.advance_time_and_run(1.5)
        for l in 'vats':                  # second pass: the up inserts blink
            self.assertBlinking(l)
            self.assertEqual('', self.letter(l))
        self.drop('v')
        self.assertSolid('v', 'green')
        self.assertBlinking('a')
        self.drop('a')
        self.drop('t')
        self.drop('s')                    # second drop: VATS starts
        for l in 'vats':
            self.assertLightColor(l, 'green')
            self.assertEqual(l.upper(), self.letter(l))
        self.advance_time_and_run(31)     # VATS ends: bank resets
        self.assertModeNotRunning('vats')
        for l in 'vats':                  # back to the first pass: solid
            self.assertSolid(l, 'white')
            self.assertEqual('', self.letter(l))

    def test_first_full_drop_flashes_the_inserts(self):
        self.start_game_and_plunge()
        self.past_first_vats()
        for l in 'vat':
            self.drop(l)
        self.hit_switch_and_run('s_s', .1)
        seen = self.colors_over('v', .8)  # before the bank resets at 1s
        self.assertIn('white', seen)
        self.assertIn('black', seen)      # flashing, not solid green
        self.assertNotIn('green', seen)
        self.assertTrue(self.bank().complete)

    def test_the_first_vats_takes_one_drop_and_the_next_takes_two(self):
        self.start_game_and_plunge()
        self.assertEqual(1, self.machine.game.player.vats_drops_needed)
        self.drop_bank()
        self.assertModeRunning('vats')
        self.assertEqual(2, self.machine.game.player.vats_drops_needed)
        self.advance_time_and_run(32)     # time out, bank resets
        self.assertModeNotRunning('vats')
        self.drop_bank()
        self.assertModeNotRunning('vats')
        self.advance_time_and_run(1.5)
        self.drop_bank()
        self.assertModeRunning('vats')

    def test_later_balls_still_take_two_drops(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        self.drop_bank()
        self.advance_time_and_run(32)
        self.assertModeNotRunning('vats')
        self.drain_ball()
        self.advance_time_and_run(8)
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertEqual(2, self.machine.game.player.vats_drops_needed)

    def test_two_full_drops_start_vats(self):
        self.start_game_and_plunge()
        self.past_first_vats()
        self.drop_bank()
        self.assertModeNotRunning('vats')
        self.advance_time_and_run(1.5)
        self.assertFalse(self.bank().complete, "bank resets after one drop")
        self.drop('v')
        self.drop('a')
        self.drop('t')
        self.assertModeNotRunning('vats')
        self.assertEqual([], self.lit())
        self.drop('s')
        self.assertModeRunning('vats')
        self.assertEqual(0, self.vats_hits())
        self.assertTrue(self.machine.timers.vats_timer.running)
        self.lit_one()

    def test_drop_progress_carries_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.past_first_vats()
        self.advance_time_and_run(15)     # ball start save over
        self.assertEqual(0, self.machine.game.player.vats_drops)
        self.drop_bank()
        self.advance_time_and_run(1.5)
        self.assertEqual(1, self.machine.game.player.vats_drops)
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.machine.game.player.ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.assertFalse(self.bank().complete)
        self.assertEqual(1, self.machine.game.player.vats_drops)
        for l in 'vats':                  # still on the second pass
            self.assertBlinking(l)
        self.drop_bank()                  # second drop, on ball 2
        self.assertModeRunning('vats')
        self.assertEqual(0, self.machine.game.player.vats_drops)

    def test_each_crosshair_shot_counts_when_lit(self):
        self.start_game_and_plunge()
        for n, how in self.SHOTS.items():
            with self.subTest(crosshair=n):
                self.drop_all()
                self.assertModeRunning('vats')
                self.light_only(n)    # in place of the random pick
                self.advance_time_and_run(.1)
                self.assertEqual([n], self.lit())
                self.make_shot(how)
                self.assertEqual(1, self.vats_hits())
                self.lit_one()                    # a new crosshair is lit
                self.advance_time_and_run(31)     # time out, bank resets
                self.assertModeNotRunning('vats')
                self.advance_time_and_run(1)

    def test_center_spinner_does_not_count(self):
        self.start_game_and_plunge()
        self.drop_all()
        self.light_only(4)
        self.make_shot('s_cspinner')
        self.assertEqual(0, self.vats_hits())
        self.assertEqual([4], self.lit())

    def test_unlit_shot_does_nothing(self):
        self.start_game_and_plunge()
        self.drop_all()
        n = self.lit_one()
        other = 2 if n != 2 else 6        # a ramp that isn't lit
        self.make_shot(self.SHOTS[other])
        self.assertEqual(0, self.vats_hits())
        self.assertEqual([n], self.lit())

    def test_hit_scores_resets_timer_and_lights_another(self):
        self.start_game_and_plunge()
        self.drop_all()
        self.advance_time_and_run(20)
        before = self.score()
        first = self.hit_lit()
        # 20 seconds in, the hit chance has dropped from 95% to about 45%
        chance = self.machine.game.player.vats_last_chance
        self.assertTrue(40 <= chance <= 50, chance)
        self.assertEqual(before + chance * 500, self.score())
        self.assertEqual(1, self.vats_hits())
        self.assertEqual(30, self.machine.timers.vats_timer.ticks)
        self.assertNotEqual(first, self.lit_one())
        # the fresh 30 seconds carries it past the original deadline
        self.advance_time_and_run(20)
        self.assertModeRunning('vats')

    def test_new_target_is_never_the_shot_just_hit(self):
        # the target hops, so the hit shot isn't always the last random
        # pick; light each crosshair directly and check the next one moves
        self.start_game_and_plunge()
        for n in range(1, 8):
            for _ in range(5):
                with self.subTest(crosshair=n):
                    self.drop_all()
                    self.light_only(n)
                    self.assertEqual(n, self.hit_lit())
                    self.assertNotEqual(n, self.lit_one())
                    self.advance_time_and_run(31)     # time out
                    self.assertModeNotRunning('vats')
                    self.advance_time_and_run(1)

    def test_four_hits_complete_vats(self):
        self.start_game_and_plunge()
        self.drop_all()
        before = self.score()
        paid = 0
        for value in (500, 750, 1000):   # per % of hit chance
            self.hit_lit()
            paid += self.machine.game.player.vats_last_chance * value
            self.advance_time_and_run(25)  # each hit beats its own timer
        self.assertModeRunning('vats')
        self.hit_lit()
        paid += self.machine.game.player.vats_last_chance * 1250
        self.assertEqual(4, self.vats_hits())
        # plus 50,000 for the P of S.P.E.C.I.A.L. (the first VATS)
        self.assertEqual(before + paid + 150000 + 50000, self.score())
        self.assertModeNotRunning('vats')
        self.assertEqual([], self.lit())
        # drop targets reset for the next VATS
        self.advance_time_and_run(1)
        self.assertFalse(self.bank().complete)
        self.drop_all()
        self.assertModeRunning('vats')
        self.assertEqual(0, self.vats_hits())
        self.assertEqual(50000, self.machine.game.player.vats_hit_value)

    def test_timer_runs_out(self):
        self.start_game_and_plunge()
        self.drop_all()
        self.hit_lit()
        self.advance_time_and_run(29)
        self.assertModeRunning('vats')
        self.advance_time_and_run(2)
        self.assertModeNotRunning('vats')
        self.assertEqual([], self.lit())
        self.advance_time_and_run(1)
        self.assertFalse(self.bank().complete)

    def test_every_drain_saved_during_vats(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        self.drop_all()
        self.assertTrue(self.machine.ball_saves.vats_ball_save.enabled)
        self.assertLightColor('shoot_again', 'lime')
        for _ in range(2):
            self.drain_ball()
            self.advance_time_and_run(5)
            self.assertEqual(1, self.machine.game.player.ball)
            self.assertEqual(1, self.machine.game.balls_in_play)
            self.assertModeRunning('vats')
            self.release_switch_and_run('s_shooter_lane', 1)

    def test_drain_after_vats_ends_the_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.drop_all()
        self.advance_time_and_run(31)     # VATS timer runs out
        self.assertModeNotRunning('vats')
        self.assertFalse(self.machine.ball_saves.vats_ball_save.enabled)
        self.assertLightColor('shoot_again', 'off')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertFalse(self.bank().complete)

    def test_stim_pack_paused_during_vats(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for _ in range(5):                # fill the med meter
            self.post_event('logicblock_med_spin_sequence_complete')
            self.advance_time_and_run(.1)
        stim = self.machine.ball_saves.stim_pack
        self.assertTrue(stim.enabled)

        self.drop_all()
        self.assertFalse(stim.enabled, "VATS covers drains, stim pack waits")
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual('med5', self.machine.state_machines.med_meter_status.state,
                         "a VATS save doesn't use up the stim pack")
        self.release_switch_and_run('s_shooter_lane', 1)

        self.advance_time_and_run(31)     # VATS over: stim pack back
        self.assertModeNotRunning('vats')
        self.assertTrue(stim.enabled)
        self.assertLightColor('stim_left', 'red')

    # --- target chase ------------------------------------------------------

    def start_vats(self):
        self.start_game_and_plunge()
        self.drop_all()
        self.assertModeRunning('vats')

    def test_target_hops_to_the_next_shot(self):
        self.start_vats()
        self.light_only(3)
        self.post_event('vats_new_target')      # fresh hop clock
        self.advance_time_and_run(3.5)
        self.assertEqual([3], self.lit())
        self.advance_time_and_run(1)
        self.assertEqual([4], self.lit())
        self.advance_time_and_run(4)
        self.assertEqual([5], self.lit())

    def test_target_wraps_round_from_the_right_spinner(self):
        self.start_vats()
        self.light_only(7)
        self.post_event('vats_new_target')
        self.advance_time_and_run(4.5)
        self.assertEqual([1], self.lit())

    def target(self):
        return [s.name for s in self.machine.shots
                if s.name.startswith('vats_') and s.enabled]

    def hop_time(self):
        """Seconds until the target moves to another shot."""
        start = self.target()
        for tenth in range(1, 60):
            self.advance_time_and_run(.1)
            if self.target() != start:
                self.advance_time_and_run(.05)    # let the lights catch up
                return tenth / 10.0
        self.fail("target never hopped")

    def test_hops_speed_up_with_each_hit(self):
        self.start_vats()
        self.post_event('vats_new_target')      # measure a whole first hop
        times = [self.hop_time()]
        for _ in range(3):
            self.hit_lit()
            times.append(self.hop_time())
        for got, want in zip(times, (4.0, 3.2, 2.3, 1.5)):
            self.assertAlmostEqual(want, got, delta=0.35)

    def test_hit_chance_starts_at_95_and_falls(self):
        self.start_vats()
        self.hit_lit()          # straight away: nearly the full 95%
        self.assertGreaterEqual(self.machine.game.player.vats_last_chance, 90)
        # the next target, hit with the clock nearly out: about 25%
        self.advance_time_and_run(28)
        self.hit_lit()
        chance = self.machine.game.player.vats_last_chance
        self.assertTrue(20 <= chance <= 30, chance)

    def test_unlit_shots_still_do_nothing_while_it_moves(self):
        self.start_vats()
        self.light_only(2)
        self.post_event('vats_new_target')
        self.make_shot(self.SHOTS[6])
        self.assertEqual(0, self.vats_hits())

    def test_each_crosshair_is_a_body_part(self):
        self.start_vats()
        parts = {1: 'LEFT LEG', 2: 'LEFT ARM', 3: 'TORSO', 4: 'HEAD',
                 5: 'WEAPON', 6: 'RIGHT ARM', 7: 'RIGHT LEG'}
        for n, part in parts.items():
            self.light_only(n)
            self.assertEqual(part, self.machine.game.player.vats_target_name)

    def test_next_vats_starts_with_one_target(self):
        # the target lit when VATS timed out mustn't carry over
        self.start_vats()
        self.advance_time_and_run(31)
        self.assertModeNotRunning('vats')
        self.advance_time_and_run(1)
        self.drop_all()
        self.assertModeRunning('vats')
        self.advance_time_and_run(.2)
        self.lit_one()

    def test_hit_burst_shows_the_points(self):
        self.start_vats()
        before = self.score()
        self.hit_lit()
        self.assertEqual(self.score() - before,
                         self.machine.game.player.vats_last_hit_score)
        self.assertEqual(self.machine.game.player.vats_last_chance * 500,
                         self.machine.game.player.vats_last_hit_score)

