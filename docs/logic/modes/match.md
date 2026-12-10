Match
=====

`modes/match` is MPF's built-in match mode (`mpf.modes.match`: priority
1000, starts on `game_ending` and holds the game end until it's done) with
our code, `modes/match/code/match.py` (`FalloutMatch`).

Numbers and odds
----------------

- A player's match number is the hundreds digit of their score, times
  10: 00-90. Every score here is a multiple of 50, so MPF's usual last two
  digits would only ever be 00 or 50.
- Each player has `match_percentage` (MPF's operator setting, 10 to start)
  percent of a chance to match, so 1 - (1 - p)^players overall. MPF's own
  formula, p to the power of the number of different numbers, makes any 2
  different numbers a sure match, so `_get_winner_number` replaces it.
- With no match, the number drawn is one nobody has.

Running
-------

1. `match_start` (`match_number0`-`match_number3`, two digits, empty for
   players not in the game) plays `slides/match_slide.tscn` on display 1.
   Its number (`scripts/match_roller.gd`) rolls through 00-90.
2. After `ROLL_SECS` (3), `match_has_match` or `match_no_match`
   (`winner_number`, `winners`, `result`: `MATCH - FREE GAME` or
   `NO MATCH`) updates the slide: the number lands and the result shows.
3. After `RESULT_SECS` (3) the mode ends and the game end carries on (high
   score entry, then attract).

The machine variable `match_number` is set to the number drawn. The
cabinet runs on free play (there's no credits setup and no knocker), so a
match awards nothing but the moment.
