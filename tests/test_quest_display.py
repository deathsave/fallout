"""Tests the round quest display: what it's sent, and the USB link."""

import asyncio
import logging
import os
import re
import tty
import unittest
from unittest.mock import patch

from custom_code import quest_display
from custom_code.quest_display import DisplayLink, QuestDisplay
from modes.quests.code.quests import QUESTS
from tests.test_quests import QuestHelpers


class FakeLink:

    def __init__(self):
        self.sent = []

    def start(self):
        pass

    def stop(self):
        pass

    def send(self, line):
        self.sent.append(line)


class FakeDisplay(QuestDisplay):

    def make_link(self):
        return FakeLink()


class TestQuestDisplay(QuestHelpers):

    def setUp(self):
        super().setUp()
        self.display = FakeDisplay(self.machine, 'quest_display')

    def sent(self):
        """What's been sent since the last call."""
        lines = list(self.display.link.sent)
        self.display.link.sent.clear()
        return lines

    def test_crosshairs_light_the_quest(self):
        self.start_play()
        self.assertEqual(['NEXT hack 0 3'], self.sent())
        self.hit('cross5')
        self.hit('cross6')
        self.assertEqual(['NEXT hack 1 3', 'NEXT hack 2 3'], self.sent())
        self.hit('cross7')
        self.assertEqual(['LIT hack SCOOP'], self.sent())
        # the Roach Motel takes the scoop over
        self.player().roach_motel_open = 1
        self.advance_time_and_run(.1)
        self.assertEqual(['LIT hack'], self.sent())

    def test_a_quest_won(self):
        self.start_play()
        self.light_quest()
        self.sent()
        self.hit('cross2')
        self.assertEqual(['INTRO hack'], self.sent())
        self.advance_time_and_run(3.6)
        self.assertEqual(['RUN hack 40', 'TIME 39'], self.sent())
        self.hit(self.machine.modes['quest_hack'].password, wait=.1)
        self.assertEqual(['WIN', 'NEXT lockpick 0 3'], self.sent())

    def test_a_quest_lost_on_the_clock(self):
        self.start_play()
        self.start_quest('hack')
        self.sent()
        self.advance_time_and_run(41)
        sent = self.sent()
        self.assertEqual(['TIME 1', 'TIME 0', 'FAIL', 'NEXT lockpick 0 3'],
                         sent[-4:])

    def test_settlement_has_no_clock(self):
        self.start_play()
        self.start_quest('settlement')
        self.advance_time_and_run(3)
        sent = self.sent()
        self.assertEqual('RUN settlement 0', sent[-1])

    def test_every_quest_runs(self):
        self.start_play()
        for key, *_ in QUESTS:
            quest = self.start_quest(key)
            self.assertIn('RUN {} {}'.format(key, quest.TIME or 0),
                          self.sent())
            quest.fail()
            self.advance_time_and_run(1)

    def test_a_drain_in_a_quest_goes_to_the_next_one(self):
        self.start_play()
        self.start_quest('hack')
        self.sent()
        self.machine.game.end_ball()
        self.advance_time_and_run(20)
        sent = [line for line in self.sent() if not line.startswith('TIME')]
        self.assertEqual(['NEXT lockpick 0 3'], sent)

    def test_a_drain_in_the_intro_goes_to_the_next_one(self):
        self.start_play()
        self.light_quest()
        self.hit('cross2')
        self.sent()
        self.machine.game.end_ball()
        self.advance_time_and_run(20)
        self.assertEqual('NEXT lockpick 0 3', self.sent()[-1])

    def test_the_game_ending_goes_back_to_attract(self):
        self.start_play()
        self.sent()
        self.machine.game.end_game()
        self.advance_time_and_run(60)
        self.assertIsNone(self.machine.game)
        self.assertEqual('ATTRACT', self.sent()[-1])

    def test_a_display_plugged_in_mid_quest_catches_up(self):
        self.display._resend()
        self.assertEqual(['ATTRACT'], self.sent())
        self.start_play()
        self.start_quest('hack')
        self.advance_time_and_run(5)
        self.sent()
        self.display._resend()
        self.assertEqual(
            ['RUN hack %d' % self.player().quest_time], self.sent())

    def test_the_sketch_knows_the_same_quests(self):
        path = os.path.join(self.get_machine_path(),
                            'hardware', 'quest_display', 'screens.h')
        with open(path, encoding='utf-8') as sketch:
            found = re.findall(
                r'^\s*\{"(\w+)", "[^"]*", "[^"]*", 0x(\w{6})\}',
                sketch.read(), re.MULTILINE)
        self.assertEqual([(q[0], q[2]) for q in QUESTS], found)


class TestLoadsFromConfig(QuestHelpers):

    def get_config_file(self):
        return 'quest_display_test.yaml'

    def setUp(self):
        patcher = patch.object(quest_display, 'find_ports', return_value=[])
        patcher.start()
        self.addCleanup(patcher.stop)
        super().setUp()

    def test_the_config_loads_it_and_the_game_runs_without_a_display(self):
        self.assertEqual([QuestDisplay],
                         [type(code) for code in self.machine.custom_code])
        self.start_play()
        self.start_quest('hack')


class TestDisplayLink(unittest.IsolatedAsyncioTestCase):

    """The real link, with a pseudo-terminal as the ESP32's end."""

    async def asyncSetUp(self):
        self.readies = 0
        self.ports = []
        for name, value in (('find_ports', lambda: self.ports),
                            ('RETRY', .05), ('HELLO_TIMEOUT', .3)):
            patcher = patch.object(quest_display, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        log = logging.getLogger('test_quest_display')
        log.disabled = True
        self.link = DisplayLink(log, self._on_ready)

    def _on_ready(self):
        self.readies += 1
        self.link.send('ATTRACT')

    def plug_in(self):
        board, port = os.openpty()
        tty.setraw(port)
        os.set_blocking(board, False)
        self.ports = [os.ttyname(port)]
        self.addCleanup(os.close, port)
        return board

    @staticmethod
    async def heard(board, text):
        got = b''
        for _ in range(200):
            try:
                got += os.read(board, 1000)
            except BlockingIOError:
                pass
            if text in got:
                return got
            await asyncio.sleep(.01)
        raise AssertionError('{} not in {}'.format(text, got))

    async def test_waits_for_ready_and_comes_back_after_a_restart(self):
        self.link.start()
        self.addCleanup(self.link.stop)
        self.link.send('LIT hack')          # nothing plugged in: dropped
        board = self.plug_in()
        self.addCleanup(os.close, board)
        got = await self.heard(board, b'PING\n')
        self.assertNotIn(b'LIT', got)
        self.link.send('LIT hack')          # not ready yet: dropped
        os.write(board, b'boot noise \xff\r\nREADY quest_display 1\r\n')
        got = await self.heard(board, b'ATTRACT\n')
        self.assertNotIn(b'LIT', got)
        self.link.send('LIT hack')
        await self.heard(board, b'LIT hack\n')
        os.write(board, b'READY quest_display 1\r\n')
        await self.heard(board, b'ATTRACT\n')
        self.assertEqual(2, self.readies)

    async def test_a_board_that_kept_running_answers_ping(self):
        board = self.plug_in()
        self.addCleanup(os.close, board)
        self.link.start()
        self.addCleanup(self.link.stop)
        await self.heard(board, b'PING\n')
        os.write(board, b'OK\r\n')
        await self.heard(board, b'ATTRACT\n')

    async def test_unplugged_and_plugged_back_in(self):
        self.link.start()
        self.addCleanup(self.link.stop)
        for _ in range(2):
            board = self.plug_in()
            await self.heard(board, b'PING\n')
            os.write(board, b'READY quest_display 1\r\n')
            await self.heard(board, b'ATTRACT\n')
            self.ports = []
            os.close(board)
            await asyncio.sleep(.1)
            self.link.send('LIT hack')      # no error while it's gone

    async def test_a_silent_device_is_left_alone(self):
        board = self.plug_in()
        self.addCleanup(os.close, board)
        self.link.start()
        self.addCleanup(self.link.stop)
        await self.heard(board, b'PING\n')
        await asyncio.sleep(.5)
        self.assertEqual(0, self.readies)


class TestFindPorts(unittest.TestCase):

    def test_only_esp32_boards_are_opened(self):
        class Port:
            def __init__(self, device, vid, pid):
                self.device, self.vid, self.pid = device, vid, pid

        ports = [Port('esp32', 0x10C4, 0xEA60), Port('none', None, None)]
        ports += [Port('fast', vid, pid)
                  for vid, pid in quest_display.FAST_USB_IDS]
        with patch.object(quest_display.list_ports, 'comports',
                          return_value=ports):
            self.assertEqual(['esp32'], quest_display.find_ports())
