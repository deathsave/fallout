"""Shared base test case for MPF 0.80."""

import os

from mpf.tests.MpfMachineTestCase import MpfMachineTestCase
from mpf.tests.MpfTestCase import MpfTestCase


class FalloutMachineTestCase(MpfMachineTestCase):

    """Machine test case that works with MPF 0.80 (no mpf-mc).

    MPF 0.80's MpfMachineTestCase still tries to mock the old Kivy
    mpf-mc config players by importing ``mpfmc``, which no longer
    exists. In 0.80 slide_player, sound_player and widget_player are
    built into MPF core, so we skip that mock entirely.
    """

    # the Mysterious Stranger (modes/stranger) turns up at random on ramps
    # and the scoop, paying 100,000+: off unless a test wants him, so he
    # can't throw other tests' scores
    STRANGER_CHANCE = 0.0

    # ramp combos (modes/combos) pay for ramps close together, which many
    # tests hit: off unless a test wants them
    COMBOS = False

    # companions (modes/companions) boost scores and make modes easier to
    # start: nobody joins unless a test wants one
    COMPANIONS = False

    def setUp(self):
        MpfTestCase.setUp(self)
        self.machine.modes['stranger'].chance = self.STRANGER_CHANCE
        self.machine.modes['combos'].scoring = self.COMBOS
        self.machine.modes['companions'].choosing = self.COMPANIONS

    def get_config_file(self):
        return 'config.yaml'

    def get_machine_path(self):
        return os.path.abspath(os.path.join(
            os.path.realpath(__file__),
            os.pardir, os.pardir
        ))
