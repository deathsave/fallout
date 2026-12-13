extends Control
## The maintenance menu on display 1 (slides/maintenance.tscn). Draws the
## four items from modes/maintenance and highlights the picked one, from the
## machine variables that mode sets: maint_index, maint_state (menu, volume
## or confirm), maint_volume (%) and maint_message.

const ITEMS := ["VOLUME", "RESET HIGH SCORES", "RESET AUDITS", "EXIT"]
const GREEN := Color(0.2, 1, 0.2, 1)
const DIM := Color(0, 0.45, 0, 1)
const WARN := Color(1, 0.75, 0.2, 1)

@export var item_labels: Array[Label] = []
@export var hint: Label
@export var message: Label
@export var volume_bar: ProgressBar


func _ready() -> void:
	MPF.game.connect("machine_update", _on_machine_update)
	_refresh()


func _on_machine_update(var_name: String, _value: Variant) -> void:
	if var_name.begins_with("maint_"):
		_refresh()


func _var(name: String, fallback: Variant) -> Variant:
	var value = MPF.game.machine_vars.get(name)
	return fallback if value == null else value


func _refresh() -> void:
	var index: int = int(_var("maint_index", 0))
	var state: String = str(_var("maint_state", "menu"))
	var volume: int = int(_var("maint_volume", 80))
	for i in item_labels.size():
		var label := item_labels[i]
		var text: String = ITEMS[i]
		if i == 0:
			text = "VOLUME  %d%%" % volume
		var picked := i == index
		label.text = ("> " if picked else "  ") + text
		label.add_theme_color_override("font_color",
			(WARN if state == "confirm" else GREEN) if picked else DIM)
	volume_bar.value = volume
	volume_bar.visible = state == "volume"
	match state:
		"volume":
			hint.text = "FLIPPERS: DOWN / UP    START: DONE"
		"confirm":
			hint.text = "START: CONFIRM %s    FLIPPER: CANCEL" % ITEMS[index]
		_:
			hint.text = "FLIPPERS: MOVE    START: SELECT"
	message.text = str(_var("maint_message", ""))
