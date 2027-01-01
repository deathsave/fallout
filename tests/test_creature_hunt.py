"""Tests Creature Hunt, started by the center spinner (modes/creature_hunt)."""

from unittest.mock import patch

from mpf.core.bcp.bcp_interface import BcpInterface

from tests.test_vault_multiball import BallHelpers


class TestCreatureHunt(BallHelpers):

    # each crosshair's hunt shot and a switch that hits it
    LAIRS = {
        'hunt_left_spinner': 's_lspinner',
        'hunt_left_ramp': 's_left_ramp',
        'hunt_scoop': 's_scoop',
        'hunt_right_ramp': 's_right_ramp',
        'hunt_right_spinner': 's_rspinner',
    }

    def player(self):
        return self.machine.game.player

    def spin(self, n=1):
        for _ in range(n):
            self.hit_and_release_switch('s_cspinner')
            self.advance_time_and_run(.1)

    def start_hunt(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)     # ball start save over
        self.spin(30)
        self.assertModeRunning('creature_hunt')

    LAIR_CROSSHAIRS = {
        'hunt_left_spinner': 'cross1', 'hunt_left_ramp': 'cross2',
        'hunt_vault_lock': 'cross3', 'hunt_scoop': 'cross5',
        'hunt_right_ramp': 'cross6', 'hunt_right_spinner': 'cross7',
    }

    def lit_lairs(self):
        return [name for name in self.LAIR_CROSSHAIRS
                if self.machine.shots[name].enabled]

    def hit_lair(self, name):
        if name == 'hunt_vault_lock':
            self.post_event('balldevice_bd_lock_ball_entered')
        else:
            self.hit_and_release_switch(self.LAIRS[name])
        self.advance_time_and_run(.5)

    def hit_creature(self):
        """Hit one of the creature's lit shots."""
        lit = self.lit_lairs()
        self.assertTrue(lit)
        self.hit_lair(lit[0])
        return lit[0]

    def test_thirty_center_spins_start_a_hunt(self):
        self.start_game_and_plunge()
        self.spin(29)
        self.assertEqual(29, self.player().hunt_spins)
        self.assertModeNotRunning('creature_hunt')
        self.spin()
        self.assertModeRunning('creature_hunt')
        self.assertEqual(0, self.player().hunt_spins)
        self.assertEqual('RADROACH', self.player().hunt_creature)
        self.assertEqual(2, self.player().hunt_hp)
        self.assertEqual(50000, self.player().hunt_bounty)

    def test_one_shot_lit_per_hp_never_the_center_ramp(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        for level, hp in enumerate((2, 2, 3, 3, 4, 5)):
            with self.subTest(level=level):
                self.player().hunt_level = level
                self.spin(30)
                self.assertModeRunning('creature_hunt')
                self.assertEqual(hp, len(self.lit_lairs()))
                self.assertNotIn('hunt_center', self.machine.shots)
                self.post_event('hunt_escaped')
                self.advance_time_and_run(.5)
                self.assertModeNotRunning('creature_hunt')

    def test_the_center_ramp_doesnt_hit_it(self):
        self.start_hunt()
        self.hit_and_release_switch('s_center_ramp')
        self.advance_time_and_run(.5)
        self.assertEqual(2, self.player().hunt_hp)

    def test_shots_stay_put_and_go_out_when_hit(self):
        self.start_hunt()
        lit = self.lit_lairs()
        self.advance_time_and_run(15)
        self.assertEqual(lit, self.lit_lairs(), "the shots don't move")
        before = self.player().score
        hit = self.hit_creature()
        self.assertModeRunning('creature_hunt')
        self.assertEqual(1, self.player().hunt_hp)
        self.assertTrue(self.player().score - before >= 20000)
        self.assertEqual([n for n in lit if n != hit], self.lit_lairs())

    def test_an_unlit_shot_doesnt_hit_it(self):
        self.start_hunt()
        unlit = [n for n in self.LAIR_CROSSHAIRS if n not in self.lit_lairs()]
        self.hit_lair(unlit[0])
        self.assertEqual(2, self.player().hunt_hp)

    def test_lit_crosshairs_pulse_red(self):
        self.start_hunt()
        light = self.machine.lights[self.LAIR_CROSSHAIRS[self.lit_lairs()[0]]]
        # the first pulse fades in from the quests' white crosshair below
        self.advance_time_and_run(.5)
        reds = []
        for _ in range(20):
            self.advance_time_and_run(.05)
            r, g, b = light.get_color().rgb
            self.assertEqual((0, 0), (g, b))
            reds.append(r)
        self.assertTrue(max(reds) > 200, reds)
        self.assertTrue(min(reds) < 80, reds)
        # in-between levels: a fade, not an on/off flash
        self.assertTrue(any(80 <= r <= 200 for r in reds), reds)

    def test_a_hit_adds_five_seconds(self):
        self.start_hunt()
        self.advance_time_and_run(20)
        left = self.machine.timers.hunt_timer.ticks
        self.hit_creature()
        self.assertTrue(self.machine.timers.hunt_timer.ticks >= left + 4)

    def test_killing_it_pays_the_bounty_and_steps_up(self):
        self.start_hunt()
        self.hit_creature()
        caps = self.player().caps_collected
        before = self.player().score
        self.hit_creature()
        self.assertModeNotRunning('creature_hunt')
        self.assertEqual(1, self.player().creatures_killed)
        self.assertEqual(1, self.player().hunt_level)
        # the hit (20,000) and the bounty (50,000), plus base scoring
        self.assertTrue(self.player().score - before >= 70000)
        self.assertTrue(self.player().caps_collected - caps >= 5)
        # the next one is a bloatfly
        self.spin(30)
        self.assertModeRunning('creature_hunt')
        self.assertEqual('BLOATFLY', self.player().hunt_creature)
        self.assertEqual(100000, self.player().hunt_bounty)

    def test_the_ladder_tops_out_at_deathclaws(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.player().hunt_level = 5
        self.spin(30)
        self.assertEqual('DEATHCLAW', self.player().hunt_creature)
        self.assertEqual(5, self.player().hunt_hp)
        for _ in range(5):
            self.hit_creature()
        self.assertModeNotRunning('creature_hunt')
        self.assertEqual(5, self.player().hunt_level)
        self.assertEqual(1, self.player().creatures_killed)

    VOICES = ('claw_death', 'claw_injured', 'voicy_objective_completed')

    def kill_voice(self, level):
        """Start a hunt at `level`, kill it, return the voices sent."""
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.player().hunt_level = level
        self.spin(30)
        with patch.object(BcpInterface, 'bcp_trigger') as trigger:
            while self.machine.modes.creature_hunt.active:
                self.hit_creature()
        sent = [c.kwargs['settings'] for c in trigger.call_args_list
                if c.kwargs.get('name') == 'sounds_play']
        return [n for settings in sent for n in settings
                if n in self.VOICES]

    def test_a_deathclaw_roars_when_wounded_and_has_its_own_kill(self):
        # 5 HP: four wounds, then the kill
        self.assertEqual(['claw_injured'] * 4 + ['claw_death'],
                         self.kill_voice(5))

    def test_other_creatures_get_objective_completed(self):
        # a bloatfly (2 HP): no roar on its wound
        self.assertEqual(['voicy_objective_completed'], self.kill_voice(1))

    def test_it_gets_away_when_time_runs_out(self):
        self.start_hunt()
        self.hit_creature()
        self.advance_time_and_run(46)
        self.assertModeNotRunning('creature_hunt')
        self.assertEqual(0, self.player().creatures_killed)
        self.assertEqual(0, self.player().hunt_level)
        # the same creature comes back
        self.spin(30)
        self.assertEqual('RADROACH', self.player().hunt_creature)
        self.assertEqual(2, self.player().hunt_hp)

    def test_spins_dont_count_during_a_hunt(self):
        self.start_hunt()
        self.spin(10)
        self.assertEqual(0, self.player().hunt_spins)

    def test_spins_dont_count_during_vats(self):
        self.start_game_and_plunge()
        self.machine.modes.vats.start()
        self.advance_time_and_run(.1)
        self.spin(30)
        self.assertEqual(0, self.player().hunt_spins)
        self.assertModeNotRunning('creature_hunt')

    def test_percepti_bobble_halves_the_spins(self):
        self.start_game_and_plunge()
        self.post_event('perk_percepti_bobble')
        self.advance_time_and_run(.1)
        self.spin(15)
        self.assertModeRunning('creature_hunt')

    def test_spin_progress_carries_to_the_next_ball(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.spin(20)
        self.drain_ball()
        self.advance_time_and_run(10)   # the caps from the spins lengthen the bonus
        self.assertEqual(2, self.player().ball)
        self.release_switch_and_run('s_shooter_lane', 1)
        self.post_event('skill_shot_over')
        self.advance_time_and_run(1)
        self.assertEqual(20, self.player().hunt_spins)
        self.spin(10)
        self.assertModeRunning('creature_hunt')

    def test_the_first_ten_seconds_save_the_ball_once(self):
        self.start_hunt()
        self.advance_time_and_run(5)
        self.drain_ball()
        self.advance_time_and_run(3)
        self.assertEqual(1, self.player().ball)
        self.assertModeRunning('creature_hunt')
        self.assertFalse(self.machine.ball_saves.hunt_ball_save.enabled)

    def test_the_hunt_save_is_used_before_a_stim_pack(self):
        self.start_hunt()
        self.machine.ball_saves.stim_pack.enable()
        self.drain_ball()
        self.advance_time_and_run(3)
        self.assertEqual(1, self.player().ball)
        self.assertTrue(self.machine.ball_saves.stim_pack.enabled)

    def test_the_hunt_save_ends_with_the_hunt(self):
        self.start_hunt()
        self.assertTrue(self.machine.ball_saves.hunt_ball_save.enabled)
        self.post_event('hunt_escaped')
        self.advance_time_and_run(.5)
        self.assertFalse(self.machine.ball_saves.hunt_ball_save.enabled)

    def test_hunt_ends_with_the_ball(self):
        self.start_hunt()
        self.advance_time_and_run(13)     # its ball save is over
        self.drain_ball()
        self.advance_time_and_run(10)   # the caps from the spins lengthen the bonus
        self.assertModeNotRunning('creature_hunt')

    def test_power_armor_doubles_the_hunt(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.player().armor_boost_ready = 1
        self.spin(30)
        self.assertEqual('HUNT', self.player().armor_boost)
