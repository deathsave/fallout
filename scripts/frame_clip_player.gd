extends TextureRect
## Plays a folder of numbered frames (frame_001.png, ...) as an animation.
## Frames are loaded in name order; set fps to the source clip's rate.

## Folder holding the frames.
@export_dir var frames_dir: String
@export var fps: float = 12.0
## Start over at the end; otherwise hold the last frame.
@export var loop: bool = true

var _frames: Array[Texture2D] = []
var _t: float = 0.0


func _ready() -> void:
	# list_directory sees through the .import/.remap files in an export
	var names := Array(ResourceLoader.list_directory(frames_dir))
	names.sort()
	for f in names:
		if f.get_extension().to_lower() in ["png", "jpg", "jpeg", "webp"]:
			_frames.append(load(frames_dir.path_join(f)))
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
