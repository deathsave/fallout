"""Skill shot: the slings are muted so they can't spoil it."""

from mpf.core.mode import Mode

SLINGS = ('s_left_sling', 's_right_sling')
MUTE_SOURCE = 'skill_shot_slings'


class SkillShot(Mode):

    """While the skill shot runs (from the start of the ball until it's
    made, missed or timed out) the slings count for nothing. They're muted
    (MPF's switch mute, as ball search uses): their state is still tracked,
    but no handler or event sees their hits, so they score nothing and
    don't count toward anything. They still kick (that's the hardware
    rule). Everything else is in config/skill_shot.yaml.
    """

    def mode_start(self, **kwargs):
        del kwargs
        for sling in SLINGS:
            self.machine.switches[sling].mute(MUTE_SOURCE)

    def mode_stop(self, **kwargs):
        del kwargs
        for sling in SLINGS:
            self.machine.switches[sling].unmute(MUTE_SOURCE)
