"""S.P.E.C.I.A.L.: a letter for each kind of feat; all 7 light Hoover Dam."""

from mpf.core.mode import Mode

# (letter, name, the events that earn it), in order. The perks one is a
# player variable event: perks_earned going up.
LETTERS = (
    ('S', 'STRENGTH', ('hunt_creature_killed',)),
    ('P', 'PERCEPTION', ('vats_shots_hit_complete',)),
    ('E', 'ENDURANCE', ('radstorm_collected',)),
    ('C', 'CHARISMA', ('quest_completed',)),
    ('I', 'INTELLIGENCE', ('evac_super_collect', 'mutation_super_collect')),
    ('A', 'AGILITY', ('skill_shot_made',)),
    ('L', 'LUCK', ('player_perks_earned',)),
)

LETTER_AWARD = 50000

# The big pop-ups in the middle of display 1, and how long each stays up
# (ms; the expire in its mode's widget_player). Every letter is earned as
# one of these appears, so its own pop-up waits for them to clear.
POPUPS = {
    'skill_shot_made': 1000,
    'radstorm_collected': 1000,
    'hunt_creature_killed': 1000,
    'alpha_killed': 1000,
    'vats_shots_hit_complete': 1000,
    'evac_super_collect': 1000,
    'mutation_super_collect': 1000,
    'perk_spin': 2500,
    'quest_lit': 1000,
    'quest_intro': 3000,
    'quest_completed': 1000,
    'quest_failed': 1000,
    'roach_motel_lit': 1000,
    'great_war_lit': 2000,
    'mode_great_war_started': 4000,
    'great_war_ended': 2000,
    'hoover_dam_lit': 2000,
    'hoover_dam_ended': 2000,
}
LETTER_MS = 1500        # the letter's own pop-up (special.yaml)
GAP_MS = 200            # between one pop-up and the next


class Special(Mode):

    """Earns the letters (player variable special_mask, a bit each).

    A letter's first feat lights it, scores LETTER_AWARD and posts
    special_letter_earned (letter, word, count); a letter already lit gets
    nothing more. Its pop-up comes on special_letter_show (same arguments),
    once the POPUPS on display 1 have cleared, one letter at a time; any
    still waiting are dropped when the ball ends or the Dam starts. The
    seventh sets dam_lit and posts hoover_dam_lit: the
    scoop starts the Battle of Hoover Dam (modes/hoover_dam), which
    clears the letters as it ends. No letters are earned during the Dam.
    """

    def mode_init(self):
        self._waiting = []      # letters whose pop-up is still to come
        self._clear_at = 0      # when display 1 is free (clock time)

    def mode_start(self, **kwargs):
        del kwargs
        self._drop_waiting()
        self._clear_at = 0
        for event, ms in POPUPS.items():
            self.add_mode_event_handler(event, self._popup, ms=ms)
        self.add_mode_event_handler('mode_hoover_dam_started',
                                    self._drop_waiting)
        for index, (_, _, events) in enumerate(LETTERS):
            for event in events:
                self.add_mode_event_handler(event, self._feat, index=index)

    def mode_stop(self, **kwargs):
        del kwargs
        self._drop_waiting()

    def _drop_waiting(self, **kwargs):
        del kwargs
        self._waiting = []
        self.delay.remove('letter')

    def _popup(self, ms, **kwargs):
        """Another pop-up is up for ms: letters wait until it's gone."""
        del kwargs
        self._clear_at = max(self._clear_at, self.machine.clock.get_time()
                             + (ms + GAP_MS) / 1000)

    def _show_waiting(self):
        """Show the next letter if display 1 is free, or try again then."""
        if not self._waiting:
            return
        wait = self._clear_at - self.machine.clock.get_time()
        if wait <= 0:
            self.machine.events.post('special_letter_show',
                                     **self._waiting.pop(0))
            self._popup(LETTER_MS)
            wait = (LETTER_MS + GAP_MS) / 1000
        if self._waiting:
            self.delay.reset(ms=max(wait * 1000, 1), name='letter',
                             callback=self._show_waiting)

    def _feat(self, index, **kwargs):
        if kwargs.get('change', 1) <= 0:       # perks_earned going down
            return
        player = self.player
        if self.machine.modes['hoover_dam'].active:
            return
        bit = 1 << index
        if player['special_mask'] & bit:
            return
        player['special_mask'] |= bit
        player['special_count'] += 1
        player.add_with_kwargs('score', LETTER_AWARD, source=self.name)
        letter, name, _ = LETTERS[index]
        # (not "name": that's the sound and slide players' own argument)
        earned = {'letter': letter, 'word': name,
                  'count': player['special_count']}
        self.machine.events.post('special_letter_earned', **earned)
        self._waiting.append(earned)
        # (after a moment, so the feat's own pop-up has been counted)
        self.delay.reset(ms=GAP_MS, name='letter',
                         callback=self._show_waiting)
        if player['special_count'] >= len(LETTERS) and not player['dam_lit']:
            player['dam_lit'] = 1
            self.machine.events.post('hoover_dam_lit')
