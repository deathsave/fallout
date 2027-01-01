"""Companions: one is chosen before a player's first ball, GOOD or EVIL."""

from collections import namedtuple

from mpf.core.mode import Mode

Companion = namedtuple('Companion', 'key name full_name side perk')

# The Fallout 4 companions, in the order the flippers go through them. key
# is also the picture's file name, images/companions/<key>.png. What the
# sides pay is in config/companions.yaml; each one's perk is in the class.
COMPANIONS = (
    Companion('dogmeat', 'DOGMEAT', 'DOGMEAT', 'GOOD',
              'BONUS MULTIPLIER STARTS AT 2X'),
    Companion('codsworth', 'CODSWORTH', 'CODSWORTH', 'GOOD',
              'STARTS YOU WITH A STIM PACK'),
    Companion('piper', 'PIPER', 'PIPER WRIGHT', 'GOOD',
              '2 CROSSHAIRS LIGHT A QUEST, NOT 3'),
    Companion('preston', 'PRESTON', 'PRESTON GARVEY', 'GOOD',
              '50,000 FOR EVERY QUEST, WIN OR LOSE'),
    Companion('nick', 'NICK', 'NICK VALENTINE', 'GOOD',
              'QUESTS LAST 10 SECONDS LONGER'),
    Companion('curie', 'CURIE', 'CURIE', 'GOOD',
              'MED METER FILLS TWICE AS FAST'),
    Companion('deacon', 'DEACON', 'DEACON', 'GOOD',
              'SKILL SHOTS PAY DOUBLE'),
    Companion('danse', 'DANSE', 'PALADIN DANSE', 'GOOD',
              'A FUSION CORE WITH EVERY BALL'),
    Companion('cait', 'CAIT', 'CAIT', 'EVIL',
              'ROBBING THE MACHINE WORKS 3 TIMES IN 4'),
    Companion('hancock', 'HANCOCK', 'JOHN HANCOCK', 'EVIL',
              'A RAD LEVEL EVERY 7 SPINS, NOT 10'),
    Companion('maccready', 'MACCREADY', 'MACCREADY', 'EVIL',
              'V.A.T.S. ALWAYS TAKES ONE BANK DROP'),
    Companion('strong', 'STRONG', 'STRONG', 'EVIL',
              'CREATURE HUNT HITS PAY DOUBLE'),
    Companion('x6_88', 'X6-88', 'X6-88', 'EVIL',
              'A CREATURE EVERY 20 SPINS, NOT 30'),
)

# these keep a mode's cost (a player variable) down to a number
CAPS = {
    'piper': ('quest_crosshairs_needed', 2),
    'hancock': ('rad_spins_needed', 7),
    'maccready': ('vats_drops_needed', 1),
    'x6_88': ('hunt_spins_needed', 20),
}
NICK_SECONDS = 10
PRESTON_QUEST = 50000
MED_LEVELS = 5

# perks with a pop-up of their own wait for "<name> JOINS YOU" to go
JOIN_MS = 1200


class Companions(Mode):

    """The companion menu while the player's first ball waits in the shooter
    lane, and the chosen one's perk for the rest of that player's game.

    Runs every ball, but opens the menu (companion_choosing 1) only until
    the player has one (companion_decided). The left and right flippers go
    back and forward through COMPANIONS (the companion_pick* variables);
    plunging takes the one showing: companion, companion_name and karma
    (GOOD or EVIL) are set, and companion_chosen is posted. Start is left
    alone: on ball 1 it still adds players.

    The perks: CAPS are held down as their variables change (modes/perks
    sets them again every ball). Nick's seconds are quest_extra_time
    (quest_base.py), Cait's odds are in vending_store.py, and the rest are
    the handlers at the end.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # (tests turn it off: nobody joins, and nothing is boosted)
        self.choosing = True

    def mode_start(self, **kwargs):
        del kwargs
        self._index = 0
        player = self.player
        if player['companion_decided']:
            self._start_perk(joining=False)
            return
        if not self.choosing:
            return
        self._show()
        player['companion_choosing'] = 1
        self.add_mode_event_handler('s_left_flipper_active', self._flip,
                                    step=-1)
        self.add_mode_event_handler('s_right_flipper_active', self._flip,
                                    step=1)
        self.add_mode_event_handler('s_shooter_lane_inactive', self._choose)

    def mode_stop(self, **kwargs):
        del kwargs
        if self.player is not None:
            self.player['companion_choosing'] = 0

    # -- the menu ----------------------------------------------------------

    def _show(self):
        pick = COMPANIONS[self._index]
        player = self.player
        player['companion_pick_name'] = pick.full_name
        player['companion_pick_side'] = pick.side
        player['companion_pick_perk'] = pick.perk
        player['companion_pick_position'] = '{} / {}'.format(
            self._index + 1, len(COMPANIONS))
        player['companion_pick'] = pick.key

    def _flip(self, step, **kwargs):
        del kwargs
        if not self.player['companion_choosing']:
            return
        self._index = (self._index + step) % len(COMPANIONS)
        self._show()
        self.machine.events.post('companion_browsed')

    def _choose(self, **kwargs):
        del kwargs
        player = self.player
        if not player['companion_choosing']:
            return
        pick = COMPANIONS[self._index]
        player['companion'] = pick.key
        player['companion_name'] = pick.name
        player['karma'] = pick.side
        player['companion_decided'] = 1
        player['companion_choosing'] = 0
        self.machine.events.post('companion_chosen', companion=pick.key,
                                 karma=pick.side)
        self._start_perk(joining=True)

    # -- the perks ---------------------------------------------------------

    def _start_perk(self, joining):
        """Set the companion's perk going: joining on ball 1, and again at
        the start of every later ball."""
        key = self.player['companion']
        if key in CAPS:
            var, cap = CAPS[key]
            self._hold_down(var, cap)
            self.add_mode_event_handler('player_' + var, self._hold_down,
                                        var=var, cap=cap)
        elif key == 'nick':
            self.player['quest_extra_time'] = NICK_SECONDS
        elif key == 'dogmeat':
            self._dogmeat()
            # after base has put it back to 1X for the new ball
            self.add_mode_event_handler('mode_base_started', self._dogmeat,
                                        priority=-1000)
        elif key == 'codsworth' and joining:
            self.delay.add(JOIN_MS, self._codsworth, 'companion_perk')
        elif key == 'danse':
            if joining:
                self.delay.add(JOIN_MS, self._danse, 'companion_perk')
            else:
                # once power armor and base are up
                self.add_mode_event_handler('mode_base_started', self._danse,
                                            priority=-1000)
        elif key == 'curie':
            self.add_mode_event_handler('logicblock_med_spin_sequence_complete',
                                        self._curie)
        elif key == 'preston':
            for event in ('quest_completed', 'quest_failed'):
                self.add_mode_event_handler(event, self._preston)
        elif key == 'deacon':
            # before base pays it
            self.add_mode_event_handler('skill_shot_made', self._deacon,
                                        priority=1000)
        elif key == 'strong':
            self.add_mode_event_handler('hunt_shots_hit', self._strong)

    def _hold_down(self, var, cap, **kwargs):
        del kwargs
        if self.player[var] > cap:
            self.player[var] = cap

    def _dogmeat(self, **kwargs):
        del kwargs
        if self.player['bonus_multiplier'] < 2:
            self.player['bonus_multiplier'] = 2

    def _codsworth(self):
        for _ in range(MED_LEVELS):
            self.machine.events.post('logicblock_med_spin_sequence_complete')

    def _curie(self, companion=False, **kwargs):
        """Each level of the med meter brings one more."""
        del kwargs
        if not companion:
            self.machine.events.post('logicblock_med_spin_sequence_complete',
                                     companion=True)

    def _danse(self, **kwargs):
        """A core, but not the one that would start the armor in the lane."""
        del kwargs
        if self.player['state_machine_fusion_core'] in ('core0', 'core1'):
            self.machine.events.post('power_armor_charge')

    def _preston(self, **kwargs):
        del kwargs
        self.player.add_with_kwargs('score', PRESTON_QUEST, source=self.name)

    def _deacon(self, **kwargs):
        del kwargs
        self.player['skill_shot_value'] *= 2

    def _strong(self, **kwargs):
        del kwargs
        self.player.add_with_kwargs('score', self.player['hunt_hit_value'],
                                    source='creature_hunt')
