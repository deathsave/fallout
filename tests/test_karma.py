"""Tests karma (modes/karma): GOOD, EVIL or NEUTRAL, chosen once, on ball 1."""

from tests.test_vault_multiball import BallHelpers


class TestKarma(BallHelpers):

    def player(self):
        return self.machine.game.player

    def start_game(self):
        """Start a game with the ball waiting in the shooter lane."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('karma')

    def flip(self, switch):
        """Press and release a flipper, then wait out the window in which
        the other flipper would make it NEUTRAL."""
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.4)

    def both_flippers(self):
        self.hit_switch_and_run('s_left_flipper', .05)
        self.hit_switch_and_run('s_right_flipper', .05)
        self.release_switch_and_run('s_left_flipper', 0)
        self.release_switch_and_run('s_right_flipper', .4)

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
        self.assertEqual(2, self.player().ball)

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

    def test_both_flippers_choose_neutral(self):
        self.start_game()
        self.mock_event('karma_chosen')
        self.both_flippers()
        self.assertEqual('NEUTRAL', self.player().karma)
        self.assertEqual(0, self.player().karma_choosing)
        self.assertEqual(1, self.player().karma_decided)
        self.assertEventCalledWith('karma_chosen', karma='NEUTRAL')

    def test_a_press_waits_for_the_other_flipper(self):
        self.start_game()
        self.hit_and_release_switch('s_right_flipper')
        self.advance_time_and_run(.1)
        self.assertEqual(1, self.player().karma_choosing)
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)
        self.assertEqual('NEUTRAL', self.player().karma)

    def test_the_other_flipper_too_late_does_not_change_it(self):
        self.start_game()
        self.flip('s_left_flipper')
        self.flip('s_right_flipper')
        self.assertEqual('GOOD', self.player().karma)

    def test_plunging_right_after_a_press_keeps_it(self):
        self.start_game()
        self.hit_and_release_switch('s_right_flipper')
        self.advance_time_and_run(.05)
        self.plunge()
        self.assertEqual('EVIL', self.player().karma)

    def test_one_press_decides_it(self):
        self.start_game()
        self.flip('s_right_flipper')
        self.flip('s_left_flipper')         # too late to change it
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

    def test_start_still_adds_a_player(self):
        self.start_game()
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(1)
        self.assertEqual(2, self.machine.game.num_players)
        self.assertEqual(1, self.player().karma_choosing)

    def test_no_menu_after_ball_one(self):
        self.choose_and_plunge('s_right_flipper')
        self.next_ball()
        self.assertEqual(0, self.player().karma_choosing)
        self.assertEqual('EVIL', self.player().karma,
                         "ball 1's choice pays from the start of ball 2")

    def test_karma_lasts_the_whole_game(self):
        self.choose_and_plunge('s_left_flipper')
        self.next_ball()
        self.mock_event('karma_chosen')
        self.flip('s_right_flipper')        # no menu to choose from
        self.assertEventNotCalled('karma_chosen')
        self.plunge()
        self.assertEqual('GOOD', self.player().karma)
        self.assertEqual(15000, self.scored(10000, 'quest_hack'))

    def test_neutral_on_ball_one_stays_neutral(self):
        self.start_game()
        self.plunge()
        self.next_ball()
        self.assertEqual(0, self.player().karma_choosing)
        self.flip('s_left_flipper')
        self.assertEqual('NEUTRAL', self.player().karma)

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
        self.plunge()                       # NEUTRAL: the baseline
        neutral_caps, neutral_deeds = self.deed('quest_completed',
                                                quest='hack')
        self.assertEqual(0, neutral_deeds)
        self.player().karma = 'GOOD'        # as if chosen on ball 1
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

    # --- NEUTRAL loses 10% as the game ends ---

    def end_game(self):
        """Play the rest of the game out (3 balls), through the match.
        Returns each player's score just before the penalty, and the
        events in the order they came."""
        before = {}
        order = []

        def will_end(**kwargs):
            del kwargs
            for p in self.machine.game.player_list:
                before[p.number] = p.score
        self.machine.events.add_handler('game_will_end', will_end,
                                        priority=10000)
        def record(name, **kwargs):
            order.append((name, kwargs))
        for event in ('neutral_penalty', 'match_start'):
            self.machine.events.add_handler(event, record, name=event)
        while self.machine.game and not before:
            self.advance_time_and_run(16)
            self.drain_ball()
            self.advance_time_and_run(15)
            if self.machine.game and self.machine.game.balls_in_play \
                    and self.machine.switches['s_shooter_lane'].state:
                self.plunge()
        self.advance_time_and_run(10)       # the penalty and the match
        return before, order

    def test_neutral_loses_ten_percent_at_the_end(self):
        self.start_game()
        self.both_flippers()
        self.plunge()
        player = self.player()
        player.score = 1234550
        self.mock_event('neutral_penalty')
        self.advance_time_and_run(1)
        self.assertEventNotCalled('neutral_penalty')     # not in the game
        before, order = self.end_game()
        penalty = before[1] // 500 * 50
        self.assertEqual(before[1] - penalty, player.score)
        self.assertEqual(0, player.score % 50)
        self.assertEqual(penalty, player.neutral_penalty)
        self.assertEqual(['neutral_penalty', 'match_start'],
                         [e for e, _ in order])
        args = order[0][1]
        self.assertTrue(args['first'])
        self.assertEqual('', args['player'], "one player: no PLAYER n")
        self.assertEqual('-{:,}'.format(penalty), args['penalty'])
        self.assertEqual('{:,}'.format(player.score), args['score'])

    def test_no_press_is_neutral_and_loses_it_too(self):
        self.start_game()
        self.plunge()
        player = self.player()
        player.score = 500000
        before, _ = self.end_game()
        self.assertEqual(before[1] - before[1] // 500 * 50, player.score)

    def check_no_penalty(self, flipper):
        self.choose_and_plunge(flipper)
        player = self.player()
        player.score = 1234550
        before, order = self.end_game()
        self.assertEqual(before[1], player.score)
        self.assertEqual(0, player.neutral_penalty)
        self.assertEqual(['match_start'], [e for e, _ in order])

    def test_good_loses_nothing(self):
        self.check_no_penalty('s_left_flipper')

    def test_evil_loses_nothing(self):
        self.check_no_penalty('s_right_flipper')

    def test_two_players_only_the_neutral_one_loses_it(self):
        self.start_game()
        self.hit_and_release_switch('s_start')      # player 2
        self.advance_time_and_run(1)
        self.flip('s_right_flipper')                # player 1 EVIL
        self.plunge()
        p1 = self.player()
        p1.score = 1000000
        self.advance_time_and_run(16)
        self.drain_ball()
        self.advance_time_and_run(15)
        self.assertEqual(2, self.player().number)
        self.plunge()                               # player 2 NEUTRAL
        p2 = self.player()
        p2.score = 2000000
        before, order = self.end_game()
        self.assertEqual(before[1], p1.score)
        self.assertEqual(before[2] - before[2] // 500 * 50, p2.score)
        self.assertEqual(['neutral_penalty', 'match_start'],
                         [e for e, _ in order])
        self.assertEqual('PLAYER 2', order[0][1]['player'])
