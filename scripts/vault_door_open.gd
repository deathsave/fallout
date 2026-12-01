extends Control
## Vault door opening, for Vault Multiball, styled after the Vault 111 door:
## rusted gunmetal cog, steel straps out from a worn yellow hub with the
## vault number stencilled on it, yellow pipework, rusty clamp blocks, embers.
## Amber beacons strobe, the door shudders, pops out of its frame, then rolls
## aside like a gear to show the lit doorway, and VAULT MULTIBALL slams in.
## All drawn in code and driven by one clock; the widget_player's expire
## takes it away again.

## stencilled on the hub
@export var door_text: String = "111"
## shown in the doorway once it's open (skipped if the file isn't there)
@export_file("*.png", "*.webp", "*.jpg") var doorway_image: String = "res://images/vault_boy_thumbs_up.png"
## the circle in the doorway image (centre and radius, in the image's own
## pixels); it's lined up with the bright disc in the open doorway
@export var doorway_image_circle_center: Vector2 = Vector2(305, 262)
@export var doorway_image_circle_radius: float = 209.0

@onready var _title: Label = $Title

const W := 1920.0
const H := 1080.0
const CENTER := Vector2(W / 2.0, H / 2.0 - 20.0)
const R := 400.0            # door body radius
const TEETH := 10
const TOOTH := 55.0         # tooth height
const HUB := 150.0
const ROLL_DIST := 1000.0

const GUNMETAL := Color(0.29, 0.32, 0.34)
const GUNMETAL_DARK := Color(0.17, 0.19, 0.20)
const RECESS := Color(0.21, 0.23, 0.25)
const STRAP := Color(0.50, 0.52, 0.52)
const STRAP_DARK := Color(0.30, 0.31, 0.31)
const STEEL_LIGHT := Color(0.66, 0.67, 0.66)
const YELLOW := Color(0.78, 0.64, 0.16)
const YELLOW_DARK := Color(0.42, 0.33, 0.08)
const RUST := Color(0.45, 0.25, 0.11)
const STENCIL := Color(0.12, 0.13, 0.14)
const AMBER := Color(1.0, 0.55, 0.1)
const EMBER := Color(1.0, 0.6, 0.2)

# timeline (seconds)
const T_SHUDDER := 0.3
const T_POP := 1.2
const T_ROLL := 1.7
const T_ROLL_END := 3.2
const T_TITLE := 2.5
const T_GUEST := 2.6        # doorway image pops in

var _t: float = 0.0
var _title_font: Font
var _stencil_font: Font = preload("res://fonts/ShareTechMono-Regular.ttf")
var _title_home: Vector2
var _guest: Texture2D
var _vignette: GradientTexture2D
var _shade: GradientTexture2D

# precomputed, so the grime doesn't crawl from frame to frame
var _body_rust: Array = []      # [pos, radius, color] in door space
var _strap_rust: Array = []
var _hub_rust: Array = []
var _block_rust: Array = []     # screen space
var _embers: Array = []         # [x, y0, speed, phase, size]


func _ready() -> void:
	_title_font = _title.get_theme_font("font")
	_title_home = _title.position
	_title.pivot_offset = _title.size / 2.0
	_title.modulate.a = 0.0

	if doorway_image != "" and ResourceLoader.exists(doorway_image):
		_guest = load(doorway_image)

	var rng := RandomNumberGenerator.new()
	rng.seed = 111
	_body_rust = _grime(rng, 60, 14, 60.0, R + TOOTH * 0.6, 26.0)
	_strap_rust = _grime(rng, 45, 10, HUB + 10.0, R - 10.0, 16.0)
	_hub_rust = _grime(rng, 22, 14, HUB * 0.45, HUB - 4.0, 18.0)
	for i in 30:
		var left := rng.randf() < 0.5
		var c := Vector2(rng.randf_range(0, 320), rng.randf_range(0, 290))
		if not left:
			c.x = W - c.x
		for j in 16:
			var p := c + Vector2(rng.randfn(0, 1), rng.randfn(0, 1)) * 24.0
			_block_rust.append([p, rng.randf_range(2, 8), Color(RUST.darkened(0.2), rng.randf_range(0.3, 0.75))])
	for i in 70:
		# embers mostly drift up out of the lower corners
		var x := rng.randf_range(0, 380) if rng.randf() < 0.5 else rng.randf_range(W - 380, W)
		_embers.append([x, rng.randf_range(0, H), rng.randf_range(25, 80),
			rng.randf_range(0, TAU), rng.randf_range(1.5, 3.5)])

	var g := Gradient.new()
	g.set_color(0, Color(0, 0, 0, 0))
	g.set_color(1, Color(0, 0, 0, 0.85))
	g.add_point(0.55, Color(0, 0, 0, 0))
	_vignette = GradientTexture2D.new()
	_vignette.gradient = g
	_vignette.fill = GradientTexture2D.FILL_RADIAL
	_vignette.fill_from = Vector2(0.5, 0.5)
	_vignette.fill_to = Vector2(1.0, 1.0)
	_vignette.width = 256
	_vignette.height = 256
	# lit from above: darker toward the floor
	var g2 := Gradient.new()
	g2.set_color(0, Color(0, 0, 0, 0))
	g2.set_color(1, Color(0, 0, 0, 0.6))
	g2.add_point(0.35, Color(0, 0, 0, 0))
	_shade = GradientTexture2D.new()
	_shade.gradient = g2
	_shade.fill_from = Vector2(0.5, 0.0)
	_shade.fill_to = Vector2(0.5, 1.0)
	_shade.width = 4
	_shade.height = 256


## patches of rust: clusters of small specks scattered over a ring of the door
func _grime(rng: RandomNumberGenerator, clusters: int, specks: int,
		r0: float, r1: float, spread: float) -> Array:
	var out := []
	for i in clusters:
		var c := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf_range(r0 * r0, r1 * r1))
		var col := RUST if rng.randf() < 0.85 else Color(0.36, 0.30, 0.24)
		for j in specks:
			var p := c + Vector2(rng.randfn(0, 1), rng.randfn(0, 1)) * spread
			if p.length() > r1:
				continue
			out.append([p, rng.randf_range(1.5, 6.0), Color(col, rng.randf_range(0.25, 0.6))])
	return out


func _process(delta: float) -> void:
	_t += delta
	_update_title()
	queue_redraw()


func _update_title() -> void:
	if _t < T_TITLE:
		return
	var k := clampf((_t - T_TITLE) / 0.3, 0.0, 1.0)
	_title.modulate.a = k
	var s := lerpf(3.5, 1.0, _ease_out_back(k))
	if _t > T_TITLE + 0.6:
		s = 1.0 + 0.04 * sin((_t - T_TITLE) * 8.0)
	_title.scale = Vector2(s, s)
	var shake := maxf(0.0, 1.0 - (_t - T_TITLE) * 1.5) * 14.0
	_title.position = _title_home + Vector2(randf_range(-shake, shake), randf_range(-shake, shake))
	_title.add_theme_color_override("font_color", YELLOW.lightened(0.15) if int(_t * 8.0) % 2 == 0 else Color.WHITE)


func _draw() -> void:
	draw_rect(Rect2(0, 0, W, H), Color(0.035, 0.035, 0.04, 0.96))
	var open := _smooth(clampf((_t - T_ROLL) / (T_ROLL_END - T_ROLL), 0.0, 1.0))
	_draw_doorway(open)
	_draw_guest()
	_draw_clamp_blocks()
	_draw_door()
	draw_texture_rect(_shade, Rect2(0, 0, W, H), false)
	_draw_railings()
	_draw_embers()
	draw_texture_rect(_vignette, Rect2(0, 0, W, H), false)
	_draw_beacons()


# --- surroundings -------------------------------------------------------------

func _hole() -> float:
	return R + TOOTH + 12.0


func _draw_doorway(open: float) -> void:
	var hole := _hole()
	# heavy steel frame set into the rock, with bolts
	draw_circle(CENTER, hole + 60.0, GUNMETAL_DARK.darkened(0.3))
	draw_arc(CENTER, hole + 60.0, 0, TAU, 128, GUNMETAL_DARK, 6.0, true)
	draw_arc(CENTER, hole + 30.0, 0, TAU, 128, Color(0.1, 0.1, 0.11), 34.0, true)
	for i in 24:
		var p := CENTER + Vector2.from_angle(TAU * i / 24) * (hole + 44.0)
		draw_circle(p, 7.0, GUNMETAL_DARK)
		draw_circle(p + Vector2(-1.5, -1.5), 3.5, STRAP)
	# the hole, lit from inside once the door moves
	draw_circle(CENTER, hole, Color(0.02, 0.02, 0.02))
	if open > 0.0:
		var glow := Color(1.0, 0.86, 0.55, open)
		draw_circle(CENTER, hole, glow.darkened(0.6))
		draw_circle(CENTER, hole * 0.8, glow.darkened(0.3))
		draw_circle(CENTER, hole * 0.5, glow)
		var rays := 14
		for i in rays:
			var a := TAU * i / rays + _t * 0.2
			draw_colored_polygon(PackedVector2Array([
				CENTER,
				CENTER + Vector2.from_angle(a - 0.05) * 1500.0,
				CENTER + Vector2.from_angle(a + 0.05) * 1500.0,
			]), Color(1.0, 0.9, 0.6, 0.09 * open))


## pops up in the lit doorway, then bobs
func _draw_guest() -> void:
	if _guest == null or _t < T_GUEST:
		return
	var k := clampf((_t - T_GUEST) / 0.4, 0.0, 1.0)
	var t := _t - T_GUEST
	# scaled so its circle matches the doorway's bright disc, then grows into
	# place and sways about that circle's centre
	var fit := (_hole() * 0.5) / doorway_image_circle_radius
	var s := fit * lerpf(0.2, 1.0, _ease_out_back(k))
	var size := Vector2(_guest.get_width(), _guest.get_height()) * s
	var rect := Rect2(-doorway_image_circle_center * s, size)
	draw_set_transform(CENTER, sin(t * 3.0) * 0.04 * minf(1.0, t), Vector2.ONE)
	draw_texture_rect(_guest, rect, false, Color(1, 1, 1, k))
	draw_set_transform_matrix(Transform2D.IDENTITY)


## the rusty yellow hydraulic blocks in the top corners
func _draw_clamp_blocks() -> void:
	for side in [1.0, -1.0]:
		var fx := func(x: float) -> float: return x if side > 0 else W - x
		var top := PackedVector2Array([
			Vector2(fx.call(0), 0), Vector2(fx.call(330), 0),
			Vector2(fx.call(300), 175), Vector2(fx.call(0), 215)])
		var face := PackedVector2Array([
			Vector2(fx.call(0), 215), Vector2(fx.call(300), 175),
			Vector2(fx.call(275), 245), Vector2(fx.call(0), 290)])
		draw_colored_polygon(top, YELLOW.darkened(0.2))
		draw_colored_polygon(face, YELLOW_DARK.darkened(0.25))
		draw_polyline(PackedVector2Array([top[1], top[2], face[2]]), Color(0, 0, 0, 0.6), 4.0)
		# bolt plate
		var bp := Vector2(fx.call(60), 40)
		draw_rect(Rect2(bp - Vector2(45, 25), Vector2(90, 50)), YELLOW_DARK)
		for dx in [-25.0, 25.0]:
			draw_circle(bp + Vector2(dx, 0), 10.0, STRAP_DARK)
			draw_circle(bp + Vector2(dx - 2, -2), 5.0, STEEL_LIGHT.darkened(0.3))
		# dim lower blocks on the sides
		var low := PackedVector2Array([
			Vector2(fx.call(0), 330), Vector2(fx.call(190), 360),
			Vector2(fx.call(200), 720), Vector2(fx.call(0), 760)])
		draw_colored_polygon(low, YELLOW_DARK.darkened(0.72))
		draw_polyline(PackedVector2Array([low[1], low[2]]), Color(YELLOW_DARK, 0.5), 3.0)
	for r in _block_rust:
		draw_circle(r[0], r[1], r[2])


func _draw_beacons() -> void:
	if _t >= T_ROLL_END + 0.3:
		return
	# rotating amber warning lights on the clamp blocks
	for p in [Vector2(250, 95), Vector2(W - 250, 95)]:
		var a := _t * 7.0
		draw_rect(Rect2(p + Vector2(-26, 22), Vector2(52, 20)), STRAP_DARK)
		draw_circle(p, 26.0, AMBER.darkened(0.35))
		var beam := Vector2.from_angle(a)
		draw_colored_polygon(PackedVector2Array([
			p, p + beam.rotated(-0.25) * 420.0, p + beam.rotated(0.25) * 420.0]),
			Color(AMBER, 0.16))
		draw_circle(p, 90.0, Color(AMBER, 0.10 + 0.08 * maxf(0.0, beam.y)))
		draw_circle(p + beam * 10.0, 14.0, Color(1, 0.85, 0.5))


func _draw_railings() -> void:
	var rail := Color(0.62, 0.62, 0.58)
	var lines := [
		[Vector2(120, H), Vector2(300, 880), Vector2(330, 888), Vector2(330, H)],
		[Vector2(1600, H), Vector2(1600, 890), Vector2(1622, 876), Vector2(W, 876)],
		[Vector2(1810, 876), Vector2(1810, H)],
	]
	for l in lines:
		var pts := PackedVector2Array(l)
		draw_polyline(pts, Color(0, 0, 0, 0.8), 14.0, true)
		draw_polyline(pts, rail, 8.0, true)


func _draw_embers() -> void:
	for e in _embers:
		var y: float = fposmod(e[1] - _t * e[2], H)
		var x: float = e[0] + sin(_t * 1.5 + e[3]) * 14.0
		var flick := 0.5 + 0.5 * sin(_t * 9.0 + e[3] * 3.0)
		draw_circle(Vector2(x, y), e[4] * 2.5, Color(EMBER, 0.12 * flick))
		draw_circle(Vector2(x, y), e[4], Color(EMBER.lightened(0.3), 0.5 + 0.5 * flick))


# --- the door -----------------------------------------------------------------

func _door_transform() -> Transform2D:
	var pos := CENTER
	var rot := 0.0
	# shudder while the locks release
	if _t > T_SHUDDER and _t < T_POP:
		var k := (_t - T_SHUDDER) / (T_POP - T_SHUDDER)
		pos += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * 6.0 * k
		rot = sin(_t * 60.0) * 0.005 * k
	# pops out toward us
	var pop := _smooth(clampf((_t - T_POP) / (T_ROLL - T_POP), 0.0, 1.0))
	var scl := 1.0 + 0.07 * pop
	# then rolls left out of the frame, turning like a gear
	var roll := _smooth(clampf((_t - T_ROLL) / (T_ROLL_END - T_ROLL), 0.0, 1.0))
	var dist := ROLL_DIST * roll
	pos.x -= dist
	rot -= dist / (R * scl)
	return Transform2D(rot, Vector2(scl, scl), 0.0, pos)


func _draw_door() -> void:
	var xf := _door_transform()
	var scl := xf.get_scale().x
	# drop shadow grows as it comes out of the frame
	draw_set_transform(xf.origin + Vector2(20, 26) * (scl - 1.0) * 12.0, xf.get_rotation(), Vector2(scl, scl))
	draw_colored_polygon(_cog(R + 6.0), Color(0, 0, 0, 0.55))
	draw_set_transform_matrix(xf)

	# cog body
	var body := _cog(R)
	draw_colored_polygon(body, GUNMETAL)
	draw_polyline(_closed(body), GUNMETAL_DARK, 7.0, true)
	draw_arc(Vector2.ZERO, R - 22.0, 0, TAU, 128, GUNMETAL_DARK, 5.0, true)
	draw_arc(Vector2.ZERO, R - 16.0, PI * 1.05, PI * 1.95, 64, Color(GUNMETAL.lightened(0.25), 0.6), 3.0, true)
	# recessed face
	draw_circle(Vector2.ZERO, R - 85.0, RECESS)
	draw_arc(Vector2.ZERO, R - 85.0, 0, TAU, 128, GUNMETAL.lightened(0.15), 5.0, true)
	draw_arc(Vector2.ZERO, R - 92.0, 0, TAU, 128, GUNMETAL_DARK, 4.0, true)
	# rivets round the rim
	for i in 30:
		var p := Vector2.from_angle(TAU * i / 30 + 0.1) * (R - 52.0)
		draw_circle(p, 6.0, GUNMETAL_DARK)
		draw_circle(p + Vector2(-1.5, -1.5), 3.0, GUNMETAL.lightened(0.2))
	for r in _body_rust:
		draw_circle(r[0], r[1], r[2])

	_draw_straps()
	_draw_pipes()
	_draw_hub()
	draw_set_transform_matrix(Transform2D.IDENTITY)


## heavy steel straps out from the hub, bolted at both ends
func _draw_straps() -> void:
	var n := 10
	for i in n:
		var a := TAU * i / n
		var d := Vector2.from_angle(a)
		var nrm := d.orthogonal()
		var r0 := HUB - 5.0
		var r1 := R - 30.0
		var w := 30.0
		var pts := PackedVector2Array([
			d * r0 + nrm * w, d * r1 + nrm * (w + 4.0),
			d * r1 - nrm * (w + 4.0), d * r0 - nrm * w])
		draw_colored_polygon(pts, STRAP)
		draw_polyline(_closed(pts), STRAP_DARK, 3.0, true)
		draw_line(d * r0 + nrm * (w - 5.0), d * r1 + nrm * (w - 1.0), Color(STEEL_LIGHT, 0.7), 3.0, true)
		for rr in [r0 + 28.0, r1 - 22.0]:
			draw_circle(d * rr, 10.0, STRAP_DARK)
			draw_circle(d * rr + Vector2(-2, -2), 5.0, STEEL_LIGHT)
	for r in _strap_rust:
		var p: Vector2 = r[0]
		# only where a strap is
		var a := fposmod(p.angle(), TAU / n)
		if minf(a, TAU / n - a) * p.length() < 28.0:
			draw_circle(p, r[1], r[2])
	# stencilled labels on the side straps
	_stencil("VAULT-TEC", Vector2(-(HUB + R - 30.0) / 2.0, 0), 20)
	_stencil("DANGER", Vector2((HUB + R - 30.0) / 2.0, -2), 20)
	_stencil("PRESSURIZED", Vector2((HUB + R - 30.0) / 2.0, 16), 14)


func _draw_pipes() -> void:
	var pr := HUB + 22.0
	# pipe arcing round the hub from the tank (lower left) to the purge valve
	draw_arc(Vector2.ZERO, pr, deg_to_rad(115), deg_to_rad(310), 64, YELLOW_DARK.darkened(0.3), 20.0, true)
	draw_arc(Vector2.ZERO, pr, deg_to_rad(115), deg_to_rad(310), 64, YELLOW, 13.0, true)
	draw_arc(Vector2.ZERO, pr - 3.0, deg_to_rad(180), deg_to_rad(300), 48, Color(1, 0.95, 0.6, 0.45), 3.0, true)
	var end := Vector2.from_angle(deg_to_rad(310)) * pr
	var valve := Vector2(235, -215)
	draw_line(end, valve + Vector2(-35, 30), YELLOW_DARK.darkened(0.3), 20.0, true)
	draw_line(end, valve + Vector2(-35, 30), YELLOW, 13.0, true)
	# purge valve box
	var box := Rect2(valve - Vector2(55, 45), Vector2(110, 90))
	draw_rect(box.grow(4), YELLOW_DARK.darkened(0.3))
	draw_rect(box, YELLOW)
	draw_rect(Rect2(box.position + Vector2(0, 60), Vector2(110, 30)), YELLOW_DARK)
	draw_line(box.position + Vector2(20, 22), box.position + Vector2(90, 22), YELLOW_DARK, 6.0)
	_stencil("PURGE VALVE", valve + Vector2(-70, -80), 16)
	# pressure tank, lower left
	var start := Vector2.from_angle(deg_to_rad(115)) * pr
	var tank := Vector2(-170, 290)
	draw_line(start, tank + Vector2(0, -40), YELLOW_DARK.darkened(0.3), 14.0, true)
	draw_line(start, tank + Vector2(0, -40), YELLOW, 8.0, true)
	draw_circle(tank, 50.0, YELLOW_DARK.darkened(0.3))
	draw_circle(tank, 46.0, YELLOW)
	draw_arc(tank, 30.0, 0, TAU, 48, YELLOW_DARK, 4.0, true)
	draw_circle(tank + Vector2(-14, -16), 10.0, Color(1, 0.95, 0.6, 0.5))


func _draw_hub() -> void:
	draw_circle(Vector2.ZERO, HUB + 12.0, GUNMETAL_DARK)
	draw_circle(Vector2.ZERO, HUB, YELLOW)
	draw_arc(Vector2.ZERO, HUB - 6.0, 0, TAU, 96, YELLOW_DARK, 6.0, true)
	draw_arc(Vector2.ZERO, HUB * 0.72, 0, TAU, 96, Color(YELLOW_DARK, 0.6), 4.0, true)
	# light from above
	draw_arc(Vector2.ZERO, HUB - 16.0, PI * 1.15, PI * 1.85, 48, Color(1, 0.95, 0.6, 0.35), 8.0, true)
	for r in _hub_rust:
		draw_circle(r[0], r[1], r[2])
	var size := 120
	var tw := _stencil_font.get_string_size(door_text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var asc := _stencil_font.get_ascent(size)
	draw_string(_stencil_font, Vector2(-tw / 2.0, asc * 0.36), door_text,
		HORIZONTAL_ALIGNMENT_LEFT, -1, size, STENCIL)


func _stencil(text: String, center: Vector2, size: int) -> void:
	var tw := _stencil_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	draw_string(_stencil_font, center + Vector2(-tw / 2.0, size * 0.35), text,
		HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.92, 0.92, 0.88, 0.85))


## a gear outline: round body with wide, flat-topped teeth
func _cog(r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var step := TAU / TEETH
	for i in TEETH:
		var a := step * i
		# gap, rise, flat top, fall
		pts.append_array(_arc_pts(r, a, a + step * 0.38, 6))
		pts.append_array(_arc_pts(r + TOOTH, a + step * 0.46, a + step * 0.92, 6))
	return pts


func _arc_pts(r: float, a0: float, a1: float, n: int) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for j in n + 1:
		pts.append(Vector2.from_angle(lerpf(a0, a1, float(j) / n)) * r)
	return pts


func _closed(pts: PackedVector2Array) -> PackedVector2Array:
	var out := pts.duplicate()
	out.append(pts[0])
	return out


func _smooth(x: float) -> float:
	return x * x * (3.0 - 2.0 * x)


func _ease_out_back(x: float) -> float:
	var c := 1.70158
	return 1.0 + (c + 1.0) * pow(x - 1.0, 3) + c * pow(x - 1.0, 2)
