extends Control
## Power armor status, top right on display 1 under the running perk
## (widgets/power_armor_status.tscn). Reads the hidden MPFVariable labels:
##   2X waiting:         POWER ARMOR: NEXT MODE 2X
##   doubling a mode:    POWER ARMOR: VATS 2X
## and hides itself otherwise. The armor's core left is shown on the
## dashboard's CORE gauge instead (scripts/core_gauge.gd).

@onready var _line: Label = $Line
@onready var _ready_var: Label = $ReadyVar
@onready var _boost_var: Label = $BoostVar


func _ready() -> void:
	for l in [_ready_var, _boost_var]:
		l.visible = false


func _process(_delta: float) -> void:
	var text := ""
	if _boost_var.text != "":
		text = "POWER ARMOR: %s 2X" % _boost_var.text
	elif _ready_var.text == "1":
		text = "POWER ARMOR: NEXT MODE 2X"
	_line.text = text
	_line.visible = text != ""
