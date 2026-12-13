Maintenance
===========

Volume and resets for the operator, with no service buttons: the machine
has none, so MPF's own service mode (built for enter / escape / up / down
buttons) isn't used.

Getting in and out
------------------

- In **attract mode**, hold **both flipper buttons for 5 seconds**. The
  `maintenance_combo` combo switch in `modes/attract/config/attract.yaml`
  posts `maintenance_enter`, which starts `modes/maintenance` (priority
  1000, not a game mode). A single flipper press still pages the tips on
  display 2, and the hold does nothing during a game.
- **EXIT** (once Start is let go, so its release can't start a game), or 60 seconds with no button pressed (`IDLE_TIMEOUT_MS`), posts
  `maintenance_exit` and the mode stops.
- While it's open, Start never starts a game: the mode answers
  `request_to_start_game` with False.

The menu
--------

The flippers move up and down; Start picks.

| Item | What it does |
| --- | --- |
| VOLUME | Start, then each flipper turns the master volume down / up 5% (0-100%), with a sound at the new level; Start again returns to the menu. It sets the `master_volume` machine variable, which GMC applies to its Master bus and MPF saves in `data/machine_vars.yaml`. |
| RESET HIGH SCORES | Start, then **Start again to confirm** (a flipper cancels). Copies `data/high_scores.yaml` to `data/high_scores.yaml.bak-<date-time>`, then posts `high_scores_reset`: MPF's high score mode loads the defaults from `modes/high_score`, updates the attract mode list and saves. |
| RESET AUDITS | The same for `data/audits.yaml`, posting `auditor_reset`. |
| EXIT | Closes the menu. |

To undo a reset, stop the game and copy the `.bak-` file back over the
original.

Display
-------

`slides/maintenance.tscn` (`scripts/maintenance_menu.gd`) plays on display 1
while the mode runs. The mode tells it what to draw through machine
variables (`config/common.yaml`, not saved): `maint_index` (the item picked),
`maint_state` (`menu`, `volume` or `confirm`), `maint_volume` (%) and
`maint_message` (e.g. HIGH SCORES RESET, for 2.5 seconds).

Tests: `tests/test_maintenance.py`. The backup is patched out there, so
tests never copy the real data files.
