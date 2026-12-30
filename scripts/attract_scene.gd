extends Control
## What the attract scenes drawn in code share (attract_derby.gd,
## attract_weather.gd, attract_dance.gd, attract_peek.gd): a clock from when
## the slide came up, and drawing helpers. A scene is a full-screen child of
## its slide, which GMC makes anew each time it's played, so each showing
## starts from 0 and picks its own random parts in _ready().

const W := 1920.0
const H := 1080.0
const WIDE: FontFile = preload("res://fonts/Wideg.ttf")
const MONO: FontFile = preload("res://fonts/ShareTechMono-Regular.ttf")
const GREEN := Color(0.2, 1, 0.3)
const AMBER := Color(1, 0.72, 0.1)
const CREAM := Color(1, 0.96, 0.8)

var t := 0.0


func _process(delta: float) -> void:
	t += delta
	queue_redraw()


## 0 before `from`, 1 after `from + length`, eased between.
func rise(from: float, length: float) -> float:
	return smoothstep(0.0, 1.0, clampf((t - from) / length, 0, 1))


## Text centred on `at`, outlined, shrunk if it's wider than `fit`.
func words(text: String, at: Vector2, size: int, color: Color, font: Font = WIDE,
		fit := 1800.0, scale_by := 1.0, turn := 0.0) -> void:
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	if wide > fit:
		size = int(size * fit / wide)
		wide = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	draw_set_transform(at, turn, Vector2.ONE * scale_by)
	var base := Vector2(-wide / 2, (font.get_ascent(size) - font.get_descent(size)) / 2)
	draw_string_outline(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size,
			maxi(6, size / 7), Color(0, 0, 0, color.a))
	draw_string(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)
	draw_set_transform(Vector2.ZERO)


## A picture `tall` high standing on `feet`; stretch squashes it from there.
func picture(tex: Texture2D, feet: Vector2, tall: float, flip := false, turn := 0.0,
		stretch := Vector2.ONE, tint := Color.WHITE) -> void:
	var size := tex.get_size() * tall / tex.get_height()
	draw_set_transform(feet, turn, Vector2(-stretch.x if flip else stretch.x, stretch.y))
	draw_texture_rect(tex, Rect2(-size.x / 2, -size.y, size.x, size.y), false, tint)
	draw_set_transform(Vector2.ZERO)


func oval(at: Vector2, size: Vector2, color: Color) -> void:
	draw_set_transform(at, 0, Vector2(1, size.y / size.x))
	draw_circle(Vector2.ZERO, size.x, color)
	draw_set_transform(Vector2.ZERO)


func press_start(y := 1030.0) -> void:
	draw_rect(Rect2(W / 2 - 360, y - 42, 720, 84), Color(0, 0, 0, 0.6))
	if fmod(t, 1.0) < 0.65:
		words("PRESS START", Vector2(W / 2, y), 54, AMBER)
