"""Feral Ghoul Horde: put them all down before they get back up."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

GHOUL_VALUE = 30000
CLEARED = 250000
RISE_EVERY = 8      # seconds between ghouls getting back up


class GhoulHorde(Quest):

    """All seven crosshairs light: a ghoul on each.

    A lit crosshair puts its ghoul down (it goes out). Every RISE_EVERY
    seconds one of the downed ghouls gets back up and its crosshair
    relights. All seven down at once clears the horde; the clock running
    out means you're overrun (the ghouls already put down stay paid).
    """

    KEY = 'ghouls'
    TITLE = 'FERAL GHOUL HORDE'
    COLOR = 'B0FF40'
    TIME = 45

    def begin(self):
        self.up = set(CROSSHAIRS)
        self.since_rise = 0
        for cross in CROSSHAIRS:
            self.set_light(cross, self.COLOR, 'pulse')
        self._show()

    def _show(self):
        self.show('GHOULS {}'.format(len(self.up)),
                  'CLEAR THEM ALL {:,}'.format(CLEARED))

    def crosshair_hit(self, cross):
        if cross not in self.up:
            return
        self.burst(cross, self.COLOR)
        self.up.remove(cross)
        self.clear_light(cross)
        self.score(GHOUL_VALUE)
        if not self.up:
            self.complete(CLEARED, result='HORDE CLEARED')
            return
        self.machine.events.post('quest_ghoul_down')
        self._show()

    def tick(self):
        self.since_rise += 1
        if self.since_rise < RISE_EVERY:
            return
        self.since_rise = 0
        down = [c for c in CROSSHAIRS if c not in self.up]
        if down:
            cross = random.choice(down)
            self.up.add(cross)
            self.set_light(cross, self.COLOR, 'pulse')
            self.message('A GHOUL GETS BACK UP')
            self.machine.events.post('quest_ghoul_rises')
            self._show()

    def time_up(self):
        self.fail('OVERRUN')
