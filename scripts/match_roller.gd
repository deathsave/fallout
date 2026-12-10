extends MPFVariable

## The match number (slides/match_slide.tscn): rolls through 00-90 until
## the slide is updated with winner_number, then lands on it.

## Seconds between numbers while rolling.
@export var roll_rate: float = 0.08

var _rolling := true
var _since := 0.0
var _last := -1

func _ready() -> void:
	super()
	self._roll()

func _process(delta: float) -> void:
	if not _rolling:
		return
	_since += delta
	if _since >= roll_rate:
		_since = 0.0
		self._roll()

func _roll() -> void:
	var n := randi_range(0, 9)
	if n == _last:
		n = (n + 1) % 10
	_last = n
	self.text = "%02d" % (n * 10)

func update(settings: Dictionary, kwargs: Dictionary = {}) -> void:
	if variable_name in kwargs or variable_name in settings.get("tokens", {}):
		_rolling = false
		super(settings, kwargs)
