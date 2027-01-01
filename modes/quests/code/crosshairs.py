"""Crosshair hits and lights for the quest modes (modes/quests, modes/quest_*).

The seven crosshair inserts, left to right (see the map in
config/common.yaml), and what hits each one. The center crosshair is the
center ramp only, as in VATS. A spinner registers many hits per pass, so
a crosshair counts once and then ignores itself for PASS_GAP seconds.
"""

from mpf.core.mode import Mode

CROSSHAIRS = ('cross1', 'cross2', 'cross3', 'cross4', 'cross5', 'cross6',
              'cross7')

SHOT_NAMES = {
    'cross1': 'LEFT SPINNER',
    'cross2': 'LEFT RAMP',
    'cross3': 'VAULT',
    'cross4': 'CENTER RAMP',
    'cross5': 'SCOOP',
    'cross6': 'RIGHT RAMP',
    'cross7': 'RIGHT SPINNER',
}

HIT_EVENTS = {
    'cross1': 's_lspinner_active',
    'cross2': 's_left_ramp_active',
    'cross3': 'balldevice_bd_lock_ball_entered',
    'cross4': 's_center_ramp_active',
    'cross5': 's_scoop_active',
    'cross6': 's_right_ramp_active',
    'cross7': 's_rspinner_active',
}

PASS_GAP = 0.5

# light styles: shows/quest_<style>.yaml, each taking crosshair and color
STYLES = ('solid', 'pulse', 'flash', 'fast')


class CrosshairMode(Mode):

    """A mode that reacts to crosshair hits and lights crosshairs.

    Subclasses call watch_crosshairs() in mode_start and get
    crosshair_hit(cross) once per hit. set_light() / clear_light() run a
    quest_<style> show on a crosshair; every light this mode set goes out
    when it stops. modes/shot_lights reads collectable_lights() to flash a
    shot's colours in turn when other modes want it too.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lights = {}       # light -> (show, colour, style, collect)

    def watch_crosshairs(self):
        self._last_hit = {}
        for cross, event in HIT_EVENTS.items():
            self.add_mode_event_handler(event, self._crosshair_event,
                                        cross=cross)

    def _crosshair_event(self, cross, **kwargs):
        del kwargs
        now = self.machine.clock.get_time()
        last = self._last_hit.get(cross)
        self._last_hit[cross] = now
        if last is not None and now - last < PASS_GAP:
            return
        self.crosshair_hit(cross)

    def crosshair_hit(self, cross):
        """Called once per crosshair hit."""

    def set_light(self, light, color, style='solid', priority=1,
                  collect=True):
        """Light a crosshair (or any light) in a colour and style.

        collect=False for a light that's only there to look at: hitting it
        does nothing (yet).
        """
        current = self._lights.get(light)
        if current and current[1:] == (color, style, collect):
            return
        self.clear_light(light)
        show = self.machine.shows['quest_' + style].play(
            priority=self.priority + priority, loops=-1,
            show_tokens={'crosshair': light, 'color': color})
        self._lights[light] = (show, color, style, collect)

    def collectable_lights(self):
        """The (crosshair, colour) of every lit crosshair worth hitting."""
        return [(light, color) for light, (_, color, _, collect)
                in self._lights.items() if collect and light in CROSSHAIRS]

    def clear_light(self, light):
        current = self._lights.pop(light, None)
        if current:
            current[0].stop()

    def clear_lights(self):
        for light in list(self._lights):
            self.clear_light(light)

    def burst(self, cross, color):
        """The shared hit burst on one crosshair (shows/hit_burst.yaml)."""
        self.machine.shows['hit_burst'].play(
            priority=self.priority + 50, loops=0,
            show_tokens={'crosshair': cross, 'color': color})

    def mode_stop(self, **kwargs):
        del kwargs
        self.clear_lights()
