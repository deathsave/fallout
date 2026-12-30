extends Control
## The Radstorm sky (widgets/radstorm_hud.tscn): green storm clouds and rain
## (shaders/radstorm_sky.gdshader on the Sky child) plus lightning strikes
## every few seconds.
##
## Widgets draw over the whole slide, dashboard frame included, so this
## moves itself just behind the slide's dashboard node (`dashboard_node`):
## above the background image, below the frame and the countdown. It still
## goes away with its widget.

## The slide node to sit just behind (base_slide's dashboard frame)
@export var dashboard_node: String = "FalloutUi"
## Seconds between lightning strikes (random in this range)
@export var strike_gap := Vector2(1.2, 3.5)

const BOLT_CORE := Color(0.9, 1.0, 0.75, 1.0)
const BOLT_GLOW := Color(0.6, 1.0, 0.3, 0.45)

@onready var _sky: ColorRect = $Sky
var _next_strike := 0.6


func _ready() -> void:
	var widget := get_parent()
	# go with the widget, wherever this ends up
	widget.tree_exiting.connect(queue_free)
	# and hide with it, when the layout shows something else
	widget.visibility_changed.connect(func(): visible = widget.visible)
	_move_behind_dashboard.call_deferred()


func _move_behind_dashboard() -> void:
	var slide := get_parent()
	while slide and not slide is MPFSlide:
		slide = slide.get_parent()
	if not slide:
		return
	var dashboard := slide.get_node_or_null(dashboard_node)
	if not dashboard:
		return
	reparent(slide, false)
	slide.move_child(self, dashboard.get_index())
	position = Vector2.ZERO
	size = Vector2(1920, 1080)


func _process(delta: float) -> void:
	_next_strike -= delta
	if _next_strike <= 0.0:
		_strike()
		_next_strike = randf_range(strike_gap.x, strike_gap.y)


func _strike() -> void:
	# the sky flashes twice, quickly
	var mat := _sky.material as ShaderMaterial
	var t := create_tween()
	t.tween_method(func(v): mat.set_shader_parameter("flash", v), 0.0, 1.0, 0.04)
	t.tween_method(func(v): mat.set_shader_parameter("flash", v), 1.0, 0.2, 0.08)
	t.tween_method(func(v): mat.set_shader_parameter("flash", v), 0.2, 0.8, 0.04)
	t.tween_method(func(v): mat.set_shader_parameter("flash", v), 0.8, 0.0, 0.35)

	# a jagged bolt from the top of the sky, with a branch
	var start := Vector2(randf_range(150, 1770), -10)
	var points := _bolt_points(start, randf_range(420, 640))
	var bolt := Node2D.new()
	add_child(bolt)
	_add_line(bolt, points, 26.0, BOLT_GLOW)
	_add_line(bolt, points, 7.0, BOLT_CORE)
	var from := points[points.size() / 2]
	var branch := _bolt_points(from, from.y + randf_range(120, 220), sign(randf() - 0.5) * 55.0)
	_add_line(bolt, branch, 16.0, BOLT_GLOW)
	_add_line(bolt, branch, 4.0, BOLT_CORE)

	var fade := create_tween()
	fade.tween_interval(0.12)
	fade.tween_property(bolt, "modulate:a", 0.0, 0.25)
	fade.tween_callback(bolt.queue_free)


func _bolt_points(start: Vector2, bottom: float, drift := 0.0) -> PackedVector2Array:
	var pts := PackedVector2Array([start])
	var p := start
	while p.y < bottom:
		p += Vector2(randf_range(-45, 45) + drift * 0.5, randf_range(25, 60))
		pts.append(p)
	return pts


func _add_line(parent: Node, points: PackedVector2Array, width: float, color: Color) -> void:
	var line := Line2D.new()
	line.points = points
	line.width = width
	line.default_color = color
	line.joint_mode = Line2D.LINE_JOINT_ROUND
	line.begin_cap_mode = Line2D.LINE_CAP_ROUND
	line.end_cap_mode = Line2D.LINE_CAP_ROUND
	parent.add_child(line)
