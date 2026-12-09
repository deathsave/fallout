extends Control
## BALL 1 / 2 / 3 LOCKED! for the vault lock, over display 1. Three vault
## lock ports in a row, in the vault door's gunmetal and worn yellow; the
## balls already in the vault sit in theirs. The new ball drops into its
## port, the locking bars slam shut across it, the port lights up in its
## lock light's colour (red, yellow, green) with a flash and a shake, and
## BALL n LOCKED! slams in. The third one says VAULT MULTIBALL!, and the
## vault door clip follows it.
##
## Which ball comes from the hidden Ball label (an event-arg MPFVariable
## fed by the widget_player's `ball` token), so it's read once that's set.
## The widget_player's expire takes it away.

@onready var _ball_var: Label = $BallVar

const W := 1920.0
const CY := 430.0               # ports' centre line
const PORT_X := [700.0, 960.0, 1220.0]
const PORT_R := 92.0
const BALL_R := 56.0

const GUNMETAL := Color(0.29, 0.32, 0.34)
const GUNMETAL_DARK := Color(0.15, 0.17, 0.18)
const STEEL := Color(0.62, 0.64, 0.64)
const STEEL_DARK := Color(0.30, 0.31, 0.31)
const YELLOW := Color(0.78, 0.64, 0.16)
const YELLOW_DARK := Color(0.42, 0.33, 0.08)
const STENCIL := Color(0.12, 0.13, 0.14)
# the vault lock inserts' colours (vlock1-3 in base.yaml)
const LOCK_COLORS := [Color(1, 0.1, 0.05), Color(1, 0.93, 0.1), Color(0.25, 1, 0.2)]

# timeline (seconds)
const T_DROP_END := 0.4         # the ball lands in its port
const T_BARS_END := 0.55        # the bars are shut
const T_TITLE := 0.5
const T_SUB := 0.8

var _ball := 0                  # 1-3, once known
var _t := 0.0
var _title_font: Font = preload("res://fonts/Wideg.ttf")
var _stencil_font: Font = preload("res://fonts/ShareTechMono-Regular.ttf")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	if _ball == 0:
		_ball = clampi(int(_ball_var.text), 0, 3) if _ball_var.text.is_valid_int() else 0
		if _ball == 0:
			return
	_t += delta
	queue_redraw()


func _draw() -> void:
	if _ball == 0:
		return
	var color: Color = LOCK_COLORS[_ball - 1]
	var shake := Vector2.ZERO
	if _t > T_DROP_END and _t < T_BARS_END + 0.25:
		var k := 1.0 - (_t - T_DROP_END) / (T_BARS_END + 0.25 - T_DROP_END)
		shake = Vector2(sin(_t * 90.0), cos(_t * 77.0)) * 9.0 * k
	draw_set_transform(shake)

	# dim the playfield picture behind, quickly
	draw_rect(Rect2(0, 0, W, 1080), Color(0, 0, 0, 0.72 * clampf(_t / 0.15, 0, 1)))
	# a steel plate behind the ports
	var plate := Rect2(PORT_X[0] - 160, CY - 140, PORT_X[2] - PORT_X[0] + 320, 280)
	draw_rect(plate, GUNMETAL_DARK)
	draw_rect(plate, STEEL_DARK, false, 6.0)
	for x in [plate.position.x + 26, plate.end.x - 26]:
		for y in [plate.position.y + 26, plate.end.y - 26]:
			_rivet(Vector2(x, y))
	# hazard stripes along the top and bottom edges
	_hazard(Rect2(plate.position.x, plate.position.y - 26, plate.size.x, 26))
	_hazard(Rect2(plate.position.x, plate.end.y, plate.size.x, 26))

	for i in 3:
		_port(i, color)

	# flash as the bars shut
	if _t > T_DROP_END and _t < T_DROP_END + 0.35:
		var a := 1.0 - (_t - T_DROP_END) / 0.35
		draw_rect(Rect2(0, 0, W, 1080), Color(color, 0.3 * a))

	draw_set_transform(Vector2.ZERO)
	_title(color)
	_subtitle(color)


## one lock port: empty, locked earlier, or the one locking now
func _port(i: int, color: Color) -> void:
	var c := Vector2(PORT_X[i], CY)
	var n := i + 1
	var lit := n < _ball or (n == _ball and _t >= T_DROP_END)
	var col: Color = LOCK_COLORS[i]
	# glow behind a lit port
	if lit:
		var pulse := 0.5 + 0.5 * sin(_t * 8.0) if n == _ball else 0.35
		for k in 4:
			draw_circle(c, PORT_R + 34 - k * 8, Color(col, 0.08 + 0.05 * k * pulse))
	# yellow collar, gunmetal ring, dark socket
	draw_circle(c, PORT_R + 14, YELLOW_DARK)
	draw_circle(c, PORT_R + 8, YELLOW)
	for k in 12:
		var ang := TAU * k / 12.0 + 0.13
		draw_line(c + Vector2.from_angle(ang) * (PORT_R + 1), c + Vector2.from_angle(ang) * (PORT_R + 13), YELLOW_DARK, 4.0)
	draw_circle(c, PORT_R, GUNMETAL)
	draw_circle(c, PORT_R - 14, STENCIL)
	draw_arc(c, PORT_R, 0, TAU, 64, col if lit else STEEL_DARK, 5.0, true)
	# an empty port shows its number, stencilled in the socket
	if n > _ball:
		var num := str(n)
		var sz := _stencil_font.get_string_size(num, HORIZONTAL_ALIGNMENT_LEFT, -1, 110)
		draw_string(_stencil_font, c + Vector2(-sz.x / 2.0, sz.y * 0.32), num, HORIZONTAL_ALIGNMENT_LEFT, -1, 110, Color(STEEL, 0.35))

	# the ball: already there, or dropping in now
	if n < _ball:
		_steel_ball(c)
		_bars(c, 1.0, col)
	elif n == _ball:
		var land := clampf(_t / T_DROP_END, 0, 1)
		var y := lerpf(-260.0, 0.0, _ease_out_bounce(land))
		_steel_ball(c + Vector2(0, y))
		var shut := clampf((_t - T_DROP_END) / (T_BARS_END - T_DROP_END), 0, 1)
		if shut > 0:
			_bars(c, 1.0 - pow(1.0 - shut, 3), col)


## a shiny steel pinball
func _steel_ball(c: Vector2) -> void:
	draw_circle(c + Vector2(6, 8), BALL_R, Color(0, 0, 0, 0.45))
	draw_circle(c, BALL_R, STEEL_DARK)
	draw_circle(c + Vector2(-5, -6), BALL_R - 8, STEEL)
	draw_circle(c + Vector2(-12, -14), BALL_R - 26, Color(0.82, 0.84, 0.84))
	draw_circle(c + Vector2(-20, -22), 11, Color(1, 1, 1, 0.95))


## the locking bars: two steel bars sliding in from the port's rim to cross
## it (amount 0 = open, 1 = shut), with a lock-colour stripe once shut
func _bars(c: Vector2, amount: float, col: Color) -> void:
	var reach := PORT_R - 6
	for dy in [-30.0, 30.0]:
		var len_ := reach * amount
		var left := Rect2(c.x - reach, c.y + dy - 11, len_, 22)
		var right := Rect2(c.x + reach - len_, c.y + dy - 11, len_, 22)
		for r in [left, right]:
			draw_rect(r, STEEL_DARK)
			draw_rect(Rect2(r.position + Vector2(0, 3), Vector2(r.size.x, 6)), STEEL)
		if amount >= 1.0:
			draw_rect(Rect2(c.x - 16, c.y + dy - 11, 32, 22), col)


func _rivet(p: Vector2) -> void:
	draw_circle(p, 9, STEEL_DARK)
	draw_circle(p + Vector2(-2, -2), 6, STEEL)


func _hazard(r: Rect2) -> void:
	draw_rect(r, YELLOW)
	var x := r.position.x - r.size.y
	while x < r.end.x:
		var pts := PackedVector2Array([
			Vector2(maxf(x, r.position.x), r.end.y),
			Vector2(minf(x + 26, r.end.x), r.end.y),
			Vector2(minf(x + 26 + r.size.y, r.end.x), r.position.y),
			Vector2(maxf(x + r.size.y, r.position.x), r.position.y)])
		draw_colored_polygon(pts, STENCIL)
		x += 56


## BALL n LOCKED!: slams in from huge, with a little overshoot
func _title(color: Color) -> void:
	if _t < T_TITLE:
		return
	var k := clampf((_t - T_TITLE) / 0.22, 0, 1)
	var zoom := lerpf(3.2, 1.0, _ease_out_back(k))
	var alpha := clampf(k * 2.0, 0, 1)
	var text := "BALL %d LOCKED!" % _ball
	var size := 112
	var sz := _title_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size)
	var center := Vector2(W / 2.0, 720.0)
	draw_set_transform(center, 0.0, Vector2(zoom, zoom))
	var pos := Vector2(-sz.x / 2.0, sz.y * 0.3)
	draw_string_outline(_title_font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 26, Color(0, 0, 0, alpha))
	var flash := int(_t * 10.0) % 2 == 0 and _t < T_TITLE + 0.8
	draw_string(_title_font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(Color.WHITE if flash else color, alpha))
	draw_set_transform(Vector2.ZERO)


## how many more to go, or VAULT MULTIBALL! on the third
func _subtitle(_color: Color) -> void:
	if _t < T_SUB:
		return
	var alpha := clampf((_t - T_SUB) / 0.2, 0, 1)
	var left := 3 - _ball
	var text := "VAULT MULTIBALL!" if left == 0 else \
		"LOCK %d MORE FOR VAULT MULTIBALL" % left
	var size := 64 if left == 0 else 44
	var col := Color.WHITE if left == 0 and int(_t * 8.0) % 2 == 0 else Color(1, 1, 0.85)
	var sz := _title_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size)
	var pos := Vector2(W / 2.0 - sz.x / 2.0, 850.0 + (1.0 - alpha) * 30.0)
	draw_string_outline(_title_font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 14, Color(0, 0, 0, alpha))
	draw_string(_title_font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(col, alpha))


func _ease_out_back(x: float) -> float:
	var c1 := 1.70158
	var c3 := c1 + 1.0
	return 1.0 + c3 * pow(x - 1.0, 3) + c1 * pow(x - 1.0, 2)


func _ease_out_bounce(x: float) -> float:
	var n1 := 7.5625
	var d1 := 2.75
	if x < 1.0 / d1:
		return n1 * x * x
	elif x < 2.0 / d1:
		x -= 1.5 / d1
		return n1 * x * x + 0.75
	elif x < 2.5 / d1:
		x -= 2.25 / d1
		return n1 * x * x + 0.9375
	x -= 2.625 / d1
	return n1 * x * x + 0.984375
