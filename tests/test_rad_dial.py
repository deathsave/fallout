"""Tests the rad dial coil (c_rdial) and c_uv: right spinner and attract show."""

from tests.machine_test_case import FalloutMachineTestCase


class TestRadDial(FalloutMachineTestCase):

    def coil_state(self, name):
        return self.machine.coils[name].hw_driver.state

    def restart_attract_show(self):
        # re-sync to the start of the attract light show loop
        self.machine.events.post('mode_attract_stopping')
        self.advance_time_and_run(.1)
        self.machine.shows['attract_light_show'].play(priority=300, loops=-1)
        self.advance_time_and_run(.05)

    def test_attract_show_drives_uv_and_rdial(self):
        self.assertModeRunning('attract')
        self.restart_attract_show()
        # Geiger counter: the rad dial runs while the meter fills, UV off
        self.assertEqual('enabled', self.coil_state('c_rdial'))
        self.assertEqual('disabled', self.coil_state('c_uv'))
        # vault door: both off
        self.advance_time_and_run(2.3)
        self.assertEqual('disabled', self.coil_state('c_rdial'))
        self.assertEqual('disabled', self.coil_state('c_uv'))
        # rest at the end of the loop: both held on
        self.advance_time_and_run(12.5 - 2.3)
        self.assertEqual('enabled', self.coil_state('c_rdial'))
        self.assertEqual('enabled', self.coil_state('c_uv'))
        # over a full loop each coil turns on and off
        seen = {'c_uv': set(), 'c_rdial': set()}
        for _ in range(160):
            self.advance_time_and_run(.1)
            for coil in seen:
                seen[coil].add(self.coil_state(coil))
        self.assertEqual({'enabled', 'disabled'}, seen['c_uv'])
        self.assertEqual({'enabled', 'disabled'}, seen['c_rdial'])

    def test_game_start_turns_coils_off(self):
        self.assertModeRunning('attract')
        self.assertEqual('enabled', self.coil_state('c_rdial'))
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('base')
        self.assertEqual('disabled', self.coil_state('c_rdial'))
        self.assertEqual('disabled', self.coil_state('c_uv'))

    def test_rdial_on_same_switch_as_uv(self):
        uv = self.machine.autofire_coils['ac_uv']
        rdial = self.machine.autofire_coils['ac_rdial']
        self.assertEqual(uv.config['switch'], rdial.config['switch'])
        self.assertEqual('s_rspinner', rdial.config['switch'].name)
        self.assertEqual('0804-3', self.machine.coils['c_rdial'].config['number'])
        # both rules switch on and off together
        self.assertEqual(uv._enabled, rdial._enabled)
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(4)
        self.assertModeRunning('base')
        self.assertTrue(uv._enabled)
        self.assertTrue(rdial._enabled)
