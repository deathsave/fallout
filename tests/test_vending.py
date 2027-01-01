"""Tests the vending machine: lit at 100 caps, store opens on the scoop."""

from unittest.mock import patch

from tests.test_vault_multiball import BallHelpers


class TestVending(BallHelpers):

    def set_caps(self, caps):
        self.machine.game.player.caps_collected = caps
        self.advance_time_and_run(.1)

    def scoop(self):
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)

    def test_light_off_under_100_caps(self):
        self.start_game_and_plunge()
        self.assertModeRunning('vending')
        self.set_caps(99)
        self.assertLightColor('vend1', 'off')
        self.assertLightColor('vedn2', 'off')

    def test_light_on_at_100_caps(self):
        self.start_game_and_plunge()
        self.set_caps(100)
        self.assertLightColor('vend1', 'sandybrown')
        self.assertLightColor('vedn2', 'sandybrown')
        # and back off if spending drops the player under 100
        self.set_caps(40)
        self.assertLightColor('vend1', 'off')

    def test_spinners_light_it(self):
        self.start_game_and_plunge()
        self.machine.game.player.caps_collected = 99
        for _ in range(5):
            self.hit_and_release_switch('s_rspinner')
            self.advance_time_and_run(.1)
        # 5 for the lit cap_right on the first spin, 1 for five spins
        self.assertEqual(105, self.machine.game.player.caps_collected)
        self.assertLightColor('vend1', 'sandybrown')

    def test_scoop_without_caps_does_not_open_store(self):
        self.start_game_and_plunge()
        self.set_caps(99)
        self.scoop()
        self.assertModeNotRunning('vending_store')
        self.advance_time_and_run(2)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)

    def open_store(self, caps=100):
        self.start_game_and_plunge()
        self.set_caps(caps)
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')

    def press(self, switch):
        self.hit_and_release_switch(switch)
        self.advance_time_and_run(.1)

    def selected(self):
        return self.machine.game.player.vending_item_name

    def test_store_stays_open_until_a_choice(self):
        self.open_store()
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(60)
        self.assertModeRunning('vending_store')
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)

    def test_flippers_choose_item(self):
        self.open_store()
        self.assertEqual('NUKA-COLA', self.selected())
        self.assertEqual('DOUBLE SCORING FOR 30 SECONDS',
                         self.machine.game.player.vending_message)
        self.press('s_right_flipper')
        self.assertEqual('STIMPAK', self.selected())
        self.assertEqual('2 / 4', self.machine.game.player.vending_item_position)
        self.press('s_left_flipper')
        self.press('s_left_flipper')
        self.assertEqual('EXTRA BALL', self.selected())   # wraps around

    def test_start_buys_and_closes_store(self):
        self.open_store(caps=150)
        self.mock_event('vending_purchased_stimpak')
        self.press('s_right_flipper')
        self.press('s_start')
        self.assertEventCalled('vending_purchased_stimpak')
        self.assertEqual(50, self.machine.game.player.caps_collected)
        self.assertModeNotRunning('vending_store')
        self.advance_time_and_run(2)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)
        # start bought, it didn't add a player
        self.assertEqual(1, len(self.machine.game.player_list))
        self.assertLightColor('vend1', 'off')

    def test_not_enough_caps_keeps_store_open(self):
        self.open_store()
        self.machine.game.player.caps_collected = 60
        self.mock_event('vending_purchased')
        self.press('s_start')
        self.assertEventNotCalled('vending_purchased')
        self.assertEqual(60, self.machine.game.player.caps_collected)
        self.assertEqual('NOT ENOUGH CAPS',
                         self.machine.game.player.vending_message)
        self.assertModeRunning('vending_store')
        self.assertEqual(1, len(self.machine.game.player_list))

    def test_hold_both_flippers_leaves_without_buying(self):
        self.open_store()
        self.mock_event('vending_purchased')
        self.hit_switch_and_run('s_left_flipper', .1)
        self.hit_switch_and_run('s_right_flipper', .3)
        self.assertModeRunning('vending_store')    # not held long enough yet
        self.advance_time_and_run(.3)
        self.assertModeNotRunning('vending_store')
        self.release_switch_and_run('s_left_flipper', .1)
        self.release_switch_and_run('s_right_flipper', 2)
        self.assertEventNotCalled('vending_purchased')
        self.assertEqual(100, self.machine.game.player.caps_collected)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)

    def test_start_adds_players_outside_store(self):
        self.start_game_and_plunge()
        self.press('s_start')
        self.assertEqual(2, len(self.machine.game.player_list))

    def test_light_carries_to_next_ball(self):
        self.start_game_and_plunge()
        self.set_caps(150)
        self.advance_time_and_run(15)   # past the ball start save
        self.drain_ball()
        self.advance_time_and_run(4)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.advance_time_and_run(4)
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertLightColor('vend1', 'sandybrown')
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')


class TestStoreTestConfig(BallHelpers):

    """config/store_test.yaml (added on top of the normal config) starts
    every player at 100 caps, with the vending light on."""

    def get_config_file(self):
        return 'store_test_check.yaml'

    def setUp(self):
        import os
        config_dir = os.path.join(self.get_machine_path(), 'config')
        self._check = os.path.join(config_dir, 'store_test_check.yaml')
        with open(self._check, 'w') as f:
            f.write('#config_version=6\nconfig:\n- config.yaml\n'
                    '- store_test.yaml\n')
        self.addCleanup(os.remove, self._check)
        super().setUp()

    def test_starts_with_100_caps_and_store_open(self):
        self.start_game_and_plunge()
        self.assertEqual(100, self.machine.game.player.caps_collected)
        self.assertLightColor('vend1', 'sandybrown')
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')


class TestVendingItems(BallHelpers):

    """What each item does (modes/vending_store, modes/vending)."""

    def player(self):
        return self.machine.game.player

    def buy(self, item, caps=None):
        """Open the store (with caps, if given) and buy the item by name."""
        player = self.player()
        if caps is not None:
            player.caps_collected = caps
            self.advance_time_and_run(.1)
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')
        for _ in range(4):
            if player.vending_item_name == item:
                break
            self.hit_and_release_switch('s_right_flipper')
            self.advance_time_and_run(.1)
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(2)

    def start(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(12)       # ball start save over

    def test_nuka_cola_doubles_scoring_for_30_seconds(self):
        self.start()
        self.buy(caps=1000, item='NUKA-COLA')
        self.assertModeNotRunning('vending_store')
        self.assertEqual(900, self.player().caps_collected)
        self.assertTrue(self.player().nuka_time > 25)
        before = self.player().score
        self.hit_and_release_switch('s_right_sling')
        self.advance_time_and_run(.5)
        self.assertEqual(500, self.player().score - before)
        self.advance_time_and_run(30)
        self.assertEqual(0, self.player().nuka_time)
        before = self.player().score
        self.hit_and_release_switch('s_right_sling')
        self.advance_time_and_run(.5)
        self.assertEqual(250, self.player().score - before)

    def test_nuka_cola_with_bloody_mess_doesnt_run_away(self):
        self.start()
        self.buy(caps=1000, item='NUKA-COLA')
        self.post_event('perk_bloody_mess')
        self.advance_time_and_run(.5)
        before = self.player().score
        self.hit_and_release_switch('s_right_sling')
        self.advance_time_and_run(.5)
        # 250, again for Nuka-Cola, again for Bloody Mess
        self.assertEqual(750, self.player().score - before)

    def test_stimpak_saves_the_next_drain(self):
        self.start()
        self.buy(caps=1000, item='STIMPAK')
        save = self.machine.ball_saves['bought_stimpak']
        self.assertTrue(save.enabled)
        self.assertLightColor('stim_left', 'red')
        self.drain_ball()
        self.advance_time_and_run(4)
        self.assertEqual(1, self.player().ball)
        self.assertFalse(save.enabled)

    def test_only_one_stimpak_at_a_time(self):
        self.start()
        self.buy(caps=1000, item='STIMPAK')
        self.buy('STIMPAK')
        self.assertModeRunning('vending_store')
        self.assertEqual('YOU ALREADY HAVE ONE', self.player().vending_message)
        self.assertEqual(900, self.player().caps_collected)

    def test_holotape_lights_the_next_quest(self):
        self.start()
        self.buy(caps=1000, item='HOLOTAPE')
        self.assertEqual(850, self.player().caps_collected)
        self.assertEqual(1, self.player().quest_lit)

    def test_extra_ball_once_per_game(self):
        self.start()
        self.buy(caps=1000, item='EXTRA BALL')
        self.assertEqual(1, self.player().extra_balls)
        self.assertEqual(700, self.player().caps_collected)
        self.buy('EXTRA BALL')
        self.assertEqual('SOLD OUT', self.player().vending_message)
        self.assertEqual(700, self.player().caps_collected)
        self.assertEqual(1, self.player().extra_balls)

    def test_good_karma_pays_less(self):
        self.start()
        self.player().karma = 'GOOD'
        for item, paid in (('NUKA-COLA', 80), ('STIMPAK', 80),
                           ('EXTRA BALL', 240), ('HOLOTAPE', 120)):
            # the holotape last: a lit quest gets the scoop first
            with self.subTest(item=item):
                self.buy(caps=1000, item=item)
                self.assertModeNotRunning('vending_store')
                self.assertEqual(1000 - paid, self.player().caps_collected)
                self.assertEqual('%d CAPS (20%% OFF)' % paid,
                                 self.player().vending_item_price)

    def open_as(self, karma, caps=200):
        """Open the store, and go back one: the last item in the list."""
        self.player().karma = karma
        self.player().caps_collected = caps
        self.advance_time_and_run(.1)
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(1)
        self.assertModeRunning('vending_store')
        self.hit_and_release_switch('s_left_flipper')
        self.advance_time_and_run(.1)

    def rob(self, works, loot='stimpak', caps=200):
        self.open_as('EVIL', caps)
        self.assertEqual('ROB THE MACHINE', self.player().vending_item_name)
        with patch('random.random', return_value=0 if works else .99), \
                patch('random.choice', return_value=loot):
            self.hit_and_release_switch('s_start')
            self.advance_time_and_run(.5)

    def test_only_evil_can_rob_the_machine(self):
        self.start()
        for karma in ('GOOD', 'NEUTRAL'):
            self.open_as(karma)
            self.assertEqual('EXTRA BALL', self.player().vending_item_name)
            self.assertEqual('4 / 4', self.player().vending_item_position)
            self.post_event('vending_store_exit')
            self.advance_time_and_run(3)
        self.open_as('EVIL')
        self.assertEqual('5 / 5', self.player().vending_item_position)

    def test_evil_pays_full_price(self):
        self.start()
        self.player().karma = 'EVIL'
        self.buy(caps=1000, item='NUKA-COLA')
        self.assertEqual(900, self.player().caps_collected)

    def test_a_robbery_that_works_gives_a_free_item(self):
        self.start()
        self.mock_event('vending_purchased_nuka_cola')
        self.rob(works=True, loot='nuka_cola')
        self.assertEqual('NUKA-COLA', self.player().vending_item_name)
        self.assertEqual('STOLEN', self.player().vending_item_price)
        # start and the flippers do nothing while the result shows
        self.hit_and_release_switch('s_right_flipper')
        self.hit_and_release_switch('s_start')
        self.advance_time_and_run(.1)
        self.assertEqual('NUKA-COLA', self.player().vending_item_name)
        self.assertEqual(0, self.player().nuka_time)
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(3)
        self.assertModeNotRunning('vending_store')
        self.assertEqual(1, self._events['vending_purchased_nuka_cola'])
        self.assertTrue(self.player().nuka_time > 25)
        self.assertEqual(200, self.player().caps_collected)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)

    def test_leaving_early_keeps_the_stolen_item(self):
        self.start()
        self.mock_event('vending_purchased_stimpak')
        self.rob(works=True)
        self.post_event('vending_store_exit')
        self.advance_time_and_run(4)
        self.assertEqual(1, self._events['vending_purchased_stimpak'])
        self.assertTrue(self.machine.ball_saves['bought_stimpak'].enabled)

    def test_a_ball_ending_mid_robbery_gives_nothing(self):
        self.start()
        self.mock_event('vending_purchased_stimpak')
        self.rob(works=True)
        self.machine.game.end_ball()
        self.advance_time_and_run(4)
        self.assertEventNotCalled('vending_purchased_stimpak')

    def test_a_robbery_that_fails_costs_50_caps(self):
        self.start()
        self.rob(works=False, caps=120)     # the fine puts them under 100
        self.assertEqual(70, self.player().caps_collected)
        self.assertEqual('BUSTED', self.player().vending_item_name)
        self.assertEqual(1, self.machine.ball_devices.bd_scoop.balls)
        self.advance_time_and_run(4)
        self.assertModeNotRunning('vending_store')
        self.assertEqual(70, self.player().caps_collected)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)

    def test_one_robbery_a_ball(self):
        self.start()
        self.rob(works=False)
        self.advance_time_and_run(4)
        self.rob(works=True)
        self.assertEqual('THEY ARE WATCHING YOU NOW',
                         self.player().vending_message)
        self.assertEqual(200, self.player().caps_collected)
        self.assertModeRunning('vending_store')
        self.post_event('vending_store_exit')
        self.advance_time_and_run(3)
        self.drain_ball()
        self.advance_time_and_run(20)
        self.assertEqual(2, self.player().ball)
        self.assertEqual(0, self.player().vending_robbed)

    def test_only_things_they_can_use_are_stolen(self):
        self.start()
        self.open_as('EVIL')
        self.player().quest_lit = 1
        self.post_event('vending_purchased_stimpak')
        self.advance_time_and_run(.1)
        store = self.machine.modes.vending_store
        self.assertEqual(['nuka_cola'], store._loot_choices())

    def test_a_holotape_doesnt_start_its_quest_in_the_scoop(self):
        self.start()
        self.buy(caps=1000, item='HOLOTAPE')
        self.advance_time_and_run(4)
        self.assertEqual(1, self.player().quest_lit)
        self.assertEqual(0, self.player().quest_running)
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)

    def test_store_is_closed_during_a_quest(self):
        self.start()
        self.player().quest_next = 3        # Fat Man: the scoop does nothing
        self.post_event('vending_purchased_holotape')
        self.advance_time_and_run(.5)
        self.hit_and_release_switch('s_left_ramp')
        self.advance_time_and_run(4)
        self.assertModeRunning('quest_fat_man')
        self.player().caps_collected = 500
        self.advance_time_and_run(.1)
        self.machine.default_platform.add_ball_to_device(
            self.machine.ball_devices.bd_scoop)
        self.advance_time_and_run(2)
        self.assertModeNotRunning('vending_store')
        self.assertEqual(0, self.machine.ball_devices.bd_scoop.balls)
