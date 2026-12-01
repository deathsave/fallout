"""Tests Evacuate the vault, the rules that run during Vault Multiball."""

from mpf.core.rgb_color import RGBColor

from tests import test_vault_multiball


class TestVaultEvacuation(test_vault_multiball.TestVaultMultiball):

    # don't rerun the inherited vault multiball tests here
    test_lock_three_starts_multiball = None
    test_locks_carry_over_to_next_ball = None
    test_multiball_ends_and_lock_works_again = None
    test_ball_into_vault_during_multiball_is_kicked_out = None
    test_vault_lights_show_lock_progress = None

    RAMPS = ('s_left_ramp', 's_center_ramp', 's_right_ramp')

    def player(self):
        return self.machine.game.player

    def start_vault_multiball(self):
        self.start_game_and_plunge()
        self.lock_three_and_start_multiball()
        self.assertModeRunning('vault_evacuation')

    def ramp(self, switch):
        """Shoot a ramp and return what it scored."""
        before = self.player().score
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.5)
        return self.player().score - before

    def shoot_vault(self):
        """Shoot the vault lock and return what it scored."""
        before = self.player().score
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_lock)
        self.advance_time_and_run(4)
        return self.player().score - before

    def flashes(self, light, color='00ff00'):
        seen = set()
        for _ in range(8):
            self.advance_time_and_run(.1)
            seen.add(str(self.machine.lights[light].get_color()))
        return str(RGBColor(color)) in seen and str(RGBColor('off')) in seen

    def test_not_running_outside_vault_multiball(self):
        self.start_game_and_plunge()
        self.assertModeNotRunning('vault_evacuation')

    def test_ramps_start_lit(self):
        self.start_vault_multiball()
        for light in ('cross2', 'cross4', 'cross6'):
            self.assertTrue(self.flashes(light), light)
        self.assertFalse(self.machine.shots['evac_vault'].enabled)

    def test_each_lit_ramp_rescues_once(self):
        self.start_vault_multiball()
        self.assertGreaterEqual(self.ramp('s_left_ramp'), 50000)
        self.assertEqual(1, self.player().dwellers_rescued)
        self.assertEqual(50000, self.player().last_vault_jackpot)
        self.assertFalse(self.flashes('cross2'))
        # already rescued: just the ramp's normal scoring
        self.assertLess(self.ramp('s_left_ramp'), 50000)
        self.assertEqual(1, self.player().dwellers_rescued)

    def test_vault_lock_does_nothing_until_all_rescued(self):
        self.start_vault_multiball()
        self.ramp('s_left_ramp')
        self.ramp('s_center_ramp')
        self.assertLess(self.shoot_vault(), 100000)
        self.assertEqual(0, self.player().vault_supers)

    def test_three_rescues_light_the_vault(self):
        self.start_vault_multiball()
        for switch in self.RAMPS:
            self.ramp(switch)
        self.assertEqual(3, self.player().dwellers_rescued)
        self.assertTrue(self.machine.shots['evac_vault'].enabled)
        self.assertTrue(self.flashes('cross3', 'ffff00'))
        self.assertEqual(300000, self.player().vault_super)

    def test_sealing_the_vault_scores_and_starts_next_round(self):
        self.start_vault_multiball()
        for switch in self.RAMPS:
            self.ramp(switch)
        self.assertGreaterEqual(self.shoot_vault(), 300000)
        self.assertEqual(1, self.player().vault_supers)
        self.assertEqual(300000, self.player().last_vault_super)
        # the ball is kicked back out of the vault
        self.assertEqual(0, self.machine.ball_devices.bd_lock.balls)
        # next round: ramps relit and worth 25,000 more
        self.assertFalse(self.machine.shots['evac_vault'].enabled)
        self.assertEqual(0, self.player().dwellers_rescued)
        self.assertEqual(0, self.player().vault_super)
        self.assertTrue(self.flashes('cross2'))
        self.assertGreaterEqual(self.ramp('s_right_ramp'), 75000)
        self.assertEqual(75000, self.player().last_vault_jackpot)
        # sealing again doesn't pay until this round's ramps are done
        self.assertLess(self.shoot_vault(), 100000)
        self.assertEqual(1, self.player().vault_supers)

    def test_ends_with_the_multiball(self):
        self.start_vault_multiball()
        self.ramp('s_left_ramp')
        self.advance_time_and_run(15)       # shoot-again over
        self.drain_ball()
        self.drain_ball()
        self.advance_time_and_run(2)
        self.assertModeNotRunning('vault_evacuation')
        for light in ('cross2', 'cross4', 'cross6', 'cross3'):
            self.assertFalse(self.flashes(light), light)
