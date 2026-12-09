#!/usr/bin/env python3
"""Writes the shared mode-hit light shows into shows/ (one file per show).

Every show is a short one-shot that a mode's show_player plays on a hit,
with show_tokens:
    color      - the mode's colour (hex, e.g. FF2000)
    crosshair  - the crosshair that was hit (hit_burst only)
Lights a show sets go back to whatever they were when it ends. Add a show
by adding a function below and re-running:  python3 tools/gen_hit_shows.py
"""

import os

OUT = os.path.join(os.path.dirname(__file__), os.pardir, 'shows')
CROSS = ['cross%d' % i for i in range(1, 8)]          # left to right
SLINGS_L = ['sling_left_top', 'sling_left_bottom']
SLINGS_R = ['sling_right_top', 'sling_right_bottom']
HELMET = ['power1', 'powers', 'power3', 'power4', 'power5', 'power6',
          'power7', 'power8', 'power9']
RADS = ['rads%d' % i for i in range(1, 11)]
DIAL = ['r_dial%d' % i for i in range(1, 12)]
VLOCK = ['vlock1', 'vlock2', 'vlock3']
C = '(color)'
W = 'FFFFFF'
OFF = 'off'


def step(ms, **lights):
    return (ms, lights)


def burst():
    """The hit crosshair: white / colour strobe, then out."""
    x = '(crosshair)'
    return [step(50, **{x: W}), step(70, **{x: C}), step(50, **{x: W}),
            step(70, **{x: C}), step(50, **{x: W}), step(160, **{x: C}),
            step(60, **{x: OFF})]


def ripple():
    """A shockwave out from the centre crosshair to both sides."""
    rings = [[3], [2, 4], [1, 5], [0, 6]]
    steps = []
    for i in range(len(rings) + 2):
        lights = {}
        if i < len(rings):
            lights.update({CROSS[j]: C for j in rings[i]})
        if 0 <= i - 1 < len(rings):
            lights.update({CROSS[j]: W for j in rings[i - 1]})
        if 0 <= i - 2 < len(rings):
            lights.update({CROSS[j]: OFF for j in rings[i - 2]})
        steps.append(step(70, **lights))
    return steps


def sweep():
    """A comet across the crosshairs, left to right and back, with a tail."""
    order = list(range(7)) + list(range(5, -1, -1))
    steps = []
    for n, i in enumerate(order):
        lights = {name: OFF for name in CROSS}
        lights[CROSS[i]] = W
        prev = order[n - 1] if n else None
        if prev is not None:
            lights[CROSS[prev]] = C
        steps.append(step(55, **lights))
    steps.append(step(60, **{name: OFF for name in CROSS}))
    return steps


def slash():
    """A claw slash: left slings, across the crosshairs, right slings."""
    path = [SLINGS_L[:1], SLINGS_L[1:] + CROSS[0:1], CROSS[1:3], CROSS[3:5],
            CROSS[5:7] + SLINGS_R[:1], SLINGS_R[1:]]
    steps = []
    for i, group in enumerate(path):
        lights = {name: W for name in group}
        if i:
            lights.update({name: C for name in path[i - 1]})
        if i > 1:
            lights.update({name: OFF for name in path[i - 2]})
        steps.append(step(45, **lights))
    steps.append(step(90, **{name: C for name in path[-1]},
                      **{name: OFF for name in path[-2]}))
    steps.append(step(60, **{name: OFF for name in path[-1]}))
    return steps


def slings():
    """All four sling lights strobe."""
    all_ = SLINGS_L + SLINGS_R
    on = {name: C for name in all_}
    wh = {name: W for name in all_}
    off = {name: OFF for name in all_}
    return [step(70, **wh), step(80, **on), step(60, **off), step(80, **on),
            step(60, **off), step(140, **on), step(60, **off)]


def helmet():
    """The power armor helmet fills bottom to top, then drains."""
    steps = [step(35, **{HELMET[i]: C}) for i in range(9)]
    steps += [step(35, **{HELMET[i]: OFF}) for i in range(9)]
    return steps


def rads():
    """A radiation surge up the rad meter and round the rad dial."""
    steps = []
    for i in range(11):
        lights = {}
        if i < 10:
            lights[RADS[i]] = C
        lights[DIAL[i]] = C
        if i == 10:
            lights['big_rad'] = W
        steps.append(step(30, **lights))
    steps.append(step(120, big_rad=C))
    steps.append(step(40, **{n: OFF for n in RADS + DIAL}, big_rad=OFF))
    return steps


def lightning():
    """Forked lightning: irregular white/colour strikes across the playfield."""
    strikes = [
        (40, [CROSS[1], CROSS[4], SLINGS_L[0]]),
        (30, []),
        (60, [CROSS[2], CROSS[5], CROSS[6], SLINGS_R[1]]),
        (40, []),
        (25, [CROSS[0], CROSS[3]]),
        (25, []),
        (90, CROSS + SLINGS_L + SLINGS_R),
        (50, []),
        (40, [CROSS[3], CROSS[6], SLINGS_R[0]]),
    ]
    all_ = CROSS + SLINGS_L + SLINGS_R
    steps = []
    for n, (ms, lit) in enumerate(strikes):
        colour = W if n % 2 == 0 else C
        lights = {name: (colour if name in lit else OFF) for name in all_}
        steps.append(step(ms, **lights))
    steps.append(step(120, **{name: C for name in all_}))
    steps.append(step(60, **{name: OFF for name in all_}))
    return steps


def vault():
    """The vault lock lights spin round, Vault Boy flashing."""
    steps = []
    for n in range(9):
        lights = {name: OFF for name in VLOCK}
        lights[VLOCK[n % 3]] = C
        lights['vault_boy'] = W if n % 2 == 0 else OFF
        steps.append(step(60, **lights))
    steps.append(step(60, **{name: OFF for name in VLOCK}, vault_boy=OFF))
    return steps


def gunfire():
    """Gunfire on the slings: three muzzle flashes a beat apart, timed to
    the hunt's three bullet holes (left, right, then both)."""
    lights = SLINGS_L + SLINGS_R
    off = {name: OFF for name in lights}
    steps = [step(40)]                     # the first hole lands at 40ms
    for group in (SLINGS_L, SLINGS_R, lights):
        steps.append(step(30, **{name: W for name in group}))
        steps.append(step(40, **{name: C for name in group}))
        steps.append(step(60, **off))
    return steps


SHOWS = {
    'hit_burst': burst, 'hit_ripple': ripple, 'hit_sweep': sweep,
    'hit_slash': slash, 'hit_slings': slings, 'hit_helmet': helmet,
    'hit_rads': rads, 'hit_lightning': lightning, 'hit_vault': vault,
    'hit_gunfire': gunfire,
}


def write(name, fn):
    lines = ['#show_version=6', '##! show: %s' % name,
             *['# ' + line.strip() for line in fn.__doc__.strip().splitlines()],
             '# Generated by tools/gen_hit_shows.py - edit that and re-run.',
             '']
    for ms, lights in fn():
        lines.append('- duration: %dms' % ms)
        lines.append('  lights:')
        if not lights:
            lines[-1] = '  lights: {}'
        for light, colour in lights.items():
            lines.append('    %s: %s' % (light, colour))
    with open(os.path.join(OUT, name + '.yaml'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for show_name, show_fn in SHOWS.items():
        write(show_name, show_fn)
    print('wrote %d shows to shows/' % len(SHOWS))
