Vending Machine
===============

Caps (`caps_collected`) are the player's money.

Vending
-------

`modes/vending/config/vending.yaml` (priority 110) runs every ball.

- With at least 100 caps the vending insert lights and the `vending_hold` ball
  hold is enabled on the scoop.
- The hold is off during V.A.T.S. (which uses the scoop as a shot), a quest
  (from `quest_intro` to `quest_ended`) and any multiball (a held ball would stall it), and comes back on afterwards if
  the player still has 100 caps.
- A held ball starts the store.
- Dev keyboard: `g` adds 100 caps (`dev_add_caps`, see `gmc.cfg`). Nothing
  posts it on the cabinet. `config/store_test.yaml` starts players with 100
  caps for testing on the cabinet.

Vending Store
-------------

`modes/vending_store` (priority 300) shows the store on display 1 while the
ball is held. Its code is in `modes/vending_store/code/vending_store.py`.

- Left / right flipper: previous / next item.
- Start: buy the selected item. The price comes off `caps_collected`, the mode
  posts `vending_purchased_<item>` and `vending_purchased`, and the store
  closes. With too few caps, or an item that can't be used right now
  (`_unavailable`), the store stays open and shows the reason in place of
  the item's description.
- Both flippers held for half a second: close with no purchase.
- When the store closes, the ball is released from the scoop.
- With a GOOD companion everything costs `GOOD_PERCENT_OFF` (20%) less. The store still opens at 100
  caps.
- With an EVIL one there's one more entry, `ROB`, once per ball (`vending_robbed`, set
  back to 0 by `mode_vending_started`). With a chance of `ROB_CHANCE` (50%, or `CAIT_ROB_CHANCE`, 75%, with Cait) it
  posts `vending_robbed` (`item`) for a random item from `LOOT` that the player
  can use now; otherwise `vending_rob_failed` and `ROB_FINE` (50) caps come off.
  The result shows for `ROB_RESULT_MS` (2 seconds), then the store closes. A
  stolen item's `vending_purchased_<item>` posts as it closes, unless the ball
  is ending.

Items are in the `ITEMS` list in `vending_store.py`. What an item does goes in
YAML, on its `vending_purchased_<item>` event:

| Item | Caps | Effect | Where | Refused when |
| --- | --- | --- | --- | --- |
| `nuka_cola` | 100 | `nuka_timer` sets `nuka_time` to 30 and counts down; while it's above 0 every score (but the perks', power armor's and its own) is added again. `nuka_cola_active` widget on base_slide. | vending | `nuka_time > 0` |
| `stimpak` | 100 | Enables ball save `bought_stimpak` (no time limit, last ball only, 1 ball); stim inserts red while enabled. Disabled at `ball_will_end`. | vending | the save is enabled |
| `holotape` | 150 | `Quests._light_quest`: lights the next quest | quests | `quest_lit` or `quest_running` |
| `extra_ball` | 300 | Awards extra ball `eb_store` | base | `eb_store` can't be awarded (max 1 per game) |

Extra balls
-----------

`modes/base/config/base.yaml` has three `extra_balls`, each max 1 per game:
`eb_quests` (`quests_completed` reaches 4), `eb_hunt` (`creatures_killed`
reaches 3) and `eb_store`. Awarding posts `extra_ball_awarded` (EXTRA BALL
widget). While `extra_balls > 0` the `extra_ball_lit` show flashes
`shoot_again` orange at priority 200, over the ball save's lime. The extra
ball's `mode_base_started{is_extra_ball}` posts `shoot_again_ball` (SHOOT
AGAIN widget).

Tilt
----

`modes/tilt` is MPF's built-in tilt mode with our settings: switch `s_tilt`
(tag `tilt_warning`, placeholder input 3208-16), 3 warnings to tilt, 300ms
multiple-hit window, 5s settle time, warnings reset at `ball_will_end`. MPF
plays `slides/tilt.tscn` with WARNING / DANGER / TILT.
