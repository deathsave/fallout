"""Tests companions (modes/companions): one chosen before ball 1, GOOD or
EVIL, each with a perk."""

import glob
import os
from unittest.mock import patch

from modes.companions.code.companions import COMPANIONS
from tests.test_vault_multiball import BallHelpers

KEYS = [c.key for c in COMPANIONS]


class CompanionHelpers(BallHelpers):

    COMPANIONS = True

    def player(self):
        return self.machine.game.player

    def start_game(self):
        """Start a game with the ball waiting in the shooter lane."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('companions')

    def flip(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def plunge(self):
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(1)

    def play_with(self, key, plunge=True):
        """Start a game, go to key in the menu and plunge."""
        self.start_game()
        for _ in range(KEYS.index(key)):
            self.flip('s_right_flipper')
        self.assertEqual(key, self.player().companion_pick)
        if plunge:
            self.plunge()
            self.assertEqual(key, self.player().companion)

    def next_ball(self):
        """Drain, and wait with the next ball in the shooter lane."""
        self.advance_time_and_run(16)   # past the ball-start save
        ball = self.player().ball
        self.drain_ball()
        self.advance_time_and_run(20)   # bonus, then the next ball
        self.assertModeRunning('companions')
        self.assertEqual(ball + 1, self.player().ball)

    def scored(self, points, source):
        """What adding points from source comes to, with the boost."""
        before = self.player().score
        self.player().add_with_kwargs('score', points, source=source)
        self.advance_time_and_run(.1)
        return self.player().score - before

    def score_from(self, event, **kwargs):
        before = self.player().score
        self.post_event_with_params(event, **kwargs)
        self.advance_time_and_run(.1)
        return self.player().score - before


class TestCompanionMenu(CompanionHelpers):

    def test_opens_on_dogmeat_before_the_first_ball(self):
        self.start_game()
        player = self.player()
        self.assertEqual(1, player.companion_choosing)
        self.assertEqual('dogmeat', player.companion_pick)
        self.assertEqual('1 / 13', player.companion_pick_position)
        self.assertEqual('', player.companion)
        self.assertEqual('', player.karma)

    def test_flippers_go_through_them_all_and_round(self):
        self.start_game()
        for companion in COMPANIONS + COMPANIONS[:1]:
            player = self.player()
            self.assertEqual(companion.key, player.companion_pick)
            self.assertEqual(companion.full_name, player.companion_pick_name)
            self.assertEqual(companion.side, player.companion_pick_side)
            self.assertEqual(companion.perk, player.companion_pick_perk)
            self.flip('s_right_flipper')
        self.flip('s_left_flipper')
        self.flip('s_left_flipper')
        self.assertEqual(KEYS[-1], self.player().companion_pick)

    def test_plunging_takes_the_one_showing(self):
        self.start_game()
        self.mock_event('companion_chosen')
        self.flip('s_left_flipper')
        self.plunge()
        player = self.player()
        self.assertEqual('x6_88', player.companion)
        self.assertEqual('X6-88', player.companion_name)
        self.assertEqual('EVIL', player.karma)
        self.assertEqual(0, player.companion_choosing)
        self.assertEventCalledWith('companion_chosen', companion='x6_88',
                                   karma='EVIL')

    def test_flippers_do_nothing_after_the_plunge(self):
        self.play_with('dogmeat')
        self.flip('s_right_flipper')
        self.assertEqual('dogmeat', self.player().companion)
        self.assertEqual('dogmeat', self.player().companion_pick)

    def test_start_still_adds_a_player(self):
        self.start_game()
        self.flip('s_start')
        self.assertEqual(2, self.machine.game.num_players)
        self.assertEqual(1, self.player().companion_choosing)

    def test_the_companion_stays_all_game(self):
        self.play_with('cait')
        self.next_ball()
        self.mock_event('companion_chosen')
        self.assertEqual(0, self.player().companion_choosing)
        self.flip('s_right_flipper')
        self.plunge()
        self.assertEventNotCalled('companion_chosen')
        self.assertEqual('cait', self.player().companion)
        self.assertEqual('EVIL', self.player().karma)
        self.assertEqual(15000, self.scored(10000, 'vats'))

    def test_each_player_picks_their_own(self):
        self.start_game()
        self.flip('s_start')
        self.plunge()
        self.advance_time_and_run(16)
        self.drain_ball()
        self.advance_time_and_run(15)
        self.assertEqual(2, self.player().number)
        self.assertEqual(1, self.player().companion_choosing)
        self.flip('s_left_flipper')
        self.plunge()
        self.assertEqual(['dogmeat', 'x6_88'],
                         [p.companion for p in self.machine.game.player_list])

    def test_both_sides_are_there_and_keys_are_unique(self):
        self.assertEqual({'GOOD', 'EVIL'}, {c.side for c in COMPANIONS})
        self.assertEqual(len(KEYS), len(set(KEYS)))

    def test_every_picture_belongs_to_a_companion(self):
        for path in glob.glob(os.path.join(
                self.get_machine_path(), 'images', 'companions', '*.*g')):
            name, ext = os.path.splitext(os.path.basename(path))
            self.assertEqual('.png', ext, path)
            self.assertIn(name, KEYS)


class TestCompanionSides(CompanionHelpers):

    def test_good_boosts_quests_and_the_evacuation(self):
        self.play_with('piper')
        for source in ('quest_hack', 'quest_lockpick', 'quest_sneak',
                       'quest_fat_man', 'quest_caravan', 'quest_water_chip',
                       'quest_ghouls', 'quest_settlement', 'vault_evacuation'):
            with self.subTest(source=source):
                self.assertEqual(15000, self.scored(10000, source))
        for source in ('vats', 'creature_hunt', 'deathclaw', 'base'):
            with self.subTest(source=source):
                self.assertEqual(10000, self.scored(10000, source))

    def test_evil_boosts_the_killing(self):
        self.play_with('cait')
        for source in ('vats', 'creature_hunt', 'deathclaw'):
            with self.subTest(source=source):
                self.assertEqual(15000, self.scored(10000, source))
        for source in ('quest_hack', 'vault_evacuation', 'base'):
            with self.subTest(source=source):
                self.assertEqual(10000, self.scored(10000, source))

    def test_no_boost_while_the_menu_is_open(self):
        self.start_game()
        self.assertEqual(10000, self.scored(10000, 'quest_hack'))

    def deed(self, event, **kwargs):
        """Caps and deeds that event gives now."""
        caps, deeds = self.player().caps_collected, self.player().karma_deeds
        self.post_event_with_params(event, **kwargs)
        self.advance_time_and_run(.1)
        return (self.player().caps_collected - caps,
                self.player().karma_deeds - deeds)

    def test_a_good_quest_pays_ten_caps_and_a_deed(self):
        self.play_with('piper')
        self.player().karma = ''            # the baseline
        plain_caps, plain_deeds = self.deed('quest_completed', quest='hack')
        self.assertEqual(0, plain_deeds)
        self.player().karma = 'GOOD'
        caps, deeds = self.deed('quest_completed', quest='hack')
        self.assertEqual(1, deeds)
        self.assertEqual(10, caps - plain_caps)

    def check_evil_deed(self, event):
        self.play_with('cait')
        self.assertEqual((10, 1), self.deed(event))

    def test_completing_vats_is_an_evil_deed(self):
        self.check_evil_deed('vats_shots_hit_complete')

    def test_a_creature_kill_is_an_evil_deed(self):
        self.check_evil_deed('hunt_creature_killed')

    def test_an_alpha_kill_is_an_evil_deed(self):
        self.check_evil_deed('alpha_killed')

    def test_a_deed_on_the_other_side_counts_for_nothing(self):
        self.play_with('piper')
        self.assertEqual((0, 0), self.deed('hunt_creature_killed'))

    def test_the_bonus_pays_for_deeds(self):
        entries = self.machine.modes['bonus'].config['mode_settings'][
            'bonus_entries']
        karma = [e for e in entries if e['entry'] == 'karma']
        self.assertEqual(1, len(karma))
        self.assertEqual('karma_deeds', karma[0]['player_score_entry'])
        self.assertEqual(25000, karma[0]['score'].evaluate({}))


class TestCompanionPerks(CompanionHelpers):

    def test_dogmeat_starts_the_multiplier_at_2x(self):
        self.play_with('dogmeat')
        self.assertEqual(2, self.player().bonus_multiplier)
        self.next_ball()
        self.assertEqual(2, self.player().bonus_multiplier)

    def test_codsworth_brings_a_stim_pack_once(self):
        self.play_with('codsworth')
        self.advance_time_and_run(3)
        self.assertEqual('med5', self.player().state_machine_med_meter_status)
        self.advance_time_and_run(12)       # the ball start save is over
        self.assertTrue(self.machine.ball_saves['stim_pack'].enabled)
        self.drain_ball()
        self.advance_time_and_run(4)
        self.assertEqual(1, self.player().ball)
        self.next_ball()
        self.plunge()
        self.advance_time_and_run(3)
        self.assertNotEqual('med5',
                            self.player().state_machine_med_meter_status)

    def check_cap(self, key, var, cap):
        self.play_with(key)
        self.assertEqual(cap, self.player()[var])
        self.next_ball()
        self.assertEqual(cap, self.player()[var])

    def test_piper_lights_quests_with_two(self):
        self.check_cap('piper', 'quest_crosshairs_needed', 2)

    def test_hancock_speeds_up_the_rads(self):
        self.check_cap('hancock', 'rad_spins_needed', 7)

    def test_x6_88_speeds_up_the_hunts(self):
        self.check_cap('x6_88', 'hunt_spins_needed', 20)

    def test_maccready_keeps_vats_at_one_drop(self):
        self.play_with('maccready')
        self.machine.modes.vats.start()
        self.advance_time_and_run(1)
        self.assertEqual(1, self.player().vats_played)
        self.assertEqual(1, self.player().vats_drops_needed)

    def test_percepti_bobble_still_helps(self):
        self.play_with('hancock')
        self.post_event('perk_percepti_bobble')
        self.advance_time_and_run(.1)
        self.assertEqual(5, self.player().rad_spins_needed)

    def test_nick_gives_quests_ten_seconds_more(self):
        self.play_with('nick')
        self.post_event('quest_start_hack')
        self.advance_time_and_run(.2)
        self.assertEqual(50, self.player().quest_time)

    def test_the_settlement_still_has_no_clock_with_nick(self):
        self.play_with('nick')
        self.post_event('quest_start_settlement')
        self.advance_time_and_run(.2)
        self.assertModeRunning('quest_settlement')
        self.assertEqual(0, self.machine.modes.quest_settlement.time_left)

    def test_curie_fills_the_med_meter_twice_as_fast(self):
        self.play_with('curie')
        event = 'logicblock_med_spin_sequence_complete'
        for level in ('med2', 'med4', 'med5'):
            self.post_event(event)
            self.advance_time_and_run(.1)
            self.assertEqual(level,
                             self.player().state_machine_med_meter_status)

    def test_deacon_doubles_the_skill_shot(self):
        self.play_with('deacon')
        self.player().skill_shot_value = 100000
        self.assertEqual(200000, self.score_from('skill_shot_made') - 50000,
                         'and 50,000 for the S.P.E.C.I.A.L. letter')

    def test_danse_brings_a_core_every_ball(self):
        self.play_with('danse')
        self.advance_time_and_run(3)
        core = 'state_machine_fusion_core'
        self.assertEqual('core1', self.player()[core])
        self.next_ball()
        self.assertEqual('core2', self.player()[core])
        self.plunge()
        self.next_ball()
        self.assertEqual('core2', self.player()[core],
                         "doesn't start the armor in the shooter lane")

    def test_preston_pays_for_every_quest(self):
        self.play_with('preston')
        self.assertEqual(50000, self.score_from('quest_failed', quest='hack',
                                                award=0))

    def test_strong_doubles_hunt_hits(self):
        hits = {}
        self.play_with('strong')
        player = self.player()
        player.hunt_hit_value = 20000
        self.machine.modes.creature_hunt.start()
        self.advance_time_and_run(.2)
        hits['strong'] = self.score_from('hunt_shots_hit')
        # 20,000 twice, each half as much again for an EVIL companion
        self.assertEqual(60000, hits['strong'])

    def test_cait_robs_better(self):
        self.play_with('cait')
        self.player().caps_collected = 200
        self.advance_time_and_run(8)
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')
        self.flip('s_left_flipper')
        self.assertEqual('3 IN 4 CHANCE', self.player().vending_item_price)
        with patch('random.random', return_value=.7):
            self.flip('s_start')
        self.assertEqual('STOLEN', self.player().vending_item_price)


class TestWholeGames(CompanionHelpers):

    """A game with each companion, to the end (a fresh machine for each)."""

    def play_a_game(self, key):
        self.play_with(key)
        self.advance_time_and_run(15)
        # (Codsworth's stim pack would save the drain)
        self.machine.ball_saves['stim_pack'].disable()
        self.next_ball()
        self.assertEqual(key, self.player().companion)
        self.machine.game.end_game()
        self.advance_time_and_run(60)
        self.assertIsNone(self.machine.game)


for _key in KEYS:
    setattr(TestWholeGames, 'test_' + _key,
            lambda self, key=_key: self.play_a_game(key))
