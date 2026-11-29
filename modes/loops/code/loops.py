"""Counts loops: one side spinner, then the other within 2 seconds."""

from mpf.core.mode import Mode

# A loop must reach the other spinner within this long of the first hit.
LOOP_TIME = 2.0
# A spinner registers many hits per pass. A hit starts a new pass only after
# the spinner has been quiet this long; the rest of the pass is ignored.
PASS_GAP = 0.5

SPINNERS = ('s_lspinner', 's_rspinner')


class Loops(Mode):

    """Posts loop_completed (direction=left_right or right_left) for each loop.

    Only the first hit of each spinner pass counts: it either completes a
    loop started by the other spinner, or starts the 2 second timer. The
    pass that completes a loop doesn't start a new one.
    """

    def mode_start(self, **kwargs):
        del kwargs
        self.last_hit = {}          # spinner -> time of its latest hit
        self.started = None         # (spinner, time) of the pass that started a loop
        for switch in SPINNERS:
            self.add_mode_event_handler(switch + '_active', self._hit,
                                        switch=switch)

    def _hit(self, switch, **kwargs):
        del kwargs
        now = self.machine.clock.get_time()
        last = self.last_hit.get(switch)
        self.last_hit[switch] = now
        if last is not None and now - last < PASS_GAP:
            return                  # same pass: not a first hit

        if self.started:
            other, started_at = self.started
            if other != switch and now - started_at <= LOOP_TIME:
                self.started = None
                self.machine.events.post(
                    'loop_completed',
                    direction='left_right' if other == 's_lspinner'
                    else 'right_left')
                return
        self.started = (switch, now)
