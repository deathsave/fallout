extends MPFVariable
## An MPFVariable that never shows a decimal point: MPF can send a number
## as a float (2.0, 500.0), and GMC prints floats under 1,000 as-is. This
## rounds them to whole numbers first; text and whole numbers are untouched.


func update_text(value) -> void:
	if value is float:
		value = roundi(value)
	super.update_text(value)
