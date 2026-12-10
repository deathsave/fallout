"""Settlement Defense: stop each attack before its fuse runs out."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS, SHOT_NAMES
from modes.quests.code.quest_base import Quest

ATTACKS = 6
TO_WIN = 4          # attacks stopped to save the settlement
FUSE = 10           # seconds an attack lasts
HURRY = 4           # seconds left when its crosshair starts flashing fast
SPAWN_EVERY = 5     # seconds between new attacks
MAX_AT_ONCE = 2
DEFEND_VALUE = 40000
SAVED = 150000


class SettlementDefense(Quest):

    """ATTACKS attacks come in on single crosshairs, up to two at a time.

    Each has its own FUSE second fuse: its crosshair flashes, faster as
    the fuse runs down. Hit it to stop the attack; let the fuse run out
    and the settlement takes the damage. Once every attack is over,
    TO_WIN or more stopped saves the settlement. No overall clock: the
    HUD's time is the shortest fuse.
    """

    KEY = 'settlement'
    TITLE = 'SETTLEMENT DEFENSE'
    COLOR = 'FF00AA'
    TIME = None

    def begin(self):
        self.fuses = {}         # crosshair -> seconds left
        self.spawned = 0
        self.stopped = 0
        self.lost = 0
        self.since_spawn = 0
        self._spawn()

    def _spawn(self):
        free = [c for c in CROSSHAIRS if c not in self.fuses]
        cross = random.choice(free)
        self.fuses[cross] = FUSE
        self.spawned += 1
        self.since_spawn = 0
        self.set_light(cross, self.COLOR, 'flash')
        self.message('ATTACK AT THE ' + SHOT_NAMES[cross])
        self.machine.events.post('quest_settlement_attack')
        self._show()

    def _show(self):
        self.show('ATTACK {}/{}'.format(min(self.spawned, ATTACKS), ATTACKS),
                  'STOPPED {}  LOST {}'.format(self.stopped, self.lost))
        self.player['quest_time'] = min(self.fuses.values(), default=0)

    def crosshair_hit(self, cross):
        if cross not in self.fuses:
            return
        self.burst(cross, self.COLOR)
        del self.fuses[cross]
        self.clear_light(cross)
        self.stopped += 1
        self.score(DEFEND_VALUE)
        self.machine.events.post('quest_settlement_defended')
        self._next()

    def tick(self):
        for cross in list(self.fuses):
            self.fuses[cross] -= 1
            if self.fuses[cross] <= 0:
                del self.fuses[cross]
                self.clear_light(cross)
                self.lost += 1
                self.message('THE SETTLEMENT IS HIT')
                self.machine.events.post('quest_settlement_hit')
            elif self.fuses[cross] <= HURRY:
                self.set_light(cross, self.COLOR, 'fast')
        self.since_spawn += 1
        if (self.since_spawn >= SPAWN_EVERY and self.spawned < ATTACKS
                and len(self.fuses) < MAX_AT_ONCE):
            self._spawn()
        self._next()

    def _next(self):
        """End it once every attack is over; never leave nothing to shoot."""
        if not self.fuses:
            if self.spawned >= ATTACKS:
                if self.stopped >= TO_WIN:
                    self.complete(SAVED, result='SETTLEMENT SAVED')
                else:
                    self.fail('SETTLEMENT RAIDED')
                return
            self._spawn()
            return
        self._show()
