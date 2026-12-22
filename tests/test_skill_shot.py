"""Tests the skill shot at the start of every ball."""

from tests.test_vault_multiball import BallHelpers


class TestSkillShot(BallHelpers):

    # crosshair -> the switch (or device) for its shot
    SHOTS = {
        'cross1': 's_lspinner',
        'cross2': 's_left_ramp',
        'cross3': 'bd_lock',
        'cross4': 's_center_ramp',
        'cross5': 's_scoop',
        'cross6': 's_right_ramp',
        'cross7': 's_rspinner',
    }
    PURPLE = '(153, 51, 255)'

    def start_game(self):
        """Start a game with the ball waiting in the shooter lane, karma
        chosen (the ball's first flipper press, modes/karma) so the
        flippers aim the skill shot."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('skill_shot')
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.4)       # past the wait for both flippers
        self.assertEqual(0, self.machine.game.player.karma_choosing)

    def plunge(self):
        self.release_switch_and_run('s_shooter_lane', 1)

    def lit(self):
        return [c for c in self.SHOTS
                if str(self.machine.lights[c].get_color()) == self.PURPLE]

    def lit_one(self):
        lit = self.lit()
        self.assertEqual(1, len(lit), "exactly one crosshair is purple")
        return lit[0]

    def shoot(self, crosshair):
        how = self.SHOTS[crosshair]
        if how.startswith('bd_'):
            self.machine.default_platform.add_ball_to_device(
                self.machine.ball_devices[how])
            self.advance_time_and_run(3)
        else:
            self.hit_and_release_switch(how)
            self.advance_time_and_run(.5)

    def step(self, crosshair, by):
        n = int(crosshair[-1]) - 1
        return 'cross%d' % ((n + by) % 7 + 1)

    def test_holds_still_until_a_flipper_moves_it(self):
        self.start_game()
        start = self.lit_one()
        self.advance_time_and_run(5)
        self.assertEqual(start, self.lit_one(), "no auto-cycling")
        self.assertTrue(self.machine.game.player.skill_target_name)

    def test_flippers_select_the_shot(self):
        self.start_game()
        start = self.lit_one()
        self.hit_and_release_switch('s_right_flipper')
        self.advance_time_and_run(.1)
        self.assertEqual(self.step(start, 1), self.lit_one())
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)
        self.assertEqual(self.step(start, -1), self.lit_one())

    def test_selection_wraps_around_the_ends(self):
        self.start_game()
        seen = set()
        for _ in range(7):
            seen.add(self.lit_one())
            self.hit_and_release_switch('s_right_flipper')
            self.advance_time_and_run(.1)
        self.assertEqual(set(self.SHOTS), seen, "every shot can be picked")

    def test_flippers_do_nothing_after_the_plunge(self):
        self.start_game()
        self.plunge()
        frozen = self.lit_one()
        self.hit_and_release_switch('s_right_flipper')
        self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)
        self.assertEqual(frozen, self.lit_one())

    def test_display_shows_the_flipper_hint_until_the_plunge(self):
        self.start_game()
        self.assertEqual(1, self.machine.game.player.skill_selecting)
        self.plunge()
        self.assertEqual(0, self.machine.game.player.skill_selecting)

    # each shot's value, by difficulty from the plunger
    VALUES = {
        'cross1': 50000,    # left spinner
        'cross2': 100000,   # left ramp
        'cross3': 200000,   # vault
        'cross4': 100000,   # center ramp
        'cross5': 150000,   # scoop
        'cross6': 100000,   # right ramp
        'cross7': 50000,    # right spinner
    }

    def test_every_shot_is_worth_its_value(self):
        self.start_game()
        for _ in range(7):
            self.assertEqual(self.VALUES[self.lit_one()],
                             self.machine.game.player.skill_shot_value)
            self.hit_and_release_switch('s_right_flipper')
            self.advance_time_and_run(.1)

    def test_making_it_scores_that_shots_value(self):
        self.start_game()
        self.plunge()
        target = self.lit_one()
        self.mock_event('skill_shot_made')
        before = self.machine.game.player.score
        self.post_event('skill_shot_made')
        self.advance_time_and_run(.1)
        # plus 50,000 for the A of S.P.E.C.I.A.L. (the first skill shot)
        self.assertEqual(self.VALUES[target] + 50000,
                         self.machine.game.player.score - before)

    def test_plunge_freezes_it(self):
        self.start_game()
        self.plunge()
        frozen = self.lit_one()
        self.advance_time_and_run(5)
        self.assertEqual(frozen, self.lit_one())

    def test_hitting_the_lit_shot_first_scores(self):
        self.start_game()
        self.plunge()
        target = self.lit_one()
        before = self.machine.game.player.score
        caps = self.machine.game.player.caps_collected
        self.mock_event('skill_shot_made')
        self.shoot(target)
        self.assertEventCalled('skill_shot_made')
        self.assertGreaterEqual(self.machine.game.player.score - before,
                                self.machine.game.player.skill_shot_value)
        self.assertGreaterEqual(self.machine.game.player.caps_collected - caps, 5)
        self.assertEqual(1, self.machine.game.player.skill_shots_made)
        self.assertModeNotRunning('skill_shot')
        self.assertEqual([], self.lit())

    def test_another_shot_first_ends_it(self):
        self.start_game()
        self.plunge()
        target = self.lit_one()
        other = 'cross2' if target != 'cross2' else 'cross6'
        self.mock_event('skill_shot_made')
        self.shoot(other)
        self.assertModeNotRunning('skill_shot')
        self.assertEventNotCalled('skill_shot_made')
        self.assertEqual(0, self.machine.game.player.skill_shots_made)

    def test_ten_seconds_after_the_plunge_ends_it(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(8)        # 9s since the plunge
        self.assertModeRunning('skill_shot')
        self.advance_time_and_run(2)
        self.assertModeNotRunning('skill_shot')
        self.assertEqual([], self.lit())

    def test_every_ball_gets_one(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(11)
        self.assertModeNotRunning('skill_shot')
        self.advance_time_and_run(10)       # ball save over
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertModeRunning('skill_shot')
        self.lit_one()

    # --- the left spinner is off while the left flipper is held ---

    def spin_left(self):
        self.hit_and_release_switch('s_lspinner')
        self.advance_time_and_run(.1)

    def aim_at(self, crosshair):
        while self.lit_one() != crosshair:
            self.hit_and_release_switch('s_right_flipper')
            self.advance_time_and_run(.1)

    def aim_away_from_the_left_spinner(self):
        # at the right spinner: the left one counts unless the flipper's held
        self.aim_at('cross7')

    def test_held_left_flipper_switches_the_left_spinner_off(self):
        self.start_game()
        self.aim_away_from_the_left_spinner()
        self.plunge()
        self.mock_event('s_lspinner_active')
        before = self.machine.game.player.score
        self.hit_switch_and_run('s_left_flipper', .1)
        for _ in range(5):
            self.spin_left()
        self.assertEqual(before, self.machine.game.player.score)
        self.assertEventNotCalled('s_lspinner_active')
        self.assertModeRunning('skill_shot')    # a dropped spin isn't a shot
        self.assertEqual(0, self.machine.switches['s_lspinner'].state)
        self.release_switch_and_run('s_left_flipper', .1)

    def test_let_go_and_the_left_spinner_counts_again(self):
        self.start_game()
        self.aim_away_from_the_left_spinner()
        self.plunge()
        self.hit_switch_and_run('s_left_flipper', .1)
        self.release_switch_and_run('s_left_flipper', .1)
        before = self.machine.game.player.score
        self.spin_left()
        self.assertGreater(self.machine.game.player.score, before)
        self.assertModeNotRunning('skill_shot')     # it was the first shot

    def test_after_the_skill_shot_the_left_flipper_does_not_matter(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(11)
        self.assertModeNotRunning('skill_shot')
        self.hit_switch_and_run('s_left_flipper', .1)
        before = self.machine.game.player.score
        self.spin_left()
        self.assertGreater(self.machine.game.player.score, before)
        self.release_switch_and_run('s_left_flipper', .1)

    def test_the_right_spinner_is_never_switched_off(self):
        self.start_game()
        self.aim_at('cross1')
        self.plunge()
        self.hit_switch_and_run('s_left_flipper', .1)
        before = self.machine.game.player.score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        self.assertGreater(self.machine.game.player.score, before)
        self.release_switch_and_run('s_left_flipper', .1)

    def test_a_spin_already_under_way_still_finishes(self):
        """The spinner's state is still tracked while it's off, so it can't
        be left reading active when the flipper is pressed mid-spin."""
        self.start_game()
        self.plunge()
        self.hit_switch_and_run('s_lspinner', .05)
        self.hit_switch_and_run('s_left_flipper', .05)
        self.release_switch_and_run('s_lspinner', .05)
        self.assertEqual(0, self.machine.switches['s_lspinner'].state)
        self.release_switch_and_run('s_left_flipper', .1)

    def test_holding_when_the_skill_shot_ends_turns_the_spinner_back_on(self):
        self.start_game()
        self.plunge()
        self.hit_switch_and_run('s_left_flipper', .1)
        self.assertTrue(self.machine.switches['s_lspinner'].is_muted)
        self.advance_time_and_run(11)           # skill shot times out
        self.assertModeNotRunning('skill_shot')
        self.assertFalse(self.machine.switches['s_lspinner'].is_muted)
        self.release_switch_and_run('s_left_flipper', .1)

    # --- spinners and slings can't be the first shot ---

    def test_spinners_do_not_count_when_another_shot_is_lit(self):
        self.start_game()
        self.aim_at('cross4')
        self.plunge()
        before = self.machine.game.player.score
        for spinner in ('s_lspinner', 's_rspinner'):
            for _ in range(5):
                self.hit_and_release_switch(spinner)
                self.advance_time_and_run(.1)
        self.assertEqual(before, self.machine.game.player.score)
        self.assertModeRunning('skill_shot')
        self.mock_event('skill_shot_made')
        self.shoot('cross4')
        self.assertEventCalled('skill_shot_made')

    def test_the_unlit_spinner_counts_when_a_spinner_is_lit(self):
        self.start_game()
        self.aim_at('cross1')
        self.plunge()
        before = self.machine.game.player.score
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(.1)
        self.assertGreater(self.machine.game.player.score, before)
        self.assertModeNotRunning('skill_shot')

    def test_slings_do_not_count(self):
        self.start_game()
        self.plunge()
        before = self.machine.game.player.score
        for sling in ('s_left_sling', 's_right_sling'):
            self.hit_and_release_switch(sling)
            self.advance_time_and_run(.1)
        self.assertEqual(before, self.machine.game.player.score)
        self.assertModeRunning('skill_shot')

    def test_spinners_and_slings_count_after_the_skill_shot(self):
        self.start_game()
        self.aim_at('cross4')
        self.plunge()
        self.advance_time_and_run(11)
        self.assertModeNotRunning('skill_shot')
        for switch in ('s_lspinner', 's_rspinner', 's_left_sling',
                       's_right_sling'):
            self.assertFalse(self.machine.switches[switch].is_muted, switch)
            before = self.machine.game.player.score
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.1)
            self.assertGreater(self.machine.game.player.score, before, switch)
