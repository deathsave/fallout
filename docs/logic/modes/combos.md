Combos
======

`modes/combos` (priority 105) runs every ball and pays for different ramps
shot one after another.

- A ramp starts a chain. A **different** ramp within `WINDOW` (5 seconds) adds
  to it and pays `VALUE` (25,000) times the chain's length, up to `MAX_SIZE`
  (4): 50,000, 75,000, then 100,000 a ramp.
- The same ramp again starts a new chain from that ramp, since the right ramp
  has its own streak ([base](base.md)). Within `BOUNCE` (1 second) it's
  taken for the same ball and ignored.
- With more than one ball in play there are no combos, and the chain is lost.
- It scores with source `combos`, so Bloody Mess, power armor and the
  Mysterious Stranger count it like any other score.

While a chain is open, the ramps that would add to it flash cyan, faster for the
last `HURRY` (1.5) seconds. They go out with the window and as a multiball
starts. A ramp with something else to collect flashes both colours in turn
([shot lights](shot-lights.md)).

Each combo sets `combo_size` and `combo_value`, adds 1 to `combos_made` and
posts `combo_awarded` (`size`, `value`) for the pop-up (`widgets/combo.tscn`),
the sound and the light show.

Tests: `tests/test_combos.py`. `tests/machine_test_case.py` turns combos off
(`COMBOS`) for every other test, as many hit ramps close together.
