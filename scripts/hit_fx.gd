extends Control
## A mode's hit effect, drawn behind a hit popup's text (an "Fx" node between
## the Burst's Dim/Flash and its Title). Each mode has its own style:
##
##   CLAW       Creature Hunt  - claw slashes rip across the screen
##   RETICLE    VATS           - targeting brackets snap in, ring locks on
##   LIGHTNING  Radstorm       - forked bolts strike from the top
##   RADIATION  Mutation       - a radiation trefoil spins up, rings pulse out
##   VAULT      Vault          - a vault cog rolls in, rays fan out behind it
##   SPARKS     Skill shot     - a firework burst from the centre
##   BULLETS    Hunt wound     - bloody bullet holes: red burst, splatter, drips
##
## `color` tints it; `big` is for a kill / completion / super (more of it).
## Drawn in code from one clock; the widget_player's expire takes it away.

# (new styles go on the end: widgets store the style as its number)
enum Style { CLAW, RETICLE, LIGHTNING, RADIATION, VAULT, SPARKS, BULLETS }

@export var style: Style = Style.SPARKS
@export var color: Color = Color(1, 1, 1)
@export var big: bool = false

const W := 1920.0
const H := 1080.0
const C := Vector2(W / 2.0, H / 2.0 - 40.0)

var _t := 0.0
var _rng := RandomNumberGenerator.new()
# precomputed so they don't crawl from frame to frame
var _slashes: Array = []      # [from, to, bend, width, start time]
var _bolts: Array = []        # [points, branches, strike time]
var _sparks: Array = []       # [direction, speed, size, hue shift]
var _holes: Array = []        # [centre, radius, blob, spikes, specks, drips, hit time, fog]


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rng.randomize()
	match style:
		Style.CLAW:
			var n := 5 if big else 3
			for i in n:
				var x0 := lerpf(700, 1500, float(i) / maxf(n - 1, 1)) + _rng.randf_range(-60, 60)
				var from := Vector2(x0 + 260, 90 + _rng.randf_range(-40, 40))
				var to := Vector2(x0 - 420, 990 + _rng.randf_range(-40, 40))
				_slashes.append([from, to, _rng.randf_range(-90, 90),
					_rng.randf_range(62, 84) * (1.25 if big else 1.0), 0.05 + i * 0.07])
		Style.LIGHTNING:
			var n := 4 if big else 3
			for i in n:
				var top := Vector2(_rng.randf_range(250, 1670), -20)
				var bottom := Vector2(top.x + _rng.randf_range(-350, 350), _rng.randf_range(700, 1080))
				var pts := _bolt(top, bottom, 7, 140.0)
				var branches: Array = []
				for b in 2:
					var s: Vector2 = pts[_rng.randi_range(3, pts.size() - 4)]
					branches.append(_bolt(s, s + Vector2(_rng.randf_range(-300, 300), _rng.randf_range(150, 320)), 5, 60.0))
				_bolts.append([pts, branches, [0.0, 0.12, 0.22, 0.34][i % 4] + _rng.randf_range(0, 0.05)])
		Style.BULLETS:
			# spread around the title, a gap between shots
			# the corners first (clear of the title and amount), the bottom
			# middle only for a fifth shot
			var spots := [Vector2(470, 175), Vector2(1450, 175), Vector2(280, 840),
				Vector2(1640, 840)]
			spots.shuffle()
			spots.append(Vector2(960, 990))
			for i in (5 if big else 3):
				var c: Vector2 = spots[i] + Vector2(_rng.randf_range(-80, 80), _rng.randf_range(-40, 40))
				var r := _rng.randf_range(32, 38) * (1.15 if big else 1.0)
				# the blood burst: a ragged blob with long thin spikes
				var blob := PackedVector2Array()
				for k in 40:
					var a := TAU * k / 40.0
					var d := r * _rng.randf_range(2.0, 2.6)
					if k % 4 == 0:
						d = r * _rng.randf_range(2.8, 3.6)
					blob.append(Vector2.from_angle(a) * d)
				var spikes: Array = []
				for k in _rng.randi_range(9, 13):
					spikes.append([TAU * k / 11.0 + _rng.randf_range(-0.2, 0.2),
						r * _rng.randf_range(3.8, 6.2), r * _rng.randf_range(0.18, 0.32)])
				# the pale splatter halo: speckles, thicker near the burst
				var specks: Array = []
				for k in 700:
					var d := r * (1.8 + 3.6 * pow(_rng.randf(), 1.3))
					specks.append([Vector2.from_angle(_rng.randf() * TAU) * d,
						_rng.randf_range(1.5, 6.0), _rng.randf() < 0.18])
				# drips run down from the bottom of the burst
				var drips: Array = []
				# (the top holes' drips run down over the title)
				for k in _rng.randi_range(3, 4):
					var start := r * _rng.randf_range(1.6, 2.2)
					var length := r * _rng.randf_range(4.0, 9.0)
					drips.append([lerpf(-1.4, 1.4, k / 3.0) * r + _rng.randf_range(-0.2, 0.2) * r,
						start, length, _rng.randf_range(7.0, 11.0)])
				# soft fog puffs under the speckles, so the halo has no hard edge
				var fog: Array = []
				for k in 36:
					fog.append([Vector2.from_angle(_rng.randf() * TAU) * r * _rng.randf_range(1.2, 4.2),
						r * _rng.randf_range(0.7, 1.5)])
				_holes.append([c, r, blob, spikes, specks, drips, 0.04 + i * 0.13, fog])
		Style.SPARKS, Style.VAULT, Style.RADIATION:
			var n := 140 if big else 80
			for i in n:
				_sparks.append([Vector2.from_angle(_rng.randf() * TAU),
					_rng.randf_range(350, 1100) * (1.3 if big else 1.0),
					_rng.randf_range(6, 14), _rng.randf_range(-0.08, 0.08)])


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	match style:
		Style.CLAW: _draw_claw()
		Style.RETICLE: _draw_reticle()
		Style.LIGHTNING: _draw_lightning()
		Style.RADIATION: _draw_radiation()
		Style.VAULT: _draw_vault()
		Style.SPARKS: _draw_sparks(1.0)
		Style.BULLETS: _draw_bullets()


# --- claw ------------------------------------------------------------------

func _draw_claw() -> void:
	for s in _slashes:
		var start: float = s[4]
		if _t < start:
			continue
		var grow := clampf((_t - start) / 0.09, 0, 1)
		var fade := clampf(1.0 - (_t - start - 0.6) / 0.7, 0, 1)
		if fade <= 0:
			continue
		var pts := _slash_points(s[0], s[1], s[2], s[3], grow)
		# glow, raw red gash, dark core, hot white edge as it tears
		draw_colored_polygon(_widen(pts, 1.9), Color(color, 0.18 * fade))
		draw_colored_polygon(pts, Color(color.darkened(0.15), 0.95 * fade))
		draw_colored_polygon(_widen(pts, 0.45), Color(0.18, 0, 0, 0.9 * fade))
		if grow < 1.0 or _t - start < 0.16:
			draw_polyline(_spine(s[0], s[1], s[2], grow), Color(1, 0.9, 0.8, fade), 4.0, true)
		# drips off the gash
		for k in 4:
			var u := 0.25 + k * 0.17
			if u > grow:
				break
			var p := _bez(s[0], s[1], s[2], u)
			var len_ := clampf((_t - start - 0.1) * 260.0, 0, 70.0 + k * 22.0)
			draw_line(p, p + Vector2(0, len_), Color(color.darkened(0.3), 0.85 * fade), 6.0)
			draw_circle(p + Vector2(0, len_), 6.0, Color(color.darkened(0.3), 0.85 * fade))


func _bez(a: Vector2, b: Vector2, bend: float, u: float) -> Vector2:
	var mid := (a + b) / 2.0 + (b - a).orthogonal().normalized() * bend
	return a.lerp(mid, u).lerp(mid.lerp(b, u), u)


func _spine(a: Vector2, b: Vector2, bend: float, grow: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in 17:
		out.append(_bez(a, b, bend, grow * i / 16.0))
	return out


## a tapered gash along the curve: thin at both ends, widest a third in
func _slash_points(a: Vector2, b: Vector2, bend: float, width: float, grow: float) -> PackedVector2Array:
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for i in 17:
		var u := grow * i / 16.0
		var p := _bez(a, b, bend, u)
		var tangent := (_bez(a, b, bend, minf(u + 0.01, 1.0)) - _bez(a, b, bend, maxf(u - 0.01, 0.0))).normalized()
		var w := width * sin(PI * pow(i / 16.0, 0.8)) + 1.0
		left.append(p + tangent.orthogonal() * w * 0.5)
		right.append(p - tangent.orthogonal() * w * 0.5)
	right.reverse()
	return left + right


## the same shape, thicker or thinner about its own middle line
func _widen(pts: PackedVector2Array, k: float) -> PackedVector2Array:
	var n := pts.size()
	var out := PackedVector2Array()
	out.resize(n)
	for i in n:
		var mid := (pts[i] + pts[n - 1 - i]) / 2.0
		out[i] = mid + (pts[i] - mid) * k
	return out


# --- reticle ---------------------------------------------------------------

func _draw_reticle() -> void:
	var close := 1.0 - pow(1.0 - clampf(_t / 0.28, 0, 1), 3)
	var fade := clampf(1.0 - (_t - 1.0) / 0.5, 0, 1)
	var half := lerpf(900.0, 230.0, close)
	var arm := 90.0
	var col := Color(color, fade)
	# scanlines
	for y in range(0, int(H), 6):
		draw_line(Vector2(0, y), Vector2(W, y), Color(color, 0.035 * fade), 2.0)
	# corner brackets closing in on the centre
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			var corner := C + Vector2(sx * half, sy * half * 0.75)
			draw_line(corner, corner - Vector2(sx * arm, 0), col, 8.0)
			draw_line(corner, corner - Vector2(0, sy * arm), col, 8.0)
	if close < 1.0:
		return
	var k := _t - 0.28
	# locked: rotating tick ring, crosshair lines, ring pulses out
	var r := 170.0
	draw_arc(C, r, 0, TAU, 96, col, 5.0, true)
	for i in 24:
		var a := TAU * i / 24.0 + k * 1.6
		var inner := r - (22.0 if i % 6 == 0 else 10.0)
		draw_line(C + Vector2.from_angle(a) * inner, C + Vector2.from_angle(a) * r, col, 4.0)
	for d in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
		draw_line(C + d * 60.0, C + d * (r + 70.0), col, 4.0)
	draw_circle(C, 9.0, col)
	for p in 3:
		var pk := fmod(k * 1.4 + p / 3.0, 1.0)
		draw_arc(C, r + pk * 420.0, 0, TAU, 96, Color(color, (1.0 - pk) * 0.6 * fade), 6.0, true)
	# a white flash on the lock
	if k < 0.12:
		draw_arc(C, r, 0, TAU, 96, Color(1, 1, 1, 1.0 - k / 0.12), 14.0, true)


# --- lightning -------------------------------------------------------------

func _bolt(a: Vector2, b: Vector2, depth: int, spread: float) -> PackedVector2Array:
	var pts := PackedVector2Array([a, b])
	for d in depth:
		var next := PackedVector2Array()
		for i in pts.size() - 1:
			next.append(pts[i])
			var mid := (pts[i] + pts[i + 1]) / 2.0
			var n := (pts[i + 1] - pts[i]).orthogonal().normalized()
			next.append(mid + n * _rng.randf_range(-spread, spread) / pow(1.8, d))
		next.append(pts[pts.size() - 1])
		pts = next
	return pts


func _draw_lightning() -> void:
	for b in _bolts:
		var strike: float = b[2]
		var k := _t - strike
		if k < 0:
			continue
		# on hard, flicker, back on, then fade
		var on := 1.0
		if k > 0.05 and k < 0.09:
			on = 0.2
		elif k > 0.09:
			on = clampf(1.0 - (k - 0.09) / 0.55, 0, 1)
		if on <= 0:
			continue
		if k < 0.06:
			draw_rect(Rect2(0, 0, W, H), Color(color.lightened(0.6), 0.22))
		var main: PackedVector2Array = b[0]
		draw_polyline(main, Color(color, 0.25 * on), 26.0, true)
		draw_polyline(main, Color(color, 0.8 * on), 10.0, true)
		draw_polyline(main, Color(1, 1, 1, on), 3.5, true)
		for br in b[1]:
			draw_polyline(br, Color(color, 0.6 * on), 6.0, true)
			draw_polyline(br, Color(1, 1, 1, 0.8 * on), 2.0, true)


# --- radiation -------------------------------------------------------------

func _draw_radiation() -> void:
	var grow := 1.0 - pow(1.0 - clampf(_t / 0.35, 0, 1), 3)
	var fade := clampf(1.0 - (_t - 1.0) / 0.5, 0, 1)
	var r := 260.0 * grow * (1.2 if big else 1.0)
	# rings pulsing out
	for p in 4:
		var pk := fmod(_t * 1.6 + p / 4.0, 1.0)
		draw_arc(C, r + pk * 700.0, 0, TAU, 96, Color(color, (1.0 - pk) * 0.5 * fade), 10.0, true)
	if r < 2:
		return
	# the trefoil: yellow disc, three dark blades and a dark hub, spinning;
	# half see-through so the (yellow) title in front stays readable
	var spin := _t * (3.5 if big else 2.2)
	draw_circle(C, r * 1.08, Color(color, 0.25 * fade))
	draw_circle(C, r, Color(1, 0.86, 0.1, 0.5 * fade))
	for i in 3:
		var a0 := spin + TAU * i / 3.0 - PI / 6.0
		var blade := PackedVector2Array()
		for s in 13:
			blade.append(C + Vector2.from_angle(a0 + PI / 3.0 * s / 12.0) * r * 0.9)
		for s in 13:
			blade.append(C + Vector2.from_angle(a0 + PI / 3.0 * (12 - s) / 12.0) * r * 0.3)
		draw_colored_polygon(blade, Color(0.08, 0.08, 0.06, 0.7 * fade))
	draw_circle(C, r * 0.2, Color(0.08, 0.08, 0.06, 0.7 * fade))
	draw_circle(C, r * 0.13, Color(1, 0.86, 0.1, 0.5 * fade))
	_draw_sparks(fade)


# --- vault -----------------------------------------------------------------

func _draw_vault() -> void:
	var roll := 1.0 - pow(1.0 - clampf(_t / 0.45, 0, 1), 3)
	var fade := clampf(1.0 - (_t - 1.0) / 0.5, 0, 1)
	var center := C + Vector2(lerpf(-1100.0, 0.0, roll), 0)
	var r := 230.0 * (1.2 if big else 1.0)
	var spin := -lerpf(-1100.0, 0.0, roll) / r + _t * 0.6
	# rays fanning out behind it once it's in
	if roll >= 1.0:
		for i in 16:
			var a := TAU * i / 16.0 + _t * 0.4
			var ray := PackedVector2Array([center,
				center + Vector2.from_angle(a - 0.08) * 1400.0,
				center + Vector2.from_angle(a + 0.08) * 1400.0])
			draw_colored_polygon(ray, Color(color, 0.12 * fade))
	# the cog: teeth, rim, spokes, hub
	var teeth := 10
	var cog := PackedVector2Array()
	for i in teeth * 4:
		var a := spin + TAU * i / (teeth * 4.0)
		cog.append(center + Vector2.from_angle(a) * (r + (36.0 if (i % 4) in [1, 2] else 0.0)))
	draw_colored_polygon(cog, Color(0.36, 0.38, 0.40, fade))
	draw_circle(center, r * 0.86, Color(0.24, 0.26, 0.28, fade))
	for i in 6:
		var a := spin + TAU * i / 6.0
		draw_line(center, center + Vector2.from_angle(a) * r * 0.8, Color(0.55, 0.56, 0.56, fade), 18.0)
	draw_circle(center, r * 0.32, Color(0.78, 0.64, 0.16, fade))
	draw_arc(center, r * 0.32, 0, TAU, 48, Color(0.42, 0.33, 0.08, fade), 6.0, true)
	draw_arc(center, r, 0, TAU, 96, Color(color, 0.8 * fade), 6.0, true)
	if roll >= 1.0:
		_draw_sparks(fade)


# --- sparks ----------------------------------------------------------------

func _draw_sparks(fade: float) -> void:
	var k := _t
	if style != Style.SPARKS:
		k = _t - 0.3            # the others burst once their shape is in
		if k < 0:
			return
	var life := clampf(1.0 - k / 1.1, 0, 1) * fade
	if life <= 0:
		return
	for s in _sparks:
		var dir: Vector2 = s[0]
		var p: Vector2 = C + dir * s[1] * k * (1.0 - 0.35 * k) + Vector2(0, 260.0 * k * k)
		var tail: Vector2 = p - dir * s[1] * 0.045
		var col := Color.from_hsv(fmod(color.h + s[3] + 1.0, 1.0), color.s * 0.8, 1.0, life)
		draw_line(tail, p, col, s[2] * 0.7, true)
		draw_circle(p, s[2] * 0.6, Color(1, 1, 1, life))
	if style == Style.SPARKS and k < 0.1:
		draw_circle(C, 220.0 * (1.0 - k / 0.1), Color(1, 1, 1, 0.8))


# --- bullet holes ----------------------------------------------------------

const BLOOD := Color(0.72, 0.02, 0.06)
const SPLATTER := Color(0.95, 0.85, 0.86)


func _draw_bullets() -> void:
	var fade := clampf(1.0 - (_t - 1.0) / 0.5, 0, 1)
	for h in _holes:
		var c: Vector2 = h[0]
		var r: float = h[1]
		var k := _t - float(h[6])
		if k < 0:
			continue
		# the shot: a muzzle-flash pop, then the burst blows out from it
		if k < 0.08:
			draw_circle(c, r * (5.0 - 40.0 * k), Color(1, 0.95, 0.75, 1.0 - k / 0.08))
		var out := 1.0 - pow(1.0 - clampf(k / 0.09, 0, 1), 3)
		# pale splatter halo: a soft cloud under dense speckles, red flecks
		for puff in h[7]:
			draw_circle(c + puff[0] * out, puff[1] * out, Color(SPLATTER, 0.07 * fade))
		for sp in h[4]:
			var p: Vector2 = c + sp[0] * out
			var col := BLOOD if sp[2] else SPLATTER
			draw_circle(p, sp[1], Color(col, (0.9 if sp[2] else 0.7) * fade))
		# red spikes and the ragged red blob
		for sp in h[3]:
			var dir := Vector2.from_angle(sp[0])
			var tip: Vector2 = c + dir * sp[1] * out
			var side := dir.orthogonal() * float(sp[2])
			draw_colored_polygon(PackedVector2Array([c + side, tip, c - side]), Color(BLOOD, fade))
		var blob := PackedVector2Array()
		for v in h[2]:
			blob.append(c + v * out)
		draw_colored_polygon(blob, Color(BLOOD, fade))
		draw_circle(c, r * 1.6 * out, Color(BLOOD.darkened(0.15), fade))
		# drips run down after the hit
		var run := clampf((k - 0.08) / 0.7, 0, 1)
		for d in h[5]:
			var top: Vector2 = c + Vector2(d[0], r * 1.2)
			var bottom := c + Vector2(d[0], float(d[1]) + float(d[2]) * run)
			draw_line(top, bottom, Color(BLOOD, fade), d[3])
			draw_circle(bottom, d[3] * 0.75, Color(BLOOD, fade))
		# the hole: a pale glowing rim, a black core
		draw_circle(c, r * 1.22, Color(1, 0.8, 0.8, 0.9 * fade))
		draw_circle(c, r * 1.08, Color(1, 0.95, 0.95, fade))
		draw_circle(c, r, Color(0.02, 0, 0, fade))
		draw_circle(c + Vector2(0, r * 0.25), r * 0.7, Color(0.12, 0.02, 0.03, fade))
