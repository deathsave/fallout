extends Control
## The CORE gauge on the power armor dashboard (slides/base_slide, a child
## of FalloutUi, so it shows and hides with the dashboard). It follows the
## fusion core: the armor's seconds left (armor_time, from
## modes/power_armor) out of a full 30-second core.
##
##   needle: 0 on the left, 50 at the top, 100 on the right. It sweeps
##           down smoothly between the timer's once-a-second ticks, and
##           swings back up when a right ramp tops the core up.
##   tubes:  the core left in %, two digits, so a full core reads 99;
##           00 with the armor off.
##   low:    under 10 seconds left the whole dial flashes red, and the
##           digits turn red with it.
##
## The needle and the 05 painted into the dashboard image are covered or
## removed so these can move.

const FULL_CORE := 30.0
## the dial's centre and the needle, in dashboard pixels
const CENTER := Vector2(1431, 961)
const LENGTH := 57.0
const TAIL := 9.0
const RED := Color(1.0, 0.36, 0.12)
const CAP := Color(0.12, 0.1, 0.09)
## the two number tubes (left, right), in dashboard pixels
const TUBES := [Rect2(1409, 978, 19, 29), Rect2(1433, 978, 19, 29)]
const GLASS := Color(0.22, 0.05, 0.02)
const GLOW := Color(1.0, 0.35, 0.05, 0.35)
const DIGIT := Color(1.0, 0.78, 0.45)
const DIGIT_SIZE := 30
## the dial face (for the low-core flash), and the flash
const FACE_CENTER := Vector2(1432, 963)
const FACE_RADIUS := 67.0
const LOW_SECONDS := 10.0
const FLASH := Color(1.0, 0.05, 0.02, 0.45)
const FLASH_HZ := 3.0
const LOW_DIGIT := Color(1.0, 0.25, 0.15)

var _font: Font = preload("res://fonts/ShareTechMono-Regular.ttf")
## armor_time as last reported, and seconds since it changed
var _reported := 0.0
var _since := 0.0
## seconds the gauge shows now
var _shown := 0.0
var _clock := 0.0


func _process(delta: float) -> void:
	_clock += delta
	var t := float(MPF.game.player.get("armor_time", 0))
	if t != _reported:
		_reported = t
		_since = 0.0
	else:
		_since += delta
	# between ticks, keep counting down (never more than the tick's second)
	var target := 0.0
	if _reported > 0.0:
		target = maxf(_reported - minf(_since, 1.0), 0.0)
	if target > _shown:
		_shown = move_toward(_shown, target, 25.0 * delta)   # topped up: swing
	else:
		_shown = move_toward(_shown, target, maxf(1.5, (_shown - target) * 6.0) * delta)
	queue_redraw()


## The core left in %, for the tubes: rounded up (the last moment still
## reads 01), and a full core reads 99, all two digits can show.
static func percent_shown(seconds: float) -> int:
	return clampi(ceili(seconds * 100.0 / FULL_CORE - 0.0001), 0, 99)


func _draw() -> void:
	# low core: the dial flashes red, FLASH_HZ times a second
	var low := _reported > 0.0 and _shown < LOW_SECONDS
	var flash_on := low and fmod(_clock * FLASH_HZ, 1.0) < 0.5
	if flash_on:
		draw_circle(FACE_CENTER, FACE_RADIUS, FLASH)
	# needle
	var f := clampf(_shown / FULL_CORE, 0.0, 1.0)
	var a := PI + f * PI            # left (0%) over the top to right (100%)
	var dir := Vector2(cos(a), sin(a))
	draw_line(CENTER - dir * TAIL, CENTER + dir * LENGTH, Color(0, 0, 0, 0.5), 7.0, true)
	draw_line(CENTER - dir * TAIL, CENTER + dir * LENGTH, RED, 4.0, true)
	draw_circle(CENTER, 7.0, CAP)
	draw_circle(CENTER, 3.5, RED)
	# number tubes
	var digits := "%02d" % percent_shown(_shown)
	for i in 2:
		var r: Rect2 = TUBES[i]
		draw_rect(r, GLASS)
		var base := Vector2(r.position.x, r.position.y + r.size.y - 4.0)
		for o in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
			draw_string(_font, base + o, digits[i], HORIZONTAL_ALIGNMENT_CENTER,
				r.size.x, DIGIT_SIZE, GLOW)
		draw_string(_font, base, digits[i], HORIZONTAL_ALIGNMENT_CENTER,
			r.size.x, DIGIT_SIZE, LOW_DIGIT if flash_on else DIGIT)
