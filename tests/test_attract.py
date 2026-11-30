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

    """The display 2 attract loop: a title card, then the gameplay tips.

    Models each display's GMC stack (by priority, display2_idle is under
    the tips show): a slide action without a target goes
    to display 1, so a remove that forgets target: display2 leaves the
    slide up on display 2.
    """

    TIPS = ['RADIATION', 'V.A.T.S.', 'THE VAULT', 'STIM PACKS',
            'BOTTLE CAPS', 'LOOPS']

    def setUp(self):
        super().setUp()
        self.stacks = {'display1': [], 'display2': []}
        self.on_screen = []         # (slide, tip title) on display 2
        self.tips = []
        player = self.machine.show_controller.show_players['slides']
        play = player.play

        def record(settings, context, calling_context, priority=0, **kwargs):
            for name, entry in settings.items():
                stack = self.stacks[entry.get('target') or 'display1']
                action = entry.get('action', 'play')
                if action == 'play' and name not in stack:
                    stack.append(name)
                    title = (entry.get('tokens') or {}).get('tip_title')
                    if title:
                        self.tips.append(title)
                elif action == 'remove' and name in stack:
                    stack.remove(name)
            # the tips show (priority 300) is above display2_idle
            up = [n for n in self.stacks['display2'] if n != 'display2_idle']
            top = up[-1] if up else 'display2_idle'
            if not self.on_screen or self.on_screen[-1] != top:
                self.on_screen.append(top)
            return play(settings, context, calling_context, priority, **kwargs)
        player.play = record
        # attract (and its tips show) started before the hook; start it over
        self.machine.modes['attract'].stop()
        self.advance_time_and_run(.1)
        self.machine.modes['attract'].start()
        self.advance_time_and_run(.01)

    def test_title_then_every_tip(self):
        self.advance_time_and_run(50)
        self.assertEqual(self.TIPS, self.tips)
        self.assertEqual(['attract_tips_title', 'attract_tip',
                          'attract_tip_b', 'attract_tip', 'attract_tip_b',
                          'attract_tip', 'attract_tip_b'], self.on_screen)

    def test_loop_starts_over_with_the_title(self):
        self.advance_time_and_run(54)
        self.assertEqual('attract_tips_title', self.on_screen[-1])
        self.assertEqual({'display2_idle', 'attract_tips_title'},
                         set(self.stacks['display2']))
        self.advance_time_and_run(5)
        self.assertEqual(self.TIPS + ['RADIATION'], self.tips)

    def test_one_tip_at_a_time(self):
        for _ in range(110):
            self.advance_time_and_run(1)
            up = [s for s in self.stacks['display2'] if s != 'display2_idle']
            self.assertEqual(1, len(up), up)

    def test_display1_shows_no_tips(self):
        self.advance_time_and_run(60)
        self.assertEqual([], [s for s in self.stacks['display1']
                              if 'tip' in s])
