"""Tests the initials callouts (modes/high_score): its own one for a new
GRAND CHAMPION, "high roller" for the other high scores."""

from unittest.mock import patch

from mpf.core.bcp.bcp_interface import BcpInterface

from tests.test_vault_multiball import BallHelpers


class TestHighScoreCallouts(BallHelpers):

    def callouts_for(self, score):
        """Play a game to `score`, end it, and return the sounds played
        while it asks for initials."""
        self.start_game_and_plunge()
        self.machine.game.player.score = score
        with patch.object(BcpInterface, 'bcp_trigger') as trigger:
            for ball in range(3):
                if ball:                            # plunge the next ball
                    self.release_switch_and_run('s_shooter_lane', 1)
                    self.post_event('skill_shot_over')
                self.advance_time_and_run(16)      # ball save over
                self.drain_ball()
                self.advance_time_and_run(15)      # bonus, next ball
            self.assertModeRunning('high_score')
        sent = [c.kwargs['settings'] for c in trigger.call_args_list
                if c.kwargs.get('name') == 'sounds_play']
        return [name for settings in sent for name in settings
                if name in ('long_dick', 'high_roller')]

    def test_grand_champion_gets_its_own_callout(self):
        self.assertEqual(['long_dick'], self.callouts_for(5000000))

    def test_other_high_scores_get_high_roller(self):
        self.assertEqual(['high_roller'], self.callouts_for(450000))
