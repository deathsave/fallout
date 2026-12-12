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

- Every right spinner spin adds `mutation_spin_value` to the
  `mutation_jackpot` player variable: 5,000 to start.
- Any of the three ramps collects it: `mutation_jackpot_collect` scores the
  jackpot, then `mutation_jackpot_reset` sets it back to 0. The right spinner
  has to build it up again before a ramp pays again.
- The ramp crosshairs flash orange only while there's a jackpot to collect.
- Every collect goes up a level (`mutation_level`), and spins are worth more:
  MUTATED 5,000, GLOWING 7,500, FERAL 10,000, BEHEMOTH 15,000.
- A collect at BEHEMOTH lights the scoop for 10 seconds for a super jackpot
  of 3 times the jackpot just collected.
- The live jackpot shows on display 1 too.
