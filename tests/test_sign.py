"""Tests the Fallout sign: a candle flicker for the whole game."""

from tests.test_vault_multiball import BallHelpers

SIGN = ('sign1', 'sign2', 'sign3')


class TestSign(BallHelpers):

    def sample(self, seconds=3):
        """Return each light's colors, sampled every 50ms."""
        seen = {name: [] for name in SIGN}
        for _ in range(int(seconds / .05)):
            self.advance_time_and_run(.05)
            for name in SIGN:
                seen[name].append(tuple(self.machine.lights[name].get_color()))
        return seen

    def assertFlickering(self):
        seen = self.sample()
        for name, colors in seen.items():
            self.assertGreater(len(set(colors)), 10, name)
            for red, green, blue in colors:
                self.assertTrue(red > green > blue, f"{name} isn't yellowish")
                self.assertGreater(red, 100, f"{name} went out")
        self.assertNotEqual(seen['sign1'], seen['sign2'])
        self.assertNotEqual(seen['sign2'], seen['sign3'])

    def test_flickers_through_the_game(self):
        self.start_game_and_plunge()
        self.assertFlickering()
        self.advance_time_and_run(30)   # past the ball save
        self.drain_ball()
        self.assertFlickering()         # still going from ball to ball

    def test_stops_with_the_game(self):
        self.start_game_and_plunge()
        self.machine.game.end_game()
        self.advance_time_and_run(60)    # bonus, match
        self.assertModeNotRunning('game')
        self.machine.modes['attract'].stop()
        self.advance_time_and_run(1)
        for colors in self.sample(1).values():
            self.assertEqual(1, len(set(colors)))
