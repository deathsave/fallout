"""Tests the ramp combos (modes/combos)."""

from tests.test_vault_multiball import BallHelpers


class TestCombos(BallHelpers):

    COMBOS = True

    def setUp(self):
        super().setUp()
        self.mock_event('combo_awarded')

    def player(self):
        return self.machine.game.player

    def ramps(self, *names, gap=2):
        """Hit these ramps, gap seconds apart; returns what they scored."""
        before = self.player().score
        for name in names:
            self.hit_and_release_switch('s_%s_ramp' % name)
            self.advance_time_and_run(gap)
        return self.player().score - before

    def test_one_ramp_is_not_a_combo(self):
        self.start_game_and_plunge()
        self.assertEqual(5000, self.ramps('center'))
        self.assertEventNotCalled('combo_awarded')

    def test_a_second_ramp_is_a_2x_combo(self):
        self.start_game_and_plunge()
        self.assertEqual(10000 + 50000, self.ramps('center', 'left'))
        self.assertEventCalledWith('combo_awarded', size=2, value=50000)
        self.assertEqual(2, self.player().combo_size)
        self.assertEqual(50000, self.player().combo_value)

    def test_combos_climb_to_4x_and_stay_there(self):
        self.start_game_and_plunge()
        self.ramps('center', 'left')
        self.assertEqual(5000 + 75000, self.ramps('center'))
        self.assertEqual(5000 + 100000, self.ramps('right'))
        self.assertEqual(5000 + 100000, self.ramps('center'))
        self.assertEqual(4, self.player().combos_made)

    def test_too_slow_starts_over(self):
        self.start_game_and_plunge()
        self.ramps('center', 'left')
        self.advance_time_and_run(4)
        self.assertEqual(5000, self.ramps('center'))
        self.assertEqual(5000 + 50000, self.ramps('left'))

    def test_the_same_ramp_again_starts_over(self):
        self.start_game_and_plunge()
        self.ramps('center', 'left')
        self.assertEqual(5000, self.ramps('left'))
        self.assertEqual(5000 + 50000, self.ramps('center'))

    def test_a_ramp_closing_twice_does_not_break_the_chain(self):
        self.start_game_and_plunge()
        self.ramps('center', 'center', gap=.2)
        self.ramps('left')
        self.assertEqual(2, self.player().combo_size)

    def test_no_combos_with_more_balls_in_play(self):
        self.start_game_and_plunge()
        self.machine.game.balls_in_play = 2
        self.ramps('center', 'left')
        self.assertEventNotCalled('combo_awarded')
        self.machine.game.balls_in_play = 1
        self.ramps('center')            # nothing left over from before
        self.assertEventNotCalled('combo_awarded')
