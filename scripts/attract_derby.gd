extends "res://scripts/attract_scene.gd"
## Attract: THE WASTELAND DERBY (slides/attract_derby.tscn, 12 seconds). The
## hunted creatures race. A different one wins each time, and a different one
## finds the banana (images/banana.png, V.A.T.S.'s weapon) while in the lead.

const RUNNERS := [  # picture, name, odds to 1, whether it's drawn facing left
	["bloatfly", "BLOATFLY", 7, true], ["radroach", "RADROACH", 200, false],
	["mole_rat", "MOLE RAT", 12, true], ["mirelurk", "MIRELURK", 5, false],
	["radscorpion", "RADSCORPION", 3, true], ["deathclaw", "DEATHCLAW", 1, true],
]
const GO := 2.4          # they're off
const SLIP := 2.3        # seconds into the race the leader meets the banana
const DOWN := 1.1        # and stays down
const WON := 5.2         # seconds into the race the winner is home
const START_X := 330.0
const FINISH_X := 1660.0
const TOP := 215.0
const LANE := 122.0

var winner := 0
var victim := 0
var _homes: Array[float] = []     # each one's finishing time
var _phase: Array[float] = []
var _pictures: Array[Texture2D] = []
var _banana: Texture2D = preload("res://images/banana.png")


func _ready() -> void:
	winner = randi() % RUNNERS.size()
	victim = (winner + 1 + randi() % (RUNNERS.size() - 1)) % RUNNERS.size()
	for i in RUNNERS.size():
		_homes.append(WON if i == winner else WON + randf_range(0.35, 1.2))
		_phase.append(randf() * TAU)
		_pictures.append(load("res://images/creatures/%s.png" % RUNNERS[i][0]))


## How far runner i is: 0 at the start, 1 at the finish.
func along(i: int, race: float) -> float:
	if race <= 0:
		return 0
	if i == victim:
		if race < SLIP:
			return 0.58 * race / SLIP
		return 0.58 + 0.06 * clampf((race - SLIP) / 0.4, 0, 1) \
				+ maxf(0, race - SLIP - DOWN) * 0.10
	var s := race / _homes[i]
	if s >= 1:
		return minf(1 + (s - 1) * 0.9, 1.35)
	# they trade places on the way, and the winner comes from behind
	var late := 0.10 if i == winner else 0.0
	return s - (late + 0.035 * sin(race * 2.1 + _phase[i])) * sin(s * PI)


func _draw() -> void:
	var race := t - GO
	draw_rect(Rect2(0, 0, W, H), Color(0.30, 0.17, 0.10))
	draw_rect(Rect2(0, 0, W, TOP - 25), Color(0.16, 0.08, 0.07))
	for i in 40:   # the crowd: heads, and it goes wild at the end
		var jump := absf(sin(t * (9.0 if race > 3.5 else 3.0) + i * 1.7)) * (18 if race > 3.5 else 5)
		draw_circle(Vector2(24 + i * 48, 178 - jump), 21,
				Color.from_hsv(0.06 + 0.02 * (i % 4), 0.45, 0.28 + 0.05 * (i % 3)))
	words("THE WASTELAND DERBY", Vector2(W / 2, 80), 92, AMBER, WIDE, 1500)
	for i in RUNNERS.size():
		var y := TOP + i * LANE
		draw_rect(Rect2(0, y, W, LANE - 5), Color(0.80, 0.66, 0.42) if i % 2 else Color(0.73, 0.59, 0.36))
		for k in 5:   # stones, so there's something to run past
			draw_circle(Vector2(fmod(k * 397 + i * 211, W), y + 22 + (k * 37 + i * 19) % 78), 5, Color(0.55, 0.43, 0.26))
	for row in 24:   # the finishing line
		for column in 2:
			var ink := Color.WHITE if (row + column) % 2 else Color.BLACK
			draw_rect(Rect2(FINISH_X + column * 30, TOP + row * LANE / 4, 30, LANE / 4), ink)
	for i in RUNNERS.size():
		_runner(i, race)
	_call(race)
	if race > WON + 0.25:
		_podium(race - WON - 0.25)


func _runner(i: int, race: float) -> void:
	var ground := TOP + (i + 1) * LANE - 18
	var x := lerpf(START_X, FINISH_X, along(i, race))
	var down := i == victim and race > SLIP and race < SLIP + DOWN
	var running := race > 0 and not down
	var step := race * 15 + _phase[i]
	var hop := absf(sin(step)) * 16 if running else 0.0
	var turn := sin(step) * 0.07 if running else 0.0
	if i == victim and race > 0:
		if race < SLIP:
			_peel(Vector2(lerpf(START_X, FINISH_X, 0.58) + 40, ground + 4), 0)
		else:   # off it goes
			var s := race - SLIP
			_peel(Vector2(lerpf(START_X, FINISH_X, 0.58) + 40 + 420 * s, ground - 900 * s + 900 * s * s), s * 14)
	if down:   # a full turn in the air, then flat on its back
		var s := (race - SLIP) / DOWN
		turn = -TAU * minf(s * 2.2, 1) * 1.5
		hop = 70 * sin(minf(s * 2.2, 1) * PI)
		if s > 0.45:
			for k in 3:
				var a := t * 6 + k * TAU / 3
				words("*", Vector2(x + 58 * cos(a), ground - 120 + 14 * sin(a)), 60, AMBER, MONO)
	if running:   # dust
		for k in 4:
			var age := fmod(race * 2.2 + k * 0.25, 1.0)
			draw_circle(Vector2(x - 62 - age * 95, ground - 6 - age * 22), 6 + age * 15,
					Color(0.93, 0.83, 0.62, 0.55 * (1 - age)))
	oval(Vector2(x, ground), Vector2(62, 11), Color(0, 0, 0, 0.35))
	# turned about its middle, not its feet
	var tex := _pictures[i]
	var tall := 112.0 if i != 5 else 124.0
	var middle := Vector2(x, ground - tall / 2 - hop)
	picture(tex, middle + Vector2(0, tall / 2).rotated(turn), tall, RUNNERS[i][3], turn, Vector2.ONE, Color(1.45, 1.45, 1.45))
	if race < 0.6:   # who's who, until they're off
		var fade := 1 - clampf(race / 0.6, 0, 1)
		words("%d  %s" % [i + 1, RUNNERS[i][1]], Vector2(820, ground - 42), 50, Color(CREAM, fade))
		words("%d TO 1" % RUNNERS[i][2], Vector2(1420, ground - 42), 50, Color(AMBER, fade))


func _peel(at: Vector2, turn: float) -> void:
	picture(_banana, at, 42, false, turn)


## The commentary, along the bottom.
func _call(race: float) -> void:
	var line := "AND THEY'RE OFF!"
	if race < 0:
		line = "PLACE YOUR CAPS PLEASE"
	elif race > WON:
		line = "%s WINS IT!" % RUNNERS[winner][1]
	elif race > SLIP + 1.5:
		line = "HERE COMES %s!" % RUNNERS[winner][1]
	elif race > SLIP:
		line = "OH NO! A BANANA!"
	elif race > 1.1:
		line = "%s LEADS THE WAY" % RUNNERS[victim][1]
	words(line, Vector2(W / 2, 1012), 64, CREAM)


func _podium(s: float) -> void:
	var grow := minf(s / 0.35, 1)
	grow = 1 + 0.25 * sin(grow * PI) - (1 - grow)   # overshoots, then settles
	var card := Vector2(1080, 640)
	draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, 0.55 * minf(s / 0.3, 1)))
	draw_set_transform(Vector2(W / 2, 520), 0, Vector2.ONE * grow)
	draw_rect(Rect2(-card / 2 - Vector2(12, 12), card + Vector2(24, 24)), AMBER)
	draw_rect(Rect2(-card / 2, card), Color(0.09, 0.20, 0.13))
	for k in 16:   # rays
		var a := s * 0.4 + k * TAU / 16
		draw_colored_polygon(PackedVector2Array([Vector2(0, -20), Vector2(0, -20) + Vector2.from_angle(a) * 290,
				Vector2(0, -20) + Vector2.from_angle(a + 0.2) * 290]), Color(1, 0.8, 0.2, 0.22))
	draw_set_transform(Vector2.ZERO)
	if grow < 0.9:
		return
	picture(_pictures[winner], Vector2(W / 2, 640 - absf(sin(s * 6)) * 22), 290, RUNNERS[winner][3],
			sin(s * 6) * 0.06, Vector2.ONE, Color(1.6, 1.6, 1.6))
	words("WINNER!", Vector2(W / 2, 275), 100, AMBER)
	words(RUNNERS[winner][1], Vector2(W / 2, 700), 76, CREAM, WIDE, 980)
	words("PAYS %d TO 1. EVENTUALLY." % RUNNERS[winner][2], Vector2(W / 2, 785), 44, GREEN, WIDE, 980)
	if s > 0.8:
		press_start(925)
