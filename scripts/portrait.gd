class_name Portrait
extends TextureRect
## Bohater na żywo w ekwipunku: oddycha, trzyma aktualną broń i trzyma się za brzuch, gdy jest ciężko ranny albo zatruty.

const LIGHTS := [[Vector3(-1.5, 2.6, 1.9), Vector3(1.0, 0.86, 0.66) * 165.0], [Vector3(1.7, 1.7, -1.2), Vector3(0.42, 0.62, 1.0) * 230.0], [Vector3(1.6, 0.7, 2.2), Vector3(0.50, 0.62, 0.80) * 26.0]]

var _view := SubViewport.new()
var _hero := Actor.new()
var _grime: Grime
var _clock := 0.0


func _init(rect: Rect2) -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	position = rect.position
	size = rect.size
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.size = Vector2i(rect.size * 2.0)
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _ready() -> void:
	add_child(_view)
	texture = _view.get_texture()
	var camera := Camera3D.new()
	camera.fov = 29.0
	_view.add_child(camera)
	camera.look_at_from_position(Vector3(0.0, 1.36, 2.62), Vector3(0.0, 1.20, 0.0))
	_view.add_child(_hero)
	_hero.setup("hero", null, false)
	_grime = Grime.new(_hero)
	var pos := PackedVector3Array()
	var col := PackedVector3Array()
	for i in Lit.LIGHTS:
		pos.append(LIGHTS[i][0] if i < LIGHTS.size() else Vector3.ZERO)
		col.append(LIGHTS[i][1] if i < LIGHTS.size() else Vector3.ZERO)
	_hero.material.set_shader_parameter("light_pos", pos)
	_hero.material.set_shader_parameter("light_col", col)
	_hero.material.set_shader_parameter("ambient", Vector3(0.035, 0.042, 0.055))
	_hero.material.set_shader_parameter("snap", Vector2(_view.size))
	_process(0.05)


func _process(delta: float) -> void:
	_clock += delta
	_grime.paint()
	_hero.yaw = 0.42 + 0.20 * sin(_clock * 0.45)
	_hero.hold(Game.weapon)
	_hero._parts["backpack"].visible = Game.flags.get("backpack", false)
	_hero.play(("long_" if Game.two_handed() else "") + ("idle_hurt" if Game.ailing() else "idle"), 1.0, 0.25)
	_hero.animate(delta)
