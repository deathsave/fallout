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
## (scripts/background_cycler.gd) while it's off. The two crossfade over
## `bg_fade` seconds: the nuke sits above the bg images and fades in over
## them, then back out to reveal them. A slide that opens mid-armor starts
## on the right one with no fade.

@export var hud_strip: CanvasItem
@export var power_armor_ui: CanvasItem
@export var backgrounds: CanvasItem
@export var nuke: CanvasItem
## seconds the nuke takes to fade in or out over the bg images
@export var bg_fade: float = 1.5

const SUIT_UP_CLIP := "res://animations/power_armor_suit_up"


func _ready() -> void:
	# the suit-up clip (widgets/power_armor_suit_up.tscn) plays over this
	# slide on the first engage: load its frames now so it starts on time
	if int(MPF.game.player.get("power_armor_suited", 0)) == 0:
		FrameClipPlayer.preload_frames(SUIT_UP_CLIP)
	if nuke:
		nuke.modulate.a = 1.0 if _worn() else 0.0
		nuke.visible = nuke.modulate.a > 0.0


func _worn() -> bool:
	var player = MPF.game.player
	return int(player.get("power_armor_suited", 0)) > 0 \
		and str(player.get("state_machine_fusion_core", "")) == "armor"


func _process(delta: float) -> void:
	var worn := _worn()
	power_armor_ui.visible = worn
	hud_strip.visible = not worn
	if nuke:
		var target := 1.0 if worn else 0.0
		nuke.modulate.a = move_toward(nuke.modulate.a, target, delta / maxf(bg_fade, 0.01))
		nuke.visible = nuke.modulate.a > 0.0
	# the bg images stay up under the nuke until it has fully covered them
	if backgrounds:
		backgrounds.visible = not nuke or nuke.modulate.a < 1.0
