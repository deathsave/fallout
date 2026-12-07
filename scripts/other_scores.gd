extends Control
## The other players' scores, left side of display 1 under PLAYER / BALL
## (widgets/other_scores.tscn), in multiplayer games. The player whose
## ball it is is left out (their score is the big one at the top), and the
## rest stack up with no gaps: on player 2's ball, P1 then P3.
##
## Each row is a Control holding a GMC MPFVariable label for that player's
## score. GMC shows and hides the labels itself as players join, so this
## script hides and moves the rows, not the labels.

const TOP := 196.0
const ROW_HEIGHT := 50.0

@onready var _rows: Array[Control] = [$Row1, $Row2, $Row3, $Row4]


func _process(_delta: float) -> void:
	var current: int = MPF.game.player.get("number", 0)
	var players: int = MPF.game.num_players
	var y := TOP
	for i in _rows.size():
		var row := _rows[i]
		var n := i + 1
		row.visible = players >= 2 and n <= players and n != current
		if row.visible:
			row.position.y = y
			y += ROW_HEIGHT
