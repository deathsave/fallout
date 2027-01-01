extends Control
## Shows one graphic at a time in the middle of display 1
## (slides/base_slide.tscn, node WidgetLayout).
##
## GMC puts every widget the modes add to base_slide into one container,
## _base_slide_widgets, and draws them all at once; a widget's priority only
## says which is in front. This script picks, every frame:
##
## - the mode HUD: the running mode highest in MODE_HUDS. With two or more
##   running, a row of small tabs under the middle (Tabs) names them all,
##   the one showing lit up (not on V.A.T.S., which fills the screen).
## - a pop-up (something was achieved) replaces the HUD, the tabs and the
##   side widgets until it expires, about a second, then the HUD is back. A
##   pop-up is any widget with an expire (base_slide holds a live expire
##   timer for it; priorities can't tell, since GMC adds the mode's own
##   priority to each widget's). A newer pop-up replaces the one showing,
##   which doesn't come back. The exception: a LONG_POPUPS one is only
##   replaced by another of those, and a short one that comes meanwhile is
##   skipped. Every short one also goes to display 2, skipped or not
##   (scripts/award_banner.gd).
## - the side widgets (perk, power armor, Nuka-Cola, other scores, the
##   radio's song, the S.P.E.C.I.A.L. letter, the skill shot prompt) have
##   their own places, and hide only when what's showing would run into
##   them (SIDE_CLASHES).
##
## The score, player and ball are part of the slide and always show, except
## under the few pop-ups that cover the whole screen.

## widget name -> its tab, highest priority first
const MODE_HUDS := {
	"great_war_hud": "GREAT WAR",
	"hoover_dam_hud": "HOOVER DAM",
	"mutation_jackpot": "MUTATION",
	"deathclaw_hud": "ALPHA",
	"quest_hud": "QUEST",
	"vats_hud": "V.A.T.S.",
	"creature_hunt_hud": "HUNT",
	"radstorm_hud": "RADSTORM",
}
## pop-ups to read or watch to the end: a short one can't cut them off
const LONG_POPUPS := [
	"quest_intro", "great_war_intro", "hoover_dam_intro",
	"vault_multiball_started", "power_armor_suit_up", "perk_roulette",
	"extra_ball_awarded", "shoot_again", "great_war_lit", "great_war_over",
	"hoover_dam_lit", "hoover_dam_over",
]
## come and go, but each has its own place (the radio's song at the bottom
## left, the S.P.E.C.I.A.L. letter under the score), so they're not pop-ups
const OWN_PLACE := ["radio_now_playing", "special_letter"]
## side widget -> what it hides for, besides any pop-up. (The perk's cards
## are handled in _layout_sides: its text stays.)
const SIDE_CLASHES := {
	"radio_now_playing": ["great_war_hud", "hoover_dam_hud",
		"mutation_jackpot", "deathclaw_hud", "quest_hud", "vats_hud",
		"creature_hunt_hud", "companion_menu"],
	"other_scores": ["vats_hud", "mutation_jackpot", "companion_menu"],
	"nuka_cola_active": ["vats_hud"],
	"skill_shot_prompt": ["vats_hud", "quest_hud"],
	"special_letter": [],
	"power_armor_status": [],
	"perk_active": [],
}
## these leave the top right clear for the perk's cards
const CLEAR_OF_CARDS := ["radstorm_hud"]
## the tabs would run into it (bottom middle), so they wait while it's up
const TABS_WAIT_FOR := "skill_shot_prompt"
## V.A.T.S. fills the screen, so there's no room for tabs on it
const NO_TABS := "vats_hud"

const TAB_ON := Color(0.2, 1, 0.3, 1)
const TAB_OFF := Color(0.2, 1, 0.3, 0.55)

@export var tab_font: Font

var _time_left := {}        # pop-up instance id -> its expire timer last frame
var _popup_id := 0          # instance id of the pop-up showing
var _tab_key := ""          # the tabs as last built

@onready var _tabs: HBoxContainer = $Tabs


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tabs.visible = false


func _process(_delta: float) -> void:
	var box := get_parent().get_node_or_null("_base_slide_widgets")
	if box == null:
		_tabs.visible = false
		return
	var huds: Array = []
	var popups: Array = []
	var sides: Array = []
	var companion_menu := false
	for w in box.get_children():
		var name := _widget_name(w)
		if MODE_HUDS.has(name):
			huds.append(w)
		elif SIDE_CLASHES.has(name):
			sides.append(w)
		elif name == "companion_menu":
			companion_menu = true
		elif _expires(w) and name not in OWN_PLACE:
			popups.append(w)
	var popup := _pick_popup(popups)
	for w in popups:
		w.visible = w == popup

	var order := MODE_HUDS.keys()
	huds.sort_custom(func(a, b):
		return order.find(_widget_name(a)) < order.find(_widget_name(b)))
	var hud: Node = huds[0] if not huds.is_empty() else null
	for w in huds:
		w.visible = w == hud and popup == null

	var showing := []
	if hud:
		showing.append(_widget_name(hud))
	if companion_menu:
		showing.append("companion_menu")
	var tabs_wait := _layout_sides(sides, showing, popup != null)

	# the tabs go over the HUDs, so this node stays after the widgets GMC adds
	if get_index() < box.get_index():
		get_parent().move_child(self, -1)
	_update_tabs(huds, hud)
	if popup or tabs_wait or NO_TABS in showing:
		_tabs.visible = false


## the pop-up to show: see the top of the file
func _pick_popup(popups: Array) -> Node:
	var current: Node = null
	for w in popups:
		if w.get_instance_id() == _popup_id:
			current = w
	var left := {}
	var fresh: Array = []
	for w in popups:
		var id: int = w.get_instance_id()
		left[id] = _timer(w).time_left
		# new, or played again while it was still up (GMC keeps the widget
		# and restarts its timer)
		if not _time_left.has(id) or left[id] > _time_left[id] + 0.02:
			fresh.append(w)
	_time_left = left
	for w in fresh:
		if not _is_long(w):
			get_tree().call_group("award_banner", "add_popup", w, _widget_name(w))
		if current == null or _is_long(w) or not _is_long(current):
			current = w
	_popup_id = current.get_instance_id() if current else 0
	return current


func _is_long(w: Node) -> bool:
	return _widget_name(w) in LONG_POPUPS


## Hide the side widgets that would run into what's showing. Returns true if
## the tabs have to wait for one that isn't.
func _layout_sides(sides: Array, showing: Array, popup: bool) -> bool:
	var tabs_wait := false
	for w in sides:
		var name := _widget_name(w)
		w.visible = not popup and not SIDE_CLASHES[name].any(
			func(other): return other in showing)
		if name == TABS_WAIT_FOR and w.visible:
			tabs_wait = true
		if name == "perk_active":
			w.get_node("Hud").show_cards = showing.all(
				func(other): return other in CLEAR_OF_CARDS)
	return tabs_wait


func _update_tabs(huds: Array, current: Node) -> void:
	_tabs.visible = huds.size() > 1
	if not _tabs.visible:
		return
	var key := ""
	for w in huds:
		key += _widget_name(w) + ";"
	if key != _tab_key:
		_tab_key = key
		for c in _tabs.get_children():
			c.queue_free()
		for w in huds:
			var tab := Label.new()
			tab.text = MODE_HUDS[_widget_name(w)]
			if tab_font:
				tab.add_theme_font_override("font", tab_font)
			tab.add_theme_font_size_override("font_size", 30)
			tab.add_theme_color_override("font_outline_color", Color(0, 0, 0, 1))
			tab.add_theme_constant_override("outline_size", 10)
			tab.set_meta("hud", _widget_name(w))
			_tabs.add_child(tab)
	var lit := _widget_name(current) if current else ""
	var i := 0
	for tab in _tabs.get_children():
		if tab.is_queued_for_deletion():
			continue
		var on: bool = i < huds.size() and huds[i] == current
		tab.add_theme_color_override("font_color", TAB_ON if on else TAB_OFF)
		i += 1


func _widget_name(w: Node) -> String:
	var key = w.get("key")
	return key if key is String and key != "" else String(w.name)


## true if base_slide will take w away on a timer (a widget_player expire)
func _expires(w: Node) -> bool:
	return _timer(w) != null


func _timer(w: Node) -> Timer:
	var timers = get_parent().get("_expirations")
	if not timers is Dictionary:
		return null
	var timer = timers.get(_widget_name(w))
	return timer if is_instance_valid(timer) and not timer.is_stopped() else null
