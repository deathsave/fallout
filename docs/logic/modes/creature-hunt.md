Creature Hunt
=============

`modes/creature_hunt/config/creature_hunt.yaml` (priority 160) starts when
`hunt_spin_counter` in base completes: 30 center spinner spins
(`hunt_spins_needed`; 15 while Percepti-Bobble runs). The counter keeps its
count per player from ball to ball, and spins don't count during a hunt,
VATS or a multiball. `hunt_spins` shows the progress on display 2.

- When the hunt starts, `code/creature_hunt.py` lights one crosshair shot
  per HP (`hunt_hp_max`), picked at random from the six crosshairs other than
  the center ramp. The lit crosshairs pulse red (`hunt_creature_lit`) and
  stay put for the whole hunt.
- Hitting a lit shot scores `hunt_hit_value`, takes 1 from `hunt_hp`, adds 5
  seconds to `hunt_timer` (40 seconds, never more than 40) and puts that shot
  out. Unlit shots don't count.
- `hunt_wound_counter` completes when the creature's HP runs out
  (`hunt_hp_max`) and posts `hunt_creature_killed`. That pays `hunt_bounty`
  in points, adds 1 cap per 10,000 of bounty, adds 1 to
  `creatures_killed` and moves `hunt_level` one step up the ladder.
- When `hunt_timer` runs out the mode posts `hunt_escaped`: no bounty, and
  `hunt_level` stays put, so the same creature comes back next time.
- `hunt_ball_save` saves one drain in the first 10 seconds, before a stim pack
  would be used. It goes off with the hunt.
- A multiball starting, or the ball ending, stops the hunt the same way.
- With power armor's 2X waiting, the hunt is the mode it doubles (`HUNT`).

| `hunt_level` | Creature | HP | Hit | Bounty | Caps |
| --- | --- | --- | --- | --- | --- |
| 0 | RADROACH | 2 | 20,000 | 50,000 | 5 |
| 1 | BLOATFLY | 2 | 40,000 | 100,000 | 10 |
| 2 | MOLE RAT | 3 | 60,000 | 150,000 | 15 |
| 3 | MIRELURK | 3 | 80,000 | 200,000 | 20 |
| 4 | RADSCORPION | 4 | 100,000 | 250,000 | 25 |
| 5 | DEATHCLAW | 5 | 120,000 | 300,000 | 30 |

After the first Deathclaw, every hunt is a Deathclaw.

| Crosshair | Shot |
| --- | --- |
| `cross1` | left spinner |
| `cross2` | left ramp |
| `cross3` | vault lock |
| `cross5` | scoop |
| `cross6` | right ramp |
| `cross7` | right spinner |

The center crosshair (`cross4`, center ramp) is never used.

Display 1 shows `creature_hunt_hud` (creature, HP, bounty, seconds left)
for as long as the hunt runs, with the creature's picture on the left
(`scripts/creature_image.gd` loads `images/creatures/<name>.png`, e.g.
`mole_rat.png`; a creature with no picture just shows none), and `creature_hunt_hit` on each wound that
doesn't kill. The kill burst (`creature_killed`), the escape popup
(`creature_escaped`) and the kill sound are in base mode, because the hunt
stops on those events.
