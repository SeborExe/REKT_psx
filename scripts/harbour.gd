class_name Harbour
extends TextureRect
## Tło ekranu tytułowego: sztorm nad zatoką. Pętla wyrenderowanych klatek, na niej ulewa i chmury,
## a co kilka sekund piorun, w którego świetle widać, kto nadchodzi: raz na wyspie, raz w wodzie, raz przy samym pomoście.

const FPS := 15.0
const FRAMES := 72
const STRIKES := {"a": 2, "b": 26, "c": 50}  # od której klatki pętli wolno uderzyć (tak samo w tools/blender/title.py)
const LIGHT := [1.0, 0.92, 0.30, 0.14, 0.95, 0.85, 0.62, 0.45, 0.30, 0.17, 0.07]  # jasność sceny w kolejnych klatkach błysku
const BOLT := [1.0, 0.8, 0.0, 0.0, 0.9, 0.5, 0.15]
const PATH := "res://assets/menu/%s.webp"

var calm := false  # bez bliskich piorunów, na ekranie zakończenia

var _material := ShaderMaterial.new()
var _night: Array[Texture2D] = []
var _storm := {}
var _bolts: Array[Texture2D] = []
var _lamps: Dictionary = (preload("res://assets/menu/lampa.json") as JSON).data
var _clock := 0.0
var _rain := 0.0  # osobny zegar, żeby deszcz nie skakał razem z pętlą
var _turn := 0
var _wait := 3.0
var _strike := ""
var _far := Vector3.ZERO
var _far_wait := 1.2


func _init() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in FRAMES:
		_night.append(load(PATH % ("noc_%02d" % i)))
	for s: String in STRIKES:
		_storm[s] = range(LIGHT.size()).map(func(k: int) -> Texture2D: return load(PATH % ("blysk_%s_%02d" % [s, k])))
	for i in 3:
		_bolts.append(load("res://assets/menu/piorun_%d.png" % i))
	texture = _night[0]
	size = Ui.SIZE
	_material.shader = preload("res://shaders/harbour.gdshader")
	_material.set_shader_parameter("storm", _night[0])
	material = _material
	_process(0.0)


## Uderza od razu. Pętla przeskakuje wtedy do właściwej klatki, czego w błysku nie widać.
func strike(which: String, loudness := -3.0) -> void:
	_strike = which
	_clock = (STRIKES[which] + 0.1) / FPS
	_wait = randf_range(5.0, 9.5)
	_material.set_shader_parameter("bolt_shape", _bolts[STRIKES.keys().find(which)])
	var delay: float = {"a": 0.9, "b": 0.5, "c": 0.12}[which]
	get_tree().create_timer(delay).timeout.connect(func() -> void: Sfx.play("thunder", loudness - delay * 5.0, randf_range(0.85, 1.05)))


func _process(delta: float) -> void:
	_rain += delta
	_clock = fposmod(_clock + delta, FRAMES / FPS)
	_wait -= delta
	var frame := int(_clock * FPS) % FRAMES
	if _strike == "" and _wait <= 0.0 and not calm:
		var next: String = STRIKES.keys()[_turn % 3]
		if frame == STRIKES[next]:
			_turn += 1
			strike(next)
			frame = STRIKES[next]
	var k := -1
	if _strike != "":
		k = frame - STRIKES[_strike]
		if k < 0 or k >= LIGHT.size():
			_strike = ""
			k = -1
	texture = _night[frame]
	if k >= 0:
		_material.set_shader_parameter("storm", _storm[_strike][k])
	_material.set_shader_parameter("flash", LIGHT[k] if k >= 0 else 0.0)
	_material.set_shader_parameter("bolt", BOLT[k] if k >= 0 and k < BOLT.size() else 0.0)

	# dalekie błyski w chmurach, częstsze niż pioruny
	_far_wait -= delta
	if _far_wait <= 0.0:
		_far = Vector3(randf_range(0.1, 1.0), randf_range(0.10, 0.50), randf_range(0.5, 1.0))
		_far_wait = randf_range(0.12, 0.3) if randf() < 0.45 else randf_range(1.6, 4.5)
		if _far.z > 0.8 and is_inside_tree():
			get_tree().create_timer(randf_range(1.5, 2.5)).timeout.connect(func() -> void: Sfx.play("thunder", -17.0, randf_range(0.55, 0.7)))
	_far.z = maxf(0.0, _far.z - delta * 3.2)
	_material.set_shader_parameter("far_flash", _far)

	var phase := TAU * _clock * FPS / FRAMES
	_material.set_shader_parameter("clock", _rain)
	_material.set_shader_parameter("wind", 0.82 + 0.22 * sin(phase) + 0.13 * sin(3.0 * phase + 1.1))
	var at: Array = _lamps[str(frame)]
	_material.set_shader_parameter("lamp_at", Vector2(at[0], at[1]))
	var lamp := 0.92 + 0.08 * sin(_rain * 9.0) * sin(_rain * 3.7)
	if fmod(_rain, 6.1) < 0.7 and sin(_rain * 53.0) > -0.2:  # wiatr prawie gasi płomień
		lamp = 0.25
	_material.set_shader_parameter("lamp", lamp)
