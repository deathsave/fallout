"""Checks the display's scenes for labels that would show decimal points."""

import glob
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), os.pardir)
PLAIN = 'res://addons/mpf-gmc/classes/mpf_variable.gd'


class TestDisplayNumbers(unittest.TestCase):

    def test_event_arg_labels_show_whole_numbers(self):
        """They arrive as JSON, whose numbers Godot reads as floats (1.0).

        scripts/whole_number_variable.gd rounds them; a plain MPFVariable
        doesn't.
        """
        bad = []
        for folder in ('widgets', 'slides'):
            for path in glob.glob(os.path.join(ROOT, folder, '*.tscn')):
                with open(path, encoding='utf-8') as scene:
                    text = scene.read()
                for script_id in re.findall(
                        r'path="' + re.escape(PLAIN) + r'" id="([^"]+)"',
                        text):
                    script = 'script = ExtResource("%s")' % script_id
                    for node in re.split(r'\n(?=\[node )', text):
                        if script in node and re.search(
                                r'^variable_type = 1$', node, re.M):
                            bad.append('%s: %s' % (
                                os.path.basename(path),
                                re.search(r'name="([^"]+)"', node)[1]))
        self.assertEqual([], bad)
