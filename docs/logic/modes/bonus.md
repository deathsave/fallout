End-of-Ball Bonus
=================

`modes/bonus/config/bonus.yaml` configures MPF's built-in bonus mode
(`mpf.modes.bonus`), which starts on `ball_ending` at priority 500 and holds
the ball end until it's done.

Entries
-------

| Entry | Player variable | Score each |
| --- | --- | --- |
| `loops` | `loops` | 1,000 |
| `caps` | `caps_collected` | 100 |

The values are placeholders. Each entry is shown for 2 seconds
(`display_delay_ms`), and an entry worth 0 is skipped. Then the total is added
to the score. A tilted ball gets no bonus.

The bonus doesn't reset `loops` or `caps_collected`: both are running totals
for the game, so they're counted again on every ball.

Display
-------

`slides/bonus_slide.tscn` plays on display 1 on `bonus_start`. Each
`bonus_entry` event updates it (`action: update`) with the entry's `text` and
`score`, and an `MPFConditionalChildren` node switches between the entry,
subtotal, multiplier and total layouts by the event's `entry`. The slide goes
when the mode stops.
