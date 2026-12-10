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


class Special(Mode):

    """Earns the letters (player variable special_mask, a bit each).

    A letter's first feat lights it, scores LETTER_AWARD and posts
    special_letter_earned (letter, word, count); a letter already lit gets
    nothing more. The seventh sets dam_lit and posts hoover_dam_lit: the
    scoop starts the Battle of Hoover Dam (modes/hoover_dam), which
    clears the letters as it ends. No letters are earned during the Dam.
    """

    def mode_start(self, **kwargs):
        del kwargs
        for index, (_, _, events) in enumerate(LETTERS):
            for event in events:
                self.add_mode_event_handler(event, self._feat, index=index)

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
        self.machine.events.post('special_letter_earned', letter=letter,
                                 word=name, count=player['special_count'])
        if player['special_count'] >= len(LETTERS) and not player['dam_lit']:
            player['dam_lit'] = 1
            self.machine.events.post('hoover_dam_lit')
