"""Tests the time allowed for entering initials (modes/high_score) and that
the countdown on the high score slide matches it."""

import os
import re

from tests.test_vault_multiball import BallHelpers

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECONDS = 120


class TestHighScoreTimer(BallHelpers):

    def play_game_to(self, score):
        """Play a 3-ball game to score; ends with initials being asked."""
        self.start_game_and_plunge()
        # not NEUTRAL, so the game end doesn't take 10% off (modes/karma)
        self.machine.game.player.karma = 'GOOD'
        self.machine.game.player.score = score
        for ball in range(3):
            if ball:                                # plunge the next ball
                self.release_switch_and_run('s_shooter_lane', 1)
                self.post_event('skill_shot_over')
            self.advance_time_and_run(16)          # ball save over
            self.drain_ball()
            self.advance_time_and_run(15)      # bonus; then next ball or match
        self.assertModeRunning('high_score')

    def test_players_get_120_seconds(self):
        self.assertEqual(SECONDS, self.machine.modes['high_score'].config[
            'high_score']['enter_initials_timeout'])

    def test_the_slide_counts_down_the_same_time(self):
        with open(os.path.join(ROOT, 'slides', 'high_score.tscn')) as f:
            slide = f.read()
        self.assertIn('res://scripts/initials_countdown.gd', slide)
        node = slide[slide.index('[node name="Countdown"'):]
        node = node[:node.index('\n[node', 1)]
        self.assertEqual(str(SECONDS),
                         re.search(r'^seconds = (\d+)$', node, re.M).group(1))
        with open(os.path.join(ROOT, 'scripts',
                               'initials_countdown.gd')) as f:
            self.assertIn('var seconds: int = %d' % SECONDS, f.read())

    def test_waits_the_whole_time_then_gives_up(self):
        self.mock_event('high_score_enter_initials')
        self.play_game_to(2_000_000)
        self.assertEventCalled('high_score_enter_initials')
        self.advance_time_and_run(SECONDS - 10)
        self.assertModeRunning('high_score')    # still waiting at 1:50
        self.advance_time_and_run(15)
        # no initials: MPF makes no entry, and the game moves on
        self.assertModeNotRunning('high_score')

    def test_initials_entered_in_time_are_kept(self):
        self.play_game_to(2_000_000)
        self.advance_time_and_run(SECONDS - 10)
        self.post_event_with_params('text_input_high_score_complete',
                                    text='ZZZ')
        self.advance_time_and_run(10)
        table = self.machine.modes['high_score'].high_scores['score']
        self.assertEqual(['ZZZ', 2_000_000], table[0][:2])
