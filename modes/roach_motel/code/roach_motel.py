"""Rad Roach Motel: the video mode, played with the flippers."""

import random

from mpf.core.mode import Mode

INTRO_MS = 3500
OVER_MS = 3500              # the results, then the ball comes back

# A side's path, in pixels on display 1 from its door to the sandwich.
# scripts/roach_motel.gd draws with the same three numbers.
PATH = 900
BOOT_AT = 540               # where the boot comes down
REACH = 150                 # and how far either side of that it gets

SPAWNS = 24
FIRST_GAP = 1.15            # seconds between arrivals, first and last
LAST_GAP = 0.55
FIRST_SPEED = 330           # pixels a second, first and last
LAST_SPEED = 660
GOLDEN_SPEED = 1.4          # times that
FASTER = 0.10               # each game after the first, up to 4 times

LIFT_MS = 280               # the boot is up again
CAT_MS = 1500               # or, with a cat on it, this long
BITES = 3
ROACH = 2000                # x the streak
MAX_STREAK = 5
GOLDEN = 20000
GOLDEN_CAPS = 10
MAMA_HITS = 12
MAMA_MS = 5000
MAMA = 100000
SPOTLESS = 100000


class RoachMotel(Mode):

    """Keeps the game; the screen only draws what the events say.

    roach_motel_arrives  id, side (-1 left, 1 right), kind, speed
    roach_motel_stomp    side, result (miss, squash, cat), ids, streak, total
    roach_motel_golden   as a golden one is squashed
    roach_motel_bite     id, left (bites of the sandwich)
    roach_motel_mama     stage (start, hit, won, lost), hits, needed, side
    roach_motel_over     total, squashed, caps, spotless
    """

    def mode_start(self, **kwargs):
        del kwargs
        player = self.player
        player['roach_motel_open'] = 0
        self.pace = 1 + FASTER * min(player['roach_motel_games'], 4)
        player['roach_motel_games'] += 1
        self.playing = False
        self.living = {}            # id: (side, kind, speed, arrival time)
        self.to_come = self.plan()
        self.arrived = 0
        self.boot_down = {-1: 0, 1: 0}      # until this clock time
        self.bites = BITES
        self.streak = 0
        self.total = 0
        self.squashed = 0
        self.caps = 0
        self.mama = None            # hits so far, once she's here
        self.mama_side = 0
        self.add_mode_event_handler('s_left_flipper_active', self._flip,
                                    side=-1)
        self.add_mode_event_handler('s_right_flipper_active', self._flip,
                                    side=1)
        self.delay.add(INTRO_MS, self._go, name='intro')

    @staticmethod
    def plan():
        """Who comes, as (seconds to the next, side, kind, speed)."""
        golden = {random.randint(5, 9), random.randint(14, 19)}
        cats = {random.randint(3, 4), random.randint(10, 12), 21}
        plan = []
        keep_clear = 0              # arrivals that leave the cat's side alone
        side = random.choice((-1, 1))
        for index in range(SPAWNS):
            part = index / (SPAWNS - 1)
            kind = ('cat' if index in cats else
                    'golden' if index in golden else 'roach')
            if kind == 'cat':
                side = -side        # the last one there is well ahead
                keep_clear = 2
            elif keep_clear:
                if keep_clear == 2:
                    side = -side
                keep_clear -= 1
            else:
                # the next one may be a cat, which then has to swap sides
                side = random.choice((-1, 1))
            speed = FIRST_SPEED + (LAST_SPEED - FIRST_SPEED) * part
            if kind == 'golden':
                speed *= GOLDEN_SPEED
            plan.append((FIRST_GAP + (LAST_GAP - FIRST_GAP) * part, side,
                         kind, speed))
        return plan

    def _now(self):
        return self.machine.clock.get_time()

    def _post(self, what, **kwargs):
        self.machine.events.post('roach_motel_' + what, **kwargs)

    def _score(self, points):
        self.total += points
        self.player.add_with_kwargs('score', points, source=self.name)

    def _go(self):
        self.playing = True
        self._post('go')
        self._arrive()

    def _arrive(self):
        gap, side, kind, speed = self.to_come.pop(0)
        speed *= self.pace
        self.arrived += 1
        number = self.arrived
        self.living[number] = (side, kind, speed, self._now())
        self._post('arrives', id=number, side=side, kind=kind,
                   speed=round(speed))
        self.delay.add(PATH / speed * 1000, self._gets_there,
                       name='path{}'.format(number), number=number)
        if self.to_come:
            self.delay.add(gap / self.pace * 1000, self._arrive,
                           name='arrive')

    def _gets_there(self, number):
        """One reached the sandwich. (A cat only wanted to sit there.)"""
        kind = self.living.pop(number)[1]
        if kind != 'cat':
            self.bites -= 1
            self.streak = 0
            self._post('bite', id=number, left=self.bites)
            if not self.bites:
                self._over()
                return
        self._anyone_left()

    def _flip(self, side, **kwargs):
        del kwargs
        if self.mama is not None:
            self._stomp_mama(side)
            return
        now = self._now()
        if not self.playing or now < self.boot_down[side]:
            return
        under = [
            number for number, (s, _, speed, since) in self.living.items()
            if s == side and abs((now - since) * speed - BOOT_AT) <= REACH]
        cats = [n for n in under if self.living[n][1] == 'cat']
        result = 'cat' if cats else 'squash' if under else 'miss'
        self.boot_down[side] = now + (CAT_MS if cats else LIFT_MS) / 1000
        if result == 'squash':
            for number in under:
                self._squash(number)
        else:
            self.streak = 0
        if cats:                    # it's on the boot now
            under = cats
            for number in cats:
                self._gone(number)
        self._post('stomp', side=side, result=result,
                   ids=' '.join('n{}'.format(n) for n in under),
                   streak=self.streak, total=self.total)
        self._anyone_left()

    def _gone(self, number):
        self.delay.remove('path{}'.format(number))
        return self.living.pop(number)[1]

    def _squash(self, number):
        self.squashed += 1
        self.streak = min(self.streak + 1, MAX_STREAK)
        if self._gone(number) == 'golden':
            self._score(GOLDEN)
            self.caps += GOLDEN_CAPS
            self.player['caps_collected'] += GOLDEN_CAPS
            self._post('golden')
        else:
            self._score(ROACH * self.streak)

    def _anyone_left(self):
        if self.playing and not self.to_come and not self.living:
            self.playing = False
            self.delay.add(700, self._mama_comes, name='mama')

    def _mama_comes(self):
        self.mama = 0
        self._post('mama', stage='start', hits=0, needed=MAMA_HITS, side=0)
        self.delay.add(MAMA_MS, self._mama_wins, name='mama')

    def _stomp_mama(self, side):
        """Left and right have to take turns."""
        if self.mama >= MAMA_HITS or side == self.mama_side:
            return
        self.mama_side = side
        self.mama += 1
        won = self.mama >= MAMA_HITS
        if won:
            self.delay.remove('mama')
            self.squashed += 1
            self._score(MAMA)
        self._post('mama', stage='won' if won else 'hit', hits=self.mama,
                   needed=MAMA_HITS, side=side)
        if won:
            self.delay.add(1500, self._over, name='over')

    def _mama_wins(self):
        self._post('mama', stage='lost', hits=self.mama, needed=MAMA_HITS,
                   side=0)
        self.mama = MAMA_HITS       # no more stomping
        self.bites = 0
        self.delay.add(1500, self._over, name='over')

    def _over(self):
        self.playing = False
        for number in list(self.living):
            self._gone(number)
        self.delay.remove('arrive')
        spotless = self.bites == BITES
        if spotless:
            self._score(SPOTLESS)
        self.player['roach_motel_best'] = max(
            self.player['roach_motel_best'], self.total)
        self._post('over', total=self.total, squashed=self.squashed,
                   caps=self.caps, spotless=int(spotless))
        self.delay.add(OVER_MS, self.stop, name='over')
