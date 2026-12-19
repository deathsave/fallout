"""Tests S.P.E.C.I.A.L. (modes/special) and Hoover Dam (modes/hoover_dam)."""

from modes.special.code.special import LETTERS
from tests.test_quests import QuestHelpers

FEATS = ['hunt_creature_killed', 'vats_shots_hit_complete',
         'radstorm_collected', 'quest_completed', 'evac_super_collect',
         'skill_shot_made', None]      # L: perks_earned going up


class TestSpecial(QuestHelpers):

    def feat(self, index):
        if FEATS[index] is None:
            self.player().perks_earned += 1
        else:
            self.post_event(FEATS[index])
        self.advance_time_and_run(.1)

    def spell_all(self):
        for i in range(len(LETTERS)):
            self.feat(i)

    def scoop(self):
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)

    def dam(self):
        return self.machine.modes['hoover_dam']

    def start_dam(self):
        self.start_play()
        self.spell_all()
        self.scoop()
        self.assertModeRunning('hoover_dam')
        self.advance_time_and_run(15)

    def test_each_feat_lights_its_letter_once(self):
        self.start_play()
        self.mock_event('special_letter_earned')
        score = self.player().score
        self.feat(0)
        self.assertEqual(1, self.player().special_mask)
        self.assertEqual(1, self.player().special_count)
        self.assertEventCalled('special_letter_earned')
        self.assertEqual('S', self._last_event_kwargs['special_letter_earned']['letter'])
        self.assertEqual(50000, self.player().score - score)
        self.feat(0)
        self.assertEqual(1, self.player().special_count)
        self.assertEventCalled('special_letter_earned', times=1)

    def test_the_letter_pops_up_after_the_skill_shot_does(self):
        self.start_play()
        self.mock_event('special_letter_show')
        self.feat(5)
        self.assertEqual(1 << 5, self.player().special_mask)
        self.advance_time_and_run(2.3)
        self.assertEventNotCalled('special_letter_show')
        self.advance_time_and_run(.6)
        self.assertEventCalledWith('special_letter_show', letter='A',
                                   word='AGILITY', count=1)

    def test_the_letter_waits_for_a_quest_intro(self):
        self.start_play()
        self.mock_event('special_letter_show')
        self.feat(5)
        self.advance_time_and_run(2)
        self.post_event('quest_intro')
        self.advance_time_and_run(2.9)
        self.assertEventNotCalled('special_letter_show')
        self.advance_time_and_run(.6)
        self.assertEventCalled('special_letter_show', times=1)

    def test_letters_pop_up_one_at_a_time(self):
        self.start_play()
        self.mock_event('special_letter_show')
        self.feat(0)
        self.feat(2)
        self.advance_time_and_run(3.5)
        self.assertEventCalled('special_letter_show', times=1)
        self.advance_time_and_run(2.5)
        self.assertEventCalled('special_letter_show', times=2)
        self.assertEqual('E', self._last_event_kwargs[
            'special_letter_show']['letter'])
        self.advance_time_and_run(10)
        self.assertEventCalled('special_letter_show', times=2)

    def test_waiting_letters_are_dropped_when_the_dam_starts(self):
        self.start_play()
        self.mock_event('special_letter_show')
        self.spell_all()
        self.scoop()
        self.assertModeRunning('hoover_dam')
        self.advance_time_and_run(10)
        self.assertEventNotCalled('special_letter_show')

    def test_either_multiball_super_is_intelligence(self):
        self.start_play()
        self.post_event('mutation_super_collect')
        self.advance_time_and_run(.1)
        self.assertEqual(1 << 4, self.player().special_mask)

    def test_letters_carry_to_the_next_ball(self):
        self.start_play()
        self.feat(2)
        self.advance_time_and_run(15)
        self.drain_ball()
        self.advance_time_and_run(15)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(1 << 2, self.player().special_mask)

    def test_all_seven_light_the_dam(self):
        self.start_play()
        self.mock_event('hoover_dam_lit')
        self.spell_all()
        self.assertEqual(127, self.player().special_mask)
        self.assertEventCalled('hoover_dam_lit')
        self.assertEqual(1, self.player().dam_lit)
        self.assertTrue(self.is_lit('cross5'))
        # the scoop starts it, not the store
        self.player().caps_collected = 500
        self.advance_time_and_run(.1)
        self.scoop()
        self.assertModeRunning('hoover_dam')
        self.assertModeNotRunning('vending_store')

    def test_the_great_war_goes_first(self):
        self.start_play()
        self.spell_all()
        self.player().quests_played = 7
        self.start_quest('fat_man')
        self.machine.modes['quest_fat_man'].stop()
        self.advance_time_and_run(1)
        self.assertEqual(1, self.player().great_war_lit)
        self.scoop()
        self.assertModeRunning('great_war')
        self.assertModeNotRunning('hoover_dam')

    def test_spelling_in_order_then_the_super(self):
        self.start_dam()
        self.assertEqual(0, self.dam().next)
        score = self.player().score
        self.hit('cross2')                  # P before S: nothing
        self.assertEqual(0, self.dam().next)
        crosses = ('cross1', 'cross2', 'cross3', 'cross4', 'cross5',
                   'cross6', 'cross7')
        for i, cross in enumerate(crosses):
            self.hit(cross)
            self.assertEqual(i + 1, self.dam().next)
        self.assertEqual(2800000, self.player().dam_total)
        self.assertEqual('SHOOT THE VAULT', self.player().dam_info)
        self.hit('cross3')
        self.assertEqual(5800000, self.player().dam_total)
        self.assertEqual(2, self.player().dam_round)
        self.assertEqual(0, self.dam().next)
        self.assertTrue(self.player().score - score >= 5800000)
        self.hit('cross1')                  # round 2: S pays 200,000
        self.assertEqual(6000000, self.player().dam_total)

    def test_no_letters_during_the_dam(self):
        self.start_dam()
        self.assertEqual(127, self.player().special_mask)
        self.mock_event('special_letter_earned')
        self.post_event('skill_shot_made')
        self.advance_time_and_run(.1)
        self.assertEventNotCalled('special_letter_earned')

    def test_dam_ends_with_the_multiball_and_letters_start_over(self):
        self.start_dam()
        self.assertFalse(self.machine.multiball_locks.v_lock.enabled)
        self.mock_event('hoover_dam_ended')
        self.advance_time_and_run(20)
        self.drain_ball()
        self.drain_ball()
        self.advance_time_and_run(2)
        self.assertModeNotRunning('hoover_dam')
        self.assertEventCalled('hoover_dam_ended')
        self.assertEqual(0, self.player().special_mask)
        self.assertEqual(0, self.player().dam_lit)
        self.assertEqual(1, self.player().dams)
        self.assertTrue(self.machine.multiball_locks.v_lock.enabled)
        self.feat(0)
        self.assertEqual(1, self.player().special_mask)
