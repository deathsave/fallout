"""Quest rotation: white crosshairs light a quest, the left ramp starts it."""

from modes.quests.code.crosshairs import CROSSHAIRS, CrosshairMode

# The quests in the order they come round: (key, title, colour, the rule
# shown on display 1 while the ball is held for the intro). Each starts on
# quest_start_<key> (modes/quest_<key>).
QUESTS = (
    ('hack', 'TERMINAL HACK', '00FF40',
     'FIND THE PASSWORD - 4 ATTEMPTS'),
    ('lockpick', 'LOCKPICK', 'FFE000',
     'HIT THE SWEEPING PIN - MISSES BREAK PINS'),
    ('sneak', 'SNEAK ATTACK', '3040FF',
     'STAY QUIET, THEN HIT ANY CROSSHAIR'),
    ('fat_man', 'FAT MAN', 'FF4400',
     'SPIN TO CHARGE, THEN HIT THE TARGET'),
    ('caravan', 'CARAVAN RUN', 'FF9900',
     'FOLLOW THE ROUTE, LEG BY LEG'),
    ('water_chip', 'WATER CHIP', '00FFEE',
     'FIND THE CHIP, BRING IT TO THE VAULT'),
    ('ghouls', 'FERAL GHOUL HORDE', 'B0FF40',
     'PUT THEM ALL DOWN BEFORE THEY GET UP'),
    ('settlement', 'SETTLEMENT DEFENSE', 'FF00AA',
     'STOP EACH ATTACK BEFORE ITS FUSE RUNS OUT'),
)

# modes that use the crosshairs: while one runs the white crosshairs go
# dark and don't count, and the left ramp won't start a quest
BLOCKERS = ('skill_shot', 'vats', 'creature_hunt', 'radstorm',
            'mutation_jackpot', 'vault_evacuation', 'great_war',
            'hoover_dam')

# the scoop crosshair while the Great War is lit (modes/great_war), or
# the Battle of Hoover Dam (modes/hoover_dam, the war first if both are)
WAR_RED = 'FF2000'
DAM_GOLD = 'FFB000'

# the ball sits on the inlane post this long while the quest is introduced
INTRO_MS = 3000

WHITE = 'FFFFFF'


class Quests(CrosshairMode):

    """The crosshairs start every game white; each hit puts one out.

    Putting out quest_crosshairs_needed of them (3, or 2 with
    Percepti-Bobble) lights the next quest: the quest_ready insert flashes
    and the left ramp crosshair flashes in the quest's colour. The left
    ramp then raises the inlane post (quest_post_up), shows the intro for
    INTRO_MS and starts the quest as the post drops (quest_post_down).
    When it ends, win or lose, every crosshair goes white again and the
    next quest in QUESTS is up. Progress is kept per player across balls;
    a quest the ball ended counts as played.

    Every quest played counts in quests_played; the eighth lights the
    Great War (great_war_lit): the scoop crosshair flashes red and the
    scoop starts it (great_war_hold, quests.yaml). The war sets
    quests_played back to 0 as it ends.
    """

    def mode_start(self, **kwargs):
        del kwargs
        if self.player['quest_running']:
            self._advance()
        self._set_next_name()
        self.watch_crosshairs()
        for mode in BLOCKERS:
            self.add_mode_event_handler('mode_{}_started'.format(mode),
                                        self._refresh)
            self.add_mode_event_handler('mode_{}_stopped'.format(mode),
                                        self._refresh)
        self.add_mode_event_handler('quest_ended', self._quest_ended)
        self.add_mode_event_handler('hoover_dam_lit', self._refresh)
        # the vending machine's holotape lights the next quest
        self.add_mode_event_handler('vending_purchased_holotape',
                                    self._light_quest)
        self._refresh()

    def blocked(self):
        return any(self.machine.modes[mode].active for mode in BLOCKERS)

    def crosshair_hit(self, cross):
        player = self.player
        if player['quest_running'] or self.blocked():
            return
        if player['quest_lit']:
            if cross == 'cross2':
                self._start_quest()
            return
        bit = 1 << CROSSHAIRS.index(cross)
        if player['quest_hit_mask'] & bit:
            return
        player['quest_hit_mask'] |= bit
        player['quest_hits'] += 1
        self.burst(cross, WHITE)
        self.machine.events.post('quest_crosshair_hit', crosshair=cross)
        if player['quest_hits'] >= player['quest_crosshairs_needed']:
            self._light_quest()
        else:
            self._refresh()

    def _light_quest(self, **kwargs):
        del kwargs
        player = self.player
        if player['quest_lit'] or player['quest_running']:
            return
        player['quest_lit'] = 1
        self.machine.events.post('quest_lit', quest=self._next()[0])
        self._refresh()

    def _next(self):
        return QUESTS[self.player['quest_next'] % len(QUESTS)]

    def _set_next_name(self):
        key, title, _, rules = self._next()
        self.player['quest_next_name'] = title
        self.player['quest_rules'] = rules
        self.player['quest_next_image'] = key

    def _refresh(self, **kwargs):
        del kwargs
        self.clear_lights()
        player = self.player
        if player['quest_running']:
            return
        scoop = self._wizard_color()
        if scoop and not self.blocked():
            self.set_light('cross5', scoop, 'fast', priority=5)
        if player['quest_lit']:
            self.set_light('quest_ready', self._next()[2], 'flash')
            if not self.blocked():
                self.set_light('cross2', self._next()[2], 'flash')
            return
        if self.blocked():
            return
        for i, cross in enumerate(CROSSHAIRS):
            if (not player['quest_hit_mask'] & (1 << i)
                    and not (cross == 'cross5' and scoop)):
                self.set_light(cross, WHITE)

    def _wizard_color(self):
        if self.player['great_war_lit']:
            return WAR_RED
        if self.player['dam_lit']:
            return DAM_GOLD
        return None

    def _start_quest(self):
        player = self.player
        player['quest_lit'] = 0
        player['quest_running'] = 1
        self._set_next_name()
        self._refresh()
        self.machine.events.post('quest_post_up')
        self.machine.events.post('quest_intro', quest=self._next()[0])
        self.delay.add(INTRO_MS, self._go, name='quest_intro')

    def _go(self):
        self.machine.events.post('quest_post_down')
        self.machine.events.post('quest_start_' + self._next()[0])

    def _quest_ended(self, **kwargs):
        del kwargs
        if self.player['quest_running']:
            self._advance()
            self._refresh()

    def _advance(self):
        player = self.player
        player['quest_running'] = 0
        player['quest_lit'] = 0
        player['quest_hit_mask'] = 0
        player['quest_hits'] = 0
        player['quest_next'] = (player['quest_next'] + 1) % len(QUESTS)
        self._set_next_name()
        player['quests_played'] += 1
        if (player['quests_played'] >= len(QUESTS)
                and not player['great_war_lit']):
            player['great_war_lit'] = 1
            self.machine.events.post('great_war_lit')

    def mode_stop(self, **kwargs):
        super().mode_stop(**kwargs)
        # never leave the post up (the ball ended during an intro)
        self.machine.events.post('quest_post_down')
