extends Control
## The running perk, top right on display 1 (widgets/perk_active.tscn):
## its name, then what it does and the seconds left. Reads the hidden
## MPFVariable labels (perk_name, perk_desc, perk_time) and hides itself
## while no perk runs. The perk's picture (PerkImages) sits just left of
## the text.

@onready var _name: Label = $Name
@onready var _info: Label = $Info
@onready var _icon: TextureRect = $Icon
@onready var _name_var: Label = $NameVar
@onready var _desc_var: Label = $DescVar
@onready var _time_var: Label = $TimeVar


func _ready() -> void:
	for l in [_name_var, _desc_var, _time_var]:
		l.visible = false


func _process(_delta: float) -> void:
	var perk := _name_var.text
	_name.visible = perk != ""
	_info.visible = perk != ""
	_icon.visible = perk != ""
	if perk == "":
		return
	_name.text = perk
	_info.text = "%s  %ss" % [_desc_var.text, _time_var.text]
	_icon.texture = PerkImages.for_perk(perk)
	# just left of the wider line of text (both are right-aligned)
	var text_w: float = max(_text_width(_name), _text_width(_info))
	_icon.position.x = _name.position.x + _name.size.x - text_w - 16.0 - _icon.size.x


func _text_width(label: Label) -> float:
	var font := label.get_theme_font("font")
	var size := label.get_theme_font_size("font_size")
	return font.get_string_size(label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
