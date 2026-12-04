class_name PerkImages
## Perk pictures, looked up by perk name: "BLOODY MESS" ->
## res://images/perks/bloody_mess.(png|jpg|jpeg|webp). A perk with no
## picture yet gets null, and the widgets just show its text.

const DIR := "res://images/perks/"
const EXTS := ["png", "jpg", "jpeg", "webp"]

static var _cache := {}


static func for_perk(perk: String) -> Texture2D:
	if perk == "":
		return null
	if _cache.has(perk):
		return _cache[perk]
	var tex: Texture2D = null
	var base := DIR + perk.to_lower().replace(" ", "_")
	for ext in EXTS:
		var path: String = base + "." + ext
		if ResourceLoader.exists(path):
			tex = load(path)
			break
	_cache[perk] = tex
	return tex
