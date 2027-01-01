#!/usr/bin/env python3
"""Makes the end-of-ball bonus sounds, sounds/sfx/bonus_*.wav (modes/bonus).

    python3 tools/gen_bonus_sounds.py

Old cash register by way of a Pip-Boy: a run of ticks, then a bell, a note
higher for each line of the bonus. Standard library only; the same clips
every time.
"""

import array
import math
import os
import random
import wave

RATE = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'sounds', 'sfx')
PEAK = 0.7
# a C major pentatonic climb: C5 D5 E5 G5 A5
COUNT_NOTES = (523.25, 587.33, 659.25, 783.99, 880.0)


def clip(seconds):
    return [0.0] * int(RATE * seconds)


def bell(out, at, freq, length, level=1.0):
    """A struck bell: a few partials, the high ones dying first."""
    start = int(at * RATE)
    for ratio, gain, decay in ((1, 1, 5), (2, .5, 8), (3.01, .25, 12),
                               (5.4, .12, 20)):
        for i in range(min(int(length * RATE), len(out) - start)):
            t = i / RATE
            fade = min(1, t / .002) * min(1, (length - t) / .02)
            out[start + i] += (level * gain * fade * math.exp(-decay * t)
                               * math.sin(2 * math.pi * freq * ratio * t))


def tick(out, at, freq, level=.5):
    """A relay click with a little pitch to it."""
    start = int(at * RATE)
    for i in range(min(int(.02 * RATE), len(out) - start)):
        t = i / RATE
        out[start + i] += level * math.exp(-250 * t) * (
            math.sin(2 * math.pi * freq * t) + random.uniform(-.5, .5))


def thump(out, at, freq, length, level=1.0):
    """A low drum that drops in pitch."""
    start = int(at * RATE)
    phase = 0.0
    for i in range(min(int(length * RATE), len(out) - start)):
        t = i / RATE
        phase += 2 * math.pi * freq * (1 + 1.5 * math.exp(-30 * t)) / RATE
        out[start + i] += level * math.exp(-9 * t) * math.sin(phase)


def save(name, out):
    top = max(abs(v) for v in out)
    data = array.array('h', (int(v / top * PEAK * 32767) for v in out))
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def main():
    random.seed(2077)
    for number, note in enumerate(COUNT_NOTES, 1):
        out = clip(1.1)
        for n in range(10):
            tick(out, n * .045, note * 2 * (1 + n * .03))
        bell(out, .47, note, .6)
        save('bonus_count_{}'.format(number), out)

    out = clip(.9)
    thump(out, 0, 70, .8)
    bell(out, .02, 261.63, .8, .5)
    bell(out, .02, 392.0, .8, .4)
    save('bonus_subtotal', out)

    out = clip(1.1)
    for n, note in enumerate((392.0, 523.25, 659.25, 783.99)):
        bell(out, .3 + n * .08, note, .5, .8)
    save('bonus_multiplier', out)

    out = clip(1.5)
    thump(out, 0, 80, .6, .8)
    thump(out, .36, 65, .9)
    for at in (0, .18, .36):
        for note in (523.25, 659.25, 783.99):
            bell(out, at, note, 1.1 if at == .36 else .2, .5)
    bell(out, .36, 1046.5, 1.1, .7)
    save('bonus_total', out)


if __name__ == '__main__':
    main()
