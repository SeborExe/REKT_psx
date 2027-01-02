class_name StageTest
extends Node
## Wspólna część prób etapów: pomija wstęp, uruchamia części po kolei i prowadzi bohatera. Same próby są w hole.gd i night.gd.
##   --only=nazwa,nazwa uruchamia tylko wybrane części
##   --shots=KATALOG zapisuje klatkę co pół sekundy scenki i co dwie sekundy gry (bez --headless)

var parts: Array[String] = []  # nazwy części: "dziura" to funkcja _dziura
var title := ""

var main: Control
var shots := ""
var only: Array = []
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
	Eyes.arrows = true
	Game.save_path = "user://proba_%d.sav"
	_forget()
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.8)
	await tap("action")
	while main.world == null:
		await tap("cancel")
	while main._busy:
		await tap("action")
	for part: String in parts:
		if only.is_empty() or part in only:
			print("--- ", part)
			await call("_" + part)
	_forget()
	print("OK, " + title if failed == 0 else "BŁĄD: %s, niespełnione: %d" % [title, failed])
	get_tree().quit(mini(failed, 1))


## Zapisy z próby: zostawione zmieniłyby menu, od którego zaczyna się następna.
func _forget() -> void:
	for i in Game.SLOTS:
		if FileAccess.file_exists(Game.save_path % (i + 1)):
			DirAccess.remove_absolute(Game.save_path % (i + 1))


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
	if shots == "":  # bez obrazu klatka nigdy się nie narysuje
		return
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


## Biegnie tam, gdzie stanąłby gracz, i po drodze skręca w biegu. Przerywa, gdy gra zabierze mu sterowanie.
func run_to(to: Vector2, limit := 60.0) -> void:
	var p: Player = main.world.player
	var path := Array(main.world.route(p.position, Vector3(to.x, 0, to.y)))
	path.append(to)
	var end := _t + limit
	var ahead := 0.9
	var mark := Vector2(p.position.x, p.position.z)
	var since := _t
	while not path.is_empty() and _t < end and main.world != null and p.state not in [Player.State.SCRIPTED, Player.State.DEAD]:
		var here := Vector2(p.position.x, p.position.z)
		if here.distance_to(mark) > 0.3:
			mark = here
			since = _t
		elif _t - since > 1.5:  # ściął róg i stoi pod framugą, więc dalej idzie dokładnie po śladzie
			print("zaczepił się przy %s, cel %s, obok %s" % [here, to, main.world.enemies.filter(func(e: Enemy) -> bool: return e.position.distance_to(p.position) < 1.5).map(func(e: Enemy) -> String: return e.id)])
			ahead = 0.3
			since = _t
			path = Array(main.world.route(p.position, Vector3(to.x, 0, to.y)))
			path.append(to)
		while path.size() > 1 and here.distance_to(path[0]) < ahead:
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
