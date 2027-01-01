Shot Lights
===========

`modes/shot_lights` runs every ball. Each shot has one crosshair insert, and the
modes' lights cover each other by priority, so a shot worth two things would only
show one of them. When two or more things count on a shot, this mode flashes
their colours on its crosshair in turn: 300ms each with 100ms of dark between
(`STEP_MS`, `ON_STEPS`). With one thing or none, it leaves the crosshair alone.

Every 100ms `claims()` lists what each shot would collect:

| From | Colour |
| --- | --- |
| Any `CrosshairMode`: white crosshairs, a lit quest, the running quest, combos, the wizard modes | what `set_light()` was given |
| V.A.T.S. target | amber |
| Deathclaw Alpha, armor cracked | red |
| Creature Hunt | red |
| Vault Evacuation ramps / the vault | green / yellow |
| Radstorm | yellow-green |
| Skill shot, window open | purple |
| Mutation jackpot / super / the right spinner | orange / magenta / cyan |
| Roach Motel open | green |

- Only what counts right now is listed: the white crosshairs are dark while a
  mode blocks them ([quests](quests.md)), so they don't take a turn then.
- A light that's only for show takes no turn: `set_light(collect=False)`, for
  Caravan Run's later legs and the letters already spelled at Hoover Dam.
- Two colours that would look alike (`ALIKE`) are told apart: the lower mode's
  shows as purple instead, or the next of `SPARES`. The Alpha and a Creature Hunt
  on the same ramp show red and purple.
- The colours go straight on the light, 10 above the priority of the highest
  mode there, so the hit bursts (40 and up) still show over them.

A new mode that lights crosshairs needs a line in `SHOT_MODES`, unless it's a
`CrosshairMode`.

Tests: `tests/test_shot_lights.py`.
