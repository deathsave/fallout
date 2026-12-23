"""Checks display 1's widget layout (scripts/widget_layout.gd) knows every
widget the modes put on base_slide: each mode HUD takes its turn in the
middle, and each pop-up is high enough to count as one."""

import glob
import os
import re
import unittest

from ruamel.yaml import YAML

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# on base_slide the whole time they're needed, each in its own place
# (not the middle), so the layout leaves them alone
OWN_PLACE = {
    'perk_active', 'power_armor_status', 'nuka_cola_active',
    'skill_shot_prompt', 'other_scores', 'karma_menu',
    'radio_now_playing',
}


def base_slide_widgets():
    """(widget, priority, expire) for each widget_player entry that adds a
    widget to base_slide."""
    yaml = YAML(typ='safe', pure=True)
    found = []
    files = sorted(glob.glob(os.path.join(ROOT, 'modes', '*', 'config',
                                          '*.yaml')))
    files.append(os.path.join(ROOT, 'config', 'common.yaml'))
    for path in files:
        with open(path) as f:
            config = yaml.load(f) or {}
        for widgets in (config.get('widget_player') or {}).values():
            if not isinstance(widgets, dict):
                continue
            for name, settings in widgets.items():
                settings = settings if isinstance(settings, dict) else {}
                if settings.get('action') in ('remove', 'update'):
                    continue
                if settings.get('slide', 'base_slide') != 'base_slide':
                    continue
                found.append((name, settings.get('priority', 0),
                              settings.get('expire')))
    return found


def layout_constants():
    with open(os.path.join(ROOT, 'scripts', 'widget_layout.gd')) as f:
        script = f.read()
    huds = re.search(r'const MODE_HUDS := \{(.*?)\n\}', script, re.S).group(1)
    return (set(re.findall(r'"(\w+)":', huds)),
            int(re.search(r'const POPUP_PRIORITY := (\d+)', script).group(1)),
            set(re.findall(r'"(\w+)"', re.search(
                r'const NOT_POPUPS := \[(.*?)\]', script).group(1))))


class TestWidgetLayout(unittest.TestCase):

    def test_every_mode_hud_takes_turns(self):
        huds, popup_priority, _ = layout_constants()
        for name, priority, expire in base_slide_widgets():
            if expire or name in OWN_PLACE:
                continue
            self.assertIn(name, huds,
                          '%s stays up in the middle: add it to MODE_HUDS'
                          % name)
            self.assertLess(priority, popup_priority, name)

    def test_every_popup_counts_as_one(self):
        huds, popup_priority, not_popups = layout_constants()
        for name, priority, expire in base_slide_widgets():
            if not expire or name in OWN_PLACE:
                continue
            self.assertGreaterEqual(
                priority, popup_priority,
                '%s comes and goes: give it priority %d or more'
                % (name, popup_priority))
            self.assertNotIn(name, not_popups)
            self.assertNotIn(name, huds)

    def test_mode_huds_exist(self):
        huds, _, _ = layout_constants()
        for name in huds:
            self.assertTrue(os.path.exists(
                os.path.join(ROOT, 'widgets', name + '.tscn')), name)

    def test_base_slide_has_the_layout(self):
        with open(os.path.join(ROOT, 'slides', 'base_slide.tscn')) as f:
            slide = f.read()
        self.assertIn('res://scripts/widget_layout.gd', slide)
        self.assertIn('[node name="Tabs" type="HBoxContainer" '
                      'parent="WidgetLayout"]', slide)
