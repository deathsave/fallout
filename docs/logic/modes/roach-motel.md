Rad Roach Motel
===============

The video mode: the scoop holds the ball and the flippers play a game on
display 1. Rad roaches scuttle in from both sides after the sandwich in the
middle of the room.

Opening it
----------

`modes/roaches` (priority 112, every ball; code `modes/roaches/code/roaches.py`)
counts feats in `roach_feats`: V.A.T.S. completed (`vats_shots_hit_complete`),
a quest won (`quest_completed`) and a creature killed (`hunt_creature_killed`).
The second one sets `roach_motel_open`, which lasts from ball to ball.

While it's open the scoop crosshair flashes green and the `roach_motel_hold`
ball hold is on. Both are off during V.A.T.S., Creature Hunt, the Deathclaw
Alpha, Radstorm, a quest, any multiball and the wizard modes, and while a
wizard mode is lit (it goes first). The mode's priority is above vending's, so
with both ready the motel gets the ball and the store gets the next one.

The game
--------

`modes/roach_motel` (priority 300; code `modes/roach_motel/code/roach_motel.py`)
starts on the held ball and takes about 35 seconds with its intro and results.
The numbers are constants at the top of the code.

| What | Pays |
| --- | --- |
| Rad roach | 2,000 x the streak, up to 5X |
| Golden roach (2 a game, faster) | 20,000 and 10 caps |
| Big Mama | 100,000 for 12 stomps, left and right in turn, in 5 seconds |
| Spotless (no bites, Big Mama down) | 100,000 |

- The left flipper stomps the left boot, the right flipper the right one. A
  boot squashes everything under it and is up again after 280 ms.
- Stomping nothing, or a roach reaching the sandwich, starts the streak over.
- Three bites and the sandwich is gone: the game ends without Big Mama.
- The cat (3 a game) must not be stomped. It pays nothing, starts the streak
  over and holds on to the boot for 1.5 seconds.
- Each game after a player's first is 10% faster, up to 40%.

The screen
----------

`slides/roach_motel.tscn` is drawn by `scripts/roach_motel.gd`, which follows
the mode's `roach_motel_*` events. The mode decides what was hit; the screen
works out each roach's place from the same distances (`PATH`, `BOOT_AT`,
`REACH`), and `tests/test_roach_motel.py` checks that they match. The room is
`images/hotelroom.jpg`, the shoes `images/roach_motel_shoe.png` and the roach `images/creatures/radroach.png`. The
sounds are `sounds/sfx/roach_*.wav`.
