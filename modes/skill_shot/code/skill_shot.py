"""Skill shot: switches that mustn't count as the first shot are muted."""

from mpf.core.mode import Mode

SPINNER = 's_lspinner'
HELD = 's_left_flipper'
MUTE_SOURCE = 'skill_shot'

SPINNERS = ('s_lspinner', 's_rspinner')
SLINGS = ('s_left_sling', 's_right_sling')
# the crosshairs on the spinners (see config/skill_shot.yaml)
SPINNER_TARGETS = ('skill_light_cross1', 'skill_light_cross7')
TARGETS = tuple('skill_light_cross%d' % n for n in range(1, 8))
OFF_TARGET_SOURCE = 'skill_shot_off_target'
SLING_SOURCE = 'skill_shot_slings'


class SkillShot(Mode):

    """While the skill shot runs (from the start of the ball until it's
    made, missed or timed out) some switches count for nothing. They're
    muted (MPF's switch mute, as ball search uses): their state is still
    tracked, but no handler or event sees their hits, so they score
    nothing, collect no caps, make no loops, add no hunt spins and don't
    end the skill shot. The slings still kick (that's the hardware rule).

    - the slings, always;
    - both spinners, while the crosshair is on any shot but a spinner;
    - the left spinner, while the left flipper button is held.

    Everything else is in config/skill_shot.yaml.
    """

    def mode_start(self, **kwargs):
        del kwargs
        switches = self.machine.switch_controller
        # switch handlers, not events: the mute is in place before the
        # spinner's next hit is processed
        switches.add_switch_handler(HELD, self._held, state=1)
        switches.add_switch_handler(HELD, self._let_go, state=0)
        if self.machine.switches[HELD].state:
            self._held()
        for sling in SLINGS:
            self.machine.switches[sling].mute(SLING_SOURCE)
        for event in TARGETS:
            self.add_mode_event_handler(event, self._aimed, target=event)

    def mode_stop(self, **kwargs):
        del kwargs
        switches = self.machine.switch_controller
        switches.remove_switch_handler(HELD, self._held, state=1)
        switches.remove_switch_handler(HELD, self._let_go, state=0)
        self._let_go()
        for sling in SLINGS:
            self.machine.switches[sling].unmute(SLING_SOURCE)
        for spinner in SPINNERS:
            self.machine.switches[spinner].unmute(OFF_TARGET_SOURCE)

    def _aimed(self, target, **kwargs):
        del kwargs
        for spinner in SPINNERS:
            if target in SPINNER_TARGETS:
                self.machine.switches[spinner].unmute(OFF_TARGET_SOURCE)
            else:
                self.machine.switches[spinner].mute(OFF_TARGET_SOURCE)

    def _held(self):
        self.machine.switches[SPINNER].mute(MUTE_SOURCE)

    def _let_go(self):
        self.machine.switches[SPINNER].unmute(MUTE_SOURCE)
