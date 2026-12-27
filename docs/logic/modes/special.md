S.P.E.C.I.A.L. and the Battle of Hoover Dam
===========================================

S.P.E.C.I.A.L.
--------------

`modes/special` (priority 108, every ball; code `modes/special/code/special.py`)
keeps the letters in the player variables `special_mask` (bit 0 is S) and
`special_count`, for the whole game.

| Letter | Event |
| --- | --- |
| S STRENGTH | `hunt_creature_killed` |
| P PERCEPTION | `vats_shots_hit_complete` |
| E ENDURANCE | `radstorm_collected` |
| C CHARISMA | `quest_completed` |
| I INTELLIGENCE | `evac_super_collect`, `mutation_super_collect` |
| A AGILITY | `skill_shot_made` |
| L LUCK | `player_perks_earned` going up |

A letter's first event lights it, scores 50,000 (`LETTER_AWARD`) and posts
`special_letter_earned` (`letter`, `word`, `count`; not `name`, which is
the sound and slide players' own argument). Display 2's title row
(`scripts/special_letters.gd`) shows the letters, earned ones gold, all
seven flashing. Display 1's pop-up and its sound wait for
`special_letter_show` (same arguments), posted once the big pop-ups listed
in `POPUPS` (the feat's own, a quest's intro or result, ...) have cleared,
one letter at a time. Letters still waiting when the ball ends or the Dam
starts don't pop up, but still count. The pop-up
(`widgets/special_letter.tscn`) is one row under the score, right of BALL,
where no other HUD draws, in the high score initials' font. No letters are earned while the Dam runs.

The seventh sets `dam_lit` and posts `hoover_dam_lit`. The scoop crosshair
flashes gold (modes/quests, which owns the crosshair lights; red for the
Great War wins if both are lit). The `hoover_dam_hold` ball hold
(special.yaml) holds the scoop ball to start the Dam, with the same
conditions as the Great War's hold plus the war not being lit or running.
The vending machine's hold is off while either wizard is lit.

The Battle of Hoover Dam
------------------------

`modes/hoover_dam` (priority 400; code `modes/hoover_dam/code/hoover_dam.py`)
starts on `ball_hold_hoover_dam_hold_held_ball` and is built like the Great
War (see that page): a 4 second intro, then `hoover_dam_go` releases the
ball and starts `hoover_dam_multiball` (3 balls, vault first, 20s save).

The crosshairs `cross1`-`cross7` are S-P-E-C-I-A-L. The next letter
flashes gold (`next` is its index), the ones spelled this round are solid
blue. The right crosshair pays `LETTER_HIT` (100,000) x its place x
`dam_round`; after L the vault (`cross3`) flashes gold and pays `DAM_SUPER`
(3,000,000) x `dam_round`, then the round goes up and S is next again.
Jackpots post `hoover_dam_message` and `hoover_dam_jackpot` (`kind`
`letter` or `super`); each new target posts `hoover_dam_target`.

While it runs the same things are held off as for the Great War (quests'
`BLOCKERS`, the hunt, Radstorm and VATS counters, mutation multiball, the
vault lock, Creature Hunt and Radstorm stop), and the radio plays
`big_iron`. It ends on `multiball_hoover_dam_multiball_ended` or
`ball_will_end`: `special_mask`, `special_count` and `dam_lit` go back to
0, `dams` goes up by 1 and `hoover_dam_ended` (`total`, `rounds`) shows
`hoover_dam_over`.
