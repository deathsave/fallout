"""Tests the attract mode light show."""

from tests.machine_test_case import FalloutMachineTestCase


class TestAttractLightShow(FalloutMachineTestCase):

    def color(self, light):
        return str(self.machine.lights[light].get_color())

    def test_show_plays_and_loops(self):
        self.assertModeRunning('attract')
        # sample every light over one full loop (~15.4s) and make sure each
        # one the show drives actually changes
        lights = list(self.machine.lights.keys())
        seen = {name: set() for name in lights}
        for _ in range(160):
            self.advance_time_and_run(.1)
            for name in lights:
                seen[name].add(self.color(name))
        static = [name for name in lights if len(seen[name]) < 2]
        self.assertEqual([], static, "lights that never change in attract")

    def test_rad_meter_fills_in_order(self):
        self.assertModeRunning('attract')
        # re-sync to the start of the loop
        self.machine.events.post('mode_attract_stopping')
        self.advance_time_and_run(.1)
        self.machine.shows['attract_light_show'].play(priority=300, loops=-1)
        self.advance_time_and_run(.05)
        self.assertEqual('(0, 255, 0)', self.color('rads1'))
        self.assertEqual('(0, 0, 0)', self.color('rads2'))
        self.advance_time_and_run(.12 * 4)
        self.assertEqual('(0, 255, 0)', self.color('rads4'))
        self.assertEqual('(255, 255, 0)', self.color('rads5'))
        self.advance_time_and_run(.12 * 5)
        self.assertEqual('(255, 0, 0)', self.color('rads10'))

    def test_game_start_stops_show(self):
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('base')
        before = {n: self.color(n) for n in ('rads1', 'power1', 'vlock1', 'cap_left')}
        self.advance_time_and_run(3)
        after = {n: self.color(n) for n in ('rads1', 'power1', 'vlock1', 'cap_left')}
        self.assertEqual(before, after, "playfield lights steady once the game starts")
        self.assertEqual('(0, 128, 0)', self.color('rads1'))


class TestAttractSlides(FalloutMachineTestCase):

    """Replays the attract slide show against a model of the GMC stack.

    GMC ignores "play" for a slide already on the stack and shows the
    most recently added one, so a slide the show never removes keeps the
    loop from changing what's on screen.
    """

    def setUp(self):
        super().setUp()
        self.stack = []
        self.on_screen = []
        player = self.machine.show_controller.show_players['slides']
        original = player.play

        display2 = set()

        def play(settings, context, calling_context, priority=0, **kwargs):
            for name, entry in settings.items():
                # model display 1 only; the tips show runs on display 2
                if entry.get('target') == 'display2':
                    display2.add(name)
                if name in display2:
                    continue
                action = entry.get('action', 'play')
                if action == 'play' and name not in self.stack:
                    self.stack.append(name)
                elif action == 'remove' and name in self.stack:
                    self.stack.remove(name)
            top = self.stack[-1] if self.stack else None
            if not self.on_screen or self.on_screen[-1] != top:
                self.on_screen.append(top)
            return original(settings, context, calling_context, priority,
                            **kwargs)
        player.play = play

    def test_slides_restart_when_show_loops(self):
        show = self.machine.shows['attract_display_show']
        show.play(priority=300, loops=-1)
        self.advance_time_and_run(34)            # a little over one loop
        first = list(self.on_screen)
        self.advance_time_and_run(33)
        expected = ['attract_slide1', 'dspc_animation_slide',
                    'show_final_scores', 'attract_slide2',
                    'show_high_scores', 'attract_slide3']
        self.assertEqual(expected, first[:6])
        self.assertEqual(expected * 2, self.on_screen[:12])


class TestAttractTips(FalloutMachineTestCase):

    """The gameplay tips show on display 2 while attract runs."""

    def setUp(self):
        super().setUp()
        self.tips = []
        self.removed = 0
        player = self.machine.show_controller.show_players['slides']
        play = player.play

        def record(settings, context, calling_context, priority=0, **kwargs):
            entry = settings.get('attract_tip')
            if entry:
                if entry.get('action', 'play') == 'play':
                    self.tips.append((entry['tokens']['tip_title'],
                                      entry.get('target')))
                elif entry['action'] == 'remove':
                    self.removed += 1
            return play(settings, context, calling_context, priority, **kwargs)
        player.play = record
        # attract (and its tips show) started before the hook; start it over
        self.machine.modes['attract'].stop()
        self.advance_time_and_run(.1)
        self.machine.modes['attract'].start()
        self.advance_time_and_run(.01)

    def test_every_tip_shows_once_per_loop_on_display2(self):
        self.assertModeRunning('attract')       # attract plays the show itself
        self.advance_time_and_run(59)
        self.assertEqual([(title, 'display2') for title in (
            'RADIATION', 'V.A.T.S.', 'THE VAULT', 'STIM PACKS',
            'BOTTLE CAPS', 'LOOPS')], self.tips)
        self.advance_time_and_run(2)            # the loop starts over
        self.assertEqual('RADIATION', self.tips[-1][0])
        self.assertEqual(7, len(self.tips))

    def test_each_tip_is_removed_before_the_next(self):
        self.assertModeRunning('attract')
        self.advance_time_and_run(9)
        self.assertEqual((1, 1), (len(self.tips), self.removed))
        self.advance_time_and_run(2)
        self.assertEqual((2, 1), (len(self.tips), self.removed))

    def test_display1_shows_no_tips(self):
        show = self.machine.shows['attract_display_show']
        for step in show.show_steps:
            self.assertNotIn('attract_tip', step.get('slides', {}))
