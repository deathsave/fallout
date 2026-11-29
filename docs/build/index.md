Overview
========

Hardware
--------

- **Controller:** FAST Neuron, with two I/O boards on its I/O loop:
  FP-I/O-3208 (order 1) and FP-I/O-0804 (order 2). The loop's serial port is
  found automatically.
- **Expansion:** FP-EXP-2000 on the Neuron and FP-EXP-0081 on the playfield,
  on `/dev/ttyACM1`. The playfield LEDs are numbered
  `playfield-<port>-<led>`.
- **Displays:** two monitors. Display 1 is the main score display. Display 2 is
  the status / V.A.T.S. screen, in its own OS window (`SecondMonitor` in
  `window.tscn`) that goes fullscreen on the second screen. Display 2 slides
  are laid out at 1920x1080.

The FAST settings are in `config/production/ubuntu.yaml`, which only the
cabinet loads (`config/production_linux.yaml`).

Cabinet PC
----------

The cabinet runs Ubuntu with:

- A pyenv virtualenv `fallout-mpf080` (Python 3.11, MPF 0.80), set for the
  repo by its `.python-version`.
- Godot 4 at `~/.local/bin/godot`, set as `GODOT_BIN` in `~/.bashrc`.
- The repo checked out at `~/fallout`. MPF writes its logs to
  `~/fallout/logs/`.

### Auto-launch

The game starts when the cabinet boots:

1. In **Startup Applications**, add an entry whose command is
   `gnome-terminal`.
1. At the end of `~/.bashrc`, `cd` into the repo and run `bin/run`.

So every new interactive shell on the cabinet tries to start the game. Over
ssh, run commands non-interactively (`ssh fallout '<command>'`) rather than
opening a login shell.

### Updating

```sh
cd ~/fallout && git pull
```

Restart the game to pick up the changes.

Development Machine
-------------------

Install [MPF](https://missionpinball.org) 0.80 (`pip install 'mpf==0.80.*'`)
and [Godot 4](https://godotengine.org), then run `bin/dev`. It finds Godot on
your PATH or at `/Applications/Godot.app`, or you can set `GODOT_BIN`. It uses
[foreman](https://github.com/ddollar/foreman) to run MPF and `mpf monitor`
together.

The GMC (Godot media controller) addon is vendored in `addons/mpf-gmc`. Open
the project folder in Godot to edit slides.

Wiring Config
-------------

The [switches](switches.md), [coils](coils.md) and [lights](lights.md) pages
show those sections of `config/common.yaml` as they are in the repo.
