class_name World
extends Node3D
## Salt Town: tła z głębią, stałe kamery ze strefami, kolizje, postacie i miejsca do zbadania.
## Dane pochodzą z data/world.json i data/rooms.json, które generują tools/blender/render.py i rooms.py.
## Wnętrza stoją w tym samym świecie, tylko daleko od miasteczka.

const BG_SHADER := preload("res://shaders/background.gdshader")
const BG_PATH := "res://assets/backgrounds/%s.png"
const MAP_ORIGIN := Vector2(644, 638)  # fontanna, środek świata
const MAP_SCALE := 0.16                # metry na piksel mapy
const FIRES := 6         # tyle ognisk naraz zna shader tła
const BURNS := 8.0       # tyle sekund płonie ten, w kogo trafiła butelka
const OUT := 2
const HOLE := 3
const BEAT := 1.15       # co tyle sekund bije serce jaskini, a we wściekłości co RAGE
const RAGE := 0.62
const HEAT := 1.7        # i tyle życia traci na sekundę
const SHADOWS := 6
const WALLS := 14        # tyle ścian w pobliżu latarki zna shader tła
const BODIES := 5        # i tyle postaci, które rzucają w jej świetle cień
const TORCH := 15.0       # siła latarki
const AWAKE_RANGE := 30.0              # dalsze postacie stoją w miejscu
const RIFLE := 6.0                     # tyle strzałów z rewolweru jest warta kula ze strzelby myśliwskiej
const SPREAD := 0.24                   # pół kąta, w którym rozchodzi się śrut
const CELL := 0.4                      # oczko siatki, po której szybcy przeciwnicy szukają drogi
const GIRTH := 0.28                    # tyle miejsca potrzebuje najgrubszy z nich
const GIRTH_INDOORS := 0.36            # w pokojach przejścia są węższe
const ROOM_SIZE := 20.0                 # tak daleko od środka pokoju wciąż jest się w pokoju, chyba że pokój podaje własny obszar (area w rooms.json)
const BLIND := 0.2                     # bok oczka w data/blind.json
const WOOD := [Rect2(478, 625, 66, 29), Rect2(534, 643, 60, 28), Rect2(511, 673, 53, 11), Rect2(741, 511, 29, 48), Rect2(729, 212, 22, 50)]

signal interacted(spot: Dictionary)
signal player_died
signal player_poisoned(now: bool)
signal place_found(number: int)

static var _data := {}
static var _areas := {}  # pokój: prostokąt, który zajmuje w świecie
static var _walls := {}  # pokój: patrz walls_of()
static var _smoke: Texture2D
static var _blind := {}  # kamera: miejsca, w których nie widać z niej Marka, i kamera, która go tam pokaże

var camera: Camera3D
var camera_name := ""
var camera_locked := false
var changed := {}          # ujęcie: inne tło, gdy coś się w tym miejscu zmieniło
var hearth := 0           # stan domu przy placu, ten sam co w tools/blender/houses.py: 0 pali się, OUT zgasł, HOLE w kominku jest dziura
var late := false          # Marek ocknął się po zmroku, więc przez okna nie wpada już dzienne światło
var rage := 0.0            # jak bardzo jaskinia nie chce kogoś wypuścić
var dim := 1.0             # w zbliżeniach latarka świeci słabiej, bo inaczej wypaliłaby obraz
var hush := false          # serce na chwilę staje
var bulges: Array[Vector4] = []  # miejsca, w których coś pcha się przez żywą ścianę
var player: Player
var enemies: Array[Enemy] = []
var unseen := false     # konsola: przeciwnicy nie widzą gracza
var gibs: Array[Gib] = []
var blazes: Array[Blaze] = []  # ogień na ziemi
var stains := Stains.new()  # krew na ścianach, podłodze i meblach
var spots: Array[Dictionary] = []
var pools: Array[Sprite3D] = []  # kałuże krwi, w które można wdepnąć
var footprints: Footprints
var shots := 0           # ile razy padł strzał: w willi słychać go na całym piętrze
var eyes: Eyes           # widok z oczu Marka w jaskini pod basenem

var _quad: MeshInstance3D

var _bg: ShaderMaterial
var _room := {}  # pokój, który pokazuje kamera, pusty na dworze
var _cams := {}
var _lights: Array[Dictionary] = []
var _flicker := 1.0
var _flicker_target := 1.0
var _flicker_timer := 0.0
var _heart := 0.0
var _beat_at := 0.5      # w którym miejscu między uderzeniami jest serce
var _flash := 0.0
var _flash_pos := Vector3.ZERO
var _fires: Array[Dictionary] = []
var _pulse := 0.0
var _occluders: Array[Rect2] = []
var _torch := 0.0        # 0: zgaszona, 1: świeci; pośrodku żarówka się rozgrzewa
var _halo: MeshInstance3D  # blask szkła, gdy latarka patrzy w kamerę
var _sparks := {}
var _paths := {}  # którędy da się przejść: siatka miasteczka pod "", siatki pokoi pod ich nazwami
var _props := {}
var _door := {}            # drzwi, które ktoś właśnie otwiera: patrz open_door()


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string("res://data/world.json"))
		var inside: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/rooms.json"))
		_data["rooms"] = inside["rooms"]
		for room: String in _data["rooms"]:
			_data["rooms"][room]["name"] = room
			if _data["rooms"][room].has("area"):
				var a: Array = _data["rooms"][room]["area"]
				_areas[room] = Rect2(a[0], a[1], a[2] - a[0], a[3] - a[1]).abs()
		_data["cameras"].merge(inside["cameras"])
		for list: String in ["lights", "colliders", "occluders"]:
			_data[list].append_array(inside[list])
	return _data


## Pokój, w którym leży punkt, albo pusty słownik.
static func room_at(p: Vector3) -> Dictionary:
	for room: Dictionary in data()["rooms"].values():
		if _areas.has(room["name"]):
			if (_areas[room["name"]] as Rect2).has_point(Vector2(p.x, p.z)):
				return room
		elif vec(room["offset"]).distance_to(p) < ROOM_SIZE:
			return room
	return {}


## Nazwa pokoju, w którym leży punkt, albo "".
static func room_name(p: Vector3) -> String:
	return room_at(p).get("name", "")


## Miejsce w pokoju, podane w metrach od jego środka: x na wschód, y na północ.
static func in_room(room: String, at: Vector2) -> Vector2:
	var o := vec(data()["rooms"][room]["offset"])
	return Vector2(o.x + at.x, o.z - at.y)


## Kawałki ścian w pokoju, po których może chodzić pająk: skąd, dokąd, w którą stronę jest pokój i jak wysoko wolno wejść.
static func walls_of(room: String) -> Array[Dictionary]:
	if not _walls.has(room):
		var list: Array[Dictionary] = []
		var middle := vec(data()["rooms"][room]["offset"]) if room != "" else Vector3.ZERO
		for w: Array in Story.ROOMS.get(room, {}).get("walls", []):
			var a := in_room(room, w[0])
			var b := in_room(room, w[1])
			var from := Vector3(a.x, 0, a.y)
			var to := Vector3(b.x, 0, b.y)
			var out := Vector3.UP.cross((to - from).normalized())
			list.append({"from": from, "to": to, "normal": out if out.dot(middle - from) > 0.0 else -out, "top": w[2] if w.size() > 2 else 1.7})
		_walls[room] = list
	return _walls[room]


static func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## Piksel mapy na położenie w świecie (x, z).
static func px(p: Vector2) -> Vector2:
	return (p - MAP_ORIGIN) * MAP_SCALE


static func map_px(p: Vector3) -> Vector2:
	var room := room_at(p)
	if not room.is_empty():
		return Vector2(room["map"][0], room["map"][1])
	return Vector2(p.x, p.z) / MAP_SCALE + MAP_ORIGIN


func build() -> void:
	var d := data()
	relight()
	for cam_name: String in d["cameras"]:
		var c: Dictionary = d["cameras"][cam_name]
		if not c["zone"].is_empty():
			_cams[cam_name] = c
	_build_camera()
	_build_colliders(d["colliders"], d["occluders"])
	_build_paths(d["colliders"])
	footprints = Footprints.new(self)
	add_child(footprints)
	eyes = Eyes.new(self)
	add_child(eyes)


## Lampy, które świecą na postacie. Światło z okien zależy od pory, a blask kominka od stanu domu.
func relight() -> void:
	_lights.clear()
	for l: Dictionary in data()["lights"]:
		var home: bool = l.has("pos") and room_name(vec(l["pos"])) in ["dom", "pietro"]
		var crypt: bool = l.has("stan") and l.has("pos") and room_name(vec(l["pos"])) == "podziemia"
		if crypt and l["stan"] != int(Game.flags.get("crypt_dark", false)):  # świece w komorze są w danych dwa razy: z medalionem i bez niego. Stoją na ziemi, więc na postać świecą mocniej, niż by wynikało z odległości
			continue
		var gone: Array = l["bez"] if l.get("bez") is Array else [l.get("bez", -1)]
		if home and (gone.has(float(hearth)) or l.get("stan", float(hearth)) != hearth):
			continue
		_lights.append({"pos": vec(l["pos"]), "color": vec(l["color"]), "power": l["power"] * (3.0 if crypt else 1.0) * (Eyes.GLOOM if eyes and eyes.active and l.has("ukryte") else 1.0) * (l.get("day", 1.0) if Game.day() and not late else 1.0), "flicker": l["flicker"]})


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
	_quad = quad
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	camera.environment = env


func _build_colliders(list: Array, occluders: Array) -> void:
	var walls := _body(1)
	for c: Array in list:
		if c[0] == "r":
			walls.add_child(_box(c.slice(1)))
		else:
			var shape := CollisionShape3D.new()
			var cylinder := CylinderShape3D.new()
			cylinder.radius = c[3]
			cylinder.height = 4.0
			shape.shape = cylinder
			shape.position = Vector3(c[1], 2.0, c[2])
			walls.add_child(shape)
	var blockers := _body(2)  # tylko budynki zasłaniają światło i strzały
	for r: Array in occluders:
		var flat := Rect2(r[0], r[1], r[2] - r[0], r[3] - r[1]).abs()
		var thin := minf(0.12, 0.35 * minf(flat.size.x, flat.size.y))  # ściana na obrazku nie zawsze stoi co do centymetra w tym samym miejscu
		_occluders.append(flat.grow(-thin))
		blockers.add_child(_box(r))


func _build_paths(list: Array) -> void:
	_paths[""] = _grid(Rect2(-130, -130, 260, 260), CELL, GIRTH, list)
	for room: Dictionary in data()["rooms"].values():
		var o := vec(room["offset"])
		_paths[room["name"]] = _grid(_areas.get(room["name"], Rect2(o.x - 12.0, o.z - 12.0, 24, 24)), CELL / 2.0, GIRTH_INDOORS, list)
		_wall_off(_paths[room["name"]], Vector2(room["start"][0], room["start"][1]))


func _grid(area: Rect2, cell: float, girth: float, list: Array) -> AStarGrid2D:
	var grid := AStarGrid2D.new()
	grid.region = Rect2i((area.position / cell).round(), (area.size / cell).round())
	grid.cell_size = Vector2(cell, cell)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for c: Array in list:
		var r := Rect2(c[1], c[2], c[3] - c[1], c[4] - c[2]) if c[0] == "r" else Rect2(c[1] - c[3], c[2] - c[3], c[3] * 2.0, c[3] * 2.0)
		if not r.intersects(area):
			continue
		r = r.grow(girth)
		var from := Vector2i((r.position / cell).ceil())
		var to := Vector2i((r.end / cell).floor())
		grid.fill_solid_region(Rect2i(from, to - from + Vector2i.ONE).intersection(grid.region))
	return grid


## Coś, czego nie ma w danych pokoju, stanęło na drodze: potwory i scenki zaczynają to obchodzić.
## Oddaje zajęte oczka siatki, żeby unbar() mogło je zwolnić, gdy rzecz pojedzie dalej.
func bar(at: Vector3, radius: float) -> Array[Vector2i]:
	var grid: AStarGrid2D = _paths[World.room_name(at)]
	var r := Rect2(at.x, at.z, 0, 0).grow(radius + GIRTH_INDOORS)
	var from := Vector2i((r.position / grid.cell_size).ceil())
	var to := Vector2i((r.end / grid.cell_size).floor())
	var taken: Array[Vector2i] = []
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			var c := Vector2i(x, y)
			if grid.is_in_boundsv(c) and not grid.is_point_solid(c):
				grid.set_point_solid(c)
				taken.append(c)
	return taken


func unbar(room: String, taken: Array[Vector2i]) -> void:
	for c in taken:
		_paths[room].set_point_solid(c, false)


## Zostawia tylko to, dokąd da się dojść od wejścia. Bez tego za najbliższe wolne miejsce uchodziłaby pustka za ścianą albo kąt za ławką.
func _wall_off(grid: AStarGrid2D, start: Vector2) -> void:
	var first := _open_cell(grid, Vector3(start.x, 0, start.y))
	if first == Vector2i.MAX:
		return
	var reached := {}
	var queue: Array[Vector2i] = [first]
	while queue:
		var q: Vector2i = queue.pop_back()
		if reached.has(q) or not grid.is_in_boundsv(q) or grid.is_point_solid(q):
			continue
		reached[q] = true
		for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			queue.append(q + side)
	grid.fill_solid_region(grid.region)
	for q: Vector2i in reached:
		grid.set_point_solid(q, false)


## Droga przez miasteczko albo pokój jako kolejne punkty. Pusta, gdy jej nie ma.
func route(from: Vector3, to: Vector3) -> PackedVector2Array:
	var grid: AStarGrid2D = _paths[World.room_name(from)]
	var a := _open_cell(grid, from)
	var b := _open_cell(grid, to)
	if a == Vector2i.MAX:  # wcisnął się w kąt za ławką, więc szuka wyjścia dalej
		a = _open_cell(grid, from, 9)
	if b == Vector2i.MAX:
		b = _open_cell(grid, to, 9)
	if a == Vector2i.MAX or b == Vector2i.MAX:
		return []
	return grid.get_point_path(a, b)


## Najbliższe wolne oczko siatki, z którego da się gdzieś dojść.
func _open_cell(grid: AStarGrid2D, p: Vector3, reach := 3) -> Vector2i:
	var c := Vector2i((Vector2(p.x, p.z) / grid.cell_size).round())
	var near: Array[Vector2i] = []
	for x in range(-reach, reach + 1):
		for y in range(-reach, reach + 1):
			var q := c + Vector2i(x, y)
			if grid.is_in_boundsv(q) and not grid.is_point_solid(q):
				near.append(q)
	near.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return (a - c).length_squared() < (b - c).length_squared())
	var pocket := {}
	for q in near:
		if not pocket.has(q) and not _is_pocket(grid, q, pocket):
			return q
	return Vector2i.MAX


## Najbliższe miejsce, z którego da się dojść do reszty pokoju, albo Vector3.INF.
func open_spot(from: Vector3) -> Vector3:
	var grid: AStarGrid2D = _paths[World.room_name(from)]
	var c := _open_cell(grid, from, 9)
	return Vector3.INF if c == Vector2i.MAX else Vector3(c.x * grid.cell_size.x, 0, c.y * grid.cell_size.y)


## Kilka oczek zamkniętych między murkami, na przykład za ławką. Dopisuje je do pocket.
func _is_pocket(grid: AStarGrid2D, from: Vector2i, pocket: Dictionary) -> bool:
	var seen := {from: true}
	var queue: Array[Vector2i] = [from]
	while queue:
		var q: Vector2i = queue.pop_back()
		for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n := q + side
			if not seen.has(n) and grid.is_in_boundsv(n) and not grid.is_point_solid(n):
				seen[n] = true
				queue.append(n)
		if seen.size() > 60:
			return false
	pocket.merge(seen)
	return true


func _body(layer: int) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = layer
	b.collision_mask = 0
	add_child(b)
	return b


func _box(r: Array) -> CollisionShape3D:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(r[2] - r[0], 4.0, r[3] - r[1])
	shape.shape = box
	shape.position = Vector3((r[0] + r[2]) / 2.0, 2.0, (r[1] + r[3]) / 2.0)
	return shape


func add_player(at: Vector3, yaw: float) -> void:
	player = Player.new()
	add_child(player)
	player.setup("hero", self)
	player.grime = Grime.new(player)
	player.position = at
	player.yaw = yaw
	player.play("idle")
	player.hold(Game.weapon)
	player.fired.connect(_on_fired)
	player.struck.connect(_on_struck)
	player.threw.connect(func(from: Vector3, to: Vector3) -> void: Firebomb.toss(self, from, to))
	player.died.connect(func() -> void: player_died.emit())
	player.poisoned.connect(player_poisoned.emit)
	_choose_camera()


## kind: "zombie", "pig", "butcher", "meat", "spider", "mute" albo "doctor", mode: patrz Enemy.begin, model: który z zombie.
func add_enemy(kind: String, id: String, at: Vector2, yaw_deg: float, mode := "wander", model := 0) -> Enemy:
	var e: Enemy = {"zombie": Zombie, "pig": Pig, "butcher": Butcher, "meat": Meat, "spider": Spider, "mute": Mute, "haunt": Haunt, "doctor": Doctor}[kind].new()
	add_child(e)
	e.setup(Zombie.MODELS[model % Zombie.MODELS.size()] if kind == "zombie" else "mute" if kind == "haunt" else kind, self)
	e.kind = kind
	e.id = id
	e.position = Vector3(at.x, 0, at.y)
	e.home = e.position
	e.start = e.position
	e.yaw = deg_to_rad(yaw_deg)
	e.begin(mode)
	enemies.append(e)
	return e


## Rzecz, którą widać na miejscu, dopóki gracz jej nie zabierze. Leży tak, jak mówi place.
func add_prop(id: String, model: String, place: Transform3D) -> void:
	var g := Gib.new()
	add_child(g)
	g.place(model)
	g.transform = place
	gibs.append(g)
	_props[id] = g


func remove_prop(id: String) -> void:
	if _props.has(id):
		gibs.erase(_props[id])
		_props[id].queue_free()
		_props.erase(id)


## Postać, która nie ma własnego rozumu: ciało albo ktoś w scence.
func add_figure(model: String, animation: String, at: Vector2, yaw_deg: float) -> Actor:
	var a := Actor.new()
	add_child(a)
	a.setup(model, self, false)
	a.position = Vector3(at.x, 0, at.y)
	a.yaw = deg_to_rad(yaw_deg)
	a.play(animation)
	a.animate(1.0)
	a.set_meta("figure", model)
	return a


func add_corpse(model: String, animation: String, at: Vector2, yaw_deg: float) -> void:
	add_figure(model, animation, at, yaw_deg)
	pool_of_blood(Vector3(at.x, 0, at.y), 0.75, false)


func figure(model: String) -> Actor:
	for a in actors():
		if a.get_meta("figure", "") == model and not a.is_queued_for_deletion():
			return a
	return null


## spot: id, at (Vector2), r (zasięg), spark (czy błyska), spark_at (gdzie na mapie, jeśli nie w at), lit (flaga, po której błysk czeka jeszcze na światło latarki).
func add_spot(spot: Dictionary) -> void:
	spots.append(spot)
	if spot.get("spark", false):
		var s := Sprite3D.new()
		s.texture = _spark_texture()
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		var p: Vector2 = px(spot["spark_at"]) if spot.has("spark_at") else spot["at"]
		s.position = Vector3(p.x, spot.get("height", 0.8), p.y)
		s.visible = false
		if spot.has("lit") and not Game.flags.get(spot["id"] + "_lit", false):
			s.set_meta("lit", spot["lit"])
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
func _in_zone(cam_name: String, p: Vector3, kind: String) -> bool:
	for r: Array in _cams[cam_name][kind]:
		if p.x >= r[0] and p.x <= r[2] and p.z >= r[1] and p.z <= r[3]:
			return true
	return false


## Kamera zostaje, dopóki gracz jest w jej szerszej strefie "hold", żeby na granicy nic nie migało.
## Tam, gdzie Marek wyszedłby poza kadr albo schował się za czymś, pokazuje go inna kamera. Takie miejsca wylicza tools/check_cameras.py.
func camera_for(p: Vector3, current := "") -> String:
	var wanted := _zone_camera(p, current)
	if not blind().has(wanted):
		return wanted
	var table: Dictionary = blind()[wanted]
	var c := Vector2i(roundi(p.x / BLIND), roundi(p.z / BLIND))
	var better: String = table.get("%d,%d" % [c.x, c.y], "")
	if better != "":
		return better
	if current != wanted and _cams.has(current) and _in_frame(current, p):  # wraca dopiero o krok dalej, żeby na granicy nic nie migało
		for x in range(-2, 3):
			for y in range(-2, 3):
				if table.get("%d,%d" % [c.x + x, c.y + y], "") == current:
					return current
	return wanted


func _zone_camera(p: Vector3, current: String) -> String:
	if _cams.has(current) and _in_zone(current, p, "hold"):
		return current
	for cam_name: String in _cams:
		if _in_zone(cam_name, p, "zone"):
			return cam_name
	return current


## Czy głowa kogoś, kto tu stoi, mieści się w kadrze tej kamery.
func _in_frame(cam_name: String, p: Vector3) -> bool:
	return cam_name != camera_name or camera.is_position_in_frustum(p + Vector3.UP * 1.45)


static func blind() -> Dictionary:
	if _blind.is_empty():
		_blind = JSON.parse_string(FileAccess.get_file_as_string("res://data/blind.json"))
	return _blind


## Kamera, z której najlepiej widać kogoś, kto stoi w danym miejscu. Do scenek, więc strefy mają mniejsze znaczenie niż kadr.
func camera_on(p: Vector3) -> String:
	var best := camera_name
	var nearest := 1e9
	for cam_name: String in _cams:
		var c: Dictionary = _cams[cam_name]
		var from := vec(c["pos"])
		var eye := Basis(vec(c["right"]), vec(c["up"]), vec(c["back"])).inverse() * (p + Vector3.UP - from)
		var half := tan(deg_to_rad(c["fov"]) / 2.0)
		if eye.z > -2.0 or absf(eye.x / eye.z) > half * 1.1 or absf(eye.y / eye.z) > half * 0.62:
			continue
		if not (_in_zone(cam_name, p, "zone") or _in_zone(cam_name, p, "hold")) or not sees(from, p + Vector3.UP):
			continue
		if from.distance_to(p) < nearest:
			nearest = from.distance_to(p)
			best = cam_name
	return best


func _choose_camera() -> void:
	if camera_locked:
		return
	if eyes.wanted():
		if not eyes.active:
			camera_name = ""
			dim = 1.0
			_room = World.room_at(player.position)
			_quad.visible = false
			eyes.enter()
		return
	var wanted := camera_for(player.global_position, camera_name)
	if wanted != camera_name and wanted != "":
		set_camera(wanted)


const WIDE_OPEN := 1.45       # o tyle radianów odchyla się skrzydło

## Otwiera drzwi w obrazku: te z pokoju room, które są najbliżej miejsca near. Skrzydło odchyla się w głąb muru, więc z każdej strony wygląda to tak samo dobrze.
func open_door(room: String, near: Vector3, time := 0.55) -> bool:
	var best := {}
	for d: Dictionary in data()["rooms"].get(room, {}).get("doors", []):
		if vec(d["at"]).distance_to(near) < (vec(best["at"]).distance_to(near) if best else 2.5):
			best = d
	if best.is_empty():
		return false
	if _door.get("is", {}) != best:
		_door = {"is": best, "open": 0.0}
	_door["goal"] = 1.0
	_door["pace"] = 1.0 / maxf(time, 0.01)
	return true


func shut_door(time := 0.5) -> void:
	if _door:
		_door["goal"] = 0.0
		_door["pace"] = 1.0 / maxf(time, 0.01)


## Jak szeroko otwarte są drzwi, które ktoś ostatnio ruszył, od 0 do 1.
func door_open() -> float:
	return _door.get("open", 0.0)


func move_door(delta: float) -> void:
	if _door.is_empty():
		return
	_door["open"] = move_toward(_door["open"], _door["goal"], _door["pace"] * delta)
	var d: Dictionary = _door["is"]
	var at := vec(d["at"])
	_bg.set_shader_parameter("door_at", Vector4(at.x, at.y, at.z, WIDE_OPEN * smoothstep(0.0, 1.0, _door["open"])))
	var out := vec(d["out"])
	_bg.set_shader_parameter("door_out", Vector4(out.x, out.y, out.z, d["wide"] / 2.0))
	var side := vec(d["side"])
	_bg.set_shader_parameter("door_side", Vector4(side.x, side.y, side.z, d["high"]))
	_bg.set_shader_parameter("door_double", d["wide"] > 1.4)
	if _door["open"] == 0.0 and _door["goal"] == 0.0:
		_door = {}


func set_camera(cam_name: String) -> void:
	camera_name = cam_name
	dim = 1.0
	eyes.leave()
	_quad.visible = true
	var c: Dictionary = data()["cameras"][cam_name]
	camera.global_transform = Transform3D(Basis(vec(c["right"]), vec(c["up"]), vec(c["back"])), vec(c["pos"]))
	camera.fov = c["fov"]
	_room = data()["rooms"].get(c["room"], {})
	_bg.set_shader_parameter("water_level", -0.9 if _room.is_empty() or Story.ROOMS[_room["name"]].get("water", false) else -99.0)  # w domach nisko leżą tylko schody
	_bg.set_shader_parameter("mist", 0.0 if not _room.is_empty() else 0.22 if Game.day() else 0.35)
	_fog(_bg)
	var picture: String = changed.get(cam_name, cam_name)
	_bg.set_shader_parameter("image_on", load(BG_PATH % picture))
	var dim: String = picture + "_off"  # jest tylko tam, gdzie coś migocze: po zgaszonym ogniu już nie, a w kopalni dopiero po rozpaleniu pieców
	_bg.set_shader_parameter("image_off", load(BG_PATH % (dim if ResourceLoader.exists(BG_PATH % dim) else picture)))
	_bg.set_shader_parameter("depth_map", load(BG_PATH % (picture + "_depth")))
	_bg.set_shader_parameter("colour_map", load(BG_PATH % (picture + "_kolor")))
	_bg.set_shader_parameter("side_map", load(BG_PATH % (picture + "_strona")))
	_lights = _lights.filter(func(l: Dictionary) -> bool: return not l.get("fill", false))
	for f: Dictionary in c["fill"]:
		_lights.append({"pos": vec(f["pos"]), "color": vec(f["color"]), "power": f["power"], "flicker": false, "fill": true})
	stains.choose(camera)
	stains.paint(_bg)
	for a in actors():
		a.lit.refresh = 0.0
	for g in gibs:
		g.lit.refresh = 0.0


## W scenkach i na zbliżeniach świat stoi, więc przedmioty trzeba oświetlić od nowa ręcznie.
func relight_things() -> void:
	for g in gibs:
		g.lit.update(self, g.global_position + Vector3(0, 0.15, 0), 1.0)


## Klatka ruchu w scence: samo tło, bez głębi, bo nic przed nim wtedy nie chodzi. Klatki liczy tools/blender/render.py, frames().
func show_frame(picture: String, k: int) -> void:
	var image: Texture2D = load(BG_PATH % ("%s_%02d" % [picture, k]))
	_bg.set_shader_parameter("image_on", image)
	_bg.set_shader_parameter("image_off", image)


func actors() -> Array[Actor]:
	var out: Array[Actor] = []
	for n in get_children():
		if n is Actor:
			out.append(n)
	return out


# ------------------------------------------------------------------ światło ---
func active_lights() -> Array[Dictionary]:
	return _lights + _fires


## Ogień na ziemi i płonący przeciwnicy oświetlają tło i postacie. Shader tła zna najwyżej kilka takich miejsc, więc dostaje najbliższe kamery.
func _firelight(delta: float) -> void:
	for e in enemies:
		e.smoulder(delta)
	_fires.clear()
	var loud := 0.0
	for b in blazes:
		_fires.append({"pos": b.global_position + Vector3(0, 0.55, 0), "power": b.strength})
		loud = maxf(loud, b.strength * clampf(1.15 - b.global_position.distance_to(player.global_position) / 14.0, 0.0, 1.0))
	for e in enemies:
		if e.burning > 0.0:
			_fires.append({"pos": e.bone_position(e.heart) + Vector3(0, 0.2, 0), "power": clampf(e.burning, 0.0, 1.0) * 0.55})
			loud = maxf(loud, 0.6 * clampf(1.15 - e.global_position.distance_to(player.global_position) / 10.0, 0.0, 1.0))
	Sfx.blaze(loud)
	_fires.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["pos"].distance_squared_to(camera.global_position) < b["pos"].distance_squared_to(camera.global_position))
	_pulse += delta
	var shown: Array[Vector4] = []
	for i in _fires.size():
		var f := _fires[i]
		var k: float = f["power"] * (0.86 + 0.10 * sin(_pulse * 11.0 + i * 2.1) + 0.08 * sin(_pulse * 23.0 + i))
		shown.append(Vector4(f["pos"].x, f["pos"].y, f["pos"].z, k))
		f.merge({"color": Vector3(1.0, 0.50, 0.17), "power": 75.0 * k, "flicker": false, "fire": true}, true)
	shown.resize(FIRES)
	_bg.set_shader_parameter("fires", PackedVector4Array(shown))


## Latarka na piersi bohatera. Oświetla obrazek w tle, a postacie dostają jej światło przez Lit.
func _torchlight(delta: float) -> void:
	_torch = move_toward(_torch, 1.0 if player.torch_lit() else 0.0, delta * 9.0)
	var at := player.torch_point()
	var way := player.torch_way()
	_bg.set_shader_parameter("torch_at", Vector4(at.x, at.y, at.z, torch_power()))
	_bg.set_shader_parameter("torch_dir", way)
	if _halo == null:
		_halo = _make_halo()
	var to := camera.global_position - at
	var glare := pow(maxf(way.dot(to.normalized()), 0.0), 3.0) * _torch
	_halo.visible = glare > 0.02 and not eyes.active
	_halo.global_position = at + to.normalized() * 0.05
	_halo.scale = Vector3.ONE * (0.10 + 0.42 * glare * sqrt(dim)) * (1.0 + 0.05 * to.length())
	if _torch == 0.0:
		return
	var spot := Vector2(at.x, at.z)
	var near := _occluders.filter(func(r: Rect2) -> bool: return _gap(r, spot) < 13.0)
	near.sort_custom(func(a: Rect2, b: Rect2) -> bool: return _gap(a, spot) < _gap(b, spot))
	var walls := PackedVector4Array()
	for i in WALLS:
		walls.append(Vector4(near[i].position.x, near[i].position.y, near[i].end.x, near[i].end.y) if i < near.size() else Vector4.ZERO)
	_bg.set_shader_parameter("walls", walls)
	_bg.set_shader_parameter("wall_count", mini(near.size(), WALLS))
	var standing := actors().filter(func(a: Actor) -> bool: return a != player and a.visible and a.grounded and a.position.distance_to(player.position) < 9.0 and not (a is Enemy and (a as Enemy).lying()))
	standing.sort_custom(func(a: Actor, b: Actor) -> bool: return a.position.distance_squared_to(player.position) < b.position.distance_squared_to(player.position))
	var bodies := PackedVector4Array()
	for i in BODIES:
		if i >= standing.size():
			bodies.append(Vector4.ZERO)
			continue
		var a: Actor = standing[i]
		var middle := a.bone_position(a.heart)
		var top := a.bone_position("head").y if a.bone_index("head") >= 0 else middle.y
		bodies.append(Vector4(middle.x, 0.0, middle.z, maxf(top + 0.22, 0.5)))
	_bg.set_shader_parameter("bodies", bodies)
	_bg.set_shader_parameter("body_count", mini(standing.size(), BODIES))


## Czy snop latarki pada na to miejsce. Liczy się kierunek w poziomie, bo z bliska wysoki przedmiot jest już nad osią snopa.
func torch_on(p: Vector3) -> bool:
	if torch_power() < 1.0:
		return false
	var at := player.torch_point()
	var way := player.torch_way()
	var to := Vector2(p.x - at.x, p.z - at.z)
	return to.length() < 5.0 and to.normalized().dot(Vector2(way.x, way.z).normalized()) > 0.87


func torch_power() -> float:
	return TORCH * _torch * dim * (Eyes.TORCH if eyes.active else 1.0)


static func _gap(r: Rect2, p: Vector2) -> float:
	return p.distance_to(p.clamp(r.position, r.end))


func _make_halo() -> MeshInstance3D:
	var fade := GradientTexture2D.new()
	fade.fill = GradientTexture2D.FILL_RADIAL
	fade.fill_from = Vector2(0.5, 0.5)
	fade.fill_to = Vector2(1.0, 0.5)
	fade.width = 32
	fade.height = 32
	fade.gradient = Gradient.new()
	fade.gradient.offsets = PackedFloat32Array([0.0, 0.12, 0.35, 1.0])
	fade.gradient.colors = PackedColorArray([Color(1, 0.97, 0.88), Color(0.95, 0.86, 0.66), Color(0.24, 0.20, 0.13), Color(0, 0, 0)])
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.billboard_keep_scale = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	m.disable_fog = true
	m.albedo_texture = fade
	var out := MeshInstance3D.new()
	out.mesh = QuadMesh.new()
	out.material_override = m
	add_child(out)
	return out


func sees(from: Vector3, to: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(from, to, 2)
	q.hit_from_inside = false
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _process(delta: float) -> void:
	_flicker_timer -= delta
	_beat(delta)
	if fleshy():  # światło pod skórą rośnie i gaśnie razem z sercem
		_flicker_target = 0.32 + 0.68 * _heart
		_flicker = _flicker_target
	elif _room.get("fire", false):  # ogień w piecyku pełga, a nie gaśnie jak zepsuta latarnia
		if _flicker_timer <= 0.0:
			_flicker_target = randf_range(0.55, 1.0)
			_flicker_timer = randf_range(0.06, 0.2)
	elif _flicker_timer <= 0.0:
		_flicker_target = 1.0 if randf() < 0.6 else randf_range(0.0, 0.7)
		_flicker_timer = randf_range(0.04, 0.16) if _flicker_target < 1.0 or randf() < 0.4 else randf_range(0.5, 2.6)
	_flicker = move_toward(_flicker, _flicker_target, delta * (14.0 if _room.is_empty() else 3.5))
	_flash = move_toward(_flash, 0.0, delta * 11.0)


## Czy widać teraz żywe mięso: w jaskini albo w pokoju z dziurą w kominku.
func fleshy() -> bool:
	return _room.get("pulse", false) or hearth == HOLE and _room.get("name", "") == "dom"


## Serce: dwa uderzenia i przerwa. Obraz i dźwięk idą za tym samym zegarem.
func _beat(delta: float) -> void:
	if not fleshy():
		_heart = 0.0
		return
	var before := _beat_at
	_beat_at = fposmod(_beat_at + delta / lerpf(BEAT, RAGE, rage), 1.0)
	if _beat_at < before and not hush:
		Sfx.play("heart", -4.0 if _room.get("pulse", false) else -13.0, 1.0 + 0.12 * rage)
	var want := 0.0 if hush else exp(-pow((_beat_at - 0.10) / 0.055, 2.0)) + 0.65 * exp(-pow((_beat_at - 0.36) / 0.07, 2.0))
	_heart = move_toward(_heart, want, delta * (9.0 if want > _heart else 3.2))
	_bg.set_shader_parameter("heart", _heart)
	_bg.set_shader_parameter("rage", rage)
	var shown := bulges.duplicate()
	shown.resize(2)
	_bg.set_shader_parameter("bulges", PackedVector4Array(shown))


func _physics_process(delta: float) -> void:
	if player == null:
		return
	_choose_camera()
	move_door(delta)
	_firelight(delta)
	_torchlight(delta)
	var shadows: Array[Vector4] = []
	for l in _lights:
		if l["flicker"]:
			l["base"] = l.get_or_add("base", l["power"])
			l["power"] = l["base"] * maxf(_flicker, 0.02)
	var near := actors().filter(func(a: Actor) -> bool: return a.global_position.distance_to(camera.global_position) < AWAKE_RANGE)
	near.sort_custom(func(a: Actor, b: Actor) -> bool:
		return a.global_position.distance_squared_to(camera.global_position) < b.global_position.distance_squared_to(camera.global_position))
	for a: Actor in near:
		if a.has_meta("figure"):
			a.animate(delta)
		a.update_lights(delta)
		_moonlight(a.material)
		if a == player:  # odbite światło własnej latarki
			a.material.set_shader_parameter("bounce", Vector3(1.0, 0.92, 0.76) * (0.15 if eyes.active else 0.034) * _torch)
		if not a.grounded or not a.visible:  # bohater, którego scenka schowała, nie rzuca cienia
			continue
		var hips := a.bone_position("hips")
		shadows.append(Vector4(hips.x, 0.0, hips.z, 0.62))
	for g in gibs:
		if g.global_position.distance_to(camera.global_position) < AWAKE_RANGE:
			g.lit.update(self, g.global_position + Vector3(0, 0.15, 0), delta)
			_moonlight(g.lit.material)
	shadows.resize(SHADOWS)
	_bg.set_shader_parameter("shadows", PackedVector4Array(shadows))
	_bg.set_shader_parameter("flicker", _flicker)
	if stains.wet():
		stains.paint(_bg)
	stains.grow(delta)
	_bg.set_shader_parameter("flash", Vector4(_flash_pos.x, _flash_pos.y, _flash_pos.z, _flash))
	if eyes.active:
		eyes.light(_bg.get_shader_parameter("torch_at"), _bg.get_shader_parameter("torch_dir"), _bg.get_shader_parameter("flash"), _bg.get_shader_parameter("fires"))
	var beat := fposmod(Time.get_ticks_msec() / 1000.0, 1.7)
	for id: String in _sparks:
		var s: Sprite3D = _sparks[id]
		if s.has_meta("lit"):
			if not Game.flags.get(s.get_meta("lit"), false) or not torch_on(s.global_position):
				continue
			s.remove_meta("lit")
			Game.flags[id + "_lit"] = true
		var k := maxf(0.0, 1.0 - absf(beat - 0.2) / 0.2)
		s.visible = k > 0.05 and not _cut_off(s.global_position)
		s.pixel_size = 0.0034 * camera.global_position.distance_to(s.global_position) * k
	_find_places()
	if player.state == Player.State.FREE and Input.is_action_just_pressed("action"):
		var spot := spot_in_reach()
		if not spot.is_empty():
			interacted.emit(spot)


## Ta kamera stoi za ścianą, a wszystko, co jest zaraz za nią, na obrazie wycięto. Błysk świeciłby tam nad pustą podłogą.
func _cut_off(p: Vector3) -> bool:
	var near: float = data()["cameras"].get(camera_name, {}).get("near", 0.0)
	return near > 0.0 and not eyes.active and (camera.global_position - p).dot(camera.global_basis.z) < near


## Ustawia i oświetla kogoś, kto pojawił się, gdy gra stoi.
func show_now(a: Actor) -> void:
	a.animate(1.0)
	a.update_lights(1.0)
	_moonlight(a.material)


## Przed zmrokiem mgła jest szara, w nocy prawie czarna, taka sama jak na tłach. W pokojach nie ma jej wcale, więc zostaje ta, której z bliska nie widać.
func _fog(m: ShaderMaterial) -> void:
	var fog: Dictionary = _room.get("fog", {"color": [0.030, 0.041, 0.052], "start": 7.0, "density": 0.022})
	if _room.is_empty():
		fog = data()["day"]["fog"] if Game.day() else data()["fog"]
	m.set_shader_parameter("fog_color", vec(fog["color"]))
	m.set_shader_parameter("fog_start", fog["start"])
	m.set_shader_parameter("fog_density", fog["density"])


func _moonlight(m: ShaderMaterial) -> void:
	var d: Dictionary = data()["day"] if Game.day() else data()
	_fog(m)
	m.set_shader_parameter("moon_dir", vec(d["moon"]["dir"]))
	m.set_shader_parameter("moon_col", vec(d["moon"]["color"]) * d["moon"]["energy"] if _room.is_empty() else Vector3.ZERO)
	m.set_shader_parameter("ambient", (vec(d["sky"]) * 1.7 if _room.is_empty() else vec(_room["ambient"])) + Vector3(0.9, 0.7, 0.4) * _flash * 0.25)


func _find_places() -> void:
	var p := Vector2(player.position.x, player.position.z)
	for s in spots:
		var key := "place_%d" % s.get("place", 0)
		if s.has("place") and not Game.flags.get(key, false) and p.distance_to(s["at"]) < maxf(s["r"] + 1.0, 5.0):
			Game.flags[key] = true
			place_found.emit(s["place"])
			return


## Po czym się tu chodzi: "wood", "stone", "flesh" albo "water".
func ground(p: Vector3) -> String:
	if not _room.is_empty() and Story.ROOMS[_room["name"]].get("water", false):
		return "water"
	var meat: bool = fleshy() and (_room.get("pulse", false) or Vector2(p.x, p.z).distance_to(in_room("dom", Vector2(-0.9, -2.5))) < 1.35)
	return "flesh" if meat else "wood" if on_wood(p) else "stone"


func on_wood(p: Vector3) -> bool:
	if not _room.is_empty():
		var room: Dictionary = Story.ROOMS[_room["name"]]
		var o := vec(_room["offset"])
		var at := Vector2(p.x - o.x, o.z - p.z)
		return not room.get("stone", false) and not (room.get("tiles", Rect2()) as Rect2).has_point(at) or (room.get("planks", Rect2()) as Rect2).has_point(at)
	var m := map_px(p)
	return WOOD.any(func(r: Rect2) -> bool: return r.has_point(m))


func spot_in_reach() -> Dictionary:
	var p := Vector2(player.position.x, player.position.z)
	var f := Vector2(player.facing().x, player.facing().z)
	var best := {}
	var best_d := 1e9
	for s in spots:
		var to: Vector2 = s["at"] - p
		var d := to.length()
		var ahead := f.dot(to / maxf(d, 0.01))
		var score := d * (1.6 - ahead)  # z dwóch miejsc obok siebie wygrywa to, na które się patrzy
		if s.has("item") and Game.flags.get(s["id"], false):  # a puste ustępuje temu, w którym coś jeszcze jest
			score *= 2.5
		elif s.get("eager", false):  # a to, bez czego nie da się pójść dalej, wygrywa z sąsiadami
			score *= 0.75
		if d < s.get("r", 1.2) and (d < 0.45 or ahead > 0.25) and score < best_d:
			best = s
			best_d = score
	return best


# ------------------------------------------------------------------- walka ---
## ahead: jak dokładnie musi stać w kierunku direction (cosinus kąta), -1: gdziekolwiek.
func closest_enemy(from: Vector3, reach: float, direction := Vector3.ZERO, ahead := -1.0) -> Enemy:
	var best: Enemy = null
	for z in enemies:
		var to := z.global_position - from
		var d := to.length()
		if not z.lying() and d < reach and direction.dot(to.normalized()) >= ahead and sees(from + Vector3.UP, z.global_position + Vector3.UP):
			best = z
			reach = d
	return best


## Leżące ciało przed graczem, wszystko jedno czy martwe.
func closest_body(from: Vector3, direction: Vector3, reach: float, ahead := 0.5) -> Enemy:
	var best: Enemy = null
	for z in enemies:
		var to := z.near_point(from) - from
		to.y = 0.0
		if z.lying() and to.length() < reach and direction.dot(to.normalized()) > ahead:
			best = z
			reach = to.length()
	return best


## Najbliższe miejsce, w którym gracz mieści się między ścianami.
func free_spot(from: Vector3) -> Vector3:
	for ring in range(1, 16):
		for i in 16:
			var p := from + Vector3(ring * 0.1, 0, 0).rotated(Vector3.UP, i * TAU / 16.0)
			if fits(p):
				return p
	return Vector3.INF


## Czy ktoś zmieści się w tym miejscu między ścianami i meblami.
func fits(p: Vector3) -> bool:
	var shape := CylinderShape3D.new()
	shape.radius = 0.3
	shape.height = 1.6
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = 1
	q.transform = Transform3D(Basis.IDENTITY, p + Vector3(0, 1, 0))
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Przestawia gracza w inne miejsce świata, na przykład za drzwi. Kamera wybierze się sama.
func move_player(at: Vector2, yaw: float) -> void:
	player.position = Vector3(at.x, 0, at.y)
	player.yaw = yaw
	camera_name = ""
	if player.state in [Player.State.GRABBED, Player.State.PUSH, Player.State.HURT]:  # uścisk zostaje po drugiej stronie drzwi
		player.state = Player.State.FREE
	for z in enemies:
		z.release()
	for z in enemies:  # nic nie czeka tuż za drzwiami
		if z.dangerous() and z.position.distance_to(player.position) < 7.0 and z.start.distance_to(player.position) > 2.5:
			z.go_home()


## Wszyscy znikają, jakby ich nigdy nie było.
func clear_enemies() -> void:
	for e in enemies:
		e.queue_free()
	enemies.clear()


## Czy coś właśnie poluje na gracza w pobliżu. Od tego zależy muzyka.
func in_danger(reach := 12.0) -> bool:
	return enemies.any(func(z: Enemy) -> bool: return z.dangerous() and z.global_position.distance_to(player.global_position) < reach)


func _on_fired(origin: Vector3, direction: Vector3, locked: Enemy) -> void:
	_flash = 1.0
	_flash_pos = origin
	shots += 1
	var long := Game.two_handed()
	_muzzle_flash(origin, (1.8 if long else 1.0) * (0.4 if eyes.active else 1.0))
	if long:
		smoke(origin, direction)
	if Game.weapon == "shotgun":
		for z in enemies:
			if z.global_position.distance_to(player.global_position) < 18.0:
				z.hear()
		_buckshot(origin, direction, locked)
		return
	var target := locked
	var nearest := 20.0
	for z in enemies:
		var to := z.global_position - player.global_position
		to.y = 0.0
		if to.length() < (18.0 if long else 14.0):
			z.hear()
		if locked or z.lying() or eyes.active:  # z oczu trafia tylko to, co pod celownikiem
			continue
		var off := absf(direction.signed_angle_to(to, Vector3.UP))
		if to.length() < nearest and off < atan2(0.45, to.length()) + deg_to_rad(3.0) and sees(origin, z.global_position + Vector3.UP):
			target = z
			nearest = to.length()
	if target and Game.weapon == "rifle":  # jedna ciężka kula: z każdej odległości tak samo
		target.blast(RIFLE, direction, 0.42)
	elif target:
		target.shot(2 if randf() < 0.15 else 1, direction)


## Śrut trafia każdego, kto stoi w stożku, najwyżej trzech. Siła ładunku dzieli się między nich i słabnie z odległością.
func _buckshot(origin: Vector3, direction: Vector3, locked: Enemy) -> void:
	var hit: Array[Enemy] = []
	if locked and not locked.upright():
		hit.append(locked)
	else:
		for z in enemies:
			var to := z.global_position - player.global_position
			to.y = 0.0
			if z.lying() or to.length() > 14.0 or absf(direction.signed_angle_to(to, Vector3.UP)) > SPREAD + atan2(0.45, to.length()) or not sees(origin, z.global_position + Vector3.UP):
				continue
			hit.append(z)
		hit.sort_custom(func(a: Enemy, b: Enemy) -> bool: return a.global_position.distance_squared_to(player.global_position) < b.global_position.distance_squared_to(player.global_position))
		# kto stoi tuż za pierwszym, tego zasłania cudze ciało
		for i in range(hit.size() - 1, 0, -1):
			var a := hit[i].global_position - player.global_position
			for k in i:
				var b := hit[k].global_position - player.global_position
				if a.length() > b.length() + 0.5 and a.angle_to(b) < 0.14:
					hit.remove_at(i)
					break
		hit.resize(mini(hit.size(), 3))
	for z in hit:
		var to := z.global_position - player.global_position
		to.y = 0.0
		var d := to.length()
		z.blast(clampf(remap(d, 1.5, 9.0, 8.0, 2.0), 2.0, 8.0) / hit.size(), to.normalized() if d > 0.3 else direction, clampf(1.0 - (d - 1.6) / 3.6, 0.0, 1.0) / hit.size())


## Gdzie dosięgnie go ostrze: z oczu Marka tam, gdzie patrzy, a z kamery w najbliższy kawałek ciała.
func touch(target: Enemy, from: Vector3) -> Vector3:
	return eyes.touched(target)[1] if eyes.active and not target.upright() else target.near_point(from)


## Cios z góry dosięga jednego leżącego, cięcie nożem najbliższego przed bohaterem, a zamach rurą dwóch.
func _on_struck(target: Enemy, blow: String) -> void:
	var from := player.global_position
	if target and not target.upright():
		var at := touch(target, from)
		var gap := at - from
		gap.y = 0.0
		if eyes.active:
			target.hit_part = eyes.touched(target)[0]
		if gap.length() < Player.STAB_REACH:
			if blow == "hew":
				target.hew(player.facing(), at if eyes.active else from + player.facing() * gap.length())
			else:
				target.stab(player.facing(), blow == "smash")
		return
	if Game.weapon == "axe":
		_swing_axe(from, blow == "cleave")
		return
	if Game.weapon == "pipe":
		_swing_pipe(from, blow)
		return
	var z := closest_enemy(from, Player.SLASH_REACH)
	if z and z.upright() and player.facing().dot((z.global_position - from).normalized()) > 0.6:
		z.cut(player.facing())


## Siekiera trafia jednego, tego najbliżej przed bohaterem.
func _swing_axe(from: Vector3, heavy: bool) -> void:
	var z := closest_enemy(from, Player.CHOP_REACH)
	if z == null:
		_hit_wall(from, 0.95)
	elif z.upright() and player.facing().dot((z.global_position - from).normalized()) > 0.6:
		z.chop(player.facing(), heavy)


## Rura zatacza łuk przed bohaterem. Pierwszy trafiony dostaje pełną siłą, drugi resztą, a gdy nie ma nikogo, może oberwać mur.
func _swing_pipe(from: Vector3, blow: String) -> void:
	var ahead := player.facing()
	var heavy := blow in ["heavy", "smash"]
	var hit: Array[Enemy] = []
	for z in enemies:
		var to := z.global_position - from
		to.y = 0.0
		if not z.lying() and to.length() < Player.SWING_REACH and (to.length() < 0.4 or ahead.dot(to.normalized()) > (0.8 if heavy else 0.35)):
			hit.append(z)
	hit.sort_custom(func(a: Enemy, b: Enemy) -> bool: return a.global_position.distance_squared_to(from) < b.global_position.distance_squared_to(from))
	hit.resize(mini(hit.size(), 1 if heavy else 2))
	var side := player.global_basis.x * (0.0 if heavy else (0.7 if blow == "swing" else -0.7))  # +X to lewa strona bohatera
	for i in hit.size():
		hit[i].club((ahead + side).normalized(), heavy, 1.0 if i == 0 else 0.6)
	if hit.is_empty():
		_hit_wall(from, 1.15)


func _hit_wall(from: Vector3, reach: float) -> void:
	var at := from + Vector3.UP * 1.2
	var wall := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + player.facing() * reach, 1))
	if wall:
		player.bounce()
		Sfx.play("clang", -4.0, randf_range(0.94, 1.06))
		var p := _puff(wall["position"], 7, 0.018, Color(1.0, 0.75, 0.35), 0.25)
		p.direction = wall["normal"]
		p.spread = 55.0
		p.initial_velocity_min = 1.0
		p.initial_velocity_max = 2.6
		p.emitting = true
		for z in enemies:  # brzęk słychać w okolicy, ale nie tak daleko jak strzał
			if z.global_position.distance_to(from) < 6.0:
				z.hear()


## Butelka rozbija się w miejscu at. Kto dostał nią prosto, ten staje w płomieniach na długo, a na ziemi zostaje ogień.
func explode(at: Vector3, hit: Enemy, way: Vector3) -> void:
	_flash = 1.0
	_flash_pos = at + Vector3(0, 0.3, 0)
	Sfx.play("smash", -2.0, randf_range(0.94, 1.06))
	Sfx.play("burst", 0.0, randf_range(0.94, 1.05))
	for look: Array in [[14, 0.03, Color(0.30, 0.15, 0.05), 0.7, 3.4], [22, 0.035, Color(1.0, 0.62, 0.18), 0.6, 4.2], [12, 0.022, Color(1.0, 0.85, 0.45), 1.0, 3.0]]:  # szkło, płonące krople i iskry
		var p := _puff(at, look[0], look[1], look[2], look[3])
		p.direction = Vector3.UP
		p.spread = 75.0
		p.initial_velocity_min = look[4] * 0.3
		p.initial_velocity_max = look[4]
		p.gravity = Vector3(0, -7.0, 0)
		p.emitting = true
	for z in enemies:
		if z.global_position.distance_to(at) < 14.0:
			z.hear()
	if hit:
		hit.knock_over(way)
		hit.ignite(BURNS, HEAT)
		hit._singe(1.5)
	var floor_at := Vector3(at.x, 0, at.z)
	if not fits(floor_at):  # na stole, w murze albo nad wodą: spływa na najbliższe wolne miejsce
		floor_at = free_spot(floor_at)
	if floor_at == Vector3.INF or floor_at.distance_to(Vector3(at.x, 0, at.z)) > 1.7:
		return
	pool_of_blood(floor_at, Blaze.RADIUS * 1.1, false, "sadza")
	var b := Blaze.new()
	b.world = self
	b.position = floor_at
	add_child(b)
	blazes.append(b)


func _exit_tree() -> void:
	Sfx.blaze(0.0)


## Ciemny dym nad ogniem.
func soot_smoke(at: Vector3) -> void:
	var s := Sprite3D.new()
	s.texture = _smoke_texture()
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.modulate = Color(0.07, 0.06, 0.055, 0.0)
	s.pixel_size = 0.014
	s.position = at
	add_child(s)
	var life := randf_range(1.3, 1.9)
	var t := s.create_tween().set_parallel()
	t.tween_property(s, "pixel_size", randf_range(0.032, 0.045), life)
	t.tween_property(s, "position", at + Vector3(randf_range(-0.2, 0.2), randf_range(1.1, 1.6), randf_range(-0.2, 0.2)), life)
	t.tween_property(s, "modulate:a", 0.38, life * 0.25)
	t.tween_property(s, "modulate:a", 0.0, life * 0.7).set_delay(life * 0.3)
	t.chain().tween_callback(s.queue_free)


## Obłok dymu z luf: kilka miękkich kłębów, które rosną, unoszą się i znikają.
func smoke(at: Vector3, direction: Vector3) -> void:
	for i in 5:
		var s := Sprite3D.new()
		s.texture = _smoke_texture()
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		s.modulate = Color(0.60, 0.57, 0.52, 0.42)
		s.pixel_size = 0.006
		s.position = at + direction * 0.12 * i
		add_child(s)
		var life := randf_range(0.8, 1.5)
		var t := s.create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		t.tween_property(s, "pixel_size", randf_range(0.018, 0.030), life)
		t.tween_property(s, "position", s.position + direction * randf_range(0.2, 0.9) + Vector3(randf_range(-0.15, 0.15), randf_range(0.1, 0.4), randf_range(-0.15, 0.15)), life)
		t.tween_property(s, "modulate:a", 0.0, life).set_trans(Tween.TRANS_LINEAR)
		t.chain().tween_callback(s.queue_free)


static func _smoke_texture() -> Texture2D:
	if _smoke == null:
		var im := Image.create(24, 24, false, Image.FORMAT_RGBA8)
		for x in 24:
			for y in 24:
				var d := Vector2(x - 11.5, y - 11.5).length() / 12.0
				var ragged := 0.85 + 0.15 * sin(x * 1.9) * cos(y * 2.3)
				im.set_pixel(x, y, Color(1, 1, 1, pow(clampf(1.0 - d, 0.0, 1.0), 1.3) * ragged))
		_smoke = ImageTexture.create_from_image(im)
	return _smoke


## Puste łuski: dwie czerwone ze złamanej dwururki albo mosiężne z rewolweru.
func casings(at: Vector3, direction: Vector3, amount := 2, color := Color(0.55, 0.09, 0.05)) -> void:
	if amount < 1:
		return
	var p := _puff(at, amount, 0.032 if amount == 2 else 0.022, color, 0.75)
	p.direction = direction + Vector3.UP * 1.6
	p.spread = 16.0
	p.initial_velocity_min = 1.2
	p.initial_velocity_max = 1.7
	p.gravity = Vector3(0, -8.0, 0)
	p.emitting = true


## Drzazgi z wyłamanych desek.
func splinters(at: Vector3, direction: Vector3) -> void:
	for size: float in [0.03, 0.06, 0.10]:
		var p := _puff(at, 16, size, Color(0.20, 0.13, 0.075), 1.1)
		p.direction = direction + Vector3.UP * 0.35
		p.spread = 42.0
		p.initial_velocity_min = 1.5
		p.initial_velocity_max = 5.0
		p.gravity = Vector3(0, -8.0, 0)
		p.emitting = true


func _puff(at: Vector3, amount: int, size: float, color: Color, life: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = color
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	quad.material = m
	p.mesh = quad
	p.amount = amount
	p.one_shot = true
	p.explosiveness = 0.95
	p.lifetime = life
	p.emitting = false  # inaczej cząstki wylatują od razu, zanim dostaną prędkość, i lecą wszystkie w jednym punkcie
	p.position = at
	add_child(p)
	get_tree().create_timer(life + 0.5).timeout.connect(p.queue_free)
	return p


func _muzzle_flash(at: Vector3, size := 1.0) -> void:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/flash.png")
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.pixel_size = 0.013 * size
	s.rotation.z = randf() * TAU
	s.position = at
	add_child(s)
	get_tree().create_timer(0.07).timeout.connect(s.queue_free)


## Kałuża krwi rośnie pod każdym, kto padł, także pod tym, który jeszcze wstanie.
func enemy_fell(z: Enemy) -> void:
	var t := z.create_tween()
	t.tween_interval(1.3)
	t.tween_callback(func() -> void:
		if z.lying():
			pool_of_blood(z.bone_position(z.heart), 0.9, true))


## Krew tryska w stronę direction, a bez niej na wszystkie strony.
func blood(at: Vector3, amount: int, direction := Vector3.ZERO, size := 0.036, color := Color(0.36, 0.02, 0.02)) -> void:
	var p := _puff(at, amount, size, color, 0.65)
	p.direction = Vector3(0, 0.6, 0) if direction == Vector3.ZERO else direction + Vector3(0, 0.35, 0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.5
	p.spread = 80.0 if direction == Vector3.ZERO else 32.0
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 2.2 if direction == Vector3.ZERO else 3.4
	p.gravity = Vector3(0, -7.5, 0)
	p.emitting = true


## Zabiera ciało, gdy gracz nie patrzy. Zostaje tylko krew.
## Trafienie: krew tryska z rany, a potem zostaje na wszystkim, co stoi za trafionym.
func wound(at: Vector3, amount: int, direction: Vector3, size := 0.036, color := Color(0.36, 0.02, 0.02)) -> void:
	blood(at, amount, direction, size, color)
	stain(at, amount, direction, color == Spider.ICHOR)


func stain(at: Vector3, amount: int, direction: Vector3, green := false) -> void:
	if player:
		player.grime.splash(at, amount, direction, green)
	var way := Vector3(direction.x, clampf(direction.y, -0.6, 0.15), direction.z)
	if Vector2(way.x, way.z).length() < 0.05:
		way = Vector3.DOWN
	var power := clampf(amount / 18.0, 0.35, 2.0)
	var reach := Stains.REACH * sqrt(power)
	way = way.normalized()
	var wall := _ray(at, at + way * reach, 3)
	if wall > Stains.NEAR:  # przed sobą ma pusto, więc wszystko spada na ziemię
		way.y -= 0.42
	way = (way + Vector3(0.0, -0.06, 0.02)).normalized()  # nigdy dokładnie w pionie, bo shader liczy z tego boki
	reach = minf(maxf(reach, minf(wall, Stains.NEAR) + 2.0), _ray(at, at + way * reach, 2) + Stains.BEHIND)
	stains.add(at, way, power, green, reach)
	stains.choose(camera)


## Jak daleko od punktu coś zasłania drogę: 2 to budynki, 3 to także ściany pokoi i meble.
func _ray(from: Vector3, to: Vector3, mask: int) -> float:
	var q := PhysicsRayQueryParameters3D.create(from, to, mask)
	q.hit_from_inside = false
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return from.distance_to(hit["position"]) if hit else INF


func remove_figure(model: String) -> void:
	var a := figure(model)
	if a:
		a.queue_free()


## picture: "blood", a po pająku "ichor" i "acid".
func pool_of_blood(at: Vector3, size: float, growing: bool, picture := "blood") -> Sprite3D:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/%s.png" % picture)
	s.axis = Vector3.AXIS_Y
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.pixel_size = 2.0 * size / 64.0
	s.position = Vector3(at.x, 0.015, at.z)
	s.rotation.y = randf() * TAU
	s.render_priority = -10
	add_child(s)
	if picture in ["blood", "ichor"]:
		s.set_meta("green", picture == "ichor")
		pools.append(s)
	if growing:
		s.scale = Vector3.ONE * 0.15
		create_tween().tween_property(s, "scale", Vector3.ONE, 5.0)
	return s
