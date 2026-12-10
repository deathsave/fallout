"""Terminal Hack: find the password crosshair from its likeness."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

WORDS = 5           # crosshairs lit as candidate passwords
ATTEMPTS = 4
BASE = 100000       # the password pays BASE + PER_ATTEMPT per attempt left
PER_ATTEMPT = 50000


class TerminalHack(Quest):

    """WORDS crosshairs light green; one of them is the password.

    A wrong one goes out, costs an attempt and shows LIKENESS n/7: 7 less
    how many shots it is from the password (6/7 is right next to it).
    The password pays more the fewer attempts it took. No attempts left,
    or the clock running out, locks the terminal.
    """

    KEY = 'hack'
    TITLE = 'TERMINAL HACK'
    COLOR = '00FF40'
    TIME = 40

    def begin(self):
        self.words = random.sample(CROSSHAIRS, WORDS)
        self.password = random.choice(self.words)
        self.attempts = ATTEMPTS
        for cross in self.words:
            self.set_light(cross, self.COLOR)
        self._show()

    def value(self):
        return BASE + PER_ATTEMPT * self.attempts

    def _show(self):
        self.show('ATTEMPTS ' + ' '.join('|' * self.attempts),
                  'PASSWORD {:,}'.format(self.value()))

    def crosshair_hit(self, cross):
        if cross not in self.words:
            return
        self.burst(cross, self.COLOR)
        if cross == self.password:
            self.complete(self.value(), result='ACCESS GRANTED')
            return
        self.words.remove(cross)
        self.clear_light(cross)
        self.attempts -= 1
        distance = abs(CROSSHAIRS.index(cross)
                       - CROSSHAIRS.index(self.password))
        self.message('LIKENESS {}/7'.format(7 - distance))
        self.machine.events.post('quest_hack_wrong')
        if self.attempts == 0:
            self.fail('TERMINAL LOCKED')
            return
        self._show()

    def time_up(self):
        self.fail('TERMINAL LOCKED')
