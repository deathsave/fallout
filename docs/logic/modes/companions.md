Companions
==========

`modes/companions` (priority 125) runs every ball, from `ball_started`. Each
player picks a companion before their first ball and keeps them for the game.
The list is `COMPANIONS` in `modes/companions/code/companions.py`: key, name,
full name, side and perk text.

The menu
--------

- On a player's first ball (`companion_decided` 0) `companion_choosing` goes to 1
  and the `companion_pick*` variables show the first in the list.
- `s_left_flipper_active` and `s_right_flipper_active` go back and forward, and
  post `companion_browsed`. The skill shot doesn't use the flippers.
- Plunging (`s_shooter_lane_inactive`) takes the one showing: it sets
  `companion`, `companion_name` and `karma` (their side), and posts
  `companion_chosen` (`companion`, `karma`).
- Start isn't used, so on ball 1 it still adds players with the menu open.

Pictures
--------

Put each picture in `images/companions/` under the companion's key, as a PNG:

`dogmeat.png`, `codsworth.png`, `piper.png`, `preston.png`, `nick.png`, `curie.png`, `deacon.png`, `danse.png`, `cait.png`, `hancock.png`, `maccready.png`, `strong.png`, `x6_88.png`

They show in a square, filled and cropped from the middle, so square pictures
of 700x700 or more look best. `scripts/companion_image.gd` draws a plain figure
with an initial for anyone without one. Import new ones with
`godot --headless --path . --import`.

What each side pays
-------------------

- **+50%**: a `variable_player` on `player_score` adds half the change again when
  the score came from that side's modes. MPF tags each score change with the mode
  that made it (`source`):
    - `GOOD`: the eight quest modes (`quest_hack` ... `quest_settlement`) and
      `vault_evacuation`.
    - `EVIL`: `vats`, `creature_hunt` and `deathclaw`.

  The boost itself is scored from `companions`, so it doesn't boost itself.
  Points scored for those modes from base (`source` `base`) aren't boosted.
- **Deeds**: on the companion's side, each of these adds 10 to `caps_collected`
  and 1 to `karma_deeds`:
    - `GOOD`: `quest_completed`.
    - `EVIL`: `vats_shots_hit_complete`, `hunt_creature_killed`, `alpha_killed`.

  `karma_deeds` is a game total, paid 25,000 apiece in the end-of-ball bonus.
- **Vending machine**: GOOD gets 20% off and EVIL can rob it
  (see [Vending Machine](vending.md)).
- **Callouts**: `callout_good_*` and `callout_evil_*` (see
  [Callouts](callouts.md)).

The perks
---------

| Companion | Side | Perk | How |
| --- | --- | --- | --- |
| `dogmeat` | GOOD | Bonus multiplier starts at 2X | sets `bonus_multiplier` after base resets it |
| `codsworth` | GOOD | Starts with a stim pack | fills the med meter once, on ball 1 |
| `piper` | GOOD | 2 crosshairs light a quest | `quest_crosshairs_needed` held to 2 |
| `preston` | GOOD | 50,000 for every quest | on `quest_completed` and `quest_failed` |
| `nick` | GOOD | Quests last 10 seconds longer | `quest_extra_time`, read by `quest_base.py` |
| `curie` | GOOD | Med meter fills twice as fast | each level brings another |
| `deacon` | GOOD | Skill shots pay double | doubles `skill_shot_value` before base pays it |
| `danse` | GOOD | A fusion core with every ball | `power_armor_charge`, unless that would engage the armor |
| `cait` | EVIL | Robberies work 3 times in 4 | `CAIT_ROB_CHANCE` in `vending_store.py` |
| `hancock` | EVIL | A rad level every 7 spins | `rad_spins_needed` held to 7 |
| `maccready` | EVIL | V.A.T.S. always takes one drop | `vats_drops_needed` held to 1 |
| `strong` | EVIL | Hunt hits pay double | adds `hunt_hit_value` again, as `creature_hunt` |
| `x6_88` | EVIL | A creature every 20 spins | `hunt_spins_needed` held to 20 |

The held numbers can still go lower with Percepti-Bobble.

Displays
--------

- Display 1: `widgets/companion_menu.tscn` is on `base_slide` while
  `companion_choosing` is 1; then `widgets/companion_chosen.tscn` ("DOGMEAT JOINS
  YOU") shows for a second.
- Display 2: `slides/status_monitor.tscn` shows `companion_name` at the top left.

Tests: `tests/test_companions.py`. In other tests nobody joins (`COMPANIONS` in
`tests/machine_test_case.py`), so their scores aren't boosted.
