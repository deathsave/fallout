"""Tests Galaxy News Radio (modes/radio): songs, mode music, its place."""

from modes.radio.code.radio import SONGS
from tests.test_vault_multiball import BallHelpers

SOUNDS = [song[0] for song in SONGS]


class TestRadio(BallHelpers):

    def setUp(self):
        super().setUp()
        self.plays = []         # (sound, start) for every radio_play_*
        self.times = []         # the clock time of each
        for sound in SOUNDS:
            self.machine.events.add_handler(
                'radio_play_' + sound, self._played, sound=sound)
        for sound in ('combat_ready', 'crawlout'):
            self.mock_event('radio_mode_music_' + sound)

    def _played(self, sound, start, **kwargs):
        del kwargs
        self.plays.append((sound, start))
        self.times.append(self.machine.clock.get_time())

    def playing_for(self):
        """Seconds the last song has played (since its play, plus start)."""
        return self.plays[-1][1] + self.machine.clock.get_time() - self.times[-1]

    def radio(self):
        return self.machine.modes['radio']

    def test_a_song_plays_when_the_ball_starts(self):
        self.mock_event('radio_now_playing')
        self.start_game_and_plunge()
        self.assertModeRunning('radio')
        self.assertEqual(1, len(self.plays))
        sound, start = self.plays[0]
        self.assertEqual(0, start)
        self.assertEventCalled('radio_now_playing')
        args = self._last_event_kwargs['radio_now_playing']
        self.assertEqual(sound, args['sound'])
        self.assertEqual(dict((s[0], s[1]) for s in SONGS)[sound],
                         args['title'])

    def test_a_song_that_ends_moves_to_the_next(self):
        self.start_game_and_plunge()
        first = self.plays[-1][0]
        self.post_event('radio_song_ended')
        self.advance_time_and_run(.1)
        second, start = self.plays[-1]
        self.assertNotEqual(first, second)
        self.assertEqual(0, start)

    def test_whole_station_plays_then_reshuffles(self):
        self.start_game_and_plunge()
        for _ in range(len(SONGS) - 1):
            self.post_event('radio_song_ended')
            self.advance_time_and_run(.1)
        self.assertEqual(sorted(SOUNDS), sorted(s for s, _ in self.plays))
        last = self.plays[-1][0]
        self.post_event('radio_song_ended')
        self.advance_time_and_run(.1)
        self.assertNotEqual(last, self.plays[-1][0])

    def test_mode_music_takes_over_and_the_song_carries_on(self):
        self.start_game_and_plunge()
        sound = self.plays[-1][0]
        self.advance_time_and_run(20)
        played = self.playing_for()
        self.post_event('logicblock_vats_bank_counter_complete')
        self.assertModeRunning('vats')
        self.assertEventCalled('radio_mode_music_combat_ready')
        # a song "ending" now is stale: nothing changes
        self.post_event('radio_song_ended')
        self.advance_time_and_run(5)
        self.machine.modes['vats'].stop()
        self.advance_time_and_run(.1)
        resumed, start = self.plays[-1]
        self.assertEqual(sound, resumed)
        self.assertAlmostEqual(start, played, delta=.5)

    def test_two_music_modes_play_their_music_once(self):
        self.start_game_and_plunge()
        self.post_event('logicblock_vats_bank_counter_complete')
        self.advance_time_and_run(.1)
        self.post_event('logicblock_hunt_spin_counter_complete')
        self.advance_time_and_run(.1)
        self.assertEventCalled('radio_mode_music_combat_ready', times=1)
        plays = len(self.plays)
        self.machine.modes['vats'].stop()
        self.advance_time_and_run(.1)
        self.assertEqual(plays, len(self.plays))     # the hunt's still on

    def test_the_great_war_has_its_own_music(self):
        self.start_game_and_plunge()
        self.post_event('logicblock_vats_bank_counter_complete')
        self.advance_time_and_run(.1)
        self.machine.modes['great_war'].start()
        self.advance_time_and_run(.1)
        self.assertEventCalled('radio_mode_music_crawlout')

    def test_next_ball_picks_up_the_song(self):
        self.start_game_and_plunge()
        sound = self.plays[-1][0]
        self.advance_time_and_run(30)
        played = self.playing_for()
        self.drain_ball()                   # the music stops as it drains
        self.assertModeNotRunning('radio')
        self.advance_time_and_run(15)
        self.assertEqual(2, self.machine.game.player.ball)
        self.assertModeRunning('radio')
        resumed, start = self.plays[-1]
        self.assertEqual(sound, resumed)
        self.assertAlmostEqual(start, played, delta=1.5)

    def test_a_nearly_finished_song_is_skipped(self):
        self.start_game_and_plunge()
        radio = self.radio()
        sound = self.plays[-1][0]
        length = dict((s[0], s[3]) for s in SONGS)[sound]
        radio.position = length - 5
        radio.started = None
        self.post_event('logicblock_vats_bank_counter_complete')
        self.advance_time_and_run(.1)
        self.machine.modes['vats'].stop()
        self.advance_time_and_run(.1)
        self.assertNotEqual(sound, self.plays[-1][0])
        self.assertEqual(0, self.plays[-1][1])
