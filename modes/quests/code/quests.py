"""Quest rotation: white crosshairs light a quest, and the left ramp or the
scoop starts it."""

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
# dark and don't count, and nothing starts a quest
BLOCKERS = ('skill_shot', 'vats', 'creature_hunt', 'radstorm',
            'mutation_jackpot', 'vault_evacuation', 'great_war',
            'hoover_dam')

# the scoop crosshair while the Great War is lit (modes/great_war), or
# the Battle of Hoover Dam (modes/hoover_dam, the war first if both are)
WAR_RED = 'FF2000'
DAM_GOLD = 'FFB000'

# the ball sits on the inlane post this long while the quest is introduced
INTRO_MS = 3000

# a ball that hit the scoop this recently (seconds) is still in it: it can't
# start a quest that lit, or came back, since
SCOOP_GAP = 2.0

# a lit quest nobody's started: the callout again after REMIND_MS, then every
# REMIND_AGAIN_MS; RETRY_MS later if something else is on just then
REMIND_MS = 20000
REMIND_AGAIN_MS = 40000
RETRY_MS = 5000
# the ball is held, or the player's busy on display 1
QUIET = ('vending_store', 'roach_motel')

WHITE = 'FFFFFF'


class Quests(CrosshairMode):

    """The crosshairs start every game white; each hit puts one out.

    Putting out quest_crosshairs_needed of them (3, or 2 with
    Percepti-Bobble) lights the next quest: the quest_ready insert flashes
    and the left ramp and scoop crosshairs flash in the quest's colour.
    The left ramp raises the inlane post (quest_post_up), shows the intro
    for INTRO_MS and starts the quest as the post drops (quest_post_down).
    The scoop does the same, holding the ball itself (quest_scoop_hold,
    quests.yaml, switched by quest_scoop_on / _off).

    The scoop is left to the wizard modes and the Roach Motel while one of
    those is waiting there: quest_scoop is 0 then, and quest_shoot (what
    the displays say to shoot) leaves it out.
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
        self._scoop_on = False
        self.watch_crosshairs()
        for mode in BLOCKERS:
            self.add_mode_event_handler('mode_{}_started'.format(mode),
                                        self._refresh)
            self.add_mode_event_handler('mode_{}_stopped'.format(mode),
                                        self._refresh)
        self.add_mode_event_handler('quest_ended', self._quest_ended)
        self.add_mode_event_handler('hoover_dam_lit', self._refresh)
        self.add_mode_event_handler('player_roach_motel_open', self._refresh)
        self.add_mode_event_handler('ball_hold_quest_scoop_hold_held_ball',
                                    self._scoop_held)
        # the vending machine's holotape lights the next quest
        self.add_mode_event_handler('vending_purchased_holotape',
                                    self._light_quest)
        self._refresh()
        if self.player['quest_lit']:
            self._remind_in(REMIND_MS)

    def blocked(self):
        return any(self.machine.modes[mode].active for mode in BLOCKERS)

    def crosshair_hit(self, cross):
        player = self.player
        if player['quest_running'] or self.blocked():
            return
        if player['quest_lit']:
            if cross == 'cross2':
                self.machine.events.post('quest_post_up')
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
        self._remind_in(REMIND_MS)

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
        self._set_scoop()
        if player['quest_running']:
            return
        scoop = self._wizard_color()
        if scoop and not self.blocked():
            self.set_light('cross5', scoop, 'fast', priority=5)
        if player['quest_lit']:
            self.set_light('quest_ready', self._next()[2], 'flash')
            if not self.blocked():
                self.set_light('cross2', self._next()[2], 'flash')
                if player['quest_scoop']:
                    self.set_light('cross5', self._next()[2], 'flash')
            return
        if self.blocked():
            return
        for i, cross in enumerate(CROSSHAIRS):
            if (not player['quest_hit_mask'] & (1 << i)
                    and not (cross == 'cross5' and scoop)):
                self.set_light(cross, WHITE)

    def _set_scoop(self, **kwargs):
        """Work out whether the scoop starts quests, and switch its hold."""
        del kwargs
        player = self.player
        free = not (player['great_war_lit'] or player['dam_lit']
                    or player['roach_motel_open'])
        if player['quest_scoop'] != int(free):
            player['quest_scoop'] = int(free)
        player['quest_shoot'] = ('SHOOT LEFT RAMP OR SCOOP' if free
                                 else 'SHOOT THE LEFT RAMP')
        ready = bool(free and player['quest_lit']
                     and not player['quest_running'] and not self.blocked())
        self.delay.remove('quest_scoop')
        if ready and not self._scoop_on:
            hit = self._last_hit.get('cross5')
            left = 0 if hit is None else (
                hit + SCOOP_GAP - self.machine.clock.get_time())
            if left > 0:
                self.delay.add(int(left * 1000) + 10, self._set_scoop,
                               name='quest_scoop')
                return
        if ready != self._scoop_on:
            self._scoop_on = ready
            self.machine.events.post(
                'quest_scoop_on' if ready else 'quest_scoop_off')

    def _scoop_held(self, **kwargs):
        del kwargs
        player = self.player
        if (player['quest_lit'] and not player['quest_running']
                and not self.blocked()):
            self._start_quest()
        else:       # something else started as the ball dropped in
            self.machine.events.post('quest_scoop_release')

    def _remind_in(self, ms):
        self.delay.reset(ms=ms, callback=self._remind, name='quest_remind')

    def _remind(self):
        if not self.player['quest_lit']:
            return
        if self.blocked() or any(self.machine.modes[mode].active
                                 for mode in QUIET):
            self._remind_in(RETRY_MS)
            return
        self.machine.events.post('quest_reminder')
        self._remind_in(REMIND_AGAIN_MS)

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
        self.delay.remove('quest_remind')
        self._refresh()
        self.machine.events.post('quest_intro', quest=self._next()[0])
        self.delay.add(INTRO_MS, self._go, name='quest_intro')

    def _go(self):
        self.machine.events.post('quest_post_down')
        self.machine.events.post('quest_scoop_release')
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
        # never leave the ball held (it ended during an intro)
        self.machine.events.post('quest_post_down')
        self.machine.events.post('quest_scoop_release')
