"""Tests the Deathclaw Alpha boss fight on the 3-bank (modes/deathclaw)."""

from tests.test_vault_multiball import BallHelpers

RAMP_SHOTS = ('alpha_left_ramp', 'alpha_center_ramp', 'alpha_right_ramp')


class TestDeathclaw(BallHelpers):

    def player(self):
        return self.machine.game.player

    def drop_bank(self):
        for n in (1, 2, 3):
            self.hit_switch_and_run('s_3b{}'.format(n), .2)
        self.advance_time_and_run(.6)
        for n in (1, 2, 3):         # the bank resets on the real machine
            self.release_switch_and_run('s_3b{}'.format(n), .1)

    def ramp(self, switch='s_center_ramp'):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.5)

    def lit_ramps(self):
        return [name for name in RAMP_SHOTS if self.machine.shots[name].enabled]

    def start_fight(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        for _ in range(3):
            self.drop_bank()
        self.assertModeRunning('deathclaw')
        # the drops spun perks: end the timed one so it can't double scores
        self.post_event('perk_over')
        self.advance_time_and_run(.1)

    def wound(self):
        self.drop_bank()
        self.assertEqual(1, self.player().alpha_cracked)
        self.ramp()

    def test_three_bank_drops_bring_out_the_alpha(self):
        self.start_game_and_plunge()
        self.drop_bank()
        self.assertEqual(1, self.player().alpha_drops)
        self.drop_bank()
        self.assertEqual(2, self.player().alpha_drops)
        self.assertModeNotRunning('deathclaw')
        self.drop_bank()
        self.assertModeRunning('deathclaw')
        self.assertEqual(0, self.player().alpha_drops)
        self.assertEqual(3, self.player().alpha_hp)
        self.assertEqual(3, self.player().alpha_hp_max)
        self.assertEqual(250000, self.player().alpha_wound_value)
        self.assertEqual(1000000, self.player().alpha_bounty)
        self.assertEqual('DROP ITS ARMOR', self.player().alpha_msg)
        self.assertEqual([], self.lit_ramps())

    def test_drops_toward_the_alpha_carry_over_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.drop_bank()
        self.drop_bank()
        self.advance_time_and_run(15)     # ball start save over
        self.drain_ball()
        self.advance_time_and_run(10)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.assertEqual(2, self.player().ball)
        self.drop_bank()
        self.assertModeRunning('deathclaw')

    def test_no_perk_spins_during_the_fight(self):
        self.start_fight()
        self.mock_event('perk_spin')
        self.drop_bank()
        self.assertEventNotCalled('perk_spin')

    def test_drops_do_not_count_toward_the_next_alpha_during_the_fight(self):
        self.start_fight()
        self.drop_bank()
        self.assertEqual(0, self.player().alpha_drops)

    def test_dropping_the_bank_cracks_the_armor_and_lights_the_ramps(self):
        self.start_fight()
        self.mock_event('alpha_armor_cracked')
        self.drop_bank()
        self.assertEventCalled('alpha_armor_cracked')
        self.assertEqual(1, self.player().alpha_cracked)
        self.assertEqual(10, self.player().alpha_window)
        self.assertEqual('HIT A RAMP!', self.player().alpha_msg)
        self.assertEqual(list(RAMP_SHOTS), self.lit_ramps())

    def test_unlit_ramps_do_nothing(self):
        self.start_fight()
        self.ramp()
        self.assertEqual(3, self.player().alpha_hp)

    def test_a_ramp_in_the_window_wounds_it(self):
        self.start_fight()
        self.drop_bank()
        before = self.player().score
        self.ramp()
        self.assertEqual(2, self.player().alpha_hp)
        self.assertGreaterEqual(self.player().score - before, 250000)
        self.assertLess(self.player().score - before, 300000)
        self.assertEqual(0, self.player().alpha_cracked)
        self.assertEqual('DROP ITS ARMOR', self.player().alpha_msg)
        self.assertEqual([], self.lit_ramps())

    def test_each_ramp_wounds(self):
        self.start_fight()
        for hp, switch in ((2, 's_left_ramp'), (1, 's_right_ramp')):
            self.drop_bank()
            self.ramp(switch)
            self.assertEqual(hp, self.player().alpha_hp)

    def test_missing_the_window_grows_the_armor_back(self):
        self.start_fight()
        self.drop_bank()
        self.advance_time_and_run(10.5)
        self.assertEqual(0, self.player().alpha_cracked)
        self.assertEqual([], self.lit_ramps())
        self.ramp()
        self.assertEqual(3, self.player().alpha_hp)
        # and it can be cracked again
        self.drop_bank()
        self.assertEqual(1, self.player().alpha_cracked)

    def test_the_window_shrinks_as_it_weakens(self):
        self.start_fight()
        for window in (10, 8, 6):
            self.drop_bank()
            self.assertEqual(window, self.player().alpha_window)
            self.ramp()

    def test_a_wound_adds_ten_seconds_up_to_sixty(self):
        self.start_fight()
        self.advance_time_and_run(20)
        left = self.player().alpha_time
        self.wound()
        self.assertGreaterEqual(self.player().alpha_time, left + 8)
        self.assertLessEqual(self.player().alpha_time, 60)

    def test_taking_its_last_hp_kills_it(self):
        self.start_fight()
        self.mock_event('alpha_killed')
        caps = self.player().caps_collected
        self.wound()
        self.wound()
        before = self.player().score
        self.wound()
        self.assertEventCalled('alpha_killed')
        self.advance_time_and_run(1)
        self.assertModeNotRunning('deathclaw')
        self.assertGreaterEqual(self.player().score - before, 1250000)
        self.assertGreaterEqual(self.player().caps_collected - caps, 25)
        self.assertEqual(1, self.player().alphas_killed)
        self.assertEqual(1, self.player().alpha_level)

    def test_each_kill_makes_the_next_alpha_tougher(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for level, hp, bounty in ((1, 4, 2000000), (2, 5, 3000000)):
            with self.subTest(level=level):
                self.player().alpha_level = level
                for _ in range(3):
                    self.drop_bank()
                self.assertModeRunning('deathclaw')
                self.assertEqual(hp, self.player().alpha_hp_max)
                self.assertEqual(bounty, self.player().alpha_bounty)
                self.post_event('alpha_escaped')
                self.advance_time_and_run(3)

    def test_kills_stop_making_it_tougher_after_the_third(self):
        self.start_fight()
        self.player().alpha_level = 2
        self.post_event('alpha_killed')
        self.advance_time_and_run(1)
        self.assertEqual(2, self.player().alpha_level)

    def test_it_escapes_when_time_runs_out(self):
        self.start_fight()
        self.mock_event('alpha_escaped')
        self.advance_time_and_run(61)
        self.assertEventCalled('alpha_escaped')
        self.assertModeNotRunning('deathclaw')
        self.assertEqual(0, self.player().alpha_level)
        self.assertEqual(0, self.player().alphas_killed)

    def test_draining_ends_the_fight(self):
        self.start_fight()
        # the drops that started it spun perks: wait out Ironclad's save
        self.advance_time_and_run(16)
        self.drain_ball()
        self.advance_time_and_run(10)   # the end-of-ball bonus runs first
        self.assertModeNotRunning('deathclaw')

    def test_a_multiball_ends_the_fight(self):
        self.start_fight()
        self.post_event('multiball_vault_multiball_started')
        self.advance_time_and_run(1)
        self.assertModeNotRunning('deathclaw')

    def test_power_armor_doubles_the_fight(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.player().armor_boost_ready = 1
        for _ in range(3):
            self.drop_bank()
        self.assertEqual('ALPHA', self.player().armor_boost)
        self.post_event('alpha_escaped')
        self.advance_time_and_run(1)
        self.assertEqual('', self.player().armor_boost)
