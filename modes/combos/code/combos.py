"""Ramp combos: different ramps, one after another."""

from mpf.core.mode import Mode

RAMPS = ('left_ramp', 'center_ramp', 'right_ramp')

# seconds to reach the next ramp
WINDOW = 5.0
# the same ramp again this soon is the same ball (a switch closing twice)
BOUNCE = 1.0
# what a combo pays: this times its size, up to MAX_SIZE
VALUE = 25000
MAX_SIZE = 4


class Combos(Mode):

    """Posts combo_awarded (size, value) for every ramp that adds to a chain.

    Sets the player variables combo_size and combo_value for the popup, and
    counts combos_made.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.scoring = True     # (tests turn it off to keep it out of the way)

    def mode_start(self, **kwargs):
        del kwargs
        self._reset()
        for ramp in RAMPS:
            self.add_mode_event_handler(ramp + '_hit', self._ramp, ramp=ramp)

    def _reset(self):
        self._last = None           # (ramp, time) of the chain's latest ramp
        self._length = 0            # ramps in the chain

    def _ramp(self, ramp, **kwargs):
        del kwargs
        game = self.machine.game
        if not self.scoring or not game or game.balls_in_play != 1:
            self._reset()
            return
        now = self.machine.clock.get_time()
        last, self._last = self._last, (ramp, now)
        if last is None or now - last[1] > WINDOW:
            self._length = 1
            return
        if last[0] == ramp:
            if now - last[1] < BOUNCE:
                self._last = last
            else:
                self._length = 1
            return
        self._length += 1
        size = min(self._length, MAX_SIZE)
        player = self.player
        player['combo_size'] = size
        player['combo_value'] = size * VALUE
        player['combos_made'] += 1
        player.add_with_kwargs('score', size * VALUE, source=self.name)
        self.machine.events.post('combo_awarded', size=size,
                                 value=size * VALUE)
