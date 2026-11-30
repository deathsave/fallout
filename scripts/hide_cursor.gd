extends Node
## Hides the mouse cursor on the Linux cabinet (both displays).
##
## The dev Mac keeps its cursor so the GMC windows stay easy to work with.

func _ready() -> void:
	if OS.get_name() == "Linux":
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
