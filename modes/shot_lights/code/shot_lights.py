"""Flashes a shot's colours in turn when it has several things to collect."""

from mpf.core.mode import Mode
from mpf.core.rgb_color import RGBColor

from modes.quests.code.crosshairs import CROSSHAIRS, CrosshairMode

# one step; each colour shows for ON_STEPS, then the insert is dark for one
STEP_MS = 100
ON_STEPS = 3

# modes whose targets are shots: (mode, the start of its shots' names,
# colour). A target counts while its shot is enabled and "lit".
SHOT_MODES = (
    ('vats', 'vats_', 'FFAA00'),
    ('deathclaw', 'alpha_', 'FF0000'),
    ('creature_hunt', 'hunt_', 'FF0000'),
    ('vault_evacuation', 'evac_', '00FF00'),
    ('radstorm', 'radstorm_', 'AAFF00'),
    ('skill_shot', 'skill_', '9933FF'),
)
# the rest of those shots' names
SHOT_CROSSHAIRS = {
    'left_spinner': 'cross1',
    'left_ramp': 'cross2',
    'vault_lock': 'cross3',
    'vault': 'cross3',
    'center_ramp': 'cross4',
    'center': 'cross4',
    'scoop': 'cross5',
    'right_ramp': 'cross6',
    'right_spinner': 'cross7',
}
# shots in a different colour from the rest of their mode
SHOT_COLORS = {'evac_vault': 'FFFF00'}

JACKPOT_ORANGE = 'FF6600'
JACKPOT_BUILD = '00D5FF'
JACKPOT_SUPER = 'FF00FF'
ROACH_GREEN = '60FF20'

# two colours closer than this (in RGB) look alike on the playfield: the
# lower mode's shows as the first of SPARES that doesn't
ALIKE = 110
SPARES = ('9933FF', 'FFFFFF', '00DDFF')

# above the light it replaces, below that mode's hit effects (+40 and up)
ABOVE = 10
KEY = 'shot_lights'


def alike(color, other):
    a, b = RGBColor(color).rgb, RGBColor(other).rgb
    return sum((x - y) ** 2 for x, y in zip(a, b)) < ALIKE ** 2


def distinct(colors):
    """The colours, with any that looks like an earlier one swapped."""
    shown = []
    for color in colors:
        for choice in (color,) + SPARES:
            if not any(alike(choice, other) for other in shown):
                shown.append(choice)
                break
    return shown


class ShotLights(Mode):

    """Every STEP_MS, looks up what each crosshair's shot would collect.

    claims() is that list: what the quests, combos and wizard modes have
    lit (any CrosshairMode), the other modes' lit shots, the mutation
    jackpots and the Roach Motel. A crosshair with two or more gets their
    colours in turn, straight on the light; the rest are left alone.
    """

    def mode_start(self, **kwargs):
        del kwargs
        self._step = 0
        self._shown = {}            # crosshair -> (colour, priority)
        self._shots = []            # (mode, shot, crosshair, colour)
        for name, prefix, color in SHOT_MODES:
            for shot in self.machine.shots.values():
                cross = SHOT_CROSSHAIRS.get(shot.name[len(prefix):])
                if shot.name.startswith(prefix) and cross:
                    self._shots.append(
                        (self.machine.modes[name], shot, cross,
                         SHOT_COLORS.get(shot.name, color)))
        self._crosshair_modes = [
            mode for mode in self.machine.modes.values()
            if isinstance(mode, CrosshairMode)]
        self._update()

    def claims(self):
        """What there is to collect: crosshair -> [(priority, colour)].

        Highest priority first, which is the order the colours show in.
        """
        found = {cross: [] for cross in CROSSHAIRS}
        for mode in self._crosshair_modes:
            if mode.active:
                for cross, color in mode.collectable_lights():
                    found[cross].append((mode.priority, color))
        for mode, shot, cross, color in self._shots:
            if mode.active and shot.enabled and shot.state_name == 'lit':
                found[cross].append((mode.priority, color))
        mutation = self.machine.modes['mutation_jackpot']
        if mutation.active:
            found['cross7'].append((mutation.priority, JACKPOT_BUILD))
            if self.player['mutation_jackpot'] > 0:
                for cross in ('cross2', 'cross4', 'cross6'):
                    found[cross].append((mutation.priority, JACKPOT_ORANGE))
            if self.machine.shots['mutation_super'].enabled:
                found['cross5'].append((mutation.priority, JACKPOT_SUPER))
        roaches = self.machine.modes['roaches']
        if roaches.active and roaches.ready:
            found['cross5'].append((roaches.priority, ROACH_GREEN))
        for claims in found.values():
            claims.sort(key=lambda claim: -claim[0])
        return found

    def _update(self):
        turn, step = divmod(self._step, ON_STEPS + 1)
        for cross, claims in self.claims().items():
            if len(claims) < 2:
                self._show(cross, None)
                continue
            colors = distinct([color for _, color in claims])
            color = colors[turn % len(colors)] if step < ON_STEPS else 'off'
            self._show(cross, (color, claims[0][0] + ABOVE))
        self._step += 1
        self.delay.add(STEP_MS, self._update, name='shot_lights')

    def _show(self, cross, wanted):
        shown = self._shown.get(cross)
        if shown == wanted:
            return
        light = self.machine.lights[cross]
        # a light won't take a lower priority on the same key
        if shown and (not wanted or wanted[1] < shown[1]):
            light.remove_from_stack_by_key(KEY, fade_ms=0)
        if wanted:
            light.color(wanted[0], fade_ms=0, priority=wanted[1], key=KEY)
            self._shown[cross] = wanted
        else:
            self._shown.pop(cross, None)

    def mode_stop(self, **kwargs):
        del kwargs
        for cross in list(self._shown):
            self._show(cross, None)
