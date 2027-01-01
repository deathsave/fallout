"""Tests the perk roulette on the 3-bank (modes/perks)."""

from tests.test_vault_multiball import BallHelpers

TIMED = {'BLOODY MESS', 'FORTUNE FINDER', 'RADIATION POWER', 'IRONCLAD',
         'MYSTERIOUS STRANGER'}
PERKS = TIMED | {'PERCEPTI-BOBBLE'}


class TestPerks(BallHelpers):

    def player(self):
        return self.machine.game.player

    def drop_bank(self):
        for n in (1, 2, 3):
            self.hit_switch_and_run('s_3b{}'.format(n), .2)
        self.advance_time_and_run(1)
        for n in (1, 2, 3):         # the bank resets on the real machine
            self.release_switch_and_run('s_3b{}'.format(n), .1)

    def perk(self, name):
        self.post_event('perk_' + name)
        self.advance_time_and_run(.1)

    def rads(self):
        return self.machine.state_machines.rad_meter_status.state

    def test_full_bank_spins_a_perk(self):
        self.start_game_and_plunge()
        self.assertModeRunning('perks')
        self.assertEqual('', self.player().perk_name)
        self.mock_event('perk_spin')
        self.drop_bank()
        self.assertEventCalled('perk_spin')
        self.assertIn(self.player().perk_spun, PERKS)
        self.assertEqual(1, self.player().perks_earned)

    def test_every_perk_comes_up(self):
        self.start_game_and_plunge()
        seen = set()
        for _ in range(40):
            self.post_event('perk_spin')
            self.advance_time_and_run(.1)
            seen.add(self.player().perk_spun)
        self.assertEqual(PERKS, seen)

    def test_bloody_mess_doubles_scoring_for_30_seconds(self):
        self.start_game_and_plunge()
        self.perk('bloody_mess')
        self.assertEqual('DOUBLE SCORING', self.player().perk_desc)
        before = self.player().score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 200, self.player().score)
        self.advance_time_and_run(31)
        self.assertEqual('', self.player().perk_name)
        before = self.player().score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 100, self.player().score)

    def test_fortune_finder_doubles_caps(self):
        self.start_game_and_plunge()
        self.perk('fortune_finder')
        before = self.player().caps_collected
        self.post_event('cap_left_hit')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 10, self.player().caps_collected)

    def spin_score(self):
        """Points for one right spinner spin."""
        before = self.player().score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        return self.player().score - before

    def test_radiation_power_adds_10_percent_per_rad_level(self):
        self.start_game_and_plunge()
        for _ in range(3):
            self.post_event('logicblock_rad_level_counter_complete')
            self.advance_time_and_run(.1)
        self.assertEqual('rads3', self.rads())
        self.assertEqual(3, self.player().rad_level)
        self.perk('radiation_power')
        self.assertEqual('+10% PER RAD LEVEL', self.player().perk_desc)
        self.assertEqual(30, self.player().perk_time)
        self.assertEqual(130, self.spin_score())
        self.post_event('logicblock_rad_level_counter_complete')
        self.advance_time_and_run(.1)
        self.assertEqual(140, self.spin_score(), "rads still go up")
        self.advance_time_and_run(31)      # perk over
        self.assertEqual(100, self.spin_score())

    def test_radiation_power_adds_nothing_with_no_rads(self):
        self.start_game_and_plunge()
        self.perk('radiation_power')
        self.assertEqual(100, self.spin_score())

    def test_ironclad_saves_the_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)      # ball start save over
        self.perk('ironclad')
        self.assertEqual(15, self.player().perk_time)
        self.assertTrue(self.machine.ball_saves.perk_ironclad_save.enabled)
        self.assertLightColor('shoot_again', 'lime')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(1, self.player().ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(15)      # save over
        self.assertFalse(self.machine.ball_saves.perk_ironclad_save.enabled)
        self.assertLightColor('shoot_again', 'off')

    def test_mysterious_stranger_pays_100000_once(self):
        self.start_game_and_plunge()
        self.perk('bloody_mess')           # replaced, and doesn't double it
        before = self.player().score
        self.perk('mysterious_stranger')
        self.assertEqual(before + 100000, self.player().score)
        self.assertEqual('MYSTERIOUS STRANGER', self.player().perk_name)
        self.advance_time_and_run(4)
        self.assertEqual('', self.player().perk_name)

    def test_a_new_perk_replaces_the_running_one(self):
        self.start_game_and_plunge()
        self.perk('bloody_mess')
        self.advance_time_and_run(20)
        self.perk('radiation_power')
        self.assertEqual('RADIATION POWER', self.player().perk_name)
        self.advance_time_and_run(20)      # a fresh 30 seconds
        self.assertEqual('RADIATION POWER', self.player().perk_name)
        before = self.player().score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(before + 100, self.player().score, "no more 2x")

    def test_perk_time_counts_down(self):
        self.start_game_and_plunge()
        self.perk('fortune_finder')
        self.assertEqual(30, self.player().perk_time)
        self.advance_time_and_run(10)
        self.assertTrue(19 <= self.player().perk_time <= 21,
                        self.player().perk_time)

    def test_perk_ends_with_the_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.perk('bloody_mess')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual('', self.player().perk_name)

    # Percepti-Bobble

    def ramp(self, n=1):
        for _ in range(n):
            self.hit_and_release_switch('s_left_ramp')
            self.advance_time_and_run(.5)

    def drop_vats_bank(self):
        for letter in 'vats':
            self.hit_switch_and_run('s_' + letter, 1)

    def test_percepti_bobble_three_ramps_start_radstorm(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)      # ball start save over
        self.perk('percepti_bobble')
        self.assertEqual('PERCEPTI-BOBBLE', self.player().perk_spun)
        self.assertEqual('', self.player().perk_name, "not a timed perk")
        self.ramp(2)
        self.assertModeNotRunning('radstorm')
        self.ramp()
        self.assertModeRunning('radstorm')

    def test_percepti_bobble_one_drop_starts_vats(self):
        self.start_game_and_plunge()
        self.player().vats_played = 1      # the first one takes one anyway
        self.player().vats_drops_needed = 2
        self.perk('percepti_bobble')
        self.drop_vats_bank()
        self.assertModeRunning('vats')
        # starting VATS doesn't undo the perk
        self.assertEqual(1, self.player().vats_drops_needed)

    def test_percepti_bobble_five_spins_a_rad(self):
        self.start_game_and_plunge()
        self.perk('percepti_bobble')
        for _ in range(5):
            self.hit_and_release_switch('s_rspinner')
            self.advance_time_and_run(.1)
        self.assertEqual('rads1', self.rads())

    def test_percepti_bobble_counts_progress_already_made(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.ramp(2)
        self.assertModeNotRunning('radstorm')
        self.perk('percepti_bobble')
        self.ramp()
        self.assertModeRunning('radstorm')

    def test_percepti_bobble_leaves_vault_multiball_alone(self):
        self.start_game_and_plunge()
        self.perk('percepti_bobble')
        self.assertEqual(3, self.machine.multiball_locks.v_lock.config['balls_to_lock'])

    def test_percepti_bobble_stacks_with_a_timed_perk(self):
        self.start_game_and_plunge()
        self.perk('bloody_mess')
        self.perk('percepti_bobble')
        self.assertEqual('BLOODY MESS', self.player().perk_name)
        self.assertEqual(1, self.player().perk_bobble)
        self.advance_time_and_run(5)
        self.perk('radiation_power')            # replaces Bloody Mess only
        self.assertEqual('RADIATION POWER', self.player().perk_name)
        self.assertEqual(1, self.player().perk_bobble)
        self.advance_time_and_run(40)      # timed perk over, bobble isn't
        self.assertEqual('', self.player().perk_name)
        self.assertEqual(1, self.player().perk_bobble)
        self.assertEqual(3, self.player().radstorm_ramps_needed)

    def test_percepti_bobble_not_spun_again_while_running(self):
        self.start_game_and_plunge()
        self.perk('percepti_bobble')
        self.mock_event('perk_percepti_bobble')
        for _ in range(40):
            self.post_event('perk_spin')
            self.advance_time_and_run(.1)
        self.assertEventNotCalled('perk_percepti_bobble')

    def test_percepti_bobble_ends_with_the_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.perk('percepti_bobble')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(0, self.player().perk_bobble)
        # no VATS yet this game, so the first still takes one drop
        self.assertEqual(1, self.player().vats_drops_needed)
        self.assertEqual(4, self.player().radstorm_ramps_needed)
        self.assertEqual(10, self.player().rad_spins_needed)
