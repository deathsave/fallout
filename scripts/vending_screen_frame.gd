extends Control
## Bezel for the vending store menu, styled after the screen on top of the
## vending machine: worn red painted housing, a darker raised lip round the
## opening, and dark glass with scanlines and a glare. Sits on top of the menu
## text; the glass effects are faint enough to read through.

const W := 1920.0
const H := 1080.0
## the screen opening
const OPENING := Rect2(180, 140, 1560, 800)
const RADIUS := 70

const RED := Color(0.70, 0.19, 0.13)
const RED_DARK := Color(0.45, 0.10, 0.07)
const RED_LIGHT := Color(0.86, 0.36, 0.26)
const RUST := Color(0.30, 0.17, 0.10)
const PRIMER := Color(0.45, 0.42, 0.38)

var _wear: Array = []       # [pos, radius, color]


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	# chipped paint and rust, in patches, only on the housing
	var made := 0
	while made < 55:
		var c := Vector2(rng.randf_range(0, W), rng.randf_range(0, H))
		if OPENING.grow(30).has_point(c):
			continue
		made += 1
		var col := RUST if rng.randf() < 0.7 else PRIMER
		for j in 14:
			var p := c + Vector2(rng.randfn(0, 1), rng.randfn(0, 1)) * 18.0
			if OPENING.grow(26).has_point(p):
				continue
			_wear.append([p, rng.randf_range(1.5, 6.5), Color(col, rng.randf_range(0.3, 0.75))])


func _draw() -> void:
	_draw_glass()
	# housing: a frame whose outer edge is off screen, so only the rounded
	# opening shows
	var pad := 400.0
	_frame(OPENING.grow(-0.0), pad, RED, RADIUS)
	# hood edge: a step in the housing a little way out from the opening
	_ring(OPENING.grow(70), 6, Color(RED_DARK, 0.7), RADIUS + 70)
	_ring(OPENING.grow(64), 3, Color(RED_LIGHT, 0.35), RADIUS + 64)
	for w in _wear:
		draw_circle(w[0], w[1], w[2])
	# raised lip round the opening, lit from above
	_ring(OPENING.grow(28), 28, RED_DARK, RADIUS + 28)
	_ring(OPENING.grow(28), 4, Color(RED_LIGHT, 0.8), RADIUS + 28)
	_ring(OPENING.grow(3), 6, Color(0.08, 0.03, 0.02), RADIUS + 3)


func _draw_glass() -> void:
	# scanlines
	var y := OPENING.position.y
	while y < OPENING.end.y:
		draw_line(Vector2(OPENING.position.x, y), Vector2(OPENING.end.x, y), Color(0, 0, 0, 0.18), 2.0)
		y += 5.0
	# inner shadow round the glass edge
	for i in 6:
		_ring(OPENING.grow(-i * 6.0), 6, Color(0, 0, 0, 0.32 - i * 0.05), maxi(4, RADIUS - i * 6))
	# a diagonal glare
	var o := OPENING.position
	draw_colored_polygon(PackedVector2Array([
		o + Vector2(140, 0), o + Vector2(330, 0), o + Vector2(0, 330), o + Vector2(0, 140),
	]), Color(1, 1, 1, 0.035))
	draw_colored_polygon(PackedVector2Array([
		o + Vector2(380, 0), o + Vector2(430, 0), o + Vector2(0, 430), o + Vector2(0, 380),
	]), Color(1, 1, 1, 0.03))


## a frame of the given width, its inner edge on `inner`
func _frame(inner: Rect2, width: float, col: Color, radius: int) -> void:
	_ring(inner.grow(width), int(width), col, radius + int(width))


## a rounded ring whose outer edge is `outer`
func _ring(outer: Rect2, width: int, col: Color, radius: int) -> void:
	var sb := StyleBoxFlat.new()
	sb.draw_center = false
	sb.bg_color = col
	sb.border_color = col
	sb.set_border_width_all(width)
	sb.set_corner_radius_all(radius)
	sb.corner_detail = 16
	sb.anti_aliasing = true
	draw_style_box(sb, outer)
