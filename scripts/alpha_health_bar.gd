extends Control
## The Deathclaw Alpha's health on its HUD (widgets/deathclaw_hud.tscn): one
## segment per HP (alpha_hp_max), lit red while it has that HP left
## (alpha_hp). The last segment lost flashes white for a moment.
##
## Also shows `window_label` (seconds left to hit a ramp) only while the
## armor is cracked (alpha_cracked), flashing.

@export var window_label: CanvasItem
@export var gap: float = 10.0
@export var full_color: Color = Color(0.9, 0.05, 0.0)
@export var empty_color: Color = Color(0.18, 0.02, 0.0, 0.85)
@export var edge_color: Color = Color(0, 0, 0, 1)

var _hp: int = 0
var _max: int = 0
var _hit_flash: float = 0.0
var _t: float = 0.0


func _ready() -> void:
	MPF.game.connect("player_update", _on_player_update)
	_hp = int(MPF.game.player.get("alpha_hp", 0))
	_max = int(MPF.game.player.get("alpha_hp_max", 0))
	_update_window()


func _on_player_update(var_name: String, value: Variant) -> void:
	match var_name:
		"alpha_hp":
			if int(value) < _hp:
				_hit_flash = 0.6
			_hp = int(value)
			queue_redraw()
		"alpha_hp_max":
			_max = int(value)
			queue_redraw()
		"alpha_cracked":
			_update_window()


func _update_window() -> void:
	if window_label:
		window_label.visible = int(MPF.game.player.get("alpha_cracked", 0)) == 1


func _process(delta: float) -> void:
	_t += delta
	if _hit_flash > 0.0:
		_hit_flash = maxf(_hit_flash - delta, 0.0)
		queue_redraw()
	if window_label and window_label.visible:
		window_label.modulate.a = 0.55 + 0.45 * absf(sin(_t * 9.0))


func _draw() -> void:
	if _max <= 0:
		return
	var w := (size.x - gap * (_max - 1)) / _max
	for i in _max:
		var r := Rect2(i * (w + gap), 0, w, size.y)
		var col := full_color if i < _hp else empty_color
		if i == _hp and _hit_flash > 0.0:
			col = empty_color.lerp(Color.WHITE, _hit_flash / 0.6)
		draw_rect(r, col)
		draw_rect(r, edge_color, false, 3.0)
