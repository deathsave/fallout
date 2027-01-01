"""Tests the scoop's three flashes before it kicks the ball out."""

from tests.test_vault_multiball import BallHelpers

LIGHTS = ('cross5', 'cross1', 'vend1', 'sling_left_top')


class TestScoopFlash(BallHelpers):

    def setUp(self):
        super().setUp()
        self.scoop = self.machine.ball_devices.bd_scoop
        self.coil = self.machine.coils.c_scoop
        self.kicks = []
        pulse = self.coil.hw_driver.pulse

        def kicked(*args, **kwargs):
            self.kicks.append(self.machine.clock.get_time())
            return pulse(*args, **kwargs)
        self.coil.hw_driver.pulse = kicked
        self.flashing = False
        self.machine.events.add_handler('scoop_flash', self.flash_started)

    def flash_started(self, **kwargs):
        del kwargs
        self.flashing = True

    def ball_in(self):
        self.kicks.clear()      # ball search may have tried the empty scoop
        self.machine.default_platform.add_ball_to_device(self.scoop)

    def flashes(self, light, seconds):
        """Run on until the kick, counting light's turns to full white.

        From when the flash starts: the scoop's crosshair is white before
        it, when it's one of the quest's.
        """
        count, was, self.flashing = 0, False, False
        for _ in range(int(seconds / .01)):
            self.advance_time_and_run(.01)
            white = self.machine.lights[light].get_color().hex == 'ffffff'
            count += self.flashing and white and not was
            was = self.flashing and white
            if self.kicks:
                break
        return count

    def start(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)

    def test_every_light_flashes_three_times_then_it_kicks(self):
        for light in LIGHTS:
            with self.subTest(light=light):
                self.setUpScoop()
                start = self.machine.clock.get_time()
                self.assertEqual(3, self.flashes(light, 1.5))
                self.assertEqual(1, len(self.kicks))
                self.assertGreater(self.kicks[0] - start, .74)
                self.assertLess(self.kicks[0] - start, 1.3)

    def setUpScoop(self):
        if not self.machine.game:
            self.start()
        self.advance_time_and_run(5)
        self.ball_in()

    def test_a_held_ball_flashes_when_its_let_go(self):
        self.start()
        self.player_caps(200)
        self.ball_in()
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')
        self.assertEqual(0, self.flashes('cross5', 3))
        self.assertEqual([], self.kicks)
        self.machine.modes.vending_store.stop()
        self.assertEqual(3, self.flashes('cross5', 3))
        self.assertEqual(1, len(self.kicks))
        self.advance_time_and_run(2)
        self.assertEqual(0, self.scoop.balls)

    def player_caps(self, caps):
        self.machine.game.player.caps_collected = caps
        self.advance_time_and_run(8)

    def test_the_ball_still_comes_out_if_the_game_ends(self):
        self.start()
        self.ball_in()
        self.advance_time_and_run(.9)
        self.machine.game.end_game()
        self.advance_time_and_run(5)
        self.assertEqual(0, self.scoop.balls)

    def test_a_ball_in_attract_is_kicked_straight_out(self):
        self.ball_in()
        self.advance_time_and_run(3)
        self.assertEqual(0, self.scoop.balls)
