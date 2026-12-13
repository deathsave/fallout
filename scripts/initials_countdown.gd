extends Label
## Time left to enter initials, on the high score slide (slides/high_score.tscn).
## The slide is made afresh for each player who's asked, so this counts down
## from `seconds` from the moment it appears. MPF gives up waiting at the
## same time: keep `seconds` equal to enter_initials_timeout in
## modes/high_score/config/high_score.yaml (tests/test_high_score_timer.py
## checks they match). The last 10 seconds turn red and pulse.

@export var seconds: int = 120
@export var normal_color: Color = Color(0.2, 1, 0.2, 1)
@export var warning_color: Color = Color(1, 0.3, 0.2, 1)

var _left: float


func _ready() -> void:
	_left = seconds
	_show()


func _process(delta: float) -> void:
	_left = maxf(_left - delta, 0.0)
	_show()


func _show() -> void:
	var whole := int(ceil(_left))
	text = "%d:%02d" % [whole / 60, whole % 60]
	if whole <= 10:
		add_theme_color_override("font_color", warning_color)
		modulate.a = 0.6 + 0.4 * (0.5 + 0.5 * sin(Time.get_ticks_msec() / 80.0))
	else:
		add_theme_color_override("font_color", normal_color)
		modulate.a = 1.0
