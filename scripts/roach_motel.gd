extends "res://scripts/attract_scene.gd"
## RAD ROACH MOTEL, the video mode on display 1 (slides/roach_motel.tscn).
##
## modes/roach_motel/code/roach_motel.py plays the game; this draws what its
## roach_motel_* events say. A roach's place is worked out from when it came
## and its speed, the same way the mode does it, so a boot that looks right
## on top of one is.

# the same numbers as in roach_motel.py
const PATH := 900.0
const BOOT_AT := 540.0
const REACH := 150.0

const EVENTS := ["go", "arrives", "stomp", "bite", "mama", "over"]
const DOOR_X := -90.0        # where a left one starts, out of sight (mirrored on the right)
const FLOOR := 850.0
const SHOE_TALL := 185.0
const GOO := Color(0.45, 1, 0.15)
const PINK := Color(1, 0.3, 0.55)
const TEAL := Color(0.15, 0.85, 0.85)
const MISSES := ["OOPS", "NOTHING THERE", "THE FLOOR IS FINE", "SWING AND A MISS"]

var _roach: Texture2D = preload("res://images/creatures/radroach.png")
var _room: Texture2D = preload("res://images/hotelroom.jpg")
var _shoe: Texture2D = preload("res://images/roach_motel_shoe.png")
var _living := {}            # id: {side, kind, speed, since}
var _splats: Array = []      # {at, since, gold, big, blobs}
var _boots := {-1: {"since": -9.0, "cat": false}, 1: {"since": -9.0, "cat": false}}
var _words: Array = []       # {text, at, since, color, size}
var _bites := 3
var _bitten := -9.0
var _streak := 0
var _total := 0
var _went := -1.0            # when the game began
var _mama := {}              # {since, stage, hits, needed, changed}
var _over := {}
var _shake := 0.0
var _handlers := {}          # MPF event: what to call


func _ready() -> void:
	for event in EVENTS:
		_handlers["roach_motel_" + event] = happened.bind(event)
	for event in _handlers:
		MPF.server.add_event_handler(event, _handlers[event])


func _exit_tree() -> void:
	for event in _handlers:
		MPF.server.remove_event_handler(event, _handlers[event])


func happened(with: Dictionary, event: String) -> void:
	match event:
		"go":
			_went = t
		"arrives":
			_living[int(with.id)] = {"side": int(with.side), "kind": str(with.kind),
				"speed": float(with.speed), "since": t}
		"stomp":
			_stomped(with)
		"bite":
			_bites = int(with.left)
			_bitten = t
			_streak = 0
			_living.erase(int(with.id))
			_say("CHOMP!", Vector2(960, 470), PINK, 90)
		"mama":
			if with.stage == "start":
				_mama = {"since": t}
			_mama.merge({"stage": str(with.stage), "hits": int(with.hits),
				"needed": int(with.needed), "changed": t}, true)
			if int(with.side) != 0:
				_boots[int(with.side)] = {"since": t, "cat": false}
				_shake = 14
			if with.stage == "won":
				_splat(Vector2(960, FLOOR), false, true)
				_say("100,000", Vector2(960, 420), AMBER, 130)
				_shake = 26
				_total += 100000
		"over":
			_over = {"since": t, "total": int(with.total), "squashed": int(with.squashed),
				"caps": int(with.caps), "spotless": int(with.spotless) == 1}
			_living.clear()


func _stomped(with: Dictionary) -> void:
	var side := int(with.side)
	var cat: bool = with.result == "cat"
	var at := Vector2(_x(side, BOOT_AT), FLOOR)
	_boots[side] = {"since": t, "cat": cat}
	var before := _total
	_streak = int(with.streak)
	_total = int(with.total)
	for id in str(with.ids).split(" ", false):
		var who: Dictionary = _living.get(int(id.trim_prefix("n")), {})
		if who.is_empty():
			continue
		_living.erase(int(id.trim_prefix("n")))
		if not cat:
			_splat(Vector2(_x(side, (t - who.since) * who.speed), FLOOR), who.kind == "golden", false)
			if who.kind == "golden":
				_say("+10 CAPS", at + Vector2(0, -400), AMBER, 70)
	if cat:
		_say("NOT THE CAT!", at + Vector2(0, -330), PINK, 74)
		_shake = 20
	elif with.result == "squash":
		_say("+%s" % _commas(_total - before), at + Vector2(0, -320), GOO, 70)
		_shake = 12
	else:
		_say(MISSES.pick_random(), at + Vector2(0, -320), CREAM, 50)


func _say(text: String, at: Vector2, color: Color, size: int) -> void:
	at.x = clampf(at.x, 400, W - 400)
	_words.append({"text": text, "at": at, "since": t, "color": color, "size": size})


func _splat(at: Vector2, gold: bool, big: bool) -> void:
	var blobs: Array = []
	for i in (46 if big else 16):
		var out := Vector2.from_angle(randf_range(PI, TAU)) * randf_range(250, 900) * (1.5 if big else 1.0)
		blobs.append([out, randf_range(5, 16) * (2.0 if big else 1.0)])
	_splats.append({"at": at, "since": t, "gold": gold, "big": big, "blobs": blobs})


func _process(delta: float) -> void:
	_shake = maxf(0, _shake - delta * 90)
	_words = _words.filter(func(w): return t - w.since < 1.0)
	_splats = _splats.filter(func(s): return t - s.since < 4.0)
	super(delta)


func _x(side: int, along: float) -> float:
	return DOOR_X + along if side < 0 else W - DOOR_X - along


func _commas(n: int) -> String:
	var s := str(n)
	for i in range(s.length() - 3, 0, -3):
		s = s.insert(i, ",")
	return s


func _draw() -> void:
	# (helpers set their own transform, so the shake moves the whole node)
	pivot_offset = size / 2
	scale = Vector2.ONE * (1 + _shake / 520)     # so no edge shows
	position = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _shake
	_room_and_table()
	for side in [-1, 1]:
		_mark(side)
	for s in _splats:
		_draw_goo(s)
	if _mama.is_empty() or _mama.stage != "lost" or t - _mama.changed < 0.5:
		_sandwich(Vector2(960, 655))
	for id in _living:
		_bug(_living[id])
	if not _mama.is_empty():
		_draw_mama()
	for side in [-1, 1]:
		_boot(side)
	if not _mama.is_empty():
		_mama_says()
	for w in _words:
		var age: float = t - w.since
		words(w.text, w.at - Vector2(0, 90 * age), w.size, Color(w.color, minf(1, 3 - 3 * age)),
				WIDE, 760, 1 + 0.35 * maxf(0, 1 - age * 7))
	_top()
	if _went < 0:
		_intro()
	elif t - _went < 0.7:
		words("STOMP!", Vector2(960, 420), 190, GOO, WIDE, 1500, 1 + (t - _went) * 0.4)
	if not _over.is_empty():
		_results()


# --- the room ---------------------------------------------------------------

func _room_and_table() -> void:
	draw_texture_rect(_room, Rect2(0, 0, W, H), false, Color(0.72, 0.72, 0.78))
	# lamplight along the floor they run on, so they show up against it
	for k in 24:
		oval(Vector2(W / 2, FLOOR - 30), Vector2(1180 - k * 16, 178 - k * 6), Color(1, 0.88, 0.62, 0.024))
	# the neon; one letter has had enough
	var flicker := 0.35 if fmod(t, 2.7) < 0.12 or fmod(t, 4.1) < 0.07 else 1.0
	draw_rect(Rect2(560, 140, 800, 150), Color(0.08, 0.05, 0.10))
	draw_rect(Rect2(560, 140, 800, 150), Color(TEAL, 0.9), false, 7)
	words("RAD ROACH MOTEL", Vector2(960, 196), 76, Color(PINK * flicker, 1), WIDE, 740)
	words("NO VACANCY" if fmod(t, 1.6) < 1.1 else "GO AWAY", Vector2(960, 256), 34, TEAL, MONO)
	# the table
	draw_colored_polygon(PackedVector2Array([Vector2(800, 706), Vector2(1120, 706), Vector2(1160, 742), Vector2(760, 742)]), Color(0.62, 0.38, 0.20))
	draw_rect(Rect2(760, 742, 400, 26), Color(0.42, 0.24, 0.12))
	for x in [790, 1096]:
		draw_rect(Rect2(x, 768, 32, 160), Color(0.36, 0.20, 0.10))


func _mark(side: int) -> void:
	# where the boot lands: it lights up while something's under it
	var under: bool = _living.values().any(func(b): return b.side == side \
			and absf((t - b.since) * b.speed - BOOT_AT) <= REACH and b.kind != "cat")
	var at := Vector2(_x(side, BOOT_AT), FLOOR + 6)
	oval(at, Vector2(REACH + 14, 46), Color(GOO if under else AMBER, 0.75))
	oval(at, Vector2(REACH, 37), Color(0.25, 0.22, 0.18, 1))


func _sandwich(at: Vector2) -> void:
	var hop := 26 * maxf(0, 1 - (t - _bitten) * 4)
	at.y -= hop
	oval(at + Vector2(0, 62), Vector2(170, 24), Color(0.92, 0.92, 0.96))
	oval(at + Vector2(0, 58), Vector2(130, 16), Color(0.76, 0.78, 0.86))
	# it goes a third at a time, from the right
	var wide := 230.0 * _bites / 3
	if _bites <= 0:
		for k in 7:
			draw_circle(at + Vector2(-70 + k * 24, 50 + (k * 7) % 11), 5, Color(0.80, 0.58, 0.28))
		words("CRUMBS", at + Vector2(0, -10), 38, CREAM)
		return
	var x := at.x - 115
	draw_rect(Rect2(x, at.y + 22, wide, 30), Color(0.87, 0.65, 0.34))
	draw_rect(Rect2(x - 6, at.y + 10, wide + 6, 13), Color(0.90, 0.35, 0.30))
	draw_rect(Rect2(x - 8, at.y, wide + 8, 11), Color(1, 0.82, 0.25))
	for k in int(wide / 23):
		draw_circle(Vector2(x + 12 + k * 23, at.y - 1), 12, Color(0.40, 0.78, 0.25))
	draw_rect(Rect2(x, at.y - 44, wide, 40), Color(0.91, 0.70, 0.38))
	draw_rect(Rect2(x, at.y - 50, wide, 12), Color(0.72, 0.45, 0.20))
	if _bites < 3:       # tooth marks
		for k in 3:
			draw_circle(Vector2(x + wide, at.y - 40 + k * 28), 15, Color(0.30, 0.24, 0.17))
	# an olive on a stick, for class
	draw_line(Vector2(x + 34, at.y - 50), Vector2(x + 34, at.y - 98), CREAM, 5)
	draw_circle(Vector2(x + 34, at.y - 98), 13, Color(0.45, 0.58, 0.16))
	draw_circle(Vector2(x + 34, at.y - 98), 5, Color(0.85, 0.2, 0.1))


# --- who's in it ------------------------------------------------------------

func _bug(b: Dictionary) -> void:
	var along: float = (t - b.since) * b.speed
	var at := Vector2(_x(b.side, minf(along, PATH + 60)), FLOOR)
	if along > PATH - 170:   # up onto the table
		at.y -= 130 * smoothstep(0, 1, (along - PATH + 170) / 150)
	var fade := clampf((PATH + 60 - along) / 50, 0, 1) if b.kind == "cat" else 1.0
	oval(at + Vector2(0, 8), Vector2(105, 15), Color(0, 0, 0, 0.35 * fade))
	if b.kind == "cat":
		_cat(at, b.side, along, fade)
		return
	var step := along * 0.075
	var tint := Color(2.1, 2.1, 2.1)
	if b.kind == "golden":
		tint = Color(3.2, 2.3, 0.5)
		for k in 3:
			var a := t * 5 + k * TAU / 3
			words("+", at + Vector2(cos(a) * 120, -80 + sin(a) * 60), 40, AMBER, MONO)
	picture(_roach, at + Vector2(0, 10 - 7 * absf(sin(step))), 172, b.side > 0, 0.05 * sin(step * 2),
			Vector2(1 + 0.05 * sin(step * 2), 1 - 0.05 * sin(step * 2)), tint)


func _cat(at: Vector2, side: int, along: float, fade: float, named := true) -> void:
	var ink := Color(0.93, 0.55, 0.18, fade)
	var dark := Color(0.68, 0.34, 0.08, fade)
	var way := -side         # which way it's walking
	var step := along * 0.035
	for k in 4:
		var x := at.x + (-52 + k * 33) * way
		draw_line(Vector2(x, at.y - 50), Vector2(x + 16 * sin(step + k * PI * 0.75), at.y), dark if k % 2 else ink, 17)
	oval(at + Vector2(0, -72), Vector2(82, 40), ink)
	for k in 3:
		draw_line(at + Vector2((-38 + k * 26) * way, -108), at + Vector2((-42 + k * 26) * way, -78), dark, 9)
	var tail := PackedVector2Array()
	for k in 9:
		tail.append(at + Vector2(-(72 + k * 6 + 12 * sin(t * 4 + k * 0.5)) * way, -80 - k * 13))
	draw_polyline(tail, ink, 15, true)
	var head := at + Vector2(88 * way, -112 + 3 * sin(step * 2))
	_cat_head(head, way, ink, dark, false)
	# a name badge and a bow tie: it works here
	draw_colored_polygon(PackedVector2Array([head + Vector2(-26, 36), head + Vector2(0, 46), head + Vector2(-26, 58)]), Color(PINK, fade))
	draw_colored_polygon(PackedVector2Array([head + Vector2(26, 36), head + Vector2(0, 46), head + Vector2(26, 58)]), Color(PINK, fade))
	if named:
		words("CAT", at + Vector2(0, -200), 44, Color(CREAM, fade))


func _cat_head(head: Vector2, way: int, ink: Color, dark: Color, cross: bool) -> void:
	for ear in [-1, 1]:
		draw_colored_polygon(PackedVector2Array([head + Vector2(ear * 38, -12), head + Vector2(ear * 36, -62), head + Vector2(ear * 8, -34)]), ink)
	draw_circle(head, 42, ink)
	for eye in [-1, 1]:
		var e := head + Vector2(eye * 16 + 5 * way, -6)
		draw_circle(e, 10, Color(1, 1, 0.75, ink.a))
		draw_circle(e + Vector2(3 * way, 1), 5, Color(0, 0, 0, ink.a))
		if cross:
			draw_line(e + Vector2(eye * 14, -17), e + Vector2(-eye * 9, -7), dark, 7)
	draw_circle(head + Vector2(6 * way, 10), 5, Color(PINK, ink.a))


func _boot(side: int) -> void:
	# up and waiting; down in a blink; back up. With a cat on it, it hops
	var b: Dictionary = _boots[side]
	var s: float = t - b.since
	var up := 300.0
	var spread := 0.0
	var x := _x(side, BOOT_AT)
	var stay := 1.5 if b.cat else 0.28
	if s < 0.04:
		up = 300 * (1 - s / 0.04)
	elif s < stay - 0.14:
		up = 0.0
		spread = 0.08
		if b.cat:
			up = 90 * absf(sin(s * 11))
			x += 26 * sin(s * 23)
	elif s < stay:
		up = 300 * smoothstep(0, 1, (s - stay + 0.14) / 0.14)
	if not _mama.is_empty() and _mama.stage != "lost":
		x = lerpf(x, 960 + side * 175, minf((t - _mama.since) * 3, 1))
		up += 90 if _mama.stage != "won" else 0
	var way := -side
	var at := Vector2(x, FLOOR + 14 - up)
	_leg(at.x - 97 * way, at.y - 150, way)
	picture(_shoe, at, SHOE_TALL, way < 0, 0, Vector2(1 + spread, 1 - spread))
	if b.cat and s < stay:
		var on := at + Vector2(-60 * way, -185)
		_cat_head(on, way, Color(0.93, 0.55, 0.18), Color(0.5, 0.2, 0.05), true)
		for paw in 3:
			draw_line(on + Vector2(-46 + paw * 46, 40), on + Vector2(-56 + paw * 56, 82), Color(0.93, 0.55, 0.18), 20, true)


## A dark blue jumpsuit leg, up out of the picture from inside the shoe's
## collar: `foot` is where it ends, behind the shoe.
func _leg(x: float, foot: float, way: int) -> void:
	const TOP := -80.0
	var suit := Color(0.07, 0.13, 0.36)
	var shade := Color(0.04, 0.08, 0.24)
	var light := Color(0.13, 0.22, 0.50)
	# wide above, gathered in where it's tucked into the shoe
	var knee := foot - 110
	draw_colored_polygon(PackedVector2Array([Vector2(x - 66, TOP), Vector2(x + 66, TOP),
			Vector2(x + 62, knee), Vector2(x + 58, foot - 48), Vector2(x + 42, foot),
			Vector2(x - 42, foot), Vector2(x - 58, foot - 48), Vector2(x - 62, knee)]), suit)
	# the back of the leg is in shadow, the front catches the lamp
	draw_colored_polygon(PackedVector2Array([Vector2(x - 66 * way, TOP), Vector2(x - 34 * way, TOP),
			Vector2(x - 36 * way, knee), Vector2(x - 24 * way, foot), Vector2(x - 42 * way, foot),
			Vector2(x - 58 * way, foot - 48), Vector2(x - 62 * way, knee)]), shade)
	draw_line(Vector2(x + 50 * way, TOP), Vector2(x + 47 * way, knee), light, 9, true)
	# the side seam, and folds bunched up over the shoe
	draw_line(Vector2(x, TOP), Vector2(x, foot - 62), shade, 4, true)
	for k in 3:
		var y := foot - 66 + k * 19
		var wide := 50.0 - k * 5
		draw_polyline(PackedVector2Array([Vector2(x - wide, y - 5), Vector2(x - 8, y + 9), Vector2(x + wide, y - 2)]), shade, 6, true)
		draw_polyline(PackedVector2Array([Vector2(x - wide + 8, y + 3), Vector2(x - 4, y + 16), Vector2(x + wide - 6, y + 6)]), light, 3, true)


func _draw_goo(s: Dictionary) -> void:
	var age: float = t - s.since
	var ink := AMBER if s.gold else GOO
	var fade := clampf(4 - age, 0, 1)
	var big := 2.6 if s.big else 1.0
	var at: Vector2 = s.at + Vector2(0, 8)
	oval(at, Vector2(120, 22) * big * minf(age * 14, 1), Color(ink * 0.72, 0.85 * fade))
	if age > 0.04:       # what's left of it
		picture(_roach, at + Vector2(0, 6), 172 * big, false, 0, Vector2(1.25, 0.16),
				Color(1.1, 1.3, 0.8, fade) if not s.gold else Color(3, 2.2, 0.5, fade))
	for blob in s.blobs:
		if age < 0.9:
			draw_circle(at + blob[0] * age + Vector2(0, 1500 * age * age), blob[1] * (1 - age / 0.9), ink)


func _draw_mama() -> void:
	var s: float = t - _mama.since
	if _mama.stage == "won":
		return
	var squeeze := 0.16 * maxf(0, 1 - (t - _mama.changed) * 7) if _mama.stage == "hit" else 0.0
	var at := Vector2(960, FLOOR + 30 - 1000 * (1 - rise(0, 0.35)))
	if _mama.stage == "lost":     # and off she goes with the plate
		at.x += 2600 * maxf(0, t - _mama.changed - 0.5)
	var step := s * 22
	var angry: float = float(_mama.hits) / _mama.needed
	oval(at + Vector2(0, 0), Vector2(380, 38), Color(0, 0, 0, 0.4))
	picture(_roach, at + Vector2(8 * sin(step), 0), 560, false, 0.025 * sin(step),
			Vector2(1 + squeeze, 1 - squeeze - 0.22 * angry), Color(1.25 + angry, 1.25, 1.25 - 0.4 * angry))


# --- what it says -----------------------------------------------------------

func _top() -> void:
	draw_rect(Rect2(-60, -60, W + 120, 178), Color(0.05, 0.04, 0.07))
	draw_rect(Rect2(-60, 114, W + 120, 6), TEAL)
	words(_commas(_total), Vector2(960, 60), 88, CREAM)
	words("BITES LEFT %d" % _bites, Vector2(290, 60), 54, PINK if _bites < 2 else CREAM, MONO)
	words("STREAK %dX" % maxi(1, _streak), Vector2(1630, 60), 54, GOO if _streak > 1 else CREAM, MONO)


func _mama_says() -> void:
	if _mama.stage == "won" or not _over.is_empty():
		return
	if _mama.stage == "lost":
		words("SHE TOOK THE WHOLE THING", Vector2(960, 420), 80, PINK)
		return
	words("BIG MAMA!", Vector2(960, 350), 110, PINK, WIDE, 1500, 1 + 0.05 * sin(t * 14))
	# which boot is next, how many so far, how long is left
	var left := fmod(t, 0.3) < 0.15
	words("LEFT", Vector2(330, 480), 76, GOO if left else Color(0.35, 0.5, 0.3))
	words("RIGHT", Vector2(1590, 480), 76, Color(0.35, 0.5, 0.3) if left else GOO)
	draw_rect(Rect2(560, 960, 800, 44), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(566, 966, 788.0 * _mama.hits / _mama.needed, 32), GOO)
	draw_rect(Rect2(560, 1010, 800 * clampf(1 - (t - _mama.since) / 5.0, 0, 1), 12), PINK)


func _intro() -> void:
	draw_rect(Rect2(270, 330, 1380, 600), Color(0.05, 0.04, 0.07, 0.95))
	draw_rect(Rect2(270, 330, 1380, 600), TEAL, false, 8)
	words("THEY WANT YOUR SANDWICH", Vector2(960, 410), 74, AMBER, WIDE, 1300)
	words("LEFT FLIPPER", Vector2(600, 520), 54, GOO, WIDE, 560)
	words("LEFT BOOT", Vector2(600, 575), 54, CREAM)
	words("RIGHT FLIPPER", Vector2(1320, 520), 54, GOO, WIDE, 560)
	words("RIGHT BOOT", Vector2(1320, 575), 54, CREAM)
	picture(_roach, Vector2(600, 810), 160, false, 0.04 * sin(t * 18), Vector2.ONE, Color(1.5, 1.5, 1.5))
	words("STOMP THESE", Vector2(600, 872), 56, GOO, WIDE, 540)
	_cat(Vector2(1310, 810), -1, 0, 1, false)
	words("NOT THIS", Vector2(1320, 872), 56, PINK)


func _results() -> void:
	var s: float = t - _over.since
	var y := -700 * (1 - rise(_over.since, 0.3))
	draw_rect(Rect2(330, 300 + y, 1260, 640), Color(0.05, 0.04, 0.07, 0.97))
	draw_rect(Rect2(330, 300 + y, 1260, 640), GOO if _over.spotless else PINK, false, 8)
	words("SPOTLESS!" if _over.spotless else "CHECKOUT TIME", Vector2(960, 395 + y), 100, GOO if _over.spotless else PINK, WIDE, 1150)
	words("%d SQUASHED" % _over.squashed, Vector2(960, 515 + y), 60, CREAM, MONO)
	words("%d CAPS FOUND IN THE COUCH" % _over.caps, Vector2(960, 590 + y), 60, AMBER, MONO)
	var line := "ZERO STARS. BUGS."
	if _over.spotless:
		line = "SANDWICH SAVED  +100,000"
	words(line, Vector2(960, 665 + y), 60, CREAM, MONO)
	words(_commas(int(_over.total * clampf((s - 0.4) / 0.7, 0, 1))), Vector2(960, 775 + y), 130, AMBER)
	if s > 1.6 and fmod(t, 0.5) < 0.33:
		words("GET READY!", Vector2(960, 885 + y), 60, GOO)
