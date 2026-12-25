extends Node
## Automatyczne przejście gry: steruje postacią wirtualnymi klawiszami i robi zrzuty ekranu.
##   godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=/tmp/shots
##   dodatkowe --menus sprawdza menu, śmierć i sterowanie nowoczesne,
##   a --tour=a,b,c idzie tylko do wybranych miejsc i nie spotyka zombie
## Kończy się kodem 0, gdy bot odkryje wszystkie 17 miejsc.

const LIMIT := 1500.0
const CELL := 0.25
const ROUTE := ["sailor", "hut", "ladder", "hatch", "house4", "pool", "house5", "cart", "shop", "town_hall", "stall", "house8", "shrine", "mayor", "barn11",
	"mine", "salt", "field", "house16", "bridge", "barn13", "hay", "well", "priest", "chained", "townsman", "stairs", "church", "grave", "villa"]

var main: Control
var shots := ""
var tour: PackedStringArray = []
var nav: AStarGrid2D
var seen_cameras := {}
var menus := false
var _held := {}
var _t := 0.0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
		if a.begins_with("--tour="):
			tour = a.trim_prefix("--tour=").split(",")
		menus = menus or a == "--menus"
	Game.modern_controls = false
	Game.save_path = "user://bot_%d.sav"  # nie rusza zapisów gracza
	for slot in range(1, Game.SLOTS + 1):
		DirAccess.remove_absolute(Game.save_path % slot)
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	_script()


func _process(delta: float) -> void:
	_t += delta
	if main.world and main.world.player:
		seen_cameras[main.world.camera_name] = true
	if _t > LIMIT:
		fail("przekroczony czas")


func fail(why: String) -> void:
	print("BŁĄD: ", why, "  kamera=", main.world.camera_name if main.world else "-", " gracz=", World.map_px(main.world.player.position) if main.world else Vector2.ZERO)
	await shot("blad")
	get_tree().quit(1)


func shot(label: String) -> void:
	print("%5.1f s gry, %5.1f s zegara: %s" % [_t, Time.get_ticks_msec() / 1000.0, label])
	_n += 1
	if shots == "":
		return
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.save_png("%s/%02d_%s.png" % [shots, _n, label])


## Zdarzenia idą przez zwykłą kolejkę wejścia, tak samo jak klawisze gracza.
func press(action: String, down: bool) -> void:
	if _held.get(action, false) == down:
		return
	_held[action] = down
	var e := InputEventAction.new()
	e.action = action
	e.pressed = down
	Input.parse_input_event(e)


func tap(action: String) -> void:
	press(action, true)
	await get_tree().process_frame
	await get_tree().process_frame
	press(action, false)
	await get_tree().process_frame
	await get_tree().process_frame


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


## Przeklikuje okna tekstu, dopóki gracz nie odzyska sterowania.
func skip_text() -> void:
	await wait(0.2)
	while main._busy and main._leave == "" and main._fade > 0.9:
		await tap("action")
		await wait(0.15)  # dłużej niż gra oddaje sterowanie, inaczej kolejne wciśnięcie zagadnie to samo miejsce


func release() -> void:
	for a in ["forward", "back", "left", "right", "run", "aim", "action"]:
		press(a, false)


func turn_to(p: Vector2) -> void:
	var pl: Player = main.world.player
	while true:
		var d := p - Vector2(pl.position.x, pl.position.z)
		var diff := wrapf(atan2(d.x, d.y) - pl.yaw, -PI, PI)
		if absf(diff) < 0.12:
			break
		press("left" if diff < 0 else "right", false)
		press("right" if diff < 0 else "left", true)
		await get_tree().physics_frame
	press("left", false)
	press("right", false)


func go(points: Array, run := true, stop := Callable()) -> void:
	var pl: Player = main.world.player
	for p: Vector2 in points:
		await turn_to(p)
		var stuck := 0.0
		press("forward", true)
		if run:
			press("run", true)
		while Vector2(pl.position.x, pl.position.z).distance_to(p) > 0.35:
			if stop.is_valid() and stop.call():
				release()
				return
			var d := p - Vector2(pl.position.x, pl.position.z)
			var diff := wrapf(atan2(d.x, d.y) - pl.yaw, -PI, PI)
			press("left", false)
			press("right", false)
			if absf(diff) > 0.1:
				press("right" if diff < 0 else "left", true)
			var before := pl.position
			await get_tree().physics_frame
			stuck = stuck + get_physics_process_delta_time() if pl.position.distance_to(before) < 0.001 else 0.0
			if stuck > 2.0:
				release()
				await fail("utknął w drodze do %s" % p)
				return
		release()


func use(at: Vector2) -> void:
	await turn_to(at)
	await tap("action")


## Siatka przejść z tych samych danych, z których gra buduje ściany: całe miasteczko albo jeden pokój.
func _build_nav(room := "") -> void:
	nav = AStarGrid2D.new()
	nav.region = Rect2i(-240, -320, 620, 560)
	var starts := [World.px(Story.START), World.px(Story.LANDING)]
	if room != "":
		var start: Array = World.data()["rooms"][room]["start"]
		starts = [Vector2(start[0], start[1])]
		nav.region = Rect2i(Vector2i((starts[0] / CELL).round()) - Vector2i(40, 40), Vector2i(80, 80))
	nav.cell_size = Vector2(CELL, CELL)
	nav.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	nav.fill_solid_region(nav.region, true)
	var d := World.data()
	for c: Dictionary in d["cameras"].values():
		for r: Array in c["zone"]:
			var from := Vector2i(floori(r[0] / CELL), floori(r[1] / CELL))
			nav.fill_solid_region(Rect2i(from, Vector2i(ceili(r[2] / CELL), ceili(r[3] / CELL)) - from).intersection(nav.region), false)
	var m := 0.38
	for c: Array in d["colliders"]:
		var r: Array = c.slice(1) if c[0] == "r" else [c[1] - c[3], c[2] - c[3], c[1] + c[3], c[2] + c[3]]
		var from := Vector2i(ceili((r[0] - m) / CELL), ceili((r[1] - m) / CELL))
		var to := Vector2i(floori((r[2] + m) / CELL), floori((r[3] + m) / CELL))
		nav.fill_solid_region(Rect2i(from, to - from + Vector2i.ONE).intersection(nav.region), true)
	# odcięte skrawki, na przykład za stertą siana, nie mogą być celem
	var todo: Array[Vector2i] = []
	for p: Vector2 in starts:
		todo.append(_nearest(p))
	var reached := {}
	while not todo.is_empty():
		var q: Vector2i = todo.pop_back()
		if reached.has(q) or nav.is_point_solid(q):
			continue
		reached[q] = true
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			todo.append(q + step)
	nav.fill_solid_region(nav.region, true)
	for q: Vector2i in reached:
		nav.set_point_solid(q, false)


func _nearest(p: Vector2) -> Vector2i:
	var c := Vector2i((p / CELL).round())
	for r in 14:
		var best := Vector2i.MAX
		for x in range(-r, r + 1):
			for y in range(-r, r + 1):
				var q := c + Vector2i(x, y)
				if nav.region.has_point(q) and not nav.is_point_solid(q) and (best == Vector2i.MAX or (Vector2(q) * CELL).distance_to(p) < (Vector2(best) * CELL).distance_to(p)):
					best = q
		if best != Vector2i.MAX:
			return best
	return c


func here() -> Vector2:
	return Vector2(main.world.player.position.x, main.world.player.position.z)


## Idzie najkrótszą drogą, a po drodze walczy, jeśli coś go goni.
func travel(to: Vector2) -> void:
	for attempt in 12:
		var cells := nav.get_id_path(_nearest(here()), _nearest(to))
		if cells.is_empty():
			await fail("brak drogi do %s" % World.map_px(Vector3(to.x, 0, to.y)))
			return
		var points: Array = []
		for i in cells.size():
			if i == cells.size() - 1 or i > 0 and cells[i + 1] - cells[i] != cells[i] - cells[i - 1]:
				points.append(Vector2(cells[i]) * CELL)
		await go(points, true, _threat)
		if main._busy:
			await _cutscene()
		if not _threat():
			return
		await fight()


func _threat() -> bool:
	if main._busy or main.world.player.state == Player.State.GRABBED:
		return true
	if not Game.has("revolver"):
		return false
	var z: Zombie = main.world.closest_enemy(main.world.player.position, 6.5)
	return z != null and z.dangerous()


func _cutscene() -> void:
	await wait(1.0)
	await shot("zombie_zeruje")
	await wait(2.6)
	await shot("zombie_odwraca_glowe")
	while main._busy:
		await wait(0.1)
	await wait(1.6)
	await shot("zombie_wstaje")


func fight() -> void:
	release()
	var pl: Player = main.world.player
	var hp := Game.hp
	var ammo: int = Game.loaded + Game.counts.get("ammo", 0)
	var photo := false
	var last: Zombie = null
	var outcome := ""
	press("aim", true)
	while pl.state != Player.State.DEAD:
		var z: Zombie = main.world.closest_enemy(pl.position, Player.AUTO_RANGE)
		if pl.state == Player.State.GRABBED:
			await tap("left")
			press("aim", true)
			continue
		if z == null or not z.dangerous():
			outcome = "nikogo w zasięgu" if z == null else Zombie.State.keys()[z.state]
			break
		last = z
		if Game.loaded + Game.counts.get("ammo", 0) == 0:
			await fail("zabrakło nabojów")
			return
		# broń sama trzyma się celu, więc bot tylko strzela
		var before := Game.loaded
		press("action", true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		press("action", false)
		if Game.loaded < before and not photo:
			photo = true
			await shot("strzal")
		await wait(0.3)
	release()
	print("walka: strzały %d, HP %d -> %d, naboje %d, koniec: %s, ostatni zombie: %s, %.1f m" % [ammo - Game.loaded - Game.counts.get("ammo", 0), hp, Game.hp, Game.loaded + Game.counts.get("ammo", 0), outcome,
		Zombie.State.keys()[last.state] if last else "-", last.global_position.distance_to(pl.position) if last else 0.0])
	if pl.state == Player.State.DEAD:
		await fail("bot zginął")
		return
	await wait(0.8)
	if Game.hp < 45 and Game.has("bandage"):
		Game.take("bandage")
		Game.hp = mini(100, Game.hp + 60)


func visit(id: String) -> void:
	var s: Dictionary = main.world.spots.filter(func(q: Dictionary) -> bool: return q["id"] == id)[0]
	var at: Vector2 = s["at"]
	await travel(at)
	var had := Game.items.size()
	await shot(id)
	await use(at)
	await wait(0.3)
	if not main._busy:
		await fail("miejsce %s nie reaguje, odległość %.2f" % [id, here().distance_to(at)])
		return
	await wait(0.7)
	await shot(id + "_tekst")
	await skip_text()
	if s.has("boat"):
		while main._fade > 0.05:
			await wait(0.1)
		while main._fade < 0.95:
			await wait(0.1)
		await wait(1.0)
		await shot(id + "_przeprawa")
		while main.world.player.state != Player.State.FREE or main._busy:
			await wait(0.1)
	if s.has("item"):
		await check(Game.items.size() > had or Game.flags.get(id, false), "zabrano: " + id)
	if s.has("door"):
		await _refuge(s["door"])
	if s.has("place"):
		await check(Game.flags.get("place_%d" % s["place"], false), "odkryto miejsce %d" % s["place"])


## Czeka, aż gracz znów może chodzić, i zagląda po drodze za drzwi.
func _settle() -> void:
	while main._busy or main._fade < 0.99:
		await wait(0.05)
	await wait(0.2)


## Bezpieczny pokój: każde miejsce, skrzynia w obie strony, zapis, wyjście i wczytanie tego zapisu.
func _refuge(room: String) -> void:
	await wait(0.5)
	await _settle()
	_build_nav(room)
	await shot("pokoj")
	await check(not World.room_at(main.world.player.position).is_empty(), "wejście do pokoju")
	for id: String in ["suitcases", "books", "stove", "armchair", "radio", "desk"]:
		await visit(id)
	# skrzynia: przekłada pierwszą rzecz tam i z powrotem
	var spot := func(id: String) -> Vector2: return main.world.spots.filter(func(q: Dictionary) -> bool: return q["id"] == id)[0]["at"]
	Game.give("bandage", 1)
	await travel(spot.call("trunk"))
	await shot("skrzynia")
	await use(spot.call("trunk"))
	await wait(0.6)
	while Game.flags.get("trunk", false) and not main.ui.modal:
		await wait(0.05)
	for i in 6:
		if main.ui.get_child_count() > 4:
			break
		await tap("action")
		await wait(0.1)
	await wait(0.3)
	var first: String = Game.items[0]
	var amount: int = Game.counts[first]
	await tap("action")
	await check(Game.box.get(first, 0) == amount and not Game.has(first), "schowano do skrzyni: " + first)
	await tap("right")
	await tap("right")
	await wait(0.2)
	await shot("skrzynia_otwarta")
	await tap("action")
	await check(Game.box.is_empty() and Game.counts[first] == amount, "zabrano ze skrzyni: " + first)
	await tap("left")
	await tap("left")
	await tap("action")
	await tap("cancel")
	await _settle()
	var stored := Game.box.duplicate()
	await check(stored.size() == 1, "jedna rzecz zostaje w skrzyni: %s" % stored)
	# łóżko: zapis
	await travel(spot.call("bed"))
	await shot("lozko")
	await use(spot.call("bed"))
	await wait(1.2)
	await shot("lozko_pytanie")
	await tap("action")
	await wait(0.4)
	await shot("zapis")
	await tap("action")
	while main.world.camera_name != "schron_sen" or main._fade < 0.99:
		await wait(0.05)
	await wait(2.0)
	await shot("sen")
	await _settle()
	var d := Game.read_save(1)
	await check(not d.is_empty() and d["state"]["box"] == stored and d["state"]["hp"] == Game.hp, "zapis na dysku")
	var before := [Game.hp, Game.loaded, Game.items.duplicate(), Game.counts.duplicate(), Game.flags.duplicate()]
	Game.reset()
	await check(Game.load_game(1) and [Game.hp, Game.loaded, Game.items, Game.counts, Game.flags] == before and Game.box == stored, "wczytanie oddaje ten sam stan")
	for item: String in stored:
		Game.retrieve(item)
	# wyjście
	await travel(spot.call("room_door"))
	await use(spot.call("room_door"))
	await wait(1.3)
	await shot("drzwi")
	await wait(0.8)
	await _settle()
	_build_nav()
	await shot("po_wyjsciu")
	await check(World.room_at(main.world.player.position).is_empty() and main.world.closest_enemy(main.world.player.position, 6.0) == null, "wyjście na schody")


func _script() -> void:
	_build_nav()
	await wait(2.0)
	await shot("tytul")
	if menus:
		await _menus()
		return
	await tap("action")
	await wait(2.6)
	await shot("wstep")
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await wait(2.4)
	await shot("start")
	await skip_text()
	if not tour.is_empty():
		for z: Zombie in main.world.zombies:
			z.queue_free()
		main.world.zombies.clear()
		Game.flags["awake"] = true
		for id in tour:
			await visit(id)
		print("OK, wycieczka")
		get_tree().quit(0)
		return
	await visit("journal")
	await check(Game.has("journal"), "dziennik")
	for id: String in ROUTE:
		await visit(id)
	await tap("map")
	await wait(0.5)
	await tap("right")
	await wait(0.1)
	await shot("mapa")
	await tap("cancel")
	await wait(0.3)
	await visit("boat")
	for id in ["tomb", "cross"]:
		await visit(id)
	await check(Game.places_found() == 17 and Game.flags.get("all_found", false), "wszystkie 17 miejsc")
	await visit("boat_back")
	await check(World.map_px(main.world.player.position).x > 500, "powrót z wyspy")
	print("kamery użyte: %d z %d" % [seen_cameras.size(), World.data()["cameras"].size()])
	print("OK, przejście zajęło %.0f s, HP %d, naboje %d" % [_t, Game.hp, Game.loaded + Game.counts.get("ammo", 0)])
	get_tree().quit(0)


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	if not ok:
		await fail(what)


## Menu, dziennik, bandaż, śmierć z powrotem do punktu kontrolnego i wyjście do tytułu.
func _menus() -> void:
	await tap("back")
	await tap("action")
	await wait(0.3)
	await tap("action")
	await check(Game.modern_controls, "przełączenie sterowania w opcjach")
	await shot("opcje")
	await tap("cancel")
	await tap("back")
	await tap("action")
	await wait(0.3)
	await shot("sterowanie")
	await tap("cancel")
	await tap("forward")
	await tap("forward")
	await tap("action")
	await wait(1.0)
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await wait(2.4)
	await skip_text()
	var pl: Player = main.world.player
	var before := pl.position
	press("left", true)
	await wait(1.0)
	press("left", false)
	var moved := pl.position - before
	await check(moved.dot(-main.world.camera.global_basis.x) > 0.15, "ruch względem kamery: %s" % moved)
	Game.modern_controls = false
	Game.give("journal")
	Game.give("bandage")
	Game.hp = 25
	await wait(0.4)
	await shot("ranny")
	Game.give("revolver")
	Game.give("ammo", 8)
	await tap("inventory")
	await wait(0.3)
	await tap("action")
	await shot("menu_przedmiotu")
	await tap("action")
	await wait(0.3)
	await shot("dziennik_z_ekwipunku")
	await tap("cancel")
	await wait(0.3)
	for id in ["dziennik", "bandaz", "rewolwer", "naboje"]:
		await tap("action")
		await tap("back")
		if id == "dziennik":
			await shot("menu_obejrzyj")
		await tap("action")
		await wait(1.4)
		await shot("ogladanie_" + id)
		await tap("cancel")
		await tap("right")
	await tap("cancel")
	await wait(0.3)
	await tap("inventory")
	await wait(0.3)
	await tap("right")
	await shot("ekwipunek_ranny")
	await tap("action")
	await tap("action")
	await check(Game.hp == 85 and not Game.has("bandage"), "bandaż leczy")
	await tap("action")
	await tap("action")
	await check(Game.loaded == 6 and Game.counts["ammo"] == 2, "użycie rewolweru ładuje bęben")
	await tap("action")
	await tap("action")
	await shot("pelny_beben")
	await tap("action")
	await tap("cancel")
	await wait(0.3)
	await check(not main._busy, "powrót z ekwipunku")
	await tap("map")
	await wait(0.3)
	await shot("mapa")
	await tap("cancel")
	await wait(0.3)
	var gazebo := World.px(Vector2(764, 520))
	pl.position = Vector3(gazebo.x, 0, gazebo.y)
	Game.save_checkpoint(pl.position, 0.0)
	Game.hp = 12
	while pl.state != Player.State.DEAD:
		await wait(0.1)
	await wait(1.9)
	await shot("smierc")
	while main.world != null:
		await wait(0.1)
	await wait(1.5)
	await shot("nie_zyjesz")
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await wait(1.2)
	await check(Game.hp == 85 and main.world.player.position.distance_to(Game.checkpoint["at"]) < 1.0 and not Game.flags.get("awake", false), "powrót do punktu kontrolnego")
	while not Game.flags.get("awake", false) or main._busy:
		await wait(0.1)
	await tap("cancel")
	await wait(0.4)
	await shot("pauza")
	await tap("forward")
	await tap("action")
	while main.world != null:
		await wait(0.1)
	await wait(2.0)
	await shot("znowu_tytul")
	await check(main.world == null and main.ui.get_child_count() > 3, "powrót do ekranu tytułowego")
	# wczytanie z ekranu tytułowego
	Game.reset()
	Game.give("bandage", 3)
	var room: Array = World.data()["rooms"]["schronienie"]["start"]
	await check(Game.save_game(2, "Dom przy zboczu", Vector3(room[0], 0, room[1]), PI), "zapis próbny")
	Game.reset()
	await tap("action")
	while main.world == null:
		await tap("cancel")
		await wait(0.1)
	await wait(2.0)
	await skip_text()
	main._leave = "title"
	while main.world != null:
		await wait(0.1)
	await wait(2.0)
	await shot("tytul_z_zapisem")
	await tap("action")
	await wait(0.4)
	await shot("wczytywanie")
	await tap("action")
	while main.world == null or main._fade < 0.99:
		await wait(0.1)
	await wait(0.5)
	await shot("wczytana_gra")
	await check(Game.counts.get("bandage", 0) == 3 and not World.room_at(main.world.player.position).is_empty(), "gra wczytana w bezpiecznym pokoju")
	print("OK, menu")
	get_tree().quit(0)
