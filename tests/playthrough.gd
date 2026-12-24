extends Node
## Automatyczne przejście dema: steruje postacią wirtualnymi klawiszami i robi zrzuty ekranu.
##   godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=/tmp/shots
##   dodatkowe --from=town pomija port, a --menus sprawdza menu, śmierć i sterowanie nowoczesne
## Kończy się kodem 0, gdy bot dojdzie do napisu końcowego.

const LIMIT := 420.0

var main: Control
var shots := ""
var from_town := false
var menus := false
var _held := {}
var _t := 0.0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
		from_town = from_town or a == "--from=town"
		menus = menus or a == "--menus"
	Game.modern_controls = false
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	_script()


func _process(delta: float) -> void:
	_t += delta
	if _t > LIMIT:
		fail("przekroczony czas")


func fail(why: String) -> void:
	print("BŁĄD: ", why, "  kamera=", main.world.camera_name if main.world else "-", " gracz=", main.world.player.position if main.world else Vector3.ZERO)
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
	while main._busy and main._leave == "":
		await tap("action")
		await wait(0.05)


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


func _script() -> void:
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
	if from_town:
		await wait(2.4)
		await skip_text()
		for item in ["revolver", "journal"]:
			Game.give(item)
		Game.give("ammo", 6)
		Game.loaded = 5
		main._leave = "town"
	else:
		await _port()
	while main.world == null or main.world.room != "town":
		await wait(0.1)
	await wait(1.4)
	await shot("ulica")
	await go([Vector2(0, -8.5), Vector2(0.4, -12.6)])
	await shot("zakret")
	await go([Vector2(1.6, -14.6)])
	await go([Vector2(4.3, -14.4)], true, func() -> bool: return main._busy)
	await wait(1.0)
	await shot("zombie_zeruje")
	await wait(2.6)
	await shot("zombie_odwraca_glowe")
	while main._busy:
		await wait(0.1)
	await wait(1.6)
	await shot("zombie_wstaje")
	var z: Zombie = main.world.zombie
	while z.state != Zombie.State.BITE:
		await wait(0.1)
	await wait(0.5)
	await shot("chwyt")
	while main.world.player.state != Player.State.FREE:
		await tap("left")
	print("HP po ugryzieniu: ", Game.hp)
	press("back", true)
	await wait(1.6)
	press("back", false)
	press("aim", true)
	await wait(0.7)
	var fired := 0
	while z.alive() and Game.loaded + Game.counts.get("ammo", 0) > 0 and main.world.player.state != Player.State.DEAD:
		if main.world.player.state == Player.State.GRABBED:
			await tap("left")
			continue
		var before := Game.loaded
		press("action", true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		press("action", false)
		if Game.loaded < before:
			fired += 1
			if fired == 2:
				await shot("strzal")
		await wait(0.3)
	release()
	print("strzały: ", fired, "  zombie żyje: ", z.alive(), "  HP: ", Game.hp)
	if z.alive():
		await fail("zombie przeżył")
		return
	await wait(3.5)
	await shot("po_walce")
	await go([Vector2(6.8, -14.0), Vector2(9.6, -14.2 - 0.4)])
	await use(Vector2(9.75, -15.2))
	await skip_text()
	await go([Vector2(11.8, -14.8), Vector2(12.0, -18.5)])
	await shot("przejscie")
	await go([Vector2(12.0, -27.0)])
	await shot("rynek")
	await go([Vector2(6.0, -31.6), Vector2(2.0, -34.0)])
	await shot("ratusz")
	await go([Vector2(5.8, -40.6), Vector2(8.0, -41.5)])
	await shot("kosciol")
	await go([Vector2(17.6, -38.0), Vector2(20.5, -35.6)])
	await shot("kopalnia")
	await go([Vector2(17.9, -33.0), Vector2(17.6, -27.0)])
	await shot("rynek_poludnie")
	await go([Vector2(17.6, -33.0), Vector2(16.6, -36.0), Vector2(14.4, -42.4), Vector2(10.0, -43.9)])
	await use(Vector2(10, -45.6))
	while main._leave == "":
		await tap("action")
		await wait(0.1)
	await wait(4.0)
	await shot("zakonczenie")
	print("OK, przejście zajęło %.0f s" % _t)
	get_tree().quit(0)


func _port() -> void:
	await wait(2.4)
	await shot("molo")
	await skip_text()
	await go([Vector2(0.1, 17.0)], false)
	await shot("molo_marsz")
	await go([Vector2(0, 10.5)])
	await shot("wejscie_do_portu")
	await go([Vector2(-0.5, 5.6), Vector2(-4.6, 3.4)])
	await shot("kapitanat")
	await go([Vector2(-0.6, -1.0), Vector2(0, -3.0)])
	await shot("brama")
	await use(Vector2(0, -4.3))
	await wait(1.6)
	await shot("brama_zamknieta")
	await skip_text()
	await go([Vector2(-3.5, 1.5), Vector2(-4.9, 2.3)])
	await use(Vector2(-5.9, 2.6))
	for i in 4:
		await wait(0.2)
		await tap("action")
	await shot("dziennik")
	await skip_text()
	assert(Game.has("gate_key"))
	await go([Vector2(-2.0, 1.0), Vector2(3.4, 0.5), Vector2(7.6, -1.5), Vector2(8.3, -2.7)])
	await shot("doker")
	await use(Vector2(8.45, -3.75))
	await skip_text()
	if not Game.has("revolver"):
		await fail("brak rewolweru")
		return
	await tap("inventory")
	await wait(0.4)
	await shot("ekwipunek")
	await tap("cancel")
	await wait(0.2)
	press("aim", true)
	await wait(0.6)
	await shot("celowanie")
	release()
	await wait(0.3)
	await go([Vector2(5.0, -0.5), Vector2(0.3, -1.6), Vector2(0, -3.1)])
	await use(Vector2(0, -4.3))
	while main._leave == "" and main.world != null and main.world.room == "port":
		await tap("action")
		await wait(0.1)
		if main._fade < 0.05:
			break
	await wait(2.6)
	await shot("animacja_bramy")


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
	await tap("inventory")
	await wait(0.3)
	await tap("action")
	await wait(0.3)
	await shot("dziennik_z_ekwipunku")
	await tap("cancel")
	await wait(0.3)
	await tap("right")
	await shot("ekwipunek_ranny")
	await tap("action")
	await check(Game.hp == 85 and not Game.has("bandage"), "bandaż leczy")
	await tap("cancel")
	await wait(0.3)
	await check(not main._busy, "powrót z ekwipunku")
	main._leave = "town"
	await wait(3.0)
	pl = main.world.player
	pl.position = Vector3(4.3, 0, -14.6)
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
	await check(main.world.room == "town" and Game.hp == 85 and main.world.zombie.state == Zombie.State.FEEDING, "powrót do punktu kontrolnego")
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
	print("OK, menu")
	get_tree().quit(0)
