extends Control
## Bottom of display 1 (slides/base_slide.tscn): the Fallout HUD strip
## (images/fallout_hud_lower.png, HP / compass / AP) until the player first
## engages power armor and the suit-up clip has played, then the power
## armor dashboard (FalloutUi) for the rest of their game. That's the
## power_armor_suited player variable (modes/power_armor), so it holds
## from ball to ball.

@export var hud_strip: CanvasItem
@export var power_armor_ui: CanvasItem

const SUIT_UP_CLIP := "res://animations/power_armor_suit_up"


func _ready() -> void:
	# the suit-up clip (widgets/power_armor_suit_up.tscn) plays over this
	# slide on the first engage: load its frames now so it starts on time
	if int(MPF.game.player.get("power_armor_suited", 0)) == 0:
		FrameClipPlayer.preload_frames(SUIT_UP_CLIP)


func _process(_delta: float) -> void:
	var worn: bool = int(MPF.game.player.get("power_armor_suited", 0)) > 0
	power_armor_ui.visible = worn
	hud_strip.visible = not worn
