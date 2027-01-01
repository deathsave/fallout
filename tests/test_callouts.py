"""Tests the spoken callouts (modes/callouts)."""

import glob
import os
import re
from unittest.mock import patch

from mpf.core.bcp.bcp_interface import BcpInterface

from tests.test_vault_multiball import BallHelpers

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestCallouts(BallHelpers):

    def said(self, action):
        """The callouts played while action runs."""
        with patch.object(BcpInterface, 'bcp_trigger') as trigger:
            action()
            self.advance_time_and_run(.5)
        return [name[len('callout_'):] for c in trigger.call_args_list
                if c.kwargs.get('name') == 'sounds_play'
                for name in c.kwargs['settings']
                if name.startswith('callout_')]

    def after(self, event, **kwargs):
        return self.said(lambda: self.post_event_with_params(event, **kwargs))

    def test_every_callout_has_its_clip(self):
        with open(os.path.join(ROOT, 'modes', 'callouts', 'config',
                               'callouts.yaml')) as f:
            used = set(re.findall(r'^ +(callout_\w+):', f.read(), re.M))
        clips = {os.path.basename(p)[:-4] for p in glob.glob(
            os.path.join(ROOT, 'sounds', 'voice', 'callout_*.mp3'))}
        self.assertEqual(clips, used)

    def test_every_voice_line_gives_up_waiting(self):
        """The voice channel queues, so a line with no limit could come
        long after what it's about."""
        for path in glob.glob(os.path.join(ROOT, 'modes', '*', 'config',
                                           '*.yaml')):
            with open(path) as f:
                text = f.read()
            self.assertEqual(
                len(re.findall(r'^ +bus: voice$', text, re.M)),
                len(re.findall(r'^ +bus: voice\n +max_queue_time: \ds$',
                               text, re.M)), path)

    def test_what_to_shoot(self):
        self.start_game_and_plunge()
        for event, callout in (
                ('quest_lit', 'quest_scoop'),
                ('quest_reminder', 'quest_scoop'),
                ('alpha_armor_cracked', 'cracked'),
                ('evac_ramps_rescued_complete', 'seal'),
                ('mutation_super_lit', 'super_scoop'),
                ('extra_ball_awarded', 'extra_ball')):
            self.assertIn(callout, self.after(event), event)

    def test_a_quest_leaves_out_a_scoop_that_is_taken(self):
        self.start_game_and_plunge()
        self.machine.game.player.quest_scoop = 0
        self.assertEqual(['quest_lit'], self.after('quest_lit'))
        self.assertEqual(['quest_lit'], self.after('quest_reminder'))

    def test_vending_only_as_it_opens(self):
        self.start_game_and_plunge()
        player = self.machine.game.player
        player.caps_collected = 90

        def add():
            player.caps_collected += 20
        self.assertEqual(['vending'], self.said(add))
        self.assertEqual([], self.said(add))

    def test_jackpot_only_as_it_lights(self):
        self.start_game_and_plunge()
        player = self.machine.game.player

        def add():
            player.mutation_jackpot += 5000
        self.assertEqual(['jackpot'], self.said(add))
        self.assertEqual([], self.said(add))

    def test_ten_seconds(self):
        self.start_game_and_plunge()
        for timer in ('vats', 'hunt', 'alpha'):
            event = 'timer_%s_timer_tick' % timer
            self.assertEqual(['ten_seconds'], self.after(event, ticks=10))
            self.assertEqual([], self.after(event, ticks=9))

    def test_companion_lines(self):
        self.start_game_and_plunge()
        player = self.machine.game.player
        for event, line in (
                ('quest_completed', 'quest'),
                ('hunt_creature_killed', 'hunt'),
                ('vats_shots_hit_complete', 'vats'),
                ('alpha_killed', 'alpha')):
            for karma, said in (('GOOD', ['good_' + line]),
                                ('EVIL', ['evil_' + line]), ('', [])):
                with self.subTest(event=event, karma=karma):
                    player.karma = karma
                    self.assertEqual(said, [
                        name for name in self.after(event)
                        if name.startswith(('good_', 'evil_'))])
        self.assertEqual(['evil_robbed'], self.after('vending_robbed'))
        self.assertEqual(['evil_busted'], self.after('vending_rob_failed'))

    def test_companion_line_on_later_balls(self):
        self.start_game_and_plunge()
        self.machine.game.player.karma = 'EVIL'
        self.advance_time_and_run(16)       # past the ball start save

        def next_ball():
            self.drain_ball()
            self.advance_time_and_run(15)
        self.assertIn('evil_ball', self.said(next_ball))
        self.assertEqual(2, self.machine.game.player.ball)

    def test_companion_menu(self):
        self.machine.modes.companions.choosing = True
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertIn('companion', self.after('slide_base_slide_created'))
        self.assertEqual(['good_chosen'], self.said(
            lambda: self.release_switch_and_run('s_shooter_lane', .1)))
