Fallout Pinball
===============

[![Fallout Pinball](https://github.com/deathsave/fallout/actions/workflows/python-app.yml/badge.svg)](https://github.com/deathsave/fallout/actions/workflows/python-app.yml)

A homebrew Fallout-themed pinball machine by Death Save Pinball Cult, running
the [Mission Pinball Framework](https://missionpinball.org) 0.80 with
[Godot](https://godotengine.org) for the displays and sound.

![Attract Slide](https://raw.githubusercontent.com/deathsave/fallout/refs/heads/main/images/attract_screen1.gif)

- **[How to Play](how-to-play.md)** - the rules, for players.
- **[Logic](logic/index.md)** - how the game code fits together, mode by mode.
- **[Build](build/index.md)** - the hardware, the cabinet PC and the wiring config.

![Playfield](https://github.com/deathsave/fallout/raw/main/monitor/playfield.jpg)

Physical Build
--------------

- [FAST Neuron](https://fastpinball.com) controller with an FP-I/O-3208 and an
  FP-I/O-0804 I/O board
- FAST expansion boards: FP-EXP-2000 (on the Neuron) and an FP-EXP-0081 on the
  playfield for the LEDs
- Ubuntu PC running MPF and Godot
- Two monitors: the main score display and a second Pip-Boy status / V.A.T.S.
  screen
