"""Tests Creature Hunt, started by the center spinner (modes/creature_hunt)."""

from tests.test_vault_multiball import BallHelpers


class TestCreatureHunt(BallHelpers):

    # each crosshair's hunt shot and a switch that hits it
    LAIRS = {
        'hunt_left_spinner': 's_lspinner',
        'hunt_left_ramp': 's_left_ramp',
        'hunt_center': 's_center_ramp',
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

    def lit_lairs(self):
        return [name for name in self.LAIRS
                if self.machine.shots[name].enabled] + \
            (['hunt_vault_lock']
             if self.machine.shots.hunt_vault_lock.enabled else [])

    def hit_creature(self):
        """Hit wherever the creature is now."""
        lit = self.lit_lairs()
        self.assertEqual(1, len(lit), lit)
        if lit[0] == 'hunt_vault_lock':
            self.post_event('balldevice_bd_lock_ball_entered')
        else:
            self.hit_and_release_switch(self.LAIRS[lit[0]])
        self.advance_time_and_run(.5)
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

    def test_the_creature_lurks_at_one_crosshair(self):
        self.start_hunt()
        self.assertEqual(1, len(self.lit_lairs()))

    def test_a_hit_wounds_it_and_it_flees(self):
        self.start_hunt()
        before = self.player().score
        first = self.hit_creature()
        self.assertModeRunning('creature_hunt')
        self.assertEqual(1, self.player().hunt_hp)
        self.assertTrue(self.player().score - before >= 20000)
        lit = self.lit_lairs()
        self.assertEqual(1, len(lit))
        self.assertNotEqual(first, lit[0])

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

    def test_hunt_ends_with_the_ball(self):
        self.start_hunt()
        self.drain_ball()
        self.advance_time_and_run(10)   # the caps from the spins lengthen the bonus
        self.assertModeNotRunning('creature_hunt')

    def test_power_armor_doubles_the_hunt(self):
        self.start_game_and_plunge()
        self.advance_time_and_run(15)
        self.player().armor_boost_ready = 1
        self.spin(30)
        self.assertEqual('HUNT', self.player().armor_boost)
