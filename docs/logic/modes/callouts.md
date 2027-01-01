Callouts
========

`modes/callouts` (priority 90) says what to shoot as it lights, and warns when
V.A.T.S., a Creature Hunt, the Deathclaw Alpha or a timed quest has ten
seconds left. It's only a `sound_player`: each event and its clip are in
`modes/callouts/config/callouts.yaml`.

One Voice at a Time
-------------------

The `voice` bus is `sequential` (`gmc.cfg`): a line that comes while another
is playing waits its turn, and is dropped if it's still waiting after its
`max_queue_time`. Without one it would wait forever and come out long after it
made sense, so **every** voice line needs one (`tests/test_callouts.py`
checks). The mode's priority is below the others', so on the same event their
voice lines go first.

Changing the Voice
------------------

The clips are `sounds/voice/callout_*.mp3`. `tools/gen_callouts.sh` makes them
on a Mac from the lines in the script, with a system voice filtered to sound
like an old radio. To change a line, edit it there and run the script with its
name. The `good_` and `evil_` lines go with a companion of that side, in their own voices
(`GOOD_VOICE`, `EVIL_VOICE`). To use a recording, replace the mp3 under the same name.
