Overview
========

Running the Game
----------------

- **Development** - `bin/dev` runs MPF and Godot (the displays and sound) with
  the smart virtual platform, plus `mpf monitor` so you can play from the
  playfield picture. Set `GODOT_BIN` to your Godot executable.
- **Production** - `bin/run` runs on the cabinet with the real FAST hardware.
- **Test** - `bin/test tests.test_loops` runs one test module, or `bin/test`
  runs everything in `./tests`.
- **Docs** - `bin/docs` serves these docs at <http://localhost:8000> and
  rebuilds them as you edit `docs/`, `mkdocs.yml` or the config.

Where Things Live
-----------------

- `config/common.yaml` - the machine: switches, coils, lights, ball devices,
  player variables and the list of modes.
- `config/production/ubuntu.yaml` - the FAST hardware platform (cabinet only).
- `modes/<mode>/config/<mode>.yaml` - each mode, with mode code in
  `modes/<mode>/code/` where YAML isn't enough.
- `window.tscn`, `slides/`, `widgets/` - Godot scenes for the two displays.
- `scripts/widget_layout.gd` - shows one graphic at a time in the middle of
  display 1. The running mode highest in its `MODE_HUDS` list shows (Great
  War, Hoover Dam, Mutation Multiball, Deathclaw Alpha, quest, V.A.T.S.,
  Creature Hunt, Radstorm), with the others named in a row of tabs. A
  pop-up (any widget with an `expire`) replaces it for a second. The ones in
  `LONG_POPUPS` (intros, the vault door, extra ball, ...) stay longer, and
  short ones can't cut them off. Every short one also shows in a strip along
  the top of display 2 (`scripts/award_banner.gd`), one after another, so
  none is missed. A new mode HUD, long pop-up or side widget
  has to be added to its lists; `tests/test_widget_layout.py` checks.
- `sounds/`, `default_bus_layout.tres`, `gmc.cfg` - sound and keyboard
  mappings.
- `modes/attract/shows/attract_display_show.yaml` - the attract loop on
  display 1, including the Fallout 1 and 2 logo and "Get Ready" slides
  (`slides/fo*_slide.tscn`, images in `images/attract/`). Three scenes are
  drawn in code: the Wasteland Derby (a random winner each time), Wasteland
  Weather and Vault Dance Night (`scripts/attract_*.gd`, which share
  `attract_scene.gd`). A creature also wanders into PLEASE STAND BY.
- `modes/attract/shows/attract_tips_show.yaml` - the attract loop on
  display 2: a title card (`slides/attract_tips_title.tscn`), then each
  gameplay tip (`slides/attract_tip.tscn`) for 8 seconds. The right
  flipper advances a page and the left flipper goes back. Each tip's title
  and text are the `tip_title` and `tip_text` tokens in that show.
  `attract_tip_b.tscn` is an inherited copy of the tip slide, so one tip
  can replace the next in a single step.

Flowchart
---------

```mermaid
graph TD
  ATTRACT[/"Attract"/] == press start ==> BASE[/"Base (every ball)"/]
  BASE == "V-A-T-S drops down" ==> VATS[/"V.A.T.S."/]
  VATS == "4 crosshair hits" ==> VATS_DONE["200,000"]
  VATS == "30s timer runs out" ==> BASE
  BASE == "30 center spins" ==> HUNT[/"Creature Hunt"/]
  HUNT == "creature's HP gone" ==> BOUNTY["Bounty + next creature"]
  HUNT == "40s timer runs out" ==> BASE
  BASE == "rad meter full (100 right spins)" ==> MUTATION[/"Mutation Multiball"/]
  MUTATION --> JACKPOT[/"Mutation Jackpot"/]
  BASE == "3rd ball locked" ==> VAULT[/"Vault Multiball"/]
  BASE == "med meter full (75 left spins)" ==> STIM["Stim pack ready"]
  BASE == "100 caps" ==> VENDING[/"Vending (scoop open)"/]
  VENDING == "ball in scoop" ==> STORE[/"Vending Store"/]
  BASE == "left/right spinner within 2s" ==> LOOPS[/"Loops"/]
  BASE == "ball ends" ==> BONUS[/"Bonus (loops, caps)"/]
  BONUS == "game over" ==> HIGH_SCORE[/"High Score"/]
```

Modes
-----

| Mode | Priority | Runs |
| --- | --- | --- |
| [base](modes/base.md) | 100 | every ball |
| [loops](modes/loops.md) | 100 | every ball |
| [combos](modes/combos.md) | 105 | every ball |
| [shot_lights](modes/shot-lights.md) | 100 | every ball |
| [callouts](modes/callouts.md) | 90 | every ball; what to shoot, out loud |
| [vending](modes/vending.md) | 110 | every ball |
| vending_store | 300 | while a ball is held in the scoop |
| [roaches](modes/roach-motel.md) | 112 | every ball; opens the Rad Roach Motel |
| [roach_motel](modes/roach-motel.md) | 300 | the video mode, while a ball is held in the scoop |
| [vats](modes/vats.md) | 200 | when the V-A-T-S drop targets are all down |
| [creature_hunt](modes/creature-hunt.md) | 160 | after 30 center spinner spins |
| [mutation_jackpot](modes/mutation-multiball.md) | 150 | during mutation multiball |
| [bonus](modes/bonus.md) | 500 | at the end of every ball |
| [high_score](modes/high-scores.md) | 500 | at game end |
| attract | 10 | between games (built into MPF) |
