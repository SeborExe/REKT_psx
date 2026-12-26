class_name Flames
extends Node3D
## Płomienie z obrazków, zawsze przodem do kamery, jak w grach z tamtych lat. Używa ich ogień na ziemi, płonący przeciwnik i bandaż w butelce.

const SHEET := preload("res://assets/ui/ogien.png")
const COLS := 4
const FRAMES := 16
const FPS := 14.0
const TALL := 56.0  # wysokość jednej klatki w pikselach

static var _look: StandardMaterial3D

var power := 1.0     # 0: zgaszone, 1: pełny ogień
var swell := 1.0     # ile razy wyższe niż zwykle, zaraz po wybuchu

var _tongues: Array[Dictionary] = []
var _age := 0.0


## Dokłada jeden płomień. tall: wysokość w metrach.
func add(at: Vector3, tall: float) -> void:
	var s := Sprite3D.new()
	s.texture = SHEET
	s.hframes = COLS
	s.vframes = FRAMES / COLS
	s.offset = Vector2(0, TALL * 0.46)  # stoi na swoim miejscu, a nie wisi środkiem
	s.pixel_size = tall / TALL
	s.position = at
	s.flip_h = randf() < 0.5
	s.material_override = _material()
	add_child(s)
	_tongues.append({"sprite": s, "phase": randf() * FRAMES, "pace": randf_range(0.85, 1.2), "tall": tall})


func count() -> int:
	return _tongues.size()


## Przestawia płomień, gdy to, co płonie, się rusza. at w układzie świata.
func move(i: int, at: Vector3) -> void:
	(_tongues[i]["sprite"] as Sprite3D).global_position = at


func burn(delta: float) -> void:
	_age += delta
	for i in _tongues.size():
		var t := _tongues[i]
		var s: Sprite3D = t["sprite"]
		s.frame = int(t["phase"] + _age * FPS * t["pace"]) % FRAMES
		# płomienie gasną po kolei, a nie wszystkie naraz
		var k := clampf(power * (1.0 + 0.6 * i / _tongues.size()), 0.0, 1.0)
		s.visible = k > 0.08
		s.pixel_size = t["tall"] / TALL * k * swell * (0.94 + 0.10 * sin(_age * 9.0 + i * 1.7))


static func _material() -> StandardMaterial3D:
	if _look == null:
		_look = StandardMaterial3D.new()
		_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		_look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_look.cull_mode = BaseMaterial3D.CULL_DISABLED
		_look.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
		_look.billboard_keep_scale = true
		_look.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		_look.albedo_texture = SHEET
	return _look
