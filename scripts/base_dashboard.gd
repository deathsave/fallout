extends Control
## Bottom of display 1 (slides/base_slide.tscn): the Fallout HUD strip
## (images/fallout_hud_lower.png, HP / compass / AP) until the player first
## engages power armor and the suit-up clip has played, then the power
## armor dashboard (FalloutUi) while the armor is on: the fusion core state
## machine (modes/power_armor) is in its armor state. When the core runs
## out, or the armor comes off with the ball, the HUD strip comes back.
## Later engages switch straight to the dashboard (no clip): the
## power_armor_suited player variable holds for the rest of the game.
## The background follows the armor too: the animated nuke
## (shaders/nuke_burn.gdshader) while it's on, the cycling bg images
## (scripts/background_cycler.gd) while it's off.

@export var hud_strip: CanvasItem
@export var power_armor_ui: CanvasItem
@export var backgrounds: CanvasItem
@export var nuke: CanvasItem

const SUIT_UP_CLIP := "res://animations/power_armor_suit_up"


func _ready() -> void:
	# the suit-up clip (widgets/power_armor_suit_up.tscn) plays over this
	# slide on the first engage: load its frames now so it starts on time
	if int(MPF.game.player.get("power_armor_suited", 0)) == 0:
		FrameClipPlayer.preload_frames(SUIT_UP_CLIP)


func _process(_delta: float) -> void:
	var player = MPF.game.player
	var worn: bool = int(player.get("power_armor_suited", 0)) > 0 \
		and str(player.get("state_machine_fusion_core", "")) == "armor"
	power_armor_ui.visible = worn
	hud_strip.visible = not worn
	if backgrounds:
		backgrounds.visible = not worn
	if nuke:
		nuke.visible = worn
