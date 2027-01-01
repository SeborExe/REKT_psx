class_name Eyes
extends Node3D
## Widok z oczu Marka. Działa tylko w ROOMS, a wyłączony (Game.eyes = false, w konsoli "oczy") oddaje te miejsca zwykłym kamerom, razem z ich obrazkami.
## Jaskinia jest wtedy prawdziwą bryłą, a ręce i broń to ten sam model bohatera, tylko bez reszty ciała.

const ROOMS := ["jaskinia_basen"]
const WATER := 0.40            # tafla, tyle samo co w road.py
const TALL := 1.66             # oczy nad ziemią
const FOV := 64.0              # w pionie, bo obraz jest 4:3
const FOV_AIM := 54.0
const SENSE := 0.0026          # radiany na piksel myszy
const STICK := 2.6             # i na sekundę z gałki
const LOOK_UP := 1.25
const LOOK_DOWN := -1.15
const RINGS := 8
const TORCH := 0.42            # z bliska latarka wypalałaby skałę do białości
const GLOOM := 0.35            # lampy, które były tylko dla kamer z góry, na postacie świecą tu słabiej
const CANDLES := [Vector3(10.45, 0.863, -0.2), Vector3(10.62, 0.881, -0.1), Vector3(8.55, 0.809, 1.8)]  # knoty palących się świec, względem środka jaskini
## O ile przesunąć ręce, żeby broń było widać: [gdy jest gotowa, gdy opuszczona]. +X to lewa strona, +Z przed siebie.
const HOLD := {
	"knife": [Vector3(0.02, 0.26, 0.12), Vector3(-0.02, 0.24, 0.12)],
	"pipe": [Vector3(0.06, 0.10, 0.10), Vector3(0.02, 0.08, 0.10)],
	"axe": [Vector3(0.05, 0.20, 0.14), Vector3(0.0, 0.16, 0.14)],
	"revolver": [Vector3(-0.02, 0.07, 0.22), Vector3(-0.08, 0.06, 0.20)],
	"shotgun": [Vector3(0.0, 0.14, 0.06), Vector3(-0.03, 0.11, 0.08)],
	"rifle": [Vector3(0.0, 0.14, 0.06), Vector3(-0.03, 0.11, 0.08)],
	"molotov": [Vector3(0.0, 0.10, 0.10), Vector3(0.0, 0.16, 0.10)],
}
const GRAZE := 0.45            # o tyle można chybić wzrokiem leżącego, żeby cios i tak w niego wszedł
const BODILY := [Player.State.GRABBED, Player.State.PUSH, Player.State.HURT, Player.State.DEAD, Player.State.SCRIPTED]  # wtedy oczy idą za głową z animacji

static var arrows := false     # próby: "left" i "right" zawsze obracają

var active := false
var pitch := 0.0
var guided := true             # dopóki gracz nie ruszy myszą ani prawą gałką, broń sama szuka celu, tak jak poza jaskinią
var bare := false              # w scence: nie widać własnych rąk, bo bez animacji wisiałyby w powietrzu
var still := 0.0               # w scence: 1 zostawia oczy na wysokości TALL, zamiast iść za głową

var _world: World
var _rock: ShaderMaterial
var _pond: ShaderMaterial
var _candles: Array[Sprite3D] = []
var _rings: Array[Vector4] = []
var _next_ring := 0
var _eye := Vector3(0, TALL, 0.06)  # względem stóp bohatera
var _bob := 0.0
var _sway := Vector2.ZERO      # broń zostaje odrobinę za wzrokiem
var _low := 1.0                # 1: broń opuszczona, 0: przy oku
var _roll := 0.0
var _busy := 0.0               # 1: ładuje broń, więc podnosi ją wyżej
var _clock := 0.0
var _wake := 0.0


func _init(world: World) -> void:
	_world = world
	_rings.resize(RINGS)
	visible = false


## Czy w tym miejscu patrzy się teraz oczami bohatera.
func wanted() -> bool:
	return Game.eyes and _world.player != null and World.room_name(_world.player.position) in ROOMS


func enter() -> void:
	if active:
		return
	if _rock == null:
		_build(World.room_name(_world.player.position))
	active = true
	visible = true
	pitch = 0.0
	_low = 1.0
	_eye = Vector3(0, TALL, 0.06)
	Game.look = Vector2.ZERO
	_world.relight()
	_wear(true)


func leave() -> void:
	if not active:
		return
	active = false
	visible = false
	_world.relight()
	_wear(false)
	bare = false
	var body: Node3D = _world.player.get_child(0)
	body.visible = true
	body.transform = Transform3D.IDENTITY


## Ręce i broń: reszta ciała znika, żeby nie zasłaniać widoku.
func _wear(on: bool) -> void:
	if on:
		var axe: MeshInstance3D = _world.player._parts["axe"]
		var uv: PackedVector2Array = axe.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
		var box := Rect2(uv[0], Vector2.ZERO)
		for p in uv:
			box = box.expand(p)
		_world.player.material.set_shader_parameter("axe_uv", Vector4(box.position.x, box.position.y, box.size.x, box.size.y))
		_world.player.material.set_shader_parameter("axe_tex", preload("res://assets/models/siekiera.png"))
	_world.player.material.set_shader_parameter("hands", on)
	_world.player.material.set_shader_parameter("snap", Vector2(320, 240) if on else Vector2(160, 120))


func _build(room: String) -> void:
	position = World.vec(World.data()["rooms"][room]["offset"])
	_rock = ShaderMaterial.new()
	_rock.shader = preload("res://shaders/cave.gdshader")
	for part: Array in [["colour", "kolor"], ["bumps", "normalne"], ["light", "swiatlo"]]:
		_rock.set_shader_parameter(part[0], load("res://assets/models/jaskinia_%s.png" % part[1]))
	var night := StandardMaterial3D.new()
	night.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	night.albedo_color = Color(0.13, 0.18, 0.30)
	var cave: Node3D = (load("res://assets/models/jaskinia.glb") as PackedScene).instantiate()
	add_child(cave)
	for m: MeshInstance3D in cave.find_children("*", "MeshInstance3D", true, false):
		m.material_override = night if m.name.begins_with("niebo") else _rock
		m.lod_bias = 100.0
	_pond = ShaderMaterial.new()
	_pond.shader = preload("res://shaders/cave_water.gdshader")
	var sheet := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(24, 18)
	sheet.mesh = plane
	sheet.material_override = _pond
	sheet.position = Vector3(0.7, WATER, 0)
	add_child(sheet)
	var lamps := PackedVector3Array()
	var colours := PackedVector3Array()
	for l: Dictionary in _world.active_lights():
		var at: Vector3 = l["pos"]
		if at.distance_to(position) < World.ROOM_SIZE and l["color"].x > l["color"].z:
			lamps.append(at - Vector3(0, 0.2, 0))
			colours.append(l["color"] * 9.0)
	lamps.append(position + Vector3(-7.6, 6.2, 1.6))
	colours.append(Vector3(0.42, 0.58, 1.0) * 60.0)
	lamps.resize(3)
	colours.resize(3)
	_pond.set_shader_parameter("lamp_at", lamps)
	_pond.set_shader_parameter("lamp_col", colours)
	for at: Vector3 in CANDLES:
		var s := Sprite3D.new()
		s.texture = _flame()
		s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		s.shaded = false
		s.pixel_size = 0.008
		s.position = at + Vector3(0, 0.035, 0)
		add_child(s)
		_candles.append(s)
	for m: ShaderMaterial in [_rock, _pond]:
		m.set_shader_parameter("fog_color", Vector3.ZERO)
		m.set_shader_parameter("fog_start", 5.0)
		m.set_shader_parameter("fog_density", 0.10)


## Płomyk świecy.
static func _flame() -> Texture2D:
	var im := Image.create(5, 10, false, Image.FORMAT_RGBA8)
	for y in 10:
		var wide := 2.4 * sin(PI * pow((y + 0.5) / 10.0, 1.5))  # u góry ostry, na dole brzuszek
		for x in 5:
			var off := absf(x - 2.0)
			if off < wide:
				im.set_pixel(x, y, Color(1.0, 0.95, 0.72) if off < wide * 0.55 and y > 2 else Color(1.0, 0.66, 0.24))
	return ImageTexture.create_from_image(im)


# --------------------------------------------------------------- patrzenie ---
func way() -> Vector3:
	return _world.player.facing() * cos(pitch) + Vector3.UP * sin(pitch)


func at() -> Vector3:
	return _world.camera.global_position


## Klawisze strzałek i krzyżak obracają, żeby dało się grać bez myszy. A i D zawsze idą w bok.
func turning() -> bool:
	return arrows or Game.dpad or Input.is_physical_key_pressed(KEY_LEFT) or Input.is_physical_key_pressed(KEY_RIGHT)


## Lewy przycisk myszy bije albo strzela od razu, bez celowania. Klawisz akcji tylko wtedy, gdy nie ma czego użyć, a ktoś podchodzi.
func strikes() -> bool:
	if not Input.is_action_just_pressed("action") or Game.weapon == "":
		return false
	var body := underfoot(Player.BODY_RANGE) if Game.melee() else null
	if body and (not body.dead() or _world.spot_in_reach().is_empty()):  # przy trupie ważniejsze jest to, co można z niego zabrać
		return true
	return _world.in_danger(7.0) or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and _world.spot_in_reach().is_empty()


func _turn(delta: float) -> void:
	var p := _world.player
	var turn := Game.look * SENSE
	Game.look = Vector2.ZERO
	var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)) if Game.pad else Vector2.ZERO
	guided = guided and turn == Vector2.ZERO and stick.length() < 0.4
	if stick.length() > 0.15:
		turn += stick * stick.length() * STICK * delta
	if p.state not in [Player.State.FREE, Player.State.AIM, Player.State.RELOAD, Player.State.DRINK, Player.State.HURT, Player.State.PUSH]:
		turn = Vector2.ZERO
		pitch = move_toward(pitch, -0.12 if p.state == Player.State.GRABBED else pitch, delta * 2.0)
	if p.state == Player.State.AIM:
		turn *= 0.75
	if guided and p.state in [Player.State.FREE, Player.State.AIM]:
		var to := p.aimed_at()
		pitch = move_toward(pitch, -0.06 if to == null else clampf(atan2(to.aim_height() - TALL, maxf(0.6, to.aim_point().distance_to(p.position))), -0.9, 0.3), delta * 3.0)
	p.yaw -= turn.x
	pitch = clampf(pitch - turn.y, LOOK_DOWN, LOOK_UP)
	_sway = _sway.lerp((turn / maxf(delta, 0.001) * 0.018).limit_length(0.07), 1.0 - exp(-10.0 * delta))


func _process(delta: float) -> void:
	if not active or _world.player == null:
		return
	var p := _world.player
	_clock += delta
	_turn(delta)
	var pace := Vector2(p.velocity.x, p.velocity.z).length() if p.state != Player.State.SCRIPTED else 0.0
	_bob += delta * pace * 3.6
	var head := p.skeleton.get_bone_global_pose(p.bone_index("head"))
	var wanted_eye := Vector3(0, TALL, 0.06)
	if p.state in BODILY:
		wanted_eye = (head.origin + head.basis.orthonormalized() * Vector3(0, 0.10, 0.07)).lerp(wanted_eye, still)
		wanted_eye.y = maxf(wanted_eye.y, WATER + 0.10)
	if p.state == Player.State.GRABBED:  # odchyla głowę od jego zębów
		wanted_eye.z -= 0.30
	_eye = _eye.lerp(wanted_eye, 1.0 - exp(-(9.0 if p.state in BODILY else 7.0) * delta))
	_roll = lerpf(_roll, 1.1 if p.state == Player.State.DEAD else 0.0, 1.0 - exp(-1.8 * delta))
	var step := minf(pace / Player.WALK, 1.6)
	var nod := Vector3(0.016 * sin(_bob * 0.5), -0.022 * absf(cos(_bob * 0.5)), 0) * step
	var tipsy := p._stagger() * 0.05
	var eye := _eye + nod
	var gaze := Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, _roll + tipsy)  # kamera patrzy w -Z, a bohater w +Z
	var feet := p.global_transform
	_world.camera.global_transform = feet * Transform3D(gaze, eye)
	_world.camera.fov = lerpf(_world.camera.fov, FOV_AIM if p.state == Player.State.AIM and Input.is_action_pressed("aim") else FOV, 1.0 - exp(-9.0 * delta))
	_hands(p, eye, step, delta)
	for i in _candles.size():
		_candles[i].scale = Vector3(1.0, 1.0 + 0.10 * sin(_clock * 9.0 + i * 2.0) + 0.07 * sin(_clock * 23.0 + i), 1.0)
	_stir(delta)
	_pond.set_shader_parameter("clock", _clock)
	for i in RINGS:
		if _rings[i].w > 0.0:
			_rings[i].z += delta
	_pond.set_shader_parameter("rings", PackedVector4Array(_rings))


## Model kręci się wokół oczu, więc broń zawsze zostaje w tym samym miejscu ekranu.
func _hands(p: Player, eye: Vector3, step: float, delta: float) -> void:
	var raised: bool = p.state in [Player.State.AIM, Player.State.RELOAD] or p.state in BODILY or p.state == Player.State.DRINK
	_low = move_toward(_low, 0.0 if raised else 1.0, delta * (7.0 if raised else 3.5))
	var k := smoothstep(0.0, 1.0, _low)
	var run := 1.0 if p.running() else 0.0
	var hold: Array = HOLD.get(Game.weapon, [Vector3.ZERO, Vector3.ZERO]) if p.state not in BODILY else [Vector3.ZERO, Vector3.ZERO]
	_busy = move_toward(_busy, 1.0 if p.state == Player.State.RELOAD else 0.0, delta * 4.0)
	var hang: Vector3 = (hold[0] as Vector3).lerp(hold[1], k) + Vector3(0, 0.07 if Game.two_handed() else 0.05, 0.16) * smoothstep(0.0, 1.0, _busy) + Vector3(-_sway.x + 0.010 * sin(_bob * 0.5) * step, _sway.y * 0.6 - 0.012 * run * k - 0.012 * absf(sin(_bob * 0.5)) * step, 0.0)
	var tilt := Basis(Vector3.RIGHT, -pitch if p.state not in [Player.State.SCRIPTED, Player.State.DEAD] else 0.0) * Basis(Vector3.RIGHT, (0.12 + 0.05 * run) * k)
	var body: Node3D = p.get_child(0)
	body.visible = not bare
	var lean: Vector3 = Vector3(0, TALL, 0.06) if p.state not in BODILY else _eye  # oczy względem modelu
	body.transform = Transform3D(tilt, eye + tilt * (hang - lean))


## Co klatkę fizyki, razem z resztą świata.
func light(torch: Vector4, torch_way: Vector3, flash: Vector4, fires: PackedVector4Array) -> void:
	for m: ShaderMaterial in [_rock, _pond]:
		m.set_shader_parameter("torch_at", torch)
		m.set_shader_parameter("torch_dir", torch_way)
		m.set_shader_parameter("flash", flash)
	_rock.set_shader_parameter("fires", fires)


## Ten, kto brodzi, zostawia za sobą kręgi i słychać go, zanim wyjdzie z ciemności.
func _stir(delta: float) -> void:
	_wake -= delta
	if _wake > 0.0:
		return
	_wake = 0.42
	for e in _world.enemies:
		var d := e.global_position.distance_to(_world.player.global_position)
		if d > 14.0 or World.room_name(e.global_position) not in ROOMS or Vector2(e.velocity.x, e.velocity.z).length() < 0.25:
			continue
		ripple(e.global_position, 1.3)
		Sfx.play_any("step_water", 3, -7.0 - d * 1.1)


## Krąg na wodzie.
func ripple(where: Vector3, strength := 1.0) -> void:
	_rings[_next_ring] = Vector4(where.x, where.z, 0.0, strength)
	_next_ring = (_next_ring + 1) % RINGS


## Kto jest pod celownikiem: najbliższy, przez którego przechodzi promień wzroku. slack: o ile metrów wolno chybić.
func sighted(reach: float, slack := 0.16) -> Enemy:
	slack += 0.10 if Game.pad else 0.0  # gałką celuje się trudniej
	var from := at()
	var d := way()
	var best: Enemy = null
	for e in _world.enemies:
		var low := e.aim_point() + Vector3.UP * e.aim_height()
		var high := low
		if e.upright():
			low = e.global_position + Vector3(0, 0.45, 0)
			high = Vector3(low.x, maxf(high.y + 0.45, 0.9), low.z)
		var closest := Geometry3D.get_closest_points_between_segments(from, from + d * reach, low, high)
		var along := from.distance_to(closest[0])
		if along < reach and closest[0].distance_to(closest[1]) < (0.26 if e.upright() else 0.45) + slack + 0.012 * along and _world.sees(from, closest[1] + Vector3.UP * 0.2):
			best = e
			reach = along
	return best


## Część leżącego ciała, na którą patrzy Marek, i miejsce na niej. A gdy patrzy obok, najbliższy kawałek tego ciała.
func touched(e: Enemy) -> Array:
	var feet := _world.player.global_position
	var from := at()
	var best := []
	var near := []
	var miss := GRAZE
	var gap := INF
	var limbs := e.limbs()
	for part: String in limbs:
		for i in limbs[part].size() - 1:
			var a: Vector3 = limbs[part][i]
			var b: Vector3 = limbs[part][i + 1]
			var pair := Geometry3D.get_closest_points_between_segments(from, from + way() * 4.0, a, b)
			if pair[0].distance_to(pair[1]) < miss:
				miss = pair[0].distance_to(pair[1])
				best = [part, pair[1]]
			var p := Geometry3D.get_closest_point_to_segment(feet, a, b)
			if _flat(p, feet) < gap:
				gap = _flat(p, feet)
				near = [part, p]
	return best if best else near


## Leżący w zasięgu broni białej: najpierw ten, na którego Marek patrzy, a potem ten, który leży tuż przed nim.
func underfoot(reach: float) -> Enemy:
	var feet := _world.player.global_position
	var best: Enemy = null
	var score := INF
	for e in _world.enemies:
		if not e.lying():
			continue
		var p: Vector3 = touched(e)[1]
		var gap := _flat(p, feet)
		if gap > reach:
			continue
		var miss := (p - at()).cross(way()).length() if (p - at()).dot(way()) > 0.0 else INF
		var to := p - feet
		to.y = 0.0
		if miss > GRAZE and gap > 0.4 and _world.player.facing().dot(to.normalized()) < 0.5:
			continue
		if minf(miss, 10.0 + gap) < score:
			score = minf(miss, 10.0 + gap)
			best = e
	return best


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
