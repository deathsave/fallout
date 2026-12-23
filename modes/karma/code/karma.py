"""Karma: GOOD, EVIL or NEUTRAL, chosen before a player's first ball."""

from mpf.core.mode import Mode

SIDES = ('GOOD', 'EVIL')

# late, after other flipper handlers have seen the press with the menu
# still open
FLIPPER_PRIORITY = -200

# how long one flipper press waits for the other before it counts on its
# own; both inside this window choose NEUTRAL
BOTH_FLIPPERS_MS = 300


class Karma(Mode):

    """The GOOD / NEUTRAL / EVIL menu while the player's first ball waits in
    the shooter lane.

    Runs every ball, so karma.yaml's boosts and deeds stay live, but opens
    the menu (karma_choosing 1) only until the player has decided
    (karma_decided), which happens on their first ball. The left flipper
    chooses GOOD, the right EVIL, both together NEUTRAL: a press waits
    BOTH_FLIPPERS_MS for the other flipper before it counts alone.
    Plunging without a press is NEUTRAL too. Either way karma is set for
    the rest of the player's game and karma_chosen is posted. Start is
    left alone: on ball 1 it still adds players. What each side pays is in
    karma.yaml; NEUTRAL's 10% off comes as the game ends
    (_neutral_penalty).
    """

    def mode_init(self):
        self._pressed = None
        # a machine handler, not a mode one: karma stops with each ball,
        # and the game ends after the last ball's bonus
        self.machine.events.add_handler('game_will_end', self._neutral_penalty)

    def _neutral_penalty(self, **kwargs):
        """NEUTRAL loses 10% of the final score (rounded down to 50s, so
        scores stay multiples of 50),
        just before the game ends, so the high scores and the match number
        see what's left. Nothing says so until then: the match shows it
        first (modes/match), from neutral_penalty."""
        del kwargs
        if not self.machine.game:
            return
        for player in self.machine.game.player_list:
            penalty = player['score'] // 500 * 50 \
                if player['karma'] == 'NEUTRAL' else 0
            player['neutral_penalty'] = penalty
            if penalty:
                player['score'] -= penalty

    def mode_start(self, **kwargs):
        del kwargs
        self._pressed = None
        player = self.player
        if player['karma_decided']:
            return
        player['karma'] = 'NEUTRAL'
        player['karma_pick'] = ''
        player['karma_choosing'] = 1
        self.add_mode_event_handler('s_left_flipper_active', self._press,
                                    FLIPPER_PRIORITY, side='GOOD')
        self.add_mode_event_handler('s_right_flipper_active', self._press,
                                    FLIPPER_PRIORITY, side='EVIL')
        self.add_mode_event_handler('s_shooter_lane_inactive', self._plunged)

    def mode_stop(self, **kwargs):
        del kwargs
        self.delay.remove('karma_press')
        self._pressed = None
        if self.player is not None:
            self.player['karma_choosing'] = 0

    def _press(self, side, **kwargs):
        """A flipper press: wait for the other one, or make it NEUTRAL."""
        del kwargs
        if not self.player['karma_choosing']:
            return
        if self._pressed is None:
            self._pressed = side
            self.delay.add(BOTH_FLIPPERS_MS, self._choose, 'karma_press',
                           side=side)
        elif self._pressed != side:
            self._choose('NEUTRAL')

    def _plunged(self, **kwargs):
        """Plunged with the menu open: a waiting press, or NEUTRAL."""
        del kwargs
        self._choose(self._pressed or 'NEUTRAL')

    def _choose(self, side):
        """Close the menu on side (GOOD, EVIL or NEUTRAL)."""
        player = self.player
        self.delay.remove('karma_press')
        self._pressed = None
        if not player['karma_choosing']:
            return
        player['karma_pick'] = side
        player['karma'] = side if side in SIDES else 'NEUTRAL'
        player['karma_decided'] = 1
        player['karma_choosing'] = 0
        self.machine.events.post('karma_chosen', karma=player['karma'])
