The Great War
=============

The wizard mode: `modes/great_war` (priority 400), code in
`modes/great_war/code/great_war.py` (`GreatWar`, a `CrosshairMode` like the
quests).

Lighting it
-----------

`Quests._advance` (modes/quests) adds 1 to `quests_played` every time a
quest ends, won, lost or ended with the ball. The eighth sets
`great_war_lit` and posts `great_war_lit`. While it's lit and nothing blocks
the crosshairs, the scoop crosshair (`cross5`) flashes red.

The `great_war_hold` ball hold (in `quests.yaml`) holds the scoop ball while
the war is lit. Like the vending machine's hold, it's off during VATS, a
quest (from `quest_intro` to `quest_ended`) and multiballs. The vending hold
is off while `great_war_lit` is set, so the war gets the ball.

Running
-------

`ball_hold_great_war_hold_held_ball` starts the mode. It shows the intro for
`INTRO_MS` (4 seconds), then posts `great_war_go`, which releases the scoop
ball and starts `great_war_multiball` (3 balls total, `ball_locks: bd_lock`
so the vault's balls go first, `shoot_again: 20s`).

| Stage | Lit | Shot | Pays (x `war_round`) |
| --- | --- | --- | --- |
| 1 BOMBS FALL | all 7 crosshairs, red | each crosshair once | 100,000 |
| 2 VAULT DOORS | `cross3`, yellow | vault (`balldevice_bd_lock_ball_entered`) | 500,000 |
| 3 THE BOMB | `cross5`, white | scoop | 2,000,000 + 250,000 x `war_quests_won` |

`war_quests_won` counts the quests won since the last war (`Quest.complete`
adds 1); the intro shows it and what THE BOMB pays (`war_bomb_line`).

After stage 3, `war_round` goes up by 1 and stage 1 starts again. Every
jackpot is scored with `source=great_war`, adds to `war_total`, sets
`war_msg` and posts `great_war_message` and `great_war_jackpot` (`kind`:
`bomb`, `vault` or `great_war`). Each new stage posts `great_war_stage`.

Display 1: `great_war_intro`, then the `great_war_hud` widget (`war_stage`,
`war_info`, `war_detail`, `war_round`), and `great_war_message` for each
jackpot. The music changes to `crawlout` for the war.

Blocking the rest
-----------------

While the mode runs:

- `great_war` is in the quests' `BLOCKERS`, so crosshair hits don't count
  towards a quest and the left ramp doesn't start one.
- The Creature Hunt, Radstorm and VATS counters in `base.yaml` don't count,
  and `rad_meter_full` doesn't start a mutation multiball.
- The vault lock `v_lock` is disabled (re-enabled on `mode_great_war_stopped`).
- Creature Hunt and Radstorm stop if they're running when it starts.

Ending
------

The mode stops on `multiball_great_war_multiball_ended` (down to one ball)
or `ball_will_end`. It then sets `quests_played`, `war_quests_won` and
`great_war_lit` back to 0, adds 1 to `great_wars` and posts `great_war_ended` (`total`, `rounds`);
`quests.yaml` shows `great_war_over` with the total.
