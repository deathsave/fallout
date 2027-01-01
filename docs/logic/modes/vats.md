V.A.T.S.
========

`modes/vats/config/vats.yaml` (priority 200) starts when
`vats_bank_counter` in base completes. That takes `vats_drops_needed` full
drops of the V-A-T-S targets: 1 for a player's first V.A.T.S. of the game, then
2 (`vats_played`), or 1 while Percepti-Bobble runs.

- One of seven crosshair shots is lit at random (`random_event_player`, never
  the same one twice in a row). Only the lit shot counts, and its crosshair
  insert shows amber. It hops to the next shot along every 4 seconds
  (`vats_hop_timer`), faster after each hit.
- `vats_timer` counts down from 30 seconds. A hit resets the timer and lights
  a different crosshair.
- A hit scores the hit chance (`vats_chance_timer`, 95% down to 20%) of
  `vats_hit_value`: 50,000, then 25,000 more for each hit.
- `vats_hit_count` completes after 4 hits and posts
  `vats_shots_hit_complete`: 150,000 points, and the mode stops.
- The mode also stops when the timer runs out.
- `vats_ball_save` saves every drain while the mode runs. The stim pack is
  paused meanwhile.
- `vats_slide` takes over display 2; the score stays on display 1.

| Crosshair | Shot |
| --- | --- |
| `cross1` | left spinner |
| `cross2` | left ramp |
| `cross3` | vault lock |
| `cross4` | center ramp (the center spinner doesn't count) |
| `cross5` | scoop |
| `cross6` | right ramp |
| `cross7` | right spinner |

The completion sound plays from base mode, because this mode stops on the same
event.
