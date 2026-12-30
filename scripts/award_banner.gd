extends Control
## Short awards on display 2 (window.tscn, over display2): what was achieved
## and what it paid, in a solid strip along the top.
##
## display 1's pop-ups are only up for a second, one at a time, and a short
## one is skipped while a long one is up (scripts/widget_layout.gd). That
## script hands every short pop-up to add_popup() here too, skipped or not,
## and they show one after another. The strip covers only the titles of
## display 2's game screens (status monitor, V.A.T.S., mutation).

const GROUP := "award_banner"   # widget_layout.gd calls it by this name
const HEIGHT := 200.0
const SHOW_SECS := 2.0
const BUSY_SECS := 1.0          # each, when more are waiting
const MAX_WAITING := 5          # the oldest go first if it's ever more
const READ_AFTER := 0.1         # the pop-up's labels have their values by now

const GREEN := Color(0.2, 1, 0.3, 1)
const CREAM := Color(1, 1, 0.85, 1)
const FONT := preload("res://fonts/ShareTechMono-Regular.ttf")

## pop-ups that draw their own text from a number:
## widget name -> [title, amount, the hidden label with the number]
const FROM_NUMBER := {
	"ball_locked": ["BALL %s LOCKED", "", "BallVar"],
	"fusion_core_charge": ["FUSION CORE", "%s / 5", "ChargeVar"],
}

var _waiting: Array = []        # [title, amount]
var _shown_for := 0.0

var _title := _label(76, GREEN)
var _amount := _label(68, CREAM)


func _ready() -> void:
	add_to_group(GROUP)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	var row := HBoxContainer.new()
	row.size = Vector2(1920, HEIGHT)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 60)
	row.add_child(_title)
	row.add_child(_amount)
	add_child(row)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 1920, HEIGHT), Color(0, 0.09, 0.03, 1))
	draw_rect(Rect2(0, HEIGHT - 6, 1920, 6), GREEN)


func _process(delta: float) -> void:
	if not visible:
		return
	_shown_for += delta
	if _shown_for < (SHOW_SECS if _waiting.is_empty() else BUSY_SECS):
		return
	if _waiting.is_empty():
		visible = false
	else:
		_show_next()


## Show what a display 1 pop-up says, after any already waiting.
func add_popup(popup: Node, popup_name: String) -> void:
	await get_tree().create_timer(READ_AFTER).timeout
	if not is_instance_valid(popup):
		return
	var award := _read(popup, popup_name)
	if award[0] == "":
		return
	_waiting.append(award)
	if _waiting.size() > MAX_WAITING:
		_waiting.pop_front()
	if not visible:
		_show_next()


func _show_next() -> void:
	var award: Array = _waiting.pop_front()
	_title.text = award[0]
	_amount.text = award[1]
	_amount.visible = award[1] != ""
	_shown_for = 0.0
	visible = true


func _read(popup: Node, popup_name: String) -> Array:
	var texts: Array = []
	for l in popup.find_children("*", "Label", true, false):
		if FROM_NUMBER.has(popup_name) and l.name == FROM_NUMBER[popup_name][2]:
			var parts: Array = FROM_NUMBER[popup_name]
			return [parts[0].replace("%s", l.text), parts[1].replace("%s", l.text)]
		if l.visible and l.text != "":
			texts.append(l.text)
	return [texts[0] if texts.size() > 0 else "",
		texts[1] if texts.size() > 1 else ""]


func _label(font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", FONT)
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l
