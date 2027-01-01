Base Mode
=========

`modes/base/config/base.yaml` starts with every ball (`ball_started`, priority
100) and holds most of the game: scoring, caps, the rad and med meters, the
vault lock and both multiballs.

Ball Saves
----------

- `ball_start_ball_save` - 10 seconds (plus a 2 second grace period), timed
  from when the ball leaves the shooter lane.
- `stim_pack` - no time limit. Enabled when the med meter fills, it saves the
  drain that would end the ball (`only_last_ball`), so a multiball drain
  doesn't use it up. It waits for the ball start save to finish, and pauses
  during V.A.T.S., which saves every drain itself.

Spinners
--------

All three spinners score 100 a spin and count toward caps (`caps_counter`, 1
cap per 5 spins). Each also drives a meter:

| Spinner | Shot | Meter |
| --- | --- | --- |
| Right | `rad_spin` | `rad_level_counter`: 10 spins per rad level (5 with Percepti-Bobble), 10 levels |
| Left | `med_spin` | `med_spin_sequence`: 15 spins per med level, 5 levels |
| Center | `gun_spin` | sound only (`gat`) |

The meters are state machines (`rad_meter_status`, `med_meter_status`) that
persist across balls. Each level plays a `rad_levelN_show` / `med_levelN_show`
on the inserts.

- A full rad meter posts `rad_meter_full`, which starts mutation multiball (see
  [Mutation Multiball](mutation-multiball.md)) and resets the meter.
- A full med meter posts `med_meter_full`, which enables the `stim_pack` ball
  save. The meter resets when the stim pack saves a ball.

Caps
----

The player variable `caps_collected` (shown on display 2) is the player's
money for the [vending machine](vending.md).

- `caps_counter` collects 1 cap per 5 spins on any spinner.
- The five cap inserts (`cap_left`, `cap_center`, `cap_right`, `capin_left`,
  `capin_right`) are shots with the `cap` profile: lit white at the start of
  every ball, 5 caps on a lit hit, then out and disabled. `cap_left`,
  `cap_center` and `cap_right` are the left, center and right spinners: the
  first spin of a lit one collects, and the rest of that spin is ignored.
  `capin_left` and `capin_right` are the inlanes (`s_left_cap`,
  `s_right_cap`).
- Each stand-up hit posts `cap_relight`, which relights the first unlit cap in
  order (left, center, right, left inlane, right inlane).

V-A-T-S Drop Targets
--------------------

Each drop target sets a player variable (`vats_letter_v` etc.) to its letter
while it's down, so display 2 shows which letters are left. Each insert turns
green while its target is down. With all four down the
`drop_target_bank_vats_down` event counts toward [V.A.T.S.](vats.md):
one full drop starts the first of the game, and two start each one after that.

Scoop Flash
-----------

Before every scoop kick during a game, all the inserts and slingshot lights
flash white three times (the `scoop_eject_flash` show, about 0.8 seconds), so
the player can see the ball coming. A `queue_relay_player` holds the scoop's
`balldevice_bd_scoop_ball_eject_attempt` until the show posts
`scoop_flash_done`. When a mode is holding the ball (the store, an intro), the
flashes come once it lets go. If base stops mid-flash the ball is kicked anyway.

Tests: `tests/test_scoop_flash.py`.

Display 2
---------

While only base runs, display 2 shows the `status_monitor` slide: caps, loops
and the V-A-T-S letters. V.A.T.S. and mutation multiball take it over at higher
priority.
