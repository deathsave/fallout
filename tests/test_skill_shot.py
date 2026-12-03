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
        """Start a game with the ball waiting in the shooter lane."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('skill_shot')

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

    def test_cycles_while_in_the_shooter_lane(self):
        self.start_game()
        seen = set()
        for _ in range(30):
            self.advance_time_and_run(.2)
            seen.add(self.lit_one())
        self.assertGreater(len(seen), 3, "the crosshair moves along")
        self.assertTrue(self.machine.game.player.skill_target_name)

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
        self.assertGreaterEqual(self.machine.game.player.score - before, 50000)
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
