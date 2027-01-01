"""Tests the record holders (modes/high_score): the four records beside the
score table, and that adding them can't lose a saved table."""

from tests.test_vault_multiball import BallHelpers

RECORDS = {'caps_earned': ['THREEDOG', 100],
           'creatures_killed': ['DOGMEAT', 2],
           'quests_completed': ['VAULTBOY', 2],
           'roach_motel_best': ['BIGMAMA', 50000]}


class TestRecordHolders(BallHelpers):

    def mode(self):
        return self.machine.modes['high_score']

    def end_game(self, **player_vars):
        """Play a game and end it with these player variables. (Not 3
        creatures or 4 quests: reaching those earns an extra ball.)"""
        self.start_game_and_plunge()
        for ball in range(3):
            if ball:
                self.release_switch_and_run('s_shooter_lane', 1)
                self.post_event('skill_shot_over')
            self.advance_time_and_run(16)
            if ball == 2:
                for name, value in player_vars.items():
                    self.machine.game.player[name] = value
            self.drain_ball()
            self.advance_time_and_run(15)

    def enter(self, initials):
        self.post_event_with_params('text_input_high_score_complete',
                                    text=initials)

    def test_defaults(self):
        for category, entry in RECORDS.items():
            self.assertEqual([entry], self.mode().high_scores[category])
            self.assertEqual(entry[0], self.machine.variables.get_machine_var(
                category + '1_name'))

    def test_a_table_saved_before_the_records_keeps_its_scores(self):
        scores = [['AAA', 9_000_000 - n] for n in range(9)]
        data = {'score': [list(s) for s in scores]}
        self.assertTrue(self.mode()._validate_data(data))
        self.assertEqual(scores, data['score'])
        for category, entry in RECORDS.items():
            self.assertEqual([entry], data[category])

    def test_an_empty_record_does_not_reset_the_table(self):
        data = {'score': [['AAA', 9] for _ in range(9)], 'caps_earned': []}
        self.assertTrue(self.mode()._validate_data(data))
        self.assertEqual('AAA', data['score'][0][0])

    def test_junk_still_fails(self):
        self.assertFalse(self.mode()._validate_data(['junk']))
        self.assertFalse(self.mode()._validate_data({'junk': [['AAA', 1]]}))

    def test_a_record_without_a_high_score(self):
        self.end_game(score=50, roach_motel_best=60000)
        self.assertModeRunning('high_score')
        self.enter('ZZZ')
        self.advance_time_and_run(10)
        self.assertModeNotRunning('high_score')
        scores = self.mode().high_scores
        self.assertEqual([['ZZZ', 60000]], scores['roach_motel_best'])
        self.assertNotIn('ZZZ', [entry[0] for entry in scores['score']])

    def test_a_tie_does_not_take_the_record(self):
        self.end_game(score=50, roach_motel_best=50000)
        self.assertModeNotRunning('high_score')
        self.assertEqual([['BIGMAMA', 50000]],
                         self.mode().high_scores['roach_motel_best'])

    def test_initials_are_asked_once_for_two_records(self):
        self.mock_event('high_score_enter_initials')
        self.end_game(score=50, creatures_killed=4, roach_motel_best=60000)
        self.enter('ZZZ')
        self.advance_time_and_run(20)
        self.assertEqual(1, self._events['high_score_enter_initials'])
        self.assertEqual([['ZZZ', 60000]],
                         self.mode().high_scores['roach_motel_best'])

    def test_a_player_who_left_is_asked_once(self):
        self.mock_event('high_score_enter_initials')
        self.end_game(score=5_000_000, creatures_killed=4,
                      quests_completed=3)
        self.advance_time_and_run(125)
        self.assertModeNotRunning('high_score')
        self.assertEqual(1, self._events['high_score_enter_initials'])
        self.assertEqual([['DOGMEAT', 2]],
                         self.mode().high_scores['creatures_killed'])

    def test_caps_earned_keeps_what_was_spent(self):
        self.start_game_and_plunge()
        player = self.machine.game.player
        before = player.caps_earned
        player.caps_collected += 150
        self.advance_time_and_run(.1)
        player.caps_collected -= 100
        self.advance_time_and_run(.1)
        self.assertEqual(before + 150, player.caps_earned)
