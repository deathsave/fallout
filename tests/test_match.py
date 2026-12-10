"""Tests the end-of-game match (modes/match)."""

from unittest.mock import patch

from tests.test_vault_multiball import BallHelpers


class TestMatch(BallHelpers):

    def setUp(self):
        super().setUp()
        for event in ('match_start', 'match_has_match', 'match_no_match'):
            self.mock_event(event)

    def play_game(self, score):
        """Play a one-player game to the end with this score."""
        self.start_game_and_plunge()
        self.machine.game.player.score = score
        for _ in range(3):
            self.advance_time_and_run(15)       # past the ball save
            self.drain_ball()
            self.advance_time_and_run(15)       # bonus, next ball
            if self.machine.game:
                self.release_switch_and_run('s_shooter_lane', 1)

    def test_number_is_the_hundreds_digit(self):
        with patch('random.random', return_value=0.99):
            self.play_game(1234550)
        self.assertEventCalled('match_start')
        number = self._last_event_kwargs['match_start']['match_number0']
        # the score grows during the game, so just check its form
        self.assertEqual(2, len(number))
        self.assertTrue(number.endswith('0'))
        self.assertEqual('', self._last_event_kwargs['match_start']['match_number1'])

    def test_a_match(self):
        with patch('random.random', return_value=0.0):
            self.play_game(1234550)
        self.assertEventCalled('match_has_match')
        args = self._last_event_kwargs['match_has_match']
        self.assertEqual(args['match_number0'], args['winner_number'])
        self.assertEqual('MATCH - FREE GAME', args['result'])
        # over, and the game end goes on (to high score entry here)
        self.assertModeNotRunning('match')

    def test_no_match(self):
        with patch('random.random', return_value=0.99):
            self.play_game(1234550)
        self.assertEventCalled('match_no_match')
        args = self._last_event_kwargs['match_no_match']
        self.assertNotEqual(args['match_number0'], args['winner_number'])
        self.assertTrue(args['winner_number'].endswith('0'))
        self.assertEqual('NO MATCH', args['result'])
        self.assertModeNotRunning('match')

    def test_low_score_game_ends_to_attract(self):
        with patch('random.random', return_value=0.99):
            self.play_game(0)
        self.assertEventCalled('match_no_match')
        self.assertIsNone(self.machine.game)
        self.assertModeRunning('attract')

    def test_odds_per_player(self):
        match = self.machine.modes['match']
        with patch('random.random', return_value=0.15):
            # one player at 10%: 0.15 misses
            self.assertNotEqual(30, match._get_winner_number([30], 10))
            # two players: 19% - 0.15 hits
            self.assertIn(match._get_winner_number([30, 70], 10), (30, 70))
