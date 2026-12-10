"""Water Chip: pick the chip up at one crosshair, deliver it to the vault."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

VAULT = 'cross3'
DELIVERIES = 3
DELIVERY_VALUE = 75000   # a delivery pays DELIVERY_VALUE x its number
DELIVERY_TIME = 15       # seconds each delivery adds to the clock
DONE = 150000            # all DELIVERIES made


class WaterChip(Quest):

    """A pickup crosshair flashes; hit it and the vault lock flashes.

    Deliver to the vault and a new pickup lights somewhere else. Each
    delivery pays more and adds time; DELIVERIES of them complete it.
    The clock running out ends it (deliveries made stay paid).
    """

    KEY = 'water_chip'
    TITLE = 'WATER CHIP'
    COLOR = '00FFEE'
    TIME = 40

    def begin(self):
        self.delivered = 0
        self.pickup = None
        self.carrying = False
        self._new_pickup()

    def _new_pickup(self):
        choices = [c for c in CROSSHAIRS if c not in (VAULT, self.pickup)]
        self.pickup = random.choice(choices)
        self.carrying = False
        self.clear_lights()
        self.set_light(self.pickup, self.COLOR, 'flash')
        self._show()

    def _show(self):
        self.show('CHIPS {}/{}'.format(self.delivered, DELIVERIES),
                  'DELIVER TO THE VAULT' if self.carrying
                  else 'FIND THE WATER CHIP')

    def crosshair_hit(self, cross):
        if not self.carrying and cross == self.pickup:
            self.burst(cross, self.COLOR)
            self.carrying = True
            self.clear_lights()
            self.set_light(VAULT, self.COLOR, 'fast')
            self.message('WATER CHIP FOUND')
            self.machine.events.post('quest_water_chip_found')
            self._show()
        elif self.carrying and cross == VAULT:
            self.burst(cross, self.COLOR)
            self.delivered += 1
            self.score(DELIVERY_VALUE * self.delivered)
            if self.delivered >= DELIVERIES:
                self.complete(DONE, result='THE VAULT IS SAVED')
                return
            self.add_time(DELIVERY_TIME)
            self.message('CHIP DELIVERED')
            self.machine.events.post('quest_water_chip_delivered')
            self._new_pickup()

    def time_up(self):
        self.fail('THE VAULT RUNS DRY')
