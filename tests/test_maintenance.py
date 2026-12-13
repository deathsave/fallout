"""Tests maintenance mode (modes/maintenance): volume and resets, entered
by holding both flipper buttons for 5 seconds in attract mode."""

from unittest.mock import patch

from modes.maintenance.code.maintenance import Maintenance
from tests.test_vault_multiball import BallHelpers


class TestMaintenance(BallHelpers):

    def setUp(self):
        super().setUp()
        # never copy the real data files from a test
        patcher = patch.object(Maintenance, '_backup',
                               return_value='/backup')
        self.backup = patcher.start()
        self.addCleanup(patcher.stop)

    def var(self, name):
        return self.machine.variables.get_machine_var(name)

    def hold_both(self, secs):
        self.hit_switch_and_run('s_left_flipper', 0)
        self.hit_switch_and_run('s_right_flipper', secs)
        self.release_switch_and_run('s_left_flipper', 0)
        self.release_switch_and_run('s_right_flipper', .1)

    def enter(self):
        self.assertModeRunning('attract')
        self.hold_both(5.1)
        self.assertModeRunning('maintenance')

    def press(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def pick(self, item):
        """Move the menu to item (by flipping right) and press Start."""
        items = ('VOLUME', 'RESET HIGH SCORES', 'RESET AUDITS', 'EXIT')
        while self.var('maint_index') != items.index(item):
            self.press('s_right_flipper')
        self.press('s_start')

    # --- getting in and out ---

    def test_holding_both_flippers_5_seconds_in_attract_enters(self):
        self.enter()
        self.assertEqual(0, self.var('maint_index'))
        self.assertEqual('menu', self.var('maint_state'))

    def test_a_shorter_hold_does_not(self):
        self.hold_both(4)
        self.assertModeNotRunning('maintenance')

    def test_not_during_a_game(self):
        self.start_game_and_plunge()
        self.hold_both(6)
        self.assertModeNotRunning('maintenance')

    def test_exit_closes_it(self):
        self.enter()
        self.pick('EXIT')
        self.advance_time_and_run(2)
        self.assertModeNotRunning('maintenance')
        self.assertModeRunning('attract')

    def test_the_start_press_that_exits_does_not_start_a_game(self):
        """Attract starts a game when Start is released, so the press that
        picks EXIT must not close the menu until after its release."""
        self.enter()
        self.pick('EXIT')                       # press and release
        self.advance_time_and_run(3)
        self.assertIsNone(self.machine.game)
        self.assertModeRunning('attract')

    def test_exit_waits_for_start_to_be_let_go(self):
        self.enter()
        while self.var('maint_index') != 3:
            self.press('s_right_flipper')
        self.hit_switch_and_run('s_start', 2)   # held down
        self.assertModeRunning('maintenance')
        self.release_switch_and_run('s_start', 2)
        self.assertModeNotRunning('maintenance')
        self.assertIsNone(self.machine.game)

    def test_it_closes_itself_after_a_minute_idle(self):
        self.enter()
        self.advance_time_and_run(50)
        self.press('s_right_flipper')           # a press restarts the minute
        self.advance_time_and_run(50)
        self.assertModeRunning('maintenance')
        self.advance_time_and_run(15)
        self.assertModeNotRunning('maintenance')

    def test_start_does_not_start_a_game(self):
        self.enter()
        for _ in range(3):
            self.press('s_start')
        self.advance_time_and_run(2)
        self.assertIsNone(self.machine.game)

    # --- the menu ---

    def test_flippers_move_through_the_menu_and_wrap(self):
        self.enter()
        self.press('s_right_flipper')
        self.assertEqual(1, self.var('maint_index'))
        self.press('s_left_flipper')
        self.press('s_left_flipper')
        self.assertEqual(3, self.var('maint_index'), "wraps to EXIT")

    # --- volume ---

    def test_volume_goes_down_and_up_in_5_percent_steps(self):
        self.machine.variables.set_machine_var('master_volume', 0.8)
        self.enter()
        self.pick('VOLUME')
        self.assertEqual('volume', self.var('maint_state'))
        self.mock_event('maintenance_volume_changed')
        self.press('s_left_flipper')
        self.press('s_left_flipper')
        self.assertAlmostEqual(0.7, self.var('master_volume'))
        self.assertEqual(70, self.var('maint_volume'))
        self.press('s_right_flipper')
        self.assertAlmostEqual(0.75, self.var('master_volume'))
        self.assertEqual(3, self._events['maintenance_volume_changed'])
        self.press('s_start')                   # done
        self.assertEqual('menu', self.var('maint_state'))
        self.assertEqual(0, self.var('maint_index'))

    def test_volume_stops_at_0_and_100(self):
        self.machine.variables.set_machine_var('master_volume', 0.95)
        self.enter()
        self.pick('VOLUME')
        for _ in range(3):
            self.press('s_right_flipper')
        self.assertEqual(1.0, self.var('master_volume'))
        for _ in range(25):
            self.press('s_left_flipper')
        self.assertEqual(0.0, self.var('master_volume'))

    def test_volume_is_saved(self):
        self.enter()
        self.pick('VOLUME')
        self.press('s_left_flipper')
        self.assertTrue(self.machine.variables.machine_vars[
            'master_volume']['persist'])

    # --- resets ---

    def check_reset(self, item, event):
        self.enter()
        self.mock_event(event)
        self.pick(item)
        self.assertEqual('confirm', self.var('maint_state'))
        self.assertEventNotCalled(event)
        self.press('s_start')                   # confirm
        self.assertEventCalled(event)
        self.assertEqual(1, self.backup.call_count)
        self.assertEqual('menu', self.var('maint_state'))
        self.assertTrue(self.var('maint_message').endswith('RESET'))
        self.advance_time_and_run(3)
        self.assertEqual('', self.var('maint_message'))

    def test_reset_high_scores(self):
        self.check_reset('RESET HIGH SCORES', 'high_scores_reset')
        self.backup.assert_called_with('high_scores')

    def test_reset_audits(self):
        self.check_reset('RESET AUDITS', 'auditor_reset')
        self.backup.assert_called_with('audits')

    def test_a_flipper_cancels_a_reset(self):
        self.enter()
        self.mock_event('high_scores_reset')
        self.pick('RESET HIGH SCORES')
        self.press('s_left_flipper')
        self.assertEqual('menu', self.var('maint_state'))
        self.assertEqual(1, self.var('maint_index'), "cancel doesn't move")
        self.assertEqual('CANCELLED', self.var('maint_message'))
        self.assertEventNotCalled('high_scores_reset')
        self.backup.assert_not_called()

    def test_high_scores_reset_really_restores_the_defaults(self):
        high_score = self.machine.modes['high_score']
        high_score.high_scores['score'][0] = ['ZZZ', 99_000_000]
        self.enter()
        self.pick('RESET HIGH SCORES')
        self.press('s_start')
        self.assertEqual(['ROGERSHARP', 1_000_000],
                         high_score.high_scores['score'][0][:2])
        self.assertEqual('ROGERSHARP', self.var('score1_name'))


class TestMaintenanceBackup(BallHelpers):

    def test_backup_copies_the_file_beside_it(self):
        import os
        import tempfile
        mode = self.machine.modes['maintenance']
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, 'data'))
            with open(os.path.join(tmp, 'data', 'audits.yaml'), 'w') as f:
                f.write('switches: {}\n')
            with patch.object(self.machine, 'machine_path', tmp):
                copy = mode._backup('audits')
            self.assertTrue(copy.startswith(
                os.path.join(tmp, 'data', 'audits.yaml.bak-')))
            with open(copy) as f:
                self.assertEqual('switches: {}\n', f.read())

    def test_no_file_no_backup(self):
        import tempfile
        mode = self.machine.modes['maintenance']
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(self.machine, 'machine_path', tmp):
                self.assertIsNone(mode._backup('high_scores'))
