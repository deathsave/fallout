"""The Mysterious Stranger: a rare surprise that triples a shot."""

import random

from mpf.core.mode import Mode

# the shots he can turn up on: the three ramps and the scoop
SWITCHES = ('s_left_ramp', 's_center_ramp', 's_right_ramp', 's_scoop')

# the chance on each of those shots
CHANCE = 0.05
# seconds after he's been before he can turn up again
COOLDOWN = 60
# ms to let the shot's own scoring land before he adds to it
SETTLE_MS = 300
# he never pays less than this
MINIMUM = 100000
# modes he stays away from
WIZARD_MODES = ('great_war', 'hoover_dam')


class Stranger(Mode):

    """On a ramp or the scoop, a CHANCE that the Stranger appears.

    The switch handler runs as the switch closes, before any of the
    shot's scoring (that's all done by event handlers, which come after),
    so the score then is the score before the shot. SETTLE_MS later he
    pays twice what the shot scored on top of it, so the shot is worth
    triple, and never less than MINIMUM. Then stranger_appeared is posted
    (value: what he paid) for the popup, the sound and the lights.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._last = None       # machine time he last turned up
        self.chance = CHANCE    # (tests set 0 to keep him out of the way)

    def mode_start(self, **kwargs):
        del kwargs
        for switch in SWITCHES:
            self.machine.switch_controller.add_switch_handler(
                switch, self._shot, state=1)

    def mode_stop(self, **kwargs):
        del kwargs
        for switch in SWITCHES:
            self.machine.switch_controller.remove_switch_handler(
                switch, self._shot, state=1)
        self.delay.clear()

    def _shot(self, **kwargs):
        del kwargs
        if any(self.machine.modes[mode].active for mode in WIZARD_MODES):
            return
        now = self.machine.clock.get_time()
        if self._last is not None and now - self._last < COOLDOWN:
            return
        if random.random() >= self.chance:
            return
        self._last = now
        self.delay.add(ms=SETTLE_MS, callback=self._pay,
                       before=self.player['score'])

    def _pay(self, before):
        player = self.player
        if player is None:
            return
        shot = max(0, player['score'] - before)
        value = max(2 * shot, MINIMUM)
        player['stranger_value'] = value
        player['strangers_met'] += 1
        player.add_with_kwargs('score', value, source=self.name)
        self.machine.events.post('stranger_appeared', value=value)
