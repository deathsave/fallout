extends "res://scripts/attract_scene.gd"
## Attract: on PLEASE STAND BY (slides/attract_slide1.tscn, 5 seconds) one of
## the creatures sneaks into the shot, notices it's on, and leaves.

const WHO := [  # picture, whether it's drawn facing left
	["deathclaw", true], ["mirelurk", false], ["mole_rat", true], ["bloatfly", true], ["radscorpion", true],
]

var _picture: Texture2D
var _faces_left := true
var _from_left := true


func _ready() -> void:
	var who: Array = WHO.pick_random()
	_picture = load("res://images/creatures/%s.png" % who[0])
	_faces_left = who[1]
	_from_left = randf() < 0.5


func _draw() -> void:
	if t < 1.2:
		return
	# creeps in, stops, sees you (up it jumps), and goes back faster
	var tall := 640.0
	var half := _picture.get_width() * tall / _picture.get_height() / 2
	var here := 0.62 * rise(1.2, 1.1) + 0.38 * rise(2.5, 0.4) - 1.0 * rise(3.7, 0.35)
	var x := -half + here * half * 1.55
	var seen := t > 3.05 and t < 3.75
	var jump := 60 * sin(clampf((t - 3.05) / 0.25, 0, 1) * PI)
	var creep := 0.05 * sin(t * 9) if not seen else 0.0
	if not _from_left:
		x = W - x
	# it faces the middle on the way in
	picture(_picture, Vector2(x, 1075 - jump), tall, _faces_left == _from_left, creep, Vector2.ONE, Color(1.35, 1.35, 1.35))
	if seen:
		words("!", Vector2(x + (150 if _from_left else -150), 400 - jump), 220, Color(1, 0.15, 0.1), WIDE, 900, 1 + 0.1 * sin(t * 40))
