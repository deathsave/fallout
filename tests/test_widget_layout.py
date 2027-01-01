"""Checks display 1's widget layout (scripts/widget_layout.gd) knows every
widget the modes put on base_slide: each one that stays up in the middle
is a mode HUD with a place in the priority order. (Pop-ups are the ones with an expire;
the layout finds those itself.)"""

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
    'skill_shot_prompt', 'other_scores', 'companion_menu',
    'radio_now_playing', 'special_letter',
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


def layout_script():
    with open(os.path.join(ROOT, 'scripts', 'widget_layout.gd')) as f:
        return f.read()


def mode_huds():
    """The mode HUDs, highest priority first."""
    huds = re.search(r'const MODE_HUDS := \{(.*?)\n\}', layout_script(),
                     re.S).group(1)
    return re.findall(r'"(\w+)":', huds)


def long_popups():
    names = re.search(r'const LONG_POPUPS := \[(.*?)\n\]', layout_script(),
                      re.S).group(1)
    return set(re.findall(r'"(\w+)"', names))


def side_widgets():
    sides = re.search(r'const SIDE_CLASHES := \{(.*?)\n\}', layout_script(),
                      re.S).group(1)
    return set(re.findall(r'"(\w+)": \[', sides))


def ms(expire):
    expire = str(expire)
    if expire.endswith('ms'):
        return float(expire[:-2])
    return float(expire.rstrip('s')) * 1000


class TestWidgetLayout(unittest.TestCase):

    def test_every_mode_hud_has_a_priority(self):
        huds = mode_huds()
        for name, _, expire in base_slide_widgets():
            if expire or name in OWN_PLACE:
                continue
            self.assertIn(name, huds,
                          '%s stays up in the middle: add it to MODE_HUDS'
                          % name)

    def test_no_mode_hud_expires(self):
        huds = mode_huds()
        for name, _, expire in base_slide_widgets():
            if expire:
                self.assertNotIn(name, huds, '%s would count as a pop-up'
                                 % name)

    def test_mode_huds_exist(self):
        huds = mode_huds()
        for name in huds:
            self.assertTrue(os.path.exists(
                os.path.join(ROOT, 'widgets', name + '.tscn')), name)

    def test_the_priority_order(self):
        self.assertEqual(
            ['great_war_hud', 'hoover_dam_hud', 'mutation_jackpot',
             'deathclaw_hud', 'quest_hud', 'vats_hud', 'creature_hunt_hud',
             'radstorm_hud'], mode_huds())

    def test_pop_ups_are_short_unless_listed(self):
        # balls 1-3 locked: the ball drops and the bars shut first
        for name, _, expire in base_slide_widgets():
            if not expire or name in OWN_PLACE or name == 'ball_locked':
                continue
            if name in long_popups():
                self.assertGreater(ms(expire), 1000, name)
            else:
                self.assertEqual(1000, ms(expire), name)

    def test_long_pop_ups_exist(self):
        self.assertLessEqual(long_popups(), {
            name for name, _, expire in base_slide_widgets() if expire})

    def test_short_pop_ups_can_be_read_by_display_2(self):
        """award_banner.gd shows a pop-up's labels, or builds the text from a
        hidden one for the pop-ups it lists."""
        with open(os.path.join(ROOT, 'scripts', 'award_banner.gd')) as f:
            listed = dict(re.findall(r'"(\w+)": \[.*"(\w+)"\],', f.read()))
        for name, _, expire in base_slide_widgets():
            if not expire or name in OWN_PLACE or name in long_popups():
                continue
            with open(os.path.join(ROOT, 'widgets', name + '.tscn')) as f:
                scene = f.read()
            if name in listed:
                self.assertIn('[node name="%s" type="Label"' % listed[name],
                              scene, name)
                continue
            labels = re.findall(r'\[node name="\w+" type="Label"[^\[]*', scene)
            self.assertTrue([x for x in labels if 'visible = false' not in x],
                            '%s has no text for display 2' % name)

    def test_display_2_has_the_award_banner(self):
        with open(os.path.join(ROOT, 'window.tscn')) as f:
            window = f.read()
        self.assertIn('res://scripts/award_banner.gd', window)
        self.assertIn('[node name="AwardBanner" type="Control" '
                      'parent="SecondMonitor"]', window)

    def test_side_widgets_are_all_known(self):
        self.assertEqual(OWN_PLACE - {'companion_menu'}, side_widgets())

    def test_letters_wait_as_long_as_the_pop_ups_last(self):
        """special.py's POPUPS matches the widget_player expires."""
        from modes.special.code.special import LETTER_MS, POPUPS
        yaml = YAML(typ='safe', pure=True)
        longest = {}
        for path in glob.glob(os.path.join(ROOT, 'modes', '*', 'config',
                                           '*.yaml')):
            with open(path) as f:
                players = (yaml.load(f) or {}).get('widget_player') or {}
            for event, widgets in players.items():
                for settings in widgets.values():
                    if settings.get('expire') and \
                            settings.get('slide') == 'base_slide':
                        longest[event] = max(longest.get(event, 0),
                                             ms(settings['expire']))
        for event, popup_ms in POPUPS.items():
            self.assertEqual(longest[event], popup_ms, event)
        self.assertEqual(longest['special_letter_show'], LETTER_MS)

    def test_base_slide_has_the_layout(self):
        with open(os.path.join(ROOT, 'slides', 'base_slide.tscn')) as f:
            slide = f.read()
        self.assertIn('res://scripts/widget_layout.gd', slide)
        self.assertIn('[node name="Tabs" type="HBoxContainer" '
                      'parent="WidgetLayout"]', slide)

    def test_own_place_widgets_exist(self):
        with open(os.path.join(ROOT, 'scripts', 'widget_layout.gd')) as f:
            script = f.read()
        names = re.findall(r'"(\w+)"', re.search(
            r'const OWN_PLACE := \[(.*?)\]', script).group(1))
        names.append(re.search(r'const TABS_WAIT_FOR := "(\w+)"',
                               script).group(1))
        for name in names:
            self.assertTrue(os.path.exists(
                os.path.join(ROOT, 'widgets', name + '.tscn')), name)
