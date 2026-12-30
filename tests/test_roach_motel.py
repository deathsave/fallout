"""Tests the Rad Roach Motel video mode and how it opens."""

import os
import re

from modes.roach_motel.code import roach_motel as rules
from tests import test_vault_multiball

SCREEN = os.path.join(os.path.dirname(__file__), os.pardir, 'scripts',
                      'roach_motel.gd')


class MotelHelpers(test_vault_multiball.BallHelpers):

    def player(self):
        return self.machine.game.player

    def scoop(self):
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)

    def feats(self, *events):
        for event in events:
            self.post_event(event)
            self.advance_time_and_run(.1)

    def open_motel(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(10)
        self.feats('quest_completed', 'vats_shots_hit_complete')
        self.assertEqual(1, self.player().roach_motel_open)

    def check_in(self):
        self.open_motel()
        self.scoop()
        self.assertModeRunning('roach_motel')
        self.game = self.machine.modes['roach_motel']

    def flip(self, side):
        self.hit_and_release_switch(
            's_left_flipper' if side < 0 else 's_right_flipper')

    def under(self, side, kinds, reach=40):
        now = self.machine.clock.get_time()
        return [n for n, (s, kind, speed, since) in self.game.living.items()
                if s == side and kind in kinds
                and abs((now - since) * speed - rules.BOOT_AT) < reach]

    def play(self, stomp=('roach', 'golden'), mama=True):
        """Play to the end, stomping these when they're under a boot."""
        side = 1
        for _ in range(3000):
            self.advance_time_and_run(.02)
            if not self.game.active:
                break
            if self.game.mama is None:
                for s in (-1, 1):
                    if self.under(s, stomp):
                        self.flip(s)
            elif mama and self.game.mama < rules.MAMA_HITS:
                self.flip(side)
                side = -side
                self.advance_time_and_run(.1)


class TestOpening(MotelHelpers):

    def test_two_feats_open_it(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(10)
        self.mock_event('roach_motel_lit')
        self.feats('hunt_creature_killed')
        self.assertEqual(0, self.player().roach_motel_open)
        self.feats('quest_completed')
        self.assertEqual(1, self.player().roach_motel_open)
        self.assertTrue(self.machine.ball_holds.roach_motel_hold.enabled)
        self.assertEventNotCalled('roach_motel_lit')    # after the pop-up
        self.advance_time_and_run(1.5)
        self.assertEventCalled('roach_motel_lit', times=1)

    def test_closed_scoop_does_nothing(self):
        self.start_game_and_plunge()
        self.scoop()
        self.assertModeNotRunning('roach_motel')

    def test_gets_the_ball_before_the_store(self):
        self.open_motel()
        self.player().caps_collected = 200
        self.advance_time_and_run(.1)
        self.assertTrue(self.machine.ball_holds.vending_hold.enabled)
        self.scoop()
        self.assertModeRunning('roach_motel')
        self.assertModeNotRunning('vending_store')
        self.assertEqual(0, self.machine.ball_holds.vending_hold.balls_held)

    def test_waits_for_clocks_quests_multiballs_and_wizards(self):
        self.open_motel()
        hold = self.machine.ball_holds.roach_motel_hold
        for mode in ('creature_hunt', 'radstorm', 'vats'):
            self.machine.modes[mode].start()
            self.advance_time_and_run(.1)
            self.assertFalse(hold.enabled, mode)
            self.machine.modes[mode].stop()
            self.advance_time_and_run(.1)
            self.assertTrue(hold.enabled, mode)
        self.post_event('multiball_vault_multiball_started')
        self.advance_time_and_run(.1)
        self.assertFalse(hold.enabled)
        self.post_event('multiball_vault_multiball_ended')
        self.advance_time_and_run(.1)
        self.assertTrue(hold.enabled)
        self.player().quest_running = 1
        self.post_event('quest_intro')
        self.advance_time_and_run(.1)
        self.assertFalse(hold.enabled)
        self.post_event('quest_ended')
        self.advance_time_and_run(.1)
        self.assertTrue(hold.enabled)
        self.player().dam_lit = 1
        self.post_event('hoover_dam_lit')
        self.advance_time_and_run(.1)
        self.assertFalse(hold.enabled)

    def test_stays_open_for_the_next_ball(self):
        self.open_motel()
        self.advance_time_and_run(10)
        self.drain_ball()
        self.advance_time_and_run(15)
        self.assertEqual(2, self.player().ball)
        self.assertTrue(self.machine.ball_holds.roach_motel_hold.enabled)


class TestMotel(MotelHelpers):

    def test_screen_uses_the_same_distances(self):
        with open(SCREEN) as f:
            text = f.read()
        for name in ('PATH', 'BOOT_AT', 'REACH'):
            drawn = re.search(r'const %s := ([\d.]+)' % name, text).group(1)
            self.assertEqual(getattr(rules, name), float(drawn), name)

    def test_perfect_game(self):
        self.check_in()
        self.mock_event('roach_motel_over')
        self.mock_event('roach_motel_bite')
        before, caps = self.player().score, self.player().caps_collected
        self.play()
        self.assertEventNotCalled('roach_motel_bite')
        over = self._last_event_kwargs['roach_motel_over']
        self.assertEqual(1, over['spotless'])
        self.assertEqual(20, over['caps'])
        # everyone but the 3 cats, and Big Mama
        self.assertEqual(rules.SPAWNS - 3 + 1, over['squashed'])
        self.assertEqual(before + over['total'], self.player().score)
        self.assertEqual(caps + 20, self.player().caps_collected)
        self.assertGreater(over['total'], rules.MAMA + rules.SPOTLESS)

    def test_nobody_at_the_flippers(self):
        self.check_in()
        self.mock_event('roach_motel_over')
        self.mock_event('roach_motel_mama')
        before = self.player().score
        self.advance_time_and_run(20)
        self.assertEventCalled('roach_motel_over', times=1)
        self.assertEventNotCalled('roach_motel_mama')
        self.assertEqual(before, self.player().score)
        self.assertModeNotRunning('roach_motel')

    def test_mama_wins_if_you_stop(self):
        self.check_in()
        self.mock_event('roach_motel_over')
        self.play(mama=False)
        over = self._last_event_kwargs['roach_motel_over']
        self.assertEqual(0, over['spotless'])
        self.assertModeNotRunning('roach_motel')

    def test_ball_comes_back_and_the_game_carries_on(self):
        self.check_in()
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(8)
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(20)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)
        self.assertEqual(1, self.machine.game.balls_in_play)
        self.assertEqual(0, self.player().roach_motel_open)
        self.assertFalse(self.machine.ball_holds.roach_motel_hold.enabled)
        self.scoop()
        self.assertModeNotRunning('roach_motel')

    def wait_for(self, kind):
        """Until one of these is under a boot (stomping the others)."""
        others = tuple({'roach', 'golden', 'cat'} - {kind, 'cat'})
        for _ in range(3000):
            self.advance_time_and_run(.02)
            for side in (-1, 1):
                if self.under(side, (kind,)):
                    return side
                if self.under(side, others):
                    self.flip(side)
        self.fail('no ' + kind)

    def test_stomping_the_cat(self):
        self.check_in()
        side = self.wait_for('cat')
        self.mock_event('roach_motel_stomp')
        before = self.player().score
        self.flip(side)
        self.advance_time_and_run(.02)
        self.assertEqual('cat', self._last_event_kwargs[
            'roach_motel_stomp']['result'])
        self.assertEqual(0, self.game.streak)
        self.assertEqual(before, self.player().score)
        self.assertEqual(rules.BITES, self.game.bites)
        # it's on the boot: that side can't stomp for a while
        self.advance_time_and_run(1)
        self.flip(side)
        self.advance_time_and_run(.02)
        self.assertEventCalled('roach_motel_stomp', times=1)
        self.advance_time_and_run(.6)
        self.flip(side)
        self.advance_time_and_run(.02)
        self.assertEventCalled('roach_motel_stomp', times=2)

    def test_a_miss_ends_the_streak(self):
        self.check_in()
        side = self.wait_for('roach')
        self.flip(side)
        self.advance_time_and_run(.02)
        self.assertGreater(self.game.streak, 0)
        self.flip(-side)
        self.advance_time_and_run(.02)
        self.assertEqual(0, self.game.streak)

    def test_flippers_wait_for_the_intro(self):
        self.check_in()
        self.mock_event('roach_motel_stomp')
        self.flip(-1)
        self.advance_time_and_run(.5)
        self.assertEventNotCalled('roach_motel_stomp')

    def test_mama_wants_both_boots(self):
        self.check_in()
        self.game.to_come = []
        self.game.playing = True
        self.game.delay.clear()
        self.game._anyone_left()
        self.advance_time_and_run(1)
        for _ in range(5):
            self.flip(1)
            self.advance_time_and_run(.05)
        self.assertEqual(1, self.game.mama)
        self.flip(-1)
        self.advance_time_and_run(.05)
        self.assertEqual(2, self.game.mama)

    def test_every_plan_can_be_played(self):
        """No roach is under the boot together with a cat."""
        for _ in range(500):
            plan = rules.RoachMotel.plan()
            self.assertEqual(rules.SPAWNS, len(plan))
            kinds = [p[2] for p in plan]
            self.assertEqual(3, kinds.count('cat'))
            self.assertEqual(2, kinds.count('golden'))
            now, seen = 0, []
            for gap, side, kind, speed in plan:
                seen.append((side, kind,
                             now + (rules.BOOT_AT - rules.REACH) / speed,
                             now + (rules.BOOT_AT + rules.REACH) / speed,
                             now + rules.BOOT_AT / speed))
                now += gap
            for side, kind, start, end, _ in seen:
                if kind != 'cat':
                    continue
                for s, k, _, _, middle in seen:
                    if s == side and k != 'cat':
                        self.assertFalse(start <= middle <= end, plan)
