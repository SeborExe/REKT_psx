extends Node
## Próba pada: przechodzi od ekranu tytułowego do strzału samymi przyciskami pada.
##   godot --headless --path . --fixed-fps 30 res://tests/pad.tscn
##   z --shots=KATALOG robi zrzuty ekranów (bez --headless)

var main: Control
var shots := ""
var failed := 0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	Game.modern_controls = false
	Game.save_path = "user://pad_%d.sav"
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.8)
	check(_texts().any(func(t: String) -> bool: return "Enter" in t), "na klawiaturze podpowiedź mówi o klawiszu Enter")
	await tap(JOY_BUTTON_DPAD_DOWN)
	check(Game.pad and _texts().any(func(t: String) -> bool: return "✕" in t), "po dotknięciu pada podpowiedź pokazuje krzyżyk")
	await tap(JOY_BUTTON_DPAD_DOWN)
	await snap("tytul")
	await tap(JOY_BUTTON_A)
	check("Options, panel" in _texts(), "ekran sterowania pokazuje przyciski pada")
	await snap("sterowanie")
	await tap(JOY_BUTTON_B)
	check(not "Options, panel" in _texts(), "kółko zamyka ekran sterowania")
	await tap(JOY_BUTTON_DPAD_UP)
	await tap(JOY_BUTTON_DPAD_UP)
	for i in 80:  # nowa gra i wstęp krzyżykiem, a film pomija kółko
		await tap(JOY_BUTTON_B if main.ui.find_children("*", "VideoStreamPlayer", true, false) else JOY_BUTTON_A)
		if main.world and main.world.player and _free():
			break
		await wait(0.25)
	check(main.world != null and _free(), "krzyżyk zaczyna grę i przewija wstęp, kółko pomija film")
	for i in 40:
		if _free():
			break
		await wait(0.25)
	await _walk()
	await tap(JOY_BUTTON_START)
	await wait(0.3)
	check(main.ui.modal and not "✕: wybierz" in _texts(), "Options otwiera także pusty ekwipunek")
	await snap("pusty_ekwipunek")
	await tap(JOY_BUTTON_B)
	await wait(0.3)
	Game.give("knife")
	await _screens()
	await _shoot()
	print("OK, pad" if failed == 0 else "BŁĄD: pad, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func press(button: JoyButton, down := true) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = button
	e.pressed = down
	Input.parse_input_event(e)


func pull(axis: JoyAxis, value: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	Input.parse_input_event(e)


func tap(button: JoyButton) -> void:
	press(button)
	await wait(0.1)
	press(button, false)
	await wait(0.25)


func snap(what: String) -> void:
	if shots == "":
		return
	_n += 1
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])


func _texts() -> Array:
	return main.ui.find_children("*", "Label", true, false).filter(func(l: Label) -> bool: return not l.is_queued_for_deletion()).map(func(l: Label) -> String: return l.text)


func _free() -> bool:
	return not main._busy and not main.ui.modal and main.world.player.state == Player.State.FREE


## Ile metrów i o ile stopni ruszy się gracz, gdy przez sekundę trzyma podane przyciski.
func _held(buttons: Array) -> Vector2:
	var p: Player = main.world.player
	var from := p.position
	var yaw := p.yaw
	var ahead := p.facing()
	for b: JoyButton in buttons:
		press(b)
	await wait(1.0)
	for b: JoyButton in buttons:
		press(b, false)
	var out := Vector2((p.position - from).dot(ahead), rad_to_deg(wrapf(p.yaw - yaw, -PI, PI)))
	await wait(0.5)
	return out


func _place() -> void:
	var at := World.px(Vector2(692, 661))
	main.world.player.position = Vector3(at.x, 0, at.y)
	main.world.player.yaw = 0.0
	await wait(0.4)


func _walk() -> void:
	for e: Enemy in main.world.enemies.duplicate():
		main.world.enemies.erase(e)
		e.queue_free()
	await _place()
	var step := await _held([JOY_BUTTON_DPAD_UP])
	await _place()
	var dash := await _held([JOY_BUTTON_DPAD_UP, JOY_BUTTON_X])
	await _place()
	var back := await _held([JOY_BUTTON_DPAD_DOWN])
	var turn := await _held([JOY_BUTTON_DPAD_LEFT])
	print("marsz %.2f m, bieg %.2f m, tył %.2f m, obrót %.0f stopni" % [step.x, dash.x, back.x, turn.y])
	check(step.x > 0.8 and dash.x > step.x * 1.5 and back.x < -0.4, "strzałki prowadzą postać, a kwadrat ją rozpędza")
	check(turn.y > 45.0 and absf(turn.x) < 0.05, "strzałka w lewo obraca w miejscu")
	Game.modern_controls = true
	await _place()
	turn = await _held([JOY_BUTTON_DPAD_LEFT])
	check(turn.y > 45.0 and absf(turn.x) < 0.05, "strzałki obracają postać także przy sterowaniu nowoczesnym")
	Game.modern_controls = false
	await _place()
	pull(JOY_AXIS_LEFT_Y, -1.0)
	await wait(0.8)
	pull(JOY_AXIS_LEFT_Y, 0.0)
	check(main.world.player.position.distance_to(Vector3(World.px(Vector2(692, 661)).x, 0, World.px(Vector2(692, 661)).y)) > 0.6, "lewa gałka też prowadzi postać")
	await wait(0.4)
	var yaw: float = main.world.player.yaw
	pull(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await wait(0.1)
	pull(JOY_AXIS_TRIGGER_LEFT, 0.0)
	await wait(0.7)
	check(absf(wrapf(main.world.player.yaw - yaw, -PI, PI)) > 2.8, "L2 odwraca postać")


## Każdy ekran otwiera się swoim przyciskiem i zamyka kółkiem albo tym samym przyciskiem.
func _screens() -> void:
	await tap(JOY_BUTTON_B)
	check(_free(), "kółko w trakcie gry niczego nie otwiera")
	for row: Array in [[JOY_BUTTON_Y, "mapa", "trójkąt"], [JOY_BUTTON_START, "ekwipunek", "Options"], [JOY_BUTTON_TOUCHPAD, "ekwipunek", "panel dotykowy"], [JOY_BUTTON_BACK, "pauza", "Create"]]:
		for closing: JoyButton in [JOY_BUTTON_B, row[0]]:
			await tap(row[0])
			await wait(0.3)
			var seen := _texts()
			var right: bool = "PAUZA" in seen if row[1] == "pauza" else ("✕: wybierz" in seen if row[1] == "ekwipunek" else "SALT TOWN" in seen)
			if closing == JOY_BUTTON_B:
				await snap(row[1])
			await tap(closing)
			await wait(0.3)
			check(right and _free(), "%s: %s, zamyka %s" % [row[2], row[1], "kółko" if closing == JOY_BUTTON_B else "ten sam przycisk"])
	Input.joy_connection_changed.emit(0, false)
	await wait(0.4)
	check("PAUZA" in _texts(), "odłączenie pada zatrzymuje grę")
	await tap(JOY_BUTTON_B)
	await wait(0.3)


func _shoot() -> void:
	Game.give("revolver")
	Game.give("ammo", 12)
	Game.loaded["revolver"] = 3
	Game.weapon = "knife"
	await _place()
	await tap(JOY_BUTTON_LEFT_SHOULDER)
	check(Game.weapon == "revolver", "L1 zmienia broń")
	await tap(JOY_BUTTON_A)
	await wait(0.3)
	check(Game.rounds() == 3, "krzyżyk bez celowania nie strzela")
	pull(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await wait(0.7)
	check(main.world.player.state == Player.State.AIM, "R2 podnosi broń")
	await tap(JOY_BUTTON_A)
	await wait(0.7)
	check(Game.rounds() == 2, "krzyżyk przy celowaniu strzela")
	await tap(JOY_BUTTON_RIGHT_SHOULDER)
	check(main.world.player.state == Player.State.RELOAD, "R1 przeładowuje")
	await wait(2.6)
	check(Game.rounds() == 6, "bęben jest pełny")
	pull(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	await wait(0.4)
	check(_free(), "puszczenie R2 opuszcza broń")
