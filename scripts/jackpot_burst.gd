extends Control
## JACKPOT! burst: the title slams in from huge, the screen flashes, the
## title shakes and strobes yellow/green, and the amount rises in under it.
## The widget_player's expire takes it away again.

@onready var _flash: ColorRect = $Flash
@onready var _title: Label = $Title
@onready var _amount: Label = $Amount

const YELLOW := Color(1, 1, 0, 1)
const GREEN := Color(0.2, 1, 0.2, 1)

var _t: float = 0.0
var _title_home: Vector2


func _ready() -> void:
	_title_home = _title.position
	_title.pivot_offset = _title.size / 2.0
	_title.scale = Vector2(4, 4)
	_title.modulate.a = 0.0
	_amount.modulate.a = 0.0
	_amount.position.y += 80.0
	_flash.modulate.a = 0.0

	var t := create_tween().set_parallel(true)
	# white flash
	t.tween_property(_flash, "modulate:a", 0.85, 0.05)
	t.tween_property(_flash, "modulate:a", 0.0, 0.25).set_delay(0.05)
	# title slams in with a little overshoot
	t.tween_property(_title, "modulate:a", 1.0, 0.08)
	t.tween_property(_title, "scale", Vector2.ONE, 0.2) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	# the amount rises in with it: most bursts are only up for a second, so
	# everything is readable by 0.3
	t.tween_property(_amount, "modulate:a", 1.0, 0.15).set_delay(0.12)
	t.tween_property(_amount, "position:y", _amount.position.y - 80.0, 0.18) \
		.set_delay(0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _process(delta: float) -> void:
	_t += delta
	# strobe yellow/green
	var c := YELLOW if int(_t * 10.0) % 2 == 0 else GREEN
	_title.add_theme_color_override("font_color", c)
	# shake, dying off by 0.4 seconds
	var shake := maxf(0.0, 1.0 - _t / 0.4) * 18.0
	_title.position = _title_home + Vector2(randf_range(-shake, shake), randf_range(-shake, shake))
	# then a gentle pulse
	if _t > 0.4:
		var s := 1.0 + 0.05 * sin(_t * 9.0)
		_title.scale = Vector2(s, s)
