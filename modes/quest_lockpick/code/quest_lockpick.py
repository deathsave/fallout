"""Lockpick: hit the crosshair the pin is on as it sweeps back and forth."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

TURNS = 3           # tumbler turns to open the lock
PINS = 3            # bobby pins: a miss breaks one
HOP_MS = 1200       # the sweep's first speed, a shot per HOP_MS
HOP_STEP_MS = 250   # each turn sweeps this much faster
HOP_MIN_MS = 500
GRACE = 0.3         # seconds after a hop the shot it left still counts
TURN_VALUE = 50000  # a turn pays TURN_VALUE x the turn number
OPEN = 200000       # opening it pays OPEN + PIN_VALUE per pin left
PIN_VALUE = 50000


class Lockpick(Quest):

    """One crosshair, the pin, sweeps along the seven and bounces at the ends.

    Hitting it turns the tumbler (and the sweep speeds up); TURNS turns
    open the lock. Hitting any other crosshair breaks a bobby pin; the last
    pin breaking, or the clock, jams the lock.
    """

    KEY = 'lockpick'
    TITLE = 'LOCKPICK'
    COLOR = 'FFE000'
    TIME = 45

    def begin(self):
        self.turns = 0
        self.pins = PINS
        self.hop_ms = HOP_MS
        self.pos = random.randrange(len(CROSSHAIRS))
        self.step = random.choice((-1, 1))
        self.left = None            # (index, time) of the shot it just left
        self._light()
        self._show()
        self.delay.add(self.hop_ms, self._hop, name='lockpick_hop')

    def _light(self):
        self.clear_lights()
        self.set_light(CROSSHAIRS[self.pos], self.COLOR, 'solid')

    def _show(self):
        self.show('TUMBLER {}/{}'.format(self.turns, TURNS),
                  'PINS ' + ' '.join('|' * self.pins))

    def _hop(self):
        if not 0 <= self.pos + self.step < len(CROSSHAIRS):
            self.step = -self.step
        self.left = (self.pos, self.machine.clock.get_time())
        self.pos += self.step
        self._light()
        self.delay.add(self.hop_ms, self._hop, name='lockpick_hop')

    def _on_pin(self, index):
        if index == self.pos:
            return True
        if self.left:
            left, at = self.left
            return (index == left
                    and self.machine.clock.get_time() - at <= GRACE)
        return False

    def crosshair_hit(self, cross):
        index = CROSSHAIRS.index(cross)
        if self._on_pin(index):
            self.burst(cross, self.COLOR)
            self.turns += 1
            self.left = None
            self.score(TURN_VALUE * self.turns)
            if self.turns >= TURNS:
                self.complete(OPEN + PIN_VALUE * self.pins,
                              result='LOCK OPENED')
                return
            self.message('TUMBLER TURNS')
            self.machine.events.post('quest_lockpick_turn')
            self.hop_ms = max(HOP_MIN_MS, self.hop_ms - HOP_STEP_MS)
            self.delay.remove('lockpick_hop')
            self.delay.add(self.hop_ms, self._hop, name='lockpick_hop')
        else:
            self.pins -= 1
            self.machine.events.post('quest_lockpick_broke')
            if self.pins <= 0:
                self.fail('LOCK JAMMED')
                return
            self.message('BOBBY PIN BROKE')
        self._show()

    def time_up(self):
        self.fail('LOCK JAMMED')
