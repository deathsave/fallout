"""Tests the end-of-ball bonus (loops, quests, kills and caps)."""

import os
from unittest.mock import patch

from mpf.config_players.sound_player import SoundPlayer

from tests.test_vault_multiball import BallHelpers


class TestBonus(BallHelpers):

    def setUp(self):
        super().setUp()
        self.entries = []
        self.machine.events.add_handler('bonus_entry', self._entry)

    def _entry(self, **kwargs):
        self.entries.append((kwargs['entry'], kwargs['score']))

    def end_ball(self):
        self.advance_time_and_run(15)       # past the ball start ball save
        self.drain_ball()
        self.advance_time_and_run(12)       # the bonus slides take a few seconds

    def player(self):
        return self.machine.game.player

    def test_every_line_scores_in_the_bonus(self):
        self.start_game_and_plunge()
        self.player().loops = 3
        self.player().quests_completed = 2
        self.player().creatures_killed = 1
        self.player().caps_collected = 10
        score = self.player().score
        self.end_ball()
        self.assertEqual([('loops', 30000), ('quests', 100000),
                          ('creatures', 75000), ('caps', 2500),
                          ('total', 207500)], self.entries)
        self.assertEqual(score + 207500, self.player().score)
        self.assertEqual(2, self.player().ball)

    def test_entries_worth_nothing_are_skipped(self):
        self.start_game_and_plunge()
        self.player().caps_collected = 5
        self.end_ball()
        self.assertEqual([('caps', 1250), ('total', 1250)], self.entries)

    def test_bonus_keeps_loops_and_caps(self):
        self.start_game_and_plunge()
        self.player().loops = 2
        self.player().caps_collected = 7
        self.end_ball()
        self.assertEqual(2, self.player().loops)
        self.assertEqual(7, self.player().caps_collected)

    def test_tilted_ball_gets_no_bonus(self):
        self.start_game_and_plunge()
        self.player().loops = 3
        self.machine.game.tilted = True
        self.end_ball()
        self.assertEqual([], self.entries)

    def test_every_line_has_a_sound_and_the_clips_exist(self):
        sounds = self.machine.modes.bonus.config['sound_player']
        root = self.get_machine_path()
        clips = {os.path.splitext(f)[0]
                 for f in os.listdir(os.path.join(root, 'sounds', 'sfx'))}
        lines = [e['entry'] for e in self.machine.modes.bonus.bonus_entries]
        for line in lines + ['subtotal', 'multiplier', 'total']:
            played = [s for event, s in sounds.items()
                      if '"{}"'.format(line) in str(event)]
            self.assertEqual(1, len(played), line)
            self.assertTrue(set(played[0]) <= clips, line)

    def test_the_sounds_climb_through_the_bonus(self):
        self.start_game_and_plunge()
        self.stand(3)                       # 2X
        self.player().loops = 1
        self.player().creatures_killed = 1  # no quests: that one's skipped
        self.player().caps_collected = 4
        self.advance_time_and_run(15)
        played = []
        with patch.object(SoundPlayer, 'play', autospec=True,
                          side_effect=lambda self, settings, *args, **kwargs:
                          played.extend(settings)):
            self.drain_ball()
            self.advance_time_and_run(15)
        self.assertEqual(
            ['bonus_count_1', 'bonus_count_3', 'bonus_count_5', 'caps',
             'bonus_subtotal', 'bark', 'bonus_multiplier', 'bonus_total'],
            [s for s in played if s.startswith('bonus_')
             or s in ('caps', 'bark')])

    # Dogmeat multiplier: the left stand-up

    def stand(self, n=1):
        for _ in range(n):
            self.hit_and_release_switch('s_l_stand')
            self.advance_time_and_run(.2)

    def test_three_left_stand_up_hits_raise_the_multiplier(self):
        self.start_game_and_plunge()
        self.assertEqual(1, self.player().bonus_multiplier)
        self.stand(2)
        self.assertEqual(1, self.player().bonus_multiplier)
        self.stand()
        self.assertEqual(2, self.player().bonus_multiplier)
        self.stand(3)
        self.assertEqual(3, self.player().bonus_multiplier)

    def test_multiplier_tops_out_at_5x(self):
        self.start_game_and_plunge()
        self.stand(20)
        self.assertEqual(5, self.player().bonus_multiplier)

    def test_multiplier_multiplies_the_bonus(self):
        self.start_game_and_plunge()
        self.stand(6)                       # 3X
        self.player().loops = 3
        self.player().caps_collected = 10
        score = self.player().score
        self.advance_time_and_run(15)
        self.drain_ball()
        self.advance_time_and_run(15)
        self.assertEqual([('loops', 30000), ('caps', 2500),
                          ('subtotal', 32500), ('multiplier', 3),
                          ('total', 97500)], self.entries)
        self.assertEqual(score + 97500, self.player().score)

    def test_multiplier_starts_over_every_ball(self):
        self.start_game_and_plunge()
        self.stand(5)                       # 2X, and 2 hits toward 3X
        self.end_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(1, self.player().bonus_multiplier)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.stand()                        # progress didn't carry over
        self.assertEqual(1, self.player().bonus_multiplier)
