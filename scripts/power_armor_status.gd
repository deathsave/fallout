extends Control
## Power armor status, top right on display 1 under the running perk
## (widgets/power_armor_status.tscn). Reads the hidden MPFVariable labels:
##   armor on:           POWER ARMOR  57%   (core left: 30 s is 100%)
##   2X waiting:         POWER ARMOR: NEXT MODE 2X
##   doubling a mode:    POWER ARMOR: VATS 2X
## and hides itself otherwise.

## a full fusion core: the armor's 30 seconds (modes/power_armor)
const FULL_CORE := 30.0

@onready var _line: Label = $Line
@onready var _time_var: Label = $TimeVar
@onready var _ready_var: Label = $ReadyVar
@onready var _boost_var: Label = $BoostVar


func _ready() -> void:
	for l in [_time_var, _ready_var, _boost_var]:
		l.visible = false


func _process(_delta: float) -> void:
	var text := ""
	if _time_var.text.is_valid_int() and int(_time_var.text) > 0:
		text = "POWER ARMOR  %d%%" % percent_left(int(_time_var.text))
	elif _boost_var.text != "":
		text = "POWER ARMOR: %s 2X" % _boost_var.text
	elif _ready_var.text == "1":
		text = "POWER ARMOR: NEXT MODE 2X"
	_line.text = text
	_line.visible = text != ""


## Seconds of armor left as a percentage of a full core, rounded up so
## the last second still reads 4%.
static func percent_left(seconds: int) -> int:
	return clampi(ceili(seconds * 100.0 / FULL_CORE), 0, 100)
