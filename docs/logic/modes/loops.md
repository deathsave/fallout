Loops
=====

`modes/loops` (priority 100) runs every ball and counts loops in the
`loops` player variable, a running total for the whole game. Display 2 shows
it, and the end-of-ball bonus (not written yet) will score it.

How a Loop Counts
-----------------

A loop is a hit on one side spinner (left or right), then a hit on the other
within 2 seconds. Each loop posts `loop_completed` with
`direction=left_right` or `right_left`.

A spinner registers many hits each time the ball passes through it, so only
the **first hit of a pass** counts. A hit starts a new pass only when that
spinner has been quiet for 0.5 seconds. That first hit either completes a loop
the other spinner started, or starts the 2 second timer. The pass that
completes a loop doesn't start a new one. The center spinner doesn't count.

Tuning
------

The timing is in `modes/loops/code/loops.py`:

- `LOOP_TIME` (2 seconds) - how long the ball has to reach the other spinner.
- `PASS_GAP` (0.5 seconds) - how long a spinner must be quiet before a hit
  starts a new pass. Raise it if one pass counts twice; lower it if separate
  passes merge.
