Mutation Multiball
==================

Starting It
-----------

A full rad meter posts `rad_meter_full`. Base mode has two multiball devices
for it, because MPF always empties a multiball's `ball_locks` first:

- `mutation_multiball` - 2 balls, the extra one from the trough, when the
  trough has a ball.
- `mutation_vault_multiball` - 2 balls, taking the extra one from the vault
  (`bd_lock`) when the trough is empty.

Both have a 10 second shoot again, play `mutation_multiball_show`, and show
Fallout clips on display 2.

Mutation Jackpot
----------------

`modes/mutation_jackpot/config/mutation_jackpot.yaml` (priority 150) runs for
as long as either mutation multiball does.

- Every right spinner spin adds 500 to the `mutation_jackpot` player variable.
- Only the center ramp collects it: `mutation_jackpot_collect` scores the
  jackpot, then `mutation_jackpot_reset` sets it back to 0. The right spinner
  has to build it up again before the ramp pays again.
- The center ramp crosshair flashes red only while there's a jackpot to
  collect.
- The live jackpot shows on display 1 too.
