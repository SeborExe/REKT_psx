class_name Actor
extends CharacterBody3D
## Postać low-poly: model, materiał w stylu PS1, animacje krokowe i kolizja.

const ANIM_FPS := 20.0
const LOOPS := ["idle", "idle_hurt", "walk", "run", "back", "limp", "aim_idle", "grabbed", "bite", "feed", "rush", "aim_down"]
const SHADER := preload("res://shaders/character.gdshader")
const LIGHTS := 6

var material: ShaderMaterial
var anim: AnimationPlayer
var skeleton: Skeleton3D
var gun: MeshInstance3D
var radius := 0.28
var world: World

var _anim_time := 0.0
var _light_timer := 0.0
var _visible_lights := {}


## Kierunek patrzenia: yaw 0 to +Z.
var yaw: float:
	get: return rotation.y
	set(v): rotation.y = wrapf(v, -PI, PI)


func setup(model: String, owner_world: World, solid := true) -> void:
	world = owner_world
	var scene: Node3D = (load("res://assets/models/%s.glb" % model) as PackedScene).instantiate()
	add_child(scene)
	material = ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("albedo_tex", load("res://assets/models/%s.png" % model))
	for m: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		m.material_override = material
		m.extra_cull_margin = 2.0
		if m.name == "gun":
			gun = m
			gun.visible = false
	skeleton = scene.find_children("*", "Skeleton3D", true, false)[0]
	anim = scene.find_children("*", "AnimationPlayer", true, false)[0]
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for a in anim.get_animation_list():
		anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR if a in LOOPS else Animation.LOOP_NONE
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	axis_lock_linear_y = true
	collision_layer = 4 if solid else 0
	collision_mask = 5 if solid else 0
	if solid:
		var shape := CollisionShape3D.new()
		var capsule := CapsuleShape3D.new()  # walec w tej fizyce potrafi zakleszczyć się w narożniku
		capsule.radius = radius
		capsule.height = 1.7
		shape.shape = capsule
		shape.position.y = 0.95
		add_child(shape)


func facing() -> Vector3:
	return Vector3(sin(yaw), 0.0, cos(yaw))


func turn_towards(point: Vector3, max_step: float) -> float:
	var d := point - global_position
	var diff := wrapf(atan2(d.x, d.z) - yaw, -PI, PI)
	yaw += clampf(diff, -max_step, max_step)
	return absf(diff)


func play(animation: String, speed := 1.0, blend := 0.12, restart := false) -> void:
	if restart or anim.current_animation != animation:
		if restart:
			anim.stop(true)
		anim.play(animation, blend)
	anim.speed_scale = speed


func length_of(animation: String) -> float:
	return anim.get_animation(animation).length


## Animacja przeskakuje co 1/20 sekundy, jak w grach z tamtych lat.
func animate(delta: float) -> void:
	_anim_time += delta
	var step := 1.0 / ANIM_FPS
	if _anim_time >= step:
		var n := floorf(_anim_time / step)
		_anim_time -= n * step
		anim.advance(n * step)


func bone_position(bone: String) -> Vector3:
	var i := skeleton.find_bone(bone)
	if i < 0:
		i = skeleton.find_bone(bone.replace(".", "_"))
	return skeleton.global_transform * skeleton.get_bone_global_pose(i).origin


## Wybiera najsilniejsze lampy, które naprawdę widać z miejsca postaci.
func update_lights(delta: float) -> void:
	_light_timer -= delta
	var here := global_position + Vector3.UP
	var refresh := _light_timer <= 0.0
	if refresh:
		_light_timer = 0.12
	var found: Array[Dictionary] = []
	for l: Dictionary in world.active_lights():
		var p: Vector3 = l["pos"]
		var d2 := maxf(here.distance_squared_to(p), 0.4)
		if l["power"] / d2 < 0.12:
			continue
		if refresh:
			_visible_lights[p] = 1.0 if l.get("fill", false) or world.sees(here, p) else 0.0
		var target: float = _visible_lights.get(p, 0.0)
		var shown: float = l.get_or_add("shown%d" % get_instance_id(), target)
		shown = move_toward(shown, target, delta * 5.0)
		l["shown%d" % get_instance_id()] = shown
		if shown > 0.01:
			found.append({"p": p, "c": (l["color"] as Vector3) * l["power"] * shown, "s": l["power"] * shown / d2})
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["s"] > b["s"])
	var pos := PackedVector3Array()
	var col := PackedVector3Array()
	for i in LIGHTS:
		pos.append(found[i]["p"] if i < found.size() else Vector3.ZERO)
		col.append(found[i]["c"] if i < found.size() else Vector3.ZERO)
	material.set_shader_parameter("light_pos", pos)
	material.set_shader_parameter("light_col", col)
