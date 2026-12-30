extends "res://scripts/attract_scene.gd"
## Attract: WASTELAND WEATHER (slides/attract_weather.tscn, 10 seconds). The
## five day forecast, a day at a time.

const DAYS := [  # day, picture, high, the forecast
	["MON", "storm", "118", "RADSTORMS"],
	["TUE", "storm", "121", "SAME BUT ANGRIER"],
	["WED", "cloud", "104", "LIGHT FALLOUT"],
	["THU", "sun", "9,000", "BRIEFLY SUNNY"],
	["FRI", "none", "--", "NO FRIDAY"],
]
const CRAWL := "BRING AN UMBRELLA...   BRING A LEAD UMBRELLA...   OR PRESS START AND GO OUTSIDE ANYWAY...   ALL BEACHES ARE CLOSED...   ALL BEACHES ARE NOW GLASS...   THE GLOW TONIGHT IS NOT THE MOON...   "
const FIRST := 1.0
const EACH := 1.25

var _presenter: Texture2D = preload("res://images/dwellers/dweller_11.png")


func _draw() -> void:
	for i in 27:
		draw_rect(Rect2(0, i * 40, W, 40), Color(0.05, 0.22, 0.27).lerp(Color(0.26, 0.42, 0.22), i / 27.0))
	draw_rect(Rect2(0, 40, W, 130), Color(0.05, 0.10, 0.16, 0.85))
	words("WASTELAND WEATHER", Vector2(W / 2, 105), 88, AMBER, WIDE, 1400)
	# the presenter, very pleased about all of it
	var talk := absf(sin(t * 7)) * 0.025
	picture(_presenter, Vector2(230, 945), 700, false, sin(t * 2.2) * 0.03, Vector2(1 - talk, 1 + talk))
	for i in DAYS.size():
		_day(i, t - FIRST - i * EACH)
	draw_rect(Rect2(0, 965, W, 115), Color(0.55, 0.08, 0.05))
	var wide := MONO.get_string_size(CRAWL, HORIZONTAL_ALIGNMENT_LEFT, -1, 60).x
	var x := W * 0.35 - t * 260
	for k in 3:
		draw_string(MONO, Vector2(x + k * wide, 1042), CRAWL, HORIZONTAL_ALIGNMENT_LEFT, -1, 60, CREAM)


func _day(i: int, s: float) -> void:
	if s < 0:
		return
	var drop := 1 - minf(s / 0.25, 1)
	var wide := 272.0
	var x := 450 + i * 288.0
	var y := 215 - drop * 80
	var mid := x + wide / 2
	var shake := Vector2.ZERO
	if DAYS[i][1] == "sun" and s < 0.9:
		shake = Vector2(randf_range(-9, 9), randf_range(-9, 9))
	draw_rect(Rect2(Vector2(x, y) + shake, Vector2(wide, 700)), Color(0.04, 0.09, 0.13, 0.92 * (1 - drop)))
	draw_rect(Rect2(Vector2(x, y) + shake, Vector2(wide, 92)), Color(0.15, 0.36, 0.40))
	words(DAYS[i][0], Vector2(mid, y + 46) + shake, 62, CREAM)
	var at := Vector2(mid, y + 235) + shake
	match DAYS[i][1]:
		"storm": _storm(at, s, i)
		"cloud": _mushroom(at, s)
		"sun": _sun(at, s)
		"none":   # a hole where Friday was
			for k in 5:
				draw_circle(at, 92 - k * 16, Color(0.10, 0.14, 0.17).lerp(Color.BLACK, k / 4.0))
			words("?", at, 110, Color(0.5, 0.6, 0.6, 0.5 + 0.5 * sin(s * 5)))
	var high: String = DAYS[i][2]
	var size := 92 if high.length() < 4 else 74
	words(high, Vector2(mid - 8, y + 420) + shake, size, AMBER if DAYS[i][1] != "sun" else Color(1, 0.3, 0.1), WIDE, 225)
	if high != "--":
		var half := minf(WIDE.get_string_size(high, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x, 225) / 2
		draw_arc(Vector2(mid + half + 6, y + 385) + shake, 9, 0, TAU, 20, AMBER, 5, true)
	# the forecast, a word a line
	var text: PackedStringArray = DAYS[i][3].split(" ")
	for k in text.size():
		words(text[k], Vector2(mid, y + 570 + (k - (text.size() - 1) / 2.0) * 58) + shake, 56, CREAM, MONO, 255)
	if s < 0.18 and DAYS[i][1] == "sun":
		draw_rect(Rect2(0, 0, W, H), Color(1, 1, 0.9, 1 - s / 0.18))


func _puff(at: Vector2, size: float, color: Color) -> void:
	for p in [Vector2(-52, 8), Vector2(52, 8), Vector2(-20, -24), Vector2(26, -20), Vector2(0, 12)]:
		draw_circle(at + p * size, 42 * size, color)


func _storm(at: Vector2, s: float, i: int) -> void:
	for k in 9:
		var fall := fmod(s * 1.9 + k * 0.37, 1.0)
		var x := at.x - 80 + k * 20
		draw_line(Vector2(x, at.y + 40 + fall * 80), Vector2(x - 7, at.y + 62 + fall * 80), Color(GREEN, 1 - fall), 6, true)
	_puff(at, 1.0, Color(0.32, 0.42, 0.35))
	_puff(at + Vector2(0, -8), 0.8, Color(0.46, 0.58, 0.46))
	if i == 1:   # angrier
		for side in [-1, 1]:
			draw_line(at + Vector2(side * 48, -32), at + Vector2(side * 14, -14), Color.BLACK, 10, true)
			draw_circle(at + Vector2(side * 28, 0), 9, Color.BLACK)
		draw_arc(at + Vector2(0, 38), 20, PI * 1.15, PI * 1.85, 16, Color.BLACK, 8, true)
	if fmod(s + i * 0.4, 1.3) < 0.16:
		draw_polyline(PackedVector2Array([at + Vector2(8, 34), at + Vector2(-16, 78), at + Vector2(10, 78), at + Vector2(-14, 130)]), Color(1, 1, 0.5), 11, true)


func _mushroom(at: Vector2, s: float) -> void:
	var up := 1 - pow(1 - minf(s / 1.2, 1), 2)
	draw_rect(Rect2(at.x - 17, at.y - 20 + 90 * (1 - up), 34, 110 * up + 6), Color(0.85, 0.35, 0.10))
	oval(at + Vector2(0, 96), Vector2(70, 16), Color(0.85, 0.35, 0.10))
	var top := at + Vector2(0, 70 - 100 * up)
	_puff(top, 0.4 + 0.6 * up, Color(0.80, 0.27, 0.08))
	_puff(top + Vector2(0, -10), 0.28 + 0.45 * up, Color(1, 0.66, 0.2))


func _sun(at: Vector2, s: float) -> void:
	for k in 12:
		var a := s * 0.8 + k * TAU / 12
		draw_line(at + Vector2.from_angle(a) * 70, at + Vector2.from_angle(a) * (96 + 8 * sin(s * 9 + k)), Color(1, 0.6, 0.1), 13, true)
	draw_circle(at, 62, Color(1, 0.82, 0.15))
	# sunglasses
	draw_rect(Rect2(at.x - 56, at.y - 22, 112, 9), Color.BLACK)
	for side in [-1, 1]:
		draw_circle(at + Vector2(side * 27, -8), 20, Color.BLACK)
		draw_line(at + Vector2(side * 27 - 8, -4), at + Vector2(side * 27 + 2, -16), Color(1, 1, 1, 0.8), 4, true)
	draw_arc(at + Vector2(0, 12), 28, PI * 0.15, PI * 0.85, 20, Color(0.45, 0.2, 0), 7, true)
