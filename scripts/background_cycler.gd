extends Control
## Display 1's regular-play background (slides/base_slide.tscn): every
## image in image_dir whose name starts with "bg" (images/bg1.jpg,
## images/bg2.jpg, ...), shown in name order, crossfading to the next one
## every `hold` seconds. Two full-screen TextureRects take turns: the new
## one fades in on top of the old one, which then drops out.
##
## Every ball starts on a random image (never the one last on show) and
## cycles on from there: modes/base makes a new base_slide for each ball, so
## it's picked as the slide opens.
##
## Only the image on show is loaded as the slide opens; the next one loads
## in the background while it's up. Loaded images are kept (static too), so
## opening the slide for a new ball doesn't stall on them.
##
## Hidden while the power armor dashboard is up (scripts/base_dashboard.gd
## sets `visible`); the animated Nuke (same slide) takes its place.

## Folder holding the background images.
@export_dir var image_dir: String = "res://images"
## Only files whose names start with this.
@export var prefix: String = "bg"
## Seconds from one image to the next, its fade in included.
@export var hold: float = 5.0
## Seconds the crossfade takes.
@export var fade: float = 1.0

static var _last: int = -1            # the image last on show, on any ball

var _index: int = 0
var _shown_at_ms: int = 0             # when _index came up

static var _loaded: Dictionary = {}   # path -> Texture2D

var _paths: Array[String] = []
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
		_paths.append(image_dir.path_join(f))
	if _paths.is_empty():
		push_warning("background_cycler: no %s* images in %s" % [prefix, image_dir])
		return
	_back = _make_layer()
	_front = _make_layer()

	# a random image; with one already seen, any of the others
	if _last < 0 or _paths.size() < 2:
		_index = randi() % _paths.size()
	else:
		_index = (_last + 1 + randi() % (_paths.size() - 1)) % _paths.size()
	_last = _index
	_shown_at_ms = Time.get_ticks_msec()
	_front.texture = _texture(_index)
	_preload_next()
	_front.modulate.a = 1.0
	_back.modulate.a = 0.0


## The image at index i: kept, finished loading in the background, or
## loaded now.
func _texture(i: int) -> Texture2D:
	var path := _paths[i]
	if not _loaded.has(path):
		if ResourceLoader.load_threaded_get_status(path) \
				== ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			_loaded[path] = load(path)
		else:
			_loaded[path] = ResourceLoader.load_threaded_get(path)
	return _loaded[path]


func _preload_next() -> void:
	var path := _paths[(_index + 1) % _paths.size()]
	if not _loaded.has(path):
		ResourceLoader.load_threaded_request(path)


func _make_layer() -> TextureRect:
	var r := TextureRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _process(_delta: float) -> void:
	if _paths.size() < 2:
		return
	if Time.get_ticks_msec() - _shown_at_ms >= int(hold * 1000.0):
		_advance()


func _advance() -> void:
	_index = (_index + 1) % _paths.size()
	_last = _index
	_shown_at_ms = Time.get_ticks_msec()
	# the old front becomes the back; the new image fades in over it
	var old := _front
	_front = _back
	_back = old
	move_child(_front, -1)
	_front.texture = _texture(_index)
	_preload_next()
	_front.modulate.a = 0.0
	if _tween:
		_tween.kill()
	# the old image stays solid underneath (no dip toward black halfway)
	# and drops out once the new one has fully covered it
	_back.modulate.a = 1.0
	_tween = create_tween()
	_tween.tween_property(_front, "modulate:a", 1.0, fade)
	_tween.tween_callback(func(): _back.modulate.a = 0.0)
