Quest Display
=============

A round 240x240 GC9A01 display in place of the quest insert at the left ramp.
An ESP32 draws it; the cabinet PC only sends it short messages over USB. The
sketch is in `hardware/quest_display/`.

!!! note
    Running on the cabinet since December 2026. `quest_ready` is still a light
    in `config/common.yaml` too.

![Every screen](quest-display.png)

Wiring
------

For an ESP32-WROOM-32 board (DevKitC, DevKit V1). The S2, S3, C3 and C6 use
other pins.

| Display | ESP32 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| SCL / CLK | GPIO 18 |
| SDA / MOSI / DIN | GPIO 23 |
| CS | GPIO 5 |
| DC | GPIO 16 |
| RST | GPIO 17 |
| BL, if it has one | 3V3 |

Wire it with the USB cable unplugged. Keep these wires short (6 inches or
less) and away from the coil wiring.

Loading the sketch
------------------

1. Install the [Arduino IDE](https://www.arduino.cc/en/software).
1. In **Boards Manager**, install **esp32** by Espressif Systems.
1. In **Library Manager**, install **LovyanGFX**.
1. Open `hardware/quest_display/quest_display.ino`.
1. Choose the board **ESP32 Dev Module** and its port, then **Upload**. If it
   stops at "Connecting...", hold the board's BOOT button until it starts.

It runs a demo of every screen until it gets a message.

| Problem | Try |
|---|---|
| Blank, backlight on | Check the CS, DC and RST wires |
| Blank, no backlight | Check VCC, GND and BL |
| Speckled or scrambled | Shorter wires, or `SPI_HZ` at 10000000 |
| Colors are negatives | `p.invert = false` |
| Red and blue swapped | `p.rgb_order = true` |
| Wrong way up | `ROTATION` 1, 2 or 3 |

How quests end
--------------

Each quest has its own three-second joke for a win (green ring) and a failure
(red ring), in `endings.h`. The display remembers which quest was running; if it
restarted since, it shows a plain tick or cross.

![Every ending](quest-display-endings.png)

It also reacts during play: a comic-book POW! for each crosshair, a green `+10`
when a quest adds time, and the last five seconds land with a thump.

Attract show
------------

Between games the display goes round these scenes, 54 seconds in all. They're
in the sketch (`SCENES` in `screens.h` has the order and lengths), so changing
them means loading it again.

![The attract show](quest-display-attract.png)

| Scene | Seconds |
|---|---|
| The vault door turns, then rolls open | 6.5 |
| PRESS START | 3.6 |
| A radar sweep | 5.5 |
| 8 QUESTS, then each one's icon and title | 17.6 |
| Hit 3 crosshairs, shoot the left ramp or scoop | 6.2 |
| A mini nuke falls and goes off | 5 |
| Eyes in the dark, then the light goes on | 5.6 |
| PRESS START | 3.6 |

Messages
--------

One per line at 115200 baud. Each is answered `OK`, or `ERR` if it makes no
sense. To try them, open the IDE's Serial Monitor with line endings set to
**New Line**.

| Message | Shows |
|---|---|
| `ATTRACT` | The attract show, from its start |
| `NEXT hack 1 3` | The next quest, dim, with 1 of 3 crosshairs hit |
| `LIT hack SCOOP` | The quest is lit: its icon, then SHOOT LEFT RAMP OR SCOOP |
| `LIT hack` | The same while the scoop is taken: its icon, then SHOOT and arrows up the ramp |
| `INTRO hack` | The quest's title, while the post holds the ball |
| `RUN sneak 40` | The quest running with 40 seconds left; 0 for no clock |
| `TIME 39` | Moves the running quest's clock |
| `WIN`, `FAIL` | How the running quest ended, for at least 3 seconds before a `NEXT` or `LIT` |
| `OFF` | Black |
| `DEMO` | The demo again |
| `PING` | Nothing: just answers `OK` |

The quests are the keys in `QUESTS` in `modes/quests/code/quests.py`: `hack`,
`lockpick`, `sneak`, `fat_man`, `caravan`, `water_chip`, `ghouls` and
`settlement`.

Opening the port restarts most ESP32 boards. Wait for the line
`READY quest_display 1` before sending anything.

In the game
-----------

`custom_code/quest_display.py` follows the game and sends the messages.
`config/quest_display.yaml` loads it, and `production_linux.yaml` includes that,
so the cabinet needs no other setup. To run it on another computer:
`mpf both -c development,quest_display`.

| In the game | Sent |
|---|---|
| No game | `ATTRACT` |
| White crosshairs being put out | `NEXT` |
| Quest lit, also while another mode blocks it | `LIT`, with `SCOOP` unless a wizard mode or the Roach Motel is waiting there |
| Ball held for the intro | `INTRO` |
| Quest running | `RUN`, then `TIME` each second |
| Settlement Defense, which has no clock | `RUN settlement 0` |
| Quest completed or failed | `WIN` or `FAIL`, then the following `NEXT` |
| Quest cut short by a drain or a multiball | The following `NEXT`, no result |
| MPF shutting down | `OFF` |

The display is found by its USB chip (CP2102, CH340 or CH9102), never by port
name, and FAST boards are never opened. It can be plugged in or restarted at any
time and catches up within about 10 seconds. Without it the game runs the same.
The log says `Quest display: ready on ...` once it's found.

!!! warning
    A board with a CH9102 chip shows up on Linux as `/dev/ttyACM*`, like the FAST
    boards. That can renumber them, and `config/production/ubuntu.yaml` expects
    the expansion board on `/dev/ttyACM1`. CP2102 and CH340 boards show up as
    `/dev/ttyUSB*` and don't have this problem.

On Ubuntu 22.04 the `brltty` package (for Braille displays) can take over a
CH340 board, so its `/dev/ttyUSB*` never appears.
