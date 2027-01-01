High Scores and Records
=======================

`modes/high_score` is MPF's built-in high score mode with our code,
`modes/high_score/code/record_holders.py` (`RecordHolders`).

Besides the nine scores it keeps one record holder in each of four
categories, each named after the player variable it ranks:

| Category | Record | What it counts |
| --- | --- | --- |
| `caps_earned` | MOST CAPS | every cap gained, spent or not (set in base) |
| `creatures_killed` | MOST CREATURES | Creature Hunt kills |
| `quests_completed` | MOST QUESTS | quests won |
| `roach_motel_best` | BEST ROACH MOTEL | the best single visit this game |

A player is asked for initials once, whatever they've earned. Attract shows
`slides/show_records.tscn` after the high scores.

What Our Code Changes
---------------------

- MPF resets the whole saved table to the defaults if any category has fewer
  entries than its defaults, which is how a table saved before a category was
  added ends up. `_validate_data` fills the missing entries in from the
  defaults first, so the saved scores stay. A new category needs `defaults`.
- MPF asks a player who let the initials time out again for each category.
  `_ask_player_for_initials` asks them once.

Tests: `tests/test_record_holders.py`.
