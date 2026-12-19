extends Control
## Karma menu on display 1 (widgets/karma_menu.tscn): GOOD on the left,
## NEUTRAL in the middle (both flippers), EVIL on the right, before each
## player's first ball. The picked side
## (karma_pick, read from the hidden PickVar label) is lit and pulses; the
## other is dimmed (darker, never see-through: the boxes are solid). With
## no side yet both sit half lit. One flipper press chooses for the whole
## game and closes the menu (modes/karma).

@onready var _good: Control = $Good
@onready var _evil: Control = $Evil
@onready var _neutral: Control = $Neutral
@onready var _pick_var: Label = $PickVar

var _t: float = 0.0


func _ready() -> void:
	_pick_var.visible = false


func _process(delta: float) -> void:
	_t += delta
	var pick := _pick_var.text
	var pulse := 0.8 + 0.2 * (0.5 + 0.5 * sin(_t * 6.0))
	_light(_good, pick == "GOOD", pick == "", pulse)
	_light(_evil, pick == "EVIL", pick == "", pulse)
	_light(_neutral, pick == "NEUTRAL", pick == "", pulse)


func _light(panel: Control, picked: bool, none: bool, pulse: float) -> void:
	if picked:
		panel.modulate = Color(pulse, pulse, pulse, 1)
		panel.scale = Vector2.ONE * 1.06
	elif none:
		panel.modulate = Color(0.8, 0.8, 0.8, 1)
		panel.scale = Vector2.ONE
	else:
		panel.modulate = Color(0.5, 0.5, 0.5, 1)
		panel.scale = Vector2.ONE
