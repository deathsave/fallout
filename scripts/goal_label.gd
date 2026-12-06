extends Label
## Progress toward a goal that can change, e.g. "2/5" ramps to Radstorm,
## or "2/3" while Percepti-Bobble lowers the goal. Reads two current-player
## variables (count_var, goal_var) and fills them into template, which
## takes two "%s": count, then goal.

@export var count_var: String
@export var goal_var: String
@export var template: String = "%s/%s"
## shown before the player has the goal variable (no game yet)
@export var default_goal: int = 0


func _ready() -> void:
	MPF.game.connect("player_update", _on_player_update)
	_refresh()


func _on_player_update(var_name: String, _value: Variant) -> void:
	if var_name == count_var or var_name == goal_var:
		_refresh()


func _refresh() -> void:
	var count = MPF.game.player.get(count_var, 0)
	var goal = MPF.game.player.get(goal_var, default_goal)
	text = template % [count, goal]
