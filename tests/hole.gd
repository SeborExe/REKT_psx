extends StageTest
## Próba drugiego etapu: dziura w kominku, jaskinia, butelka, ucieczka i przebudzenie.
##   godot --headless --path . --fixed-fps 30 res://tests/hole.tscn
##   --only=dziura,butelka,smierc,obrona,ucieczka i --shots=KATALOG opisuje StageTest


func _init() -> void:
	title = "drugi etap"
	parts = ["dziura", "butelka", "smierc", "obrona", "ucieczka"]


func at(p: Vector2, room := Hole.CAVE) -> Vector2:
	return World.in_room(room, p)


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
	check(Story.circles() == {5: true, 8: false, 14: true, 3: true}, "po notatkach na mapie są zakreślone dom brata, dom przy kościele i wieża: %s" % [Story.circles()])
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
	check(await until(func() -> bool: return not Game.day() and in_hand(), 40.0), "po scence jest noc i steruje gracz")
	check(_seen.has("jaskinia_sciana") and _seen.has("jaskinia_krzyk"), "widać zamkniętą ścianę i krzyk")
	check(_said.has(Story.SCENES["awake"]), "mówi: %s" % Story.SCENES["awake"])
	check(World.room_name(main.world.player.position) == "dom" and main.world.hearth == World.OUT, "stoi w domu przy placu, kominek jest zimny")
	check(main.world.enemies.is_empty(), "do pierwszego spotkania nikogo nie ma")
	check(Story.circles() == {5: false, 8: false, 14: true, 3: true}, "i nic więcej nie przybyło: %s" % [Story.circles()])
