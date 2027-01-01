"""The base class of the eight crosshair quests (modes/quest_*)."""

from modes.quests.code.crosshairs import CrosshairMode


class Quest(CrosshairMode):

    """One quest: started by modes/quests, ends itself.

    Subclasses set KEY, TITLE, COLOR and TIME (seconds, or None for a
    quest that ends some other way), then fill in begin(), crosshair_hit()
    and, if needed, tick() (every second) and time_up().

    Display 1's quest HUD (widgets/quest_hud.tscn) shows the player
    variables quest_name, quest_info, quest_detail and quest_time; show()
    sets the middle two. quest_image is the picture beside them, KEY unless
    the quest changes it (scripts/quest_image.gd). A quest ends with complete() or fail(), which post
    quest_completed / quest_failed and then quest_ended; modes/quests moves
    the rotation on when it sees quest_ended. A quest stopped from outside
    (the ball ending, a multiball starting) posts quest_ended as it stops.
    """

    KEY = ''
    TITLE = ''
    COLOR = 'FFFFFF'
    TIME = 40

    def mode_start(self, **kwargs):
        del kwargs
        self.finished = False
        self.time_left = (self.TIME + self.player['quest_extra_time']
                          if self.TIME else 0)
        self.watch_crosshairs()
        self.player['quest_name'] = self.TITLE
        self.player['quest_image'] = self.KEY
        self.player['quest_time'] = self.time_left
        self.show('', '')
        self.machine.events.post('quest_started', quest=self.KEY)
        self.begin()
        self.delay.add(1000, self._tick, name='quest_tick')

    def _tick(self):
        if self.finished:
            return
        if self.TIME:
            self.time_left -= 1
            self.player['quest_time'] = max(self.time_left, 0)
        self.tick()
        if self.finished:
            return
        if self.TIME and self.time_left <= 0:
            self.time_up()
            if self.finished:
                return
        self.delay.add(1000, self._tick, name='quest_tick')

    def begin(self):
        """Called once, as the quest starts."""

    def tick(self):
        """Called every second."""

    def time_up(self):
        self.fail()

    def add_time(self, seconds):
        self.time_left += seconds
        self.player['quest_time'] = self.time_left

    # -- display and awards ------------------------------------------------

    def show(self, info, detail=''):
        self.player['quest_info'] = info
        self.player['quest_detail'] = detail

    def message(self, text):
        """A short popup over display 1 (widgets/quest_message.tscn)."""
        self.player['quest_msg'] = text
        self.machine.events.post('quest_message', quest=self.KEY)

    def score(self, points):
        if points > 0:
            self.player.add_with_kwargs('score', points, source=self.name)

    def complete(self, award, caps=0, result='QUEST COMPLETE'):
        if self.finished:
            return
        self.finished = True
        self.score(award)
        if caps:
            self.player['caps_collected'] += caps
        self.player['quest_last_award'] = award
        self.player['quest_result'] = result
        self.player['quests_completed'] += 1
        self.player['war_quests_won'] += 1      # a bigger BOMB (great_war)
        self._finale('hit_ripple')
        self.machine.events.post('quest_completed', quest=self.KEY,
                                 award=award)
        self._end()

    def fail(self, result='QUEST FAILED', award=0):
        if self.finished:
            return
        self.finished = True
        self.score(award)
        self.player['quest_last_award'] = award
        self.player['quest_result'] = result
        self.machine.events.post('quest_failed', quest=self.KEY, award=award)
        self._end()

    def _finale(self, show):
        self.machine.shows[show].play(
            priority=self.priority + 100, loops=0,
            show_tokens={'color': self.COLOR})

    def _end(self):
        self.machine.events.post('quest_ended', quest=self.KEY)
        self.stop()

    def mode_stop(self, **kwargs):
        super().mode_stop(**kwargs)
        if not self.finished:
            self.finished = True
            self.machine.events.post('quest_ended', quest=self.KEY)
