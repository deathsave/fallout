"""Opens the Rad Roach Motel (modes/roach_motel) after two feats."""

from mpf.core.mode import Mode

FEATS = ('vats_shots_hit_complete', 'quest_completed', 'hunt_creature_killed')
FEATS_NEEDED = 2

# modes that use the scoop or run on a clock: no video mode during these
BLOCKERS = ('vats', 'creature_hunt', 'deathclaw', 'radstorm', 'great_war',
            'hoover_dam', 'roach_motel')

# the feat's own pop-up is up for a second first
LIT_POPUP_MS = 1300


class Roaches(Mode):

    """Counts the feats (roach_feats) and runs the scoop's hold.

    The second feat sets roach_motel_open and, once the feat's pop-up has
    cleared, posts roach_motel_lit. roach_motel_hold_on / _off switch the
    hold and the scoop's crosshair (roaches.yaml); ready is whether
    they're on.
    """

    ready = False

    def mode_start(self, **kwargs):
        del kwargs
        self.ready = False
        self._multiballs = set()
        for event in FEATS:
            self.add_mode_event_handler(event, self._feat)
        # below the quests' and vending's own handlers, so what they change
        # on these events (quest_running) is already changed
        for mode in BLOCKERS:
            for change in ('started', 'stopped'):
                self.add_mode_event_handler(
                    'mode_{}_{}'.format(mode, change), self._refresh,
                    priority=-20)
        for event in ('quest_intro', 'quest_ended', 'great_war_lit',
                      'hoover_dam_lit'):
            self.add_mode_event_handler(event, self._refresh, priority=-20)
        for multiball in self.machine.multiballs.keys():
            self.add_mode_event_handler(
                'multiball_{}_started'.format(multiball),
                self._multiball, multiball=multiball, on=True)
            self.add_mode_event_handler(
                'multiball_{}_ended'.format(multiball),
                self._multiball, multiball=multiball, on=False)
        self._refresh()

    def _multiball(self, multiball, on, **kwargs):
        del kwargs
        if on:
            self._multiballs.add(multiball)
        else:
            self._multiballs.discard(multiball)
        self._refresh()

    def _feat(self, **kwargs):
        del kwargs
        player = self.player
        if player['roach_motel_open']:
            return
        player['roach_feats'] += 1
        if player['roach_feats'] < FEATS_NEEDED:
            return
        player['roach_feats'] = 0
        player['roach_motel_open'] = 1
        self.delay.reset(ms=LIT_POPUP_MS, name='lit', callback=self._lit)
        self._refresh()

    def _lit(self):
        self.machine.events.post('roach_motel_lit')

    def _refresh(self, **kwargs):
        del kwargs
        player = self.player
        ready = bool(
            player['roach_motel_open'] and not player['quest_running']
            and not player['great_war_lit'] and not player['dam_lit']
            and not self._multiballs
            and not any(self.machine.modes[mode].active
                        for mode in BLOCKERS))
        if ready != self.ready:
            self.ready = ready
            self.machine.events.post(
                'roach_motel_hold_on' if ready else 'roach_motel_hold_off')
