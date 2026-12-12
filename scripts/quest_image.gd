class_name QuestImage
extends FrameClipPlayer
## A quest's picture from images/quests, for the quest intro and HUD: the
## player variable holds its key ("fat_man"), which is either a picture
## (fat_man.png or .jpg) or a folder of numbered frames to animate
## (hack/frame_001.png, ...). Hidden when there's no picture for it, so a
## quest gets one just by adding its file.

const DIR := "res://images/quests/"

## The player variable with the picture's key.
@export var variable_name: String = "quest_image"


func _ready() -> void:
	MPF.game.connect("player_update", _on_player_update)
	_show(MPF.game.player.get(variable_name, ""))


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == variable_name:
		_show(value)


func _show(value: Variant) -> void:
	_frames = []
	_t = 0.0
	texture = null
	var key := str(value) if value != null else ""
	if key != "":
		_frames = _find(key)
	if not _frames.is_empty():
		texture = _frames[0]
	visible = texture != null


func _find(key: String) -> Array:
	for ext in ["png", "jpg"]:
		var path: String = DIR + key + "." + ext
		if ResourceLoader.exists(path):
			return [load(path)]
	if DirAccess.dir_exists_absolute(DIR + key):
		return _frames_for(DIR + key)
	return []
