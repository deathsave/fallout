Deathclaw Alpha
===============

`modes/deathclaw/config/deathclaw.yaml` (priority 165) starts when
`alpha_drop_counter` in base completes: 3 full drops of the 3-bank
(`drop_target_bank_3bank_down`). The counter keeps its count per player from
ball to ball, and drops don't count during the fight, a multiball or a
wizard mode. `alpha_drops` holds the progress.

The fight is a loop on the 3-bank, which is the Alpha's armor:

- **Armored** (`alpha_cracked` 0): the ramps are dark. Any two of the
  targets going down (`drop_target_bank_3bank_mixed` with `down` 2) posts
  `alpha_armor_cracked`, and the bank resets 500ms later.
- **Cracked** (`alpha_cracked` 1): the three ramp shots (`alpha_left_ramp`,
  `alpha_center_ramp`, `alpha_right_ramp` on `cross2`, `cross4`, `cross6`)
  flash red, and `alpha_window_timer` counts up. Further bank drops are
  ignored. The bank also resets on a wound and as the armor grows back, so
  each try starts with all three up.
  - A ramp (`alpha_ramps_hit`) posts `alpha_wounded`: scores
    `alpha_wound_value`, takes 1 from `alpha_hp`, adds 10 seconds to
    `alpha_timer` (60, never more than 60) and goes back to armored.
  - `alpha_window_timer` reaching `alpha_window` posts
    `alpha_armor_regrown`: back to armored, no wound.
- `alpha_window` is set as the armor cracks: 7.5 seconds plus 2.5 per
  remaining HP, rounded down (15, 12, 10 for a 3 HP Alpha). `alpha_window_left` counts it down for the
  display.
- `alpha_wound_counter` completes when `alpha_hp_max` wounds land and posts
  `alpha_killed`: pays `alpha_bounty` in points, 1 cap per 40,000 of it,
  adds 1 to `alphas_killed` and 1 to `alpha_level` (up to 2).
- `alpha_timer` running out posts `alpha_escaped`: no bounty, and
  `alpha_level` stays put.
- A multiball or a wizard mode starting, or the ball ending, stops the
  fight the same way.
- With power armor's 2X waiting, the fight is the mode it doubles (`ALPHA`).
- The perk roulette (modes/perks) doesn't spin on the 3-bank while the
  fight runs.

| `alpha_level` | HP | Wound | Bounty | Caps |
| --- | --- | --- | --- | --- |
| 0 | 3 | 250,000 | 1,000,000 | 25 |
| 1 | 4 | 500,000 | 2,000,000 | 50 |
| 2 | 5 | 750,000 | 3,000,000 | 75 |

Display 1 shows `deathclaw_hud` for as long as the fight runs: the Alpha,
`alpha_msg` (what to shoot), a health bar (`scripts/alpha_health_bar.gd`,
one segment per HP), the seconds left in the window while the armor is
cracked, and the fight clock. `deathclaw_cracked` and `deathclaw_wounded`
pop up as the armor cracks and on each wound that doesn't kill. The kill
burst (`deathclaw_killed`), the escape popup (`deathclaw_escaped`) and the
kill sound are in base mode, because the fight stops on those events. The
radio plays the combat music during the fight.
