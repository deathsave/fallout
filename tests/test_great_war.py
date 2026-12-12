"""Tests the Great War wizard mode (modes/great_war)."""

from tests.test_quests import QuestHelpers


class TestGreatWar(QuestHelpers):

    def end_a_quest(self):
        """Play a quest to its end (stopped, so it counts as played)."""
        self.start_quest('fat_man')
        self.machine.modes['quest_fat_man'].stop()
        self.advance_time_and_run(1)

    def light_war(self):
        self.player().quests_played = 7
        self.end_a_quest()
        self.assertEqual(1, self.player().great_war_lit)

    def scoop(self):
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)

    def start_war(self):
        self.start_play()
        self.light_war()
        self.scoop()
        self.assertModeRunning('great_war')
        self.advance_time_and_run(5)        # the intro, then the multiball
        self.advance_time_and_run(10)

    def war(self):
        return self.machine.modes['great_war']

    def test_eighth_quest_played_lights_it(self):
        self.start_play()
        self.mock_event('great_war_lit')
        self.player().quests_played = 6
        self.end_a_quest()
        self.assertEqual(7, self.player().quests_played)
        self.assertEventNotCalled('great_war_lit')
        self.end_a_quest()
        self.assertEventCalled('great_war_lit')
        self.assertTrue(self.is_lit('cross5'))

    def test_scoop_holds_the_ball_for_the_intro(self):
        self.start_play()
        self.light_war()
        self.scoop()
        self.assertModeRunning('great_war')
        self.assertModeNotRunning('vending_store')
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(2)
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(3)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(10)
        self.assertEqual(3, self.machine.game.balls_in_play)

    def test_store_waits_while_the_war_is_lit(self):
        self.start_play()
        self.light_war()
        self.player().caps_collected = 500
        self.advance_time_and_run(.1)
        self.scoop()
        self.assertModeRunning('great_war')
        self.assertModeNotRunning('vending_store')

    def test_the_three_stages(self):
        self.start_war()
        self.assertEqual(1, self.war().stage)
        score = self.player().score
        for cross in ('cross1', 'cross2', 'cross3', 'cross4', 'cross5',
                      'cross6'):
            self.hit(cross)
        self.assertEqual(1, self.war().stage)
        self.hit('cross6')                  # already hit: nothing
        self.assertEqual(1, self.war().stage)
        self.assertEqual('1 CROSSHAIR LEFT', self.player().war_info)
        self.hit('cross7')
        self.assertEqual(2, self.war().stage)
        self.assertEqual(700000, self.player().war_total)
        self.hit('cross5')                  # not the vault: nothing
        self.assertEqual(2, self.war().stage)
        self.hit('cross3')
        self.assertEqual(3, self.war().stage)
        self.hit('cross5')
        self.assertEqual(1, self.war().stage)
        self.assertEqual(2, self.player().war_round)
        self.assertEqual(700000 + 500000 + 2000000, self.player().war_total)
        # the jackpots, on top of the shots' own scoring
        self.assertTrue(self.player().score - score >= 3200000)
        # round 2 pays double
        self.hit('cross1')
        self.assertEqual(3400000, self.player().war_total)

    def test_each_quest_won_makes_the_bomb_bigger(self):
        self.start_play()
        self.start_quest('fat_man')
        self.machine.modes['quest_fat_man'].complete(0)
        self.advance_time_and_run(1)
        self.assertEqual(1, self.player().war_quests_won)
        self.light_war()                    # a quest played but not won
        self.assertEqual(1, self.player().war_quests_won)
        self.scoop()
        self.assertEqual('1 QUEST WON - THE BOMB 2,250,000',
                         self.player().war_bomb_line)
        self.advance_time_and_run(15)
        for i in range(1, 8):
            self.hit('cross%d' % i)
        self.hit('cross3')
        self.assertEqual('GREAT WAR 2,250,000', self.player().war_detail)
        self.hit('cross5')
        self.assertEqual(700000 + 500000 + 2250000, self.player().war_total)
        # the next war starts from quests won after this one
        self.war().stop()
        self.advance_time_and_run(1)
        self.assertEqual(0, self.player().war_quests_won)

    def test_nothing_else_starts_during_the_war(self):
        self.start_war()
        self.assertFalse(self.machine.multiball_locks.v_lock.enabled)
        hunt = self.machine.counters['hunt_spin_counter'].value
        hits = self.player().quest_hits
        self.hit('cross7')
        self.hit('cross1')
        for _ in range(5):
            self.hit_and_release_switch('s_cspinner')
            self.advance_time_and_run(.1)
        self.assertEqual(hunt, self.machine.counters['hunt_spin_counter'].value)
        self.assertEqual(hits, self.player().quest_hits)

    def test_war_ends_with_the_multiball(self):
        self.start_war()
        self.mock_event('great_war_ended')
        self.advance_time_and_run(20)       # ball save over
        self.drain_ball()
        self.drain_ball()
        self.advance_time_and_run(2)
        self.assertModeNotRunning('great_war')
        self.assertEventCalled('great_war_ended')
        self.assertEqual(0, self.player().quests_played)
        self.assertEqual(0, self.player().great_war_lit)
        self.assertEqual(1, self.player().great_wars)
        self.assertTrue(self.machine.multiball_locks.v_lock.enabled)
        self.assertModeRunning('base')
        self.assertEqual(1, self.machine.game.balls_in_play)
