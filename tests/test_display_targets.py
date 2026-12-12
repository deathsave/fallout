"""Checks that widgets for the second monitor say so."""

import glob
import os
import unittest

from ruamel.yaml import YAML

ROOT = os.path.join(os.path.dirname(__file__), os.pardir)


class TestDisplayTargets(unittest.TestCase):

    def players(self, section):
        """(file, event, name, settings) of every entry in the configs."""
        loader = YAML(typ='safe')
        loader.constructor.yaml_constructors.setdefault(
            'tag:yaml.org,2002:omap', lambda *_: None)
        paths = (glob.glob(os.path.join(ROOT, 'config', '*.yaml'))
                 + glob.glob(os.path.join(ROOT, 'modes', '*', 'config',
                                          '*.yaml')))
        for path in paths:
            with open(path, encoding='utf-8') as config:
                data = loader.load(config) or {}
            for event, entries in (data.get(section) or {}).items():
                if isinstance(entries, dict):
                    for name, settings in entries.items():
                        yield os.path.basename(path), event, name, settings or {}

    def test_widgets_go_to_the_monitor_their_slide_is_on(self):
        """GMC looks for the slide on display 1 only, unless target says."""
        display2 = {name for _, _, name, settings
                    in self.players('slide_player')
                    if settings.get('target') == 'display2'}
        self.assertIn('vats_slide', display2)
        wrong = ['%s: %s on %s' % (path, name, event)
                 for path, event, name, settings in self.players('widget_player')
                 if settings.get('slide') in display2
                 and settings.get('target') != 'display2']
        self.assertEqual([], wrong)
