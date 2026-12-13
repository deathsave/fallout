"""Maintenance: volume and resets, from attract mode with the flipper buttons."""

import os
import shutil

from mpf.core.mode import Mode

ITEMS = ('VOLUME', 'RESET HIGH SCORES', 'RESET AUDITS', 'EXIT')
VOLUME_STEP = 0.05
IDLE_TIMEOUT_MS = 60000     # no button for this long and it closes itself
MESSAGE_MS = 2500           # how long "HIGH SCORES RESET" etc. stays up
# EXIT closes the menu this long after Start is let go: attract mode starts
# a game when Start is released, and the menu must still be open (refusing
# it) when that request comes
EXIT_AFTER_RELEASE_MS = 500

# what each reset asks about, the MPF event that does it, and its data file
RESETS = {
    'RESET HIGH SCORES': ('high_scores_reset', 'high_scores'),
    'RESET AUDITS': ('auditor_reset', 'audits'),
}


class Maintenance(Mode):

    """The maintenance menu (see config/maintenance.yaml).

    The state is shown on display 1 through machine variables:
    maint_index (the item picked, 0-3), maint_state (menu, volume or
    confirm), maint_volume (master volume in %) and maint_message.
    """

    def mode_start(self, **kwargs):
        del kwargs
        self.index = 0
        self.state = 'menu'
        self.exiting = False
        self._show(message='')
        self.add_mode_event_handler('s_left_flipper_active', self._flipper,
                                    step=-1)
        self.add_mode_event_handler('s_right_flipper_active', self._flipper,
                                    step=1)
        self.add_mode_event_handler('s_start_active', self._start)
        self.add_mode_event_handler('s_start_inactive', self._start_released)
        # Start picks menu items here, so it must not start a game too
        self.add_mode_event_handler('request_to_start_game', self._deny,
                                    priority=1000)
        self._touch()

    @staticmethod
    def _deny(**kwargs):
        del kwargs
        return False

    def _touch(self):
        """A button was pressed: restart the idle timeout."""
        self.delay.reset(name='idle', ms=IDLE_TIMEOUT_MS, callback=self._exit)

    def _volume(self):
        value = self.machine.variables.get_machine_var('master_volume')
        return value if isinstance(value, (int, float)) else 0.8

    def _show(self, message=None):
        variables = self.machine.variables
        variables.set_machine_var('maint_index', self.index)
        variables.set_machine_var('maint_state', self.state)
        variables.set_machine_var('maint_volume',
                                  int(round(self._volume() * 100)))
        if message is not None:
            variables.set_machine_var('maint_message', message)

    def _flipper(self, step, **kwargs):
        del kwargs
        if self.exiting:
            return
        self._touch()
        if self.state == 'menu':
            self.index = (self.index + step) % len(ITEMS)
        elif self.state == 'volume':
            volume = min(1.0, max(0.0, round(
                self._volume() + step * VOLUME_STEP, 2)))
            self.machine.variables.set_machine_var('master_volume', volume)
            self.machine.events.post('maintenance_volume_changed',
                                     volume=volume)
        elif self.state == 'confirm':
            self.state = 'menu'                 # a flipper cancels
            self._show(message='CANCELLED')
            self._clear_message_later()
            return
        self._show()

    def _start(self, **kwargs):
        del kwargs
        if self.exiting:
            return
        self._touch()
        item = ITEMS[self.index]
        if self.state == 'volume':
            self.state = 'menu'
        elif self.state == 'confirm':
            self._reset(item)
            self.state = 'menu'
        elif item == 'VOLUME':
            self.state = 'volume'
        elif item in RESETS:
            self.state = 'confirm'
        else:                                   # EXIT, once Start is let go
            self.exiting = True
            return
        self._show()

    def _start_released(self, **kwargs):
        del kwargs
        if self.exiting:
            self.delay.reset(name='exit', ms=EXIT_AFTER_RELEASE_MS,
                             callback=self._exit)

    def _reset(self, item):
        event, data_name = RESETS[item]
        backup = self._backup(data_name)
        self.machine.events.post(event)
        self.machine.events.post('maintenance_reset', item=item,
                                 backup=backup or '')
        done = item.replace('RESET ', '') + ' RESET'
        self._show(message=done)
        self._clear_message_later()

    def _backup(self, data_name):
        """Copy the data file aside before a reset; returns the copy's path
        (None when there's no file yet)."""
        path = os.path.join(self.machine.machine_path,
                            self.machine.config['mpf']['paths'][data_name])
        if not os.path.isfile(path):
            return None
        stamp = self.machine.clock.get_datetime().strftime('%Y-%m-%d-%H%M%S')
        copy = '{}.bak-{}'.format(path, stamp)
        shutil.copy2(path, copy)
        return copy

    def _clear_message_later(self):
        self.delay.reset(name='message', ms=MESSAGE_MS,
                         callback=self._show, message='')

    def _exit(self):
        self.machine.events.post('maintenance_exit')
