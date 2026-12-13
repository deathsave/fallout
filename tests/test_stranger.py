"""Tests the Mysterious Stranger (modes/stranger)."""

from unittest.mock import patch

from tests.test_vault_multiball import BallHelpers

LUCKY = 0.0       # random.random() under the chance: he turns up
UNLUCKY = 0.99


class TestStranger(BallHelpers):

    STRANGER_CHANCE = 0.05      # his real chance (the other tests use 0)

    def player(self):
        return self.machine.game.player

    def ramp(self, switch='s_center_ramp', roll=LUCKY):
        with patch('random.random', return_value=roll):
            self.hit_and_release_switch(switch)
        self.advance_time_and_run(1)

    def test_one_in_twenty(self):
        from modes.stranger.code.stranger import CHANCE
        self.assertEqual(0.05, CHANCE)
        self.assertEqual(CHANCE, self.machine.modes['stranger'].chance)

    def test_runs_every_ball(self):
        self.start_game_and_plunge()
        self.assertModeRunning('stranger')

    def test_a_lucky_ramp_brings_him_out(self):
        self.start_game_and_plunge()
        self.mock_event('stranger_appeared')
        before = self.player().score
        self.ramp()
        self.assertEventCalled('stranger_appeared')
        self.assertEqual(1, self.player().strangers_met)
        self.assertGreaterEqual(self.player().stranger_value, 100000)
        self.assertGreaterEqual(self.player().score - before,
                                self.player().stranger_value)

    def test_each_ramp_and_the_scoop_can_bring_him_out(self):
        self.start_game_and_plunge()
        for met, switch in enumerate(('s_left_ramp', 's_center_ramp',
                                      's_right_ramp', 's_scoop'), 1):
            with self.subTest(switch=switch):
                self.ramp(switch)
                self.assertEqual(met, self.player().strangers_met)
                self.advance_time_and_run(61)     # past his cooldown

    def test_an_unlucky_ramp_does_not(self):
        self.start_game_and_plunge()
        self.mock_event('stranger_appeared')
        self.ramp(roll=UNLUCKY)
        self.assertEventNotCalled('stranger_appeared')
        self.assertEqual(0, self.player().strangers_met)

    def test_other_switches_never_bring_him_out(self):
        self.start_game_and_plunge()
        with patch('random.random', return_value=LUCKY):
            for switch in ('s_lspinner', 's_rspinner', 's_cspinner',
                           's_stand_up1'):
                self.hit_and_release_switch(switch)
                self.advance_time_and_run(.5)
        self.assertEqual(0, self.player().strangers_met)

    def test_pays_at_least_100000(self):
        self.start_game_and_plunge()
        self.ramp()
        self.assertEqual(100000, self.player().stranger_value)

    def test_triples_a_big_shot(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for _ in range(5):                  # 5 left ramps start a Radstorm
            self.ramp('s_left_ramp', roll=UNLUCKY)
        self.assertModeRunning('radstorm')
        before = self.player().score
        self.ramp()                         # collects the storm
        storm = self.player().radstorm_last_collect
        self.assertGreater(storm, 100000)
        paid = self.player().stranger_value
        self.assertGreaterEqual(paid, 2 * storm)
        # he paid exactly twice what the shot scored
        self.assertEqual(paid * 3 // 2, self.player().score - before)

    def test_not_again_for_60_seconds(self):
        self.start_game_and_plunge()
        self.ramp()
        self.advance_time_and_run(30)
        self.ramp()
        self.assertEqual(1, self.player().strangers_met)
        self.advance_time_and_run(31)
        self.ramp()
        self.assertEqual(2, self.player().strangers_met)

    def test_stays_away_from_the_great_war(self):
        self.start_game_and_plunge()
        self.machine.modes['great_war'].start()
        self.advance_time_and_run(1)
        self.ramp()
        self.assertEqual(0, self.player().strangers_met)
