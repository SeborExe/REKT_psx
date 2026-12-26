class_name Footprints
extends MultiMeshInstance3D
## Krwawe ślady butów. Kto wdepnie w kałużę, ten przez kilkanaście kroków zostawia odciski, każdy słabszy od poprzedniego.
## Wszystkie rysują się jednym poleceniem, a gdy minie im czas, bledną i zwalniają miejsce następnym.

const SHADER := preload("res://shaders/footprint.gdshader")
const MOST := 64          # tyle odcisków naraz, potem znikają najstarsze
const STAYS := 22.0       # tyle sekund odcisk jest wyraźny
const FADES := 8.0        # a przez tyle blednie
const FADING := 0.80      # tyle krwi zostaje na bucie po każdym kroku
const LEAST := 0.13       # przy tak małej ilości but jest już czysty
const SPLASH := 0.6       # tyle zbiera się ze świeżych bryzgów, bo kałuża daje 1
const SIZE := Vector2(0.19, 0.40)  # trochę większe od buta, bo z daleka odcisk ma ledwie kilka pikseli
const BLOOD := Color(0.36, 0.022, 0.022)
const ICHOR := Color(0.21, 0.37, 0.04)

var world: World

var _wet := [0.0, 0.0]    # krew na prawym i lewym bucie
var _green := [false, false]
var _prints: Array[Dictionary] = []  # numer w siatce to miejsce na liście
var _under := {}          # odcisk pod stopą, która jeszcze na nim stoi
var _last := Vector3.INF  # gdzie stanęła poprzednia stopa
var _next := 0
var _since := 0.0


func _init(owner_world: World) -> void:
	world = owner_world
	var sole := PlaneMesh.new()
	sole.size = SIZE
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("sole", load("res://assets/ui/slad.png"))
	m.render_priority = -9  # nad kałużą, a pod postaciami
	sole.material = m
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = sole
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	custom_aabb = AABB(Vector3(-500, -1, -500), Vector3(1000, 2, 1000))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	set_process(false)


## Stopa właśnie dotknęła ziemi. Stawia ją ta, która jest dalej w stronę ruchu, a druga się wtedy odrywa i odsłania swój odcisk.
func step(who: Player) -> void:
	if _under:
		_leave(_under)
		_under = {}
	var way := who.velocity.normalized()
	var feet: Array[Vector3] = [who.bone_position("foot.R"), who.bone_position("foot.L")]
	var i := int((feet[1] - feet[0]).dot(way) > 0.0)
	var at := feet[i] + who.facing() * 0.07
	at.y = 0.0
	if at.distance_to(_last) > 1.6:  # dopiero ruszył albo jest już w innym miejscu
		_last = Vector3(who.position.x, 0, who.position.z)
	var found := _blood_at(_last, at)
	_last = at
	for foot in 2:  # druga stopa zahacza o brzeg, więc też się brudzi, tylko trochę mniej
		var much := found.x * (1.0 if foot == i else 0.8)
		if much > _wet[foot]:
			_wet[foot] = much
			_green[foot] = found.y > 0.5
			who.grime.soak_shoe(foot == 1, _green[foot])
	if _wet[i] > 0.0 and _blood_at(at, at).x < 1.0:  # w samej kałuży odcisku nie widać
		_under = {"at": at, "yaw": who.yaw + (0.14 if i == 1 else -0.14), "left": i == 1, "color": ICHOR if _green[i] else BLOOD, "power": minf(_wet[i] * 1.1, 1.0), "age": 0.0}
		_wet[i] *= FADING
		if _wet[i] < LEAST:
			_wet[i] = 0.0


## Krew na drodze jednego kroku. x: ile zbierze but, y: 1, gdy to krew pająka.
func _blood_at(from: Vector3, to: Vector3) -> Vector2:
	var a := Vector2(from.x, from.z)
	var b := Vector2(to.x, to.z)
	for s in world.pools:
		var middle := Vector2(s.position.x, s.position.z)
		if Geometry2D.get_closest_point_to_segment(middle, a, b).distance_to(middle) < s.pixel_size * 32.0 * s.scale.x * 0.66:  # dalej od środka obrazek kałuży jest już pusty
			return Vector2(1.0, float(s.get_meta("green")))
	for s in world.stains.all:
		if s["age"] >= Stains.DRYING or s["power"] < 0.5:
			continue
		var tip: Vector3 = s["at"] + s["way"] * s["reach"] * 0.6
		if Geometry2D.get_closest_point_to_segment(b, Vector2(s["at"].x, s["at"].z), Vector2(tip.x, tip.z)).distance_to(b) < 0.3:
			return Vector2(SPLASH, float(s["green"]))
	return Vector2.ZERO


func _leave(p: Dictionary) -> void:
	var shape := Basis(Vector3.UP, p["yaw"] + PI) * Basis.from_scale(Vector3(-1.0 if p["left"] else 1.0, 1, 1))  # nos obrazka patrzy w -Z
	if _next < _prints.size():
		_prints[_next] = p
	else:
		_prints.append(p)
		multimesh.visible_instance_count = _prints.size()
	multimesh.set_instance_transform(_next, Transform3D(shape, Vector3(p["at"].x, 0.018 + 0.0001 * (_next % 8), p["at"].z)))
	_show(_next)
	_next = (_next + 1) % MOST
	set_process(true)


func _show(i: int) -> void:
	var p := _prints[i]
	var dried := clampf(p["age"] / STAYS, 0.0, 1.0)
	var c: Color = p["color"].darkened(0.45 * dried)
	c.a = p["power"] * clampf((STAYS + FADES - p["age"]) / FADES, 0.0, 1.0)
	multimesh.set_instance_color(i, c)


## Cztery razy na sekundę wystarczy, bo ślady bledną powoli.
func _process(delta: float) -> void:
	_since += delta
	if _since < 0.25:
		return
	var alive := false
	for i in _prints.size():
		var p := _prints[i]
		if p["age"] < STAYS + FADES:
			p["age"] += _since
			_show(i)
			alive = true
	_since = 0.0
	if not alive:
		_forget()


func _forget() -> void:
	_prints.clear()
	_next = 0
	multimesh.visible_instance_count = 0
	set_process(false)


func clear() -> void:
	_wet = [0.0, 0.0]
	_under = {}
	_forget()


## Ile odcisków jeszcze widać.
func count() -> int:
	return _prints.filter(func(p: Dictionary) -> bool: return p["age"] < STAYS + FADES).size()
