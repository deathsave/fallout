extends "res://scripts/attract_scene.gd"
## Attract: VAULT DANCE NIGHT (slides/attract_dance.tscn, 9 seconds). The
## bobbleheads dance, a different line-up each time, round the one who can
## breakdance. Then somebody who wasn't invited turns up, and it's fine.

const BEAT := 0.5                 # 120 a minute
const CRASH := 4.0                # when the deathclaw comes in
const LIGHTS := [Color(1, 0.2, 0.5), Color(0.2, 0.9, 1), Color(1, 0.8, 0.1), Color(0.4, 1, 0.3), Color(0.7, 0.35, 1)]

var _dancers: Array[Texture2D] = []
var _star: Texture2D = preload("res://images/dwellers/dweller_14.png")
var _guest: Texture2D = preload("res://images/creatures/deathclaw.png")


func _ready() -> void:
	# 9 crouches on its own time and 11 has brought a podium
	var pool := [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 13]
	pool.shuffle()
	for n in 6:
		_dancers.append(load("res://images/dwellers/dweller_%02d.png" % pool[n]))


func _draw() -> void:
	var beat := t / BEAT
	var thump := pow(1 - fmod(beat, 1.0), 2)
	draw_rect(Rect2(0, 0, W, H), Color(0.07, 0.05, 0.13))
	for i in 5:   # spotlights from the ceiling
		var from := Vector2(200 + i * 380, -40)
		var to := Vector2(960 + 850 * sin(t * 0.9 + i * 1.3), 950)
		var ink: Color = LIGHTS[(i + int(beat / 2)) % LIGHTS.size()]
		draw_colored_polygon(PackedVector2Array([from, to + Vector2(-170, 0), to + Vector2(170, 0)]), Color(ink, 0.16))
	_floor(int(beat))
	_ball(beat)
	words("VAULT DANCE NIGHT", Vector2(W / 2, 275), 96, LIGHTS[int(beat) % LIGHTS.size()], WIDE, 1500, 1 + 0.04 * thump)
	var guest := rise(CRASH, 0.9)
	if guest > 0:
		var x := lerpf(2250, 1610, guest)
		var bop := absf(sin(beat * PI)) * 24
		picture(_guest, Vector2(x, 930 - bop), 560, false, 0.07 * sin(beat * PI), Vector2.ONE, Color(1.6, 1.6, 1.6))
		if t > CRASH + 1.2:   # hat; it's a party
			var hat := Vector2(x - 112, 462 - bop)
			draw_colored_polygon(PackedVector2Array([hat + Vector2(-44, 0), hat + Vector2(44, -12), hat + Vector2(-22, -120)]), LIGHTS[0])
			draw_circle(hat + Vector2(-22, -122), 15, LIGHTS[2])
	for i in _dancers.size():
		_dancer(i, beat, guest)
	# the one in the middle turns on the spot
	var spin := sin(beat * PI / 2)
	picture(_star, Vector2(W / 2 - guest * 170, 985), 520, spin < 0, 0.10 * sin(beat * PI), Vector2(maxf(absf(spin), 0.12), 1))
	var line := "ATTENDANCE IS MANDATORY"
	if t > CRASH + 2.0:
		line = "HE'S WITH US"
	elif t > CRASH:
		line = "UM. WHO INVITED HIM?"
	words(line, Vector2(W / 2, 372), 50, CREAM)
	press_start()


func _dancer(i: int, beat: float, guest: float) -> void:
	var x: float = [150, 430, 690, 1230, 1490, 1760][i]
	if i > 2:   # room for one more
		x -= guest * [150, 330, 520][i - 3]
	else:
		x -= guest * [40, 90, 130][i]
	var bounce := absf(sin((beat + (i % 2) * 0.5) * PI))
	var scared := t > CRASH and t < CRASH + 1.6
	var lean := 0.13 * sin((beat + i % 2) * PI)
	if scared:   # everyone stops and stares, trembling
		bounce = 0
		lean = 0.02 * sin(t * 70 + i)
	var squash := 0.07 * (1 - bounce)
	var feet := Vector2(x, 890 + (i % 2) * 45 - bounce * 42)
	oval(Vector2(x, 895 + (i % 2) * 45), Vector2(85, 16), Color(0, 0, 0, 0.45))
	picture(_dancers[i], feet, 400 + (i % 2) * 40, false, lean, Vector2(1 + squash, 1 - squash))


func _floor(beat: int) -> void:
	const ROWS := 5
	for row in ROWS:
		var y0 := 740 + 340 * pow(row / float(ROWS), 1.4)
		var y1 := 740 + 340 * pow((row + 1) / float(ROWS), 1.4)
		var s0 := 150 + 170 * pow(row / float(ROWS), 1.4)
		var s1 := 150 + 170 * pow((row + 1) / float(ROWS), 1.4)
		for column in range(-7, 7):
			var ink: Color = LIGHTS[posmod(column * 2 + row * 3 + beat, LIGHTS.size())]
			var lit := 0.75 if (column + row + beat) % 2 else 0.28
			draw_colored_polygon(PackedVector2Array([Vector2(960 + column * s0 + 3, y0 + 3), Vector2(960 + (column + 1) * s0 - 3, y0 + 3),
					Vector2(960 + (column + 1) * s1 - 3, y1 - 3), Vector2(960 + column * s1 + 3, y1 - 3)]), ink * Color(lit, lit, lit))


func _ball(beat: float) -> void:
	var at := Vector2(W / 2, 105)
	draw_line(Vector2(W / 2, 0), at, Color(0.5, 0.5, 0.6), 6)
	draw_circle(at, 88, Color(0.32, 0.34, 0.45))
	for row in range(-3, 4):
		var y := row * 24.0
		var half := sqrt(86.0 * 86.0 - y * y)
		for k in 10:   # tiles go round with it
			var a := fmod(k / 10.0 + t * 0.12, 1.0) * PI
			var x := -cos(a) * half
			var wide := sin(a) * half * 0.27
			var glint := 0.45 + 0.55 * absf(sin(k * 2.3 + row * 1.7 + beat * 1.5))
			draw_rect(Rect2(at.x + x - wide / 2, at.y + y - 10, wide, 20), Color(glint, glint, minf(1, glint + 0.15)))
	for k in 26:   # and throws spots round the room
		var a := t * 0.35 + k * 2.4
		var r := 260 + (k * 97) % 800
		oval(at + Vector2(cos(a) * r, 120 + absf(sin(a)) * r * 0.55), Vector2(13, 9), Color(1, 1, 1, 0.20))
