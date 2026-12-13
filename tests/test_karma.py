"""Tests karma (modes/karma): GOOD or EVIL, chosen before every ball."""

from tests.test_vault_multiball import BallHelpers

CROSSHAIRS = ['cross%d' % n for n in range(1, 8)]
PURPLE = '(153, 51, 255)'      # the skill shot crosshair


class TestKarma(BallHelpers):

    def player(self):
        return self.machine.game.player

    def start_game(self):
        """Start a game with the ball waiting in the shooter lane."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('karma')

    def flip(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def plunge(self):
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(1)

    def choose_and_plunge(self, flipper):
        self.start_game()
        self.flip(flipper)
        self.plunge()

    def next_ball(self):
        """Drain, and wait with the next ball in the shooter lane."""
        self.advance_time_and_run(16)   # past the ball-start save
        self.drain_ball()
        self.advance_time_and_run(15)   # bonus, then the next ball
        self.assertModeRunning('karma')

    def crosshair(self):
        lit = [c for c in CROSSHAIRS
               if str(self.machine.lights[c].get_color()) == PURPLE]
        self.assertEqual(1, len(lit))
        return lit[0]

    def scored(self, points, source):
        """What adding points from source comes to, with karma's boost."""
        before = self.player().score
        self.player().add_with_kwargs('score', points, source=source)
        self.advance_time_and_run(.1)
        return self.player().score - before

    # --- the menu ---

    def test_menu_opens_before_the_first_ball(self):
        self.start_game()
        self.assertEqual(1, self.player().karma_choosing)
        self.assertEqual('', self.player().karma_pick)
        self.assertEqual('NEUTRAL', self.player().karma)

    def test_left_flipper_chooses_good(self):
        self.start_game()
        self.mock_event('karma_chosen')
        self.flip('s_left_flipper')
        self.assertEqual('GOOD', self.player().karma)
        self.assertEqual(0, self.player().karma_choosing)
        self.assertEventCalledWith('karma_chosen', karma='GOOD')

    def test_right_flipper_chooses_evil(self):
        self.start_game()
        self.flip('s_right_flipper')
        self.assertEqual('EVIL', self.player().karma)
        self.assertEqual(0, self.player().karma_choosing)

    def test_one_press_decides_it(self):
        self.start_game()
        self.flip('s_right_flipper')
        self.flip('s_left_flipper')         # aims the skill shot now
        self.assertEqual('EVIL', self.player().karma)

    def test_plunging_without_a_press_is_neutral_on_ball_one(self):
        self.start_game()
        self.mock_event('karma_chosen')
        self.plunge()
        self.assertEqual('NEUTRAL', self.player().karma)
        self.assertEqual(0, self.player().karma_choosing)
        self.assertEventCalledWith('karma_chosen', karma='NEUTRAL')

    def test_flippers_do_nothing_to_karma_after_the_plunge(self):
        self.start_game()
        self.plunge()
        self.flip('s_left_flipper')
        self.assertEqual('NEUTRAL', self.player().karma)

    def test_the_choosing_press_does_not_move_the_skill_shot(self):
        self.start_game()
        start = self.crosshair()
        self.flip('s_right_flipper')        # chooses EVIL only
        self.assertEqual(start, self.crosshair())
        self.flip('s_right_flipper')        # now it aims
        self.assertNotEqual(start, self.crosshair())

    def test_start_still_adds_a_player(self):
        self.start_game()
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(1)
        self.assertEqual(2, self.machine.game.num_players)
        self.assertEqual(1, self.player().karma_choosing)

    def test_menu_opens_again_every_ball_on_last_balls_side(self):
        self.choose_and_plunge('s_right_flipper')
        self.next_ball()
        self.assertEqual(1, self.player().karma_choosing)
        self.assertEqual('EVIL', self.player().karma_pick)
        self.assertEqual('NEUTRAL', self.player().karma,
                         "nothing pays until it's chosen again")
        self.plunge()                       # keeps last ball's side
        self.assertEqual('EVIL', self.player().karma)

    def test_a_player_can_switch_sides_between_balls(self):
        self.choose_and_plunge('s_left_flipper')
        self.next_ball()
        self.flip('s_right_flipper')
        self.assertEqual('EVIL', self.player().karma)

    # --- what each side pays ---

    def test_good_boosts_quests_and_the_evacuation(self):
        self.choose_and_plunge('s_left_flipper')
        for source in ('quest_hack', 'quest_lockpick', 'quest_sneak',
                       'quest_fat_man', 'quest_caravan', 'quest_water_chip',
                       'quest_ghouls', 'quest_settlement', 'vault_evacuation'):
            with self.subTest(source=source):
                self.assertEqual(15000, self.scored(10000, source))
        for source in ('vats', 'creature_hunt', 'deathclaw', 'base'):
            with self.subTest(source=source):
                self.assertEqual(10000, self.scored(10000, source))

    def test_evil_boosts_the_killing(self):
        self.choose_and_plunge('s_right_flipper')
        for source in ('vats', 'creature_hunt', 'deathclaw'):
            with self.subTest(source=source):
                self.assertEqual(15000, self.scored(10000, source))
        for source in ('quest_hack', 'vault_evacuation', 'base'):
            with self.subTest(source=source):
                self.assertEqual(10000, self.scored(10000, source))

    def test_neutral_boosts_nothing(self):
        self.start_game()
        self.plunge()
        for source in ('quest_hack', 'vault_evacuation', 'vats',
                       'creature_hunt', 'deathclaw'):
            with self.subTest(source=source):
                self.assertEqual(10000, self.scored(10000, source))

    def test_no_boost_while_the_menu_is_open(self):
        self.start_game()
        self.player().karma_last = 'GOOD'   # as if chosen last ball
        self.assertEqual(10000, self.scored(10000, 'quest_hack'))

    def deed(self, event, **kwargs):
        """Caps and deeds that event gives now."""
        caps, deeds = self.player().caps_collected, self.player().karma_deeds
        self.post_event_with_params(event, **kwargs)
        self.advance_time_and_run(.1)
        return (self.player().caps_collected - caps,
                self.player().karma_deeds - deeds)

    def test_a_good_quest_pays_ten_caps_and_a_deed(self):
        self.start_game()
        self.plunge()                       # ball 1 NEUTRAL: the baseline
        neutral_caps, neutral_deeds = self.deed('quest_completed',
                                                quest='hack')
        self.assertEqual(0, neutral_deeds)
        self.next_ball()
        self.flip('s_left_flipper')
        self.plunge()
        caps, deeds = self.deed('quest_completed', quest='hack')
        self.assertEqual(1, deeds)
        self.assertEqual(10, caps - neutral_caps)

    def check_evil_deed(self, event):
        self.choose_and_plunge('s_right_flipper')
        self.assertEqual((10, 1), self.deed(event))

    def test_completing_vats_is_an_evil_deed(self):
        self.check_evil_deed('vats_shots_hit_complete')

    def test_a_creature_kill_is_an_evil_deed(self):
        self.check_evil_deed('hunt_creature_killed')

    def test_an_alpha_kill_is_an_evil_deed(self):
        self.check_evil_deed('alpha_killed')

    def test_a_deed_on_the_other_side_counts_for_nothing(self):
        self.choose_and_plunge('s_left_flipper')
        self.assertEqual((0, 0), self.deed('hunt_creature_killed'))

    def test_the_bonus_pays_for_deeds(self):
        entries = self.machine.modes['bonus'].config['mode_settings'][
            'bonus_entries']
        karma = [e for e in entries if e['entry'] == 'karma']
        self.assertEqual(1, len(karma))
        self.assertEqual('karma_deeds', karma[0]['player_score_entry'])
        self.assertEqual(25000, karma[0]['score'].evaluate({}))
