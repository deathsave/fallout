"""Tests the attract mode light show."""

from tests.machine_test_case import FalloutMachineTestCase
from tests.test_vault_multiball import BallHelpers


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
        self.advance_time_and_run(91)            # a little over one loop
        first = list(self.on_screen)
        self.advance_time_and_run(89)
        expected = ['show_final_scores', 'attract_slide1', 'fo1_logo_slide',
                    'fo1_get_ready_slide', 'attract_derby',
                    'dspc_animation_slide', 'attract_slide2',
                    'attract_weather', 'fo2_logo_slide', 'fo2_get_ready_slide',
                    'show_high_scores', 'show_records', 'attract_dance',
                    'attract_slide3']
        self.assertEqual(expected, first[:14])
        self.assertEqual(expected * 2, self.on_screen[:28])


class TestAttractTips(FalloutMachineTestCase):

    """The display 2 attract loop: a title card, then the gameplay tips.

    Models each display's GMC stack (by priority, display2_idle is under
    the tips show): a slide action without a target goes
    to display 1, so a remove that forgets target: display2 leaves the
    slide up on display 2.
    """

    TIPS = ['RADIATION', 'V.A.T.S.', 'THE VAULT', 'STIM PACKS',
            'BOTTLE CAPS', 'LOOPS', 'QUESTS', 'CREATURE HUNT', 'RADSTORM',
            'PERKS', 'POWER ARMOR', 'SKILL SHOT', 'DOGMEAT', 'RAMP STREAK',
            'THE GREAT WAR', 'EXTRA BALL', 'S.P.E.C.I.A.L.', 'HOOVER DAM',
            'COMBOS']
    # the title card (5s), then 8 seconds a tip
    LOOP = 5 + 8 * len(TIPS)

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
        self.advance_time_and_run(self.LOOP - 4)
        self.assertEqual(self.TIPS, self.tips)
        self.assertEqual(['attract_tips_title']
                         + [('attract_tip', 'attract_tip_b')[n % 2]
                            for n in range(len(self.TIPS))],
                         self.on_screen)

    def test_loop_starts_over_with_the_title(self):
        self.advance_time_and_run(self.LOOP + 1)
        self.assertEqual('attract_tips_title', self.on_screen[-1])
        self.assertEqual({'display2_idle', 'attract_tips_title'},
                         set(self.stacks['display2']))
        self.advance_time_and_run(5)
        self.assertEqual(self.TIPS + ['RADIATION'], self.tips)

    def test_one_tip_at_a_time(self):
        for _ in range(2 * self.LOOP):
            self.advance_time_and_run(1)
            up = [s for s in self.stacks['display2'] if s != 'display2_idle']
            self.assertEqual(1, len(up), up)

    def test_display1_shows_no_tips(self):
        self.advance_time_and_run(60)
        self.assertEqual([], [s for s in self.stacks['display1']
                              if 'tip' in s])

    def showing(self):
        """The tip (or title card) on top of display 2."""
        top = self.on_screen[-1]
        return self.tips[-1] if top in ('attract_tip', 'attract_tip_b') else top

    def flip(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def test_right_flipper_advances(self):
        self.advance_time_and_run(1)
        self.assertEqual('attract_tips_title', self.showing())
        self.flip('s_right_flipper')
        self.assertEqual('RADIATION', self.showing())
        self.flip('s_right_flipper')
        self.assertEqual('V.A.T.S.', self.showing())

    def test_left_flipper_goes_back(self):
        self.advance_time_and_run(14)           # on V.A.T.S.
        self.assertEqual('V.A.T.S.', self.showing())
        self.flip('s_left_flipper')
        self.assertEqual('RADIATION', self.showing())
        self.flip('s_left_flipper')
        self.assertEqual('attract_tips_title', self.showing())
        self.flip('s_left_flipper')             # wraps around to the last tip
        self.assertEqual(self.TIPS[-1], self.showing())
        self.flip('s_right_flipper')            # and forward to the title
        self.assertEqual('attract_tips_title', self.showing())

    def test_paging_keeps_one_slide_up(self):
        for switch in ['s_right_flipper'] * 9 + ['s_left_flipper'] * 9:
            self.flip(switch)
            up = [n for n in self.stacks['display2'] if n != 'display2_idle']
            self.assertEqual(1, len(up), up)

    def test_page_gets_its_full_time(self):
        self.advance_time_and_run(12)           # RADIATION, 1s from the end
        self.flip('s_left_flipper')
        self.assertEqual('attract_tips_title', self.showing())
        self.advance_time_and_run(4.5)
        self.assertEqual('attract_tips_title', self.showing())
        self.advance_time_and_run(.6)
        self.assertEqual('RADIATION', self.showing())

    def test_flippers_do_nothing_to_tips_in_a_game(self):
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('base')
        before = (list(self.tips), list(self.stacks['display2']))
        self.flip('s_right_flipper')
        self.flip('s_left_flipper')
        self.assertEqual(before, (self.tips, self.stacks['display2']))



class TestFinalScoresAfterAGame(BallHelpers):

    """Attract starts with the final scores, for 10 seconds, after a game
    as well as on every loop."""

    def test_first_slide_for_ten_seconds(self):
        show = self.machine.shows['attract_display_show']
        steps = [s for s in show.show_steps if 'slides' in s]
        self.assertEqual('play',
                         steps[0]['slides']['show_final_scores']['action'])
        self.assertEqual(10, steps[0]['duration'])
        self.assertEqual('remove',
                         steps[1]['slides']['show_final_scores']['action'])
        shown = [n for s in steps for n, e in s['slides'].items()
                 if e.get('action', 'play') == 'play']
        self.assertEqual(1, shown.count('show_final_scores'), "once a loop")

    def test_a_game_ending_goes_to_attract_with_the_scores(self):
        self.start_game_and_plunge()
        self.machine.game.player.score = 0       # no high score to enter
        while self.machine.game:
            self.advance_time_and_run(16)
            self.drain_ball()
            self.advance_time_and_run(15)
            if self.machine.game and self.machine.game.balls_in_play:
                self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(1)
        self.assertModeRunning('attract')
        self.assertIn('player1_score', self.machine.variables.machine_vars)
