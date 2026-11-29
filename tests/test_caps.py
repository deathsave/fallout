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
        self.assertEqual(5, self.caps())        # the lit cap_right on the first spin
        self.spin('s_rspinner')
        self.assertEqual(6, self.caps())
        self.spin('s_rspinner', 10)
        self.assertEqual(8, self.caps())

    def test_any_spinner_counts(self):
        self.start_game_and_plunge()
        self.spin('s_lspinner', 2)
        self.spin('s_cspinner', 2)
        self.spin('s_rspinner')
        # 1 for five spins, plus 5 for each spinner's lit cap
        self.assertEqual(16, self.caps())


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

    def test_inlanes_collect_their_inlane_caps(self):
        self.start_game_and_plunge()
        self.hit('s_left_cap')
        self.assertEqual(5, self.caps())
        self.assertLightColor('capin_left', 'off')
        self.assertLightColor('cap_left', 'white')   # that's the left spinner's
        self.hit('s_left_cap')                  # out: nothing more
        self.assertEqual(5, self.caps())
        self.hit('s_right_cap')
        self.assertEqual(10, self.caps())
        self.assertLightColor('capin_right', 'off')
        self.assertLightColor('cap_right', 'white')

    def test_spinners_still_give_a_cap_per_five_spins(self):
        self.start_game_and_plunge()
        for _ in range(5):
            self.hit_and_release_switch('s_lspinner')
            self.advance_time_and_run(.1)
        self.assertEqual(6, self.caps())        # 5 for cap_left, 1 for five spins
        for cap in ('cap_center', 'cap_right', 'capin_left', 'capin_right'):
            self.assertLightColor(cap, 'white')

    def check_side_spinner(self, switch, cap):
        self.start_game_and_plunge()
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)
        self.assertEqual(5, self.caps())
        self.assertLightColor(cap, 'off')
        self.assertFalse(self.shot(cap).enabled)
        # the rest of the spin only counts toward the 5-spins cap
        for _ in range(4):
            self.hit_and_release_switch(switch)
            self.advance_time_and_run(.1)
        self.assertEqual(6, self.caps())
        # relit by a stand-up (the only cap out), the next spin collects again
        self.stand_up(1)
        self.assertLightColor(cap, 'white')
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)
        self.assertEqual(11, self.caps())
        self.assertLightColor(cap, 'off')

    def test_left_spinner_collects_once_until_relit(self):
        self.check_side_spinner('s_lspinner', 'cap_left')

    def test_right_spinner_collects_once_until_relit(self):
        self.check_side_spinner('s_rspinner', 'cap_right')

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
