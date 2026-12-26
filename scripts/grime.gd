class_name Grime
extends RefCounted
## Krew na ubraniu bohatera. Każdy bryzg to plama w miejscu, które pamięta, skąd trysnęło: najpierw mokra i czerwona,
## potem coraz ciemniejsza, aż zaschnie na brązowo. Sama już nie schodzi, więc po wielu walkach bohater jest cały brudny.
## Plamy leżą w Game.grime, bo zapis gry i postać w ekwipunku też ich potrzebują, a maluje je shaders/character.gdshader.

const MOST := 24        # tyle plam maluje shader, następne powiększają te, które już są
const DRYING := 80.0    # po tylu sekundach świeża plama jest sucha
const REACH := 2.2      # z tak bliska krew trafionego dolatuje do bohatera
const MERGE := 0.09     # tak blisko siebie dwie plamy zlewają się w jedną
const BIGGEST := 0.20
const FACE := 1.50      # powyżej tej wysokości, na twarzy, plamy są małe

static var _fitted := {}  # siatka z pliku: ta sama siatka z zapamiętaną pozą spoczynkową

var _actor: Actor
var _skin := PackedVector3Array()     # wierzchołki ciała w pozie spoczynkowej
var _normals := PackedVector3Array()
var _since := 1.0


func _init(actor: Actor) -> void:
	_actor = actor
	for m: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if m.name == "body":
			var a := m.mesh.surface_get_arrays(0)
			_skin = a[Mesh.ARRAY_VERTEX]
			_normals = a[Mesh.ARRAY_NORMAL]
		m.mesh = _fit(m.mesh)
	paint()


## Dokłada do siatki położenie spoczynkowe każdego wierzchołka, bo inaczej plamy ślizgałyby się po ruszającym się ciele.
static func _fit(mesh: Mesh) -> Mesh:
	if _fitted.values().has(mesh):
		return mesh
	if not _fitted.has(mesh):
		var out := ArrayMesh.new()
		for i in mesh.get_surface_count():
			var a := mesh.surface_get_arrays(i)
			var rest := PackedFloat32Array()
			for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
				rest.append_array([v.x, v.y, v.z])
			a[Mesh.ARRAY_CUSTOM0] = rest
			var flags: int = Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, flags | (mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS))
		_fitted[mesh] = out
	return _fitted[mesh]


## Krew tryska w punkcie from. direction to kierunek, w którym leci: ku bohaterowi brudzi mocniej niż od niego.
func splash(from: Vector3, amount: int, direction := Vector3.ZERO, green := false) -> void:
	var here := _actor.global_position
	var away := Vector3(from.x - here.x, 0.0, from.z - here.z)
	var gap := away.length()
	if gap > REACH:
		return
	var own := gap < 0.35  # to jego własna rana
	var power := clampf(amount / 15.0, 0.3, 1.8) * (1.0 if own else 1.0 - 0.65 * gap / REACH)
	if not own and direction.length() > 0.1 and direction.normalized().dot(away.normalized()) > 0.3:
		power *= 0.75
	var side := _actor.global_basis.inverse() * (_actor.facing() if own else away.normalized())
	for i in 1 + int(power * 3.0):
		_add(_spot(side, clampf(from.y + randf_range(-0.45, 0.25), 0.25, 1.68)), randf_range(0.05, 0.075) + 0.075 * power * randf(), green)
	paint()


## Wdepnął w kałużę: brudzi się sam but, a kolejne kroki odświeżają te same dwie plamy, na nosku i na pięcie.
func soak_shoe(left: bool, green: bool) -> void:
	for at: Vector3 in _shoe(left):
		var old: Array = Game.grime.filter(func(s: Dictionary) -> bool: return at.distance_to(s["at"]) < 0.03)
		if old:
			old[0]["wet"] = 1.0
			old[0]["green"] = green
		elif Game.grime.size() < MOST:
			Game.grime.append({"at": at, "size": 0.05, "wet": 1.0, "green": green})
	paint()


## Czubek i pięta buta w pozie spoczynkowej, tuż nad podeszwą. +X to lewa strona.
func _shoe(left: bool) -> Array[Vector3]:
	var toe := Vector3(0, 0, -INF)
	var heel := Vector3(0, 0, INF)
	for v in _skin:
		if v.y < 0.08 and (v.x > 0.0) == left:
			toe = v if v.z > toe.z else toe
			heel = v if v.z < heel.z else heel
	return [toe.lerp(heel, 0.15), heel]


## Miejsce na ciele po stronie side i mniej więcej na wysokości height.
func _spot(side: Vector3, height: float) -> Vector3:
	var best := Vector3(0, height, 0)
	var most := -INF
	for i in 40:
		var k := randi() % _skin.size()
		var score := _normals[k].dot(side) - 3.0 * absf(_skin[k].y - height) + 0.5 * randf()
		if score > most:
			most = score
			best = _skin[k]
	return best


func _add(at: Vector3, size: float, green: bool) -> void:
	if at.y > FACE:
		size = minf(size, 0.06)
	var near: Dictionary = {}
	for s: Dictionary in Game.grime:
		if near.is_empty() or at.distance_to(s["at"]) < at.distance_to(near["at"]):
			near = s
	if near and (Game.grime.size() >= MOST or at.distance_to(near["at"]) < MERGE):
		near["size"] = minf(sqrt(near["size"] ** 2 + size ** 2), BIGGEST if near["at"].y < FACE else 0.10)
		near["wet"] = 1.0
		near["green"] = green
	else:
		Game.grime.append({"at": at, "size": size, "wet": 1.0, "green": green})


func dry(delta: float) -> void:
	for s: Dictionary in Game.grime:
		s["wet"] = maxf(0.0, s["wet"] - delta / DRYING)
	_since += delta
	if _since > 0.25:
		_since = 0.0
		paint()


func wash() -> void:
	Game.grime.clear()
	paint()


func paint() -> void:
	var at := PackedVector4Array()
	var more := PackedVector2Array()
	for s: Dictionary in Game.grime:
		at.append(Vector4(s["at"].x, s["at"].y, s["at"].z, s["size"]))
		more.append(Vector2(s["wet"], float(s["green"])))
	at.resize(MOST)
	more.resize(MOST)
	_actor.material.set_shader_parameter("grime_count", mini(Game.grime.size(), MOST))
	_actor.material.set_shader_parameter("grime_at", at)
	_actor.material.set_shader_parameter("grime_more", more)
