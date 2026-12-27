extends "res://scripts/whole_number_variable.gd"
## One player's line on the FINAL SCORES slide (slides/show_final_scores.tscn):
## "PLAYER n   1,234,550" from the machine variable playerN_score, which MPF
## sets as each game ends. Blank for a player who wasn't in the last game:
## MPF removes their variable, which GMC hears as null or "None".


func update_text(value) -> void:
	if value == null or (value is String and (value == "" or value == "None")):
		text = ""
		return
	super.update_text(value)
