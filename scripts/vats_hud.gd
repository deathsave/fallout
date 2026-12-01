extends Control
## VATS targeting HUD for display 1: a Pip-Boy green overlay with a frowning
## stick figure (armed with a banana), a box on each body part, and a map of the seven
## shots along the bottom. The current target's box and shot glow amber with
## its live hit chance and jump along as the target hops.
##
## It reads the target and chance from two hidden MPFVariable labels
## (TargetVar: vats_target_name, ChanceVar: the chance timer's ticks).

const TOP := 190.0          # leave the score, player and ball uncovered
const GREEN := Color(0.25, 1.0, 0.35)
const GREEN_DIM := Color(0.12, 0.55, 0.18)
const AMBER := Color(1.0, 0.67, 0.0)
const BG := Color(0.0, 0.06, 0.02, 0.9)

## body parts in crosshair order (cross1..cross7, left spinner..right spinner)
const PARTS := ["LEFT LEG", "LEFT ARM", "TORSO", "HEAD", "WEAPON", "RIGHT ARM", "RIGHT LEG"]
const SHOTS := ["L SPINNER", "L RAMP", "VAULT", "CTR RAMP", "SCOOP", "R RAMP", "R SPINNER"]
## the box round each part on the figure
const BOXES := [
	Rect2(880, 640, 80, 275),     # left leg
	Rect2(815, 440, 120, 215),    # left arm
	Rect2(910, 400, 100, 225),    # torso
	Rect2(888, 262, 144, 140),    # head
	Rect2(1112, 452, 266, 160),   # weapon (the banana)
	Rect2(1000, 435, 125, 130),   # right arm
	Rect2(960, 640, 80, 275),     # right leg
]
## where each part's tag sits (left-side tags are right-aligned to this x)
const TAGS := [
	Vector2(640, 800), Vector2(640, 560), Vector2(640, 440), Vector2(1290, 300),
	Vector2(1420, 560), Vector2(1290, 360), Vector2(1290, 800)]

@onready var _target_var: Label = $TargetVar
@onready var _chance_var: Label = $ChanceVar

var _font: Font = preload("res://fonts/ShareTechMono-Regular.ttf")
## a photo of a real banana (see images/CREDITS.txt), stem on the left
var _banana: Texture2D = preload("res://images/banana.png")
var _t: float = 0.0
var _target: int = -1
var _snap: float = 0.0      # time since the target last moved


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_target_var.visible = false
	_chance_var.visible = false


func _process(delta: float) -> void:
	_t += delta
	_snap += delta
	var i := PARTS.find(_target_var.text)
	if i != _target:
		_target = i
		_snap = 0.0
	queue_redraw()


func _draw() -> void:
	# panel
	draw_rect(Rect2(0, TOP, 1920, 1080 - TOP), BG)
	var y := TOP + 4.0
	while y < 1080.0:
		draw_line(Vector2(0, y), Vector2(1920, y), Color(GREEN, 0.04), 2.0)
		y += 6.0
	_brackets(Rect2(30, TOP + 10, 1860, 1080 - TOP - 30), 60.0, GREEN_DIM, 5.0)
	_text("V.A.T.S. TARGETING", Vector2(960, TOP + 50), 40, GREEN, HORIZONTAL_ALIGNMENT_CENTER)

	_draw_figure()
	for i in PARTS.size():
		_draw_part(i)
	_draw_shot_map()


## a frowning stick figure, armed with a banana
func _draw_figure() -> void:
	var line := Color(GREEN, 0.75)
	var w := 7.0
	# head and a frown
	var head := Vector2(960, 332)
	draw_circle(head, 56.0, Color(GREEN, 0.08))
	draw_arc(head, 56.0, 0, TAU, 48, line, w, true)
	for x in [938.0, 982.0]:
		draw_circle(Vector2(x, 318), 6.0, line)
	draw_arc(Vector2(960, 378), 24.0, PI + 0.55, TAU - 0.55, 16, line, 5.0, true)
	# spine, arms and legs
	_stick([Vector2(960, 388), Vector2(960, 630)], line, w)
	_stick([Vector2(960, 450), Vector2(890, 540), Vector2(840, 640)], line, w)
	_stick([Vector2(960, 450), Vector2(1060, 500), Vector2(1130, 560)], line, w)
	_stick([Vector2(960, 630), Vector2(925, 765), Vector2(905, 900)], line, w)
	_stick([Vector2(960, 630), Vector2(995, 765), Vector2(1015, 900)], line, w)
	_draw_banana()


## the weapon: a real banana, held by the stem in the right hand, arching
## over with both ends drooping
func _draw_banana() -> void:
	var w := 250.0
	var h := w * _banana.get_height() / _banana.get_width()
	# the stem sits at about 4% across, 70% down the image: put it in the hand
	var hand := Vector2(1130, 560)
	var pos := hand - Vector2(0.04 * w, 0.70 * h)
	draw_texture_rect(_banana, Rect2(pos, Vector2(w, h)), false)


func _stick(pts: Array, col: Color, w: float) -> void:
	var p := PackedVector2Array(pts)
	draw_polyline(p, Color(GREEN, 0.10), w + 22.0, true)
	draw_polyline(p, col, w, true)


func _draw_part(i: int) -> void:
	var box: Rect2 = BOXES[i]
	var tag: Vector2 = TAGS[i]
	var lit := i == _target
	var left := tag.x < 960.0
	var anchor := Vector2(box.position.x if left else box.end.x, box.get_center().y)
	var tag_end := tag + Vector2(12 if left else -12, -10)
	if lit:
		# snaps in from bigger when the target arrives, then pulses
		var grow := maxf(0.0, 1.0 - _snap / 0.25) * 40.0
		var pulse := 0.5 + 0.5 * sin(_t * 10.0)
		var r := box.grow(6.0 + grow)
		draw_rect(r, Color(AMBER, 0.12 + 0.10 * pulse))
		_brackets(r, 26.0, AMBER, 6.0)
		draw_line(anchor, tag_end, AMBER, 3.0)
		var chance := _chance_var.text
		_text(PARTS[i], tag + Vector2(0, -18), 46, AMBER, HORIZONTAL_ALIGNMENT_RIGHT if left else HORIZONTAL_ALIGNMENT_LEFT)
		_text(chance + "%", tag + Vector2(0, 52), 72, AMBER, HORIZONTAL_ALIGNMENT_RIGHT if left else HORIZONTAL_ALIGNMENT_LEFT)
	else:
		_brackets(box, 18.0, GREEN_DIM, 3.0)
		draw_line(anchor, tag_end, Color(GREEN_DIM, 0.6), 2.0)
		_text(PARTS[i], tag + Vector2(0, 0), 30, GREEN_DIM, HORIZONTAL_ALIGNMENT_RIGHT if left else HORIZONTAL_ALIGNMENT_LEFT)


## the seven shots in playfield order, the target's one lit amber
func _draw_shot_map() -> void:
	var y := 955.0
	var w := 230.0
	var x0 := 960.0 - w * 3.5
	for i in SHOTS.size():
		var r := Rect2(x0 + i * w + 8, y, w - 16, 70)
		var lit := i == _target
		if lit:
			draw_rect(r, Color(AMBER, 0.25 + 0.15 * sin(_t * 10.0)))
			draw_rect(r, AMBER, false, 4.0)
		else:
			draw_rect(r, Color(GREEN, 0.05))
			draw_rect(r, GREEN_DIM, false, 2.0)
		_text(SHOTS[i], r.get_center() + Vector2(0, 0), 28, AMBER if lit else GREEN_DIM, HORIZONTAL_ALIGNMENT_CENTER)


## text centred vertically on `at`; aligned left/right/centre to its x
func _text(s: String, at: Vector2, size: int, col: Color, align: int) -> void:
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	draw_string(_font, Vector2(x, at.y + size * 0.35), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


## corner brackets round a box
func _brackets(r: Rect2, len: float, col: Color, w: float) -> void:
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var d := [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]
	for k in 4:
		draw_line(c[k], c[k] + Vector2(d[k].x * len, 0), col, w)
		draw_line(c[k], c[k] + Vector2(0, d[k].y * len), col, w)


func _closed(p: PackedVector2Array) -> PackedVector2Array:
	var out := p.duplicate()
	out.append(p[0])
	return out
