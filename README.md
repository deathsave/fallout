fallout
=======

[![Fallout Pinball](https://github.com/deathsave/fallout/actions/workflows/python-app.yml/badge.svg)](https://github.com/deathsave/fallout/actions/workflows/python-app.yml)

fallout pinball bitches

![Attract Slide](https://raw.githubusercontent.com/deathsave/fallout/refs/heads/main/images/attract_screen1.gif)

Requirements
------------

- [Mission Pinball Framework](https://missionpinball.org) 0.80 (`pip install 'mpf==0.80.*'`)
- [Godot 4](https://godotengine.org) for the display/sound (Godot MC). The GMC
  addon is vendored in `addons/mpf-gmc`. Put `godot` on your PATH or set
  `GODOT_BIN`.

Displays live in Godot scenes: `window.tscn`, `slides/` and `widgets/`. Sound
buses are in `default_bus_layout.tres` + `gmc.cfg`, keyboard mappings in `gmc.cfg`.
Open the project folder in Godot to edit slides.

There are two displays. `display1` (the default) is the main monitor with the
score. `display2` is the VATS screen on a second monitor: it lives in its own
OS window (`SecondMonitor` in `window.tscn`, script `scripts/second_monitor.gd`)
and goes fullscreen on the second screen on the Linux cabinet. On the dev Mac
it opens as a normal window. Slides for it are laid out at 1920x1080 and
targeted with `target: display2` in a `slide_player`.

Running the Game
----------------

- Production: `bin/run`
- Development: `bin/dev`
- Test Suite: `bin/test`
- Test Suite, in parallel: `bin/test-fast` (one process per test file, about
  25s instead of 2.5 minutes; `-j N` sets how many at once, and it takes test
  modules like `bin/test-fast tests.test_vats` to run just those)
- Tests for what changed: `bin/test-changed` (only the test files covering the
  staged changes, or the files you name; docs, widgets and art run nothing,
  shared config runs everything). The git pre-commit hook runs it and blocks a
  commit whose tests fail (`git commit --no-verify` to skip). Install the hook
  in a fresh clone with:

  ```bash
  printf '#!/bin/bash\nexec "$(git rev-parse --show-toplevel)/bin/test-changed"\n' > .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
  ```
- Maintenance (volume, reset high scores / audits): in attract mode, hold
  both flipper buttons for 5 seconds
  ([docs/logic/modes/maintenance.md](docs/logic/modes/maintenance.md))
- Docs: `bin/docs` (serves the [MkDocs](https://www.mkdocs.org) site in `docs/` at http://localhost:8000)

![fallout pinball](https://github.com/deathsave/fallout/raw/main/monitor/playfield.jpg)
