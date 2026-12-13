extends Node
# Temporary preview: the Nuke node from the base slide, shown on its own.
func _ready():
	get_window().size = Vector2i(1280, 720)
	get_window().content_scale_size = Vector2i(1920, 1080)
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	get_window().title = "nuke preview"
	var slide = load("res://slides/base_slide.tscn").instantiate()
	var nuke = slide.get_node("Nuke")
	slide.remove_child(nuke)
	nuke.owner = null
	slide.free()
	nuke.visible = true
	add_child(nuke)
