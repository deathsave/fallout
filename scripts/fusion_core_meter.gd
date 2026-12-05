extends Control
## Fusion core charge for display 1 (widgets/fusion_core_charge.tscn): five
## cells, filled cyan up to the charge in the hidden ChargeVar label
## (fusion_charge), the newest one flashing in.

const CELLS := 5
const CELL := Vector2(110, 54)
const GAP := 14.0
const CYAN := Color(0.0, 0.87, 1.0)
const DIM := Color(0.0, 0.2, 0.25, 0.85)
const EDGE := Color(0.7, 0.95, 1.0)

@onready var _charge_var: Label = $ChargeVar
var _t := 0.0


func _ready() -> void:
	_charge_var.visible = false


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var charge := int(_charge_var.text) if _charge_var.text.is_valid_int() else 0
	var width := CELLS * CELL.x + (CELLS - 1) * GAP
	var x0 := (size.x - width) / 2.0
	for i in CELLS:
		var r := Rect2(Vector2(x0 + i * (CELL.x + GAP), 0), CELL)
		var fill := DIM
		if i < charge:
			fill = CYAN
			# the cell just charged blinks for its first second
			if i == charge - 1 and _t < 1.0 and int(_t * 8.0) % 2 == 1:
				fill = Color.WHITE
		draw_rect(r.grow(4), Color.BLACK)
		draw_rect(r, fill)
		draw_rect(r, EDGE, false, 3.0)
