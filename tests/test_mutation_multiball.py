"""Tests the rad meter and the mutation multiball."""

from tests.test_vault_multiball import BallHelpers


class TestMutationMultiball(BallHelpers):

    def rad_meter(self):
        return self.machine.state_machines.rad_meter_status.state

    def fill_rad_meter(self):
        for _ in range(10):
            self.post_event('logicblock_rad_level_counter_complete')
            self.advance_time_and_run(.1)

    def assertMultiballWithTwoBalls(self):
        # ejects wait out their timeouts in the simulator
        self.advance_time_and_run(30)
        self.assertBallsOnPlayfield(2)
        self.assertEqual(2, self.machine.game.balls_in_play)

    def test_ten_spins_fill_one_rad(self):
        self.start_game_and_plunge()
        self.assertEqual('rads0', self.rad_meter())
        for _ in range(10):
            self.hit_and_release_switch('s_rspinner')
            self.advance_time_and_run(.1)
        self.assertEqual('rads1', self.rad_meter())

    def test_full_meter_starts_mutation_multiball(self):
        self.start_game_and_plunge()
        self.fill_rad_meter()
        self.assertEqual('rads0', self.rad_meter(), "meter resets")
        self.assertMultiballWithTwoBalls()
        self.assertEqual(1, self.machine.ball_devices.bd_trough.balls)
        self.assertEqual(0, self.machine.ball_devices.bd_lock.balls)
        self.assertFalse(self.machine.multiball_locks.v_lock.enabled)

    def test_mutation_multiball_uses_trough_before_vault(self):
        self.start_game_and_plunge()
        self.lock_ball()            # vault 1, trough 1
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()
        self.assertEqual(0, self.machine.ball_devices.bd_trough.balls)
        self.assertEqual(1, self.machine.ball_devices.bd_lock.balls)

    def test_mutation_multiball_releases_vault_when_trough_empty(self):
        self.start_game_and_plunge()
        self.lock_ball()
        self.lock_ball()            # vault 2, trough 0
        self.assertEqual(0, self.machine.ball_devices.bd_trough.balls)
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()
        self.assertEqual(0, self.machine.ball_devices.bd_trough.balls)
        self.assertEqual(1, self.machine.ball_devices.bd_lock.balls)

    def test_drain_in_first_10s_is_saved(self):
        self.start_game_and_plunge()
        # let the ball start save run out so it can't be what saves the ball
        self.advance_time_and_run(15)
        self.assertFalse(self.machine.ball_saves.ball_start_ball_save.enabled)
        self.fill_rad_meter()
        self.advance_time_and_run(5)
        self.drain_ball()
        # ejects wait out their timeouts in the simulator
        self.advance_time_and_run(30)
        self.assertEqual(2, self.machine.game.balls_in_play)
        self.assertBallsOnPlayfield(2)

    def test_drain_in_first_10s_is_saved_vault_variant(self):
        self.start_game_and_plunge()
        self.lock_ball()
        self.lock_ball()            # vault 2, trough 0: vault variant
        self.assertFalse(self.machine.ball_saves.ball_start_ball_save.enabled)
        self.fill_rad_meter()
        self.advance_time_and_run(5)
        self.drain_ball()
        self.advance_time_and_run(30)
        self.assertEqual(2, self.machine.game.balls_in_play)
        self.assertBallsOnPlayfield(2)

    def test_drain_after_10s_is_not_saved(self):
        self.start_game_and_plunge()
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()  # 30s in, save long over
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(1, self.machine.game.balls_in_play)

    def test_vault_lock_back_on_after_mutation_multiball(self):
        self.start_game_and_plunge()
        self.fill_rad_meter()
        self.assertMultiballWithTwoBalls()
        self.advance_time_and_run(15)   # shoot again over
        self.drain_ball()
        self.assertEqual(1, self.machine.game.balls_in_play)
        self.assertTrue(self.machine.multiball_locks.v_lock.enabled)
        self.assertLightColor('vlock1', 'off')
        self.lock_ball()
        self.assertEqual(1, self.machine.multiball_locks.v_lock.locked_balls)
        self.assertLightColor('vlock1', 'red')
