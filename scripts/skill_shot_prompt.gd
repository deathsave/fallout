extends Control
## Skill shot prompt on display 1 (widgets/skill_shot_prompt.tscn): the shot
## to aim for, what it is worth, and - while the ball is still in the shooter
## lane - arrows either side and a hint that the flippers change it. After the
## plunge the arrows and hint go away, since the shot is locked in.
##
## Reads the hidden SelectingVar label (skill_selecting: 1 while the ball is
## in the shooter lane, 0 once it has been plunged).

@onready var _left: Polygon2D = $LeftArrow
@onready var _right: Polygon2D = $RightArrow
@onready var _hint: Label = $Hint
@onready var _selecting_var: Label = $SelectingVar

var _t: float = 0.0


func _ready() -> void:
	_selecting_var.visible = false


func _process(delta: float) -> void:
	_t += delta
	var selecting := _selecting_var.text == "1"
	for n in [_left, _right, _hint]:
		n.visible = selecting
	if not selecting:
		return
	# arrows pulse so the eye finds them
	var a := 0.55 + 0.45 * (0.5 + 0.5 * sin(_t * 6.0))
	_left.modulate.a = a
	_right.modulate.a = a
