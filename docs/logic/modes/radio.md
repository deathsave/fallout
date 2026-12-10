Galaxy News Radio
=================

`modes/radio` (priority 105) runs from `ball_started` to `ball_will_end`.
The code is `modes/radio/code/radio.py` (`Radio`).

Songs
-----

`SONGS` lists the station's 14 songs from `sounds/music` with their title,
artist and length. They play in a shuffled order; when every song has
played the list is shuffled again (never repeating the last song first).
The station belongs to the machine, not the player or the game, so it
carries on across players and games.

The code posts `radio_play_<sound>` with `start` (seconds into the song).
`radio.yaml` plays the song on the **music** bus (solo: one track at a
time) from `start_at: start`, with `events_when_stopped:
radio_song_ended`. GMC only posts that when a song plays to its end, not
when it's cut off, so `radio_song_ended` moves the radio to the next song.

A second after a song starts (`ANNOUNCE_MS`, so display 1's `base_slide`
is up at the start of a ball), `radio_now_playing` (`sound`, `title`,
`artist`, `resumed`) shows the `radio_now_playing` widget on display 1 for
6 seconds.

Mode music
----------

`MODE_MUSIC` lists the modes with music of their own, in order of
precedence:

| Mode | Music |
| --- | --- |
| `great_war` | `crawlout` |
| `hoover_dam` | `big_iron` (so it's not a station song) |
| `vats`, `mutation_jackpot`, `vault_evacuation`, `creature_hunt`, `radstorm`, every `quest_*` | `combat_ready` |

On each of those modes starting or stopping the radio works out which
music should play. Mode music is posted as `radio_mode_music_<sound>`
(looping) and stops the song; when no music mode is left, the song plays
again from where it stopped.

Keeping its place
-----------------

The radio tracks how long the current song has played (`position`). When
mode music takes over or the ball ends (the song stops with the mode's
sound context), the time played is added on, and the song resumes from
there next time. A song within `TAIL` (10) seconds of its end is skipped
instead.

The bonus has no music; `better_go` still plays when base stops
(`config/common.yaml`).
