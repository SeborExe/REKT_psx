class_name Actor
extends CharacterBody3D
## Postać low-poly: model, materiał w stylu PS1, animacje z domieszką fizyki i kolizja.

const ANIM_FPS := 30.0
const LOOPS := ["idle", "idle_hurt", "walk", "run", "back", "turn", "limp", "aim_idle", "grabbed", "bite", "feed", "pray", "rush", "crawl", "crawl_idle", "sleep", "knife_idle", "pipe_idle",
	"run_hurt", "back_hurt", "turn_hurt", "long_run_hurt", "long_back_hurt", "long_turn_hurt", "idle_tired", "long_idle", "long_idle_hurt", "long_idle_tired", "long_walk", "long_run", "long_back", "long_turn", "long_limp", "long_aim_idle", "throw_idle", "charge", "fly", "lurk", "tumble", "squirm", "hush", "hush_walk", "crouch_idle", "bottle_idle", "pound"]
const SHADER := preload("res://shaders/character.gdshader")
const STIFFNESS := 190.0  # sprężyna, która cofa szarpniętą kość
const DAMPING := 12.0

var material: ShaderMaterial
var anim: AnimationPlayer
var skeleton: Skeleton3D
var radius := 0.28
var heart := "chest"  # kość, z której bierze się światło i krew
var world: World
var lit: Lit
var grounded := true  # rzuca plamę cienia na podłogę

var _anim_time := 0.0
var _parts := {}   # nazwa siatki: MeshInstance3D
var _pose := {}    # kość: jej obrót z samej animacji
var _jolts := {}   # kość: [wychylenie, prędkość] jako osie razy kąt w układzie szkieletu
var _bends := {}   # kość: stałe wychylenie, tak samo zapisane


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
		_parts[String(m.name)] = m
		m.visible = not (m.name.begins_with("stump") or m.name in ["bottle", "medicine", "antidote", "backpack"])
	hold("")
	lit = Lit.new(material)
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


## Pokazuje w ręku tylko podaną broń, a przy "" żadnej. Naboje w palcach pokazuje dopiero Player w trakcie ładowania.
func hold(weapon: String) -> void:
	for part: String in _parts:
		if part.get_slice("_", 0) in Game.WEAPONS:
			_parts[part].visible = part.get_slice("_", 0) == weapon and not part.ends_with("_round")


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


## Animacja przeskakuje co 1/30 sekundy, jak w grach z tamtych lat.
func animate(delta: float) -> void:
	_anim_time += delta
	var step := 1.0 / ANIM_FPS
	if _anim_time < step - 0.0001:
		return
	var n := maxf(1.0, floorf(_anim_time / step))
	_anim_time = maxf(0.0, _anim_time - n * step)
	for i: int in _pose:
		skeleton.set_bone_pose_rotation(i, _pose[i])
	_pose.clear()
	anim.advance(n * step)
	_swing(minf(n * step, 0.1))


## Dokłada do animacji wychylenia: stałe (_bends) i gasnące drgania po trafieniu (_jolts).
func _swing(delta: float) -> void:
	for i: int in _jolts.keys():
		var j: Array = _jolts[i]
		j[1] += (-STIFFNESS * j[0] - DAMPING * j[1]) * delta
		j[0] = (j[0] + j[1] * delta).limit_length(1.5)
		if j[0].length() < 0.004 and j[1].length() < 0.05:
			_jolts.erase(i)
	var bones := _jolts.keys()
	for i: int in _bends:
		if i not in bones:
			bones.append(i)
	bones.sort()  # rodzic ma zawsze mniejszy numer niż dziecko
	for i: int in bones:
		var turn: Vector3 = _bends.get(i, Vector3.ZERO) + (_jolts[i][0] if i in _jolts else Vector3.ZERO)
		if turn.length() < 0.001:
			continue
		var up := skeleton.get_bone_parent(i)
		var p := skeleton.get_bone_global_pose(up).basis.get_rotation_quaternion() if up >= 0 else Quaternion.IDENTITY
		var base := skeleton.get_bone_pose_rotation(i)
		_pose[i] = base
		skeleton.set_bone_pose_rotation(i, (p.inverse() * Quaternion(turn.normalized(), turn.length()) * p * base).normalized())


## Uderza w kość: arm to ramię siły od stawu do miejsca trafienia, push kierunek, speed prędkość kątowa.
func kick(bone: String, arm: Vector3, push: Vector3, speed: float) -> void:
	var i := bone_index(bone)
	var axis := arm.normalized().cross(push)
	if i < 0 or axis.length() < 0.05:
		return
	axis = skeleton.global_basis.orthonormalized().inverse() * axis
	var j: Array = _jolts.get_or_add(i, [Vector3.ZERO, Vector3.ZERO])
	j[1] += axis * speed


## Wychyla kość na stałe o wektor (oś razy kąt) w układzie postaci: +X w lewo, +Y w górę, +Z przed siebie.
func bend(bone: String, turn: Vector3) -> void:
	_bends[bone_index(bone)] = turn


func bone_index(bone: String) -> int:
	var i := skeleton.find_bone(bone)
	return i if i >= 0 else skeleton.find_bone(bone.replace(".", "_"))


func bone_position(bone: String) -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(bone_index(bone)).origin


func update_lights(delta: float) -> void:
	lit.update(world, bone_position(heart), delta)


## Odrywa kończynę ("arm.L", "thigh.R"...): chowa ją, odsłania kikut i wyrzuca jej kopię w obecnej pozie.
func sever(limb: String, push: Vector3) -> Gib:
	var tag := limb.replace(".", "_")
	var part: MeshInstance3D = _parts["cut_" + tag]
	var stump: MeshInstance3D = _parts["stump_" + tag]
	part.visible = false
	stump.visible = true
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	_bake(part, points, normals, uvs)
	var from := points.size()
	_bake(stump, points, normals, uvs)
	# ta sama rana, odwrócona, zamyka oderwaną część
	var next := bone_position(limb.replace("arm", "fore").replace("thigh", "shin"))
	var along := (next - bone_position(limb)).normalized()
	var middle := Vector3.ZERO
	for i in range(from, points.size()):
		middle += points[i] / (points.size() - from)
	for i in range(from, points.size()):
		points[i] -= along * 2.0 * along.dot(points[i] - middle)
		normals[i] -= along * 2.0 * along.dot(normals[i])
	var gib := Gib.new()
	world.add_child(gib)
	gib.setup(world, material.duplicate(), points, normals, uvs, bone_position(limb.replace("arm", "hand").replace("thigh", "foot")) - next, push)
	world.gibs.append(gib)
	return gib


## Liczy położenie skóry w obecnej pozie, trójkąt po trójkącie.
func _bake(part: MeshInstance3D, points: PackedVector3Array, normals: PackedVector3Array, uvs: PackedVector2Array) -> void:
	var skin := part.skin
	var pose: Array[Transform3D] = []
	for b in skin.get_bind_count():
		var i := skin.get_bind_bone(b)
		if i < 0:
			i = skeleton.find_bone(skin.get_bind_name(b))
		pose.append(skeleton.global_transform * skeleton.get_bone_global_pose(i) * skin.get_bind_pose(b))
	var a := part.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var bones: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var per := bones.size() / v.size()
	for i: int in a[Mesh.ARRAY_INDEX]:
		var p := Vector3.ZERO
		var q := Vector3.ZERO
		for k in per:
			var w := weights[i * per + k]
			if w > 0.0:
				var t := pose[bones[i * per + k]]
				p += t * v[i] * w
				q += t.basis * n[i] * w
		points.append(p)
		normals.append(q.normalized())
		uvs.append(uv[i])
