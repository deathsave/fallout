"""The round quest display at the left ramp (docs/build/quest-display.md).

QuestDisplay follows the game and says which screen should be up;
DisplayLink gets that to the ESP32 over USB. The game never waits for the
display and runs the same without it.

Loaded by config/quest_display.yaml.
"""

import asyncio

import serial
import serial_asyncio
from serial.tools import list_ports

from mpf.core.custom_code import CustomCode
from mpf.platforms.fast.fast_defines import USB_IDS as FAST_USB_IDS

from modes.quests.code.quests import QUESTS

# the USB chips on ESP32-WROOM-32 boards: (vendor, product)
ESP32_USB_IDS = (
    (0x10C4, 0xEA60),       # CP2102
    (0x1A86, 0x7523),       # CH340
    (0x1A86, 0x55D4),       # CH9102
)
BAUD = 115200
HELLO = 'READY quest_display'
HELLO_TIMEOUT = 5           # seconds for the board to say so, or answer PING
RETRY = 5                   # seconds between looks for the display


def find_ports():
    """The ports an ESP32 could be on; never a FAST board's."""
    return [port.device for port in list_ports.comports()
            if (port.vid, port.pid) in ESP32_USB_IDS
            and (port.vid, port.pid) not in FAST_USB_IDS]


class DisplayLink:

    """Finds the display, and finds it again if it's unplugged.

    on_ready is called each time the display is ready for messages: it
    starts from scratch then, so it needs the current screen.
    """

    def __init__(self, log, on_ready):
        self.log = log
        self.on_ready = on_ready
        self._writer = None     # set only while the display is ready
        self._task = None

    def start(self):
        self._task = asyncio.get_running_loop().create_task(self._run())

    def stop(self):
        if self._task:
            self._task.cancel()
            self._task = None

    def send(self, line):
        """Send one message. Dropped while there's no display."""
        if self._writer:
            self._writer.write(line.encode() + b'\n')

    async def _run(self):
        while True:
            try:
                for port in find_ports():
                    await self._talk(port)
            except Exception:       # pylint: disable=broad-except
                # the display is never worth stopping the game for
                self.log.exception('Quest display: unexpected error')
            await asyncio.sleep(RETRY)

    async def _talk(self, port):
        """Drive the display on this port until it goes away."""
        writer = None
        try:
            reader, writer = await serial_asyncio.open_serial_connection(
                url=port, baudrate=BAUD)
            # Opening the port restarts most boards, and they say HELLO.
            # The PING is for one that kept running.
            writer.write(b'\nPING\n')
            await asyncio.wait_for(self._hello(reader), HELLO_TIMEOUT)
            self.log.info('Quest display: ready on %s', port)
            self._ready(writer)
            while True:
                line = await self._read(reader)
                if line.startswith(HELLO):      # it restarted
                    self._ready(writer)
                elif line.startswith('ERR'):
                    self.log.warning('Quest display: answered %s', line)
        except asyncio.TimeoutError:
            self.log.debug('Quest display: no answer on %s', port)
        except (OSError, serial.SerialException, ValueError) as error:
            self.log.warning('Quest display: lost %s (%s)', port, error)
        finally:
            self._writer = None
            if writer:
                writer.close()

    def _ready(self, writer):
        self._writer = writer
        self.on_ready()

    async def _hello(self, reader):
        while True:
            line = await self._read(reader)
            if line.startswith(HELLO) or line == 'OK':
                return

    @staticmethod
    async def _read(reader):
        line = await reader.readline()
        if not line:
            raise ConnectionError('unplugged')
        return line.decode(errors='replace').strip()


class QuestDisplay(CustomCode):

    """Keeps the display on the current player's quest.

    IDLE shows NEXT or LIT from the player's variables. The quest events
    move the stage on: quest_intro, quest_started, quest_completed or
    quest_failed, then quest_ended back to IDLE. The display itself holds
    a result up for a moment before the NEXT that follows it.
    """

    IDLE, INTRO, RUN, RESULT = range(4)

    def on_load(self):
        self.stage = self.IDLE
        self.quest = None       # the quest being introduced or running
        self._screen = 'ATTRACT'
        self._seconds = 0
        self.link = self.make_link()

        add = self.machine.events.add_handler
        add('mode_attract_started', self._attract)
        # a new ball, perhaps another player's; and the end of one, which
        # may have cut a quest or its intro short
        add('mode_quests_started', self._idle)
        add('mode_quests_stopped', self._idle)
        # not player_quest_lit: that also changes just before quest_intro
        for event in ('player_quest_hits', 'player_quest_crosshairs_needed',
                      'player_quest_next', 'quest_lit', 'player_quest_scoop'):
            add(event, self._refresh)
        add('quest_intro', self._intro)
        add('quest_started', self._run)
        add('player_quest_time', self._time)
        add('quest_completed', self._ended, result='WIN')
        add('quest_failed', self._ended, result='FAIL')
        add('quest_ended', self._idle)
        add('shutdown', self._shutdown)
        self.link.start()

    def make_link(self):
        return DisplayLink(self.machine.log.getChild('quest_display'),
                           self._resend)

    # -- what the game does ------------------------------------------------

    def _attract(self, **kwargs):
        del kwargs
        self.stage = self.IDLE
        self._show('ATTRACT')

    def _idle(self, **kwargs):
        del kwargs
        self.stage = self.IDLE
        self._refresh()

    def _intro(self, quest, **kwargs):
        del kwargs
        self.stage = self.INTRO
        self.quest = quest
        self._show('INTRO ' + quest)

    def _run(self, quest, **kwargs):
        del kwargs
        self.stage = self.RUN
        self.quest = quest
        self._seconds = self._clock()
        self._show('RUN {} {}'.format(quest, self._seconds))

    def _time(self, **kwargs):
        del kwargs
        if self.stage != self.RUN:
            return
        seconds = self._clock()
        if seconds != self._seconds:
            self._seconds = seconds
            self.link.send('TIME {}'.format(seconds))

    def _ended(self, result, **kwargs):
        del kwargs
        self.stage = self.RESULT
        self._show(result)

    def _shutdown(self, **kwargs):
        del kwargs
        self.link.send('OFF')
        self.link.stop()

    # -- what the display shows --------------------------------------------

    def _clock(self):
        """Seconds left, or 0 for a quest without a clock of its own."""
        game = self.machine.game
        if (not game or not game.player
                or not self.machine.modes['quest_' + self.quest].TIME):
            return 0
        return min(max(game.player['quest_time'], 0), 999)

    def _refresh(self, **kwargs):
        """Show the current player's next quest, unless one is on."""
        del kwargs
        game = self.machine.game
        if self.stage != self.IDLE or not game or not game.player:
            return
        player = game.player
        number, hits = player['quest_next'], player['quest_hits']
        if player['quest_running']:
            # a quest just ended and modes/quests hasn't moved on yet (after
            # a drain, not until the next ball): it will be the one after
            number, hits = number + 1, 0
        key = QUESTS[number % len(QUESTS)][0]
        if player['quest_lit']:
            self._show('LIT ' + key
                       + (' SCOOP' if player['quest_scoop'] else ''))
            return
        needed = min(max(player['quest_crosshairs_needed'], 1), 7)
        self._show('NEXT {} {} {}'.format(key, min(hits, needed), needed))

    def _show(self, screen):
        if screen != self._screen:
            self._screen = screen
            self.link.send(screen)

    def _resend(self):
        """The display (re)started: bring it up to the current screen."""
        if self.stage == self.RUN:
            self._screen = 'RUN {} {}'.format(self.quest, self._seconds)
        self.link.send(self._screen)
