Karma
=====

`modes/karma/config/karma.yaml` (priority 125) runs every ball, from
`ball_started`, with the menu's logic in `modes/karma/code/karma.py`. The
menu only opens on each player's first ball; the side chosen there holds
for the rest of that player's game.

The menu
--------

- At the start of a ball, if the player hasn't decided yet
  (`karma_decided` 0, so their first ball), the mode sets `karma` to
  `NEUTRAL`, `karma_pick` to empty and `karma_choosing` to 1: the menu is
  open. On later balls it does nothing, and `karma` keeps its value.
- A flipper press closes it: `s_left_flipper_active` chooses `GOOD`,
  `s_right_flipper_active` `EVIL`, both together `NEUTRAL`. The first
  press waits `BOTH_FLIPPERS_MS` (300 ms) for the other flipper; if it
  comes, `NEUTRAL`, if not, the first press's side. Plunging
  (`s_shooter_lane_inactive`) with the menu still open chooses a press
  that's still waiting, or else `NEUTRAL`.
- Closing sets `karma` and `karma_pick`, sets `karma_decided` to 1 and
  `karma_choosing` to 0, and posts `karma_chosen` (`karma`).
- The skill shot's flipper handlers (`modes/skill_shot`) only move the
  crosshair while `karma_choosing` is 0. Karma's flipper handlers are
  registered below the skill shot's priority (`FLIPPER_PRIORITY`), so the
  press that chooses karma finds the menu still open there and doesn't
  also move the crosshair.
- Start isn't used, so on ball 1 it still adds players with the menu open.

What each side pays
-------------------

- **+50%**: a `variable_player` on `player_score` adds half the change
  again when the score came from that side's modes. MPF tags each score
  change with the mode that made it (`source`):
    - `GOOD`: the eight quest modes (`quest_hack` ... `quest_settlement`)
      and `vault_evacuation`.
    - `EVIL`: `vats`, `creature_hunt` and `deathclaw`.

  The boost itself is scored from `karma`, so it doesn't boost itself.
  Points scored for those modes from base mode (`source` `base`) aren't
  boosted.
- **Deeds**: on the chosen side, each of these adds 10 to `caps_collected`
  and 1 to `karma_deeds`:
    - `GOOD`: `quest_completed`.
    - `EVIL`: `vats_shots_hit_complete`, `hunt_creature_killed`,
      `alpha_killed`.

  `karma_deeds` is a game total, paid 25,000 apiece in the end-of-ball bonus
  (the `karma` entry in `modes/bonus`).
- **Vending machine**: `GOOD` pays 20% less and `EVIL` can rob it
  (`modes/vending_store`, see [Vending Machine](vending.md)).
- **Callouts**: `callout_good_*` and `callout_evil_*` in `modes/callouts`, as
  the side is chosen, at the start of later balls, and on a quest won, a
  creature killed, V.A.T.S. finished and an Alpha killed. `NEUTRAL` has none.

Displays
--------

- Display 1: `widgets/karma_menu.tscn` (`scripts/karma_menu.gd`) is added
  to `base_slide` while `karma_choosing` is 1, over the skill shot prompt.
  `GOOD`, `NEUTRAL` and `EVIL` boxes sit side by side, all half lit
  (`karma_pick` is empty while it's open). On `karma_chosen` it goes, and `widgets/karma_chosen.tscn` ("GOOD KARMA")
  shows for 1.5 seconds, with a sound (`objective` for GOOD,
  `claw_injured` for EVIL).
- Display 2: `slides/status_monitor.tscn` shows `karma` at the top left.
- NEUTRAL's penalty: on `game_will_end` (a machine handler set up in
  `mode_init`, since karma stops with each ball) every NEUTRAL player loses
  10% of their score, rounded down to 50s, kept in `neutral_penalty`. High
  scores and the match number see what's left. Nothing shows it during
  the game: the match (`modes/match/code/match.py`) first posts
  `neutral_penalty` (`first`, `player`, `penalty`, `score`) for each one
  and display 1 shows `slides/neutral_penalty.tscn` (NEUTRAL, NO ONE LIKED
  THAT, -10% SCORE) for 3 seconds each.

Tests: `tests/test_karma.py`. Other tests plunge without pressing a flipper,
so they play NEUTRAL and, until the game ends, karma changes none of their
scores (`tests/test_high_score_timer.py` makes its player GOOD, so the
score it enters is the one it set);
`tests/test_skill_shot.py`'s `start_game` makes the karma press first.
