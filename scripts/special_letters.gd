extends RichTextLabel
## S P E C I A L across the top of display 2 (slides/status_monitor.tscn):
## the letters the player has earned (special_mask, modes/special) lit
## gold, the rest dim. All seven lit flash: the Battle of Hoover Dam is lit.

const LETTERS = "SPECIAL"
@export var lit_color: Color = Color(1, 0.72, 0.1)
@export var dim_color: Color = Color(0, 0.3, 0)
@export var flash_color: Color = Color(1, 1, 0.85)

var _mask: int = 0
var _t: float = 0.0


func _ready() -> void:
	bbcode_enabled = true
	MPF.game.connect("player_update", _on_player_update)
	_mask = int(MPF.game.player.get("special_mask", 0))
	_refresh()


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == "special_mask":
		_mask = int(value)
		_refresh()


func _process(delta: float) -> void:
	if _mask == 127:
		_t += delta
		_refresh()


func _refresh() -> void:
	var all_lit := _mask == 127
	var flash := all_lit and int(_t * 6.0) % 2 == 1
	var parts: PackedStringArray = []
	for i in LETTERS.length():
		var color := dim_color
		if _mask & (1 << i):
			color = flash_color if flash else lit_color
		parts.append("[color=#%s]%s[/color]" % [color.to_html(false), LETTERS[i]])
	text = "[center]%s[/center]" % " ".join(parts)
