class_name Harbour
extends TextureRect
## Tło ekranu tytułowego: molo nocą, migocząca latarnia i burza, w której widać, kto stoi na wyspie.

const FLASH := [[0.0, 0.0], [0.03, 1.0], [0.09, 0.25], [0.14, 0.95], [0.30, 0.55], [0.75, 0.0]]  # [sekunda, jasność]

var _material := ShaderMaterial.new()
var _clock := 0.0
var _next := 4.5
var _since := 99.0
var _hold := 1.0  # ile razy wolniej gaśnie


func _init() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	texture = preload("res://assets/ui/menu.png")
	size = Ui.SIZE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_material.shader = preload("res://shaders/harbour.gdshader")
	_material.set_shader_parameter("dark", preload("res://assets/ui/menu_ciemne.png"))
	_material.set_shader_parameter("storm", preload("res://assets/ui/menu_blysk.png"))
	_material.set_shader_parameter("mask", preload("res://assets/ui/menu_maska.png"))
	material = _material


func strike(loudness := -9.0, hold := 1.0) -> void:
	_since = 0.0
	_hold = hold
	_next = randf_range(11.0, 21.0)
	get_tree().create_timer(0.45).timeout.connect(func() -> void: Sfx.play("thunder", loudness, randf_range(0.85, 1.05)))


func _process(delta: float) -> void:
	_clock += delta
	_since += delta
	_next -= delta
	if _next <= 0.0:
		strike()
	var bolt := 0.0
	var t := _since / _hold
	for i in range(1, FLASH.size()):
		if t < FLASH[i][0]:
			bolt = lerpf(FLASH[i - 1][1], FLASH[i][1], (t - FLASH[i - 1][0]) / (FLASH[i][0] - FLASH[i - 1][0]))
			break
	var lamp := 0.90 + 0.10 * sin(_clock * 7.0) * sin(_clock * 2.7)
	if fmod(_clock, 7.3) < 0.5 and sin(_clock * 61.0) > 0.1:  # od czasu do czasu przygasa
		lamp = 0.35
	_material.set_shader_parameter("clock", _clock)
	_material.set_shader_parameter("lamp", lamp)
	_material.set_shader_parameter("bolt", bolt)
