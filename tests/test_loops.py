"""Tests the left/right spinner loop counter (scored later by the bonus)."""

from tests.test_vault_multiball import BallHelpers


class TestLoops(BallHelpers):

    def spin(self, switch, times=1):
        for _ in range(times):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.05)

    def loops(self):
        return self.machine.game.player.loops

    def test_starts_at_zero(self):
        self.start_game_and_plunge()
        self.assertEqual(0, self.loops())

    def test_left_then_right_counts_a_loop(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.advance_time_and_run(1)
        self.spin('s_rspinner')
        self.assertEqual(1, self.loops())

    def test_right_then_left_counts_a_loop(self):
        self.start_game_and_plunge()
        self.spin('s_rspinner')
        self.advance_time_and_run(1)
        self.spin('s_lspinner')
        self.assertEqual(1, self.loops())

    def test_too_slow_is_not_a_loop(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.advance_time_and_run(2.1)
        self.spin('s_rspinner')
        self.assertEqual(0, self.loops())

    def test_same_spinner_is_not_a_loop(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner', 10)
        self.spin('s_rspinner', 10)
        self.advance_time_and_run(3)
        self.spin('s_rspinner', 10)
        self.assertEqual(1, self.loops())

    def test_center_spinner_does_not_count(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.spin('s_cspinner')
        self.advance_time_and_run(3)
        self.spin('s_cspinner')
        self.spin('s_rspinner')
        self.assertEqual(0, self.loops())

    def test_trailing_spins_count_one_loop(self):
        # both spinners still spinning from one pass: one loop, not two
        self.start_game_and_plunge()
        self.spin('s_lspinner', 3)
        self.spin('s_rspinner', 2)
        self.spin('s_lspinner', 2)
        self.spin('s_rspinner', 2)
        self.assertEqual(1, self.loops())

    def test_timer_runs_from_the_first_hit_of_a_pass(self):
        # one long pass on the left: its later spins don't restart the timer
        self.start_game_and_plunge()
        self.spin('s_lspinner', 3)
        for _ in range(12):
            self.advance_time_and_run(.2)
            self.spin('s_lspinner')
        self.spin('s_rspinner')
        self.assertEqual(0, self.loops())

    def test_new_pass_restarts_the_timer(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.advance_time_and_run(1.5)
        self.spin('s_lspinner')         # a new pass after a quiet gap
        self.advance_time_and_run(1.5)
        self.spin('s_rspinner')
        self.assertEqual(1, self.loops())

    def test_pass_completing_a_loop_does_not_start_one(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.spin('s_rspinner')
        self.assertEqual(1, self.loops())
        self.advance_time_and_run(1)
        self.spin('s_lspinner')         # left again, no right pass between
        self.assertEqual(1, self.loops())

    def test_back_to_back_loops(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner', 5)
        self.spin('s_rspinner', 5)
        self.advance_time_and_run(2)
        self.spin('s_rspinner', 5)
        self.spin('s_lspinner', 5)
        self.assertEqual(2, self.loops())

    def test_loops_carry_over_to_next_ball(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner')
        self.spin('s_rspinner')
        self.assertEqual(1, self.loops())
        self.advance_time_and_run(15)       # past the ball start ball save
        self.drain_ball()
        self.advance_time_and_run(15)       # the end-of-ball bonus runs first
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertEqual(1, self.loops())
        self.release_switch_and_run('s_shooter_lane', 5)
        self.spin('s_rspinner')
        self.spin('s_lspinner')
        self.assertEqual(2, self.loops())
