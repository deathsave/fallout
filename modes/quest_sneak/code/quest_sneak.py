"""Sneak Attack: the sneak value grows while you stay quiet."""

from modes.quests.code.crosshairs import CROSSHAIRS
from modes.quests.code.quest_base import Quest

START = 25000
# by noise level: name, crosshair colour, growth a second, critical
LEVELS = (
    ('[HIDDEN]', '3040FF', 3000, 3),
    ('[CAUTION]', 'FFCC00', 1000, 2),
    ('[DANGER]', 'FF0000', 0, 1),
)
NOISE_CUT = 10      # each noise takes this % off the value
QUIET = 5           # seconds without noise to drop back a level
NOISE_GAP = 0.5     # a sling or target firing again this soon is the same noise

# the switches that make noise
NOISE = ('s_left_sling', 's_right_sling', 's_stand_up1', 's_stand_up2',
         's_stand_up3', 's_l_stand', 's_3b1', 's_3b2', 's_3b3', 's_v', 's_a',
         's_t', 's_s')


class SneakAttack(Quest):

    """Every crosshair lights, coloured by how hidden you are.

    The value grows each second: fastest while [HIDDEN], slower at
    [CAUTION], not at all at [DANGER]. Slingshots, stand-ups and drop
    targets are noise: each one steps you up a level and cuts the value;
    QUIET seconds of quiet step you back down. Any crosshair collects
    it as a sneak critical: x3 hidden, x2 caution, x1 danger. The clock
    running out means you were found: nothing.
    """

    KEY = 'sneak'
    TITLE = 'SNEAK ATTACK'
    COLOR = '3040FF'
    TIME = 30

    def begin(self):
        self.value = START
        self.level = 0
        self.quiet = 0
        self.last_noise = None
        for switch in NOISE:
            self.add_mode_event_handler(switch + '_active', self._noise)
        self._light()

    def _light(self):
        name, color, _, critical = LEVELS[self.level]
        for cross in CROSSHAIRS:
            self.set_light(cross, color, 'pulse' if self.level else 'solid')
        self.show(name, 'CRITICAL x{}  {:,}'.format(
            critical, self.value * critical))

    def _noise(self, **kwargs):
        del kwargs
        now = self.machine.clock.get_time()
        if self.last_noise is not None and now - self.last_noise < NOISE_GAP:
            return
        self.last_noise = now
        self.quiet = 0
        self.value -= self.value * NOISE_CUT // 100
        if self.level < len(LEVELS) - 1:
            self.level += 1
            self.message(LEVELS[self.level][0])
            self.machine.events.post('quest_sneak_noise', level=self.level)
        self._light()

    def tick(self):
        self.value += LEVELS[self.level][2]
        self.quiet += 1
        if self.level and self.quiet >= QUIET:
            self.level -= 1
            self.quiet = 0
            self.message(LEVELS[self.level][0])
        self._light()

    def crosshair_hit(self, cross):
        critical = LEVELS[self.level][3]
        self.burst(cross, LEVELS[self.level][1])
        self.complete(self.value * critical,
                      result='SNEAK ATTACK CRITICAL x{}'.format(critical))

    def time_up(self):
        self.fail('DETECTED')
