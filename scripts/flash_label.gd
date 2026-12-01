extends Label
## Flashes between its font colour and `flash_color`.

@export var flash_color: Color = Color(1, 0.9, 0.1)
## flashes per second
@export var rate: float = 4.0

var _t: float = 0.0
var _color: Color


func _ready() -> void:
	_color = get_theme_color("font_color")


func _process(delta: float) -> void:
	_t += delta
	add_theme_color_override("font_color", _color if int(_t * rate * 2.0) % 2 == 0 else flash_color)
