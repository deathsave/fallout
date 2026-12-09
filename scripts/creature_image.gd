extends TextureRect
## The hunted creature's picture on the Creature Hunt HUD: loads
## images/creatures/<name>.png for the current player's hunt_creature
## ("MOLE RAT" -> mole_rat.png). Hidden when there's no picture for it,
## so a creature gets one just by adding its file.

const DIR := "res://images/creatures/%s.png"


func _ready() -> void:
	MPF.game.connect("player_update", _on_player_update)
	_show(MPF.game.player.get("hunt_creature", ""))


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == "hunt_creature":
		_show(value)


func _show(creature: Variant) -> void:
	var path := DIR % str(creature).to_lower().replace(" ", "_")
	if str(creature) != "" and ResourceLoader.exists(path):
		texture = load(path)
		show()
	else:
		texture = null
		hide()
