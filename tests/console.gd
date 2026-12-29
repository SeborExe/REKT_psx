extends Node
## Próba konsoli developera: otwiera ją klawiszem, wpisuje polecenia i sprawdza, co zrobiły.
##   godot --headless --path . --fixed-fps 30 res://tests/console.tscn
##   z --shots=KATALOG robi zrzuty (bez --headless)

var main: Control
var console: Console
var shots := ""
var failed := 0
var _n := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	Game.save_path = "user://proba_konsoli_%d.sav"
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	main.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(main)
	console = main.console
	await wait(1.0)
	await key(KEY_QUOTELEFT, "`")
	check(console.is_open and get_tree().paused, "~ otwiera konsolę i zatrzymuje grę")
	await write("daj wszystko")
	check(main.world == null, "na ekranie tytułowym nic się nie psuje")
	await key(KEY_QUOTELEFT, "`")
	await wait(0.2)
	check(not console.is_open and not get_tree().paused, "~ zamyka konsolę")
	while main.world == null or main._busy or main._fade < 1.0:
		await tap("action")
		await wait(0.1)
	var w: World = main.world
	check(w.enemies.is_empty() and Game.items.is_empty(), "nowa gra: ani wrogów, ani broni")
	await key(KEY_QUOTELEFT, "`")
	check(console._entry.text == "", "klawisz ~ nie wpisuje się do pola")
	await write("etap burmistrz")
	await _ready_again()
	check(main.world != w and World.room_name(main.world.player.position) == "burmistrz" and Game.has("clock_hand"), "etap burmistrz: pokój, wskazówka w kieszeni")
	w = main.world
	await key(KEY_QUOTELEFT, "`")
	await write("Bóg; amunicja; daj wszystko; daj naboje 50")
	check(Game.god and Game.endless and Game.has("shotgun") and Game.counts["ammo"] >= 50, "kilka poleceń naraz, polskie znaki")
	var hp := Game.hp
	w.player.damage(50)
	check(Game.hp == hp, "bóg: nic nie rani")
	await write("zdrowie 20")
	check(Game.hp == 20, "zdrowie 20")
	await write("czysto")
	check(w.enemies.is_empty(), "czysto")
	await write("idz 7")
	check(w.map_px(w.player.position).distance_to(Vector2(718, 643)) < 15.0, "idz 7: ratusz (%s)" % World.map_px(w.player.position))
	await write("dodaj świnia 2")
	await write("dodaj latający 2")
	await write("dodaj zombie 3")
	check(w.enemies.size() == 7, "dodaj: %d przeciwników" % w.enemies.size())
	await write("wrogowie")
	await write("dod")
	check("dodaj" not in console._log.get_parsed_text().right(60) and "Nie znam" in console._log.get_parsed_text(), "nieznane polecenie nie robi nic")
	console._entry.text = "do"
	await key(KEY_TAB)
	check(console._entry.text.strip_edges() == "dodaj", "Tab dopowiada")
	console._entry.clear()
	await key(KEY_UP)
	check(console._entry.text == "dod", "strzałka przywołuje poprzednie polecenie")
	console._entry.clear()
	await write("pomoc")
	await snap("konsola")
	await key(KEY_QUOTELEFT, "`")
	await wait(1.6)
	await snap("tlum")
	await run("zabij wieprz")
	check(w.enemies.filter(func(e: Enemy) -> bool: return e.dead()).size() == 2, "zabij wieprz: tylko oba wieprze")
	await run("zabij")
	check(w.enemies.all(func(e: Enemy) -> bool: return e.dead()), "zabij: wszyscy")
	await run("duch")
	check(w.unseen, "duch")
	await run("duch")
	await run("noclip")
	check(w.player.collision_mask == 0, "noclip")
	await run("noclip")
	await run("tempo 2")
	check(Engine.time_scale == 2.0, "tempo 2")
	await run("tempo 1")
	await run("mapa")
	check(Game.places_found() == 17, "mapa")
	await run("flaga proba 1")
	check(Game.flags["proba"], "flaga")
	await run("info")
	for room: String in Story.ROOMS:
		await run("idz " + room)
		check(World.room_name(w.player.position) == room, "idz " + room)
	for n in range(1, 18):
		await run("idz %d" % n)
		check("Nie ma tam" not in console._log.get_parsed_text().right(80), "idz %d" % n)
	while main._busy:  # po drodze mógł odezwać się ktoś jeszcze niespotkany
		await wait(0.1)
	for kind: String in ["wieprz", "rzeznik", "scierwo", "pajak"]:
		await run("czysto; idz 7; bog; scenka " + kind)
		check(Game.god == (kind in ["rzeznik", "pajak"]), "bog przełącza")
		await wait(0.7)
		await snap("scenka_" + kind)
		check(main._busy, "scenka %s się zaczyna" % kind)
		for i in 7:
			await wait(0.4)
			await snap("scenka_" + kind)
		await wait(4.0 if kind == "pajak" else 2.0)  # pająk najpierw chodzi po ścianie
		check(not main._busy and w.enemies[0].dangerous(), "scenka %s się kończy, a potwór rusza (%s)" % [kind, w.enemies[0].state_name()])
	await run("pokoj krypta")
	check(World.room_name(w.player.position) == "podziemia", "pokoj krypta")
	await run("pokoj pokój brata")
	check(World.room_name(w.player.position) == "pokoj", "pokoj pokój brata")
	await _first_meetings()
	for stage: String in Console.STAGES:
		if main.world.player.state == Player.State.DEAD:
			break
		while main._busy or main.world == null:
			await wait(0.1)
		console.run("etap " + stage)
		await _ready_again()
		check(main.world.player != null, "etap " + stage)
	print("OK, konsola" if failed == 0 else "BŁĄD: konsola, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


## Każde pierwsze spotkanie zaczyna się tam, gdzie w demie, a przeciwnik jest w pobliżu.
func _first_meetings() -> void:
	for kind: String in ["zombie", "wieprz", "rzeznik", "scierwo", "pajak", "niemy"]:
		while main._busy or main.world == null:
			await wait(0.1)
		console.run("spotkanie " + kind)
		await wait(0.2)
		while main.world == null or main.world.player == null or main._fade < 1.0:
			await wait(0.1)
		if kind == "zombie":  # pojawia się dopiero w swojej scence
			await wait(0.5)
		var w: World = main.world
		var real: String = Console.KINDS[kind]
		var where := World.room_name(w.player.position)
		var near := w.enemies.filter(func(e: Enemy) -> bool: return e.kind == real and e.position.distance_to(w.player.position) < (17.0 if kind == "zombie" else 13.0))
		check(real in ["butcher", "meat", "spider"] or near.size() > 0, "spotkanie %s: przeciwnik jest na miejscu, pokój „%s”" % [kind, where])
		var t := 0.0
		while not main._busy and t < 1.5:
			await wait(0.1)
			t += 0.1
		await snap("spotkanie_" + kind)
		if kind == "niemy":
			check(where == "willa" and not main._busy, "Niemy w willi, bez scenki")
			w.move_player(World.in_room("willa", Vector2(-5.9, -2.4)), 0.0)
			await wait(2.0)
			await snap("niemy")
			check(not main._busy and near[0].state_name() == "WAIT", "i w bibliotece też bez scenki (%s)" % near[0].state_name())
		elif kind == "rzeznik":
			check(where == "sklep" and main._busy, "rzeźnik wchodzi do sklepu")
		while main._busy:
			await wait(0.1)


func _ready_again() -> void:
	await wait(1.5)
	while main.world == null or main.world.player == null or main._fade < 1.0:
		if main._busy:
			await tap("action")
		await wait(0.1)
	await wait(0.3)


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func key(code: Key, letter := "") -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		e.unicode = letter.unicode_at(0) if letter and down else 0
		Input.parse_input_event(e)
		for i in 2:
			await get_tree().process_frame


## Wpisuje literę po literze i zatwierdza Enterem, jak na klawiaturze.
func write(line: String) -> void:
	for i in line.length():
		await key(KEY_NONE, line[i])
	await key(KEY_ENTER)


func run(line: String) -> void:
	console.run(line)
	await wait(0.15)


func tap(action: String) -> void:
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
		await get_tree().process_frame


func snap(what: String) -> void:
	if shots == "":
		return
	await RenderingServer.frame_post_draw
	_n += 1
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])
