Quests
======

Small single-ball modes started by the crosshairs. `modes/quests` (priority
110, runs every ball) keeps the rotation; each quest is its own mode,
`modes/quest_<key>` (priority 170), started on `quest_start_<key>`.

The rules live in Python, not YAML:

- `modes/quests/code/crosshairs.py`: `CrosshairMode`, the crosshair map
  (which switch or event hits `cross1`-`cross7`; the center crosshair is
  the center ramp only), a 0.5 second debounce so a spinner pass counts
  once, and `set_light()`, which plays a `shows/quest_<style>.yaml` show
  (`solid`, `pulse`, `flash`, `fast`) on a crosshair in a colour.
- `modes/quests/code/quests.py`: `Quests`, the rotation, and `QUESTS`, the
  order with each quest's colour and intro line.
- `modes/quests/code/quest_base.py`: `Quest`, the base class: the clock
  (`quest_time`), the HUD lines, `score()` (tagged with the mode as its
  source, so Bloody Mess and power armor's 2X double it), `complete()` and
  `fail()`.
- `modes/quest_<key>/code/quest_<key>.py`: each quest's rules, with its
  numbers as constants at the top.

Rotation
--------

```mermaid
flowchart LR
    W[7 white crosshairs] -->|3 put out| L[quest lit:<br>quest_ready insert +<br>left ramp + scoop crosshairs flash]
    L -->|left ramp: post up<br>scoop: ball held| I[intro 3s]
    I -->|ball let go| Q[quest_start_key]
    Q -->|quest_ended| N[next quest,<br>all white again]
    N --> W
```

- A white crosshair hit sets its bit in `quest_hit_mask` and adds 1 to
  `quest_hits`; at `quest_crosshairs_needed` (3, or 2 with
  Percepti-Bobble) `quest_lit` goes to 1 and `quest_lit` posts.
- The left ramp, with a quest lit, sets `quest_running`, posts
  `quest_post_up` and `quest_intro`, and 3 seconds later
  `quest_post_down` and `quest_start_<key>`.
- The scoop does the same: `quest_scoop_hold` keeps the ball there until
  `quest_scoop_release`. `quest_scoop_on` / `quest_scoop_off` switch the hold.
  `quest_scoop` is 0 while the Great War, Hoover Dam or the Roach Motel waits at
  the scoop, which then has nothing to do with quests. The hold's priority puts
  it after the Roach Motel's and before the vending machine's.
- A ball that hit the scoop in the last `SCOOP_GAP` (2 seconds) is still in it, so
  the one that lights the quest can't start it too.
- `quest_reminder` posts 20 seconds after a quest lights (or the ball starts with
  one lit), then every 40, for the callout. It waits while something blocks the
  quest or the ball is held.
- `quest_ended` (from the quest, however it ended) clears the mask, moves
  `quest_next` on and relights the crosshairs. If a ball ends with
  `quest_running` still 1, the next ball does the same.
- While `skill_shot`, `vats`, `creature_hunt`, `radstorm`,
  `mutation_jackpot` or `vault_evacuation` runs, crosshair hits are
  ignored and the white crosshairs are off. A lit quest keeps its insert
  flashing but nothing starts it.
- `radstorm_ramp_counter` doesn't count left ramps while `quest_lit` or
  `quest_running`; `hunt_spin_counter` doesn't count while
  `quest_running`.
- A quest stops on `ball_will_end` and when a multiball starts.
- With power armor's 2X waiting, a quest is the mode it doubles (`QUEST`).

The inlane post
---------------

`c_inlane_post` and its `coil_player` (`quest_post_up` enables it,
`quest_post_down` disables it) are in `config/inlane_post.yaml`, included
by `development.yaml` only. Its driver number and the `quest_ready` insert's
light number are placeholders until they're wired; then set them and add
`inlane_post.yaml` to `production_linux.yaml`.

The quests
----------

| `quest_next` | Key | Quest | Colour | Clock |
| --- | --- | --- | --- | --- |
| 0 | `hack` | Terminal Hack | `00FF40` | 40s |
| 1 | `lockpick` | Lockpick | `FFE000` | 45s |
| 2 | `sneak` | Sneak Attack | `3040FF` (by level) | 30s |
| 3 | `fat_man` | Fat Man | `FF4400` | 15s + 15s |
| 4 | `caravan` | Caravan Run | `FF9900` | 45s |
| 5 | `water_chip` | Water Chip | `00FFEE` | 40s, +15s a delivery |
| 6 | `ghouls` | Feral Ghoul Horde | `B0FF40` | 45s |
| 7 | `settlement` | Settlement Defense | `FF00AA` | none (6 attacks) |

Each mode's YAML header has its rules and values.

Display
-------

On display 1, all on `base_slide`: `quest_lit` (QUEST READY),
`quest_intro` (name, rule, GET READY, over the whole screen while the ball
is held), `quest_hud` for as long as a quest runs (`quest_name`,
`quest_info`, `quest_detail`, `quest_time`), `quest_message` for short
notes (`quest_msg`: LIKENESS 5/7, BOBBY PIN BROKE, ...), and
`quest_complete` / `quest_failed` as it ends (`quest_result`,
`quest_last_award`).

The intro and the HUD show the quest's picture from `images/quests`
(`scripts/quest_image.gd`): `<key>.png` or `.jpg`, or a folder `<key>/` of
numbered frames for an animation (10 a second). `quest_next_image` and
`quest_image` hold the key; Fat Man changes `quest_image` to `mini_nuke`
once it's armed. Sneak Attack, Feral Ghoul Horde and Settlement Defense
have no picture yet and show text only: adding the file is all it takes.

Display 2's status monitor shows the next quest and
the white crosshairs put out (`quest_hits` / `quest_crosshairs_needed`).
