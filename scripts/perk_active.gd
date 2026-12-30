extends Control
## The running perks, top right on display 1 (widgets/perk_active.tscn).
## Reads the hidden MPFVariable labels (perk_name, perk_desc, perk_time,
## perk_bobble) and hides what isn't running.
##
##   y 18   timed perk name, then what it does and the seconds left
##   y 124  (power armor's line, widgets/power_armor_status.tscn)
##   y 174  PERCEPTI-BOBBLE, or at y 18 when no timed perk runs
##   y 232  the perk cards, as big as on the roulette: the timed perk's in
##          the corner, Percepti-Bobble's just left of it (or in the
##          corner on its own)
##
## The cards reach into the middle, so widget_layout.gd clears show_cards
## while a mode HUD is there. Percepti-Bobble's name goes with its card if a
## timed perk is up too.

const BOBBLE := "PERCEPTI-BOBBLE"
const BOBBLE_ROW_Y := 174.0    # under the timed perk and power armor
const BOBBLE_TOP_Y := 18.0     # no timed perk
const CARD_RIGHT := 1890.0
const CARD_GAP := 16.0

var show_cards := true

@onready var _name: Label = $Name
@onready var _info: Label = $Info
@onready var _icon: TextureRect = $Icon
@onready var _name_var: Label = $NameVar
@onready var _desc_var: Label = $DescVar
@onready var _time_var: Label = $TimeVar
@onready var _bobble_name: Label = $BobbleName
@onready var _bobble_icon: TextureRect = $BobbleIcon
@onready var _bobble_var: Label = $BobbleVar


func _ready() -> void:
	for l in [_name_var, _desc_var, _time_var, _bobble_var]:
		l.visible = false
	_bobble_icon.texture = PerkImages.for_perk(BOBBLE)


func _process(_delta: float) -> void:
	_update_timed()
	_update_bobble()


func _update_timed() -> void:
	var perk := _name_var.text
	_name.visible = perk != ""
	_info.visible = perk != ""
	_icon.visible = perk != "" and show_cards
	if perk == "":
		return
	_name.text = perk
	_info.text = "%s  %ss" % [_desc_var.text, _time_var.text]
	_icon.texture = PerkImages.for_perk(perk)


func _update_bobble() -> void:
	var on := _bobble_var.text == "1"
	_bobble_name.visible = on and (show_cards or not _name.visible)
	_bobble_icon.visible = on and show_cards
	if not on:
		return
	_bobble_name.position.y = BOBBLE_ROW_Y if _name.visible else BOBBLE_TOP_Y
	var right := CARD_RIGHT
	if _icon.visible and _icon.texture:
		right = _icon.position.x - CARD_GAP
	_bobble_icon.position.x = right - _bobble_icon.size.x
