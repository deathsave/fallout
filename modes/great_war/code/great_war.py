"""The Great War: the wizard mode, lit by playing all eight quests."""

from modes.quests.code.crosshairs import CROSSHAIRS, CrosshairMode

# the ball sits in the scoop this long while the war is introduced
INTRO_MS = 4000

# what each stage pays, times the round (1, 2, 3...)
BOMB_HIT = 100000           # each crosshair in BOMBS FALL
VAULT_DOOR = 500000         # the vault in VAULT DOORS
GREAT_WAR = 2000000         # the scoop in THE BOMB...
QUEST_WON = 250000          # ...plus this for each quest won for this war

RED = 'FF2000'
YELLOW = 'FFD000'
WHITE = 'FFFFFF'


class GreatWar(CrosshairMode):

    """Three stages that repeat, worth more every round, as a multiball.

    The ball is held in the scoop for the intro (INTRO_MS); then
    great_war_go releases it and starts the 3-ball multiball
    (great_war.yaml). The stages:

      1 BOMBS FALL   - all seven crosshairs flash red; hit each one
      2 VAULT DOORS  - the vault crosshair flashes yellow; get to the vault
      3 THE BOMB     - the scoop crosshair flashes white; the scoop pays
                       the GREAT WAR jackpot and the next round starts

    Every quest won since the last war (war_quests_won) adds QUEST_WON to
    THE BOMB; the intro shows it.

    Display 1's war HUD shows war_stage, war_info and war_detail; jackpots
    set war_msg and post great_war_message. The mode ends when the
    multiball does (down to one ball) or the ball ends: great_war_ended
    carries the war's total, and the quests start counting towards the
    next war (quests_played back to 0).
    """

    def mode_start(self, **kwargs):
        del kwargs
        player = self.player
        player['great_war_lit'] = 0
        player['war_round'] = 1
        player['war_total'] = 0
        self.stage = 0
        self.remaining = []
        self.watch_crosshairs()
        won = player['war_quests_won']
        player['war_bomb_line'] = '{} QUEST{} WON - THE BOMB {:,}'.format(
            won, '' if won == 1 else 'S', self._bomb())
        self._hud('THE GREAT WAR', 'OCTOBER 23, 2077', '')
        self.delay.add(INTRO_MS, self._go, name='great_war_intro')

    def _go(self):
        self.machine.events.post('great_war_go')
        self._bombs_fall()

    # --- the stages ---

    def _bombs_fall(self):
        self.stage = 1
        self.remaining = list(CROSSHAIRS)
        for cross in CROSSHAIRS:
            self.set_light(cross, RED, 'flash')
        self.machine.events.post('great_war_stage', stage=1)
        self._show_bombs()

    def _show_bombs(self):
        self._hud('BOMBS FALL',
                  '{} CROSSHAIR{} LEFT'.format(
                      len(self.remaining),
                      '' if len(self.remaining) == 1 else 'S'),
                  '{:,} EACH'.format(self._value(BOMB_HIT)))

    def _vault_doors(self):
        self.stage = 2
        self.clear_lights()
        self.set_light('cross3', YELLOW, 'fast')
        self.machine.events.post('great_war_stage', stage=2)
        self._hud('VAULT DOORS', 'GET TO THE VAULT',
                  '{:,}'.format(self._value(VAULT_DOOR)))

    def _the_bomb(self):
        self.stage = 3
        self.clear_lights()
        self.set_light('cross5', WHITE, 'fast')
        self.machine.events.post('great_war_stage', stage=3)
        self._hud('THE BOMB', 'SHOOT THE SCOOP',
                  'GREAT WAR {:,}'.format(self._bomb()))

    def crosshair_hit(self, cross):
        if self.stage == 1 and cross in self.remaining:
            self.remaining.remove(cross)
            self.clear_light(cross)
            self.burst(cross, RED)
            self._jackpot(self._value(BOMB_HIT), 'DIRECT HIT', 'bomb')
            if self.remaining:
                self._show_bombs()
            else:
                self._vault_doors()
        elif self.stage == 2 and cross == 'cross3':
            self.burst(cross, YELLOW)
            self._jackpot(self._value(VAULT_DOOR), 'VAULT SEALED', 'vault')
            self._the_bomb()
        elif self.stage == 3 and cross == 'cross5':
            self.burst(cross, WHITE)
            self._jackpot(self._bomb(), 'GREAT WAR', 'great_war')
            self.player['war_round'] += 1
            self._bombs_fall()

    # --- helpers ---

    def _value(self, base):
        return base * self.player['war_round']

    def _bomb(self):
        return self._value(
            GREAT_WAR + QUEST_WON * self.player['war_quests_won'])

    def _jackpot(self, points, text, kind):
        player = self.player
        player.add_with_kwargs('score', points, source=self.name)
        player['war_total'] += points
        player['war_last'] = points
        player['war_msg'] = '{}  {:,}'.format(text, points)
        self.machine.events.post('great_war_message')
        self.machine.events.post('great_war_jackpot', kind=kind,
                                 points=points)

    def _hud(self, stage, info, detail):
        player = self.player
        player['war_stage'] = stage
        player['war_info'] = info
        player['war_detail'] = detail

    def mode_stop(self, **kwargs):
        super().mode_stop(**kwargs)
        player = self.player
        if player is None:
            return
        player['quests_played'] = 0
        player['war_quests_won'] = 0
        player['great_war_lit'] = 0
        player['great_wars'] += 1
        self.machine.events.post('great_war_ended',
                                 total=player['war_total'],
                                 rounds=player['war_round'] - 1)
