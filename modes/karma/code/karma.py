"""Karma: GOOD or EVIL, chosen before every ball."""

from mpf.core.mode import Mode

SIDES = ('GOOD', 'EVIL')

# below the skill shot's flipper handlers (its mode priority, 120), so the
# press that chooses karma still finds the menu open there and doesn't also
# move the crosshair
FLIPPER_PRIORITY = -200


class Karma(Mode):

    """The GOOD / EVIL menu while the ball waits in the shooter lane.

    Runs the whole ball. At its start the menu is open (karma_choosing 1)
    with last ball's side showing (karma_pick; none on the first ball). One
    flipper press chooses: left GOOD, right EVIL. Plunging without one keeps
    last ball's side, or NEUTRAL with none. Either way karma is set and
    karma_chosen posted, and the flippers go back to aiming the skill shot.
    Start is left alone: on ball 1 it still adds players. What each side
    pays is in karma.yaml.
    """

    def mode_start(self, **kwargs):
        del kwargs
        player = self.player
        player['karma'] = 'NEUTRAL'
        player['karma_pick'] = player['karma_last']
        player['karma_choosing'] = 1
        self.add_mode_event_handler('s_left_flipper_active', self._choose,
                                    FLIPPER_PRIORITY, side='GOOD')
        self.add_mode_event_handler('s_right_flipper_active', self._choose,
                                    FLIPPER_PRIORITY, side='EVIL')
        self.add_mode_event_handler('s_shooter_lane_inactive', self._choose,
                                    side=None)

    def mode_stop(self, **kwargs):
        del kwargs
        if self.player is not None:
            self.player['karma_choosing'] = 0

    def _choose(self, side, **kwargs):
        """Close the menu on side, or on last ball's side if None."""
        del kwargs
        player = self.player
        if not player['karma_choosing']:
            return
        if side is None:
            side = player['karma_pick']
        player['karma_pick'] = side
        player['karma'] = side if side in SIDES else 'NEUTRAL'
        if side in SIDES:
            player['karma_last'] = side
        player['karma_choosing'] = 0
        self.machine.events.post('karma_chosen', karma=player['karma'])
