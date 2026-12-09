"""Tests the shared hit light shows (shows/, made by tools/gen_hit_shows.py)
and that modes play them when their shots are hit."""

import importlib.util
import os
import tempfile

from tests.test_vault_multiball import BallHelpers

ROOT = os.path.join(os.path.dirname(__file__), os.pardir)


class TestHitEffects(BallHelpers):

    def colors(self, light, seconds=.6):
        """Every colour `light` shows over the next `seconds`, every 20ms."""
        seen = []
        for _ in range(int(seconds / .02)):
            self.advance_time_and_run(.02)
            seen.append(self.machine.lights[light].get_color().hex.upper())
        return seen

    def test_shows_match_their_generator(self):
        spec = importlib.util.spec_from_file_location(
            'gen_hit_shows', os.path.join(ROOT, 'tools', 'gen_hit_shows.py'))
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        with tempfile.TemporaryDirectory() as tmp:
            gen.OUT = tmp
            for name, fn in gen.SHOWS.items():
                gen.write(name, fn)
                with open(os.path.join(tmp, name + '.yaml')) as made, \
                        open(os.path.join(ROOT, 'shows', name + '.yaml')) as kept:
                    self.assertEqual(made.read(), kept.read(),
                                     'shows/%s.yaml is stale: re-run '
                                     'tools/gen_hit_shows.py' % name)
                self.assertIn(name, self.machine.shows)

    def test_hunt_hit_bursts_the_crosshair_and_slashes(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for _ in range(30):
            self.hit_and_release_switch('s_cspinner')
            self.advance_time_and_run(.1)
        self.assertModeRunning('creature_hunt')
        self.machine.shots['hunt_left_ramp'].enable()
        self.machine.shots['hunt_left_ramp'].hit()
        self.advance_time_and_run(.01)
        burst = self.colors('cross2')
        self.assertIn('FFFFFF', burst)
        self.assertIn('FF2000', burst)
        self.post_event('hunt_shots_hit', shot='hunt_left_ramp')
        self.assertIn('FF2000', self.colors('sling_right_bottom'))

    def test_finishers_light_the_playfield(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        cases = [
            ('radstorm_collected', {}, 'rads5', 'AAFF00'),
            ('skill_shots_lit_hit', {'shot': 'skill_scoop'}, 'cross5', '9933FF'),
            ('skill_shot_made', {}, 'cross4', '9933FF'),
            ('vats_shots_hit_complete', {}, 'power5', '33FF55'),
            ('hunt_creature_killed', {}, 'sling_left_top', 'FF2000'),
        ]
        for event, kwargs, light, color in cases:
            with self.subTest(event=event):
                self.post_event_with_params(event, **kwargs)
                self.assertIn(color, self.colors(light))
                self.advance_time_and_run(1)
