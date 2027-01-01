extends Control
## The companion menu on display 1 (widgets/companion_menu.tscn), before each
## player's first ball: one companion at a time, in blue for GOOD or red for
## EVIL, with what that side pays. The flippers change the companion_pick*
## player variables and plunging closes the menu (modes/companions).

const SIDES := {
	"GOOD": {
		"text": Color(0.55, 0.85, 1, 1), "edge": Color(0.45, 0.8, 1, 1),
		"back": Color(0.05, 0.2, 0.35, 1),
		"pays": "QUESTS AND VAULT EVACUATION +50%\n+10 CAPS FOR EVERY QUEST WON\nVENDING MACHINE 20% OFF",
	},
	"EVIL": {
		"text": Color(1, 0.35, 0.25, 1), "edge": Color(1, 0.3, 0.2, 1),
		"back": Color(0.35, 0.03, 0.03, 1),
		"pays": "V.A.T.S., HUNTS AND THE ALPHA +50%\n+10 CAPS FOR EVERY KILL\nROB THE VENDING MACHINE",
	},
}
const ARROW_KICK := 14.0

var _t := 0.0

@onready var _side: Label = $Card/Side


func _ready() -> void:
	MPF.game.connect("player_update", _on_player_update)
	show_side(MPF.game.player.get("companion_pick_side", ""))


func _process(delta: float) -> void:
	_t += delta
	var kick := ARROW_KICK * absf(sin(_t * 3.0))
	$Left.position.x = 150 - kick
	$Right.position.x = 1650 + kick


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == "companion_pick_side":
		show_side(value)


func show_side(side: Variant) -> void:
	if not SIDES.has(side):
		return
	var look: Dictionary = SIDES[side]
	$Card/Back.color = look.back
	$Card/Edge.border_color = look.edge
	$Card/PictureEdge.border_color = look.edge
	_side.text = side
	_side.add_theme_color_override("font_color", look.text)
	$Card/Pays.text = look.pays
