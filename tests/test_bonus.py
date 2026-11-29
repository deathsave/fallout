"""Tests the end-of-ball bonus (loops and caps collected)."""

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
        self.advance_time_and_run(10)       # the bonus slides take a few seconds

    def player(self):
        return self.machine.game.player

    def test_loops_and_caps_score_in_the_bonus(self):
        self.start_game_and_plunge()
        self.player().loops = 3
        self.player().caps_collected = 10
        score = self.player().score
        self.end_ball()
        self.assertEqual([('loops', 3000), ('caps', 1000), ('total', 4000)],
                         self.entries)
        self.assertEqual(score + 4000, self.player().score)
        self.assertEqual(2, self.player().ball)

    def test_entries_worth_nothing_are_skipped(self):
        self.start_game_and_plunge()
        self.player().caps_collected = 5
        self.end_ball()
        self.assertEqual([('caps', 500), ('total', 500)], self.entries)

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
