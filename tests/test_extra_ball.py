"""Tests the extra balls (modes/base): quests, kills and the store."""

from tests.test_vault_multiball import BallHelpers


class TestExtraBall(BallHelpers):

    def player(self):
        return self.machine.game.player

    def start(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(12)

    def test_fourth_quest_awards_one(self):
        self.start()
        self.player().quests_completed = 3
        self.advance_time_and_run(.1)
        self.assertEqual(0, self.player().extra_balls)
        self.player().quests_completed = 4
        self.advance_time_and_run(.1)
        self.assertEqual(1, self.player().extra_balls)

    def test_third_kill_awards_one(self):
        self.start()
        self.player().creatures_killed = 3
        self.advance_time_and_run(.1)
        self.assertEqual(1, self.player().extra_balls)

    def test_shoot_again_flashes_orange_while_one_waits(self):
        self.start()
        self.assertLightColor('shoot_again', 'off')
        self.post_event('vending_purchased_extra_ball')
        self.advance_time_and_run(.1)
        colors = set()
        for _ in range(10):
            self.advance_time_and_run(.1)
            colors.add(self.machine.lights['shoot_again'].get_color().hex.upper())
        self.assertEqual({'FF6600', '000000'}, colors)

    def test_extra_ball_is_played_before_the_next_ball(self):
        self.start()
        self.mock_event('shoot_again_ball')
        self.post_event('vending_purchased_extra_ball')
        self.advance_time_and_run(.1)
        self.drain_ball()
        self.advance_time_and_run(10)
        self.assertEqual(1, self.player().ball)
        self.assertEqual(0, self.player().extra_balls)
        self.assertEventCalled('shoot_again_ball')
        self.assertLightColor('shoot_again', 'off')
