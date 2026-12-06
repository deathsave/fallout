"""Tests the perk roulette on the 3-bank (modes/perks)."""

from tests.test_vault_multiball import BallHelpers

PERKS = {'BLOODY MESS', 'FORTUNE FINDER', 'LEAD BELLY', 'IRON CLAD',
         'MYSTERIOUS STRANGER'}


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
        self.assertIn(self.player().perk_name, PERKS)
        self.assertEqual(1, self.player().perks_earned)

    def test_every_perk_comes_up(self):
        self.start_game_and_plunge()
        seen = set()
        for _ in range(40):
            self.post_event('perk_spin')
            self.advance_time_and_run(.1)
            seen.add(self.player().perk_name)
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

    def test_lead_belly_stops_rads(self):
        self.start_game_and_plunge()
        self.perk('lead_belly')
        self.post_event('logicblock_rad_spin_sequence_complete')
        self.post_event('radstorm_rad_dose')
        self.advance_time_and_run(.1)
        self.assertEqual('rads0', self.rads())
        self.advance_time_and_run(31)      # perk over: rads count again
        self.post_event('logicblock_rad_spin_sequence_complete')
        self.advance_time_and_run(.1)
        self.assertEqual('rads1', self.rads())

    def test_iron_clad_saves_the_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)      # ball start save over
        self.perk('iron_clad')
        self.assertEqual(15, self.player().perk_time)
        self.assertTrue(self.machine.ball_saves.perk_iron_clad_save.enabled)
        self.assertLightColor('shoot_again', 'lime')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(1, self.player().ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(15)      # save over
        self.assertFalse(self.machine.ball_saves.perk_iron_clad_save.enabled)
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
        self.perk('lead_belly')
        self.assertEqual('LEAD BELLY', self.player().perk_name)
        self.advance_time_and_run(20)      # a fresh 30 seconds
        self.assertEqual('LEAD BELLY', self.player().perk_name)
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
