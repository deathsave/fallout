extends MPFVariable
## An MPFVariable that never shows a decimal point: MPF can send a number
## as a float (2.0, 500.0), and GMC prints floats under 1,000 as-is. This
## rounds them to whole numbers first; text and whole numbers are untouched.
##
## Use it for every label that shows an event argument (variable_type 1):
## those arrive as JSON, and Godot reads every number in JSON as a float,
## so a count of 1 would show as "1.0". Player variables keep their type.


func update_text(value) -> void:
	if value is float:
		value = roundi(value)
	super.update_text(value)
