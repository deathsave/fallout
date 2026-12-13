"""Skill shot: the left spinner is switched off while the left flipper is held."""

from mpf.core.mode import Mode

SPINNER = 's_lspinner'
HELD = 's_left_flipper'
MUTE_SOURCE = 'skill_shot'


class SkillShot(Mode):

    """While the skill shot runs (from the start of the ball until it's
    made, missed or timed out) and the left flipper button is held down,
    the left spinner counts for nothing. It's muted (MPF's switch mute, as
    ball search uses): its state is still tracked, but no handler or event
    sees its hits, so they score nothing, collect no caps, make no loops,
    add no hunt spins and don't end the skill shot. Everything else is in
    config/skill_shot.yaml.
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

    def mode_stop(self, **kwargs):
        del kwargs
        switches = self.machine.switch_controller
        switches.remove_switch_handler(HELD, self._held, state=1)
        switches.remove_switch_handler(HELD, self._let_go, state=0)
        self._let_go()

    def _held(self):
        self.machine.switches[SPINNER].mute(MUTE_SOURCE)

    def _let_go(self):
        self.machine.switches[SPINNER].unmute(MUTE_SOURCE)
