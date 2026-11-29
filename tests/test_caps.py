"""Tests caps collected (shown on display 2's status monitor)."""

from tests.test_vault_multiball import BallHelpers


class TestCaps(BallHelpers):

    def spin(self, switch, times=1):
        for _ in range(times):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.1)

    def caps(self):
        return self.machine.game.player.caps_collected

    def test_starts_at_zero(self):
        self.start_game_and_plunge()
        self.assertEqual(0, self.caps())

    def test_five_spins_collect_a_cap(self):
        self.start_game_and_plunge()
        self.spin('s_rspinner', 4)
        self.assertEqual(0, self.caps())
        self.spin('s_rspinner')
        self.assertEqual(1, self.caps())
        self.spin('s_rspinner', 10)
        self.assertEqual(3, self.caps())

    def test_any_spinner_counts(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner', 2)
        self.spin('s_cspinner', 2)
        self.spin('s_rspinner')
        self.assertEqual(1, self.caps())
