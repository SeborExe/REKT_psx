extends Node
## Próba drugiego etapu: dziura w kominku, jaskinia, butelka, ucieczka i przebudzenie.
##   godot --headless --path . --fixed-fps 30 res://tests/hole.tscn
##   --only=dziura,butelka,smierc,obrona,ucieczka uruchamia tylko wybrane części
##   --shots=KATALOG zapisuje klatkę co pół sekundy scenki i co dwie sekundy gry (bez --headless)

const PARTS := ["dziura", "butelka", "smierc", "obrona", "ucieczka"]

var main: Control
var shots := ""
var only := PARTS
var failed := 0
var _t := 0.0
var _n := 0
var _next := 0.0
var _said := {}
var _seen := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
			RenderingServer.render_loop_enabled = false
		if a.begins_with("--only="):
			only = Array(a.trim_prefix("--only=").split(","))
	Game.modern_controls = false
	Game.save_path = "user://hole_%d.sav"
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.8)
	await tap("action")
	while main.world == null:
		await tap("cancel")
	while main._busy:
		await tap("action")
	for part: String in PARTS:
		if part in only:
			print("--- ", part)
			await call("_" + part)
	print("OK, drugi etap" if failed == 0 else "BŁĄD: drugi etap, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _process(delta: float) -> void:
	_t += delta
	if main == null or main.world == null or main.world.player == null:
		return
	_seen[main.world.camera_name] = true
	for l: Label in main.ui.find_children("*", "Label", true, false):
		_said[l.text] = true
	if shots != "" and _t >= _next and main._fade > 0.02:
		_next = _t + (0.5 if main.world.player.state == Player.State.SCRIPTED else 2.0)
		snap()


func snap() -> void:
	_n += 1
	var label := "%s/%03d_%s_%s.png" % [shots, _n, main.world.camera_name, main.world.player.anim.current_animation]
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(label)
	RenderingServer.render_loop_enabled = false


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func press(action: String, down: bool) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = down
	Input.parse_input_event(e)


func tap(action: String) -> void:
	press(action, true)
	await wait(0.1)
	press(action, false)
	await wait(0.1)


func release() -> void:
	for a: String in ["forward", "left", "right", "run", "aim", "action"]:
		press(a, false)


## Czeka, aż warunek się spełni. Okna z tekstem po drodze przeklikuje.
func until(what: Callable, limit: float, reading := true) -> bool:
	var end := _t + limit
	while not what.call():
		if _t > end:
			return false
		if reading and main.ui.modal:
			await tap("action")
		await get_tree().process_frame
	return true


func stage(what: String) -> void:
	_said.clear()
	_seen.clear()
	var before: int = main.world.get_instance_id()
	main.console.run("etap " + what)
	await until(func() -> bool: return main.world != null and main.world.get_instance_id() != before and main.world.player != null and main._fade > 0.99 and not main._busy, 12.0)


func in_hand() -> bool:
	return main.world != null and main.world.player != null and main.world.player.state == Player.State.FREE and not main._busy


func at(p: Vector2, room := Hole.CAVE) -> Vector2:
	return World.in_room(room, p)


## Biegnie tam, gdzie stanąłby gracz, i po drodze skręca w biegu. Przerywa, gdy gra zabierze mu sterowanie.
func run_to(to: Vector2, limit := 60.0) -> void:
	var p: Player = main.world.player
	var path := Array(main.world.route(p.position, Vector3(to.x, 0, to.y)))
	path.append(to)
	var end := _t + limit
	while not path.is_empty() and _t < end and main.world != null and p.state not in [Player.State.SCRIPTED, Player.State.DEAD]:
		var here := Vector2(p.position.x, p.position.z)
		while path.size() > 1 and here.distance_to(path[0]) < 0.9:
			path.pop_front()
		var d: Vector2 = path[0] - here
		if path.size() == 1 and d.length() < 0.35:
			break
		var diff := wrapf(atan2(d.x, d.y) - p.yaw, -PI, PI)
		press("forward", absf(diff) < 0.9)
		press("run", true)
		press("left", diff > 0.08)
		press("right", diff < -0.08)
		await get_tree().physics_frame
	release()
	await get_tree().physics_frame


func face(to: Vector2) -> void:
	var p: Player = main.world.player
	p.turn_towards(Vector3(to.x, 0, to.y), PI)
	await get_tree().physics_frame
	await get_tree().physics_frame


func pigs() -> Array:
	return main.world.enemies.filter(func(e: Enemy) -> bool: return e is Pig)


# ------------------------------------------------------------------- części ---
func _dziura() -> void:
	await stage("kominek")
	check(main.world.hearth == World.HOLE, "gdy Marek jest na piętrze, w kominku jest już dziura")
	var stairs: Dictionary = main.world.spots.filter(func(s: Dictionary) -> bool: return s["id"] == "landing_stairs")[0]
	await run_to(stairs["at"])
	await face(stairs["at"])
	await tap("action")
	check(await until(func() -> bool: return Game.flags.get("cold", false) and in_hand(), 60.0), "Marek schodzi i widzi dziurę, a potem steruje gracz")
	check(_said.has(Story.SCENES["hole"]), "mówi: %s" % Story.SCENES["hole"])
	check(Story.goal()[0] == "hole", "cel: %s" % Story.goal()[2])
	var fire: Vector2 = World.in_room("dom", Vector2(-0.9, -2.0))
	await run_to(World.in_room("dom", Vector2(-0.9, -1.3)))
	await face(fire)
	for answer: String in ["NIE", "TAK"]:
		await tap("action")
		while not _said.has("Skoczyć do dziury?") or not main.ui.modal:
			await tap("action")
		await wait(1.0)
		if answer == "TAK":
			await tap("left")
		await tap("action")
		if answer == "NIE":
			check(await until(in_hand, 3.0) and not Game.flags.get("hole", false), "NIE: Marek zostaje w pokoju")
			_said.clear()
	check(await until(func() -> bool: return Game.flags.get("hole", false) and in_hand(), 40.0), "TAK: skacze i ląduje w jaskini")
	check(World.room_name(main.world.player.position) == Hole.CAVE, "stoi w jaskini")
	check(main.world.camera_name == "jaskinia_wejscie", "kamera patrzy w głąb (%s)" % main.world.camera_name)
	check(Game.checkpoint["flags"].get("hole", false), "tu wraca się po śmierci")
	check(pigs().is_empty() and not main.world.in_danger(), "nikogo tu nie ma")
	_seen.clear()
	await run_to(at(Vector2(8.6, -4.7)))
	var zones: Array = World.data()["cameras"].keys().filter(func(c: String) -> bool: return c.begins_with("jaskinia_") and not World.data()["cameras"][c]["zone"].is_empty())
	check(zones.all(func(c: String) -> bool: return _seen.has(c)), "po drodze widać wszystkie %d ujęć korytarza" % zones.size())
	check(main.world.player.position.distance_to(Hole._at(Vector2(8.6, -4.7))) < 0.6, "da się dojść do końca komory")


func _take_bottle() -> void:
	await run_to(at(Vector2(8.6, -4.9)))
	await face(at(Hole.BOTTLE))
	await tap("action")


func _butelka() -> void:
	await stage("butelka")
	await _take_bottle()
	check(await until(func() -> bool: return Game.flags.get("chase", false) and in_hand(), 40.0), "po butelce rusza ucieczka")
	check(_said.has(Story.SCENES["empty"]) and _said.has(Story.SCENES["pigs"]), "Marek mówi obie kwestie")
	check(pigs().size() == 2, "ze ściany wyszły dwa wieprze")
	check(not main.world.player.prop and not main.world._props.has("cave_bottle"), "butelki już nie ma")
	check(Game.checkpoint["flags"].get("chase", false), "punkt powrotu jest na początku ucieczki")


## Kto stoi, tego dopadną. Po śmierci wraca prosto do ucieczki, bez oglądania scenki od nowa.
func _smierc() -> void:
	await stage("ucieczka")
	var from := _t
	check(await until(func() -> bool: return main.world.player.state == Player.State.DEAD, 45.0), "kto stoi w miejscu, ten ginie (po %.0f s)" % (_t - from))
	var before: int = main.world.get_instance_id()
	await until(func() -> bool: return main.world == null, 10.0)
	await wait(2.5)
	await tap("action")
	check(await until(func() -> bool: return main.world != null and main.world.get_instance_id() != before and main.world.player != null and in_hand(), 15.0), "ostatni punkt")
	check(Hole.hunted() and pigs().size() == 2 and Game.hp >= 70, "ucieczka zaczyna się od nowa, z dwoma wieprzami i ze zdrowiem %d" % Game.hp)
	var gap: float = pigs().map(func(e: Enemy) -> float: return e.position.distance_to(main.world.player.position)).min()
	check(gap > 2.2, "wieprze nie stoją na głowie gracza (%.1f m)" % gap)


## Strzelanie tylko daje chwilę oddechu.
func _obrona() -> void:
	await stage("ucieczka")
	Game.god = true
	var pig := pigs()[0] as Pig
	for i in 40:
		pig.shot(1, Vector3.RIGHT)
		await get_tree().physics_frame
	pig.ignite(6.0, 1.7)
	await wait(7.0)
	check(not pig.dead() and pigs().size() == 2, "czterdzieści kul i ogień nie zabijają wieprza ze ściany")
	Game.god = false


func _ucieczka() -> void:
	await stage("ucieczka")
	var from := _t
	var nearest := [99.0]
	var hp := Game.hp
	var watch := func() -> void:
		for e: Enemy in pigs():
			nearest[0] = minf(nearest[0], e.position.distance_to(main.world.player.position))
	get_tree().physics_frame.connect(watch)
	await wait(0.4)
	await run_to(at(Vector2(-8.3, 7.5)))
	get_tree().physics_frame.disconnect(watch)
	check(Game.flags.get("woke", false), "bieg do wejścia trwa %.0f s i kończy się scenką" % (_t - from))
	check(Game.hp > 40, "kto biegnie, ten przeżyje (zdrowie %d z %d, wieprze najbliżej %.1f m)" % [Game.hp, hp, nearest[0]])
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "dom", 20.0), "Marek budzi się w domu")
	check(main.world.hearth == World.OUT and pigs().is_empty(), "nie ma ani dziury, ani wieprzy")
	check(main.world.camera_name == "dom_podloga", "leży przy kominku")
	check(await until(func() -> bool: return main._leave == "end", 40.0), "etap się kończy")
	check(_seen.has("jaskinia_sciana") and _seen.has("jaskinia_krzyk"), "widać zamkniętą ścianę i krzyk")
	check(_said.has(Story.SCENES["awake"]), "mówi: %s" % Story.SCENES["awake"])
	await until(func() -> bool: return main.world == null, 6.0)
	await wait(2.0)
	var texts: Array = main.ui.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)
	check("KONIEC ETAPU 2" in texts, "ekran końcowy: KONIEC ETAPU 2")
