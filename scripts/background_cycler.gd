extends Control
## Display 1's regular-play background (slides/base_slide.tscn): every
## image in image_dir whose name starts with "bg" (images/bg1.jpg,
## images/bg2.jpeg, ...), shown in name order, crossfading to the next one
## every `hold` seconds. Two full-screen TextureRects take turns: the new
## one fades in on top of the old one, which then drops out.
##
## The place in the cycle is kept across slides (static), so a new ball or
## a mode slide coming and going picks up where it left off instead of
## starting over at bg1.
##
## Hidden while the power armor dashboard is up (scripts/base_dashboard.gd
## sets `visible`). The Nuke image (same slide) is for special conditions.

## Folder holding the background images.
@export_dir var image_dir: String = "res://images"
## Only files whose names start with this.
@export var prefix: String = "bg"
## Seconds each image stays up before the next fades in.
@export var hold: float = 30.0
## Seconds the crossfade takes.
@export var fade: float = 2.0

static var _index: int = 0
static var _shown_at_ms: int = -1     # when _index came up

var _textures: Array[Texture2D] = []
var _front: TextureRect
var _back: TextureRect
var _tween: Tween


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var files: Array[String] = []
	# list_directory sees through the .import/.remap files in an export
	for f in ResourceLoader.list_directory(image_dir):
		if f.begins_with(prefix) \
				and f.get_extension().to_lower() in ["png", "jpg", "jpeg", "webp"]:
			files.append(f)
	files.sort_custom(func(a, b): return a.naturalnocasecmp_to(b) < 0)
	for f in files:
		_textures.append(load(image_dir.path_join(f)))
	if _textures.is_empty():
		push_warning("background_cycler: no %s* images in %s" % [prefix, image_dir])
		return
	_back = _make_layer()
	_front = _make_layer()

	var now := Time.get_ticks_msec()
	if _shown_at_ms < 0:
		_shown_at_ms = now
	# skip ahead past any images whose time ran out while this slide was gone
	var hold_ms := int(hold * 1000.0)
	var steps := (now - _shown_at_ms) / hold_ms
	if steps > 0:
		_index = (_index + steps) % _textures.size()
		_shown_at_ms += steps * hold_ms
	_index %= _textures.size()
	_front.texture = _textures[_index]
	_front.modulate.a = 1.0
	_back.modulate.a = 0.0


func _make_layer() -> TextureRect:
	var r := TextureRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _process(_delta: float) -> void:
	if _textures.size() < 2:
		return
	if Time.get_ticks_msec() - _shown_at_ms >= int(hold * 1000.0):
		_advance()


func _advance() -> void:
	_index = (_index + 1) % _textures.size()
	_shown_at_ms = Time.get_ticks_msec()
	# the old front becomes the back; the new image fades in over it
	var old := _front
	_front = _back
	_back = old
	move_child(_front, -1)
	_front.texture = _textures[_index]
	_front.modulate.a = 0.0
	if _tween:
		_tween.kill()
	# the old image stays solid underneath (no dip toward black halfway)
	# and drops out once the new one has fully covered it
	_back.modulate.a = 1.0
	_tween = create_tween()
	_tween.tween_property(_front, "modulate:a", 1.0, fade)
	_tween.tween_callback(func(): _back.modulate.a = 0.0)
