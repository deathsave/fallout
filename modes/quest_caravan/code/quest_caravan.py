"""Caravan Run: shoot the route's legs in order."""

from modes.quests.code.crosshairs import CROSSHAIRS, SHOT_NAMES
from modes.quests.code.quest_base import Quest

LEGS = 5            # crosshairs in the route
LEG_VALUE = 20000   # a leg pays LEG_VALUE x its number
ARRIVE = 100000     # finishing the route
ARRIVE_CAPS = 25


class CaravanRun(Quest):

    """The route is LEGS crosshairs side by side, from one end inward.

    It starts at the left end one time and the right end the next
    (quest_caravan_dir). The next leg flashes and the rest of the route
    shows solid; only the next leg counts. Finishing the route pays
    points and caps; the clock running out loses the caravan (the legs
    already paid stay paid).
    """

    KEY = 'caravan'
    TITLE = 'CARAVAN RUN'
    COLOR = 'FF9900'
    TIME = 45

    def begin(self):
        route = list(CROSSHAIRS[:LEGS])
        if self.player['quest_caravan_dir']:
            route = list(reversed(CROSSHAIRS))[:LEGS]
        self.player['quest_caravan_dir'] = 1 - self.player['quest_caravan_dir']
        self.route = route
        self.leg = 0
        self._light()

    def _light(self):
        self.clear_lights()
        for i, cross in enumerate(self.route[self.leg:]):
            self.set_light(cross, self.COLOR, 'fast' if i == 0 else 'solid',
                           collect=i == 0)
        self.show('LEG {}/{}'.format(self.leg + 1, LEGS),
                  'NEXT: ' + SHOT_NAMES[self.route[self.leg]])

    def crosshair_hit(self, cross):
        if cross != self.route[self.leg]:
            return
        self.burst(cross, self.COLOR)
        self.leg += 1
        self.score(LEG_VALUE * self.leg)
        if self.leg >= LEGS:
            self.complete(ARRIVE, caps=ARRIVE_CAPS, result='CARAVAN ARRIVED')
            return
        self.machine.events.post('quest_caravan_leg', leg=self.leg)
        self._light()

    def time_up(self):
        self.fail('CARAVAN LOST')
