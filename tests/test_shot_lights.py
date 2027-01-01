"""Tests a crosshair showing everything its shot would collect in turn
(modes/shot_lights), and the combo lights that share the ramps with it."""

from mpf.core.rgb_color import RGBColor

from modes.shot_lights.code.shot_lights import SHOT_MODES, alike, distinct
from tests.test_vault_multiball import BallHelpers

WHITE = 'FFFFFF'
CYAN = '00DDFF'
RED = 'FF0000'
GREEN = 'AAFF00'
AMBER = 'FFAA00'
PURPLE = '9933FF'
OFF = '000000'


class TestShotLights(BallHelpers):

    COMBOS = True

    def start(self):
        self.start_game_and_plunge()
        self.post_event('skill_shot_over')
        self.advance_time_and_run(1)
        self.player = self.machine.game.player

    def no_whites(self):
        """Put the quests' white crosshairs out, without lighting a quest."""
        self.player.quest_hit_mask = 127
        self.machine.modes.quests._refresh()

    def ramp(self, name):
        self.hit_and_release_switch('s_{}_ramp'.format(name))
        self.advance_time_and_run(1)        # the hit burst is over

    def seen(self, cross, seconds=1.6):
        """The colours a crosshair shows, in order, repeats dropped."""
        colors = []
        for _ in range(round(seconds / .05)):
            self.advance_time_and_run(.05)
            color = self.machine.lights[cross].get_color().hex.upper()
            if not colors or colors[-1] != color:
                colors.append(color)
        return colors

    def crack_armor(self):
        self.post_event('alpha_armor_cracked')
        self.advance_time_and_run(1)        # its ripple is over

    def assertAlternates(self, cross, *colors):
        seen = self.seen(cross, .4 * len(colors) * 2)
        self.assertEqual(set(colors) | {OFF}, set(seen), cross)
        lit = [c for c in seen if c != OFF]
        for a, b in zip(lit, lit[1:]):      # never the same one twice
            self.assertNotEqual(a, b, seen)

    # combo lights

    def test_a_ramp_flashes_the_other_two_cyan(self):
        self.start()
        self.no_whites()
        self.ramp('left')
        for cross in ('cross4', 'cross6'):
            self.assertEqual({CYAN, OFF}, set(self.seen(cross, .6)), cross)
        self.assertEqual([OFF], self.seen('cross2', .6))

    def test_the_combo_lights_move_with_the_chain(self):
        self.start()
        self.no_whites()
        self.ramp('left')
        self.ramp('center')
        self.assertIn(CYAN, self.seen('cross2', .6))
        self.assertIn(CYAN, self.seen('cross6', .6))
        self.assertEqual([OFF], self.seen('cross4', .6))

    def test_the_combo_lights_go_out_with_the_window(self):
        self.start()
        self.no_whites()
        self.ramp('left')
        self.advance_time_and_run(4.2)
        self.assertEqual([OFF], self.seen('cross4', .6))

    def test_a_multiball_puts_the_combo_lights_out(self):
        self.start()
        self.no_whites()
        self.ramp('left')
        self.post_event('multiball_vault_multiball_started')
        self.advance_time_and_run(.1)
        self.assertEqual([], self.machine.modes.combos.collectable_lights())

    # two things on one shot

    def test_one_thing_is_left_to_its_own_light(self):
        self.start()
        self.assertEqual([WHITE], self.seen('cross4'))
        self.assertEqual({}, self.machine.modes.shot_lights._shown)

    def test_a_combo_and_a_white_crosshair_take_turns(self):
        self.start()
        self.ramp('left')
        self.assertAlternates('cross4', WHITE, CYAN)
        self.assertAlternates('cross6', WHITE, CYAN)
        # the left ramp has neither, and the others only their white
        self.assertEqual([OFF], self.seen('cross2', .5))
        self.advance_time_and_run(3)
        self.assertEqual([WHITE], self.seen('cross4', .6))

    def test_collecting_one_leaves_the_other(self):
        self.start()
        self.machine.modes.radstorm.start()
        self.advance_time_and_run(.2)
        self.player.radstorm_value = 250000
        self.machine.modes.deathclaw.start()
        self.advance_time_and_run(.2)
        self.crack_armor()
        self.assertAlternates('cross4', RED, GREEN)
        self.post_event('radstorm_over')
        self.advance_time_and_run(.2)
        # the white crosshairs are back, with the Alpha
        self.assertAlternates('cross4', RED, WHITE)
        self.post_event('alpha_armor_regrown')
        self.advance_time_and_run(.2)
        self.assertEqual([WHITE], self.seen('cross4', .6))

    def test_three_things_all_take_a_turn(self):
        self.start()
        self.machine.modes.radstorm.start()
        self.machine.modes.deathclaw.start()
        self.advance_time_and_run(.2)
        self.crack_armor()
        self.machine.modes.vats.start()
        self.advance_time_and_run(.2)
        for shot in self.machine.shots.values():
            if shot.name.startswith('vats_'):
                shot.disable()
        self.machine.timers.vats_hop_timer.stop()
        self.post_event('vats_light_cross4')
        self.advance_time_and_run(.2)
        self.assertAlternates('cross4', AMBER, RED, GREEN)
        self.assertAlternates('cross6', RED, GREEN)

    def test_colours_that_look_alike_are_told_apart(self):
        self.start()
        self.machine.modes.deathclaw.start()
        self.machine.modes.creature_hunt.start()
        self.advance_time_and_run(.5)
        for shot in self.machine.shots.values():
            if shot.name.startswith('hunt_'):
                shot.disable()
        self.machine.shots.hunt_left_ramp.enable()
        self.crack_armor()
        self.assertAlternates('cross2', RED, PURPLE)
        # the right ramp only has the Alpha: left to its own light
        self.assertNotIn('cross6', self.machine.modes.shot_lights._shown)

    def test_the_roach_motel_shares_the_scoop_with_a_white_crosshair(self):
        self.start()
        self.player.roach_motel_open = 1
        self.machine.modes.roaches._refresh()
        self.advance_time_and_run(.2)
        self.assertAlternates('cross5', '60FF20', WHITE)

    def test_a_hit_burst_shows_over_the_turns(self):
        self.start()
        self.machine.modes.radstorm.start()
        self.machine.modes.deathclaw.start()
        self.advance_time_and_run(.2)
        self.crack_armor()
        turns = self.machine.modes.shot_lights._shown['cross4'][1]
        for name in ('deathclaw', 'radstorm'):
            self.assertLess(self.machine.modes[name].priority, turns)
        self.assertLess(turns, self.machine.modes.deathclaw.priority + 40)

    def test_lights_only_there_to_look_at_dont_take_a_turn(self):
        self.start()
        self.no_whites()
        self.player.quest_running = 1
        self.machine.modes.quest_caravan.start()
        self.advance_time_and_run(.2)
        quest = self.machine.modes.quest_caravan
        self.assertEqual([quest.route[0]],
                         [c for c, _ in quest.collectable_lights()])

    def test_the_turns_end_with_the_ball(self):
        self.start()
        self.advance_time_and_run(15)
        self.ramp('left')
        self.assertTrue(self.machine.modes.shot_lights._shown)
        self.machine.modes.shot_lights.stop()
        self.advance_time_and_run(.1)
        for cross in ('cross4', 'cross6'):
            self.assertNotIn('shot_lights', [
                entry.key for entry in self.machine.lights[cross].stack])

    def test_every_shot_mode_has_its_shots(self):
        self.start()
        found = {}
        for mode, _, cross, _ in self.machine.modes.shot_lights._shots:
            found.setdefault(mode.name, set()).add(cross)
        ramps = {'cross2', 'cross4', 'cross6'}
        every = {'cross%d' % n for n in range(1, 8)}
        self.assertEqual({
            'vats': every, 'deathclaw': ramps, 'radstorm': ramps,
            'creature_hunt': every - {'cross4'},
            'vault_evacuation': ramps | {'cross3'},
            'skill_shot': every - {'cross1'}}, found)
        self.assertEqual(len(SHOT_MODES), len(found))

    def test_distinct_colours(self):
        self.assertEqual([RED, WHITE], distinct([RED, WHITE]))
        self.assertEqual([RED, PURPLE], distinct([RED, RED]))
        shown = distinct([RED, 'FF4400', 'FF0011'])
        self.assertEqual(3, len(shown))
        for i, color in enumerate(shown):
            for other in shown[i + 1:]:
                self.assertFalse(alike(color, other))
        self.assertEqual((255, 0, 0), RGBColor(RED).rgb)
