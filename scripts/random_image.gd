extends TextureRect
## Shows one image from a folder, picked at random (never the same one twice
## in a row), popping up from below with a little bounce, then bobbing.

## Folder holding the images.
@export_dir var image_dir: String
## pick this file by name instead (for previews); empty = random
@export var force: String = ""

static var _last: Dictionary = {}     # folder -> last file shown

var _t: float = 0.0
var _home: Vector2


func _ready() -> void:
	var files: Array[String] = []
	# list_directory sees through the .import/.remap files in an export
	for f in ResourceLoader.list_directory(image_dir):
		if f.get_extension().to_lower() in ["png", "jpg", "jpeg", "webp"]:
			files.append(f)
	if files.is_empty():
		push_warning("random_image: no images in %s" % image_dir)
		return
	var pick := force if force in files else files.pick_random() as String
	while force == "" and files.size() > 1 and pick == _last.get(image_dir, ""):
		pick = files.pick_random()
	_last[image_dir] = pick
	texture = load(image_dir.path_join(pick))
	_home = position
	pivot_offset = Vector2(size.x / 2.0, size.y)
	modulate.a = 0.0


func _process(delta: float) -> void:
	if texture == null:
		return
	_t += delta
	var k := clampf(_t / 0.4, 0.0, 1.0)
	modulate.a = clampf(_t / 0.12, 0.0, 1.0)
	position = _home + Vector2(0, (1.0 - _ease_out_back(k)) * 500.0)
	if _t > 0.4:
		rotation = sin((_t - 0.4) * 6.0) * 0.05
		scale = Vector2.ONE * (1.0 + 0.03 * absf(sin((_t - 0.4) * 6.0)))


func _ease_out_back(x: float) -> float:
	var c := 1.70158
	return 1.0 + (c + 1.0) * pow(x - 1.0, 3) + c * pow(x - 1.0, 2)
