"""Tests caps collected (shown on display 2's status monitor)."""

from tests.test_vault_multiball import BallHelpers


class TestCaps(BallHelpers):

    def spin(self, switch, times=1):
        for _ in range(times):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.1)

    def caps(self):
        return self.machine.game.player.caps_collected

    def test_starts_at_zero(self):
        self.start_game_and_plunge()
        self.assertEqual(0, self.caps())

    def test_five_spins_collect_a_cap(self):
        self.start_game_and_plunge()
        self.spin('s_rspinner', 4)
        self.assertEqual(0, self.caps())
        self.spin('s_rspinner')
        self.assertEqual(1, self.caps())
        self.spin('s_rspinner', 10)
        self.assertEqual(3, self.caps())

    def test_any_spinner_counts(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner', 2)
        self.spin('s_cspinner', 2)
        self.spin('s_rspinner')
        # 1 for five spins, plus 5 for the lit center cap (s_cspinner)
        self.assertEqual(6, self.caps())


class TestCapShots(BallHelpers):

    CAPS = ('cap_left', 'cap_center', 'cap_right', 'capin_left', 'capin_right')

    def caps(self):
        return self.machine.game.player.caps_collected

    def shot(self, name):
        return self.machine.shots[name]

    def collect(self, name):
        self.shot(name).hit()
        self.advance_time_and_run(.1)

    def stand_up(self, n=1):
        self.hit_and_release_switch('s_stand_up%d' % n)
        self.advance_time_and_run(.1)

    def test_all_caps_lit_white_at_start(self):
        self.start_game_and_plunge()
        for cap in self.CAPS:
            self.assertTrue(self.shot(cap).enabled, cap)
            self.assertLightColor(cap, 'white')

    def test_lit_cap_gives_five_then_goes_out(self):
        self.start_game_and_plunge()
        self.collect('cap_center')
        self.assertEqual(5, self.caps())
        self.assertLightColor('cap_center', 'off')
        self.assertFalse(self.shot('cap_center').enabled)
        self.collect('cap_center')          # unlit: collects nothing
        self.assertEqual(5, self.caps())

    def hit(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def test_cap_switches_collect_both_sides(self):
        self.start_game_and_plunge()
        self.hit('s_left_cap')
        self.assertEqual(10, self.caps())       # cap_left + capin_left
        self.assertLightColor('cap_left', 'off')
        self.assertLightColor('capin_left', 'off')
        self.hit('s_right_cap')
        self.assertEqual(20, self.caps())       # cap_right + capin_right
        self.assertLightColor('cap_right', 'off')
        self.assertLightColor('capin_right', 'off')
        self.hit('s_left_cap')                  # nothing lit on the left
        self.assertEqual(20, self.caps())

    def test_cap_switch_with_one_lit_pays_five(self):
        self.start_game_and_plunge()
        self.hit('s_left_cap')
        self.stand_up(1)                        # relights cap_left only
        self.assertLightColor('cap_left', 'white')
        self.assertLightColor('capin_left', 'off')
        self.hit('s_left_cap')
        self.assertEqual(15, self.caps())

    def test_spinners_still_give_a_cap_per_five_spins(self):
        self.start_game_and_plunge()
        for _ in range(5):
            self.hit_and_release_switch('s_lspinner')
            self.advance_time_and_run(.1)
        self.assertEqual(1, self.caps())
        for cap in self.CAPS:
            self.assertLightColor(cap, 'white')

    def test_center_spinner_collects_cap_center(self):
        self.start_game_and_plunge()
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(5, self.caps())
        self.assertLightColor('cap_center', 'off')
        self.assertFalse(self.shot('cap_center').enabled)
        # the rest of the spin only counts toward the 5-spins cap
        for _ in range(4):
            self.hit_and_release_switch('s_cspinner')
            self.advance_time_and_run(.1)
        self.assertEqual(6, self.caps())
        # relit by a stand-up, the next spin collects again
        self.stand_up(1)
        self.assertLightColor('cap_center', 'white')
        self.hit_and_release_switch('s_cspinner')
        self.advance_time_and_run(.1)
        self.assertEqual(11, self.caps())
        self.assertLightColor('cap_center', 'off')

    def test_stand_up_relights_one_cap(self):
        self.start_game_and_plunge()
        self.collect('cap_right')
        self.collect('capin_left')
        self.stand_up(2)
        self.assertLightColor('cap_right', 'white')
        self.assertLightColor('capin_left', 'off')   # only one per hit
        self.stand_up(3)
        self.assertLightColor('capin_left', 'white')
        self.collect('capin_left')
        self.assertEqual(15, self.caps())

    def test_stand_up_with_all_lit_does_nothing(self):
        self.start_game_and_plunge()
        self.stand_up(1)
        for cap in self.CAPS:
            self.assertLightColor(cap, 'white')

    def test_all_relit_on_next_ball(self):
        self.start_game_and_plunge()
        for cap in self.CAPS:
            self.collect(cap)
        self.assertEqual(25, self.caps())
        self.advance_time_and_run(15)       # past the ball start save
        self.drain_ball()
        self.advance_time_and_run(4)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(4)
        self.assertEqual(2, self.machine.game.player.ball)
        for cap in self.CAPS:
            self.assertLightColor(cap, 'white')
