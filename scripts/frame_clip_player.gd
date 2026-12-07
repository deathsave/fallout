class_name FrameClipPlayer
extends TextureRect
## Plays a folder of numbered frames (frame_001.png, ...) as an animation.
## Frames are loaded in name order; set fps to the source clip's rate.
##
## Loading a long clip's frames takes a moment (48 frames: over a second
## on the cabinet), so a scene shown ahead of time can call
## FrameClipPlayer.preload_frames(dir) to load them in the background.
## They're kept in a cache shared by every player, and a clip whose
## frames are already loaded starts at once.

## Folder holding the frames.
@export_dir var frames_dir: String
@export var fps: float = 12.0
## Start over at the end; otherwise hold the last frame.
@export var loop: bool = true

const EXTS := ["png", "jpg", "jpeg", "webp"]

## frames_dir -> Array of the frames' paths, while loading in the background
static var _pending := {}
## frames_dir -> Array[Texture2D], once loaded
static var _cache := {}

var _frames: Array = []
var _t: float = 0.0


## Start loading a folder's frames in the background (once).
static func preload_frames(dir: String) -> void:
	if _cache.has(dir) or _pending.has(dir):
		return
	var paths := _frame_paths(dir)
	for p in paths:
		ResourceLoader.load_threaded_request(p)
	_pending[dir] = paths


static func _frames_for(dir: String) -> Array:
	if _cache.has(dir):
		return _cache[dir]
	var frames := []
	if _pending.has(dir):
		for p in _pending[dir]:
			frames.append(ResourceLoader.load_threaded_get(p))
		_pending.erase(dir)
	else:
		for p in _frame_paths(dir):
			frames.append(load(p))
	_cache[dir] = frames
	return frames


static func _frame_paths(dir: String) -> Array:
	# list_directory sees through the .import/.remap files in an export
	var names := Array(ResourceLoader.list_directory(dir))
	names.sort()
	var paths := []
	for f in names:
		if f.get_extension().to_lower() in EXTS:
			paths.append(dir.path_join(f))
	return paths


func _ready() -> void:
	_frames = _frames_for(frames_dir)
	if _frames.is_empty():
		push_warning("frame_clip_player: no frames in %s" % frames_dir)
		return
	texture = _frames[0]


func _process(delta: float) -> void:
	if _frames.is_empty():
		return
	_t += delta
	var i := int(_t * fps)
	i = i % _frames.size() if loop else mini(i, _frames.size() - 1)
	texture = _frames[i]
