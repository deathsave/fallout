"""Lights the creature's shots: a random set, one per HP, for the whole hunt."""

import random

from mpf.core.mode import Mode

# the crosshair shots the creature can be at (not the center ramp)
LAIRS = ('hunt_left_spinner', 'hunt_left_ramp', 'hunt_vault_lock',
         'hunt_scoop', 'hunt_right_ramp', 'hunt_right_spinner')


class CreatureHunt(Mode):

    """Lights hunt_hp_max of the six shots at random when the hunt starts.

    MPF calls mode_start once mode_creature_hunt_started has been handled,
    so the creature's HP (variable_player) is set by then. The shots stay
    where they are; each one goes out when it's hit (its own
    disable_events).
    """

    def mode_start(self, **kwargs):
        del kwargs
        count = min(self.player['hunt_hp_max'], len(LAIRS))
        for name in random.sample(LAIRS, count):
            self.machine.shots[name].enable()
