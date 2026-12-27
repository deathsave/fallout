"""Tests the skill shot at the start of every ball."""

from tests.test_vault_multiball import BallHelpers


class TestSkillShot(BallHelpers):

    # crosshair -> the switch (or device) for its shot, and what it pays
    SHOTS = {
        'cross2': ('s_left_ramp', 100000),
        'cross3': ('bd_lock', 200000),
        'cross4': ('s_center_ramp', 100000),
        'cross5': ('s_scoop', 150000),
        'cross6': ('s_right_ramp', 100000),
        'cross7': ('s_rspinner', 50000),
    }

    def player(self):
        return self.machine.game.player

    def start_game(self):
        """Start a game with the ball waiting in the shooter lane, karma
        chosen (the ball's first flipper press, modes/karma)."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('skill_shot')
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.4)       # past the wait for both flippers
        self.assertEqual(0, self.player().karma_choosing)

    def plunge(self):
        self.release_switch_and_run('s_shooter_lane', 1)

    def spin_left(self):
        self.hit_and_release_switch('s_lspinner')
        self.advance_time_and_run(.1)

    def purple(self):
        """Crosshairs the skill shot lights: purple at any point of its
        pulse (red and blue on, green low), while the mode (and so its
        pulse) runs; the award's light show sweeps purple across the
        crosshairs after the skill shot ends."""
        if not self.machine.modes['skill_shot'].active:
            return []
        lit = []
        for c in ['cross1'] + list(self.SHOTS):
            r, g, b = self.machine.lights[c].get_color().rgb
            if r and b and g < r < b:
                lit.append(c)
        return lit

    def shoot(self, crosshair):
        how = self.SHOTS[crosshair][0]
        if how.startswith('bd_'):
            self.machine.default_platform.add_ball_to_device(
                self.machine.ball_devices[how])
            self.advance_time_and_run(3)
        else:
            self.hit_and_release_switch(how)
            self.advance_time_and_run(.5)

    def test_the_six_are_lit_before_the_plunge(self):
        self.start_game()
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))
        self.assertEqual('', self.player().skill_target_name)
        self.assertEqual(0, self.player().skill_window)

    def test_the_six_pulse(self):
        self.start_game()
        seen = set()
        for _ in range(20):
            self.advance_time_and_run(.05)
            seen.add(self.machine.lights['cross2'].get_color().rgb)
            self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))
        self.assertIn((153, 51, 255), seen)
        self.assertGreater(len(seen), 4, "it fades up and down")

    def test_flippers_do_not_move_it(self):
        self.start_game()
        for switch in ('s_left_flipper', 's_right_flipper'):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.5)
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))

    def test_left_spinner_first_lights_the_other_six(self):
        self.start_game()
        self.plunge()
        self.mock_event('skill_window_opened')
        self.spin_left()
        self.assertEventCalled('skill_window_opened')
        self.assertModeRunning('skill_shot')
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))
        self.assertEqual('HIT A LIT SHOT', self.player().skill_target_name)
        self.assertEqual(1, self.player().skill_window)

    def test_more_spins_do_not_matter(self):
        self.start_game()
        self.plunge()
        for _ in range(10):
            self.spin_left()
        self.assertModeRunning('skill_shot')
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))

    def check_lit_shot_pays(self, crosshair):
        value = self.SHOTS[crosshair][1]
        self.start_game()
        self.plunge()
        self.spin_left()
        before = self.player().score
        caps = self.player().caps_collected
        self.mock_event('skill_shot_made')
        self.shoot(crosshair)
        self.assertEventCalled('skill_shot_made')
        self.assertEqual(value, self.player().skill_shot_value)
        self.assertGreaterEqual(self.player().score - before, value)
        self.assertGreaterEqual(self.player().caps_collected - caps, 5)
        self.assertEqual(1, self.player().skill_shots_made)
        self.assertModeNotRunning('skill_shot')
        self.assertEqual([], self.purple())

    def test_seven_seconds_and_the_grace_after_the_spinner_end_it(self):
        self.start_game()
        self.plunge()
        self.spin_left()
        self.assertEqual(7, self.player().skill_window_left)
        self.advance_time_and_run(6)
        self.assertModeRunning('skill_shot')
        self.assertEqual(1, self.player().skill_window_left)
        self.advance_time_and_run(1.5)      # countdown at 0: the grace
        self.assertModeRunning('skill_shot')
        self.assertEqual(0, self.player().skill_window_left)
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))
        self.advance_time_and_run(2)        # 9.5s: grace over too
        self.assertModeNotRunning('skill_shot')
        self.assertEqual(0, self.player().skill_shots_made)
        self.assertEqual([], self.purple())

    def test_a_shot_in_the_grace_still_counts(self):
        self.start_game()
        self.plunge()
        self.spin_left()
        self.advance_time_and_run(8)        # countdown done, 1s of grace
        self.mock_event('skill_shot_made')
        self.shoot('cross6')
        self.assertEventCalled('skill_shot_made')
        self.assertEqual(1, self.player().skill_shots_made)

    def check_shot_before_the_spinner_ends_it(self, crosshair):
        self.start_game()
        self.plunge()
        self.mock_event('skill_shot_made')
        self.shoot(crosshair)
        self.assertModeNotRunning('skill_shot')
        self.assertEventNotCalled('skill_shot_made')
        self.assertEqual(0, self.player().skill_shots_made)

    def test_ten_seconds_without_the_spinner_ends_it(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(8)        # 9s since the plunge
        self.assertModeRunning('skill_shot')
        self.advance_time_and_run(2)
        self.assertModeNotRunning('skill_shot')
        self.assertEqual([], self.purple())

    def test_the_spinner_window_outlasts_the_plunge_timer(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(7)        # 8s since the plunge
        self.spin_left()
        self.advance_time_and_run(3)        # past the plunge's 10s
        self.assertModeRunning('skill_shot')
        self.mock_event('skill_shot_made')
        self.shoot('cross4')
        self.assertEventCalled('skill_shot_made')

    def test_every_ball_gets_one(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(11)
        self.assertModeNotRunning('skill_shot')
        self.advance_time_and_run(10)       # ball save over
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.player().ball)
        self.assertModeRunning('skill_shot')
        self.assertEqual(sorted(self.SHOTS), sorted(self.purple()))
        self.assertEqual(0, self.player().skill_window)

    # --- the slings can't spoil it ---

    def test_slings_do_not_count(self):
        self.start_game()
        self.plunge()
        before = self.player().score
        for sling in ('s_left_sling', 's_right_sling'):
            self.hit_and_release_switch(sling)
            self.advance_time_and_run(.1)
        self.assertEqual(before, self.player().score)
        self.assertModeRunning('skill_shot')
        self.spin_left()
        self.mock_event('skill_shot_made')
        self.shoot('cross6')
        self.assertEventCalled('skill_shot_made')

    def test_slings_count_after_the_skill_shot(self):
        self.start_game()
        self.plunge()
        self.advance_time_and_run(11)
        self.assertModeNotRunning('skill_shot')
        for sling in ('s_left_sling', 's_right_sling'):
            self.assertFalse(self.machine.switches[sling].is_muted, sling)
            before = self.player().score
            self.hit_and_release_switch(sling)
            self.advance_time_and_run(.1)
            self.assertGreater(self.player().score, before, sling)


# one test per shot: each lit shot pays its value, and each one hit before
# the left spinner ends the skill shot
for _cross in TestSkillShot.SHOTS:
    setattr(TestSkillShot, 'test_%s_pays_its_value' % _cross,
            lambda self, c=_cross: self.check_lit_shot_pays(c))
    setattr(TestSkillShot, 'test_%s_before_the_spinner_ends_it' % _cross,
            lambda self, c=_cross: self.check_shot_before_the_spinner_ends_it(c))
