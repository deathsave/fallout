"""The Battle of Hoover Dam: the wizard mode lit by spelling S.P.E.C.I.A.L."""

from modes.quests.code.crosshairs import CROSSHAIRS, CrosshairMode
from modes.special.code.special import LETTERS

# the ball sits in the scoop this long while the battle is introduced
INTRO_MS = 4000

# each letter's shot pays this times its place (S 1, P 2 ... L 7) times the
# round; spelling the word lights the vault for the DAM super
LETTER_HIT = 100000
DAM_SUPER = 3000000

GOLD = 'FFB000'
BLUE = '2060FF'


class HooverDam(CrosshairMode):

    """S-P-E-C-I-A-L across the seven crosshairs, one at a time.

    The crosshairs, left to right, are the letters. The next letter's
    crosshair flashes gold, the letters already spelled this round stay
    lit blue. Hit the flashing one for its jackpot (each pays more than the
    last); after L the vault flashes gold for the DAM super, and the next
    round starts, everything worth more (x the round).

    Started like the Great War: the scoop holds the ball for the intro,
    then hoover_dam_go releases it and starts the 3-ball multiball
    (hoover_dam.yaml). Display 1's HUD shows dam_stage, dam_info,
    dam_detail and dam_round; jackpots set dam_msg and post
    hoover_dam_message. It ends with the multiball (or the ball):
    hoover_dam_ended carries the total, and the letters start over.
    """

    def mode_start(self, **kwargs):
        del kwargs
        player = self.player
        player['dam_lit'] = 0
        player['dam_round'] = 1
        player['dam_total'] = 0
        self.next = -1          # letter index; -1 the intro, 7 the super
        self.watch_crosshairs()
        self._hud('BATTLE OF HOOVER DAM', 'SPELL S.P.E.C.I.A.L.', '')
        self.delay.add(INTRO_MS, self._go, name='hoover_dam_intro')

    def _go(self):
        self.machine.events.post('hoover_dam_go')
        self._start_round()

    def _start_round(self):
        self.next = 0
        self._light()

    def _light(self):
        self.clear_lights()
        for index in range(min(self.next, len(CROSSHAIRS))):
            self.set_light(CROSSHAIRS[index], BLUE, collect=False)
        if self.next < len(LETTERS):
            letter, name, _ = LETTERS[self.next]
            self.set_light(CROSSHAIRS[self.next], GOLD, 'fast', priority=2)
            self._hud(self._spelled(), '{} - {}'.format(letter, name),
                      '{:,}'.format(self._letter_value(self.next)))
        else:
            self.set_light('cross3', GOLD, 'fast', priority=2)
            self._hud('S.P.E.C.I.A.L.', 'SHOOT THE VAULT',
                      'DAM {:,}'.format(self._value(DAM_SUPER)))
        self.machine.events.post('hoover_dam_target', target=self.next)

    def _spelled(self):
        return '.'.join(l[0] for l in LETTERS[:self.next]) + (
            '.' if self.next else '') or '-'

    def crosshair_hit(self, cross):
        if self.next < 0:
            return
        if self.next < len(LETTERS):
            if cross != CROSSHAIRS[self.next]:
                return
            self.burst(cross, GOLD)
            letter, name, _ = LETTERS[self.next]
            self._jackpot(self._letter_value(self.next), name, 'letter')
            self.next += 1
            self._light()
        elif cross == 'cross3':
            self.burst(cross, GOLD)
            self._jackpot(self._value(DAM_SUPER), 'DAM SUPER', 'super')
            self.player['dam_round'] += 1
            self._start_round()

    def _value(self, base):
        return base * self.player['dam_round']

    def _letter_value(self, index):
        return self._value(LETTER_HIT * (index + 1))

    def _jackpot(self, points, text, kind):
        player = self.player
        player.add_with_kwargs('score', points, source=self.name)
        player['dam_total'] += points
        player['dam_msg'] = '{}  {:,}'.format(text, points)
        self.machine.events.post('hoover_dam_message')
        self.machine.events.post('hoover_dam_jackpot', kind=kind,
                                 points=points)

    def _hud(self, stage, info, detail):
        player = self.player
        player['dam_stage'] = stage
        player['dam_info'] = info
        player['dam_detail'] = detail

    def mode_stop(self, **kwargs):
        super().mode_stop(**kwargs)
        player = self.player
        if player is None:
            return
        player['special_mask'] = 0
        player['special_count'] = 0
        player['dam_lit'] = 0
        player['dams'] += 1
        self.machine.events.post('hoover_dam_ended',
                                 total=player['dam_total'],
                                 rounds=player['dam_round'] - 1)
