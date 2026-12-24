class_name World
extends Node3D
## Salt Town: tła z głębią, stałe kamery ze strefami, kolizje, postacie i miejsca do zbadania.
## Dane pochodzą z data/world.json, który generuje tools/blender/render.py.

const BG_SHADER := preload("res://shaders/background.gdshader")
const BG_PATH := "res://assets/backgrounds/%s.png"
const OCCLUDER_AREA := 12.0
const NEAREST_ENEMY_VIEW := 13.0

signal interacted(spot: Dictionary)
signal player_died
signal zombie_awake
signal zombie_dead

static var _data := {}

var room := ""
var camera: Camera3D
var camera_name := ""
var camera_locked := false
var player: Player
var zombie: Zombie
var spots: Array[Dictionary] = []

var _bg: ShaderMaterial
var _cams := {}
var _lights: Array[Dictionary] = []
var _flicker := 1.0
var _flicker_target := 1.0
var _flicker_timer := 0.0
var _flash := 0.0
var _flash_pos := Vector3.ZERO
var _sparks := {}


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string("res://data/world.json"))
	return _data


static func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func build(room_name: String) -> void:
	room = room_name
	var d := data()
	for l: Dictionary in d["lights"]:
		_lights.append({"pos": vec(l["pos"]), "color": vec(l["color"]), "power": l["power"], "flicker": l["flicker"]})
	for cam_name: String in d["cameras"]:
		var c: Dictionary = d["cameras"][cam_name]
		if c["room"] == room:
			_cams[cam_name] = c
	_build_camera()
	_build_colliders(d["colliders"])


func _build_camera() -> void:
	camera = Camera3D.new()
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 0.08
	camera.far = 250.0
	add_child(camera)
	camera.make_current()
	_bg = ShaderMaterial.new()
	_bg.shader = BG_SHADER
	_bg.render_priority = -100
	var quad := MeshInstance3D.new()
	quad.mesh = QuadMesh.new()
	quad.material_override = _bg
	quad.position.z = -1.0
	quad.extra_cull_margin = 16000.0
	camera.add_child(quad)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	camera.environment = env


func _build_colliders(list: Array) -> void:
	var walls := StaticBody3D.new()
	walls.collision_layer = 1
	walls.collision_mask = 0
	var blockers := StaticBody3D.new()  # tylko duże bryły zasłaniają światło i strzały
	blockers.collision_layer = 2
	blockers.collision_mask = 0
	add_child(walls)
	add_child(blockers)
	for c: Array in list:
		var shape := CollisionShape3D.new()
		if c[0] == "r":
			var box := BoxShape3D.new()
			box.size = Vector3(c[3] - c[1], 4.0, c[4] - c[2])
			shape.shape = box
			shape.position = Vector3((c[1] + c[3]) / 2.0, 2.0, (c[2] + c[4]) / 2.0)
			var over_water: bool = c[2] > 7.0
			if box.size.x * box.size.z > OCCLUDER_AREA and not over_water:
				blockers.add_child(shape.duplicate())
		else:
			var cylinder := CylinderShape3D.new()
			cylinder.radius = c[3]
			cylinder.height = 4.0
			shape.shape = cylinder
			shape.position = Vector3(c[1], 2.0, c[2])
		walls.add_child(shape)


func add_player(at: Vector2, yaw_deg: float) -> void:
	player = Player.new()
	add_child(player)
	player.setup("hero", self)
	player.position = Vector3(at.x, 0, at.y)
	player.yaw = deg_to_rad(yaw_deg)
	player.play("idle")
	player.gun.visible = Game.has("revolver")
	player.fired.connect(_on_fired)
	player.died.connect(func() -> void: player_died.emit())
	_choose_camera()


func add_zombie(at: Vector2, yaw_deg: float) -> void:
	zombie = Zombie.new()
	add_child(zombie)
	zombie.setup("zombie", self)
	zombie.position = Vector3(at.x, 0, at.y)
	zombie.yaw = deg_to_rad(yaw_deg)
	zombie.play("feed")


func add_corpse(model: String, animation: String, at: Vector2, yaw_deg: float) -> Actor:
	var a := Actor.new()
	add_child(a)
	a.setup(model, self, false)
	a.position = Vector3(at.x, 0, at.y)
	a.yaw = deg_to_rad(yaw_deg)
	a.play(animation)
	a.animate(1.0)
	a.set_meta("corpse", true)
	pool_of_blood(Vector3(at.x, 0, at.y), 0.75, false)
	return a


## spot: id, at (Vector2), r (zasięg), spark (czy błyska).
func add_spot(spot: Dictionary) -> void:
	spots.append(spot)
	if spot.get("spark", false):
		var s := Sprite3D.new()
		s.texture = _spark_texture()
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		s.position = Vector3(spot["at"].x, spot.get("height", 0.8), spot["at"].y)
		s.visible = false
		add_child(s)
		_sparks[spot["id"]] = s


func remove_spot(id: String) -> void:
	spots = spots.filter(func(s: Dictionary) -> bool: return s["id"] != id)
	if _sparks.has(id):
		_sparks[id].queue_free()
		_sparks.erase(id)


static func _spark_texture() -> Texture2D:
	var im := Image.create(9, 9, false, Image.FORMAT_RGBA8)
	for i in 9:
		var a := 1.0 - absf(i - 4) / 4.5
		im.set_pixel(i, 4, Color(1, 1, 1, a))
		im.set_pixel(4, i, Color(1, 1, 1, a))
	return ImageTexture.create_from_image(im)


# ------------------------------------------------------------------ kamery ---
func _in_zone(cam_name: String, p: Vector3) -> bool:
	for r: Array in _cams[cam_name]["zone"]:
		if p.x >= r[0] and p.x <= r[2] and p.z >= r[1] and p.z <= r[3]:
			return true
	return false


## Kamera zostaje, dopóki gracz jest w jej strefie. Dopiero potem szukamy następnej.
func camera_for(p: Vector3, current := "") -> String:
	if current != "" and _in_zone(current, p):
		return current
	for cam_name: String in _cams:
		if _in_zone(cam_name, p):
			return cam_name
	return current


func _choose_camera() -> void:
	if camera_locked:
		return
	var wanted := camera_for(player.global_position, camera_name)
	if wanted != camera_name and wanted != "":
		set_camera(wanted)


func set_camera(cam_name: String) -> void:
	camera_name = cam_name
	var c: Dictionary = data()["cameras"][cam_name]
	camera.global_transform = Transform3D(Basis(vec(c["right"]), vec(c["up"]), vec(c["back"])), vec(c["pos"]))
	camera.fov = c["fov"]
	_bg.set_shader_parameter("image_on", load(BG_PATH % cam_name))
	_bg.set_shader_parameter("image_off", load(BG_PATH % (cam_name + ("_off" if c["flicker"] else ""))))
	_bg.set_shader_parameter("depth_map", load(BG_PATH % (cam_name + "_depth")))
	_lights = _lights.filter(func(l: Dictionary) -> bool: return not l.get("fill", false))
	for f: Dictionary in c["fill"]:
		_lights.append({"pos": vec(f["pos"]), "color": vec(f["color"]), "power": f["power"], "flicker": false, "fill": true})
	for a in actors():
		a._light_timer = 0.0


func actors() -> Array[Actor]:
	var out: Array[Actor] = []
	for n in get_children():
		if n is Actor:
			out.append(n)
	return out


# ------------------------------------------------------------------ światło ---
func active_lights() -> Array[Dictionary]:
	return _lights


func sees(from: Vector3, to: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(from, to, 2)
	q.hit_from_inside = false
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _process(delta: float) -> void:
	_flicker_timer -= delta
	if _flicker_timer <= 0.0:
		_flicker_target = 1.0 if randf() < 0.6 else randf_range(0.0, 0.7)
		_flicker_timer = randf_range(0.04, 0.16) if _flicker_target < 1.0 or randf() < 0.4 else randf_range(0.5, 2.6)
	_flicker = move_toward(_flicker, _flicker_target, delta * 14.0)
	_flash = move_toward(_flash, 0.0, delta * 11.0)


func _physics_process(delta: float) -> void:
	if player == null:
		return
	_choose_camera()
	var d := data()
	var shadows: Array[Vector4] = []
	for l in _lights:
		if l["flicker"]:
			l["base"] = l.get_or_add("base", l["power"])
			l["power"] = l["base"] * maxf(_flicker, 0.02)
	for a in actors():
		a.update_lights(delta)
		var m := a.material
		m.set_shader_parameter("moon_dir", vec(d["moon"]["dir"]))
		m.set_shader_parameter("moon_col", vec(d["moon"]["color"]) * d["moon"]["energy"])
		m.set_shader_parameter("ambient", vec(d["sky"]) * 1.7 + Vector3(0.9, 0.7, 0.4) * _flash * 0.25)
		var hips := a.bone_position("hips")
		shadows.append(Vector4(hips.x, 0.0, hips.z, 0.62))
	while shadows.size() < 4:
		shadows.append(Vector4.ZERO)
	_bg.set_shader_parameter("shadows", PackedVector4Array(shadows))
	_bg.set_shader_parameter("flicker", _flicker)
	_bg.set_shader_parameter("flash", Vector4(_flash_pos.x, _flash_pos.y, _flash_pos.z, _flash))
	var beat := fposmod(Time.get_ticks_msec() / 1000.0, 1.7)
	for s: Sprite3D in _sparks.values():
		var k := maxf(0.0, 1.0 - absf(beat - 0.2) / 0.2)
		s.visible = k > 0.05
		s.pixel_size = 0.0034 * camera.global_position.distance_to(s.global_position) * k
	if player.state == Player.State.FREE and Input.is_action_just_pressed("action"):
		var spot := spot_in_reach()
		if not spot.is_empty():
			interacted.emit(spot)


func spot_in_reach() -> Dictionary:
	var p := Vector2(player.position.x, player.position.z)
	var f := Vector2(player.facing().x, player.facing().z)
	var best := {}
	var best_d := 1e9
	for s in spots:
		var to: Vector2 = s["at"] - p
		var d := to.length()
		if d < s.get("r", 1.2) and (d < 0.45 or f.dot(to / d) > 0.25) and d < best_d:
			best = s
			best_d = d
	return best


# ------------------------------------------------------------------- walka ---
func closest_enemy(from: Vector3, reach: float) -> Zombie:
	if zombie and zombie.alive() and zombie.global_position.distance_to(from) < reach and sees(from + Vector3.UP, zombie.global_position + Vector3.UP):
		return zombie
	return null


func _on_fired(origin: Vector3, direction: Vector3) -> void:
	_flash = 1.0
	_flash_pos = origin
	_muzzle_flash(origin)
	var target := closest_enemy(player.global_position, 20.0)
	if target == null:
		return
	var to := target.global_position - player.global_position
	to.y = 0.0
	var off := absf(direction.signed_angle_to(to, Vector3.UP))
	if off < atan2(0.34, to.length()) + deg_to_rad(2.5):
		target.shot(2 if randf() < 0.15 else 1)


func _muzzle_flash(at: Vector3) -> void:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/flash.png")
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.pixel_size = 0.013
	s.rotation.z = randf() * TAU
	s.position = at
	add_child(s)
	get_tree().create_timer(0.07).timeout.connect(s.queue_free)


func enemy_died(z: Zombie) -> void:
	get_tree().create_timer(1.3).timeout.connect(func() -> void:
		if is_instance_valid(z):
			pool_of_blood(z.bone_position("chest"), 0.9, true))
	zombie_dead.emit()


func blood(at: Vector3, amount: int) -> void:
	var p := CPUParticles3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.045, 0.045)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.36, 0.02, 0.02)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	quad.material = m
	p.mesh = quad
	p.amount = amount
	p.one_shot = true
	p.explosiveness = 0.95
	p.lifetime = 0.65
	p.direction = Vector3(0, 0.6, 0)
	p.spread = 80.0
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 2.2
	p.gravity = Vector3(0, -7.5, 0)
	p.position = at
	add_child(p)
	p.emitting = true
	get_tree().create_timer(1.2).timeout.connect(p.queue_free)


func pool_of_blood(at: Vector3, size: float, growing: bool) -> void:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/blood.png")
	s.axis = Vector3.AXIS_Y
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.pixel_size = 2.0 * size / 64.0
	s.position = Vector3(at.x, 0.015, at.z)
	s.rotation.y = randf() * TAU
	s.render_priority = -10
	add_child(s)
	if growing:
		s.scale = Vector3.ONE * 0.15
		create_tween().tween_property(s, "scale", Vector3.ONE, 5.0)
