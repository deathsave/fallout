"""Ramp combos: different ramps, one after another."""

from modes.quests.code.crosshairs import CrosshairMode

# each ramp and its crosshair
RAMPS = {'left_ramp': 'cross2', 'center_ramp': 'cross4',
         'right_ramp': 'cross6'}

# seconds to reach the next ramp
WINDOW = 5.0
# the same ramp again this soon is the same ball (a switch closing twice)
BOUNCE = 1.0
# what a combo pays: this times its size, up to MAX_SIZE
VALUE = 25000
MAX_SIZE = 4

CYAN = '00DDFF'
# the ramps flash faster for the window's last seconds
HURRY = 1.5


class Combos(CrosshairMode):

    """Posts combo_awarded (size, value) for every ramp that adds to a chain.

    Sets the player variables combo_size and combo_value for the popup, and
    counts combos_made. While a chain is open, the ramps that would add to
    it flash cyan.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.scoring = True     # (tests turn it off to keep it out of the way)

    def mode_start(self, **kwargs):
        del kwargs
        self._reset()
        for ramp in RAMPS:
            self.add_mode_event_handler(ramp + '_hit', self._ramp, ramp=ramp)
        for multiball in self.machine.multiballs.keys():
            self.add_mode_event_handler(
                'multiball_{}_started'.format(multiball), self._reset)

    def _reset(self, **kwargs):
        del kwargs
        self._last = None           # (ramp, time) of the chain's latest ramp
        self._length = 0            # ramps in the chain
        self.delay.remove('combo_hurry')
        self.delay.remove('combo_over')
        self.clear_lights()

    def _light(self, style='flash'):
        """Flash the ramps that would add to the chain."""
        for ramp, cross in RAMPS.items():
            if ramp == self._last[0]:
                self.clear_light(cross)
            else:
                self.set_light(cross, CYAN, style)

    def _open_window(self):
        self._light()
        self.delay.reset(name='combo_hurry', ms=int((WINDOW - HURRY) * 1000),
                         callback=self._light, style='fast')
        self.delay.reset(name='combo_over', ms=int(WINDOW * 1000),
                         callback=self.clear_lights)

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
            self._open_window()
            return
        if last[0] == ramp:
            if now - last[1] < BOUNCE:
                self._last = last
            else:
                self._length = 1
                self._open_window()
            return
        self._length += 1
        self._open_window()
        size = min(self._length, MAX_SIZE)
        player = self.player
        player['combo_size'] = size
        player['combo_value'] = size * VALUE
        player['combos_made'] += 1
        player.add_with_kwargs('score', size * VALUE, source=self.name)
        self.machine.events.post('combo_awarded', size=size,
                                 value=size * VALUE)
