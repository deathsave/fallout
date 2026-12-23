extends Control
## Skill shot prompt on display 1 (widgets/skill_shot_prompt.tscn). Until
## the left spinner opens the window it shows LEFT SPINNER and a hint to
## plunge all the way around; once it's open, HIT A LIT SHOT with the
## seconds left, pulsing so the eye finds it.
##
## Reads the hidden WindowVar label (skill_window: 0 until the left spinner
## is hit, then 1).

@onready var _target: Label = $Target
@onready var _value: Label = $Value
@onready var _hint: Label = $Hint
@onready var _window_var: Label = $WindowVar

var _t: float = 0.0


func _ready() -> void:
	_window_var.visible = false


func _process(delta: float) -> void:
	_t += delta
	var open := _window_var.text == "1"
	_hint.visible = not open
	_value.visible = open
	_target.modulate.a = 0.55 + 0.45 * (0.5 + 0.5 * sin(_t * 10.0)) if open else 1.0
