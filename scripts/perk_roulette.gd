extends Control
## Perk roulette (widgets/perk_roulette.tscn): the perk names flicker past,
## slowing down, then land on the perk MPF picked (the hidden PerkVar /
## DescVar labels, perk_spun / perk_spun_desc) with a little pop. Each perk's
## picture (images/perks, see PerkImages) flips along with its name.

const PERKS := ["BLOODY MESS", "FORTUNE FINDER", "RADIATION POWER", "IRONCLAD",
		"MYSTERIOUS STRANGER", "PERCEPTI-BOBBLE"]
const SPIN_TIME := 1.4

@onready var _name: Label = $Name
@onready var _desc: Label = $Desc
@onready var _icon: TextureRect = $Icon
@onready var _perk_var: Label = $PerkVar
@onready var _desc_var: Label = $DescVar

var _t := 0.0
var _next_flip := 0.0
var _i := 0
var _landed := false


func _ready() -> void:
	_perk_var.visible = false
	_desc_var.visible = false
	_desc.modulate.a = 0.0
	_i = randi() % PERKS.size()
	_show(PERKS[_i])
	_name.pivot_offset = _name.size / 2.0
	_icon.pivot_offset = _icon.size / 2.0


func _process(delta: float) -> void:
	if _landed:
		return
	_t += delta
	if _t >= SPIN_TIME:
		_land()
		return
	_next_flip -= delta
	if _next_flip <= 0.0:
		_i = (_i + 1) % PERKS.size()
		_show(PERKS[_i])
		# flips slow down from 20 a second to about 4
		_next_flip = lerpf(0.05, 0.25, _t / SPIN_TIME)


func _land() -> void:
	_landed = true
	if _perk_var.text != "":
		_show(_perk_var.text)
	_desc.text = _desc_var.text
	var t := create_tween().set_parallel(true)
	for node in [_name, _icon]:
		node.scale = Vector2(1.25, 1.25)
		t.tween_property(node, "scale", Vector2.ONE, 0.3) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(_desc, "modulate:a", 1.0, 0.25)


func _show(perk: String) -> void:
	_name.text = perk
	_icon.texture = PerkImages.for_perk(perk)
