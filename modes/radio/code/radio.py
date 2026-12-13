"""Galaxy News Radio: the songs that play while nothing else has music."""

import random

from mpf.core.mode import Mode

# The station's songs: (sound, title, artist, length in seconds). The
# sounds are in sounds/music; radio.yaml plays each on radio_play_<sound>.
SONGS = (
    ('guitar', 'JOHNNY GUITAR', 'PEGGY LEE', 188),
    ('heartaches', 'HEARTACHES BY THE NUMBER', 'GUY MITCHELL', 167),
    ('love_me', 'LOVE ME AS THOUGH THERE WERE NO TOMORROW', 'NAT KING COLE',
     167),
    ('sin_lie', "IT'S A SIN TO TELL A LIE", 'THE INK SPOTS', 157),
    ('sin', "IT'S A SIN", 'EDDY ARNOLD', 146),
    ('jingle', 'JINGLE JANGLE JINGLE', 'KAY KYSER', 197),
    ('movin', "I'M MOVIN' OUT", 'THE ROUES BROTHERS', 175),
    ('under', "GOIN' UNDER", 'DARRELL PERRY & TOMMY SMITH', 177),
    ('happy', 'HAPPY TIMES', 'BERT WEEDON', 117),
    ('maybe', 'MAYBE', 'MARK MORGAN', 171),
    ('bounce', 'SLOW BOUNCE', 'GERHARD TREDE', 124),
    ('hallo', 'HALLO MISTER X', 'GERHARD TREDE', 129),
    ('manhattan', 'MANHATTAN', 'GERHARD TREDE', 81),
    ('swing', 'AMERICAN SWING', 'GERHARD TREDE', 95),
)

# Modes with their own music, which takes over from the radio while they
# run (radio.yaml plays it on radio_mode_music_<sound>). The first running
# one in this list wins.
QUEST_MODES = ('quest_hack', 'quest_lockpick', 'quest_sneak', 'quest_fat_man',
               'quest_caravan', 'quest_water_chip', 'quest_ghouls',
               'quest_settlement')
MODE_MUSIC = (
    ('great_war', 'crawlout'),
    ('hoover_dam', 'big_iron'),
    ('vats', 'combat_ready'),
    ('mutation_jackpot', 'combat_ready'),
    ('vault_evacuation', 'combat_ready'),
    ('creature_hunt', 'combat_ready'),
    ('deathclaw', 'combat_ready'),
    ('radstorm', 'combat_ready'),
) + tuple((mode, 'combat_ready') for mode in QUEST_MODES)

# a song with less than this many seconds left is skipped on resume
TAIL = 10

# the now-playing note waits this long, so display 1's ball slide (which
# comes up just after ball_started) is there for it
ANNOUNCE_MS = 1000


class Radio(Mode):

    """Plays the station through every ball, in a shuffled order.

    The radio keeps its place: when mode music takes over, or the ball
    ends, the song stops and is picked up again where it left off (unless
    it was nearly over). A song that plays to its end posts
    radio_song_ended (radio.yaml) and the next one starts. When the whole
    list has played it's shuffled again. The station is the machine's, so
    it carries on across players and games.
    """

    def mode_init(self):
        self.order = []
        self.index = 0
        self.position = 0.0     # seconds into the current song
        self.started = None     # clock time it (re)started playing
        self.music = None       # the mode music playing, if any

    def mode_start(self, **kwargs):
        del kwargs
        self.music = None
        self.started = None
        if not self.order:
            self._shuffle()
        for mode, _ in MODE_MUSIC:
            self.add_mode_event_handler('mode_{}_started'.format(mode),
                                        self._update)
            self.add_mode_event_handler('mode_{}_stopped'.format(mode),
                                        self._update)
        self.add_mode_event_handler('radio_song_ended', self._song_ended)
        self._update()

    def _shuffle(self):
        last = self.order[-1] if self.order else None
        self.order = list(range(len(SONGS)))
        random.shuffle(self.order)
        # never the same song twice in a row across a reshuffle
        if len(self.order) > 1 and self.order[0] == last:
            self.order.append(self.order.pop(0))
        self.index = 0
        self.position = 0.0

    def song(self):
        return SONGS[self.order[self.index]]

    def _wanted_music(self):
        for mode, sound in MODE_MUSIC:
            if self.machine.modes[mode].active:
                return sound
        return None

    def _update(self, **kwargs):
        del kwargs
        wanted = self._wanted_music()
        if wanted is not None and wanted == self.music:
            return
        self._pause_song()
        self.music = wanted
        if wanted:
            self.machine.events.post('radio_mode_music_' + wanted)
        else:
            self._play_song()

    def _pause_song(self):
        if self.started is not None:
            self.position += self.machine.clock.get_time() - self.started
            self.started = None

    def _advance(self):
        self.index += 1
        self.position = 0.0
        if self.index >= len(self.order):
            self._shuffle()

    def _play_song(self):
        if self.position > self.song()[3] - TAIL:
            self._advance()
        sound, title, artist, _ = self.song()
        self.started = self.machine.clock.get_time()
        self.machine.events.post('radio_play_' + sound,
                                 start=round(self.position, 1))
        self.delay.reset(ANNOUNCE_MS, self._announce, 'radio_announce',
                         sound=sound, title=title, artist=artist,
                         resumed=self.position > 0)

    def _announce(self, **kwargs):
        self.machine.events.post('radio_now_playing', **kwargs)

    def _song_ended(self, **kwargs):
        del kwargs
        if self.music or self.started is None:
            return
        self.started = None
        self._advance()
        self._play_song()

    def mode_stop(self, **kwargs):
        del kwargs
        self._pause_song()
        self.music = None
