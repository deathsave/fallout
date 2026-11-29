extends Control
## Slow sway and green radiation pulse, the same look random_clip_player.gd
## gives still images on display 2's mutation multiball slide.

var _t: float = 0.0

func _process(delta: float) -> void:
	_t += delta
	pivot_offset = size / 2.0
	rotation = sin(_t * 1.3) * 0.05
	var glow := 0.5 + 0.5 * sin(_t * 4.0)
	modulate = Color(1.0 - 0.25 * glow, 1.0, 1.0 - 0.25 * glow)
