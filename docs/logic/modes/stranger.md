The Mysterious Stranger
=======================

`modes/stranger/config/stranger.yaml` (priority 170) runs every ball, with
its logic in `modes/stranger/code/stranger.py`.

- It hooks the switches of the three ramps and the scoop (`s_left_ramp`,
  `s_center_ramp`, `s_right_ramp`, `s_scoop`) directly, so its handler runs
  as the switch closes, before any of the shot's scoring (which all happens
  in event handlers afterwards).
- Each of those hits has a `CHANCE` (0.05, 1 in 20) of bringing him out,
  unless he turned up less than `COOLDOWN` (60) seconds ago, or the Great
  War or the Battle of Hoover Dam is running.
- When he does, the score at that moment is kept, and `SETTLE_MS` (300ms)
  later he pays twice what the score went up by in between, so the shot
  is worth triple; never less than `MINIMUM` (100,000). The award is scored
  with source `stranger`, so Bloody Mess and power armor's 2X double it
  like any other score.
- He sets `stranger_value` (what he paid) and adds 1 to `strangers_met`,
  then posts `stranger_appeared` (`value`): display 1 shows the
  `stranger_appeared` popup (his perk card, bullet holes) for 2.5 seconds,
  with a gunshot and a gold light show.
- The cooldown is the machine's: it carries across balls and players.

The perk roulette's MYSTERIOUS STRANGER perk (modes/perks) is separate: it
pays a flat 100,000.

Tests: `tests/machine_test_case.py` sets his chance to 0 for every test
(`STRANGER_CHANCE`), so a surprise 100,000 can't upset another test's
score; `tests/test_stranger.py` sets it back to his real chance.
