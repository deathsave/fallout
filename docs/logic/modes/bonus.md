End-of-Ball Bonus
=================

`modes/bonus/config/bonus.yaml` configures MPF's built-in bonus mode
(`mpf.modes.bonus`), which starts on `ball_ending` at priority 500 and holds
the ball end until it's done.

Entries
-------

| Entry | Player variable | Score each |
| --- | --- | --- |
| `loops` | `loops` | 10,000 |
| `quests` | `quests_completed` | 50,000 |
| `creatures` | `creatures_killed` | 75,000 |
| `karma` | `karma_deeds` (modes/companions) | 25,000 |
| `caps` | `caps_collected` | 250 |

Each entry is shown for 1.5 seconds
(`display_delay_ms`), and an entry worth 0 is skipped. Then the total is added
to the score. A tilted ball gets no bonus.

The bonus doesn't reset any of them: loops, quests completed and creatures
killed are running totals for the game, and caps are the caps on hand, so
they're counted again on every ball.

Sounds
------

`sound_player` in `bonus.yaml` plays one clip per `bonus_entry`:
`bonus_count_1` to `_5` for the lines, a run of ticks and a bell that's higher
for each line down the list, with the caps jingling on theirs; then
`bonus_subtotal`, Dogmeat's `bark` with `bonus_multiplier`, and the
`bonus_total` fanfare. `tools/gen_bonus_sounds.py` makes the `bonus_*` clips.

Display
-------

`slides/bonus_slide.tscn` plays on display 1 on `bonus_start`. Each
`bonus_entry` event updates it (`action: update`) with the entry's `text` and
`score`, and an `MPFConditionalChildren` node switches between the entry,
subtotal, multiplier and total layouts by the event's `entry`. The slide goes
when the mode stops.
