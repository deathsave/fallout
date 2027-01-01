extends TextureRect
## A companion's picture (modes/companions): loads
## images/companions/<key>.png for the player variable variable_name
## ("nick" -> nick.png), filling the box and cropping what doesn't fit. With
## no picture for them it draws a plain figure and their initial, so a
## companion gets theirs just by adding its file.

const DIR := "res://images/companions/%s.png"
const FONT := preload("res://fonts/Wideg.ttf")
const BACK := Color(0.03, 0.1, 0.05, 1)
const FIGURE := Color(0.1, 0.38, 0.17, 1)
const LETTER := Color(0.55, 1, 0.65, 1)

@export var variable_name := "companion_pick"

var _key := ""


func _ready() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	clip_contents = true
	MPF.game.connect("player_update", _on_player_update)
	show_companion(MPF.game.player.get(variable_name, ""))


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == variable_name:
		show_companion(value)


func show_companion(key: Variant) -> void:
	_key = str(key)
	var path := DIR % _key
	texture = load(path) if _key != "" and ResourceLoader.exists(path) else null
	queue_redraw()


func _draw() -> void:
	if texture != null or _key == "":
		return
	draw_rect(Rect2(Vector2.ZERO, size), BACK)
	var mid := size.x / 2
	draw_circle(Vector2(mid, size.y * 0.36), size.x * 0.2, FIGURE)
	draw_circle(Vector2(mid, size.y * 1.02), size.x * 0.4, FIGURE)
	var font_size := int(size.y * 0.3)
	var letter := _key.left(1).to_upper()
	var wide := FONT.get_string_size(letter, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	draw_string(FONT, Vector2(mid - wide / 2, size.y * 0.93), letter,
		HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, LETTER)
