"""Tests the quests: white crosshairs light one, and the left ramp or the scoop
starts it."""

from unittest.mock import patch

from tests.test_vault_multiball import BallHelpers

# a switch (or event) that hits each crosshair
HITS = {
    'cross1': 's_lspinner',
    'cross2': 's_left_ramp',
    'cross3': None,                 # the vault: balldevice_bd_lock_ball_entered
    'cross4': 's_center_ramp',
    'cross5': 's_scoop',
    'cross6': 's_right_ramp',
    'cross7': 's_rspinner',
}
ORDER = ('hack', 'lockpick', 'sneak', 'fat_man', 'caravan', 'water_chip',
         'ghouls', 'settlement')


class QuestHelpers(BallHelpers):

    def player(self):
        return self.machine.game.player

    def hit(self, cross, wait=.6):
        if HITS[cross] is None:
            self.post_event('balldevice_bd_lock_ball_entered')
        else:
            self.hit_and_release_switch(HITS[cross])
        self.advance_time_and_run(wait)

    def color(self, light):
        return self.machine.lights[light].get_color().hex.upper()

    def is_lit(self, light, samples=6):
        """Lit at any point over a short while (flashing counts)."""
        for _ in range(samples):
            if self.machine.lights[light].get_color().rgb != (0, 0, 0):
                return True
            self.advance_time_and_run(.05)
        return False

    def start_play(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(12)       # ball start save over

    def light_quest(self):
        for cross in ('cross5', 'cross6', 'cross7'):
            self.hit(cross)
        self.assertEqual(1, self.player().quest_lit)

    def start_quest(self, key=None):
        """Light the next quest and start it from the left ramp."""
        if key is not None:
            self.player().quest_next = ORDER.index(key)
        self.light_quest()
        self.hit('cross2')
        self.advance_time_and_run(3.5)      # the intro, ball held
        mode = 'quest_' + ORDER[self.player().quest_next]
        self.assertModeRunning(mode)
        return self.machine.modes[mode]


class TestQuestRotation(QuestHelpers):

    def test_all_seven_crosshairs_start_white(self):
        self.start_play()
        for i in range(1, 8):
            self.assertEqual('FFFFFF', self.color('cross%d' % i))
        self.assertEqual(0, self.player().quest_hits)

    def test_a_hit_puts_one_out_and_a_second_hit_doesnt_count(self):
        self.start_play()
        self.hit('cross6')
        self.assertEqual(1, self.player().quest_hits)
        self.advance_time_and_run(1)
        self.assertEqual('000000', self.color('cross6'))
        self.hit('cross6')
        self.assertEqual(1, self.player().quest_hits)

    def test_a_spinner_pass_counts_once(self):
        self.start_play()
        for _ in range(8):
            self.hit_and_release_switch('s_rspinner')
            self.advance_time_and_run(.05)
        self.assertEqual(1, self.player().quest_hits)

    def test_three_light_the_quest_at_the_left_ramp(self):
        self.start_play()
        self.hit('cross5')
        self.hit('cross6')
        self.assertEqual(0, self.player().quest_lit)
        self.hit('cross7')
        self.assertEqual(1, self.player().quest_lit)
        self.assertTrue(self.is_lit('quest_ready'))
        # the left ramp and scoop crosshairs flash in the hack's green; the
        # rest are dark and don't count
        self.assertTrue(self.is_lit('cross2'))
        self.assertTrue(self.is_lit('cross5'))
        self.assertFalse(self.is_lit('cross1'))
        self.hit('cross1')
        self.assertEqual(3, self.player().quest_hits)

    def test_the_left_ramp_holds_the_ball_then_starts_the_quest(self):
        self.start_play()
        self.light_quest()
        post = self.machine.coils['c_inlane_post']
        self.hit('cross2', wait=.1)
        self.assertEqual('enabled', post.hw_driver.state)
        self.assertModeNotRunning('quest_hack')
        self.assertEqual(1, self.player().quest_running)
        self.advance_time_and_run(3)
        self.assertEqual('disabled', post.hw_driver.state)
        self.assertModeRunning('quest_hack')
        self.assertEqual('TERMINAL HACK', self.player().quest_name)

    def scoop(self):
        """A ball goes into the scoop, and stays until it's kicked out."""
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)

    def scoop_balls(self):
        return self.machine.ball_devices.bd_scoop.balls

    def test_the_scoop_holds_the_ball_then_starts_the_quest(self):
        self.start_play()
        self.light_quest()
        self.advance_time_and_run(2)
        self.mock_event('quest_post_up')
        self.scoop()
        self.assertEqual(1, self.player().quest_running)
        self.assertModeNotRunning('quest_hack')
        self.assertEventNotCalled('quest_post_up')
        self.assertEqual(1, self.scoop_balls())
        self.advance_time_and_run(3.5)
        self.assertModeRunning('quest_hack')
        self.assertEqual(0, self.scoop_balls())

    def test_the_scoop_that_lights_the_quest_doesnt_start_it(self):
        self.start_play()
        self.hit('cross6')
        self.hit('cross7')
        self.scoop()
        self.assertEqual(1, self.player().quest_lit)
        self.advance_time_and_run(3)
        self.assertEqual(1, self.player().quest_lit)
        self.assertEqual(0, self.scoop_balls())
        self.scoop()                        # the next one does
        self.assertEqual(1, self.player().quest_running)

    def test_the_scoop_doesnt_start_a_quest_while_blocked(self):
        self.start_play()
        self.light_quest()
        self.advance_time_and_run(2)
        self.machine.modes.radstorm.start()
        self.advance_time_and_run(.1)
        self.scoop()
        self.advance_time_and_run(3)
        self.assertEqual(1, self.player().quest_lit)
        self.assertEqual(0, self.scoop_balls())

    def test_a_lit_quest_goes_before_the_vending_machine(self):
        self.start_play()
        self.player().caps_collected = 200
        self.light_quest()
        self.advance_time_and_run(2)
        self.scoop()
        self.assertEqual(1, self.player().quest_running)
        self.assertModeNotRunning('vending_store')

    def test_the_roach_motel_goes_before_a_lit_quest(self):
        self.start_play()
        self.light_quest()
        self.advance_time_and_run(2)
        self.assertEqual(1, self.player().quest_scoop)
        self.player().roach_motel_open = 1
        self.machine.modes.roaches._refresh()
        self.advance_time_and_run(.2)
        self.assertEqual(0, self.player().quest_scoop)
        self.assertEqual('SHOOT THE LEFT RAMP', self.player().quest_shoot)
        self.scoop()
        self.assertModeRunning('roach_motel')
        self.assertEqual(1, self.player().quest_lit)

    def test_the_scoop_is_left_to_a_lit_wizard_mode(self):
        self.start_play()
        self.player().great_war_lit = 1
        self.machine.modes.quests._refresh()
        self.light_quest()
        self.assertEqual(0, self.player().quest_scoop)
        self.assertEqual(0, self.player().quest_running)

    def test_draining_in_a_scoop_intro_lets_the_ball_go(self):
        self.start_play()
        self.light_quest()
        self.advance_time_and_run(2)
        self.scoop()
        self.machine.game.end_ball()
        self.advance_time_and_run(3)
        self.assertEqual(0, self.scoop_balls())

    def test_a_lit_quest_reminds_the_player(self):
        self.start_play()
        self.light_quest()
        self.mock_event('quest_reminder')
        self.advance_time_and_run(17)
        self.assertEventNotCalled('quest_reminder')
        self.advance_time_and_run(4)
        self.assertEqual(1, self._events['quest_reminder'])
        self.advance_time_and_run(40)
        self.assertEqual(2, self._events['quest_reminder'])
        self.hit('cross2')                  # started: no more
        self.assertFalse(self.machine.modes.quests.delay.check('quest_remind'))

    def test_the_reminder_waits_for_other_modes(self):
        self.start_play()
        self.light_quest()
        self.mock_event('quest_reminder')
        self.machine.modes.radstorm.start()
        self.advance_time_and_run(22)
        self.assertEventNotCalled('quest_reminder')
        self.advance_time_and_run(10)       # the storm has blown over
        self.assertEventCalled('quest_reminder')

    def test_the_quests_come_round_in_order(self):
        self.start_play()
        for key in ORDER + ('hack',):
            with self.subTest(quest=key):
                mode = self.start_quest()
                self.assertEqual(key, mode.KEY)
                mode.fail()
                self.advance_time_and_run(1)
                self.assertModeNotRunning('quest_' + key)
                self.assertEqual(0, self.player().quest_running)
                self.assertEqual(0, self.player().quest_hits)
                self.assertEqual('FFFFFF', self.color('cross1'))

    def test_the_left_ramp_doesnt_count_toward_radstorm_for_quests(self):
        self.start_play()
        self.light_quest()
        self.hit('cross2')
        self.assertEqual(0, self.player().radstorm_ramps)
        self.advance_time_and_run(3.5)
        self.assertModeRunning('quest_hack')
        self.player().quest_next = ORDER.index('fat_man')
        self.machine.modes['quest_hack'].stop()
        self.advance_time_and_run(.5)
        self.start_quest('fat_man')     # the left ramp does nothing in it
        self.assertEqual(0, self.player().radstorm_ramps)
        self.hit('cross2')          # during the quest
        self.assertEqual(0, self.player().radstorm_ramps)

    def test_white_crosshairs_go_dark_and_dont_count_during_vats(self):
        self.start_play()
        self.post_event('logicblock_vats_bank_counter_complete')
        self.advance_time_and_run(1)
        self.assertModeRunning('vats')
        self.machine.modes['vats'].stop()
        self.advance_time_and_run(.1)
        self.mock_event('quest_crosshair_hit')
        self.machine.modes['vats'].start()
        self.advance_time_and_run(.5)
        self.hit('cross5')
        self.assertEventNotCalled('quest_crosshair_hit')
        self.assertEqual(0, self.player().quest_hits)
        self.machine.modes['vats'].stop()
        self.advance_time_and_run(.5)
        self.assertEqual('FFFFFF', self.color('cross5'))
        self.hit('cross5')
        self.assertEqual(1, self.player().quest_hits)

    def test_a_lit_quest_waits_while_another_mode_has_the_crosshairs(self):
        self.start_play()
        self.light_quest()
        self.post_event('logicblock_hunt_spin_counter_complete')
        self.advance_time_and_run(.5)
        self.assertModeRunning('creature_hunt')
        self.hit('cross2')
        self.advance_time_and_run(3.5)
        self.assertModeNotRunning('quest_hack')
        self.assertEqual(1, self.player().quest_lit)

    def test_progress_carries_over_to_the_next_ball(self):
        self.start_play()
        self.hit('cross5')
        self.hit('cross6')
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertEqual(2, self.machine.game.player.ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(2)
        self.assertEqual(2, self.player().quest_hits)
        self.assertEqual('000000', self.color('cross5'))
        self.assertEqual('FFFFFF', self.color('cross1'))

    def test_a_quest_the_ball_ends_counts_as_played(self):
        self.start_play()
        self.start_quest()
        self.drain_ball()
        self.advance_time_and_run(5)
        self.assertModeNotRunning('quest_hack')
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(2)
        self.assertEqual(0, self.player().quest_running)
        self.assertEqual(1, self.player().quest_next)       # lockpick

    def test_a_multiball_ends_a_quest(self):
        self.start_play()
        self.start_quest()
        self.post_event('multiball_mutation_multiball_started')
        self.advance_time_and_run(.5)
        self.assertModeNotRunning('quest_hack')
        self.assertEqual(0, self.player().quest_running)

    def test_percepti_bobble_lights_it_with_two(self):
        self.start_play()
        self.post_event('perk_percepti_bobble')
        self.advance_time_and_run(.5)
        self.hit('cross5')
        self.hit('cross6')
        self.assertEqual(1, self.player().quest_lit)


class TestTerminalHack(QuestHelpers):

    def lit(self, mode):
        return list(mode.words)

    def test_the_password_pays_more_with_attempts_left(self):
        self.start_play()
        mode = self.start_quest('hack')
        self.assertEqual(5, len(mode.words))
        wrong = [c for c in mode.words if c != mode.password][0]
        self.hit(wrong)
        self.assertEqual(3, mode.attempts)
        self.assertTrue(self.player().quest_msg.startswith('LIKENESS'))
        before = self.player().score
        self.hit(mode.password)
        self.assertModeNotRunning('quest_hack')
        self.assertTrue(self.player().score - before >= 250000)
        self.assertEqual(1, self.player().quests_completed)

    def test_likeness_is_seven_less_the_distance(self):
        self.start_play()
        with patch('random.sample', return_value=['cross1', 'cross2',
                                                  'cross4', 'cross6',
                                                  'cross7']), \
                patch('random.choice', return_value='cross6'):
            self.start_quest('hack')
        self.hit('cross1')
        self.assertEqual('LIKENESS 2/7', self.player().quest_msg)
        self.hit('cross7')
        self.assertEqual('LIKENESS 6/7', self.player().quest_msg)

    def test_out_of_attempts_locks_it(self):
        self.start_play()
        mode = self.start_quest('hack')
        for cross in [c for c in mode.words if c != mode.password]:
            self.hit(cross)
        self.assertModeNotRunning('quest_hack')
        self.assertEqual('TERMINAL LOCKED', self.player().quest_result)
        self.assertEqual(0, self.player().quests_completed)


class TestLockpick(QuestHelpers):

    def test_hitting_the_pin_three_times_opens_it(self):
        self.start_play()
        mode = self.start_quest('lockpick')
        for _ in range(3):
            self.hit('cross%d' % (mode.pos + 1))
        self.assertModeNotRunning('quest_lockpick')
        self.assertEqual('LOCK OPENED', self.player().quest_result)

    def test_the_pin_sweeps_and_bounces(self):
        self.start_play()
        with patch('random.randrange', return_value=5), \
                patch('random.choice', return_value=1):
            mode = self.start_quest('lockpick')
        seen = []
        for _ in range(4):
            seen.append(mode.pos)
            self.advance_time_and_run(1.2)
        self.assertEqual([5, 6, 5, 4], seen[:4])

    def test_misses_break_pins(self):
        self.start_play()
        mode = self.start_quest('lockpick')
        for _ in range(3):
            miss = 'cross%d' % ((mode.pos + 3) % 7 + 1)
            self.hit(miss)
        self.assertModeNotRunning('quest_lockpick')
        self.assertEqual('LOCK JAMMED', self.player().quest_result)


class TestSneakAttack(QuestHelpers):

    def test_quiet_grows_and_collects_triple(self):
        self.start_play()
        mode = self.start_quest('sneak')
        self.advance_time_and_run(5)
        value = mode.value
        self.assertTrue(value >= 25000 + 4 * 3000)
        before = self.player().score
        self.hit('cross5')
        self.assertModeNotRunning('quest_sneak')
        self.assertTrue(self.player().score - before >= value * 3)

    def test_noise_steps_up_and_quiet_steps_back(self):
        self.start_play()
        mode = self.start_quest('sneak')
        self.hit_and_release_switch('s_left_sling')
        self.advance_time_and_run(.6)
        self.assertEqual(1, mode.level)
        self.hit_and_release_switch('s_stand_up1')
        self.advance_time_and_run(.6)
        self.assertEqual(2, mode.level)
        self.assertEqual('[DANGER]', self.player().quest_info)
        self.advance_time_and_run(5)
        self.assertEqual(1, mode.level)

    def test_running_out_of_time_is_detected(self):
        self.start_play()
        self.start_quest('sneak')
        self.advance_time_and_run(31)
        self.assertModeNotRunning('quest_sneak')
        self.assertEqual('DETECTED', self.player().quest_result)


class TestFatMan(QuestHelpers):

    def test_spins_charge_then_the_target_pays_the_yield(self):
        self.start_play()
        mode = self.start_quest('fat_man')
        for _ in range(10):
            self.hit_and_release_switch('s_cspinner')
            self.advance_time_and_run(.05)
        self.assertEqual(125000, mode.yield_)
        self.hit('cross5')                  # nothing while charging
        self.assertModeRunning('quest_fat_man')
        self.advance_time_and_run(15)
        self.assertTrue(mode.firing)
        before = self.player().score
        self.hit(mode.target)
        self.assertModeNotRunning('quest_fat_man')
        self.assertTrue(self.player().score - before >= 125000)
        self.assertEqual('DIRECT HIT', self.player().quest_result)

    def test_the_wrong_crosshair_misfires_for_a_quarter(self):
        self.start_play()
        with patch('random.choice', return_value='cross6'):
            self.start_quest('fat_man')
            self.advance_time_and_run(15.5)
        self.hit('cross5')
        self.assertModeNotRunning('quest_fat_man')
        self.assertEqual('MISFIRE', self.player().quest_result)
        self.assertEqual(25000, self.player().quest_last_award)


class TestCaravanRun(QuestHelpers):

    def test_the_route_in_order_alternating_ends(self):
        self.start_play()
        mode = self.start_quest('caravan')
        self.assertEqual(['cross1', 'cross2', 'cross3', 'cross4', 'cross5'],
                         mode.route)
        self.hit('cross3')                  # out of order: nothing
        self.assertEqual(0, mode.leg)
        caps = self.player().caps_collected
        for cross in list(mode.route):
            self.hit(cross)
        self.assertModeNotRunning('quest_caravan')
        self.assertEqual('CARAVAN ARRIVED', self.player().quest_result)
        self.assertTrue(self.player().caps_collected >= caps + 25)
        mode = self.start_quest('caravan')
        self.assertEqual('cross7', mode.route[0])


class TestWaterChip(QuestHelpers):

    def test_pick_up_and_deliver_three(self):
        self.start_play()
        mode = self.start_quest('water_chip')
        self.hit('cross3')                  # nothing to deliver yet
        self.assertEqual(0, mode.delivered)
        for n in range(1, 4):
            self.assertNotEqual('cross3', mode.pickup)
            self.hit(mode.pickup)
            self.assertTrue(mode.carrying)
            self.hit('cross3')
            if n < 3:
                self.assertEqual(n, mode.delivered)
        self.assertModeNotRunning('quest_water_chip')
        self.assertEqual('THE VAULT IS SAVED', self.player().quest_result)


class TestGhoulHorde(QuestHelpers):

    def test_ghouls_get_back_up(self):
        self.start_play()
        mode = self.start_quest('ghouls')
        self.hit('cross1')
        self.hit('cross5')
        self.assertEqual(5, len(mode.up))
        self.advance_time_and_run(8)
        self.assertEqual(6, len(mode.up))

    def test_all_down_clears_the_horde(self):
        self.start_play()
        self.start_quest('ghouls')
        for i in range(1, 8):
            self.hit('cross%d' % i, wait=.2)
        self.assertModeNotRunning('quest_ghouls')
        self.assertEqual('HORDE CLEARED', self.player().quest_result)


class TestSettlementDefense(QuestHelpers):

    def test_stopping_the_attacks_saves_it(self):
        self.start_play()
        mode = self.start_quest('settlement')
        for _ in range(6):
            self.assertTrue(mode.fuses)
            self.hit(next(iter(mode.fuses)))
        self.assertModeNotRunning('quest_settlement')
        self.assertEqual('SETTLEMENT SAVED', self.player().quest_result)

    def test_fuses_running_out_raid_it(self):
        self.start_play()
        self.start_quest('settlement')
        self.advance_time_and_run(80)
        self.assertModeNotRunning('quest_settlement')
        self.assertEqual('SETTLEMENT RAIDED', self.player().quest_result)

    def test_attacks_overlap_up_to_two(self):
        self.start_play()
        mode = self.start_quest('settlement')
        self.assertEqual(1, len(mode.fuses))
        self.advance_time_and_run(5)
        self.assertEqual(2, len(mode.fuses))
        self.advance_time_and_run(4)
        self.assertEqual(2, len(mode.fuses))


class TestQuestPictures(QuestHelpers):

    """quest_next_image / quest_image: the pictures in images/quests."""

    def test_the_pictures_follow_the_quest(self):
        self.start_play()
        self.assertEqual('hack', self.player().quest_next_image)
        self.start_quest()
        self.assertEqual('hack', self.player().quest_image)

    def test_the_fat_man_turns_into_the_mini_nuke_once_armed(self):
        self.start_play()
        self.start_quest('fat_man')
        self.assertEqual('fat_man', self.player().quest_image)
        self.advance_time_and_run(16)
        self.assertEqual('mini_nuke', self.player().quest_image)


class TestQuestTallies(QuestHelpers):

    """Attempts and pins left show as numbers: the font's | is blank."""

    def test_the_hud_counts_attempts_in_numbers(self):
        self.start_play()
        mode = self.start_quest('hack')
        self.assertEqual('ATTEMPTS 4', self.player().quest_info)
        self.hit(next(c for c in mode.words if c != mode.password))
        self.assertEqual('ATTEMPTS 3', self.player().quest_info)

    def test_the_hud_counts_pins_in_numbers(self):
        self.start_play()
        self.start_quest('lockpick')
        self.assertEqual('PINS 3', self.player().quest_detail)
