extends Node
## Próba początku gry: plansze, film o przeprawie, przybycie i pierwsze kroki. Najpierw ogląda całość, potem ją pomija.
##   godot --headless --path . --fixed-fps 30 res://tests/intro.tscn
##   z --shots=KATALOG zapisuje klatkę z każdego napisu filmu (bez --headless)

var main: Control
var shots := ""
var failed := 0
var _t := 0.0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	Game.modern_controls = false
	Game.save_path = "user://intro_%d.sav"
	_script_of_the_film()
	await _start()
	await _watch()
	await _arrive()
	main.queue_free()
	await wait(0.3)
	await _start()
	await _skip()
	print("OK, początek gry" if failed == 0 else "BŁĄD: początek gry, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _process(delta: float) -> void:
	_t += delta


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func tap(action: String) -> void:
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		await wait(0.1)


func snap(what: String) -> void:
	if shots == "":
		return
	_n += 1
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])


func _texts() -> Array:
	return main.ui.find_children("*", "Label", true, false).filter(func(l: Label) -> bool: return not l.is_queued_for_deletion()).map(func(l: Label) -> String: return l.text)


func _film() -> VideoStreamPlayer:
	for v: VideoStreamPlayer in main.ui.find_children("*", "VideoStreamPlayer", true, false):
		if not v.is_queued_for_deletion():
			return v
	return null


## Napisy idą po kolei, nie zachodzą na siebie i da się je przeczytać.
func _script_of_the_film() -> void:
	var last := 0.0
	var good := true
	for q: Array in Story.CROSSING:
		var speed: float = (q[3] as String).length() / (q[1] - q[0])
		if q[0] < last or speed > 21.0:
			print("napis: ", q, " znaków na sekundę: %.1f" % speed)
			good = false
		last = q[1]
	check(good, "napisy filmu nie zachodzą na siebie i nie znikają za szybko")


func _start() -> void:
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.8)
	await tap("action")  # Nowa gra
	while not _texts().has(Story.INTRO[0]):
		await wait(0.05)


func _watch() -> void:
	var cards := {}
	while _film() == null:
		for t: String in _texts():
			cards[t] = true
		await wait(0.1)
	check(Story.INTRO.all(func(p: String) -> bool: return cards.has(p)), "widać wszystkie plansze")
	var seen := []
	var from := _t
	var length := _film().get_stream_length()
	while main.world == null:
		var v := _film()
		for q: Array in Story.CROSSING:
			if is_instance_valid(v) and q[3] not in seen and _texts().has(q[3]):
				seen.append(q[3])
				await wait(1.0)
				await snap("film_%02d" % seen.size())
		await wait(0.1)
	var last: float = Story.CROSSING.back()[1]
	check(seen == Story.CROSSING.map(func(q: Array) -> String: return q[3]), "i wszystkie napisy filmu po kolei (%d)" % seen.size())
	check(_t - from > last and _t - from < last + 4.0, "film trwa %.1f s i sam się kończy" % (_t - from))
	check(length == 0.0 or length > last, "obraz jest dłuższy niż ostatni napis (%.1f s)" % length)


func _arrive() -> void:
	while main.world == null or main.world.player == null:
		await wait(0.1)
	var said := {}
	var limit := _t + 90.0
	while main._busy and _t < limit:
		for t: String in _texts():
			said[t] = true
		if main.ui.modal:
			await wait(0.5)
			await snap("przybycie")
			await tap("action")
		await wait(0.2)
	check(Story.ARRIVAL.all(func(p: String) -> bool: return said.has(Game.keys(p))), "bohater mówi wszystko, co ma do powiedzenia")
	check(main.world.player.state == Player.State.FREE and main._fade > 0.99, "gracz przejmuje sterowanie")
	check(Game.docs == Story.BROUGHT, "w teczce są przepustka, list i wycinek")


func _skip() -> void:
	var from := _t
	await tap("cancel")
	while _film() == null and _t < from + 10.0:
		await wait(0.1)
	check(_film() != null, "Anuluj pomija plansze, a film zostaje")
	await wait(1.0)
	await tap("action")
	check(_film() != null and _film().is_playing(), "akcja nie przerywa filmu")
	check(_texts().has(Game.keys("{skip}: pomiń")), "ale podpowiada, jak go pominąć")
	await tap("cancel")
	var limit := _t + 6.0
	while main.world == null and _t < limit:
		await wait(0.1)
	check(main.world != null, "Anuluj pomija film")
	check(_t - from < 12.0, "od nowej gry do portu wystarczy kilka sekund (%.1f)" % (_t - from))
