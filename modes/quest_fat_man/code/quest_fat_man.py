"""Fat Man: charge a mini-nuke on the spinners, then one shot at the target."""

import random

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

CHARGE_TIME = 15    # seconds of charging
FIRE_TIME = 15      # seconds to hit the target
START_YIELD = 100000
SPIN_YIELD = 2500   # each spinner spin while charging
MISFIRE = 25        # % of the yield a wrong crosshair pays

SPINNERS = ('s_lspinner', 's_cspinner', 's_rspinner')
# lit while charging: the side spinners, and the center (over its spinner)
CHARGE_LIGHTS = ('cross1', 'cross4', 'cross7')


class FatMan(Quest):

    """CHARGE_TIME seconds of spinner spins build the yield, then FIRE.

    One crosshair flashes as the target: hitting it pays the whole yield.
    Hitting any other crosshair fires early, for MISFIRE % of it. Missing
    the FIRE_TIME window and the nuke fizzles: nothing.
    """

    KEY = 'fat_man'
    TITLE = 'FAT MAN'
    COLOR = 'FF4400'
    TIME = CHARGE_TIME

    def begin(self):
        self.firing = False
        self.target = None
        self.yield_ = START_YIELD
        for switch in SPINNERS:
            self.add_mode_event_handler(switch + '_active', self._spin)
        for cross in CHARGE_LIGHTS:
            self.set_light(cross, self.COLOR, 'pulse')
        self._show()

    def _show(self):
        if self.firing:
            self.show('FIRE!', 'YIELD {:,}'.format(self.yield_))
        else:
            self.show('CHARGING', 'YIELD {:,}'.format(self.yield_))

    def _spin(self, **kwargs):
        del kwargs
        if not self.firing:
            self.yield_ += SPIN_YIELD
            self._show()

    def time_up(self):
        if self.firing:
            self.fail('NUKE FIZZLED')
            return
        self.firing = True
        self.target = random.choice(CROSSHAIRS)
        self.clear_lights()
        self.set_light(self.target, self.COLOR, 'fast')
        self.add_time(FIRE_TIME)
        self.player['quest_image'] = 'mini_nuke'
        self.message('NUKE ARMED')
        self.machine.events.post('quest_fat_man_armed')
        self._show()

    def crosshair_hit(self, cross):
        if not self.firing:
            return
        self.burst(cross, self.COLOR)
        if cross == self.target:
            self.complete(self.yield_, result='DIRECT HIT')
        else:
            self.fail('MISFIRE', award=self.yield_ * MISFIRE // 100)
