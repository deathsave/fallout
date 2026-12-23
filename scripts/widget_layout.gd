extends Control
## Keeps display 1's mode widgets from drawing over each other
## (slides/base_slide.tscn, node WidgetLayout).
##
## GMC puts every widget the modes add to base_slide into one container,
## _base_slide_widgets, and draws them all at once. Several modes can run
## together (V.A.T.S., Radstorm, Creature Hunt, the Deathclaw Alpha and a
## quest; V.A.T.S. carries on into a multiball), and their HUDs all use the
## middle of the screen, so they used to pile up. This script, every frame:
##
## - shows one mode HUD (MODE_HUDS) at a time. A new one comes to the front
##   when it starts; with two or more they take turns, ROTATE_SECS each, and
##   a row of tabs under the middle (Tabs) names them all, the one showing
##   lit up. The tabs are drawn over the widgets and hide while a pop-up is
##   up.
## - shows only the newest pop-up, and no HUD or tabs while it's up. A
##   pop-up is any widget with an expire (base_slide holds a live expire
##   timer for it; priorities can't tell, since GMC adds the mode's own
##   priority to each widget's). An older one still up comes back when the
##   newer one goes; each still expires on its own time.
##
## Everything else (perk, power armor, Nuka-Cola, skill shot, other scores,
## and OWN_PLACE: the radio's song and the S.P.E.C.I.A.L. letter) has its
## own place on screen and is left alone. The tabs wait while the skill shot
## prompt (TABS_WAIT_FOR) is up, since they'd run into it.

## widget name -> its tab
const MODE_HUDS := {
	"vats_hud": "V.A.T.S.",
	"radstorm_hud": "RADSTORM",
	"creature_hunt_hud": "HUNT",
	"deathclaw_hud": "ALPHA",
	"quest_hud": "QUEST",
	"great_war_hud": "GREAT WAR",
	"hoover_dam_hud": "HOOVER DAM",
	"mutation_jackpot": "MUTATION",
}
const ROTATE_SECS := 3.0
## come and go, but each has its own place (the radio's song at the bottom
## left, the S.P.E.C.I.A.L. letter under the score), so they're not pop-ups
const OWN_PLACE := ["radio_now_playing", "special_letter"]
## the tabs would run into it (bottom middle), so they wait while it's up
const TABS_WAIT_FOR := "skill_shot_prompt"

const TAB_ON := Color(0.2, 1, 0.3, 1)
const TAB_OFF := Color(0.2, 1, 0.3, 0.55)

@export var tab_font: Font

var _seen := {}             # widget instance id -> arrival order
var _arrivals := 0
var _current_id := 0        # instance id of the HUD showing
var _shown_for := 0.0       # seconds it's been showing
var _newest_hud := -1       # arrival order of the newest HUD last frame
var _tab_key := ""          # the tabs as last built

@onready var _tabs: HBoxContainer = $Tabs


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tabs.visible = false


func _process(delta: float) -> void:
	var box := get_parent().get_node_or_null("_base_slide_widgets")
	if box == null:
		_tabs.visible = false
		return
	var huds: Array = []
	var popups: Array = []
	var live := {}
	var tabs_wait := false
	for w in box.get_children():
		var id := w.get_instance_id()
		live[id] = true
		if not _seen.has(id):
			_seen[id] = _arrivals
			_arrivals += 1
		var name := _widget_name(w)
		if MODE_HUDS.has(name):
			huds.append(w)
		elif name == TABS_WAIT_FOR:
			tabs_wait = true
		elif _expires(w) and name not in OWN_PLACE:
			popups.append(w)
	for id in _seen.keys():
		if not live.has(id):
			_seen.erase(id)
	var by_arrival := func(a, b): return _seen[a.get_instance_id()] < _seen[b.get_instance_id()]
	huds.sort_custom(by_arrival)
	popups.sort_custom(by_arrival)
	_layout_huds(huds, delta)
	for i in popups.size():
		popups[i].visible = i == popups.size() - 1
	# the tabs go over the HUDs (V.A.T.S. covers the whole screen), so this
	# node stays after the widgets GMC adds; and while a pop-up is up, it
	# has the middle to itself: no HUD, no tabs (the HUDs keep taking turns
	# underneath)
	if get_index() < box.get_index():
		get_parent().move_child(self, -1)
	if not popups.is_empty():
		for w in huds:
			w.visible = false
		_tabs.visible = false
	if tabs_wait:
		_tabs.visible = false


func _layout_huds(huds: Array, delta: float) -> void:
	var current: Node = null
	for w in huds:
		if w.get_instance_id() == _current_id:
			current = w
	var newest: int = _seen[huds[-1].get_instance_id()] if not huds.is_empty() else -1
	if newest > _newest_hud:
		# a HUD that has just started comes to the front
		current = huds[-1]
		_shown_for = 0.0
	elif current == null:
		# the one showing has gone: the first of the rest
		current = huds[0] if not huds.is_empty() else null
		_shown_for = 0.0
	else:
		_shown_for += delta
		if huds.size() > 1 and _shown_for >= ROTATE_SECS:
			current = huds[(huds.find(current) + 1) % huds.size()]
			_shown_for = 0.0
	_newest_hud = newest
	_current_id = current.get_instance_id() if current else 0
	for w in huds:
		w.visible = w == current
	_update_tabs(huds, current)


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
	var timers = get_parent().get("_expirations")
	if not timers is Dictionary:
		return false
	var timer = timers.get(_widget_name(w))
	return is_instance_valid(timer) and not timer.is_stopped()
