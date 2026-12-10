"""Tests the tilt (modes/tilt): two warnings, the third tilts the ball."""

from tests.test_vault_multiball import BallHelpers


class TestTilt(BallHelpers):

    def bob(self):
        self.hit_and_release_switch('s_tilt')
        self.advance_time_and_run(1)

    def test_warnings_then_tilt(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(12)
        self.mock_event('tilt_warning_1')
        self.mock_event('tilt_warning_2')
        self.mock_event('tilt')
        self.bob()
        self.assertEventCalled('tilt_warning_1')
        self.bob()
        self.assertEventCalled('tilt_warning_2')
        self.assertEventNotCalled('tilt')
        self.bob()
        self.assertEventCalled('tilt')
        self.assertTrue(self.machine.game.tilted)
        self.assertFalse(self.machine.flippers['left_flipper']._enabled)

    def test_hits_close_together_count_once(self):
        self.start_game_and_plunge()
        self.mock_event('tilt_warning_2')
        for _ in range(4):
            self.hit_and_release_switch('s_tilt')
            self.advance_time_and_run(.05)
        self.advance_time_and_run(1)
        self.assertEventNotCalled('tilt_warning_2')
        self.assertEqual(1, self.machine.game.player.tilt_warnings)

    def test_tilted_ball_gets_no_bonus_and_next_ball_plays(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(12)
        self.machine.game.player.loops = 10
        for _ in range(3):
            self.bob()
        self.mock_event('bonus_start')
        self.drain_ball()
        self.advance_time_and_run(10)
        self.assertEventNotCalled('bonus_start')
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertFalse(self.machine.game.tilted)
        self.assertEqual(0, self.machine.game.player.tilt_warnings)
