"""Tests General/Base Functionality"""

from tests.machine_test_case import FalloutMachineTestCase


class TestGeneral(FalloutMachineTestCase):

    """Tests start-up sequence"""

    def test_start(self):
        self.assertModeRunning('attract')
        self.assertEqual(3,
            self.machine.ball_devices.bd_trough.balls)

    def test_game_start(self):
        """Start a game and make sure base mode and the ball run."""
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertIsNotNone(self.machine.game)
        self.assertModeRunning('base')
        self.assertEqual(1, self.machine.game.player.ball)
        # end the skill shot, or the spinner may be its target (50,000)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_rspinner')
        self.advance_time_and_run(1)
        self.assertEqual(100, self.machine.game.player.score)

    def test_player_rows_condition(self):
        """The score rows' condition reads the game's player count."""
        cond = self.machine.placeholder_manager.build_bool_template(
            "game.num_players>=2")
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertFalse(cond.evaluate({}))
        self.hit_and_release_switch('s_start')     # player 2 joins
        self.advance_time_and_run(1)
        self.assertEqual(2, self.machine.game.num_players)
        self.assertTrue(cond.evaluate({}))
        # what display 1 posts back each ball; must not trip anything
        self.post_event('slide_base_slide_created')
        self.advance_time_and_run(.1)
        self.assertModeRunning('base')
